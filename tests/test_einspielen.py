#!/usr/bin/env python3
"""v27 (EF): Projekte spielen neue Normversionen ohne Rückfrage ein (Freigabe der Inhaberin 13.12.). Hält fest:
ein mit v24 eingerichtetes Projekt kommt über `normen.py aktualisieren` auf den neuen Stand, ohne dass von Hand unter
`.githooks/` zusammengeführt werden muss; der Hook lässt die Einspielbefehle für Claude durch und nennt beim direkten
Edit geschützter Dateien den erlaubten Weg; Teams bleiben beim Einspielen und beim direkten Edit gesperrt (N10)."""
import json
import os
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
V24 = "ec85c8a11c0bc4e3c741aff3e69e03068279c130"  # Merge von v24 (PR #56)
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
    return subprocess.run(list(args), cwd=cwd, capture_output=True, text=True, stdin=subprocess.DEVNULL)


def git(proj, *args):
    return sh("git", "-c", "user.email=t@t", "-c", "user.name=t", *args, cwd=proj)


def hook(proj, rolle, werkzeug, tool, eingabe):
    ein = json.dumps({"tool_name": tool, "tool_input": eingabe, "cwd": str(proj), "session_id": "test",
                      "hook_event_name": "PreToolUse"})
    r = subprocess.run([sys.executable, "normen/normen.py", "hook", "--rolle", rolle, "--werkzeug", werkzeug],
                       input=ein, capture_output=True, text=True, cwd=proj)
    if not r.stdout.strip():
        return "frei", ""
    aus = json.loads(r.stdout)
    if "hookSpecificOutput" in aus:
        h = aus["hookSpecificOutput"]
        return h["permissionDecision"], h.get("permissionDecisionReason", "")
    return aus.get("decision", "?"), aus.get("reason", r.stdout)  # Vibe/Gemini-Format


normen = tomllib.loads((ROOT / "vorlage/normen/normen.toml").read_text(encoding="utf-8"))
n10 = next(n for n in normen["norm"] if n["id"] == "N10-KEIN-COMMIT-DURCH-TEAMS")
check("N10 kurz: Einspielen ohne Rückfrage", "ohne Rückfrage ein" in n10["kurz"] and "aktualisieren" in n10["kurz"])
check("N10 prompt: Teams spielen nicht ein", "kein `einrichten.sh`" in n10["prompt"])
rollen_text = (ROOT / "vorlage/normen/rollen.toml").read_text(encoding="utf-8")
check("rollen.toml: Einspielen fällt nicht unter einstellungen", "Nicht darunter fällt das Einspielen" in rollen_text)
check("Ablauf: Normen einspielen ist keine Einstellungsänderung",
      "**Normen einspielen** ist keine Einstellungsänderung" in (ROOT / "vorlage/docs/multi-ki-ablauf.md").read_text())

