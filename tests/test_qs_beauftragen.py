#!/usr/bin/env python3
"""Tests für qs/beauftragen.py (QS-S Stufe 2): Auftrag ins Büro, `claude -p` ohne Rückfragen, Gutachten ins Projekt.
Läuft ohne echtes claude: ein Stub im PATH protokolliert Argumente und spielt Ergebnisse nach $STUB_MODUS.
HOME ist ein Temp-Ordner (qs-ort.txt dort), nie die echte Datei."""
import json
import os
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WERKZEUG = ROOT / "qs" / "beauftragen.py"
os.environ.setdefault("NORMEN_PROTOKOLL", os.path.join(tempfile.gettempdir(), "normen-test-protokoll/protokoll.jsonl"))
OK = FAIL = 0
DATUM = date.today().isoformat()

STUB = r'''#!/usr/bin/env python3
import json, os, re, sys, time
from pathlib import Path
with open(os.environ["STUB_PROTOKOLL"], "a", encoding="utf-8") as f:
    f.write(json.dumps({"argv": sys.argv[1:], "cwd": os.getcwd()}) + "\n")
modus = os.environ.get("STUB_MODUS", "erfolg")
if modus == "schlaf":
    time.sleep(5)
if modus == "kaputt":
    print("kein json"); sys.exit(0)
ordner = re.search(r"eingang/([^/]+)/auftrag.md", sys.argv[-1]).group(1)
erg = {"type": "result", "subtype": "success", "is_error": False, "result": "ok", "total_cost_usd": 0.1,
       "permission_denials": []}
if modus in ("erfolg", "ablehnung"):
    a = Path("ausgang") / ordner
    (a / "anlagen").mkdir(parents=True)
    (a / "gutachten.md").write_text("# Gutachten\n\n## Gesamturteil\nTaugt.\n", encoding="utf-8")
    (a / "anlagen" / "a.txt").write_text("x", encoding="utf-8")
if modus == "ablehnung":
    erg["permission_denials"] = [{"tool_name": "Read", "tool_input": {"file_path": "/x"}}]
if modus == "budget":
    erg.update(subtype="error_max_budget_usd", is_error=True)
    print(json.dumps(erg)); sys.exit(1)
print(json.dumps(erg))
'''


def check(name, bedingung, info=""):
    global OK, FAIL
    if bedingung:
        OK += 1
    else:
        FAIL += 1
        print(f"FAIL {name} {info}")


class Umgebung:
    def __init__(self, basis: Path):
        self.basis = Path(os.path.realpath(basis))
        self.heim = self.basis / "heim"
        self.qs = self.basis / "qs"
        self.projekt = self.basis / "projekt"
        self.gegenstand = self.basis / "gegenstand"
        self.bin = self.basis / "bin"
        self.protokoll = self.basis / "stub.jsonl"
        for d in (self.heim, self.qs, self.projekt, self.gegenstand, self.bin):
            d.mkdir()
        (self.gegenstand / "app.py").write_text('print("hallo")\n', encoding="utf-8")
        subprocess.run(["git", "init", "-q", "-b", "main"], cwd=self.qs, check=True)
        r = subprocess.run(["bash", str(ROOT / "qs" / "einrichten.sh"), str(self.qs)], capture_output=True, text=True,
                           env={**os.environ, "HOME": str(self.heim)})
        assert r.returncode == 0, r.stderr
        (self.bin / "claude").write_text(STUB, encoding="utf-8")
        (self.bin / "claude").chmod(0o755)
        self.ort(f"{self.qs}\n")
        self.fragen = self.basis / "fragen.md"
        self.fragen.write_text("1. Ist das sicher?\n", encoding="utf-8")

    def ort(self, inhalt: str | None, bom=False):
        d = self.heim / ".config" / "claude-tools"
        d.mkdir(parents=True, exist_ok=True)
        if inhalt is None:
            (d / "qs-ort.txt").unlink(missing_ok=True)
        else:
            (d / "qs-ort.txt").write_text(("﻿" if bom else "") + inhalt, encoding="utf-8")

    def lauf(self, rolle, titel, *extra, modus="erfolg", fragen=None, path=None):
        self.protokoll.unlink(missing_ok=True)
        env = {**os.environ, "HOME": str(self.heim), "STUB_MODUS": modus, "STUB_PROTOKOLL": str(self.protokoll),
               "PATH": path if path is not None else f"{self.bin}:{os.environ['PATH']}"}
        args = [str(WERKZEUG), "auftrag", rolle, "--titel", titel, "--fragen", str(fragen or self.fragen),
                "--projekt", str(self.projekt), *extra]
        return subprocess.run(args, capture_output=True, text=True, env=env)

    def aufrufe(self):
        if not self.protokoll.exists():
            return []
        return [json.loads(z) for z in self.protokoll.read_text(encoding="utf-8").splitlines()]

    def buero(self, rolle):
        return self.qs / f"buero-{rolle}"


def regeln_aus(argv):
    i = argv.index("--allowedTools")
    return argv[i + 1:argv.index("--")]


