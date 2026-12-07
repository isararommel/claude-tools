#!/usr/bin/env python3
"""v22 (KS): Umstieg eines mit v21 eingerichteten Projekts. Das alte normen.py führt `aktualisieren` aus, danach
`multi-ki/einrichten.sh` ohne --sperre. Erwartet: knappe kurz.md, ersetzter CLAUDE-Abschnitt, Sperrpfad bleibt
(projekt.toml und kurz.md), `pruefen` ohne Fehler. v21-Quelle per `git archive` aus dem Commit von main vor v22."""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
V21 = "593e979"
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


with tempfile.TemporaryDirectory() as t:
    alt, proj = Path(t) / "v21", Path(t) / "projekt"
    alt.mkdir()
    proj.mkdir()
    archiv = subprocess.run(["git", "-C", str(ROOT), "archive", V21], capture_output=True)
    check("v21-Quelle aus git", archiv.returncode == 0, archiv.stderr.decode()[:200])
    subprocess.run(["tar", "-x", "-C", str(alt)], input=archiv.stdout, check=True)
    sh("git", "init", "-q", "-b", "main", cwd=proj)
    r = sh("bash", str(alt / "einrichten.sh"), str(proj), "--test", "true", "--sperre", "daten/")
    check("v21 eingerichtet", r.returncode == 0 and "| inhaberin |" in (proj / "normen/kurz.md").read_text(), r.stderr)
    sh("git", "-c", "user.email=t@t", "-c", "user.name=t", "add", "-A", cwd=proj)
    sh("git", "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "v21", cwd=proj)

    r = sh(sys.executable, "normen/normen.py", "aktualisieren", "--quelle", str(ROOT), cwd=proj)
    kurz = (proj / "normen/kurz.md").read_text(encoding="utf-8")
    check("aktualisieren mit altem normen.py", r.returncode == 0 and "v21 → v23" in r.stdout, r.stdout + r.stderr)
    check("kurz.md ist v23 und knapp", kurz.startswith("# Agenten-Normen v23") and len(kurz.encode()) <= 5000,
          f"{len(kurz.encode())} {kurz[:60]!r}")
    check("kurz.md nennt Sperrpfad", "`daten/`" in kurz, kurz[-300:])

    r = sh("bash", str(ROOT / "multi-ki/einrichten.sh"), str(proj), "--test", "true")
    claude = (proj / "CLAUDE.md").read_text(encoding="utf-8")
    check("Abschnitt ersetzt", r.returncode == 0 and "ersetzt    CLAUDE.md" in r.stdout, r.stdout + r.stderr)
    check("neuer Abschnitt mit Endmarke", "## Arbeitsweise (Multi-KI, Kontext sparen)" in claude
          and "<!-- /multi-ki-abschnitt -->" in claude and "Multi-KI-Orchestrierung (Claude" not in claude, claude)
    check("Import bleibt", "@normen/kurz.md" in claude)
    check("Sperrpfad bleibt in projekt.toml", '"daten/"' in (proj / "normen/projekt.toml").read_text(encoding="utf-8"))

    aus = sh(sys.executable, "normen/normen.py", "pruefen", cwd=proj).stdout
    check("pruefen ohne Fehler", "— 0 Fehler" in aus, aus[-600:])
    check("S11 ohne Hinweis", "S11-KURZER-KONTEXT" not in aus, aus[-600:])

with tempfile.TemporaryDirectory() as t:
    # Sperrpfad nur von Hand im alten Abschnitt (nicht in projekt.toml): Abbruch ohne Änderung statt stillem Verlust
    alt, proj = Path(t) / "v21", Path(t) / "projekt"
    alt.mkdir()
    proj.mkdir()
    archiv = subprocess.run(["git", "-C", str(ROOT), "archive", V21], capture_output=True)
    subprocess.run(["tar", "-x", "-C", str(alt)], input=archiv.stdout, check=True)
    sh("git", "init", "-q", "-b", "main", cwd=proj)
    sh("bash", str(alt / "einrichten.sh"), str(proj), "--test", "true", "--sperre", "daten/")
    c = proj / "CLAUDE.md"
    vorher = c.read_text(encoding="utf-8").replace("  - `daten/`\n", "  - `daten/`\n  - `privat/`\n")
    c.write_text(vorher, encoding="utf-8")
    r = sh("bash", str(ROOT / "multi-ki/einrichten.sh"), str(proj), "--test", "true")
    check("Handeintrag: Abbruch", r.returncode != 0 and "privat/" in r.stderr, r.stdout + r.stderr)
    check("Handeintrag: CLAUDE.md unverändert", c.read_text(encoding="utf-8") == vorher)
    check("Handeintrag: keine Sicherung angelegt", not any(p.name.startswith("CLAUDE.md.bak-") and
                                                          p.read_text(encoding="utf-8") == vorher for p in proj.iterdir()))

print(f"test_umstieg: {OK} ok, {FAIL} fehlgeschlagen")
sys.exit(1 if FAIL else 0)
