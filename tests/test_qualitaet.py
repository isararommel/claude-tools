#!/usr/bin/env python3
"""Tests für Paket CQ: Qualitätstor N12 (`normen.py qualitaet fix|check|werkzeuge`, Hook-Antworten für Claude, Vibe und
Gemini, Stop), Schreibschutz für Manifeste/Lockfiles/Prüfkonfiguration (`konfig-aendern`) und die Liste neuer
Abhängigkeiten in `pruefen --diff` (N05). Linter werden durch Stellvertreter-Skripte in einem eigenen PATH ersetzt –
die Tests brauchen keine installierten Werkzeuge."""
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault("NORMEN_PROTOKOLL", os.path.join(tempfile.gettempdir(), "normen-test-protokoll/protokoll.jsonl"))  # v18: Hooks der Tests nie ins echte Protokoll
VORLAGE = ROOT / "agenten-normen"   # einrichten.sh
QUELLE = ROOT / "vorlage"           # v24: Projektbaum (Normen, Hooks, Sets)
OK = FAIL = 0


def check(name, bedingung, info=""):
    global OK, FAIL
    if bedingung:
        OK += 1
    else:
        FAIL += 1
        print(f"FAIL {name} {info[:600]}")


def sh(*args, cwd=None, eingabe=None, env=None):
    return subprocess.run(args, cwd=cwd, input=eingabe, capture_output=True, text=True, env=env)


def projekt(t: Path) -> tuple[Path, Path, dict]:
    """Eingerichtetes Wegwerf-Projekt mit Stellvertretern für ruff (rot, wenn die Datei bzw. der Ordner QFEHLERQ enthält) und ty."""
    repo, binz = t / "proj", t / "bin"
    repo.mkdir()
    binz.mkdir()
    sh("git", "init", "-q", "-b", "main", cwd=repo)
    sh("git", "config", "user.email", "test@example.org", cwd=repo)
    sh("git", "config", "user.name", "Test", cwd=repo)
    r = sh("bash", str(VORLAGE / "einrichten.sh"), str(repo), "--test", "true")
    check("einrichten", r.returncode == 0, r.stdout + r.stderr)
    check("einrichten kopiert sets.toml", (repo / "normen/qualitaet/sets.toml").read_bytes()
          == (QUELLE / "normen/qualitaet/sets.toml").read_bytes())
    check("einrichten kopiert qualitaet.mk", (repo / "normen/qualitaet/qualitaet.mk").exists())
    herkunft = tomllib.loads((repo / "normen/herkunft.toml").read_text())
    check("herkunft kennt sets.toml", "normen/qualitaet/sets.toml" in herkunft["dateien"])
    (binz / "ruff").write_text(f'#!/bin/sh\necho "ruff $*" >> "{binz}/aufrufe.log"\n'
                               'for a in "$@"; do if [ -e "$a" ] && grep -rq QFEHLERQ "$a"; then '
                               'echo "a.py:1:1: E999 Fehler"; exit 1; fi; done\n'
                               'echo "ruff 0.17.6"\nexit 0\n')
    (binz / "ty").write_text('#!/bin/sh\necho "ty 1.2.0"\nexit 0\n')
    for b in binz.iterdir():
        b.chmod(0o755)
    env = {**os.environ, "PATH": f"{binz}:/usr/bin:/bin"}
    (repo / "a.py").write_text("x = 1\n")
    (repo / "package.json").write_text(json.dumps({"dependencies": {"alt": "1"}}))
    sh("git", "add", "-A", cwd=repo)
    sh("git", "commit", "-qm", "init", "--no-verify", cwd=repo)
    return repo, binz, env


def lauf(repo, env, *args, eingabe=None):
    r = sh(sys.executable, "normen/normen.py", *args, cwd=repo, eingabe=eingabe, env=env)
    return r.returncode, (r.stdout + r.stderr).strip()


def _schutz_passt(name: str) -> bool:
    """Passt der Dateiname auf die Vorgabe QUALITAET_KONFIG der Quelle (wie `passt` im Hook)?"""
    spec = importlib.util.spec_from_file_location("normen_quelle", QUELLE / "normen/normen.py")
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return any(modul.passt(name, g) for g in modul.QUALITAET_KONFIG)


def js(o: str) -> dict:
    """Hook-Antwort als JSON; keine/kaputte Ausgabe → {} (der jeweilige check schlägt dann mit der Ausgabe fehl)."""
    try:
        d = json.loads(o)
    except json.JSONDecodeError:
        return {}
    return d if isinstance(d, dict) else {}


