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
import json
import math
import os
import re
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

QS_ORT = Path(".config") / "claude-tools" / "qs-ort.txt"
SLUG = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
MODELL = re.compile(r"[a-z0-9][a-z0-9.-]{0,60}")
VERBOTENE_ZEICHEN = set("*?[]{}()\\,\"'")
SPERRORTE = (".claude", ".claude.json", ".ssh", ".config", ".aws", ".gnupg", ".netrc", "Library")  # relativ zu HOME
GEHEIM_MUSTER = ("**/.env*", "**/*.pem", "**/*.key", "**/*.secret", "**/.git/config")
GEHEIM_DATEI = re.compile(r"(^\.env.*|.*\.(pem|key|secret))$")
PFLICHT_DENY = ("Bash", "Agent", "NotebookEdit", "Edit(~/.claude/**)")
MAX_BUDGET, MAX_ZEIT, MAX_FRAGEN = 20.0, 7200, 20_000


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
        try:
            aus.add(_kennung(x))
        except OSError:
            pass
    return aus


def _sperren(home: Path, qs: Path) -> list[Path]:
    return [qs] + [home / s for s in SPERRORTE if os.path.lexists(home / s)]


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
    zu_weit = _kette(home) | _kette(Path(os.path.realpath(home)))
    for s in sperren:
        zu_weit |= _kette(s) | _kette(Path(os.path.realpath(s)))
    if _kennung(p) in zu_weit:
        nein("zu weit (Wurzel, Home-Verzeichnis oder Vorfahre eines gesperrten Orts)")
    if innerhalb is not None and _kennung(innerhalb) not in kette:
        nein(f"liegt nicht im Projekt {innerhalb}")
    if p.is_file() and GEHEIM_DATEI.match(p.name):
        nein("Datei mit Geheimnis-Muster")
    return p


def qs_ort(home: Path) -> Path:
    datei = home / QS_ORT
    try:
        zeilen = [z.strip() for z in datei.read_text(encoding="utf-8-sig").splitlines() if z.strip()]
    except OSError:
        raise Abbruch(1, f"QS-Ort fehlt: ~/{QS_ORT} anlegen (eine Zeile, absoluter Pfad zum QS-Ordner)")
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
    r = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True,
                       stdin=subprocess.DEVNULL)
    if r.returncode != 0 or not r.stdout.strip():
        raise Abbruch(64, "Arbeitsordner liegt in keinem git-Repository – im Projektordner aufrufen")
    return Path(os.path.realpath(r.stdout.strip()))


def pruefe_buero(buero: Path, rolle: str):
    einst = buero / ".claude" / "settings.json"
    try:
        daten = json.loads(einst.read_text(encoding="utf-8"))
        deny = daten["permissions"]["deny"]
        agent = daten["agent"]
    except (OSError, ValueError, KeyError, TypeError):
        raise Abbruch(1, f"Büro {buero} fehlt oder ist nicht eingerichtet (qs/einrichten.sh)")
    fehlt = [d for d in PFLICHT_DENY if d not in deny]
    if agent != rolle or fehlt or not any(str(d).endswith("/eingang/**)") for d in deny):
        raise Abbruch(1, f"Büro {buero} ist veraltet (agent/deny) – qs/einrichten.sh ausführen")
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
        else:
            erlaubt.append(f"Read({_regelpfad(g)})")
    erlaubt.append(f"Edit({_regelpfad(buero / 'ausgang' / ordner)}/**)")
    if rolle == "fue":
        erlaubt += ["WebSearch", "WebFetch"]
    for fach in ("eingang", "ausgang"):  # andere Aufträge und Gutachten im Büro bleiben unsichtbar
        for e in sorted((buero / fach).iterdir()):
            if e.name in (ordner, ".gitkeep"):
                continue
            verboten.append(f"Read({_regelpfad(e)}/**)" if e.is_dir() and not e.is_symlink()
                            else f"Read({_regelpfad(e)})")
    index = f"Read({_regelpfad(buero / 'ausgang' / 'INDEX.md')})"
    if index not in verboten:
        verboten.append(index)
    return erlaubt, verboten


def _sauber(text: str, laenge: int = 300) -> str:
    text = "".join(c if ord(c) >= 32 and c != "\x7f" else " " for c in text)
    return text[:laenge]


def gesamturteil(text: str) -> str:
    zeilen = text.splitlines()
    for i, z in enumerate(zeilen):
        if z.strip() == "## Gesamturteil":
            for w in zeilen[i + 1:]:
                if w.strip():
                    return _sauber(w.strip())
    return "(nicht gefunden)"


def auftrag_text(titel, gegenstaende, fragen, projekt, ordner):
    pfade = "\n".join(f"  - `{g}`" for g in gegenstaende) if gegenstaende else "  keiner (nur Web)"
    return (f"# Titel: {titel}\n\n## Gegenstand\n- **Pfad oder Unterlage:**\n{pfade}\n- **Commit:** nicht angegeben\n\n"
            f"## Fragestellung\n{fragen.strip()}\n\n## Rahmen\n- **Grenzen:** Lauf ohne Rückfragen über "
            f"qs/beauftragen.py. Lesen nur im Gegenstand, Schreiben nur nach ausgang/{ordner}/. ausgang/INDEX.md "
            "ergänzt das Werkzeug. Was eine Freigabe bräuchte, ist gesperrt – im Gutachten unter „Nicht geprüft“ "
            f"nennen.\n\n## Einreicher\nProjekt {projekt} (über qs/beauftragen.py)\n")


