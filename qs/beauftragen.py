#!/usr/bin/env python3
"""beauftragen.py – QS-Gutachten selbstständig beauftragen (Paket QS-S Stufe 2).

  cd <projekt> && <claude-tools>/qs/beauftragen.py auftrag <rolle> --titel <slug> --fragen <datei>
                                 [--gegenstand <pfad>]... [--modell sonnet] [--budget 5] [--zeitlimit 1800]

Projekt ist die git-Wurzel des Arbeitsordners. Gegenstand und Fragen-Datei müssen darin liegen. Das Werkzeug legt den
Auftrag in <qs>/buero-<rolle>/eingang/<datum>-<titel>/ an, startet das Büro mit `claude -p` ohne Rückfragen
(`--permission-prompts none`, nur enge Regeln je Lauf), prüft das Ergebnis, kopiert das Gutachten nach
<projekt>/docs/gutachten/<datum>-<rolle>-<titel>/ und ergänzt ausgang/INDEX.md im Büro.
QS-Ort aus ~/.config/claude-tools/qs-ort.txt (kein Rückfall).
Exit: 0 Erfolg, 1 Umgebung, 2 Ablehnungen im Lauf, 3 Lauf gescheitert, 64 Aufruf.

Pfade werden über die Dateiidentität (st_dev, st_ino) verglichen, nicht als Text: auf macOS unterscheidet das
Dateisystem meist nicht zwischen Groß- und Kleinschreibung, und realpath behält die Schreibweise (`~/.SSH`).
Schreibrechte prüft Claude Code nur über Edit-Regeln, Leserechte für Read, Grep und Glob über Read-Regeln (gemessen).
"""

import argparse
import contextlib
import fcntl
import json
import math
import os
import pwd
import re
import shutil
import stat
import subprocess
import sys
from datetime import date
from pathlib import Path

QS_ORT = Path(".config") / "claude-tools" / "qs-ort.txt"
SLUG = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
MODELL = re.compile(r"[a-z0-9][a-z0-9.-]{0,60}")
VERBOTENE_ZEICHEN = set("*?[]{}()\\,\"'!:\x7f")
SPERRORTE = (".claude", ".claude.json", ".ssh", ".config", ".aws", ".gnupg", ".netrc", "Library")  # relativ zu HOME
GEHEIM_MUSTER = (
    "**/.env*",
    "**/*.pem",
    "**/*.key",
    "**/*.secret",
    "**/*.p12",
    "**/*.pfx",
    "**/*.tfstate*",
    "**/id_rsa*",
    "**/id_ed25519*",
    "**/id_ecdsa*",
    "**/.npmrc",
    "**/.pypirc",
    "**/.netrc",
    "**/.git-credentials",
    "**/credentials*.json",
    "**/*.kdbx",
    "**/.htpasswd",
    "**/*.tfvars",
    "**/.git/**",
)
GEHEIM_DATEI = re.compile(
    r"(\.env.*|.*\.(pem|key|secret|p12|pfx|kdbx|tfvars)|.*\.tfstate.*|id_(rsa|ed25519|ecdsa).*"
    r"|\.npmrc|\.pypirc|\.netrc|\.git-credentials|\.htpasswd|credentials.*\.json)",
    re.IGNORECASE,
)
ANLAGE_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,100}")
STEUERDATEI = {"claude.md", "claude.local.md", "agents.md", "gemini.md"}
MAX_KOPIE = 5_000_000
MAX_HARTE_LINKS = 200
PFLICHT_DENY = ("Bash", "Agent", "NotebookEdit", "Edit(~/.claude/**)", "Edit(~/.claude.json)")
DATENVOLUME = Path("/System/Volumes/Data")  # macOS-Firmlinks: /Users liegt auch unter diesem Pfad
MAX_BUDGET, MAX_ZEIT, MAX_FRAGEN = 10.0, 7200, 20_000  # gemessen je Lauf mit sonnet höchstens ≈ 0,75 USD