def aktivieren(repo, zeilen='sprachen = ["python"]'):
    p = repo / "normen/projekt.toml"
    p.write_text(p.read_text() + f"\n[qualitaet]\n{zeilen}\n")


def test_inaktiv(t):
    repo, _, env = projekt(t)
    c, o = lauf(repo, env, "qualitaet", "check")
    check("inaktiv: check grün mit Hinweis", c == 0 and "keine Sprachen" in o, o)
    c, o = lauf(repo, env, "qualitaet", "fix", "--werkzeug", "claude",
                eingabe=json.dumps({"tool_input": {"file_path": str(repo / "a.py")}, "cwd": str(repo)}))
    check("inaktiv: Edit-Hook stumm", c == 0 and o == "", o)
    c, o = lauf(repo, env, "hook", "--rolle", "claude", "--werkzeug", "claude",
                eingabe=json.dumps({"tool_name": "Edit", "tool_input": {"file_path": "package.json"}, "cwd": str(repo)}))
    check("inaktiv: kein Schreibschutz", o == "", o)


def test_fix_check(t):
    repo, binz, env = projekt(t)
    aktivieren(repo)
    c, o = lauf(repo, env, "qualitaet", "fix", "a.py")
    check("fix grün", c == 0 and o == "", o)
    (repo / "a.py").write_text("QFEHLERQ\n")
    c, o = lauf(repo, env, "qualitaet", "fix", "a.py")
    check("fix rot (make)", c == 1 and "E999" in o and "N12-QUALITAETSTOR" in o, o)
    c, o = lauf(repo, env, "qualitaet", "fix", "--werkzeug", "claude",
                eingabe=json.dumps({"tool_input": {"file_path": str(repo / "a.py")}, "cwd": str(repo)}))
    check("fix claude: decision block", c == 0 and js(o).get("decision") == "block", o)
    c, o = lauf(repo, env, "qualitaet", "fix", "--werkzeug", "vibe",
                eingabe=json.dumps({"tool_input": {"path": "a.py"}, "cwd": str(repo), "tool_status": "success"}))
    check("fix vibe: additional_context", c == 0 and "E999" in js(o).get("hook_specific_output", {}).get("additional_context", ""), o)
    c, o = lauf(repo, env, "qualitaet", "fix", "--werkzeug", "vibe",
                eingabe=json.dumps({"tool_input": {"path": "a.py"}, "cwd": str(repo), "tool_status": "failure"}))
    check("fix vibe: fehlgeschlagenes Werkzeug → nichts", c == 0 and o == "", o)
    c, o = lauf(repo, env, "qualitaet", "fix", "--werkzeug", "gemini",
                eingabe=json.dumps({"tool_input": {"file_path": "a.py"}, "cwd": str(repo)}))
    check("fix gemini: Exit 2 und Grund auf stderr", c == 2 and "E999" in o, o)
    c, o = lauf(repo, env, "qualitaet", "fix", "--werkzeug", "claude",
                eingabe=json.dumps({"tool_input": {"file_path": "/etc/hosts"}, "cwd": str(repo)}))
    check("fix außerhalb des Projekts: nichts", c == 0 and o == "", o)
    c, o = lauf(repo, env, "qualitaet", "fix", "README.md")
    check("fix fremde Sprache: nichts", c == 0 and o == "", o)
    for n in (1, 2, 3):
        c, o = lauf(repo, env, "qualitaet", "check", "--werkzeug", "vibe", eingabe=json.dumps({"session_id": f"s-{t.name}"}))
        antwort = js(o)
        if n <= 2:
            check(f"check vibe {n}: Turn wiederholen", antwort.get("decision") == "deny" and "E999" in antwort.get("reason", ""), o)
        else:
            check("check vibe 3: durchlassen", antwort and "decision" not in antwort, o)
    c, o = lauf(repo, env, "stop", eingabe="{}")
    check("stop blockiert mit N12", c == 0 and js(o).get("decision") == "block" and "N12" in js(o).get("reason", ""), o)
    (binz / "ty").unlink()
    c, o = lauf(repo, env, "qualitaet", "check")
    check("fehlendes Werkzeug = Fehler (nicht installieren)", c == 1 and "`ty` fehlt" in o and "nicht selbst installieren" in o, o)
    c, o = lauf(repo, env, "qualitaet", "werkzeuge")
    check("werkzeuge: ruff ok, ty fehlt", c == 1 and "ok" in o and "fehlt" in o, o)


