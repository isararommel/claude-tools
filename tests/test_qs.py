#!/usr/bin/env python3
"""Tests für qs/einrichten.sh: erzeugt aus den Quell-Vorlagen in qs/ ein QS-Projekt mit je Rolle einem Gutachter-Büro
(und mit --benutzer-agents Sub-Agenten) in einem Temp-Ordner mit Temp-HOME – das echte ~/.claude bleibt unberührt.
Das Skript überschreibt nichts: unveränderte Zieldateien bleiben, abweichende landen als <datei>.vorlage daneben."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKRIPT = ROOT / "qs" / "einrichten.sh"
GUTACHTEN = (ROOT / "qs" / "gutachten-format.md").read_text(encoding="utf-8").strip()
SCHLUESSEL = ("name", "titel", "description", "tools-buero", "tools-gutachter")
OK = FAIL = 0
ENV = {}


def check(name, bedingung, info=""):
    global OK, FAIL
    if bedingung:
        OK += 1
    else:
        FAIL += 1
        print(f"FAIL {name} {info}")


def kopf(pfad):  # YAML-Kopf einer Rollen-Quelle per Text-Zerlegung (wie im Skript)
    zeilen = pfad.read_text(encoding="utf-8").split("\n")
    werte, rollentext = {}, ""
    if zeilen and zeilen[0].strip() == "---" and "---" in zeilen[1:]:
        ende = zeilen.index("---", 1)
        for zeile in zeilen[1:ende]:
            schluessel, _, wert = zeile.partition(":")
            werte[schluessel.strip()] = wert.strip()
        rollentext = "\n".join(zeilen[ende + 1:]).strip()
    return werte, rollentext


def agent_kopf(text):  # Kopf (zwischen ---) einer erzeugten Agent-Datei
    zeilen = text.split("\n")
    ende = zeilen.index("---", 1)
    werte = {}
    for zeile in zeilen[1:ende]:
        schluessel, _, wert = zeile.partition(":")
        werte[schluessel.strip()] = wert.strip()
    return werte


CHROME = {"mcp__claude-in-chrome__" + w for w in (
    "tabs_context_mcp", "tabs_create_mcp", "tabs_close_mcp", "navigate", "computer", "read_page", "find",
    "get_page_text", "read_console_messages")}
ERLAUBT_GUTACHTER = {"Read", "Grep", "Glob", "WebSearch", "WebFetch"} | CHROME
ERLAUBT_BUERO = ERLAUBT_GUTACHTER | {"Write", "Edit"}


def erlaubt(werkzeug, liste):  # Erlaubnisliste wie im Skript (Chrome-Werkzeuge namentlich)
    return werkzeug.strip() in liste


def lauf(*argumente):
    return subprocess.run(["bash", str(SKRIPT)] + [str(a) for a in argumente],
                          capture_output=True, text=True, env=ENV)


SANDBOX = Path(tempfile.mkdtemp())
try:
    HOME = SANDBOX / "home"  # Temp-HOME für den Skriptaufruf – nie das echte ~/.claude berühren
    ZIEL = SANDBOX / "qs-ziel"
    HOME.mkdir()
    ZIEL.mkdir()
    HEIM = os.path.realpath(HOME)  # physisch auflösen – das Skript löst Pfade ebenfalls physisch auf (pwd -P)
    Z = Path(os.path.realpath(ZIEL))
    ENV.update(dict(os.environ, HOME=HEIM))

    daten = []  # [(name, kopf-werte, rollentext)] alphabetisch nach Rollen-Datei
    for pfad in sorted((ROOT / "qs" / "rollen").glob("*.md")):
        werte, rollentext = kopf(pfad)
        check(f"Quell-Kopf vollständig ({pfad.name})", all(s in werte for s in SCHLUESSEL), str(werte))
        check(f"tools-buero nur aus der Erlaubnisliste ({pfad.name})",
              all(erlaubt(t, ERLAUBT_BUERO) for t in werte.get("tools-buero", "").split(",")),
              werte.get("tools-buero", ""))
        check(f"tools-gutachter nur aus der Erlaubnisliste ({pfad.name})",
              all(erlaubt(t, ERLAUBT_GUTACHTER) for t in werte.get("tools-gutachter", "").split(",")),
              werte.get("tools-gutachter", ""))
        if "name" in werte:
            daten.append((werte["name"], werte, rollentext))
    namen = [d[0] for d in daten]

    # 1. Lauf mit --benutzer-agents
    r1 = lauf(ZIEL, "--benutzer-agents")
    check("1. Lauf --benutzer-agents: Exit 0", r1.returncode == 0, r1.stdout + r1.stderr)
    for name, _, _ in daten:
        B = Z / f"buero-{name}"
        for pfad in (B / "eingang" / ".gitkeep", B / "ausgang" / ".gitkeep", B / "CLAUDE.md", B / "auftrag-vorlage.md",
                     B / ".claude" / "settings.json", B / ".claude" / "agents" / f"{name}.md"):
            check(f"1. Lauf erzeugt {pfad.name} ({name})", pfad.is_file(), str(pfad))
        check(f"1. Lauf installiert Sub-Agent ({name})",
              (Path(HEIM) / ".claude" / "agents" / f"gutachter-{name}.md").is_file())

    # Büro-Einstellungen
    for name, _, _ in daten:
        pfad = Z / f"buero-{name}" / ".claude" / "settings.json"
        einstellungen = {}
        try:
            einstellungen = json.loads(pfad.read_text(encoding="utf-8"))
            check(f"settings.json ist JSON ({name})", True)
        except ValueError as fehler:
            check(f"settings.json ist JSON ({name})", False, str(fehler))
        check(f"agent = Rolle ({name})", einstellungen.get("agent") == name, str(einstellungen.get("agent")))
        check(f"autoMemoryEnabled false ({name})",
              einstellungen.get("autoMemoryEnabled") is False, str(einstellungen.get("autoMemoryEnabled")))
        check(f"blockWritesOutsideWorkingDirectories true ({name})",
              (einstellungen.get("permissions") or {}).get("blockWritesOutsideWorkingDirectories") is True,
              str(einstellungen.get("permissions")))
        ausschluss = einstellungen.get("claudeMdExcludes") or []
        for eintrag in (f"{HEIM}/.claude/CLAUDE.md", f"{Z}/CLAUDE.md", "/CLAUDE.md",
                        f"{Z}/buero-{name}/eingang/**/CLAUDE.md", f"{HEIM}/.claude/rules/**", f"{Z}/.claude/rules/**"):
            check(f"claudeMdExcludes enthält {eintrag}", eintrag in ausschluss, str(ausschluss))
        rechte = einstellungen.get("permissions") or {}
        check(f"disableBypassPermissionsMode ({name})", rechte.get("disableBypassPermissionsMode") == "disable",
              str(rechte))
        sperren = rechte.get("deny") or []
        B = f"{Z}/buero-{name}"
        soll = [f"Edit(/{B}/CLAUDE.md)", f"Edit(/{B}/CLAUDE.local.md)", f"Edit(/{B}/auftrag-vorlage.md)",
                f"Edit(/{B}/.mcp.json)", f"Edit(/{B}/.claude/**)", f"Edit(/{B}/eingang/**)", "Edit(~/.claude/**)",
                "Edit(~/.claude.json)", "Bash", "Agent", "NotebookEdit"]
        # normen-ausnahme: N02-TESTS-SIND-TABU – ersetzt die Einzelprüfung „deny enthält …“ durch den strengeren exakten Vergleich (Zweit-Review 02.12.)
        check(f"deny genau wie vorgesehen ({name})", sorted(sperren) == sorted(soll), str(sperren))
        check(f"deny-Pfade absolut mit // ({name})",
              all(s.startswith(("Edit(//", "Edit(~/")) for s in sperren if s.startswith("Edit(")), str(sperren))

    # Büro-Agent
    for name, werte, _ in daten:
        inhalt = (Z / f"buero-{name}" / ".claude" / "agents" / f"{name}.md").read_text(encoding="utf-8")
        k = agent_kopf(inhalt)
        check(f"Büro-Agent name ({name})", k.get("name") == name, str(k.get("name")))
        check(f"Büro-Agent tools ({name})", k.get("tools") == werte.get("tools-buero"), str(k.get("tools")))
        check(f"Büro-Agent ohne omitClaudeMd ({name})", "omitClaudeMd" not in k, str(k))
        check(f"Büro-Agent mit Gutachten-Format ({name})", GUTACHTEN in inhalt)

    # Sub-Agent im Temp-HOME
    for name, werte, rollentext in daten:
        inhalt = (Path(HEIM) / ".claude" / "agents" / f"gutachter-{name}.md").read_text(encoding="utf-8")
        k = agent_kopf(inhalt)
        check(f"Sub-Agent name ({name})", k.get("name") == f"gutachter-{name}", str(k.get("name")))
        check(f"Sub-Agent omitClaudeMd ({name})", k.get("omitClaudeMd") == "true", str(k.get("omitClaudeMd")))
        # Entscheidung der Inhaberin 07.12.: das Modell legt der Aufruf fest, nicht die Agent-Datei
        check(f"Sub-Agent ohne festes Modell ({name})", "model" not in k, str(k.get("model")))
        check(f"Sub-Agent tools ({name})", k.get("tools") == werte.get("tools-gutachter"), str(k.get("tools")))
        check(f"Sub-Agent nur Werkzeuge aus der Erlaubnisliste ({name})",
              all(erlaubt(t, ERLAUBT_GUTACHTER) for t in k.get("tools", "").split(",")), str(k.get("tools")))
        einleitung = inhalt.split(rollentext, 1)[0] if rollentext else inhalt
        check(f"Sub-Agent Einleitung mit advisor ({name})", "advisor" in einleitung, einleitung[:80])
        check(f"Sub-Agent mit Gutachten-Format ({name})", GUTACHTEN in inhalt)

    # Keine Platzhalter in irgendeiner erzeugten Datei
    reste = [str(p) for p in list(Z.rglob("*")) + list(Path(HEIM).rglob("*"))
             if p.is_file() and "@@" in p.read_text(encoding="utf-8")]
    check("Kein @@ in erzeugten Dateien", not reste, str(reste))

    # 2. Lauf: alles vorhanden, keine .vorlage
    r2 = lauf(ZIEL, "--benutzer-agents")
    check("2. Lauf: Exit 0", r2.returncode == 0, r2.stdout + r2.stderr)
    check("2. Lauf: nur vorhanden-Zeilen",
          "  vorhanden  " in r2.stdout and "  neu        " not in r2.stdout and "  abweichend " not in r2.stdout,
          r2.stdout)
    vorlagen = list(Z.rglob("*.vorlage")) + list(Path(HEIM).rglob("*.vorlage"))
    check("2. Lauf: keine .vorlage", not vorlagen, str(vorlagen))

    # 3. Lauf nach Änderung einer Büro-CLAUDE.md
    if namen:
        geaendert = Z / f"buero-{namen[0]}" / "CLAUDE.md"
        soll = geaendert.read_text(encoding="utf-8")
        geaendert.write_text(soll + "\nFür den Test geändert.\n", encoding="utf-8")
        r3 = lauf(ZIEL, "--benutzer-agents")
        # Entscheidung der Inhaberin 02.12.: abweichende Datei → Meldung „Entscheidung nötig“ und Exit 3 (vorher 0)
        check("3. Lauf: Exit 3", r3.returncode == 3, r3.stdout + r3.stderr)
        check("3. Lauf: abweichend gemeldet", "  abweichend " in r3.stdout, r3.stdout)
        check("3. Lauf: Block Entscheidung nötig mit beiden Wegen",
              "Entscheidung nötig" in r3.stdout and "übernehmen:" in r3.stdout and "behalten:" in r3.stdout
              and str(geaendert) in r3.stdout.split("Entscheidung nötig", 1)[-1], r3.stdout)
        vorlage = Path(str(geaendert) + ".vorlage")
        check("3. Lauf: .vorlage entstanden", vorlage.is_file(), str(vorlage))
        check("3. Lauf: veränderte Datei unverändert",
              geaendert.read_text(encoding="utf-8") == soll + "\nFür den Test geändert.\n")
        check("3. Lauf: .vorlage mit erzeugter Fassung",
              vorlage.is_file() and vorlage.read_text(encoding="utf-8") == soll)

        # 4. Lauf: offene .vorlage → Abbruch vor dem Schreiben, .vorlage bleibt
        vorlage.write_text("Stand der Inhaberin\n", encoding="utf-8")
        fehlt = Z / f"buero-{namen[0]}" / "ausgang" / ".gitkeep"
        fehlt.unlink()
        r4 = lauf(ZIEL, "--benutzer-agents")
        check("4. Lauf offene .vorlage: Exit 1 mit Meldung",
              r4.returncode == 1 and "früheren Lauf" in r4.stderr, r4.stdout + r4.stderr)
        check("4. Lauf: .vorlage nicht überschrieben", vorlage.read_text(encoding="utf-8") == "Stand der Inhaberin\n")
        check("4. Lauf: nichts geschrieben", not fehlt.exists())

    # Aufruf ohne Ziel bzw. mit nicht vorhandenem Ziel
    check("Aufruf ohne Ziel: Exit 64", lauf().returncode == 64)
    check("Aufruf mit fehlendem Ziel: Exit 64", lauf(SANDBOX / "gibt-es-nicht").returncode == 64)
    r = lauf(ZIEL, SANDBOX)
    check("Zwei Ziele: Exit 64", r.returncode == 64 and "Nur ein Ziel erlaubt" in r.stderr, r.stderr)

    # Abbrüche bei fehlerhaften Rollen-Quellen: Kopie von qs/, frisches Ziel und HOME, nichts darf entstehen
    def kopie_lauf(nr, aendern):
        basis = SANDBOX / f"kopie-{nr}"
        shutil.copytree(ROOT / "qs", basis / "qs")
        ziel, heim = basis / "ziel", basis / "home"
        ziel.mkdir()
        heim.mkdir()
        aendern(basis / "qs" / "rollen")
        r = subprocess.run(["bash", str(basis / "qs" / "einrichten.sh"), str(ziel), "--benutzer-agents"],
                           capture_output=True, text=True, env=dict(ENV, HOME=str(heim)))
        return r, not any(ziel.iterdir()) and not any(heim.iterdir())

    def kopf_setzen(schluessel, wert):
        def aendern(rollen):
            pfad = sorted(rollen.glob("*.md"))[0]
            zeilen = pfad.read_text(encoding="utf-8").split("\n")
            pfad.write_text("\n".join(f"{schluessel}: {wert}" if z.startswith(f"{schluessel}:") else z
                                      for z in zeilen), encoding="utf-8")
        return aendern

    def doppelt(rollen):
        quelle = sorted(rollen.glob("*.md"))[0]
        shutil.copy(quelle, rollen / "zz-doppelt.md")

    faelle = [("name x/../boese", kopf_setzen("name", "x/../boese"), "ungültig oder doppelt"),
              ("name Gross", kopf_setzen("name", "Gross"), "ungültig oder doppelt"),
              ("name doppelt", doppelt, "ungültig oder doppelt"),
              ("tools-buero mit Bash", kopf_setzen("tools-buero", "Read, Bash"), "nicht erlaubt"),
              ("tools-buero mit Agent", kopf_setzen("tools-buero", "Read, Agent"), "nicht erlaubt"),
              ("tools-gutachter mit Write", kopf_setzen("tools-gutachter", "Read, Write"), "nicht erlaubt"),
              ("tools-gutachter mit Edit", kopf_setzen("tools-gutachter", "Read, Edit"), "nicht erlaubt"),
              ("tools-buero mit Bash(git:*)", kopf_setzen("tools-buero", "Read, Bash(git:*)"), "nicht erlaubt"),
              ("tools-buero mit Task", kopf_setzen("tools-buero", "Read, Task"), "nicht erlaubt"),
              ("tools-gutachter mit NotebookEdit", kopf_setzen("tools-gutachter", "Read, NotebookEdit"), "nicht erlaubt"),
              ("tools-gutachter mit Chrome-Klammer", kopf_setzen("tools-gutachter", "Read, mcp__claude-in-chrome__x(y)"),
               "nicht erlaubt"),
              ("tools-buero mit javascript_tool",
               kopf_setzen("tools-buero", "Read, mcp__claude-in-chrome__javascript_tool"), "nicht erlaubt"),
              ("tools-gutachter mit file_upload",
               kopf_setzen("tools-gutachter", "Read, mcp__claude-in-chrome__file_upload"), "nicht erlaubt"),
              ("tools-buero mit fremdem MCP", kopf_setzen("tools-buero", "Read, mcp__filesystem__write_file"),
               "nicht erlaubt")]
    for nr, (titel, aendern, meldung) in enumerate(faelle):
        r, leer = kopie_lauf(nr, aendern)
        check(f"Rolle {titel}: Exit 1 mit Meldung",
              r.returncode == 1 and r.stderr.startswith("Fehler:") and meldung in r.stderr, r.stderr)
        check(f"Rolle {titel}: nichts geschrieben", leer)

    # Symlink bzw. Verzeichnis an einem Zielpfad: Abbruch vor dem ersten Schreiben
    if namen:
        for art in ("symlink", "verzeichnis"):
            ziel = SANDBOX / f"ziel-{art}"
            buero = ziel / f"buero-{namen[0]}"
            buero.mkdir(parents=True)
            aussen = SANDBOX / f"aussen-{art}.txt"
            aussen.write_text("unverändert", encoding="utf-8")
            if art == "symlink":
                (buero / "CLAUDE.md").symlink_to(aussen)
            else:
                (buero / "CLAUDE.md").mkdir()
            r = lauf(ziel)
            check(f"Zielpfad {art}: Exit 1 mit Meldung",
                  r.returncode == 1 and "Symlink oder Verzeichnis" in r.stderr, r.stderr)
            check(f"Zielpfad {art}: Datei außerhalb unverändert",
                  aussen.read_text(encoding="utf-8") == "unverändert")
            check(f"Zielpfad {art}: nichts geschrieben",
                  sorted(p.name for p in ziel.rglob("*")) == sorted([buero.name, "CLAUDE.md"]),
                  str(list(ziel.rglob("*"))))

        # Büro-Ordner selbst ist ein Symlink nach außen: Abbruch, außen entsteht nichts
        ziel = SANDBOX / "ziel-elternlink"
        ziel.mkdir()
        aussen = SANDBOX / "aussen-ordner"
        aussen.mkdir()
        (ziel / f"buero-{namen[0]}").symlink_to(aussen)
        r = lauf(ziel)
        check("Elternordner Symlink: Exit 1 mit Meldung", r.returncode == 1 and "ist ein Symlink" in r.stderr, r.stderr)
        check("Elternordner Symlink: außen nichts geschrieben", not any(aussen.iterdir()), str(list(aussen.iterdir())))
finally:
    shutil.rmtree(SANDBOX)

print(f"test_qs: {OK} ok, {FAIL} fehlgeschlagen")
sys.exit(1 if FAIL else 0)
