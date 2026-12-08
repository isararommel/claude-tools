#!/usr/bin/env python3
"""Tests für Normen v4: Rolle inhaberin, N10 Lesen frei, lesbar_extern, herkunft/aktualisieren, melden, Einstieg einrichten.sh,
Öffentlich-Prüfung (private Begriffe aus ~/.config/claude-tools/privat-begriffe.txt, falls vorhanden)."""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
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
        print(f"FAIL {name} {info}")


def sh(*args, cwd=None, eingabe=None, env=None):
    return subprocess.run(args, cwd=cwd, input=eingabe, capture_output=True, text=True, env=env)


def neues_repo(t, name, *opt):
    repo = Path(t) / name
    repo.mkdir()
    sh("git", "init", "-q", cwd=repo)
    r = sh("bash", str(VORLAGE / "einrichten.sh"), str(repo), "--test", "echo ok", *opt)
    check(f"einrichten {name}", r.returncode == 0, r.stdout + r.stderr)
    return repo


def hook(repo, rolle, werkzeug, data):
    data.setdefault("cwd", str(repo))
    r = sh(sys.executable, "normen/normen.py", "hook", "--rolle", rolle, "--werkzeug", werkzeug,
           cwd=repo, eingabe=json.dumps(data))
    if werkzeug == "claude":
        if not r.stdout.strip():
            return "ja"
        return {"deny": "nein", "ask": "fragen"}[json.loads(r.stdout)["hookSpecificOutput"]["permissionDecision"]]
    return "nein" if r.stdout.strip() and json.loads(r.stdout.splitlines()[0])["decision"] == "deny" else "ja"


def B(c):
    return {"tool_name": "Bash", "tool_input": {"command": c}}


def V(c):
    return {"tool_name": "bash", "tool_input": {"command": c}}


def W(p):
    return {"tool_name": "Write", "tool_input": {"file_path": p, "content": "x"}}


def R(p):
    return {"tool_name": "Read", "tool_input": {"file_path": p}}


def normen(repo, *args, env=None):
    return sh(sys.executable, "normen/normen.py", *args, cwd=repo, env=env)


