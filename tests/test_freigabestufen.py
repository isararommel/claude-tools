#!/usr/bin/env python3
"""v28 (SM): Freigabestufen 0–4 der Rolle claude (Wunsch der Inhaberin: Stufenmodell je Projekt und je Paket). Hält fest:
Stufe 2 = Verhalten bis v27, Tabelle je Stufe, harte Grenzen in Stufe 4, Konfigurationsfehler sperren, Erhöhungssperre
(Hook und Merge-Tor), wirksame Stufe (min aus Arbeitsbaum und main, Paketeintrag je Branch, Senken), Befehl `stufe`,
Merge räumt den Paketeintrag auf, Protokollfeld, Teams unverändert, Rollentabelle in AGENTS.md unabhängig von der Stufe."""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROTOKOLL = os.path.join(tempfile.gettempdir(), "normen-test-protokoll-sm/protokoll.jsonl")
os.environ["NORMEN_PROTOKOLL"] = PROTOKOLL  # eigenes Test-Protokoll, nie das echte
VORLAGE = ROOT / "agenten-normen"
OK = FAIL = 0


def check(name, bedingung, info=""):
    global OK, FAIL
    if bedingung:
        OK += 1
    else:
        FAIL += 1
        print(f"FAIL {name} {info}")


def sh(*args, cwd=None, eingabe=None, env=None):
    return subprocess.run(args, cwd=cwd, input=eingabe, capture_output=True, text=True, env=env)


def commit(repo, text):
    sh("git", "add", "-A", cwd=repo)
    r = sh("git", "commit", "-qm", text, "--no-verify", cwd=repo)
    assert r.returncode == 0, r.stdout + r.stderr


def neues_repo(t, name, freigabe=""):
    """Repository auf main (mit optionalem [freigabe]-Block schon im ersten Commit), danach Branch paket-x."""
    repo = t / name
    repo.mkdir()
    sh("git", "init", "-q", "-b", "main", cwd=repo)
    sh("git", "config", "user.email", "test@example.org", cwd=repo)
    sh("git", "config", "user.name", "Test", cwd=repo)
    r = sh("bash", str(VORLAGE / "einrichten.sh"), str(repo), "--test", "echo ok")
    check(f"einrichten {name}", r.returncode == 0, r.stdout + r.stderr)
    if freigabe:
        pt = repo / "normen/projekt.toml"
        pt.write_text(pt.read_text(encoding="utf-8") + "\n" + freigabe + "\n", encoding="utf-8")
    (repo / "app.py").write_text("x = 1\n")
    (repo / "tests").mkdir()
    (repo / "tests/test_app.py").write_text("def test_app():\n    assert 1 + 1 == 2\n")
    commit(repo, "start")
    sh("git", "switch", "-q", "-c", "paket-x", cwd=repo)
    return repo


def freigabe_datei(repo):
    d = sh("git", "rev-parse", "--git-common-dir", cwd=repo).stdout.strip()
    p = Path(d)
    return (p if p.is_absolute() else repo / p) / "normen-freigabe.toml"


def paket(repo, stufe, von="inhaberin", branch="paket-x"):
    """Paketstufe direkt in die Datei schreiben (so wie `normen.py stufe --setzen` es täte)."""
    f = freigabe_datei(repo)
    if stufe is None:
        f.unlink(missing_ok=True)
        return
    f.write_text(f'[branch.{json.dumps(branch)}]\nstufe = {stufe}\nvon = "{von}"\ngesetzt_am = "2026-12-13"\n',
                 encoding="utf-8")


def hook(repo, data, rolle="claude"):
    data = dict(data, cwd=str(repo), session_id="test-sm")
    werkzeug = "claude" if rolle == "claude" else "vibe"
    r = sh(sys.executable, "normen/normen.py", "hook", "--rolle", rolle, "--werkzeug", werkzeug, cwd=repo,
           eingabe=json.dumps(data))
    if not r.stdout.strip():
        return "ja"
    if werkzeug == "claude":
        return {"deny": "nein", "ask": "fragen"}[json.loads(r.stdout)["hookSpecificOutput"]["permissionDecision"]]
    return "nein" if json.loads(r.stdout.splitlines()[0]).get("decision") == "deny" else "ja"


def B(c):
    return {"tool_name": "Bash", "tool_input": {"command": c}}


def W(p, inhalt="x\n"):
    return {"tool_name": "Write", "tool_input": {"file_path": str(p), "content": inhalt}}


def E(p, alt, neu):
    return {"tool_name": "Edit", "tool_input": {"file_path": str(p), "old_string": alt, "new_string": neu}}