class Abbruch(Exception):
    def __init__(self, code: int, text: str):
        super().__init__(text)
        self.code = code
        self.ordner = ""  # nach dem Anlegen des Auftrags: wo Auftrag und Lauf liegen


def _zeichen_ok(text: str) -> bool:
    return not any(c.isspace() or ord(c) < 32 or c in VERBOTENE_ZEICHEN for c in text)


def _kennung(p: Path):
    st = os.stat(p)
    return st.st_dev, st.st_ino


def _kette(p: Path) -> set:
    """Kennungen von p und allen seinen Vorfahren (nur vorhandene)."""
    aus = set()
    for x in (p, *p.parents):
        with contextlib.suppress(OSError):  # Vorfahr fehlt: nicht Teil der Kette
            aus.add(_kennung(x))
    return aus


def _heime(home: Path) -> list[Path]:
    """HOME aus der Umgebung und das Home-Verzeichnis des Benutzers (HOME kann der Aufrufer setzen)."""
    echt = Path(os.path.realpath(pwd.getpwuid(os.getuid()).pw_dir))
    return [home] if echt == home else [home, echt]


def _sperren(home: Path, qs: Path) -> list[Path]:
    # exists statt lexists: ein toter Symlink sperrt nichts und hätte keine Kennung (Gemini F7)
    return [qs] + [h / s for h in _heime(home) for s in SPERRORTE if os.path.exists(h / s)]


def pruefe_pfad(roh: str, was: str, home: Path, qs: Path, innerhalb: Path | None) -> Path:
    """Pfad → aufgelöster Pfad; Abbruch 64, wenn er gesperrt, zu weit oder (mit innerhalb) nicht darin liegt."""

    def nein(grund):
        raise Abbruch(64, f"{was} {roh!r} abgelehnt: {grund}")

    if not Path(os.path.expanduser(roh)).is_absolute():
        nein("kein absoluter Pfad")
    if not _zeichen_ok(roh):
        nein("Leer-, Steuer- oder Glob-Zeichen")
    if not os.path.exists(os.path.expanduser(roh)):
        nein("existiert nicht")
    p = Path(os.path.realpath(os.path.expanduser(roh)))
    if not _zeichen_ok(str(p)):
        nein(f"aufgelöster Pfad {p} enthält Leer-, Steuer- oder Glob-Zeichen")
    kette = _kette(p)
    sperren = _sperren(home, qs)
    for s in sperren:
        if _kennung(s) in kette:
            nein(f"liegt in gesperrtem Ort {s}")
    zu_weit = _kette(DATENVOLUME)
    for h in _heime(home):
        zu_weit |= _kette(h) | _kette(DATENVOLUME / str(h).lstrip("/"))
    for s in sperren:
        zu_weit |= _kette(s) | _kette(Path(os.path.realpath(s)))
    if _kennung(p) in zu_weit:
        nein("zu weit (Wurzel, Home-Verzeichnis oder Vorfahre eines gesperrten Orts)")
    if innerhalb is not None and _kennung(innerhalb) not in kette:
        nein(f"liegt nicht im Projekt {innerhalb}")
    if any(teil.lower() == ".git" for teil in p.parts):
        nein("liegt in .git")
    if p.is_file():
        if GEHEIM_DATEI.fullmatch(p.name):
            nein("Datei mit Geheimnis-Muster")
        if os.stat(p).st_nlink > 1:
            nein("Datei hat mehrere harte Links (könnte eine Datei außerhalb sein)")
    return p


