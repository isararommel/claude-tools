#!/usr/bin/env python3
"""v31 (S16, Entscheidung der Inhaberin 22.12.2026): Prototyp-Modus. In prototyp/ entfallen Testschutz, Konfigschutz,
Normprüfung und die Rückfrage bei Paketen; außerhalb gilt alles weiter, der Ordner kommt nicht nach main.
Installationsbefehle werden nur als Hook-Eingabe geprüft, nie ausgeführt."""
import json
import os
import subprocess
import sys
import tempfile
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


def lauf(*c, cwd, ein=None, tag=None):
    env = {**os.environ, **({"GIT_COMMITTER_DATE": f"{tag}T12:00:00", "GIT_AUTHOR_DATE": f"{tag}T12:00:00"} if tag else {})}
    return subprocess.run(c, cwd=cwd, input=ein, capture_output=True, text=True, env=env)


with tempfile.TemporaryDirectory() as t:
    r = Path(t).resolve() / "p"
    proto = r / "prototyp"
    proto.mkdir(parents=True)

    def git(*a, tag=None):
        e = lauf("git", *a, cwd=r, tag=tag)
        assert e.returncode == 0, e.stderr
        return e

    def normen(*a, ein=None):
        return lauf(sys.executable, "normen/normen.py", *a, cwd=r, ein=ein)

    def hook(tool, eingabe, cwd=proto, rolle="claude", werkzeug="claude"):
        daten = json.dumps({"tool_name": tool, "tool_input": eingabe, "cwd": str(cwd), "hook_event_name": "PreToolUse"})
        aus = normen("hook", "--rolle", rolle, "--werkzeug", werkzeug, ein=daten).stdout
        if not aus.strip():
            return "ja"
        d = json.loads(aus)
        return d.get("decision") or d.get("hookSpecificOutput", {}).get("permissionDecision", "ja")

    def bash(befehl, cwd=proto, **k):
        return hook("Bash", {"command": befehl}, cwd, **k)

    git("init", "-q", "-b", "main")
    git("config", "user.email", "t@example.org")
    git("config", "user.name", "T")
    e = lauf("bash", str(ROOT / "agenten-normen/einrichten.sh"), str(r), "--test", "false", cwd=ROOT)
    check("einrichten", e.returncode == 0, e.stdout + e.stderr)

    # 1. Repository ohne Commit: kein Absturz
    git("add", "-A")
    x = normen("pruefen", "--nur-melden")
    check("pruefen ohne Commit", x.returncode == 0 and "Traceback" not in x.stderr, x.stderr[-300:])

    # Qualitätstor aktiv, damit der Konfigschutz (N12) greift
    pt = r / "normen/projekt.toml"
    with pt.open("a", encoding="utf-8") as f:
        if "\n[qualitaet]" not in pt.read_text(encoding="utf-8"):
            f.write('\n[qualitaet]\nsprachen = ["python"]\n')
    for ordner in (r / "tests", proto / "tests"):
        ordner.mkdir()
        (ordner / "test_a.py").write_text("assert 1 == 1\nassert 2 == 2\n")
    git("add", "-A")
    git("commit", "-qm", "a", "--no-verify", tag="2026-12-20")
    git("update-ref", "refs/remotes/origin/main", "main")
    git("switch", "-qc", "prototyp-x")

    # 2. Pakete: ohne eigenes Manifest/venv fragt der Hook (npm nähme sonst das Projektmanifest)
    npm, uv, pip = "npm install --ignore-scripts three", "uv add pygame", ".venv/bin/pip install pygame"
    for b in (npm, uv, pip):
        check(f"ohne Manifest fragt: {b}", bash(b) == "ask", bash(b))
    (proto / "package.json").write_text("{}\n")
    (proto / "pyproject.toml").write_text('[project]\nname = "p"\nversion = "0"\n')
    (proto / ".venv/bin").mkdir(parents=True)
    (proto / ".venv/pyvenv.cfg").write_text("home = /usr\n")
    frei = [npm, uv, pip, ".venv/bin/python -m pip install -U pygame", 'uv add "numpy>=2,<3"', "npm i --ignore-scripts -D @types/three@0.170"]
    for b in frei:
        check(f"frei: {b}", bash(b) == "ja", bash(b))
        check(f"im Projekt fragt: {b}", bash(b, r) != "ja" or b.startswith(".venv"), bash(b, r))
    check("Grenze: Installation aus dem Manifest ist frei", bash("npm install --ignore-scripts") == "ja")
    fremd = r.parent / "fremd"
    (fremd / "bin").mkdir(parents=True)
    (fremd / "pyvenv.cfg").write_text("home = /usr\n")
    for b in (
        "../../fremd/bin/pip install pygame", "/opt/homebrew/bin/pip3 install pygame", "npm install three", "npm install --ignore-scripts -g three", 'npm install --ignore-scripts "-g" three',
        "npm install --ignore-scripts --prefix .. three", "npm install --ignore-scripts --globa three",
        "npm install --ignore-scripts https://example.org/x.tgz", "npm install --ignore-scripts ../x",
        "npm_config_prefix=.. npm install --ignore-scripts three", "cd .. && npm install --ignore-scripts three",
        "pnpm add --ignore-scripts -w three", "pip install pygame", "pip install --user pygame",
        ".venv/bin/pip install --target .. pygame", "brew install godot",
    ):
        check(f"fragt: {b}", bash(b) != "ja", bash(b))
    check("Team installiert nie", bash(npm, rolle="mistral-team", werkzeug="vibe") == "deny")

    # 3. Dateien: im Prototyp frei, außerhalb geschützt, Schutz der Normen und Geheimnisse bleibt
    def edit(pfad):
        return hook("Edit", {"file_path": str(r / pfad), "old_string": "1", "new_string": "2"}, r)

    def schreiben(pfad):
        return hook("Write", {"file_path": str(r / pfad), "content": "{}"}, r)

    check("Test im Prototyp ändern", edit("prototyp/tests/test_a.py") == "ja")
    check("Manifest im Prototyp ändern", schreiben("prototyp/pyproject.toml") == "ja")
    check("Manifest im Projekt fragt", schreiben("pyproject.toml") == "ask", schreiben("pyproject.toml"))
    check("Umweg über .. bleibt geschützt", edit("prototyp/../normen/normen.toml") != "ja")
    check("Geheimnis im Prototyp gesperrt", hook("Read", {"file_path": str(proto / ".env")}) != "ja")
    check("Zerstörung im Prototyp gesperrt", bash("git push --force") != "ja")

    # 4. pruefen und Stop-Hook: im Ordner nur Geheimnisse; der Testbefehl des Projekts („false“) läuft nicht
    (proto / "tests/test_a.py").write_text("assert 1 == 1\n")
    (proto / "kaputt.py").write_text("def (\n")
    git("add", "-A")
    x = normen("pruefen", "--diff")
    check("pruefen überspringt den Prototyp", x.returncode == 0 and "prototyp" not in x.stdout, x.stdout)
    x = normen("stop", "--werkzeug", "claude", ein="{}")
    check("Stop-Hook blockiert Prototyp-Arbeit nicht", "block" not in x.stdout and x.returncode == 0, x.stdout + x.stderr)
    (r / "anderes.txt").write_text("x\n")
    x = normen("stop", "--werkzeug", "claude", ein="{}")
    check("Stop-Hook prüft bei Änderung außerhalb", '"block"' in x.stdout, x.stdout + x.stderr)
    (r / "anderes.txt").unlink()
    (proto / "k.js").write_text("api_" + 'key = "abcdefghijklmnop1234"\n')
    git("add", "-A")
    check("Geheimnis im Prototyp gemeldet", "N03" in normen("pruefen", "--diff").stdout)
    git("rm", "-qf", "prototyp/k.js")

    # 5. Arbeitstage: Tage mit Commit, Wartetage zählen nicht
    git("commit", "-qm", "b", "--no-verify", tag="2026-12-20")
    check("Arbeitstag 1: kein Hinweis", "S16" not in normen("pruefen").stdout)
    git("commit", "-qm", "c", "--no-verify", "--allow-empty", tag="2026-12-21")
    check("Commit ohne Prototyp zählt nicht", "S16" not in normen("pruefen").stdout)
    for tag, text in (("2026-12-28", "Arbeitstag 2 von 2"), ("2026-12-29", "Grenze überschritten")):
        (proto / "stand.txt").write_text(tag)
        git("add", "-A")
        git("commit", "-qm", tag, "--no-verify", tag=tag)
        check(f"Hinweis {text}", text in normen("pruefen").stdout)
        check(f"Stop-Hook erinnert: {text}", text in normen("stop", "--werkzeug", "claude", ein="{}").stdout)

    # 6. Merge-Prüfung lehnt den Prototyp ab, auch bei Umlaut im Namen, leeren und binären Dateien
    x = normen("pruefen", "--diff", "origin/main")
    check("kein Merge nach main", x.returncode != 0 and "wird nicht gemergt" in x.stdout, x.stdout)
    for name, inhalt in (("grün.txt", b"x\n"), ("leer", b""), ("bild.bin", b"\0\1")):
        git("switch", "-qc", f"z-{inhalt.hex() or 'leer'}", "main")
        (proto / name).write_bytes(inhalt)
        git("add", "-A")
        git("commit", "-qm", name, "--no-verify")
        check(f"kein Merge: {name}", "wird nicht gemergt" in normen("pruefen", "--diff", "origin/main").stdout)

    # 7. Symlink statt Ordner: keine Paketausnahme
    git("switch", "-qc", "link", "main")
    git("rm", "-rqf", "prototyp")
    if proto.exists():
        proto.rename(r / "alt")
    (r / "src").mkdir()
    (r / "src/package.json").write_text("{}\n")
    proto.symlink_to("src")
    check("Symlink prototyp → src fragt", bash(npm) != "ja", bash(npm))

print(f"test_prototyp: {OK} ok, {FAIL} fehlgeschlagen")
sys.exit(1 if FAIL else 0)