with tempfile.TemporaryDirectory() as t:
    # 1. Rolle inhaberin / Platzhalter
    repo = neues_repo(t, "p1", "--inhaberin", "Testperson")
    kurz = (repo / "normen/kurz.md").read_text()
    check("kurz.md nennt Anzeigename", "Testperson" in kurz)
    check("kurz.md ohne Platzhalter", "{inhaberin}" not in kurz)
    # v22 (S11): Rollentabelle nur noch im AGENTS.md-Block, kurz.md nennt die Rollenkette
    check("Rolle inhaberin", "| inhaberin |" in (repo / "AGENTS.md").read_text() and "**Rollen:**" in kurz)
    check("kurz.md höchstens 5500 Byte (S11, v24: +500 Byte)", len(kurz.encode("utf-8")) <= 5500, str(len(kurz.encode("utf-8"))))
    r = hook(repo, "claude", "claude", B("rm -rf /tmp/irgendwo-ausserhalb"))
    check("Rückfrage mit Anzeigename", r == "fragen")
    aus = sh(sys.executable, "normen/normen.py", "hook", "--rolle", "claude", "--werkzeug", "claude", cwd=repo,
             eingabe=json.dumps(B("rm -rf /tmp/irgendwo-ausserhalb") | {"cwd": str(repo)})).stdout
    check("Meldung „bitte Testperson fragen“", "bitte Testperson fragen" in aus, aus)
    repo0 = neues_repo(t, "p0")
    check("ohne Name: „die Inhaberin“", "die Inhaberin" in (repo0 / "normen/kurz.md").read_text())

    # 2. N10: Lesen frei, Schreiben fragt, Teams gesperrt; N03 für ~/.ssh und ~/.config/gh
    check("claude cat ~/.claude ja", hook(repo, "claude", "claude", B("cat ~/.claude/agents/x.md")) == "ja")
    check("claude ls/grep ~/.vibe ja", hook(repo, "claude", "claude", B("ls ~/.vibe && grep -r x ~/.gemini")) == "ja")
    check("claude diff ~/.claude ja", hook(repo, "claude", "claude", B("diff ~/.claude/agents/a.md agenten/a.md")) == "ja")
    check("claude > ~/.claude fragt", hook(repo, "claude", "claude", B("echo x > ~/.claude/settings.json")) == "fragen")
    check("claude cp nach ~/.claude fragt", hook(repo, "claude", "claude", B("cp a.md ~/.claude/agents/")) == "fragen")
    check("claude sed -i ~/.claude fragt", hook(repo, "claude", "claude", B("sed -i '' 's/a/b/' ~/.claude/CLAUDE.md")) == "fragen")
    check("claude find -delete fragt", hook(repo, "claude", "claude", B("find ~/.claude/agents -name x -delete")) == "fragen")
    # Issue #22: Auftrag an gemini-analyst verlangt keine Abnahmebefehle (agy headless), mistral-team weiterhin schon
    ga = normen(repo, "auftrag", "--rolle", "gemini-analyst").stdout
    check("gemini-analyst ohne Abnahmebefehle", "führt Claude selbst aus" in ga and "pruefen --diff` ohne Fehler" not in ga,
          ga[-300:])
    mt = normen(repo, "auftrag", "--rolle", "mistral-team").stdout
    check("mistral-team mit Abnahmebefehlen", "pruefen --diff` ohne Fehler" in mt, mt[-300:])
    # Issue #23: Lesen aus ~/.gemini (agy-Bildmodus) ist frei, echtes Schreiben fragt weiter
    for c in ['find "$HOME/.gemini/antigravity-cli/brain" -newer "$RUN/start" -type f 2>/dev/null',
              'cp -n ~/.gemini/antigravity-cli/brain/a/bild_k1_1.jpg docs/gemini/kandidaten/bild_k1.jpg',
              'find "$HOME/.gemini/x" -type f -print0 | while IFS= read -r -d "" f; do cp -n "$f" "$Z/x.jpg"; done',
              'rsync -a ~/.gemini/antigravity-cli/brain/ /tmp/sicherung/', 'tail -n 5 ~/.vibe/logs/vibe.log > "$RUN/log.txt"']:
        check(f"claude liest frei: {c[:40]}", hook(repo, "claude", "claude", B(c)) == "ja")
    for c in ['cp -t ~/.gemini/x a b', 'install --target-directory=~/.vibe/agents a.toml', 'cp a "$HOME/.claude/agents/b.md"',
              'find ~/.gemini -execdir rm {} +', 'find ~/.gemini -fprint ~/.gemini/x', 'echo x >> "$HOME/.gemini/settings.json"',
              'ls | tee ~/.claude/x', 'rsync -a /tmp/x/ ~/.claude/agents/', 'mv ~/.gemini/a /tmp/b']:
        check(f"claude schreibt fragt: {c[:40]}", hook(repo, "claude", "claude", B(c)) == "fragen")
    check("claude Gedächtnis per Bash ja",
          hook(repo, "claude", "claude", B("echo x > ~/.claude/projects/-x/memory/a.md")) == "ja")
    check("claude Write ~/.claude fragt",
          hook(repo, "claude", "claude", W(os.path.expanduser("~/.claude/settings.json"))) == "fragen")
    check("vibe cat ~/.claude nein", hook(repo, "mistral-team", "vibe", V("cat ~/.claude/agents/x.md")) == "nein")
    check("claude ls ~/.ssh nein", hook(repo, "claude", "claude", B("ls ~/.ssh")) == "nein")
    check("claude cat ~/.config/gh nein", hook(repo, "claude", "claude", B("cat ~/.config/gh/hosts.yml")) == "nein")

    # 3. lesbar_extern: lesen ja, schreiben nein (auch nicht mit Rückfrage)
    extern = Path(t) / "werkzeuge"
    (extern / "agenten-normen").mkdir(parents=True)
    pt = repo / "normen/projekt.toml"
    pt.write_text(pt.read_text().replace('lesbar_extern = ["~/Documents/Projekte/claude-tools"]',
                                         f'lesbar_extern = ["{extern}"]'))
    check("lesbar_extern lesen ja", hook(repo, "claude", "claude", R(str(extern / "agenten-normen/x.md"))) == "ja")
    check("lesbar_extern schreiben nein", hook(repo, "claude", "claude", W(str(extern / "agenten-normen/x.md"))) == "nein")
    check("anderswo außerhalb fragt", hook(repo, "claude", "claude", W("/opt/anderswo/x.md")) == "fragen")
    # Auch per Bash nicht (vorher Lücke: cd … && sed -i … ging durch)
    for c in [f"cd {extern} && sed -i '' s/a/b/ agenten-normen/x.md", f"cp a.md {extern}/agenten-normen/",
              f"echo x > {extern}/agenten-normen/x.md", f"git -C {extern} commit -m x", f"cd {extern}; git add -A"]:
        check(f"lesbar_extern per Bash nein: {c[-35:]}", hook(repo, "claude", "claude", B(c)) == "nein")
    for c in [f"cat {extern}/agenten-normen/x.md", f"grep -rn x {extern} 2>&1 | head", f"git -C {extern} log --oneline -3",
              f"diff {extern}/a normen/a >/dev/null", f"bash {extern}/einrichten.sh . --test x"]:
        check(f"lesbar_extern per Bash lesen ja: {c[-35:]}", hook(repo, "claude", "claude", B(c)) == "ja")

    # 4. herkunft.toml, pruefen-Hinweise, aktualisieren
    h = (repo / "normen/herkunft.toml").read_text()
    check("herkunft: Version", "version = 24" in h)
    check("herkunft: drei Prüfsummen", h.count(' = "') >= 3 and '"normen/normen.py"' in h)
    check("herkunft: kein lokaler Pfad", str(Path.home()) not in h and str(ROOT) not in h)
    aus = normen(repo, "pruefen", "--nur-melden").stdout
    check("pruefen: frisch ohne Herkunft-Hinweis", "herkunft" not in aus, aus)
    (repo / "normen/rollen.toml").write_text((repo / "normen/rollen.toml").read_text() + "\n# von Hand\n")
    aus = normen(repo, "pruefen", "--nur-melden").stdout
    check("pruefen: Handänderung als Hinweis", "von Hand geändert" in aus and "0 Fehler" in aus, aus)
    r = normen(repo, "aktualisieren", "--quelle", str(ROOT))
    check("aktualisieren verweigert bei Handänderung", r.returncode == 1 and "normen/rollen.toml" in r.stderr, r.stderr)
    r = normen(repo0, "aktualisieren", "--quelle", str(ROOT))
    check("aktualisieren läuft", r.returncode == 0 and "v24 → v24" in r.stdout, r.stdout + r.stderr)
    r = normen(repo0, "aktualisieren", "--quelle", str(Path(t) / "gibtsnicht"))
    check("aktualisieren: Quelle fehlt", r.returncode == 1)

    # 5. melden (v21: Ziel aus ~/.config/claude-tools/rueckmeldung-repo.txt – nur Temp-HOME, nie die echte Datei –,
    #    [rueckmeldung].repo als Abweichung je Projekt; Pflichtabschnitte S09)
    heim = Path(t) / "heim"
    (heim / ".config/claude-tools").mkdir(parents=True)
    ziel_datei = heim / ".config/claude-tools/rueckmeldung-repo.txt"
    env0 = dict(os.environ, HOME=str(heim))
    abschnitte = ("## Ziel\nRegeln einhalten.\n\n## Befund\n{}\n\n## Beleg\nLauf 1.\n\n## Vorschlag\nPrüfen.\n\n"
                  "## Betroffene Dateien\nnormen/normen.py\n")
    rep = Path(t) / "text.md"
    rep.write_text(abschnitte.format("Vibe hat eine Datei außerhalb des Auftrags geändert."))
    m = ["melden", "--art", "agent-verhalten", "--titel", "Vibe außerhalb des Auftrags", "--text-datei", str(rep)]
    r = normen(repo0, *m, "--trocken", env=env0)
    kopien = list((repo0 / ".normen/rueckmeldungen").glob("*-agent-verhalten.md"))
    check("melden --trocken", r.returncode == 0 and len(kopien) == 1, r.stdout + r.stderr)
    check(".normen/ ignoriert", ".normen/" in (repo0 / ".gitignore").read_text())
    r = normen(repo0, *m, env=env0)
    check("melden ohne Ziel scheitert", r.returncode == 1 and "[rueckmeldung].repo" in r.stderr
          and "rueckmeldung-repo.txt" in r.stderr, r.stderr)
    rep.write_text("Nur Freitext ohne Abschnitte.\n")
    r = normen(repo0, *m, "--trocken", env=env0)
    check("melden: fehlende Abschnitte → 64", r.returncode == 64 and "## Ziel" in r.stderr
          and "## Betroffene Dateien" in r.stderr, r.stdout + r.stderr)
    rep.write_text(abschnitte.format("x").replace("Prüfen.\n", ""))
    r = normen(repo0, *m, "--trocken", env=env0)
    check("melden: leerer Abschnitt → 64", r.returncode == 64 and "## Vorschlag" in r.stderr and "## Ziel" not in r.stderr,
          r.stdout + r.stderr)
    shutil.copy(ROOT / "multi-ki/projekt/docs/rueckmeldung-vorlage.md", rep)
    r = normen(repo0, *m, "--trocken", env=env0)
    check("melden: unausgefüllte Vorlage → 64", r.returncode == 64 and "## Ziel" in r.stderr
          and "## Betroffene Dateien" in r.stderr, r.stdout + r.stderr)
    # Review TD1: CRLF, Codeblöcke, doppelte Überschriften, Autolinks
    gut = abschnitte.format("x")
    for name, text, code in [
            ("CRLF-Platzhalter → 64", gut.replace("## Ziel\nRegeln einhalten.\n", "## Ziel\r\n<was soll erreicht werden>\r\n"), 64),
            ("Vorschlag nur im Codeblock → 64", gut.replace("## Vorschlag\nPrüfen.\n", "")
             .replace("## Beleg\nLauf 1.\n", "## Beleg\nLauf 1.\n```md\n## Vorschlag\nText\n```\n"), 64),
            ("später leere Überschrift → 0", gut + "\n## Ziel\n", 0),
            ("Vorlage im Codeblock zitiert → 0", gut + "\n```\n## Ziel\n<x>\n```\n", 0),
            ("Autolink allein → 0", gut.replace("Lauf 1.", "<https://example.com/1>"), 0),
            ("ganz CRLF → 0", gut.replace("\n", "\r\n"), 0),
            ("Inline-Code ```cmd``` → 0", gut.replace("Lauf 1.", "```ls -la```"), 0),
            ("Vierer-Zaun mit innerem ``` → 0", gut + "\n````md\n```\n## Ziel\n```\n````\n", 0),
            ("## Ziel: und ## Befund ## → 0", gut.replace("## Ziel\n", "## Ziel:\n").replace("## Befund\n", "## befund ##\n"), 0),
            ("<details> zählt als Inhalt → 0", gut.replace("Lauf 1.", "<details>"), 0),
            ("Beleg nur als Codeblock → 0", gut.replace("Lauf 1.", "```\nls -la\n```"), 0),
            ("Beleg nur leerer Codeblock → 64", gut.replace("Lauf 1.", "```\n```"), 64)]:
        rep.write_text(text, newline="")
        r = normen(repo0, *m, "--trocken", env=env0)
        check(f"melden: {name}", r.returncode == code, r.stdout + r.stderr)
    for k in (repo0 / ".normen/rueckmeldungen").glob("*.md"):
        if k not in kopien:
            k.unlink()
    check("melden: ohne Abschnitte keine Kopie", len(list((repo0 / ".normen/rueckmeldungen").glob("*.md"))) == 1)
    for name, inhalt in [("E-Mail", "Kontakt: jemand@example.org"), ("IBAN", "DE89 3704 0044 0532 0130 00"),
                         ("Geheimnis", 'token = "abcdefghijklmnopqrstuvwxyz"'), ("Telefon", "Ruf an: +49 170 1234567")]:
        rep.write_text(inhalt + "\n")
        r = normen(repo0, *m, "--trocken", env=env0)
        check(f"melden sperrt {name}", r.returncode == 1 and "Nicht gesendet" in r.stderr, r.stdout + r.stderr)
    rep.write_text(abschnitte.format("Harmlos."))
    ziel_datei.write_text("jemand/sammlung\n")
    bin_ = Path(t) / "bin"
    bin_.mkdir()
    log = Path(t) / "gh.log"
    (bin_ / "gh").write_text(f'#!/usr/bin/env bash\necho "$*" >> "{log}"\n'
                             'case "$1 $2" in "repo view") echo "$GH_SICHT" ;; "issue create") echo https://x/issues/1 ;; esac\n')
    (bin_ / "gh").chmod(0o755)
    env = dict(env0, PATH=f"{bin_}:{os.environ['PATH']}", GH_SICHT="PUBLIC")
    r = normen(repo0, *m, env=env)
    check("melden: öffentliches Ziel abgelehnt", r.returncode == 1 and "nicht privat" in r.stderr
          and "jemand/sammlung" not in r.stderr, r.stderr)  # Review TD1: Name nie ausgeben
    check("melden: öffentlich → kein Issue", "issue create" not in (log.read_text() if log.exists() else ""))
    env["GH_SICHT"] = "PRIVATE"
    r = normen(repo0, *m, env=env)
    gh = log.read_text()
    check("melden: Ziel aus lokaler Datei → Issue", r.returncode == 0 and "issue create --repo jemand/sammlung" in gh,
          r.stdout + r.stderr)
    check("melden: Labels", "--label rueckmeldung --label art:agent-verhalten" in gh)
    ziel_datei.write_bytes(b"\xef\xbb\xbfjemand/sammlung\r\n\n")  # Review TD1: BOM, CRLF, Leerzeile zulässig
    log.write_text("")
    r = normen(repo0, *m, env=env)
    check("melden: Zieldatei mit BOM/CRLF", r.returncode == 0 and "issue create --repo jemand/sammlung" in log.read_text(),
          r.stdout + r.stderr)
    for name, inhalt in [("kein Muster", "kein muster\n"), ("zwei Zeilen", "jemand/sammlung\nanderer/ort\n"),
                         ("leer", "\n"), ("führender Strich", "-w/sammlung\n")]:
        ziel_datei.write_text(inhalt)
        log.write_text("")
        r = normen(repo0, *m, env=env)
        check(f"melden: Zieldatei {name} → Fehler ohne Inhalt", r.returncode == 1 and "rueckmeldung-repo.txt" in r.stderr
              and "issue create" not in log.read_text() and (name != "kein Muster" or "kein muster" not in r.stderr),
              r.stdout + r.stderr)
    pt0 = repo0 / "normen/projekt.toml"
    pt0.write_text(pt0.read_text().replace('\nrepo = ""', '\nrepo = "--flag"'))
    log.write_text("")
    r = normen(repo0, *m, env=env)
    check("melden: ungültige Abweichung in projekt.toml", r.returncode == 1 and "[rueckmeldung].repo" in r.stderr
          and "--flag" not in r.stderr and "repo view" not in log.read_text(), r.stdout + r.stderr)
    pt0.write_text(pt0.read_text().replace('\nrepo = "--flag"', '\nrepo = "jemand/abweichung"'))
    r = normen(repo0, *m, env=env)
    check("melden: projekt.toml schlägt Zieldatei", r.returncode == 0 and "issue create --repo jemand/abweichung"
          in log.read_text(), r.stdout + r.stderr)
    check("hook: claude melden ja (v21)",
          hook(repo0, "claude", "claude", B("python3 normen/normen.py melden --art ablauf")) == "ja")
    check("hook: claude melden --trocken ja",
          hook(repo0, "claude", "claude", B("python3 normen/normen.py melden --art ablauf --trocken")) == "ja")
    check("hook: vibe melden nein", hook(repo0, "mistral-team", "vibe", V("python3 normen/normen.py melden --art x")) == "nein")

    # 6. Einstieg einrichten.sh (Normen + Multi-KI, Optionen richtig verteilt)
    repo2 = Path(t) / "p2"
    repo2.mkdir()
    sh("git", "init", "-q", cwd=repo2)
    r = sh("bash", str(ROOT / "einrichten.sh"), str(repo2), "--test", "echo ok", "--sperre", "daten/", "--inhaberin", "X Y")
    check("Einstieg läuft", r.returncode == 0, r.stdout + r.stderr)
    check("Einstieg: Normen", (repo2 / "normen/herkunft.toml").exists() and 'inhaberin = "X Y"' in
          (repo2 / "normen/projekt.toml").read_text())
    check("Einstieg: Multi-KI", (repo2 / "docs/multi-ki-ablauf.md").exists() and "daten/" in (repo2 / ".geminiignore").read_text())
    r = sh("bash", str(ROOT / "einrichten.sh"), str(repo2), "--test", "echo ok")
    check("Einstieg mehrfach ausführbar", r.returncode == 0, r.stderr)
    check("Einstieg: falsche Option", sh("bash", str(ROOT / "einrichten.sh"), str(repo2), "--gibtsnicht").returncode == 64)