def harte_links(ordner: Path) -> list[Path]:
    """Dateien mit mehreren harten Links im Gegenstand: können Inhalte von außerhalb sein (Gemini F1)."""
    aus = []
    for wurzel, ordner_namen, dateien in os.walk(ordner):  # folgt keinen Symlinks
        ordner_namen[:] = [n for n in ordner_namen if n.lower() != ".git"]  # .git ist ohnehin gesperrt
        for name in dateien:
            p = Path(wurzel) / name
            try:
                st = os.lstat(p)
            except OSError:
                continue
            if not os.path.islink(p) and st.st_nlink > 1:
                aus.append(p)
                if len(aus) > MAX_HARTE_LINKS:  # z. B. pnpm-node_modules: Befehlszeile liefe über
                    raise Abbruch(
                        64,
                        f"Gegenstand {ordner} enthält mehr als {MAX_HARTE_LINKS} Dateien mit mehreren "
                        "harten Links – engeren Gegenstand wählen (z. B. ohne node_modules)",
                    )
    return aus


def qs_ort(home: Path) -> Path:
    datei = home / QS_ORT
    try:
        zeilen = [z.strip() for z in datei.read_text(encoding="utf-8-sig").splitlines() if z.strip()]
    except OSError:
        raise Abbruch(1, f"QS-Ort fehlt: ~/{QS_ORT} anlegen (eine Zeile, absoluter Pfad zum QS-Ordner)") from None
    if len(zeilen) != 1:
        raise Abbruch(1, f"~/{QS_ORT}: genau eine nicht leere Zeile erwartet")
    p = Path(os.path.expanduser(zeilen[0]))
    if not p.is_absolute() or not p.is_dir():
        raise Abbruch(1, f"~/{QS_ORT}: kein absoluter Pfad zu einem Ordner")
    p = Path(os.path.realpath(p))
    if not _zeichen_ok(str(p)):
        raise Abbruch(1, f"~/{QS_ORT}: Pfad enthält Leer-, Steuer- oder Glob-Zeichen")
    return p


def projekt_wurzel() -> Path:
    """git-Wurzel des Arbeitsordners; GIT_*-Variablen und core.worktree dürfen sie nicht woandershin legen (Gemini F4)."""
    umgebung = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    r = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True, stdin=subprocess.DEVNULL, env=umgebung
    )
    if r.returncode != 0 or not r.stdout.strip():
        raise Abbruch(64, "Arbeitsordner liegt in keinem git-Repository – im Projektordner aufrufen")
    projekt = Path(os.path.realpath(r.stdout.strip()))
    if _kennung(projekt) not in _kette(Path(os.path.realpath(os.getcwd()))):
        raise Abbruch(64, f"Arbeitsordner liegt nicht in der git-Wurzel {projekt} (core.worktree?)")
    return projekt


def pruefe_buero(buero: Path, rolle: str):
    einst = buero / ".claude" / "settings.json"
    try:
        daten = json.loads(einst.read_text(encoding="utf-8"))
        rechte = daten["permissions"]
        deny = rechte["deny"]
        agent = daten["agent"]
    except (OSError, ValueError, KeyError, TypeError):
        raise Abbruch(1, f"Büro {buero} fehlt oder ist nicht eingerichtet (qs/einrichten.sh)") from None
    fehlt = [d for d in PFLICHT_DENY if d not in deny]
    endungen = ("/eingang/**)", "/.claude/**)", "/CLAUDE.md)")
    if (
        agent != rolle
        or fehlt
        or not all(any(str(d).endswith(e) for d in deny) for e in endungen)
        or rechte.get("blockWritesOutsideWorkingDirectories") is not True
        or rechte.get("disableBypassPermissionsMode") != "disable"
    ):
        raise Abbruch(1, f"Büro {buero} ist veraltet (agent/deny) – qs/einrichten.sh ausführen")
    weiter = [k for k in ("allow", "ask", "additionalDirectories", "defaultMode") if rechte.get(k)]
    weiter += [k for k in ("hooks", "env", "apiKeyHelper", "mcpServers", "enabledPlugins") if daten.get(k)]
    if weiter:  # die Büro-Einstellungen dürfen die engen Regeln je Lauf nicht weiten (Runde 2, Nr. 5)
        raise Abbruch(1, f"Büro {buero}: settings.json enthält {', '.join(weiter)} – nur die Vorlage ist erlaubt")
    if any(buero.glob("*.vorlage")) or any((buero / ".claude").rglob("*.vorlage")):
        raise Abbruch(1, f"Büro {buero} hat eine offene .vorlage – erst entscheiden (qs/LIES-MICH.md, Aktualisieren)")