def test_konfiguration(t):
    repo, _, env = projekt(t)
    aktivieren(repo, 'sprachen = ["kobol"]')
    c, o = lauf(repo, env, "qualitaet", "check")
    check("unbekanntes Set = Fehler", c == 1 and "unbekanntes Set" in o, o)
    p = repo / "normen/projekt.toml"
    p.write_text(p.read_text().replace('sprachen = ["kobol"]', 'sprachen = ["python"]\nzusatz = ["jscpd"]'))
    c, o = lauf(repo, env, "qualitaet", "check")
    check("Zusatz uebergreifend erlaubt, Werkzeug fehlt", c == 1 and ("`pnpm` fehlt" in o or "`jscpd` fehlt" in o), o)
    p.write_text(p.read_text().replace('zusatz = ["jscpd"]', 'zusatz = ["oxlint"]'))
    c, o = lauf(repo, env, "qualitaet", "check")
    check("Zusatz eines inaktiven Sets = Fehler", c == 1 and "nicht aktiv" in o, o)
    daten = tomllib.loads((QUELLE / "normen/qualitaet/sets.toml").read_text())
    for name, s in daten["set"].items():
        for w in s.get("werkzeuge", []):
            check(f"sets.toml: Werkzeug {w} ({name}) gepinnt", "version" in daten["werkzeug"].get(w, {}))
    for name, z in daten["zusatz"].items():
        check(f"sets.toml: Zusatz {name} hat bekanntes Set", z.get("set") in daten["set"])
    vorlagen = QUELLE / "normen/qualitaet/vorlagen"
    genannt = {v for s in daten["set"].values() for v in s.get("vorlagen", [])}
    vorhanden = {p.name.removesuffix(".vorlage") for p in vorlagen.glob("*.vorlage")} | \
                {p.name.removesuffix(".vorlage") for p in vorlagen.glob(".*.vorlage")}
    check("Vorlagen = in sets.toml genannte", genannt == vorhanden, f"{sorted(genannt ^ vorhanden)}")
    for name in sorted(vorhanden):
        text = (vorlagen / f"{name}.vorlage").read_text(encoding="utf-8")
        try:
            if name.endswith(".json"):
                json.loads(text)
            elif name.endswith(".toml"):
                tomllib.loads(text)
            gueltig = True
        except ValueError:
            gueltig = False
        check(f"Vorlage {name} gültig", gueltig)
        check(f"Vorlage {name} nicht schreibgeschützt (Name ≠ Zielname)", not _schutz_passt(name + ".vorlage"))
    repo = t / "proj"
    check("einrichten kopiert Vorlagen", sorted(p.name for p in (repo / "normen/qualitaet/vorlagen").iterdir())
          == sorted(p.name for p in vorlagen.iterdir()))


def test_schreibschutz(t):
    repo, _, env = projekt(t)
    aktivieren(repo)
    faelle = [("claude", "Edit", {"file_path": "package.json"}, "ask"),
              ("claude", "Write", {"file_path": "biome.json"}, "ask"),
              ("claude", "Write", {"file_path": "web/tsconfig.app.json"}, "ask"),
              ("claude", "Write", {"file_path": ".github/workflows/ci.yml"}, "ask"),
              ("claude", "Bash", {"command": "echo x > pyproject.toml"}, "ask"),
              ("claude", "Write", {"file_path": "docs/biome.json.vorlage"}, "frei"),
              ("claude", "Edit", {"file_path": "a.py"}, "frei"),
              ("claude", "Edit", {"file_path": "Makefile"}, "frei")]
    for rolle, tool, inp, soll in faelle:
        c, o = lauf(repo, env, "hook", "--rolle", rolle, "--werkzeug", "claude",
                    eingabe=json.dumps({"tool_name": tool, "tool_input": inp, "cwd": str(repo)}))
        if soll == "ask":
            check(f"Schreibschutz {tool} {inp}: fragen", "N12" in o and '"ask"' in o, o)
        else:
            check(f"{tool} {inp}: kein N12", "N12" not in o, o)
    sh(sys.executable, "normen/normen.py", "auftrag", "--rolle", "mistral-team", "--dateien", "package.json", cwd=repo, env=env)
    c, o = lauf(repo, env, "hook", "--rolle", "mistral-team", "--werkzeug", "vibe",
                eingabe=json.dumps({"tool_name": "write_file", "tool_input": {"path": "package.json"}, "cwd": str(repo)}))
    check("Team: Manifest auch mit Auftrag gesperrt", "N12" in o and '"deny"' in o, o)


