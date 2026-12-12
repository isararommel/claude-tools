#!/usr/bin/env python3
"""v25: Sitzungen mergen selbst über das Prüftor (Vorgabe der Inhaberin 09.12.). Hält fest: N11 und S12 verlangen für
`normen.py merge` keine Rückfrage mehr, die Kurzzeile sagt es, und der Hook lässt `normen.py merge` durch, während
`gh pr merge` und ein Push auf main weiter fragen."""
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
n11, s12 = je_id["N11-ARBEITSZWEIG"], je_id["S12-TEILSITZUNGEN"]

check("N11 kurz: selbst und ungefragt", "selbst und ungefragt" in n11["kurz"], n11["kurz"])
check("N11 prompt: kein pauschales Fragen", "nur nach Rückfrage" not in n11["prompt"], n11["prompt"][-300:])
check("N11 prompt: Warten auf Freigabe ist Fehlverhalten", "Fehlverhalten" in n11["prompt"])
check("S12 prompt: Teilsitzungen mergen selbst", "Teilsitzungen mergen selbst" in s12["prompt"])
check("S12 prompt: kein Merge-Erlaubnis-Vorbehalt", "selbst per `normen.py merge` mergen darf" not in s12["prompt"])
check("Rollenkette: Inhaberin gibt nicht frei", "gibt frei" not in normen["meta"]["rollen_kette"])
ablauf = (ROOT / "vorlage/docs/multi-ki-ablauf.md").read_text(encoding="utf-8")
check("Ablauf §11: kein Merge nur mit Erlaubnis", "nur, wenn der Kurzauftrag es erlaubt" not in ablauf)
kurz = (ROOT / "normen/kurz.md").read_text(encoding="utf-8")
check("kurz.md trägt N11-Kurzzeile", n11["kurz"] in kurz)


def hook(befehl):
    ein = json.dumps({"tool_name": "Bash", "tool_input": {"command": befehl}, "cwd": str(ROOT), "session_id": "test"})
    r = subprocess.run([sys.executable, str(ROOT / "normen/normen.py"), "hook", "--rolle", "claude", "--werkzeug",
                        "claude"], input=ein, capture_output=True, text=True, cwd=ROOT)
    if not r.stdout.strip():
        return "frei"
    return json.loads(r.stdout)["hookSpecificOutput"]["permissionDecision"]


check("Hook: normen.py merge frei", hook("python3 normen/normen.py merge 57") == "frei")
check("Hook: gh pr merge fragt", hook("gh pr merge 57") == "ask")
check("Hook: Push auf main fragt", hook("git push origin main") in ("ask", "deny"))

print(f"test_selbst_mergen: {OK} ok, {FAIL} fehlgeschlagen")
sys.exit(1 if FAIL else 0)