def _regelpfad(p: Path) -> str:
    return "//" + str(p).lstrip("/")


def regeln(rolle: str, gegenstaende: list[Path], buero: Path, ordner: str) -> tuple[list[str], list[str]]:
    """(allow, deny) für --allowedTools und --disallowedTools."""
    erlaubt, verboten = [], []
    for g in gegenstaende:
        if g.is_dir():
            erlaubt.append(f"Read({_regelpfad(g)}/**)")
            verboten += [f"Read({_regelpfad(g)}/{m})" for m in GEHEIM_MUSTER]
            for h in harte_links(g):
                if not _zeichen_ok(str(h)):
                    raise Abbruch(64, f"Gegenstand enthält {h} mit mehreren harten Links und Sonderzeichen im Namen")
                verboten.append(f"Read({_regelpfad(h)})")
        else:
            erlaubt.append(f"Read({_regelpfad(g)})")
    erlaubt.append(f"Edit({_regelpfad(buero / 'ausgang' / ordner)}/**)")
    if rolle == "fue":
        erlaubt += ["WebSearch", "WebFetch"]
    else:  # kein Abflussweg für Rollen mit Projektzugriff, auch wenn ein Agent die Werkzeuge einmal hätte
        verboten += ["WebSearch", "WebFetch"]
    for fach in ("eingang", "ausgang"):  # andere Aufträge und Gutachten im Büro bleiben unsichtbar
        for e in sorted((buero / fach).iterdir()):
            if e.name in (ordner, ".gitkeep"):
                continue
            if not _zeichen_ok(str(e)):
                raise Abbruch(1, f"{e}: Name mit Leer- oder Sonderzeichen im Büro – Regel nicht sicher schreibbar")
            verboten.append(f"Read({_regelpfad(e)}/**)" if e.is_dir() and not e.is_symlink() else f"Read({_regelpfad(e)})")
    index = f"Read({_regelpfad(buero / 'ausgang' / 'INDEX.md')})"
    if index not in verboten:
        verboten.append(index)
    return erlaubt, verboten


def _sauber(text: str, laenge: int = 300) -> str:
    """Modelltext für Terminal und INDEX: nur druckbare Zeichen (auch keine C1-/Bidi-Steuerzeichen), kein Markdown-Link
    oder HTML."""
    text = "".join(c if c.isprintable() and c not in "[]<>|`" else " " for c in text)
    return text[:laenge]


def pruefe_ausgang(ausgang: Path):
    """Nur gutachten.md und flache Anlagen mit einfachen Namen, keine Steuerdateien, nicht zu groß – sonst könnte ein
    Lauf z. B. eine CLAUDE.md ins Projekt legen (Architektur-Gutachten Runde 2, Nr. 4)."""
    summe = 0
    for e in os.scandir(ausgang):
        if e.is_symlink() or e.name not in ("gutachten.md", "anlagen") or (e.name == "anlagen") != e.is_dir():
            raise Abbruch(3, f"Ausgang enthält {e.name!r} – erlaubt sind nur gutachten.md und anlagen/")
        summe += e.stat(follow_symlinks=False).st_size if e.is_file() else 0
    if (ausgang / "anlagen").is_dir():
        for e in os.scandir(ausgang / "anlagen"):
            if (
                e.is_symlink()
                or not e.is_file()
                or not ANLAGE_NAME.fullmatch(e.name)
                or e.name.lower() in STEUERDATEI
                or GEHEIM_DATEI.fullmatch(e.name)
            ):
                raise Abbruch(3, f"Anlage {e.name!r} nicht erlaubt (nur einfache Dateien, keine Steuerdateien)")
            summe += e.stat(follow_symlinks=False).st_size
    if summe > MAX_KOPIE:
        raise Abbruch(3, f"Ausgang größer als {MAX_KOPIE} Byte – nicht kopiert")