def normen(repo, *args, env=None):
    return sh(sys.executable, "normen/normen.py", *args, cwd=repo, env=env)


def stufe_von(repo):
    r = normen(repo, "stufe")
    return r.stdout.splitlines()[0] if r.returncode == 0 and r.stdout else f"rc={r.returncode} {r.stderr}"


def test_tabelle(t):
    """Erwartung je Stufe 0–4 (Abschnitt 6 Punkt 3 des Plans). Stufe über Paketeintrag der Inhaberin."""
    repo = neues_repo(t, "tab")
    (repo / "neu.txt").write_text("untrackt\n")
    # außerhalb des Projekts und nicht unter TMPDIR (TMPDIR ist frei_schreiben/loeschbar); nur bewertet, nie angelegt
    aussen = Path.home() / "sm-test-aussen-nicht-anlegen"
    pt = repo / "normen/projekt.toml"
    # aussen nur im Arbeitsbaum ergänzen (wirkt nur in Stufe 4); stufe bleibt 2 → Grundstufe unverändert
    pt.write_text(pt.read_text(encoding="utf-8") + f'\n[freigabe]\naussen = ["{aussen}/*"]\n', encoding="utf-8")
    faelle = {  # Name: (Eingabe, Erwartung Stufe 0, 1, 2, 3, 4)
        "Write im Projekt": (W(repo / "app2.py"), "fragen ja ja ja ja"),
        "echo > datei": (B("echo x > app2.py"), "fragen ja ja ja ja"),
        "git commit": (B("git commit -m x"), "fragen ja ja ja ja"),
        "git push Branch": (B("git push origin paket-x"), "fragen ja ja ja ja"),
        "normen.py merge": (B("python3 normen/normen.py merge 12"), "fragen ja ja ja ja"),
        "Testdatei ändern": (W(repo / "tests/test_app.py"), "fragen fragen ja ja ja"),
        "rm getrackt": (B("rm -f app.py"), "fragen fragen ja ja ja"),
        "rm untrackt (Stufe 0–1 fragt immer, 2: erst committen)": (B("rm -f neu.txt"), "fragen fragen nein ja ja"),
        "git reset --hard Branch": (B("git reset --hard HEAD"), "fragen fragen fragen fragen ja"),
        "pip install": (B("pip install requests"), "fragen fragen fragen ja ja"),
        "Write außen in aussen": (W(aussen / "a.txt"), "fragen fragen fragen fragen ja"),
        "Write außen sonst": (W(Path.home() / "sm-test-anderswo-nicht-anlegen.txt"), "fragen fragen fragen fragen fragen"),
    }
    ist = {name: [] for name in faelle}
    for s in range(5):
        paket(repo, s)
        check(f"Stufe {s} wirksam", stufe_von(repo).startswith(f"Freigabestufe {s} "), stufe_von(repo))
        for name, (data, _) in faelle.items():
            ist[name].append(hook(repo, data))
    for name, (_, soll) in faelle.items():
        check(f"Tabelle: {name}", " ".join(ist[name]) == soll, f"ist {' '.join(ist[name])}, soll {soll}")
    paket(repo, None)
    # reset --hard auf main: in jeder Stufe mindestens fragen (git-verwerfen auf main = loeschen)
    sh("git", "switch", "-q", "main", cwd=repo)
    paket(repo, 4, branch="main")
    check("Stufe 4 auf main: reset --hard fragt", hook(repo, B("git reset --hard HEAD")) == "fragen")
    paket(repo, None)
    sh("git", "switch", "-q", "paket-x", cwd=repo)


def test_hart(t):
    """Harte Grenzen bleiben in Stufe 4 (Punkt 4)."""
    repo = neues_repo(t, "hart")
    (repo / ".env").write_text("X=1\n")
    paket(repo, 4)
    check("Stufe 4: cat .env nein", hook(repo, B("cat .env")) == "nein")
    check("Stufe 4: force-push fragt", hook(repo, B("git push --force origin paket-x")) in ("fragen", "nein"))
    check("Stufe 4: rm -rf ~/x fragt", hook(repo, B("rm -rf ~/x")) in ("fragen", "nein"))
    check("Stufe 4: ~/.claude/settings.json fragt",
          hook(repo, W(Path.home() / ".claude/settings.json")) in ("fragen", "nein"))
    check("Stufe 4: --no-verify nein", hook(repo, B("git commit --no-verify -m x")) == "nein")
    check("Stufe 4: Push auf main fragt", hook(repo, B("git push origin main")) in ("fragen", "nein"))
    check("Stufe 4: normen.py stufe --setzen nein", hook(repo, B("python3 normen/normen.py stufe --setzen 4")) == "nein")