def test_abhaengigkeiten(t):
    repo, _, env = projekt(t)
    (repo / "package.json").write_text(json.dumps({"dependencies": {"alt": "1", "neu-paket": "2"}, "devDependencies": {"dev-x": "1"}}))
    (repo / "requirements.txt").write_text("requests==2.0  # Kommentar\n-r andere.txt\n")
    (repo / "pyproject.toml").write_text('[project]\ndependencies = ["Foo_Bar>=1"]\n'
                                         '[dependency-groups]\ndev = ["ruff==0.17.6", {include-group = "x"}]\n')
    (repo / "Package.swift").write_text('let p = Package(dependencies: [.package(url: "https://example.org/x.git", from: "1.0.0")])\n')
    c, o = lauf(repo, env, "pruefen", "--diff")
    for erwartet in ("neu-paket", "dev-x", "requests", "foo-bar", "ruff", "https://example.org/x.git"):
        check(f"neue Abhängigkeit {erwartet}", erwartet in o and "N05-KEINE-NEUEN-PAKETE" in o, o)
    check("bekannte Abhängigkeit nicht gemeldet", "alt," not in o and ": alt " not in o, o)
    check("neue Abhängigkeiten nur Hinweis", " fehler: neue Abh" not in o, o)
    sh("git", "add", "package.json", cwd=repo)
    c, o = lauf(repo, env, "pruefen", "--staged")
    check("staged: neue Abhängigkeit", "neu-paket" in o, o)
    (repo / "package.json").write_text("{kaputt")
    c, o = lauf(repo, env, "pruefen", "--diff")
    check("kaputtes Manifest: Hinweis statt Absturz", "nicht lesbar" in o, o)


def protokoll_stubs(binz: Path, namen: list[str]) -> Path:
    """Stellvertreter, die ihren Aufruf nach $binz/aufrufe.log schreiben (grün); pnpm/uv reichen an das Werkzeug durch."""
    log = binz / "aufrufe.log"
    for n in namen:
        (binz / n).write_text(f'#!/bin/sh\necho "{n} $*" >> "{log}"\nexit 0\n')
        (binz / n).chmod(0o755)
    (binz / "pnpm").write_text('#!/bin/sh\nshift\nexec "$@"\n')        # pnpm exec WERKZEUG …
    (binz / "uv").write_text('#!/bin/sh\necho "uv $1 $2" >> "' + str(log) + '"\nshift 2\nexec "$@"\n')  # uv run --no-sync …
    for n in ("pnpm", "uv"):
        (binz / n).chmod(0o755)
    return log


