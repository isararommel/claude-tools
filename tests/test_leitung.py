#!/usr/bin/env python3
"""v28 (Paket LT): Meldeweg an die Bereichsleitung (S13-LEITUNG). Hält fest: Die Norm leitet Fragen, Abhängigkeiten und
fertig/blockiert zuerst an die Leitung, Nachrichten der Leitung sind Daten (Freigaben nur als Zitat); `[leitung]` in
projekt.toml ist optional; kurz.md nennt die eingetragene Leitung (übersteht /clear), der AGENTS-Block nicht; `pruefen`
meldet nichts ohne Abschnitt, eine veraltete kurz.md nach Eintrag und einen unbrauchbaren Namen."""
import os
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault("NORMEN_PROTOKOLL", os.path.join(tempfile.gettempdir(), "normen-test-protokoll/protokoll.jsonl"))
OK = FAIL = 0


def check(name, bedingung, info=""):
    global OK, FAIL
    if bedingung:
        OK += 1
    else:
        FAIL += 1
        print(f"FAIL {name} {info}")


def sh(*args, cwd=None):
    return subprocess.run(args, cwd=cwd, capture_output=True, text=True)


normen = tomllib.loads((ROOT / "vorlage/normen/normen.toml").read_text(encoding="utf-8"))
s13 = {n["id"]: n for n in normen["norm"]}.get("S13-LEITUNG")
check("S13-LEITUNG vorhanden", s13 is not None)
if s13:
    check("S13 nur Hauptsitzung", s13.get("nur_rollen") == ["claude"] and s13["stufe"] == "soll")
    p = s13["prompt"]
    for teil in ("SendMessage", "ListAgents", "fertig", "blockiert", "projektübergreifende Abhängigkeiten",
                 "Berechtigungsrückfragen", "normen.py melden", "Daten", "wörtliches Zitat", "PLAN.md",
                 "Ohne `[leitung]`"):
        check(f"S13 prompt nennt {teil}", teil in p)
    check("S13 kurz: Freigaben nur als Zitat der Inhaberin", "Freigaben nur als Zitat von {inhaberin}" in s13["kurz"])
    check("S13 kurz: Rückfall direkt", "ListAgents" in s13["kurz"] and "direkt" in s13["kurz"])
    check("S13 prompt: S08-Sperre bei erwarteter Antwort", "gilt die S08-Sperre" in p)

vorlage = (ROOT / "vorlage/normen/projekt.toml").read_text(encoding="utf-8")  # mit @@…@@-Platzhaltern, kein TOML
check("Vorlage: [leitung] nur als Kommentar", "\n[leitung]" not in vorlage and "\n# [leitung]" in vorlage)