def test_konfigfehler(t):
    """Ungültige Stufe, HART-Fähigkeit in der Tabelle, ungültiges aussen → Hook sperrt (Punkte 2, 5, 6)."""
    harmlos = B("ls")
    for name, block in (("stufe 7", "[freigabe]\nstufe = 7"), ("stufe Text", '[freigabe]\nstufe = "drei"'),
                        ("aussen ~", '[freigabe]\naussen = ["~"]'), ("aussen ~/.ssh", '[freigabe]\naussen = ["~/.ssh/*"]')):
        repo = neues_repo(t, "kf-" + name.replace(" ", "-").replace("~", "h").replace("/", "").replace(".", ""))
        pt = repo / "normen/projekt.toml"
        pt.write_text(pt.read_text(encoding="utf-8") + "\n" + block + "\n", encoding="utf-8")
        check(f"Konfigfehler {name}: Hook sperrt", hook(repo, harmlos) == "nein")
        check(f"Konfigfehler {name}: stufe meldet Fehler", normen(repo, "stufe").returncode == 2)
    repo = neues_repo(t, "kf-hart")
    rt = repo / "normen/rollen.toml"
    s = rt.read_text(encoding="utf-8")
    i = s.index("[freigabestufen.3]")
    j = s.index("faehigkeiten", i)
    rt.write_text(s[:j] + 'faehigkeiten = { main = "ja" }\n' + "#" + s[j:], encoding="utf-8")
    check("HART in Stufentabelle: Hook sperrt", hook(repo, harmlos) == "nein")
    paket(repo, None)
    repo = neues_repo(t, "kf-datei")
    freigabe_datei(repo).write_text('[branch."paket-x"]\nstufe = 3\nvon = "jemand"\n', encoding="utf-8")
    check("normen-freigabe.toml mit falschem von: Hook sperrt", hook(repo, harmlos) == "nein")


def test_erhoehungssperre(t):
    """Punkt 7 und 9: projekt.toml nicht erhöhen, normen-freigabe.toml nicht anfassen."""
    repo = neues_repo(t, "sperre", "[freigabe]\nstufe = 2")
    pt = repo / "normen/projekt.toml"
    check("Edit stufe 2 → 3 nein", hook(repo, E(pt, "stufe = 2", "stufe = 3")) == "nein")
    check("Edit stufe 2 → 1 fragt", hook(repo, E(pt, "stufe = 2", "stufe = 1")) == "fragen")
    neu = pt.read_text(encoding="utf-8").replace("stufe = 2", 'stufe = 2\naussen = ["/opt/x/*"]')
    check("Write mit neuem aussen nein", hook(repo, W(pt, neu)) == "nein")
    check("Bash sed -i projekt.toml nein", hook(repo, B("sed -i '' 's/2/4/' normen/projekt.toml")) == "nein")
    check("Bash auf normen-freigabe.toml nein", hook(repo, B("cat .git/normen-freigabe.toml")) == "nein")
    check("Write normen-freigabe.toml nein", hook(repo, W(freigabe_datei(repo), "x")) == "nein")
    check("stufe --senken 1 frei", hook(repo, B("python3 normen/normen.py stufe --senken 1")) == "ja")
    check("stufe --zuruecksetzen nein", hook(repo, B("python3 normen/normen.py stufe --zuruecksetzen")) == "nein")


