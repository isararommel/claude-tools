#!/usr/bin/env python3
"""v30 (Paket LT2, Rückmeldung 288, Entscheidung der Inhaberin 14.12.): Ein über die Leitung weitergeleitetes wörtliches
Zitat der Inhaberin ist Freigabe nach N05 (neue Pakete) und für den Eintrag `[leitung]` – nicht für andere Arten. Der
Hook fragt weiter (Fähigkeiten bleiben „fragen“): Die App-Abfrage erscheint im Projektfenster."""
import json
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


normen = tomllib.loads((ROOT / "vorlage/normen/normen.toml").read_text(encoding="utf-8"))
je_id = {n["id"]: n for n in normen["norm"]}
s13, n05 = je_id["S13-LEITUNG"], je_id["N05-KEINE-NEUEN-PAKETE"]
p, k = s13["prompt"], s13["kurz"]

check("S13: Zitat über die Leitung ist Freigabe im Sinn von N05", "Freigabe im Sinn von N05" in p)
check("S13: gilt auch für den Eintrag [leitung]", "für den Eintrag `[leitung]`" in p)
check("S13: deckt Manifest/Lockfile (N12)", "Manifest und Lockfile nach N12" in p)
check("S13: Bedingungen (Absender eindeutig, konkret, festhalten)",
      all(t in p for t in ("eindeutig den eingetragenen Leitungsnamen", "Inhalt konkret", "in PLAN.md oder im PR festhält")))
check("S13: im Zweifel im eigenen Fenster", "Im Zweifel fragt sie" in p)
check("S13: App-Abfrage bleibt", "Berechtigungsabfrage der App" in p)
for art in ("Einstellungen unter ~/", "Server", "Löschen außerhalb von git", "Geld und Konten"):
    check(f"S13: {art} nur in der eigenen Sitzung", art in p.split("Alle anderen Freigaben", 1)[-1])
check("S13 kurz: nur Pakete und [leitung] über die Leitung", "über die Leitung nur für Pakete und `[leitung]`" in k, k)
check("N05 prompt unverändert ohne Leitung (geht an Teams)", "Leitung" not in n05["prompt"])

rollen = tomllib.loads((ROOT / "vorlage/normen/rollen.toml").read_text(encoding="utf-8"))["rollen"]
f = rollen["claude"]["faehigkeiten"]
check("claude: pakete bleibt fragen", f.get("pakete") == "fragen", str(f.get("pakete")))
check("claude: einstellungen bleibt fragen", f.get("einstellungen") == "fragen", str(f.get("einstellungen")))

vorlage = (ROOT / "vorlage/normen/projekt.toml").read_text(encoding="utf-8")
check("Vorlage: [leitung] ist Projektwert, Zitat über die Leitung", "Projektwert" in vorlage and "Zitat über die Leitung" in vorlage)

# Hook im eingespielten Projekt: Paketinstallation und direkter Edit von projekt.toml fragen weiter.
with tempfile.TemporaryDirectory() as t:
    repo = Path(t) / "projekt"
    repo.mkdir()
    subprocess.run(["git", "init", "-q"], cwd=repo)
    r = subprocess.run(["bash", str(ROOT / "agenten-normen/einrichten.sh"), str(repo), "--test", "echo ok"],
                       capture_output=True, text=True)
    check("einrichten", r.returncode == 0, r.stdout + r.stderr)

    def hook(data):
        data.setdefault("cwd", str(repo))
        r = subprocess.run([sys.executable, "normen/normen.py", "hook", "--rolle", "claude", "--werkzeug", "claude"],
                           cwd=repo, input=json.dumps(data), capture_output=True, text=True)
        return json.loads(r.stdout)["hookSpecificOutput"]["permissionDecision"] if r.stdout.strip() else "allow"

    check("Hook: pip install fragt", hook({"tool_name": "Bash", "tool_input": {"command": "pip install foo"}}) == "ask")
    check("Hook: Edit projekt.toml fragt", hook({"tool_name": "Edit", "tool_input": {
        "file_path": str(repo / "normen/projekt.toml"), "old_string": "a", "new_string": "b"}}) == "ask")

print(f"test_leitung_freigabe: {OK} ok, {FAIL} fehlgeschlagen")
sys.exit(1 if FAIL else 0)