# 7. Öffentlich-Prüfung: keine privaten Begriffe im Repository (Liste liegt bewusst NICHT im Repository)
liste = Path(os.path.expanduser("~/.config/claude-tools/privat-begriffe.txt"))
if liste.exists():
    begriffe = [z.strip().lower() for z in liste.read_text(encoding="utf-8").splitlines() if z.strip() and not z.startswith("#")]
    dateien = sh("git", "ls-files", "--cached", "--others", "--exclude-standard", cwd=ROOT).stdout.split()
    for rel in dateien:
        try:
            text = (ROOT / rel).read_text(encoding="utf-8").lower()
        except (UnicodeDecodeError, OSError):
            continue
        # Prüfsummen (≥ 32 Hex-Zeichen, z. B. herkunft.toml) tragen keinen Text; kurze Begriffe träfen dort zufällig (Fehlalarm 23.11.)
        text = re.sub(r"\b[0-9a-f]{32,}\b", "", text)
        for b in begriffe:
            check(f"öffentlich: {rel} ohne privaten Begriff", b not in text and b not in rel.lower(), f"({b!r})")
else:
    print("Hinweis: Öffentlich-Prüfung übersprungen (~/.config/claude-tools/privat-begriffe.txt fehlt).")

print(f"{OK} ok, {FAIL} Fehler")
sys.exit(1 if FAIL else 0)
