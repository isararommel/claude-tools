#!/usr/bin/env python3
"""Tests für einrichten-hier.sh (v21, TD1-1): nach erfolgreicher Einrichtung löscht es sich selbst und NEUES-REPOSITORY.md,
nur wenn die Kopie byte-gleich mit einer eingecheckten Fassung der Quelle ist; geänderte Kopien bleiben mit Hinweis.
Eigene Temp-Quelle (Kopie des Arbeitsbaums, committet), damit auch ungecommittete Änderungen geprüft werden."""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault("NORMEN_PROTOKOLL", os.path.join(tempfile.gettempdir(), "normen-test-protokoll/protokoll.jsonl"))
OK = FAIL = 0
DATEIEN = ("einrichten-hier.sh", "NEUES-REPOSITORY.md")


def check(name, bedingung, info=""):
    global OK, FAIL
    if bedingung:
        OK += 1
    else:
        FAIL += 1
        print(f"FAIL {name} {info}")


def sh(*args, cwd=None, env=None):
    return subprocess.run(args, cwd=cwd, capture_output=True, text=True, env=env)


def git(cwd, *args):
    return sh("git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false", *args, cwd=cwd)


def quelle_anlegen(t):
    q = Path(t) / "quelle"
    q.mkdir()
    for d in ("agenten-normen", "multi-ki", "vorlage", "vorlage-benutzer"):
        shutil.copytree(ROOT / d, q / d, ignore=shutil.ignore_patterns("__pycache__"))
    for f in ("einrichten.sh",) + DATEIEN:
        shutil.copy2(ROOT / f, q / f)
    git(q, "init", "-q", "-b", "main")
    git(q, "add", "-A")
    git(q, "commit", "-q", "-m", "quelle")
    return q


def projekt(t, name, q):
    p = Path(t) / name
    p.mkdir()
    git(p, "init", "-q", "-b", "main")
    for f in DATEIEN:
        shutil.copy2(q / f, p / f)
    return p


def einrichten(p, q, *opt):
    env = dict(os.environ, CLAUDE_TOOLS=str(q))
    return sh("bash", str(p / "einrichten-hier.sh"), "--test", "echo ok", *opt, cwd=p, env=env)


with tempfile.TemporaryDirectory() as t:
    q = quelle_anlegen(t)

    # 1. unverändert → beide weg, Einrichtung vorhanden
    p = projekt(t, "p1", q)
    r = einrichten(p, q)
    check("1: Exit 0", r.returncode == 0, r.stdout + r.stderr)
    check("1: Normen eingerichtet", (p / "normen/normen.py").is_file())
    check("1: beide Kopien gelöscht", not any((p / f).exists() for f in DATEIEN), r.stdout)
    check("1: nennt Anleitung in der Quelle", "Anleitung weiter ab Schritt 5: " in r.stdout and str(q) in r.stdout, r.stdout[-400:])

    # 2. NEUES-REPOSITORY.md geändert → bleibt mit Hinweis, Skript weg
    p = projekt(t, "p2", q)
    (p / "NEUES-REPOSITORY.md").write_text((p / "NEUES-REPOSITORY.md").read_text() + "\nEigene Notiz.\n")
    r = einrichten(p, q)
    check("2: Exit 0", r.returncode == 0, r.stdout + r.stderr)
    check("2: geänderte Kopie bleibt", (p / "NEUES-REPOSITORY.md").is_file())
    check("2: Hinweis nennt Datei", "NEUES-REPOSITORY.md" in r.stdout and "bleibt" in r.stdout, r.stdout)
    check("2: Skript gelöscht", not (p / "einrichten-hier.sh").exists())

    # 3. ältere eingecheckte Fassung zählt als unverändert
    p = projekt(t, "p3", q)
    (q / "NEUES-REPOSITORY.md").write_text((q / "NEUES-REPOSITORY.md").read_text() + "\nNeuer Abschnitt.\n")
    git(q, "commit", "-q", "-am", "neuer Stand")
    r = einrichten(p, q)
    check("3: alte Fassung gelöscht", r.returncode == 0 and not (p / "NEUES-REPOSITORY.md").exists(), r.stdout[-600:] + r.stderr)

    # 4. Einrichtung scheitert → nichts gelöscht
    p = projekt(t, "p4", q)
    r = einrichten(p, q, "--unbekannt")
    check("4: Exit ≠ 0", r.returncode != 0, r.stdout + r.stderr)
    check("4: nichts gelöscht", all((p / f).is_file() for f in DATEIEN))

    # 5. Quelle ohne git → nichts gelöscht, Hinweis
    q2 = Path(t) / "quelle-ohne-git"
    shutil.copytree(q, q2, ignore=shutil.ignore_patterns(".git"))
    p = projekt(t, "p5", q2)
    r = einrichten(p, q2)
    check("5: Exit 0", r.returncode == 0, r.stdout + r.stderr)
    check("5: nichts gelöscht", all((p / f).is_file() for f in DATEIEN), r.stdout)
    check("5: Hinweis", "bleibt" in r.stdout, r.stdout)

    # 6. Symlink mit passendem Inhalt → bleibt (Review TD1)
    p = projekt(t, "p6", q)
    (p / "NEUES-REPOSITORY.md").unlink()
    (Path(t) / "ziel-der-verknuepfung.md").write_bytes((q / "NEUES-REPOSITORY.md").read_bytes())
    (p / "NEUES-REPOSITORY.md").symlink_to(Path(t) / "ziel-der-verknuepfung.md")
    r = einrichten(p, q)
    check("6: Symlink bleibt", r.returncode == 0 and (p / "NEUES-REPOSITORY.md").is_symlink(), r.stdout[-600:] + r.stderr)

    # 7. Projektordner mit Leerzeichen
    p = projekt(t, "mit leer zeichen", q)
    r = einrichten(p, q)
    check("7: Leerzeichen im Pfad", r.returncode == 0 and not any((p / f).exists() for f in DATEIEN), r.stdout[-600:] + r.stderr)

print(f"{OK} ok, {FAIL} Fehler")
sys.exit(1 if FAIL else 0)