def _im_projekt(p: Path, projekt: Path) -> bool:
    return _kennung(projekt) in _kette(Path(os.path.realpath(p)))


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
    fragen_pfad = pruefe_pfad(os.path.abspath(a.fragen), "Fragen-Datei", home, qs, projekt)
    if not fragen_pfad.is_file() or fragen_pfad.stat().st_size > MAX_FRAGEN:
        raise Abbruch(64, f"Fragen-Datei muss eine Datei bis {MAX_FRAGEN} Byte sein")
    try:
        fragen = fragen_pfad.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as e:
        raise Abbruch(64, f"Fragen-Datei nicht lesbar: {e}")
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

    eingang.mkdir(parents=False, exist_ok=False)
    (eingang / "auftrag.md").write_text(auftrag_text(a.titel, gegenstaende, fragen, projekt, ordner), encoding="utf-8")
    try:
        return _laufen(a, buero, ordner, gegenstaende, projekt, ziel)
    except Abbruch as e:
        e.ordner = f"{eingang} und {ausgang}"
        raise


def _laufen(a, buero: Path, ordner: str, gegenstaende: list[Path], projekt: Path, ziel: Path) -> int:
    eingang, ausgang = buero / "eingang" / ordner, buero / "ausgang" / ordner
    erlaubt, verboten = regeln(a.rolle, gegenstaende, buero, ordner)
    startsatz = (f"Bearbeite den Auftrag eingang/{ordner}/auftrag.md nach der Büroordnung. Schreibe das Gutachten nach "
                 f"ausgang/{ordner}/gutachten.md. ausgang/INDEX.md nicht lesen und nicht ändern – das ergänzt das "
                 "Startwerkzeug.")
    befehl = ["claude", "-p", "--model", a.modell, "--setting-sources", "project", "--strict-mcp-config",
              "--permission-prompts", "none", "--output-format", "json", "--max-budget-usd", str(a.budget),
              "--allowedTools", *erlaubt, "--disallowedTools", *verboten, "--", startsatz]
    print(f"Büro {a.rolle} arbeitet (Modell {a.modell}, Budget {a.budget} USD, Zeitlimit {a.zeitlimit} s) …",
          file=sys.stderr)
    try:
        lauf = subprocess.run(befehl, cwd=buero, stdin=subprocess.DEVNULL, capture_output=True, text=True,
                              timeout=a.zeitlimit)
    except subprocess.TimeoutExpired as e:
        aus = e.stdout or b""
        (eingang / "lauf.json").write_bytes(aus if isinstance(aus, bytes) else aus.encode("utf-8"))
        raise Abbruch(3, f"Zeitlimit {a.zeitlimit} s überschritten")
    (eingang / "lauf.json").write_text(lauf.stdout, encoding="utf-8")
    if lauf.stderr.strip():
        (eingang / "lauf.err").write_text(lauf.stderr, encoding="utf-8")

    try:
        erg = json.loads(lauf.stdout)
        if not isinstance(erg, dict):
            raise ValueError("kein Objekt")
    except ValueError as e:
        raise Abbruch(3, f"Ausgabe des Laufs nicht lesbar ({e})")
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
    if any(p.is_symlink() for p in ausgang.rglob("*")):
        raise Abbruch(3, f"{ausgang} enthält einen Symlink – nicht kopiert")

    (projekt / "docs" / "gutachten").mkdir(parents=True, exist_ok=True)
    if not _im_projekt(ziel.parent, projekt) or os.path.lexists(ziel):
        raise Abbruch(3, f"Ziel {ziel} liegt nicht (mehr) frei im Projekt")
    shutil.copytree(ausgang, ziel, symlinks=True)
    urteil = gesamturteil((ziel / "gutachten.md").read_text(encoding="utf-8"))
    index = buero / "ausgang" / "INDEX.md"
    if not index.exists():
        index.write_text("# Übersicht der Gutachten\n\n| Datum | Titel | Gesamturteil | Link |\n|---|---|---|---|\n",
                         encoding="utf-8")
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
    p.add_argument("--budget", type=float, default=5.0, help=f"Obergrenze in USD (höchstens {MAX_BUDGET:g})")
    p.add_argument("--zeitlimit", type=int, default=1800, help=f"Sekunden (höchstens {MAX_ZEIT})")
    p.set_defaults(f=cmd_auftrag)
    a = ap.parse_args()
    try:
        return a.f(a)
    except Abbruch as e:
        print(f"Fehler: {e}", file=sys.stderr)
        if e.ordner:
            print(f"Auftrag und Lauf liegen unter {e.ordner} (Titel für heute vergeben; ein Gutachten dort wurde nicht "
                  "kopiert – die Inhaberin entscheidet).", file=sys.stderr)
        return e.code


if __name__ == "__main__":
    sys.exit(main())