def gesamturteil(text: str) -> str:
    zeilen = text.splitlines()
    for i, z in enumerate(zeilen):
        if z.strip() == "## Gesamturteil":
            for w in zeilen[i + 1 :]:
                if w.strip():
                    return _sauber(w.strip())
    return "(nicht gefunden)"


def auftrag_text(titel, gegenstaende, fragen, einreicher, ordner):
    pfade = "\n".join(f"  - `{g}`" for g in gegenstaende) if gegenstaende else "  keiner (nur Web)"
    return (
        f"# Titel: {titel}\n\n## Gegenstand\n- **Pfad oder Unterlage:**\n{pfade}\n- **Commit:** nicht angegeben\n\n"
        f"## Fragestellung\n{fragen.strip()}\n\n## Rahmen\n- **Grenzen:** Lauf ohne Rückfragen über "
        f"qs/beauftragen.py. Lesen nur im Gegenstand, Schreiben nur nach ausgang/{ordner}/. ausgang/INDEX.md "
        "ergänzt das Werkzeug. Was eine Freigabe bräuchte, ist gesperrt – im Gutachten unter „Nicht geprüft“ "
        f"nennen.\n\n## Einreicher\n{einreicher} (über qs/beauftragen.py)\n"
    )


def _im_projekt(p: Path, projekt: Path) -> bool:
    return _kennung(projekt) in _kette(Path(os.path.realpath(p)))


def lies_fragen(roh: str, home: Path, qs: Path, projekt: Path) -> str:
    """Erst öffnen, dann prüfen, dass genau die geöffnete Datei (Kennung) im Projekt liegt und nur einen harten Link
    hat; gelesen wird aus dem geöffneten Deskriptor (Gemini F3)."""
    p = Path(os.path.abspath(roh))
    try:
        fd = os.open(os.path.realpath(p), os.O_RDONLY | os.O_NOFOLLOW)
    except OSError as e:
        raise Abbruch(64, f"Fragen-Datei nicht lesbar: {e}") from None
    with os.fdopen(fd, "rb") as f:
        st = os.fstat(f.fileno())
        if not stat.S_ISREG(st.st_mode) or st.st_nlink != 1 or st.st_size > MAX_FRAGEN:
            raise Abbruch(64, f"Fragen-Datei muss eine einfache Datei bis {MAX_FRAGEN} Byte sein")
        geprueft = pruefe_pfad(str(p), "Fragen-Datei", home, qs, projekt)
        if _kennung(geprueft) != (st.st_dev, st.st_ino):
            raise Abbruch(64, "Fragen-Datei wurde während der Prüfung ausgetauscht")
        inhalt = f.read(MAX_FRAGEN + 1)
    try:
        return inhalt.decode("utf-8")
    except UnicodeDecodeError as e:
        raise Abbruch(64, f"Fragen-Datei ist kein UTF-8: {e}") from None


def _ordner_fd(name: str, dir_fd: int, anlegen: bool) -> int:
    if anlegen:
        with contextlib.suppress(FileExistsError):  # vorhandener Ordner ist recht; O_NOFOLLOW prüft unten den Typ
            os.mkdir(name, dir_fd=dir_fd)
    return os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=dir_fd)


def _kopiere(quelle: Path, dir_fd: int):
    for e in sorted(os.scandir(quelle), key=lambda x: x.name):
        if e.is_symlink():
            raise Abbruch(3, f"{e.path} ist ein Symlink – nicht kopiert")
        if e.is_dir():
            os.mkdir(e.name, dir_fd=dir_fd)
            unter = os.open(e.name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=dir_fd)
            try:
                _kopiere(Path(e.path), unter)
            finally:
                os.close(unter)
        elif e.is_file():
            aus = os.open(e.name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o644, dir_fd=dir_fd)
            with os.fdopen(aus, "wb") as f:
                f.write(Path(e.path).read_bytes())