with tempfile.TemporaryDirectory() as t:
    alt, proj = Path(t) / "v24", Path(t) / "projekt"
    alt.mkdir()
    proj.mkdir()
    archiv = subprocess.run(["git", "-C", str(ROOT), "archive", V24], capture_output=True)
    check("v24-Quelle aus git", archiv.returncode == 0, archiv.stderr.decode()[:200])
    subprocess.run(["tar", "-x", "-C", str(alt)], input=archiv.stdout, check=True)
    sh("git", "init", "-q", "-b", "main", cwd=proj)
    r = sh("bash", str(alt / "einrichten.sh"), str(proj), "--test", "true")
    check("v24 eingerichtet", r.returncode == 0 and "version = 24" in (proj / "normen/normen.toml").read_text(),
          r.stderr[-300:])
    git(proj, "add", "-A")
    git(proj, "commit", "-qm", "v24")

    r = sh(sys.executable, "normen/normen.py", "aktualisieren", "--quelle", str(ROOT), cwd=proj)
    v = normen["meta"]["version"]
    check("aktualisieren v24 → neu", r.returncode == 0 and f"v24 → v{v}" in r.stdout, r.stdout[-400:] + r.stderr)
    check("pre-commit (frühere Normfassung) ersetzt",
          (proj / ".githooks/pre-commit").read_bytes() == (ROOT / "vorlage/.githooks/pre-commit").read_bytes()
          and not (proj / ".githooks/pre-commit.vorlage").exists(), r.stdout[-600:])
    check("pre-commit ausführbar", os.access(proj / ".githooks/pre-commit", os.X_OK))
    r = sh("bash", str(ROOT / "multi-ki/einrichten.sh"), str(proj), "--test", "true")
    check("multi-ki/einrichten.sh läuft", r.returncode == 0, r.stderr[-300:])

    # Quelle als lesbar_extern eintragen (wie im echten Projekt claude-tools), sonst prüft S06 die Skripte per Inhalt
    pt = proj / "normen/projekt.toml"
    text = pt.read_text(encoding="utf-8")
    zeile = next(z for z in text.splitlines() if z.startswith("lesbar_extern = "))
    pt.write_text(text.replace(zeile, f"lesbar_extern = [{json.dumps(str(ROOT))}]"), encoding="utf-8")

    einspielen = [f"python3 normen/normen.py aktualisieren --quelle {ROOT}", "python3 normen/normen.py aktualisieren",
                  f"bash {ROOT}/einrichten.sh . --test true", f"bash {ROOT}/multi-ki/einrichten.sh . --test true",
                  f"bash {ROOT}/agenten-normen/einrichten.sh . --test true"]
    for befehl in einspielen:
        e, grund = hook(proj, "claude", "claude", "Bash", {"command": befehl})
        check(f"Claude spielt ohne Rückfrage ein: {befehl[-40:]}", e == "frei", f"{e} {grund}")
    for datei in ("normen/rollen.toml", ".claude/settings.json", "CLAUDE.md", ".githooks/pre-commit"):
        e, grund = hook(proj, "claude", "claude", "Edit", {"file_path": str(proj / datei), "old_string": "a",
                                                           "new_string": "b"})
        check(f"Claude: direkter Edit {datei} fragt", e == "ask", e)
        check(f"Claude: Meldung nennt den Einspielweg ({datei})", "normen.py aktualisieren" in grund, grund)
    e, grund = hook(proj, "claude", "claude", "Bash", {"command": "echo x > normen/normen.toml"})
    check("Claude: Bash schreibt normen/ fragt", e == "ask" and "einrichten.sh" in grund, f"{e} {grund}")

    # Mit Auftrag für alle geschützten Ordner: dann sperrt nur noch N10 (Einspielen, einstellungen), nicht N06
    (proj / ".normen-auftrag").write_text("normen/\n.claude/\n.githooks/\n*\n", encoding="utf-8")
    for rolle, werkzeug in (("mistral-team", "vibe"), ("gemini-analyst", "gemini")):
        for befehl in einspielen + [f"bash '{ROOT}/einrichten.sh' . --test true", f'sh "{ROOT}/multi-ki/einrichten.sh" .']:
            e, grund = hook(proj, rolle, werkzeug, "Bash", {"command": befehl})
            check(f"{rolle}: Einspielen gesperrt: {befehl[-40:]}", e not in ("frei", "ask", "allow"), f"{e} {grund}")
            if "einrichten.sh" in befehl:
                check(f"{rolle}: Grund N10 einrichten.sh: {befehl[-40:]}", "einrichten.sh (Normen einspielen)" in grund,
                      grund)
        for befehl in (f"cat {ROOT}/multi-ki/einrichten.sh", f"grep -n ZIEL {ROOT}/agenten-normen/einrichten.sh"):
            e, grund = hook(proj, rolle, werkzeug, "Bash", {"command": befehl})
            check(f"{rolle}: Lesen von einrichten.sh frei: {befehl[:30]}", "einrichten.sh (Normen einspielen)" not in grund,
                  grund)
    for datei in ("normen/rollen.toml", ".claude/settings.json", ".githooks/pre-commit"):
        e, grund = hook(proj, "mistral-team", "vibe", "write_file", {"path": str(proj / datei), "content": "x"})
        check(f"mistral-team: direkter Edit {datei} gesperrt (auch mit Auftrag)", e not in ("frei", "ask", "allow")
              and "einstellungen" in grund, f"{e} {grund}")
        check(f"mistral-team: Meldung ohne Einspielweg ({datei})", "braucht keine Rückfrage" not in grund, grund)
    (proj / ".normen-auftrag").unlink()

    # Von Hand geänderter pre-commit bleibt, neue Fassung kommt als .vorlage daneben
    (proj / ".githooks/pre-commit").write_text("#!/usr/bin/env bash\necho eigen\n", encoding="utf-8")
    r = sh("bash", str(ROOT / "agenten-normen/einrichten.sh"), str(proj), "--test", "true")
    check("eigener pre-commit bleibt", "echo eigen" in (proj / ".githooks/pre-commit").read_text()
          and (proj / ".githooks/pre-commit.vorlage").exists(), r.stdout[-400:])

print(f"test_einspielen: {OK} ok, {FAIL} fehlgeschlagen")
sys.exit(1 if FAIL else 0)
