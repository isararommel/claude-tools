#!/usr/bin/env python3
"""beauftragen.py – QS-Gutachten selbstständig beauftragen (Paket QS-S Stufe 2).

  qs/beauftragen.py auftrag <rolle> --titel <slug> --fragen <datei> --projekt <ordner>
                            [--gegenstand <pfad>]... [--modell sonnet] [--budget 5] [--zeitlimit 1800]

Legt den Auftrag in <qs>/buero-<rolle>/eingang/<datum>-<titel>/ an, startet das Büro mit `claude -p` ohne Rückfragen
(`--permission-prompts none`, nur enge allow-Regeln je Lauf), prüft das Ergebnis und kopiert das Gutachten nach
<projekt>/docs/gutachten/<datum>-<rolle>-<titel>/. QS-Ort aus ~/.config/claude-tools/qs-ort.txt (kein Rückfall).
Exit: 0 Erfolg, 1 Umgebung, 2 Ablehnungen im Lauf, 3 Lauf gescheitert, 64 Aufruf.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

QS_ORT = "~/.config/claude-tools/qs-ort.txt"
SLUG = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
VERBOTENE_ZEICHEN = set("*?[]{}()\\,\"'")


class Abbruch(Exception):
    def __init__(self, code: int, text: str):
        super().__init__(text)
        self.code = code
        self.ordner = ""  # nach dem Anlegen des Auftrags: wo Auftrag und Lauf liegen


def qs_ort(home: Path) -> Path:
    datei = home / ".config" / "claude-tools" / "qs-ort.txt"
    try:
        zeilen = [z.strip() for z in datei.read_text(encoding="utf-8-sig").splitlines() if z.strip()]
    except OSError:
        raise Abbruch(1, f"QS-Ort fehlt: {QS_ORT} anlegen (eine Zeile, absoluter Pfad zum QS-Ordner)")
    if len(zeilen) != 1:
        raise Abbruch(1, f"{QS_ORT}: genau eine nicht leere Zeile erwartet")
    p = Path(os.path.expanduser(zeilen[0]))
    if not p.is_absolute() or not p.is_dir():
        raise Abbruch(1, f"{QS_ORT}: kein absoluter Pfad zu einem Ordner")
    return Path(os.path.realpath(p))


def _zeichen_ok(text: str) -> bool:
    return not any(c.isspace() or ord(c) < 32 or c in VERBOTENE_ZEICHEN for c in text)


def pruefe_gegenstand(roh: str, home: Path, qs: Path) -> Path:
    """Gegenstand → aufgelöster Pfad, der als Leseregel taugt; sonst Abbruch 64."""
    def nein(grund):
        raise Abbruch(64, f"Gegenstand {roh!r} abgelehnt: {grund}")
    if not Path(os.path.expanduser(roh)).is_absolute():
        nein("kein absoluter Pfad")
    if not _zeichen_ok(roh):
        nein("Leer-, Steuer- oder Glob-Zeichen")
    roh_p = Path(os.path.expanduser(roh))
    if not roh_p.exists():
        nein("existiert nicht")
    p = Path(os.path.realpath(roh_p))
    if not _zeichen_ok(str(p)):
        nein(f"aufgelöster Pfad {p} enthält Leer-, Steuer- oder Glob-Zeichen")
    claude = Path(os.path.realpath(home / ".claude"))
    if p == Path("/") or p == home or any(p in x.parents for x in (home, qs, claude)):
        nein("zu weit (Wurzel, Home-Verzeichnis oder ein Vorfahre von Home, QS-Ordner oder ~/.claude)")
    for sperre in (qs, claude, home / ".ssh", home / ".config", home / ".claude.json"):
        s = Path(os.path.realpath(sperre))
        if p == s or s in p.parents:
            nein(f"liegt in gesperrtem Ort {s}")
    return p


def _regelpfad(p: Path) -> str:
    return "//" + str(p).lstrip("/")


def regeln(rolle: str, gegenstaende: list[Path], buero: Path, ordner: str) -> list[str]:
    aus = []
    for g in gegenstaende:
        muster = _regelpfad(g) + ("/**" if g.is_dir() else "")
        aus += [f"Read({muster})", f"Grep({muster})", f"Glob({muster})"]
    ziel = _regelpfad(buero / "ausgang" / ordner) + "/**"
    index = _regelpfad(buero / "ausgang" / "INDEX.md")
    aus += [f"Write({ziel})", f"Edit({ziel})", f"Write({index})", f"Edit({index})"]
    if rolle == "fue":
        aus += ["WebSearch", "WebFetch"]
    return aus


def auftrag_text(titel, gegenstaende, fragen, projekt, ordner):
    pfade = "\n".join(f"  - `{g}`" for g in gegenstaende) if gegenstaende else "  keiner (nur Web)"
    return (f"# Titel: {titel}\n\n## Gegenstand\n- **Pfad oder Unterlage:**\n{pfade}\n- **Commit:** nicht angegeben\n\n"
            f"## Fragestellung\n{fragen.strip()}\n\n## Rahmen\n- **Grenzen:** Lauf ohne Rückfragen über "
            f"qs/beauftragen.py. Lesen nur im Gegenstand, Schreiben nur nach ausgang/{ordner}/ und ausgang/INDEX.md. "
            "Was eine Freigabe bräuchte, ist gesperrt – im Gutachten unter „Nicht geprüft“ nennen.\n\n"
            f"## Einreicher\nProjekt {projekt} (über qs/beauftragen.py)\n")


def gesamturteil(text: str) -> str:
    zeilen = text.splitlines()
    for i, z in enumerate(zeilen):
        if z.strip() == "## Gesamturteil":
            for w in zeilen[i + 1:]:
                if w.strip():
                    return w.strip()
    return "(nicht gefunden)"


def cmd_auftrag(a) -> int:
    home = Path(os.path.realpath(Path.home()))
    if not SLUG.fullmatch(a.rolle):
        raise Abbruch(64, f"Rolle {a.rolle!r} ungültig")
    if not SLUG.fullmatch(a.titel) or len(a.titel) > 60:
        raise Abbruch(64, f"Titel {a.titel!r} ungültig (Kleinbuchstaben, Ziffern, Bindestriche, höchstens 60 Zeichen)")
    if a.budget <= 0 or a.zeitlimit <= 0:
        raise Abbruch(64, "Budget und Zeitlimit müssen größer als 0 sein")
    try:
        fragen = Path(a.fragen).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as e:
        raise Abbruch(64, f"Fragen-Datei nicht lesbar: {e}")
    if not fragen.strip():
        raise Abbruch(64, "Fragen-Datei ist leer")
    if not Path(a.projekt).is_dir():
        raise Abbruch(64, f"Projekt {a.projekt!r} ist kein Ordner")
    projekt = Path(os.path.realpath(a.projekt))
    qs = qs_ort(home)
    buero = qs / f"buero-{a.rolle}"
    if not (buero / ".claude" / "settings.json").is_file():
        raise Abbruch(1, f"Büro {buero} fehlt oder ist nicht eingerichtet (qs/einrichten.sh)")
    if a.rolle == "fue" and a.gegenstand:
        raise Abbruch(64, "F&E arbeitet nur mit Web, ohne Projektzugriff: kein --gegenstand")
    if a.rolle != "fue" and not a.gegenstand:
        raise Abbruch(64, "mindestens ein --gegenstand nötig")
    gegenstaende = [pruefe_gegenstand(g, home, qs) for g in a.gegenstand]
    if shutil.which("claude") is None:
        raise Abbruch(1, "claude nicht im PATH")

    datum = date.today().isoformat()
    ordner = f"{datum}-{a.titel}"
    eingang, ausgang = buero / "eingang" / ordner, buero / "ausgang" / ordner
    ziel = projekt / "docs" / "gutachten" / f"{datum}-{a.rolle}-{a.titel}"
    for p in (eingang, ausgang, ziel):
        if p.exists() or p.is_symlink():
            raise Abbruch(64, f"{p} existiert schon – anderen Titel wählen (nichts wird überschrieben)")

    eingang.mkdir(parents=False, exist_ok=False)
    (eingang / "auftrag.md").write_text(auftrag_text(a.titel, gegenstaende, fragen, projekt, ordner), encoding="utf-8")
    try:
        return _laufen(a, buero, ordner, gegenstaende, ziel)
    except Abbruch as e:
        e.ordner = f"{eingang} und {ausgang}"
        raise


def _laufen(a, buero: Path, ordner: str, gegenstaende: list[Path], ziel: Path) -> int:
    eingang, ausgang = buero / "eingang" / ordner, buero / "ausgang" / ordner
    startsatz = (f"Bearbeite den Auftrag eingang/{ordner}/auftrag.md nach der Büroordnung. Schreibe das Gutachten nach "
                 f"ausgang/{ordner}/gutachten.md und ergänze ausgang/INDEX.md.")
    befehl = ["claude", "-p", "--model", a.modell, "--setting-sources", "project,local", "--strict-mcp-config",
              "--permission-prompts", "none", "--output-format", "json", "--max-budget-usd", str(a.budget),
              "--allowedTools", *regeln(a.rolle, gegenstaende, buero, ordner), "--", startsatz]
    print(f"Büro {a.rolle} arbeitet (Modell {a.modell}, Budget {a.budget} USD, Zeitlimit {a.zeitlimit} s) …",
          file=sys.stderr)
    try:
        lauf = subprocess.run(befehl, cwd=buero, stdin=subprocess.DEVNULL, capture_output=True, text=True,
                              timeout=a.zeitlimit)
    except subprocess.TimeoutExpired as e:
        (eingang / "lauf.json").write_text(e.stdout if isinstance(e.stdout, str) else "", encoding="utf-8")
        raise Abbruch(3, f"Zeitlimit {a.zeitlimit} s überschritten")
    (eingang / "lauf.json").write_text(lauf.stdout, encoding="utf-8")
    if lauf.stderr.strip():
        (eingang / "lauf.err").write_text(lauf.stderr, encoding="utf-8")

    try:
        erg = json.loads(lauf.stdout)
        if not isinstance(erg, dict):
            raise ValueError("kein Objekt")
    except ValueError as e:
        raise Abbruch(3, f"Ausgabe des Laufs nicht lesbar ({e}), siehe {eingang / 'lauf.json'}")
    ablehnungen = erg.get("permission_denials") or []
    if ablehnungen:
        for d in ablehnungen:
            eingabe = d.get("tool_input") or {}
            erster = next(iter(eingabe.values()), "") if isinstance(eingabe, dict) else ""
            print(f"abgelehnt: {d.get('tool_name')} {erster}", file=sys.stderr)
        raise Abbruch(2, f"{len(ablehnungen)} Ablehnung(en) – Ursache als enge Regel beheben, nicht mit mehr Rechten "
                         "wiederholen")
    if lauf.returncode != 0 or erg.get("is_error") or erg.get("subtype") != "success":
        raise Abbruch(3, f"Lauf gescheitert (Exit {lauf.returncode}, {erg.get('subtype')})")
    gutachten = ausgang / "gutachten.md"
    if not gutachten.is_file() or gutachten.is_symlink() or not gutachten.read_text(encoding="utf-8").strip():
        raise Abbruch(3, f"kein Gutachten unter {gutachten}")
    if any(p.is_symlink() for p in ausgang.rglob("*")):
        raise Abbruch(3, f"{ausgang} enthält einen Symlink – nicht kopiert")

    ziel.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(ausgang, ziel, symlinks=True)
    print(f"Gutachten: {ziel / 'gutachten.md'}")
    print(f"Gesamturteil: {gesamturteil((ziel / 'gutachten.md').read_text(encoding='utf-8'))}")
    print(f"Kosten: {erg.get('total_cost_usd')} USD")
    return 0


class _Parser(argparse.ArgumentParser):
    def error(self, message):  # argparse nähme Exit 2 – das heißt hier „Ablehnungen im Lauf“
        self.print_usage(sys.stderr)
        print(f"Fehler: {message}", file=sys.stderr)
        sys.exit(64)


def main() -> int:
    ap = _Parser(description="QS-Gutachten selbstständig beauftragen")
    sub = ap.add_subparsers(dest="cmd", required=True, parser_class=_Parser)
    p = sub.add_parser("auftrag", help="Auftrag einreichen, Büro ohne Rückfragen laufen lassen, Gutachten kopieren")
    p.add_argument("rolle")
    p.add_argument("--titel", required=True)
    p.add_argument("--fragen", required=True, help="Textdatei mit den nummerierten Fragen")
    p.add_argument("--projekt", required=True, help="Projektordner, in dessen docs/gutachten/ das Ergebnis kommt")
    p.add_argument("--gegenstand", action="append", default=[], help="absoluter Pfad (mehrfach); nicht bei fue")
    p.add_argument("--modell", default="sonnet")
    p.add_argument("--budget", type=float, default=5.0, help="Obergrenze in USD")
    p.add_argument("--zeitlimit", type=int, default=1800, help="Sekunden")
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