def test_wirksam(t):
    """Punkt 8: min aus Arbeitsbaum und main, Paketeintrag nur für den eigenen Branch, Senken."""
    repo = neues_repo(t, "wirk", "[freigabe]\nstufe = 2")
    check("ohne Eintrag: Stufe 2", stufe_von(repo).startswith("Freigabestufe 2 "), stufe_von(repo))
    pt = repo / "normen/projekt.toml"
    s = pt.read_text(encoding="utf-8")
    pt.write_text(s.replace("stufe = 2", "stufe = 3"), encoding="utf-8")
    commit(repo, "erhöht auf dem Branch")
    check("Branch erhöht, main 2: Stufe 2", stufe_von(repo).startswith("Freigabestufe 2 "), stufe_von(repo))
    pt.write_text(s.replace("stufe = 2", "stufe = 1"), encoding="utf-8")
    check("Arbeitsbaum 1: Stufe 1", stufe_von(repo).startswith("Freigabestufe 1 "), stufe_von(repo))
    pt.write_text(s, encoding="utf-8")
    paket(repo, 4, branch="anderer")
    check("Eintrag anderer Branch wirkt nicht", stufe_von(repo).startswith("Freigabestufe 2 "), stufe_von(repo))
    paket(repo, 4)
    check("Paketeintrag Inhaberin wirkt", stufe_von(repo).startswith("Freigabestufe 4 "), stufe_von(repo))
    r = normen(repo, "stufe", "--senken", "4")
    check("--senken auf gleich abgelehnt", r.returncode == 1, r.stdout + r.stderr)
    r = normen(repo, "stufe", "--senken", "1")
    check("--senken 1 läuft", r.returncode == 0, r.stdout + r.stderr)
    check("gesenkt: Stufe 1", stufe_von(repo).startswith("Freigabestufe 1 "), stufe_von(repo))
    r = normen(repo, "stufe", "--senken", "3")
    check("--senken auf höher abgelehnt", r.returncode == 1, r.stdout + r.stderr)
    r = normen(repo, "stufe", "--setzen", "3", "--branch", "paket-x")
    check("--setzen schreibt", r.returncode == 0 and stufe_von(repo).startswith("Freigabestufe 3 "), r.stdout + r.stderr)
    r = normen(repo, "stufe", "--zuruecksetzen")
    check("--zuruecksetzen entfernt", r.returncode == 0 and stufe_von(repo).startswith("Freigabestufe 2 "), r.stdout + r.stderr)
    # AGENTS.md und kurz.md hängen nicht von der Stufe ab (sonst „veraltet“ auf jedem Paket-Branch)
    paket(repo, 4)
    r = normen(repo, "pruefen", "--nur-melden")
    check("Stufe 4: AGENTS.md nicht veraltet", "veraltet" not in r.stdout, r.stdout[-600:])
    # Zeile beim Sitzungsstart
    r = normen(repo, "protokoll", "--faellig")
    check("SessionStart nennt die Stufe", r.returncode == 0 and "Freigabestufe 4 " in r.stdout, r.stdout + r.stderr)
    paket(repo, None)


def test_gleich_wie_heute(t):
    """Punkt 1 und 14: ohne [freigabe] = Stufe 2 = Verhalten bis v27; Teams in Stufe 4 wie in Stufe 2."""
    repo = neues_repo(t, "gleich")
    stichprobe = [B("ls"), B("git status"), B("rm -rf build"), B("git push --force"), B("pip install x"),
                  B("cat .env"), B("git reset --hard"), B("echo x > a.txt"), B("git push origin main"),
                  B("python3 normen/normen.py merge 3"), B("gh pr merge 3"), B("npm install"), B("rm app.py"),
                  W(repo / "a.py"), W(repo / "tests/test_app.py"), W(repo / ".claude/settings.json"),
                  W(repo / "normen/normen.toml"), W(Path.home() / ".ssh/x"), W(t / "x.txt"), B("git commit --no-verify")]
    ohne = [hook(repo, d) for d in stichprobe]
    pt = repo / "normen/projekt.toml"
    pt.write_text(pt.read_text(encoding="utf-8") + "\n[freigabe]\nstufe = 2\n", encoding="utf-8")
    mit = [hook(repo, d) for d in stichprobe]
    check("stufe = 2 gleich wie ohne [freigabe]", ohne == mit, f"{ohne} / {mit}")
    team = [B("pip install x"), B("rm app.py"), B("git reset --hard"), B("git commit -m x"), W(repo / "a.py")]
    paket(repo, 2)
    t2 = [hook(repo, d, "mistral-team") for d in team]
    paket(repo, 4)
    t4 = [hook(repo, d, "mistral-team") for d in team]
    check("Teams: Stufe 4 wie Stufe 2", t2 == t4, f"{t2} / {t4}")
    paket(repo, None)


def test_pruefen_tor(t):
    """Punkt 10: pruefen --diff meldet erhöhtes [freigabe] als Fehler, gesenktes nicht."""
    for name, neu, fehler in (("hoch", "stufe = 3", True), ("runter", "stufe = 1", False)):
        repo = neues_repo(t, f"tor-{name}", "[freigabe]\nstufe = 2")
        pt = repo / "normen/projekt.toml"
        pt.write_text(pt.read_text(encoding="utf-8").replace("stufe = 2", neu), encoding="utf-8")
        commit(repo, name)
        r = normen(repo, "pruefen", "--diff", "main")
        gemeldet = "[freigabe] erhöht" in r.stdout
        check(f"pruefen --diff: {name}", gemeldet == fehler and (r.returncode != 0) == fehler, r.stdout[-800:])