def kopiere_ins_projekt(quelle: Path, projekt: Path, name: str):
    """Kopie nach <projekt>/docs/gutachten/<name>/ über Ordner-Deskriptoren ohne Symlinks: ein während des Laufs
    getauschter Ordner kann das Ziel nicht nach außen lenken (Gemini F2)."""
    fds = [os.open(projekt, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)]
    try:
        st = os.fstat(fds[0])
        if (st.st_dev, st.st_ino) != _kennung(projekt):
            raise Abbruch(3, f"Projekt {projekt} wurde während des Laufs ausgetauscht")
        for teil in ("docs", "gutachten"):
            try:
                fds.append(_ordner_fd(teil, fds[-1], anlegen=True))
            except OSError as e:
                raise Abbruch(3, f"{teil} im Projekt ist kein einfacher Ordner ({e}) – nicht kopiert") from None
        try:
            os.mkdir(name, dir_fd=fds[-1])
        except FileExistsError:
            raise Abbruch(3, f"Ziel {name} existiert inzwischen – nicht überschrieben") from None
        fds.append(_ordner_fd(name, fds[-1], anlegen=False))
        _kopiere(quelle, fds[-1])
    finally:
        for fd in fds:
            os.close(fd)


def cmd_auftrag(a) -> int:
    home = Path(os.path.realpath(Path.home()))
    if not SLUG.fullmatch(a.rolle):
        raise Abbruch(64, f"Rolle {a.rolle!r} ungültig")
    if not SLUG.fullmatch(a.titel) or len(a.titel) > 60:
        raise Abbruch(64, f"Titel {a.titel!r} ungültig (Kleinbuchstaben, Ziffern, Bindestriche, höchstens 60 Zeichen)")
    if not MODELL.fullmatch(a.modell):
        raise Abbruch(64, f"Modell {a.modell!r} ungültig")
    if not (math.isfinite(a.budget) and 0 < a.budget <= MAX_BUDGET) or not 0 < a.zeitlimit <= MAX_ZEIT:
        raise Abbruch(64, f"Budget (0–{MAX_BUDGET:g} USD) oder Zeitlimit (1–{MAX_ZEIT} s) außerhalb der Grenzen")
    qs = qs_ort(home)
    projekt = projekt_wurzel()
    projekt = pruefe_pfad(str(projekt), "Projekt", home, qs, None)
    fragen = lies_fragen(a.fragen, home, qs, projekt)
    if not fragen.strip():
        raise Abbruch(64, "Fragen-Datei ist leer")
    buero = qs / f"buero-{a.rolle}"
    pruefe_buero(buero, a.rolle)
    if a.rolle == "fue" and a.gegenstand:
        raise Abbruch(64, "F&E arbeitet nur mit Web, ohne Projektzugriff: kein --gegenstand")
    if a.rolle != "fue" and not a.gegenstand:
        raise Abbruch(64, "mindestens ein --gegenstand nötig")
    gegenstaende = [pruefe_pfad(os.path.abspath(g), "Gegenstand", home, qs, projekt) for g in a.gegenstand]
    if shutil.which("claude") is None:
        raise Abbruch(1, "claude nicht im PATH")

    sperre = os.open(buero / ".claude" / "lauf.lock", os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    try:  # ein Lauf je Büro: sonst stünde der Ordner eines parallelen Auftrags nicht in den Sperrregeln (Gemini F8)
        fcntl.flock(sperre, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        raise Abbruch(1, f"Büro {a.rolle} arbeitet gerade an einem anderen Auftrag – später erneut starten") from None
    datum = date.today().isoformat()
    ordner = f"{datum}-{a.titel}"
    eingang, ausgang = buero / "eingang" / ordner, buero / "ausgang" / ordner
    ziel = projekt / "docs" / "gutachten" / f"{datum}-{a.rolle}-{a.titel}"
    for p in (eingang, ausgang, ziel):
        if os.path.lexists(p):
            raise Abbruch(64, f"{p} existiert schon – anderen Titel wählen (nichts wird überschrieben)")
    for p in (projekt / "docs", projekt / "docs" / "gutachten"):
        if os.path.lexists(p) and not _im_projekt(p, projekt):
            raise Abbruch(64, f"{p} zeigt aus dem Projekt hinaus")

    regelwerk = regeln(a.rolle, gegenstaende, buero, ordner)  # vor dem Anlegen: Exit 64 hier verbraucht den Titel nicht
    einreicher = "Ein Projekt (Name bleibt bei F&E ungenannt)" if a.rolle == "fue" else f"Projekt {projekt}"
    eingang.mkdir(parents=False, exist_ok=False)
    (eingang / "auftrag.md").write_text(auftrag_text(a.titel, gegenstaende, fragen, einreicher, ordner), encoding="utf-8")
    try:
        return _laufen(a, buero, ordner, regelwerk, projekt, ziel)
    except Abbruch as e:
        e.ordner = f"{eingang} und {ausgang}"
        raise
    except (OSError, UnicodeDecodeError) as e:  # dokumentierter Exit-Code statt Ausnahme (Runde 2, Nr. 11)
        fehler = Abbruch(3, f"Lauf nicht auswertbar: {_sauber(str(e), 200)}")
        fehler.ordner = f"{eingang} und {ausgang}"
        raise fehler from e


def _laufen(a, buero: Path, ordner: str, regelwerk: tuple[list[str], list[str]], projekt: Path, ziel: Path) -> int:
    eingang, ausgang = buero / "eingang" / ordner, buero / "ausgang" / ordner
    erlaubt, verboten = regelwerk
    startsatz = (
        f"Bearbeite den Auftrag eingang/{ordner}/auftrag.md nach der Büroordnung. Schreibe das Gutachten nach "
        f"ausgang/{ordner}/gutachten.md; Anlagen nur als einfache Dateien direkt in ausgang/{ordner}/anlagen/ "
        "(Namen aus Buchstaben, Ziffern, Punkt, Binde- und Unterstrich, keine CLAUDE.md oder AGENTS.md). "
        "ausgang/INDEX.md nicht lesen und nicht ändern – das ergänzt das "
        "Startwerkzeug."
    )
    befehl = [
        "claude",
        "-p",
        "--model",
        a.modell,
        "--setting-sources",
        "project",
        "--strict-mcp-config",
        "--permission-prompts",
        "none",
        "--output-format",
        "json",
        "--max-budget-usd",
        str(a.budget),
        "--allowedTools",
        *erlaubt,
        "--disallowedTools",
        *verboten,
        "--",
        startsatz,
    ]
    print(f"Büro {a.rolle} arbeitet (Modell {a.modell}, Budget {a.budget} USD, Zeitlimit {a.zeitlimit} s) …", file=sys.stderr)
    try:
        lauf = subprocess.run(befehl, cwd=buero, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=a.zeitlimit)
    except subprocess.TimeoutExpired as e:
        aus = e.stdout or b""
        (eingang / "lauf.json").write_bytes(aus if isinstance(aus, bytes) else aus.encode("utf-8"))
        raise Abbruch(3, f"Zeitlimit {a.zeitlimit} s überschritten") from None
    (eingang / "lauf.json").write_text(lauf.stdout, encoding="utf-8")
    if lauf.stderr.strip():
        (eingang / "lauf.err").write_text(lauf.stderr, encoding="utf-8")

    try:
        erg = json.loads(lauf.stdout)
        if not isinstance(erg, dict):
            raise ValueError("kein Objekt")
    except ValueError as e:
        raise Abbruch(3, f"Ausgabe des Laufs nicht lesbar ({e})") from None
    ablehnungen = erg.get("permission_denials") or []
    if ablehnungen:
        for d in ablehnungen:
            eingabe = d.get("tool_input") if isinstance(d, dict) else None
            erster = next(iter(eingabe.values()), "") if isinstance(eingabe, dict) else ""
            print(f"abgelehnt: {_sauber(str(d.get('tool_name')), 60)} {_sauber(str(erster), 200)}", file=sys.stderr)
        raise Abbruch(2, f"{len(ablehnungen)} Ablehnung(en) – nicht mit mehr Rechten wiederholen, Ursache melden")
    if lauf.returncode != 0 or erg.get("is_error") or erg.get("subtype") != "success":
        raise Abbruch(3, f"Lauf gescheitert (Exit {lauf.returncode}, {_sauber(str(erg.get('subtype')), 60)})")
    gutachten = ausgang / "gutachten.md"
    if not gutachten.is_file() or gutachten.is_symlink() or not gutachten.read_text(encoding="utf-8").strip():
        raise Abbruch(3, f"kein Gutachten unter {gutachten}")
    pruefe_ausgang(ausgang)

    kopiere_ins_projekt(ausgang, projekt, ziel.name)
    urteil = gesamturteil(gutachten.read_text(encoding="utf-8"))
    index = buero / "ausgang" / "INDEX.md"
    if not index.exists():
        index.write_text(
            "# Übersicht der Gutachten\n\n| Datum | Titel | Gesamturteil | Link |\n|---|---|---|---|\n", encoding="utf-8"
        )
    with index.open("a", encoding="utf-8") as f:
        f.write(f"| {ordner[:10]} | {a.titel} | {urteil.replace('|', '/')} | [Gutachten]({ordner}/gutachten.md) |\n")
    print(f"Gutachten: {ziel / 'gutachten.md'}")
    print(f"Gesamturteil (Zitat aus dem Gutachten): {urteil}")
    print(f"Kosten: {erg.get('total_cost_usd')} USD")
    return 0


class _Parser(argparse.ArgumentParser):
    def error(self, message):  # argparse nähme Exit 2 – das heißt hier „Ablehnungen im Lauf“
        self.print_usage(sys.stderr)
        print(f"Fehler: {message}", file=sys.stderr)
        sys.exit(64)


def main() -> int:
    ap = _Parser(description="QS-Gutachten selbstständig beauftragen (im Projektordner aufrufen)")
    sub = ap.add_subparsers(dest="cmd", required=True, parser_class=_Parser)
    p = sub.add_parser("auftrag", help="Auftrag einreichen, Büro ohne Rückfragen laufen lassen, Gutachten kopieren")
    p.add_argument("rolle")
    p.add_argument("--titel", required=True)
    p.add_argument("--fragen", required=True, help="Textdatei im Projekt mit den nummerierten Fragen")
    p.add_argument("--gegenstand", action="append", default=[], help="Pfad im Projekt (mehrfach); nicht bei fue")
    p.add_argument("--modell", default="sonnet")
    p.add_argument("--budget", type=float, default=2.0, help=f"Obergrenze in USD (höchstens {MAX_BUDGET:g})")
    p.add_argument("--zeitlimit", type=int, default=1800, help=f"Sekunden (höchstens {MAX_ZEIT})")
    p.set_defaults(f=cmd_auftrag)
    a = ap.parse_args()
    try:
        return a.f(a)
    except Abbruch as e:
        print(f"Fehler: {e}", file=sys.stderr)
        if e.ordner:
            print(
                f"Auftrag und Lauf liegen unter {e.ordner} (Titel für heute vergeben; ein Gutachten dort wurde nicht "
                "kopiert – die Inhaberin entscheidet).",
                file=sys.stderr,
            )
        return e.code


if __name__ == "__main__":
    sys.exit(main())