def test_pfade_und_platzhalter(t):
    repo, binz, env = projekt(t)
    aktivieren(repo, 'sprachen = ["python", "browser", "shell", "sql"]\nzusatz = ["sqlfluff"]\n'
                     'migrationen = ["migrations/*.sql"]\naufruf = { python = "uv run" }')
    p = repo / "normen/projekt.toml"
    p.write_text(p.read_text().replace('ausschliessen = [".git/", ".venv/", "node_modules/", "dist/", "normen/"]',
                                       'ausschliessen = [".git/", ".venv/", "node_modules/", "dist/", "normen/", "vendor/"]'))
    log = protokoll_stubs(binz, ["stylelint", "html-validate", "shfmt", "shellcheck", "squawk", "sqlfluff"])
    (repo / "index.html").write_text("<p>x</p>\n")
    (repo / "app.js").write_text("let x = 1;\n")
    (repo / "vendor").mkdir()
    (repo / "vendor/fremd.sh").write_text("echo x\n")
    (repo / "-w.sh").write_text("echo x\n")
    (repo / "migrations").mkdir()
    (repo / "migrations/001.sql").write_text("select 1;\n")
    (repo / "weg.sh").write_text("echo x\n")
    sh("git", "add", "weg.sh", cwd=repo)
    sh("git", "commit", "-qm", "weg", "--no-verify", cwd=repo)
    (repo / "weg.sh").unlink()  # getrackt, aber gelöscht: darf kein Argument werden
    c, o = lauf(repo, env, "qualitaet", "check")
    aufrufe = log.read_text() if log.exists() else ""
    check("gelöschte getrackte Datei nicht übergeben", "weg.sh" not in aufrufe, aufrufe)
    ruff = [z.split() for z in aufrufe.splitlines() if z.startswith("ruff ")]
    check("ruff check läuft auf Dateiliste", any("a.py" in z for z in ruff), aufrufe)
    check("kein check-Aufruf mit `.` oder normen/", not any(a == "." or a.startswith("normen/")
                                                             for z in aufrufe.splitlines() for a in z.split()[1:]), aufrufe)
    check("check grün mit Stellvertretern", c == 0, o + aufrufe)
    check("uv run --no-sync als Präfix", "uv run --no-sync" in aufrufe, aufrufe)
    check("html-validate nur *.html", "html-validate index.html" in aufrufe and "app.js" not in aufrufe, aufrufe)
    check("stylelint ohne CSS entfällt", "stylelint" not in aufrufe, aufrufe)
    check("ausschliessen gilt auch für check", "vendor/fremd.sh" not in aufrufe, aufrufe)
    # CQ2: [qualitaet].ausschliessen ersetzt für das Tor die Liste aus [pruefen]
    log.write_text("")
    p.write_text(p.read_text().replace('migrationen = ["migrations/*.sql"]',
                                       'migrationen = ["migrations/*.sql"]\nausschliessen = ["normen/", "migrations/"]'))
    lauf(repo, env, "qualitaet", "check")
    aufrufe2 = log.read_text()
    check("[qualitaet].ausschliessen: vendor/ wieder geprüft, migrations/ nicht",
          "vendor/fremd.sh" in aufrufe2 and "migrations/001.sql" not in aufrufe2, aufrufe2)
    p.write_text(p.read_text().replace('\nausschliessen = ["normen/", "migrations/"]', ""))
    check("Dateiname mit - als ./-w.sh", "./-w.sh" in aufrufe and " -w.sh" not in aufrufe.replace("./-w.sh", ""), aufrufe)
    check("sqlfluff erbt migrationen", "sqlfluff lint --dialect postgres migrations/001.sql" in aufrufe
          and "index.html" not in [z for z in aufrufe.splitlines() if z.startswith("sqlfluff")][0], aufrufe)
    # fix nur innerhalb des Projekts: `..`, absoluter Pfad und Symlink nach draußen
    draussen = t / "draussen.py"
    draussen.write_text("QFEHLERQ\n")
    (repo / "link.py").symlink_to(draussen)
    for pfad in ("../draussen.py", str(draussen), "link.py"):
        c, o = lauf(repo, env, "qualitaet", "fix", pfad)
        check(f"fix außerhalb ({pfad}): nichts", c == 0 and o == "", o)
    c, o = lauf(repo, env, "qualitaet", "fix", "--werkzeug", "claude",
                eingabe=json.dumps({"tool_input": {"file_path": str(repo / "link.py")}, "cwd": str(repo)}))
    check("fix Hook über Symlink nach draußen: nichts", c == 0 and o == "", o)
    # CQ2: eingebetteter Arbeitsbaum einer anderen Sitzung – echter `git worktree` unter .claude/worktrees/x
    sh("git", "worktree", "add", "-q", "--detach", ".claude/worktrees/x", cwd=repo)
    fremd = repo / ".claude/worktrees/x"
    (fremd / "b.py").write_text("QFEHLERQ\n")
    c, o = lauf(repo, env, "qualitaet", "fix", "--werkzeug", "claude",
                eingabe=json.dumps({"tool_input": {"file_path": str(fremd / "b.py")}, "cwd": str(repo)}))
    check("fix in fremdem Arbeitsbaum: nichts", c == 0 and o == "", o)
    c, o = lauf(repo, env, "hook", "--rolle", "claude", "--werkzeug", "claude",
                eingabe=json.dumps({"tool_name": "Edit", "tool_input": {"file_path": str(fremd / "pyproject.toml")},
                                    "cwd": str(repo)}))
    check("Schreibschutz gilt auch im fremden Arbeitsbaum", "N12" in o and '"ask"' in o, o)
    # Review CQ2: eine selbst angelegte .git-Datei macht einen Ordner NICHT zum fremden Arbeitsbaum
    falle = repo / "sub"
    falle.mkdir()
    (falle / ".git").write_text("gitdir: /irgendwo\n")
    (falle / "c.py").write_text("QFEHLERQ\n")
    c, o = lauf(repo, env, "qualitaet", "fix", "sub/c.py")
    check("gepflanzte .git: fix prüft trotzdem", c == 1 and "E999" in o, o)
    c, o = lauf(repo, env, "hook", "--rolle", "claude", "--werkzeug", "claude",
                eingabe=json.dumps({"tool_name": "Edit", "tool_input": {"file_path": str(falle / "pyproject.toml")},
                                    "cwd": str(repo)}))
    check("gepflanzte .git: Schreibschutz bleibt", "N12" in o and '"ask"' in o, o)