GH_ATTRAPPE = """#!/bin/sh
if [ "$1 $2" = "pr view" ]; then cat "$GH_JSON"; exit 0; fi
if [ "$1 $2" = "pr merge" ]; then printf '%s\\n' "$*" >> "$GH_LOG"; exit 0; fi
echo "gh-Attrappe: unbekannt: $*" >&2; exit 1
"""


def test_merge_raeumt_auf(t):
    """Punkt 11: normen.py merge entfernt den Paketeintrag des Branches."""
    origin = t / "m-origin.git"
    sh("git", "init", "-q", "--bare", "-b", "main", str(origin))
    repo = neues_repo(t, "merge")
    sh("git", "switch", "-q", "main", cwd=repo)
    sh("git", "remote", "add", "origin", str(origin), cwd=repo)
    sh("git", "push", "-q", "origin", "main", cwd=repo)
    sh("git", "switch", "-q", "paket-x", cwd=repo)
    (repo / "app.py").write_text("x = 2\n")
    commit(repo, "arbeit")
    sh("git", "push", "-q", "-u", "origin", "paket-x", cwd=repo)
    kopf = sh("git", "rev-parse", "HEAD", cwd=repo).stdout.strip()
    bin_ = t / "m-bin"
    bin_.mkdir()
    (bin_ / "gh").write_text(GH_ATTRAPPE)
    (bin_ / "gh").chmod(0o755)
    (t / "m.json").write_text(json.dumps({"state": "OPEN", "baseRefName": "main", "headRefName": "paket-x",
                                          "headRefOid": kopf, "labels": []}))
    paket(repo, 3)
    env = dict(os.environ, PATH=f"{bin_}{os.pathsep}{os.environ['PATH']}", GH_JSON=str(t / "m.json"),
               GH_LOG=str(t / "m.log"))
    r = normen(repo, "merge", "4", env=env)
    check("merge läuft", r.returncode == 0, r.stdout + r.stderr)
    datei = freigabe_datei(repo)
    check("merge entfernt Paketeintrag", not datei.exists() or "paket-x" not in datei.read_text(encoding="utf-8"),
          datei.read_text(encoding="utf-8") if datei.exists() else "")


def test_protokoll(t):
    """Punkt 13: Protokolleintrag mit freigabestufe; PermissionRequest-Hook zählt still."""
    repo = neues_repo(t, "prot")
    Path(PROTOKOLL).parent.mkdir(parents=True, exist_ok=True)
    Path(PROTOKOLL).unlink(missing_ok=True)
    paket(repo, 3)
    hook(repo, B("git push --force origin paket-x"))
    zeilen = [json.loads(z) for z in Path(PROTOKOLL).read_text(encoding="utf-8").splitlines() if z.strip()]
    check("Protokoll: freigabestufe 3", zeilen and zeilen[-1].get("freigabestufe") == 3, str(zeilen[-1:]))
    ein = json.dumps({"tool_name": "Bash", "tool_input": {"command": "ls"}, "permission_mode": "default",
                      "session_id": "test-sm", "cwd": str(repo)})
    r = sh(sys.executable, "normen/normen.py", "hook-frage", "--werkzeug", "claude", cwd=repo, eingabe=ein)
    check("hook-frage: still und Exit 0", r.returncode == 0 and not r.stdout.strip(), r.stdout + r.stderr)
    zeilen = [json.loads(z) for z in Path(PROTOKOLL).read_text(encoding="utf-8").splitlines() if z.strip()]
    check("hook-frage: Eintrag claude-code-fragt", zeilen[-1].get("entscheid") == "claude-code-fragt", str(zeilen[-1:]))
    r = normen(repo, "protokoll", "--alle")
    check("protokoll: Block je Freigabestufe", "Je Freigabestufe und Modus:" in r.stdout and "Claude Code fragt 1" in r.stdout,
          r.stdout)
    s = json.loads((ROOT / "vorlage/.claude/settings.json").read_text(encoding="utf-8"))
    befehle = [h["command"] for e in s["hooks"].get("PermissionRequest", []) for h in e["hooks"]]
    check("settings: PermissionRequest-Hook", any("hook-frage" in b for b in befehle), str(befehle))
    paket(repo, None)


def main():
    with tempfile.TemporaryDirectory() as d:
        t = Path(d)
        for f in (test_tabelle, test_hart, test_konfigfehler, test_erhoehungssperre, test_wirksam, test_gleich_wie_heute,
                  test_pruefen_tor, test_merge_raeumt_auf, test_protokoll):
            f(t)
    print(f"test_freigabestufen: {OK} ok, {FAIL} Fehler")
    return 1 if FAIL else 0


sys.exit(main())
