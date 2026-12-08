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
VORLAGE = ROOT / "agenten-normen"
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
          == (VORLAGE / "projekt/normen/qualitaet/sets.toml").read_bytes())
    check("einrichten kopiert qualitaet.mk", (repo / "normen/qualitaet/qualitaet.mk").exists())
    herkunft = tomllib.loads((repo / "normen/herkunft.toml").read_text())
    check("herkunft kennt sets.toml", "normen/qualitaet/sets.toml" in herkunft["dateien"])
    (binz / "ruff").write_text('#!/bin/sh\nfor a in "$@"; do last="$a"; done\n'
                               'if [ -e "$last" ] && grep -rq QFEHLERQ "$last"; then echo "a.py:1:1: E999 Fehler"; exit 1; fi\n'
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
    spec = importlib.util.spec_from_file_location("normen_quelle", VORLAGE / "projekt/normen/normen.py")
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
    daten = tomllib.loads((VORLAGE / "projekt/normen/qualitaet/sets.toml").read_text())
    for name, s in daten["set"].items():
        for w in s.get("werkzeuge", []):
            check(f"sets.toml: Werkzeug {w} ({name}) gepinnt", "version" in daten["werkzeug"].get(w, {}))
    for name, z in daten["zusatz"].items():
        check(f"sets.toml: Zusatz {name} hat bekanntes Set", z.get("set") in daten["set"])
    vorlagen = VORLAGE / "projekt/normen/qualitaet/vorlagen"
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


def test_vorlagen():
    einst = json.loads((VORLAGE / "projekt/.claude/settings.json").read_text())
    post = [h["command"] for e in einst["hooks"]["PostToolUse"] for h in e["hooks"]]
    check("Claude: PostToolUse qualitaet fix", any("qualitaet fix --werkzeug claude" in c for c in post), str(post))
    check("Claude: hook-nach bleibt eigener Eintrag", any(c.endswith("hook-nach --werkzeug claude") for c in post))
    stop = einst["hooks"]["Stop"][0]["hooks"][0]
    check("Claude: Stop-Frist reicht für Test + Qualitätstor", stop["timeout"] >= 900, str(stop))
    hooks = tomllib.loads((VORLAGE / "projekt/.vibe/hooks.toml").read_text())["hooks"]
    typen = {(h["type"], h.get("match")) for h in hooks if "qualitaet" in h["command"]}
    for erwartet in (("post_tool", "write_file"), ("post_tool", "edit"), ("post_tool", "search_replace"), ("post_agent", None)):
        check(f"Vibe: {erwartet}", erwartet in typen, str(typen))
    check("Vibe: Qualitätstor-Hooks nicht strict", not any(h.get("strict") for h in hooks if "qualitaet" in h["command"]))
    pre = (VORLAGE / "projekt/.githooks/pre-commit").read_text()
    check("pre-commit: qualitaet check", "qualitaet check" in pre and "pruefen --staged" in pre)


def main():
    global FAIL
    test_vorlagen()
    with tempfile.TemporaryDirectory() as d:
        for f in (test_inaktiv, test_fix_check, test_konfiguration, test_schreibschutz, test_abhaengigkeiten):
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