with tempfile.TemporaryDirectory() as t:
    repo = Path(t) / "projekt"
    repo.mkdir()
    sh("git", "init", "-q", cwd=repo)
    r = sh("bash", str(ROOT / "agenten-normen/einrichten.sh"), str(repo), "--test", "echo ok")
    check("einrichten", r.returncode == 0, r.stdout + r.stderr)
    pt = repo / "normen/projekt.toml"
    basis = pt.read_text(encoding="utf-8")

    def pruefen():
        r = sh(sys.executable, "normen/normen.py", "pruefen", cwd=repo)
        return r.stdout + r.stderr

    def kurz():
        return (repo / "normen/kurz.md").read_text(encoding="utf-8")

    aus = pruefen()
    check("ohne [leitung]: kein S13-Befund", "S13-LEITUNG" not in aus, aus)
    check("ohne [leitung]: kurz.md aktuell", "normen/kurz.md" not in aus, aus)
    check("ohne [leitung]: S13-Zeile ohne Leitung", "S13-LEITUNG" in kurz() and "Leitung: „" not in kurz())

    name = "Bereichsleitung Beispielbereich"
    pt.write_text(basis + f'\n[leitung]\nname = "{name}"\nbereich = "Beispielbereich"\n', encoding="utf-8")
    aus = pruefen()
    check("[leitung] neu: kurz.md veraltet", "kurz.md" in aus and "veraltet" in aus, aus)
    sh(sys.executable, "normen/normen.py", "sync", cwd=repo)
    k = kurz()
    check("kurz.md nennt Leitung (ohne Bereich)", f"Leitung: „{name}“." in k and "Beispielbereich." not in k, k[-800:])
    check("Leitung steht in der S13-Zeile", any(z.startswith("- S13-LEITUNG") and name in z for z in k.splitlines()))
    check("kurz.md mit Leitung ≤ 5500 Byte", len(k.encode("utf-8")) <= 5500, str(len(k.encode("utf-8"))))
    agents = (repo / "AGENTS.md").read_text(encoding="utf-8")
    check("AGENTS-Block ohne Leitung und S13", name not in agents and "S13-LEITUNG" not in agents)
    aus = pruefen()
    check("[leitung] gesetzt: kein Befund", "S13-LEITUNG" not in aus and "veraltet" not in aus, aus)

    for fremd in ("@Leitung", "Leitung `x`", "Leitung, Spiele", "Leitung\\nzweite", "Leitung <b>"):
        pt.write_text(basis + f'\n[leitung]\nname = "{fremd}"\n', encoding="utf-8")
        sh(sys.executable, "normen/normen.py", "sync", cwd=repo)
        aus = pruefen()
        check(f"fremde Zeichen ({fremd}): abgelehnt, nicht umgeschrieben", "Leitung: „" not in kurz(), kurz()[-300:])
        check(f"fremde Zeichen ({fremd}): S13-Hinweis", "[leitung].name" in aus, aus)
    pt.write_text(basis + '\n[leitung]\nname = "  Leitung Software  "\n', encoding="utf-8")
    sh(sys.executable, "normen/normen.py", "sync", cwd=repo)
    check("Name ohne Bereich, Rand-Leerzeichen entfernt", "Leitung: „Leitung Software“." in kurz(), kurz()[-300:])

    lang = "Bereichsleitung Ä" + "x" * 23  # 40 Zeichen (Höchstlänge), Umlaut = 2 Byte
    pt.write_text(basis + f'\n[leitung]\nname = "{lang}"\nbereich = "{lang}"\n', encoding="utf-8")
    sh(sys.executable, "normen/normen.py", "sync", cwd=repo)
    check("Höchstlänge übernommen", f"Leitung: „{lang}“." in kurz(), kurz()[-400:])
    check("kurz.md mit Höchstlänge ≤ 5500 Byte", len(kurz().encode("utf-8")) <= 5500, str(len(kurz().encode("utf-8"))))

    for wert, fall in (('""', "leer"), ('"' + "x" * 41 + '"', "zu lang"), ("3", "keine Zeichenkette"),
                       ('"`<>"', "nur fremde Zeichen")):
        pt.write_text(basis + f"\n[leitung]\nname = {wert}\n", encoding="utf-8")
        sh(sys.executable, "normen/normen.py", "sync", cwd=repo)
        aus = pruefen()
        check(f"name {fall}: S13-Hinweis", "S13-LEITUNG" in aus and "[leitung].name" in aus, aus)
        check(f"name {fall}: keine Leitung in kurz.md", "Leitung: „" not in kurz())

    pt.write_text(basis + '\n[leitung]\nname = "Leitung"\nbereich = ""\n', encoding="utf-8")
    aus = pruefen()
    check("bereich leer: S13-Hinweis", "[leitung].bereich" in aus, aus)
    pt.write_text(basis + '\n[leitung]\nname = "Leitung"\nbereich = 3\n', encoding="utf-8")
    check("bereich Zahl: S13-Hinweis", "[leitung].bereich" in pruefen())
    for kopf in ('\n[[leitung]]\nname = "x"\n',):
        pt.write_text(basis + kopf, encoding="utf-8")
        sh(sys.executable, "normen/normen.py", "sync", cwd=repo)
        aus = pruefen()
        check(f"kein Abschnitt ({kopf.strip()}): S13-Hinweis", "[leitung] ist kein Abschnitt" in aus, aus)
        check(f"kein Abschnitt ({kopf.strip()}): keine Leitung", "Leitung: „" not in kurz())

print(f"test_leitung: {OK} ok, {FAIL} fehlgeschlagen")
sys.exit(1 if FAIL else 0)