def rp(p: Path) -> str:
    return "//" + str(p).lstrip("/")


def main():
    with tempfile.TemporaryDirectory() as t:
        u = Umgebung(Path(t))
        b = u.buero("architektur")

        # 1. Erfolg mit Verzeichnis als Gegenstand
        r = u.lauf("architektur", "api-pruefen", "--gegenstand", str(u.gegenstand))
        check("1 exit 0", r.returncode == 0, r.stderr)
        ziel = u.projekt / "docs" / "gutachten" / f"{DATUM}-architektur-api-pruefen"
        check("1 kopie gutachten", (ziel / "gutachten.md").is_file())
        check("1 kopie anlage", (ziel / "anlagen" / "a.txt").is_file())
        check("1 gesamturteil", "Gesamturteil: Taugt." in r.stdout, r.stdout)
        ordner = f"{DATUM}-api-pruefen"
        check("1 auftrag.md", (b / "eingang" / ordner / "auftrag.md").is_file())
        check("1 lauf.json", (b / "eingang" / ordner / "lauf.json").is_file())
        a = u.aufrufe()
        check("1 ein aufruf", len(a) == 1)
        if a:
            argv = a[0]["argv"]
            check("1 cwd büro", Path(a[0]["cwd"]).resolve() == b.resolve(), a[0]["cwd"])
            for teil in (["--permission-prompts", "none"], ["--setting-sources", "project,local"]):
                i = argv.index(teil[0]) if teil[0] in argv else -1
                check(f"1 {teil[0]}", i >= 0 and argv[i + 1] == teil[1])
            check("1 strict-mcp", "--strict-mcp-config" in argv)
            for verboten in ("--dangerously-skip-permissions", "bypassPermissions", "acceptEdits"):
                check(f"1 kein {verboten}", verboten not in argv)
            g = rp(u.gegenstand) + "/**"
            aus = rp(b / "ausgang" / ordner) + "/**"
            idx = rp(b / "ausgang" / "INDEX.md")
            soll = [f"Read({g})", f"Grep({g})", f"Glob({g})", f"Write({aus})", f"Edit({aus})", f"Write({idx})",
                    f"Edit({idx})"]
            check("1 regeln exakt", regeln_aus(argv) == soll, regeln_aus(argv))

        # 2. Datei als Gegenstand → ohne /**
        r = u.lauf("architektur", "datei", "--gegenstand", str(u.gegenstand / "app.py"))
        check("2 exit 0", r.returncode == 0, r.stderr)
        a = u.aufrufe()
        check("2 regel datei", a and f"Read({rp(u.gegenstand / 'app.py')})" in regeln_aus(a[0]["argv"]))

        # 3. fue ohne Gegenstand: nur Web
        r = u.lauf("fue", "vergleich")
        check("3 exit 0", r.returncode == 0, r.stderr)
        a = u.aufrufe()
        rg = regeln_aus(a[0]["argv"]) if a else []
        check("3 web", "WebSearch" in rg and "WebFetch" in rg, rg)
        check("3 kein read", not any(x.startswith(("Read(", "Grep(", "Glob(")) for x in rg), rg)

        # 4. fue mit Gegenstand → 64
        r = u.lauf("fue", "mitpfad", "--gegenstand", str(u.gegenstand))
        check("4 exit 64", r.returncode == 64, r.stderr)
        check("4 kein aufruf", not u.aufrufe())

        # 5. Gegenstände, die abgelehnt werden
        (u.heim / ".ssh").mkdir()
        (u.heim / ".claude").mkdir(exist_ok=True)
        (u.heim / ".claude" / "x").mkdir()
        (u.basis / "mit leer").mkdir()
        (u.gegenstand / "link").symlink_to(u.heim / ".ssh")
        faelle = {"home": str(u.heim), "wurzel": "/", "eltern": str(u.basis), "qs": str(b / "eingang"),
                  "ssh": str(u.heim / ".ssh"), "claude": str(u.heim / ".claude" / "x"), "relativ": "gegenstand",
                  "leer": str(u.basis / "mit leer"), "glob": str(u.gegenstand) + "/*", "fehlt": str(u.basis / "nix"),
                  "symlink": str(u.gegenstand / "link")}
        vorher = sorted(p.name for p in (b / "eingang").iterdir())
        for name, g in faelle.items():
            r = u.lauf("architektur", f"abgelehnt-{name}", "--gegenstand", g)
            check(f"5 {name} exit 64", r.returncode == 64, f"{r.returncode} {r.stderr}")
            check(f"5 {name} kein aufruf", not u.aufrufe())
        check("5 eingang unverändert", sorted(p.name for p in (b / "eingang").iterdir()) == vorher)
        (u.gegenstand / "link").unlink()

        # 6. Ablehnung im Lauf → 2, keine Kopie
        r = u.lauf("architektur", "ablehnung", "--gegenstand", str(u.gegenstand), modus="ablehnung")
        check("6 exit 2", r.returncode == 2, r.stderr)
        check("6 meldung", "abgelehnt: Read /x" in r.stderr, r.stderr)
        check("6 ordner genannt", f"{b / 'eingang' / (DATUM + '-ablehnung')}" in r.stderr, r.stderr)
        check("6 keine kopie", not (u.projekt / "docs" / "gutachten" / f"{DATUM}-architektur-ablehnung").exists())

        # 7. Budget → 3
        r = u.lauf("architektur", "budget", "--gegenstand", str(u.gegenstand), modus="budget")
        check("7 exit 3", r.returncode == 3, r.stderr)
        check("7 subtype", "error_max_budget_usd" in r.stderr, r.stderr)
        check("7 keine kopie", not (u.projekt / "docs" / "gutachten" / f"{DATUM}-architektur-budget").exists())

        # 8. ohne Gutachten / kaputte Ausgabe → 3
        r = u.lauf("architektur", "ohne", "--gegenstand", str(u.gegenstand), modus="ohne")
        check("8 ohne exit 3", r.returncode == 3, r.stderr)
        r = u.lauf("architektur", "kaputt", "--gegenstand", str(u.gegenstand), modus="kaputt")
        check("8 kaputt exit 3", r.returncode == 3, r.stderr)

        # 9. gleicher Titel am selben Tag → 64, nichts überschrieben
        alt = (b / "eingang" / ordner / "auftrag.md").read_text(encoding="utf-8")
        r = u.lauf("architektur", "api-pruefen", "--gegenstand", str(u.gegenstand))
        check("9 exit 64", r.returncode == 64, r.stderr)
        check("9 kein aufruf", not u.aufrufe())
        check("9 unverändert", (b / "eingang" / ordner / "auftrag.md").read_text(encoding="utf-8") == alt)

        # 10. QS-Ort
        u.ort(None)
        r = u.lauf("architektur", "ort-fehlt", "--gegenstand", str(u.gegenstand))
        check("10 fehlt exit 1", r.returncode == 1 and "qs-ort.txt" in r.stderr, r.stderr)
        u.ort(f"\n{u.qs}\r\n\n", bom=True)
        r = u.lauf("architektur", "ort-bom", "--gegenstand", str(u.gegenstand))
        check("10 bom exit 0", r.returncode == 0, r.stderr)
        u.ort(f"{u.qs}\n{u.qs}\n")
        r = u.lauf("architektur", "ort-zwei", "--gegenstand", str(u.gegenstand))
        check("10 zwei zeilen exit 1", r.returncode == 1, r.stderr)
        u.ort("qs\n")
        r = u.lauf("architektur", "ort-relativ", "--gegenstand", str(u.gegenstand))
        check("10 relativ exit 1", r.returncode == 1, r.stderr)
        u.ort(f"{u.qs}\n")

        # 11. Eingaben
        for titel in ("Groß", "a b", "a" * 61, "-a", "a--b"):
            r = u.lauf("architektur", titel, "--gegenstand", str(u.gegenstand))
            check(f"11 titel {titel[:8]!r} exit 64", r.returncode == 64, r.stderr)
        leer = u.basis / "leer.md"
        leer.write_text("  \n", encoding="utf-8")
        r = u.lauf("architektur", "leer", "--gegenstand", str(u.gegenstand), fragen=leer)
        check("11 leere fragen exit 64", r.returncode == 64, r.stderr)
        r = u.lauf("gibtsnicht", "rolle", "--gegenstand", str(u.gegenstand))
        check("11 rolle exit 1", r.returncode == 1, r.stderr)
        r = u.lauf("architektur", "kein-gegenstand")
        check("11 ohne gegenstand exit 64", r.returncode == 64, r.stderr)
        r = u.lauf("architektur", "budget-null", "--gegenstand", str(u.gegenstand), "--budget", "0")
        check("11 budget 0 exit 64", r.returncode == 64, r.stderr)
        r = u.lauf("architektur", "falsch", "--gegenstand", str(u.gegenstand), "--unbekannt")
        check("11 unbekannte option exit 64", r.returncode == 64, r.stderr)
        check("11 nie aufgerufen", not u.aufrufe())

        # 12. claude nicht im PATH
        nur_python = u.basis / "nur-python"  # nie ein echtes claude neben python3 (Homebrew) erreichen
        nur_python.mkdir()
        (nur_python / "python3").symlink_to(sys.executable)
        r = u.lauf("architektur", "ohne-claude", "--gegenstand", str(u.gegenstand), path=str(nur_python))
        check("12 exit 1", r.returncode == 1 and "claude" in r.stderr, r.stderr)

        # 13. Zeitlimit
        r = u.lauf("architektur", "schlaf", "--gegenstand", str(u.gegenstand), "--zeitlimit", "1", modus="schlaf")
        check("13 exit 3", r.returncode == 3 and "Zeitlimit" in r.stderr, r.stderr)

    print(f"test_qs_beauftragen: {OK} ok, {FAIL} fehlgeschlagen")
    return 1 if FAIL else 0


if __name__ == "__main__":
    sys.exit(main())