def test_frist_und_zaehler(t):
    repo, binz, env = projekt(t)
    aktivieren(repo)
    (repo / "a.py").write_text("QFEHLERQ\n")
    c, o = lauf(repo, env, "qualitaet", "check", "--werkzeug", "vibe", eingabe=json.dumps({}))
    check("vibe ohne session_id: nur Meldung, kein deny", c == 0 and "decision" not in js(o) and js(o), o)
    s = json.dumps({"session_id": f"z-{t.name}"})
    lauf(repo, env, "qualitaet", "check", "--werkzeug", "vibe", eingabe=s)
    lauf(repo, env, "qualitaet", "check", "--werkzeug", "vibe", eingabe=s)
    (repo / "a.py").write_text("x = 1\n")
    c, o = lauf(repo, env, "qualitaet", "check", "--werkzeug", "vibe", eingabe=s)
    check("vibe grün: still", c == 0 and o == "", o)
    (repo / "a.py").write_text("QFEHLERQ\n")
    c, o = lauf(repo, env, "qualitaet", "check", "--werkzeug", "vibe", eingabe=s)
    check("vibe: Zähler nach Grün zurückgesetzt", js(o).get("decision") == "deny", o)
    spec = importlib.util.spec_from_file_location("normen_frist", QUELLE / "normen/normen.py")
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    code, text = modul._q_ausfuehren(["true"], 0)
    check("erschöpfte Gesamtfrist startet nichts", code == 124 and "erschöpft" in text, text)
    check("_q_arg schützt führendes -", modul._q_arg("-x.py") == "./-x.py" and modul._q_arg("a/-x.py") == "a/-x.py")
    (binz / "tsc").write_text("#!/bin/sh\necho Version 7.0.2\n")
    (binz / "tsc").chmod(0o755)
    p = repo / "normen/projekt.toml"
    p.write_text(p.read_text().replace('sprachen = ["python"]', 'sprachen = ["ts"]\naufruf = { ts = "direkt" }'))
    c, o = lauf(repo, env, "qualitaet", "werkzeuge")
    check("direkt: typescript wird als tsc gesucht", "ts/typescript" in o and "`typescript` fehlt" not in o, o)


def test_unterdrueckungen(t):
    repo, _, env = projekt(t)
    faelle = {
        "u1.py": ("x = 1  # noqa: E501\n", True), "u2.py": ("# ruff: noqa: F401\n", True),  # normen-ausnahme: N12-QUALITAETSTOR – Testdaten
        "u3.py": ("y = f()  # type: ignore[attr]\n", True), "u4.py": ("# mypy: ignore-errors\n", True),  # normen-ausnahme: N12-QUALITAETSTOR – Testdaten
        "u5.ts": ("// eslint-disable-next-line no-console\n", True), "u6.ts": ("// @ts-expect-error\n", True),
        "u7.js": ("/* eslint-disable */\n", True), "u8.sh": ("# shellcheck disable=SC2086\n", True),  # normen-ausnahme: N12-QUALITAETSTOR – Testdaten
        "u9.sql": ("select * from t -- noqa: AM04\n", True), "u10.html": ("<!-- [html-validate-disable-next x] -->\n", True),
        "u11.swift": ("// swift-format-ignore\n", True), "u12.ts": ("// biome-ignore lint/suspicious/noExplicitAny: x\n", True),
        "n1.py": ('msg = "Kein eslint-disable verwenden"\n', False), "n2.html": ('<a href="#nosec">x</a>\n', False),  # normen-ausnahme: N12-QUALITAETSTOR – Testdaten
        "n3.py": ("# noqa  normen-ausnahme: N12-QUALITAETSTOR – Generator-Code\n", False),
    }
    for name, (text, _) in faelle.items():
        (repo / name).write_text(text)
    c, o = lauf(repo, env, "pruefen", "--diff")
    for name, (_, soll) in faelle.items():
        treffer = any(z.startswith(f"{name}:1 [N12-QUALITAETSTOR] fehler") for z in o.splitlines())
        check(f"Unterdrückung {name}: {'Fehler' if soll else 'frei'}", treffer == soll, o)


def test_einrichten_hooks(t):
    repo, _, env = projekt(t)
    hooks = repo / ".vibe/hooks.toml"
    eigen = ('[[hooks]]\nname = "x"\ntype = "pre_tool"\nmatch = "bash"\n'
             'command = "python3 normen/normen.py hook --rolle mistral-team --werkzeug vibe && ./eigen.sh"\nstrict = true\n')
    hooks.write_text(eigen)
    sh("bash", str(VORLAGE / "einrichten.sh"), str(repo), "--test", "true")
    check("hooks.toml mit angehängtem eigenen Befehl bleibt", hooks.read_text() == eigen, hooks.read_text()[:300])
    einst = repo / ".claude/settings.json"
    d = json.loads(einst.read_text())
    d["hooks"]["Stop"][0]["hooks"][0]["timeout"] = 600
    d["hooks"]["SessionStart"][0]["hooks"][0]["timeout"] = 5000  # länger als Vorlage (keine) – bleibt
    einst.write_text(json.dumps(d))
    sh("bash", str(VORLAGE / "einrichten.sh"), str(repo), "--test", "true")
    d = json.loads(einst.read_text())
    check("Stop-Frist 600 → 900 angehoben", d["hooks"]["Stop"][0]["hooks"][0]["timeout"] == 900, json.dumps(d["hooks"]["Stop"]))
    check("eigene Frist bleibt", d["hooks"]["SessionStart"][0]["hooks"][0]["timeout"] == 5000)
    herkunft = tomllib.loads((repo / "normen/herkunft.toml").read_text())
    check("herkunft kennt qualitaet.mk", "normen/qualitaet/qualitaet.mk" in herkunft["dateien"])


def test_vorlagen():
    einst = json.loads((QUELLE / ".claude/settings.json").read_text())
    post = [h["command"] for e in einst["hooks"]["PostToolUse"] for h in e["hooks"]]
    check("Claude: PostToolUse qualitaet fix", any("qualitaet fix --werkzeug claude" in c for c in post), str(post))
    check("Claude: hook-nach bleibt eigener Eintrag", any(c.endswith("hook-nach --werkzeug claude") for c in post))
    stop = einst["hooks"]["Stop"][0]["hooks"][0]
    check("Claude: Stop-Frist reicht für Test + Qualitätstor", stop["timeout"] >= 900, str(stop))
    hooks = tomllib.loads((QUELLE / ".vibe/hooks.toml").read_text())["hooks"]
    typen = {(h["type"], h.get("match")) for h in hooks if "qualitaet" in h["command"]}
    for erwartet in (("post_tool", "write_file"), ("post_tool", "edit"), ("post_tool", "search_replace"), ("post_agent", "main")):
        check(f"Vibe: {erwartet}", erwartet in typen, str(typen))
    check("Vibe: Qualitätstor-Hooks nicht strict", not any(h.get("strict") for h in hooks if "qualitaet" in h["command"]))
    pre = (QUELLE / ".githooks/pre-commit").read_text()
    check("pre-commit: qualitaet check", "qualitaet check" in pre and "pruefen --staged" in pre)


def main():
    global FAIL
    test_vorlagen()
    with tempfile.TemporaryDirectory() as d:
        for f in (test_inaktiv, test_fix_check, test_konfiguration, test_schreibschutz, test_abhaengigkeiten,
                  test_pfade_und_platzhalter, test_frist_und_zaehler, test_unterdrueckungen, test_einrichten_hooks):
            t = Path(d) / f.__name__
            t.mkdir()
            try:
                f(t)
            except Exception as e:  # normen-ausnahme: N08-KEINE-ALTLASTEN – wird als FAIL gezählt, nicht verschluckt
                FAIL += 1
                print(f"FAIL {f.__name__} abgebrochen: {type(e).__name__}: {e}")
    print(f"test_qualitaet: {OK} ok, {FAIL} fehlgeschlagen")
    sys.exit(1 if FAIL else 0)


if __name__ == "__main__":
    main()
