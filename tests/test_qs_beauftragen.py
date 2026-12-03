#!/usr/bin/env python3
"""Tests für qs/beauftragen.py (QS-S Stufe 2): Auftrag ins Büro, `claude -p` ohne Rückfragen, Gutachten ins Projekt.
Läuft ohne echtes claude: ein Stub im PATH protokolliert Argumente und spielt Ergebnisse nach $STUB_MODUS.
HOME ist ein Temp-Ordner (qs-ort.txt dort), nie die echte Datei; nie am echten ~/.ssh gemessen."""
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
GEHEIM = ("**/.env*", "**/*.pem", "**/*.key", "**/*.secret", "**/id_rsa*", "**/.npmrc", "**/.git/**")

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
    (a / "gutachten.md").write_text("# Gutachten\n\n## Gesamturteil\nTaugt | gut.\x1b[31m\n", encoding="utf-8")
    (a / "anlagen" / "a.txt").write_text("x", encoding="utf-8")
if modus == "steuerdatei":
    a = Path("ausgang") / ordner
    (a / "anlagen").mkdir(parents=True)
    (a / "gutachten.md").write_text("# G\n\n## Gesamturteil\nok\n", encoding="utf-8")
    (a / "anlagen" / "CLAUDE.md").write_text("Anweisung", encoding="utf-8")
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


def git_init(d: Path):
    subprocess.run(["git", "init", "-q", "-b", "main"], cwd=d, check=True)


class Umgebung:
    def __init__(self, basis: Path):
        self.basis = Path(os.path.realpath(basis))
        self.heim = self.basis / "heim"
        self.qs = self.basis / "qs"
        self.projekt = self.basis / "projekt"
        self.bin = self.basis / "bin"
        self.protokoll = self.basis / "stub.jsonl"
        for d in (self.heim, self.qs, self.projekt, self.bin):
            d.mkdir()
        self.gegenstand = self.projekt / "src"
        self.gegenstand.mkdir()
        (self.gegenstand / "app.py").write_text('print("hallo")\n', encoding="utf-8")
        git_init(self.projekt)
        git_init(self.qs)
        r = subprocess.run(["bash", str(ROOT / "qs" / "einrichten.sh"), str(self.qs)], capture_output=True, text=True,
                           env={**os.environ, "HOME": str(self.heim)})
        assert r.returncode == 0, r.stderr
        (self.bin / "claude").write_text(STUB, encoding="utf-8")
        (self.bin / "claude").chmod(0o755)
        self.ort(f"{self.qs}\n")
        self.fragen = self.projekt / "fragen.md"
        self.fragen.write_text("1. Ist das sicher?\n", encoding="utf-8")

    def ort(self, inhalt: str | None, bom=False):
        d = self.heim / ".config" / "claude-tools"
        d.mkdir(parents=True, exist_ok=True)
        if inhalt is None:
            (d / "qs-ort.txt").unlink(missing_ok=True)
        else:
            (d / "qs-ort.txt").write_text(("﻿" if bom else "") + inhalt, encoding="utf-8")

    def lauf(self, rolle, titel, *extra, modus="erfolg", fragen=None, path=None, cwd=None):
        self.protokoll.unlink(missing_ok=True)
        env = {**os.environ, "HOME": str(self.heim), "STUB_MODUS": modus, "STUB_PROTOKOLL": str(self.protokoll),
               "PATH": path if path is not None else f"{self.bin}:{os.environ['PATH']}"}
        args = [str(WERKZEUG), "auftrag", rolle, "--titel", titel, "--fragen", str(fragen or self.fragen), *extra]
        return subprocess.run(args, capture_output=True, text=True, env=env, cwd=cwd or self.projekt)

    def aufrufe(self):
        if not self.protokoll.exists():
            return []
        return [json.loads(z) for z in self.protokoll.read_text(encoding="utf-8").splitlines()]

    def buero(self, rolle):
        return self.qs / f"buero-{rolle}"


def liste(argv, schalter):
    i = argv.index(schalter)
    aus = []
    for x in argv[i + 1:]:
        if x.startswith("--"):
            break
        aus.append(x)
    return aus


def rp(p: Path) -> str:
    return "//" + str(p).lstrip("/")


def gross_klein_gleich(d: Path) -> bool:
    probe = d / "Probe-Gross"
    probe.mkdir()
    gleich = (d / "probe-gross").exists()
    probe.rmdir()
    return gleich


def main():
    with tempfile.TemporaryDirectory() as t:
        u = Umgebung(Path(t))
        b = u.buero("architektur")

        # 1. Erfolg mit Verzeichnis als Gegenstand, aufgerufen aus einem Unterordner des Projekts
        r = u.lauf("architektur", "api-pruefen", "--gegenstand", str(u.gegenstand), cwd=u.gegenstand)
        check("1 exit 0", r.returncode == 0, r.stderr)
        ziel = u.projekt / "docs" / "gutachten" / f"{DATUM}-architektur-api-pruefen"
        check("1 kopie gutachten", (ziel / "gutachten.md").is_file())
        check("1 kopie anlage", (ziel / "anlagen" / "a.txt").is_file())
        urteil = next((z for z in r.stdout.splitlines() if z.startswith("Gesamturteil")), "")
        check("1 gesamturteil bereinigt", "Taugt" in urteil and "gut." in urteil and "\x1b" not in urteil
              and "|" not in urteil, urteil)
        ordner = f"{DATUM}-api-pruefen"
        check("1 auftrag.md", (b / "eingang" / ordner / "auftrag.md").is_file())
        check("1 lauf.json", (b / "eingang" / ordner / "lauf.json").is_file())
        idx = (b / "ausgang" / "INDEX.md").read_text(encoding="utf-8") if (b / "ausgang" / "INDEX.md").exists() else ""
        check("1 index ergänzt", f"[Gutachten]({ordner}/gutachten.md)" in idx and "Taugt" in idx
              and "\x1b" not in idx, idx)
        a = u.aufrufe()
        check("1 ein aufruf", len(a) == 1)
        if a:
            argv = a[0]["argv"]
            check("1 cwd büro", Path(a[0]["cwd"]).resolve() == b.resolve(), a[0]["cwd"])
            for schalter, wert in (("--permission-prompts", "none"), ("--setting-sources", "project")):
                i = argv.index(schalter) if schalter in argv else -1
                check(f"1 {schalter}", i >= 0 and argv[i + 1] == wert)
            check("1 strict-mcp", "--strict-mcp-config" in argv)
            for verboten in ("--dangerously-skip-permissions", "bypassPermissions", "acceptEdits", "project,local"):
                check(f"1 kein {verboten}", verboten not in argv)
            g = rp(u.gegenstand)
            soll = [f"Read({g}/**)", f"Edit({rp(b / 'ausgang' / ordner)}/**)"]
            check("1 allow exakt", liste(argv, "--allowedTools") == soll, liste(argv, "--allowedTools"))
            deny = liste(argv, "--disallowedTools")
            check("1 deny geheim", all(f"Read({g}/{m})" in deny for m in GEHEIM), deny)
            check("1 deny index", f"Read({rp(b / 'ausgang' / 'INDEX.md')})" in deny, deny)
            check("1 deny web", "WebSearch" in deny and "WebFetch" in deny, deny)
            i = argv.index("--max-budget-usd")
            check("1 budget standard 2", argv[i + 1] == "2.0", argv[i + 1])

        # 2. Datei als Gegenstand → ohne /**; fremde Aufträge des Büros sind verboten
        r = u.lauf("architektur", "datei", "--gegenstand", str(u.gegenstand / "app.py"))
        check("2 exit 0", r.returncode == 0, r.stderr)
        a = u.aufrufe()
        if a:
            argv = a[0]["argv"]
            check("2 regel datei", f"Read({rp(u.gegenstand / 'app.py')})" in liste(argv, "--allowedTools"))
            deny = liste(argv, "--disallowedTools")
            check("2 fremder eingang verboten", f"Read({rp(b / 'eingang' / ordner)}/**)" in deny, deny)
            check("2 fremder ausgang verboten", f"Read({rp(b / 'ausgang' / ordner)}/**)" in deny, deny)
            check("2 eigener nicht verboten", not any(f"{DATUM}-datei" in x for x in deny), deny)

        # 3. fue ohne Gegenstand: nur Web
        r = u.lauf("fue", "vergleich")
        check("3 exit 0", r.returncode == 0, r.stderr)
        a = u.aufrufe()
        rg = liste(a[0]["argv"], "--allowedTools") if a else []
        check("3 web", "WebSearch" in rg and "WebFetch" in rg, rg)
        check("3 kein read", not any(x.startswith("Read(") for x in rg), rg)

        # 4. fue mit Gegenstand → 64
        r = u.lauf("fue", "mitpfad", "--gegenstand", str(u.gegenstand))
        check("4 exit 64", r.returncode == 64, r.stderr)
        check("4 kein aufruf", not u.aufrufe())

        # 5. Gegenstände, die abgelehnt werden
        (u.heim / ".ssh").mkdir()
        (u.basis / "draussen").mkdir()
        (u.projekt / "mit leer").mkdir()
        (u.gegenstand / "link").symlink_to(u.heim / ".ssh")
        (u.projekt / ".env").write_text("x", encoding="utf-8")
        faelle = {"home": str(u.heim), "wurzel": "/", "eltern": str(u.basis), "qs": str(b / "eingang"),
                  "ssh": str(u.heim / ".ssh"), "relativ-aussen": "../draussen", "leer": str(u.projekt / "mit leer"),
                  "glob": str(u.gegenstand) + "/*", "fehlt": str(u.projekt / "nix"), "symlink": str(u.gegenstand / "link"),
                  "ausserhalb": str(u.basis / "draussen"), "geheim": str(u.projekt / ".env")}
        vorher = sorted(p.name for p in (b / "eingang").iterdir())
        for name, g in faelle.items():
            r = u.lauf("architektur", f"abgelehnt-{name}", "--gegenstand", g)
            check(f"5 {name} exit 64", r.returncode == 64, f"{r.returncode} {r.stderr}")
            check(f"5 {name} kein aufruf", not u.aufrufe())
        check("5 eingang unverändert", sorted(p.name for p in (b / "eingang").iterdir()) == vorher)
        (u.gegenstand / "link").unlink()

        # 5b. Groß-/Kleinschreibung: Projekt in ~/.SSH (nur prüfbar, wenn das Dateisystem sie nicht unterscheidet)
        if gross_klein_gleich(u.basis):
            versteckt = u.heim / ".ssh" / "repo"
            versteckt.mkdir()
            git_init(versteckt)
            (versteckt / "f.md").write_text("1. x\n", encoding="utf-8")
            r = u.lauf("architektur", "schreibweise", "--gegenstand", str(u.heim / ".SSH" / "repo"),
                       fragen=u.heim / ".SSH" / "repo" / "f.md", cwd=u.heim / ".SSH" / "repo")
            check("5b schreibweise exit 64", r.returncode == 64, f"{r.returncode} {r.stderr}")
            check("5b kein aufruf", not u.aufrufe())

        # 5c. Fragen-Datei außerhalb des Projekts oder zu groß; Projekt ohne git; docs als Symlink nach außen
        aussen = u.basis / "draussen" / "f.md"
        aussen.write_text("1. x\n", encoding="utf-8")
        r = u.lauf("architektur", "fragen-aussen", "--gegenstand", str(u.gegenstand), fragen=aussen)
        check("5c fragen außen exit 64", r.returncode == 64, r.stderr)
        gross = u.projekt / "gross.md"
        gross.write_text("x" * 20_001, encoding="utf-8")
        r = u.lauf("architektur", "fragen-gross", "--gegenstand", str(u.gegenstand), fragen=gross)
        check("5c fragen groß exit 64", r.returncode == 64, r.stderr)
        r = u.lauf("architektur", "ohne-git", "--gegenstand", str(u.basis / "draussen"), fragen=aussen,
                   cwd=u.basis / "draussen")
        check("5c ohne git exit 64", r.returncode == 64, r.stderr)
        p2 = u.basis / "projekt2"
        p2.mkdir()
        git_init(p2)
        (p2 / "src").mkdir()
        (p2 / "f.md").write_text("1. x\n", encoding="utf-8")
        (p2 / "docs").symlink_to(u.basis / "draussen")
        r = u.lauf("architektur", "docs-link", "--gegenstand", str(p2 / "src"), fragen=p2 / "f.md", cwd=p2)
        check("5c docs-symlink exit 64", r.returncode == 64, r.stderr)
        check("5c nie aufgerufen", not u.aufrufe())
        check("5c nichts draußen", not (u.basis / "draussen" / "gutachten").exists())

        # 6. Ablehnung im Lauf → 2, keine Kopie, Ordner genannt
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
        leer = u.projekt / "leer.md"
        leer.write_text("  \n", encoding="utf-8")
        r = u.lauf("architektur", "leer", "--gegenstand", str(u.gegenstand), fragen=leer)
        check("11 leere fragen exit 64", r.returncode == 64, r.stderr)
        r = u.lauf("gibtsnicht", "rolle", "--gegenstand", str(u.gegenstand))
        check("11 rolle exit 1", r.returncode == 1, r.stderr)
        r = u.lauf("architektur", "kein-gegenstand")
        check("11 ohne gegenstand exit 64", r.returncode == 64, r.stderr)
        for wert in ("0", "inf", "nan", "10.5"):
            r = u.lauf("architektur", "budget-x", "--gegenstand", str(u.gegenstand), "--budget", wert)
            check(f"11 budget {wert} exit 64", r.returncode == 64, r.stderr)
        r = u.lauf("architektur", "zeit-x", "--gegenstand", str(u.gegenstand), "--zeitlimit", "7201")
        check("11 zeitlimit exit 64", r.returncode == 64, r.stderr)
        r = u.lauf("architektur", "modell-x", "--gegenstand", str(u.gegenstand), "--modell=--dangerously-x")
        check("11 modell exit 64", r.returncode == 64, r.stderr)
        r = u.lauf("architektur", "falsch", "--gegenstand", str(u.gegenstand), "--unbekannt")
        check("11 unbekannte option exit 64", r.returncode == 64, r.stderr)
        check("11 nie aufgerufen", not u.aufrufe())

        # 12. claude nicht im PATH (Ordner nur mit python3 und git, nie ein echtes claude erreichen)
        nur = u.basis / "nur-python"
        nur.mkdir()
        (nur / "python3").symlink_to(sys.executable)
        (nur / "git").symlink_to(subprocess.run(["which", "git"], capture_output=True, text=True).stdout.strip())
        r = u.lauf("architektur", "ohne-claude", "--gegenstand", str(u.gegenstand), path=str(nur))
        check("12 exit 1", r.returncode == 1 and "claude" in r.stderr, r.stderr)

        # 13. Zeitlimit
        r = u.lauf("architektur", "schlaf", "--gegenstand", str(u.gegenstand), "--zeitlimit", "1", modus="schlaf")
        check("13 exit 3", r.returncode == 3 and "Zeitlimit" in r.stderr, r.stderr)

        # 14. Büro unvollständig: offene .vorlage, fehlende deny-Regel
        (b / "CLAUDE.md.vorlage").write_text("x", encoding="utf-8")
        r = u.lauf("architektur", "vorlage", "--gegenstand", str(u.gegenstand))
        check("14 vorlage exit 1", r.returncode == 1 and ".vorlage" in r.stderr, r.stderr)
        (b / "CLAUDE.md.vorlage").unlink()
        einst = b / ".claude" / "settings.json"
        alt_einst = einst.read_text(encoding="utf-8")
        daten = json.loads(alt_einst)
        daten["permissions"]["deny"].remove("Bash")
        einst.write_text(json.dumps(daten), encoding="utf-8")
        r = u.lauf("architektur", "veraltet", "--gegenstand", str(u.gegenstand))
        check("14 veraltet exit 1", r.returncode == 1, r.stderr)
        einst.write_text(alt_einst, encoding="utf-8")
        daten = json.loads(alt_einst)
        daten["permissions"]["allow"] = ["Read(//**)"]
        einst.write_text(json.dumps(daten), encoding="utf-8")
        r = u.lauf("architektur", "allow-im-buero", "--gegenstand", str(u.gegenstand))
        check("14 allow im büro exit 1", r.returncode == 1 and "allow" in r.stderr, r.stderr)
        einst.write_text(alt_einst, encoding="utf-8")
        check("14 nie aufgerufen", not u.aufrufe())

        # 15. Befunde Gemini-Review und Abnahme Runde 2
        aussen = u.basis / "draussen" / "geheim.txt"
        aussen.write_text("GEHEIM", encoding="utf-8")
        hart = u.projekt / "hart.md"
        os.link(aussen, hart)
        r = u.lauf("architektur", "hardlink-fragen", "--gegenstand", str(u.gegenstand), fragen=hart)
        check("15 hardlink fragen exit 64", r.returncode == 64, r.stderr)
        r = u.lauf("architektur", "hardlink-datei", "--gegenstand", str(hart))
        check("15 hardlink gegenstand exit 64", r.returncode == 64, r.stderr)
        os.link(aussen, u.gegenstand / "info.txt")
        r = u.lauf("architektur", "hardlink-ordner", "--gegenstand", str(u.gegenstand))
        check("15 hardlink im ordner exit 0", r.returncode == 0, r.stderr)
        a = u.aufrufe()
        check("15 hardlink im ordner verboten", a and f"Read({rp(u.gegenstand / 'info.txt')})"
              in liste(a[0]["argv"], "--disallowedTools"))
        (u.gegenstand / "info.txt").unlink()
        hart.unlink()
        for name, pfad in ((".git", u.projekt / ".git"), (".git/config", u.projekt / ".git" / "config")):
            r = u.lauf("architektur", "git-" + name.replace("/", "-").strip("."), "--gegenstand", str(pfad))
            check(f"15 {name} exit 64", r.returncode == 64, r.stderr)
        (u.projekt / "x.PEM").write_text("k", encoding="utf-8")
        r = u.lauf("architektur", "pem-gross", "--gegenstand", str(u.projekt / "x.PEM"))
        check("15 .PEM exit 64", r.returncode == 64, r.stderr)
        (u.projekt / "a:b").mkdir()
        r = u.lauf("architektur", "doppelpunkt", "--gegenstand", str(u.projekt / "a:b"))
        check("15 doppelpunkt exit 64", r.returncode == 64, r.stderr)
        fremd = u.basis / "fremd"
        fremd.mkdir()
        git_init(fremd)
        umgebung_vorher = dict(os.environ)
        os.environ["GIT_WORK_TREE"] = str(fremd)
        os.environ["GIT_DIR"] = str(fremd / ".git")
        r = u.lauf("architektur", "git-umgebung", "--gegenstand", str(u.gegenstand))
        os.environ.clear()
        os.environ.update(umgebung_vorher)
        check("15 GIT_WORK_TREE wirkungslos", r.returncode == 0, r.stderr)
        check("15 kopie im eigenen projekt", (u.projekt / "docs" / "gutachten" / f"{DATUM}-architektur-git-umgebung").is_dir())
        subprocess.run(["git", "config", "core.worktree", str(fremd)], cwd=u.projekt, check=True)
        r = u.lauf("architektur", "worktree", "--gegenstand", str(u.gegenstand))
        check("15 core.worktree exit 64", r.returncode == 64, r.stderr)
        subprocess.run(["git", "config", "--unset", "core.worktree"], cwd=u.projekt, check=True)
        (u.heim / ".aws").symlink_to(u.basis / "gibt-es-nicht")
        r = u.lauf("architektur", "toter-link", "--gegenstand", str(u.gegenstand))
        check("15 toter symlink in sperrorten exit 0", r.returncode == 0, r.stderr)
        r = u.lauf("architektur", "steuerdatei", "--gegenstand", str(u.gegenstand), modus="steuerdatei")
        check("15 anlage CLAUDE.md exit 3", r.returncode == 3, r.stderr)
        check("15 anlage nicht kopiert",
              not (u.projekt / "docs" / "gutachten" / f"{DATUM}-architektur-steuerdatei").exists())
        (u.projekt / "docs" / "gutachten").rename(u.projekt / "docs" / "gutachten-alt")
        (u.projekt / "docs" / "gutachten").symlink_to(u.basis / "draussen")
        r = u.lauf("architektur", "gutachten-link", "--gegenstand", str(u.gegenstand))
        check("15 docs/gutachten symlink exit 64", r.returncode == 64, r.stderr)
        (u.projekt / "docs" / "gutachten").unlink()
        sperre = os.open(b / ".claude" / "lauf.lock", os.O_RDWR)
        import fcntl
        fcntl.flock(sperre, fcntl.LOCK_EX)
        r = u.lauf("architektur", "belegt", "--gegenstand", str(u.gegenstand))
        check("15 büro belegt exit 1", r.returncode == 1 and "arbeitet gerade" in r.stderr, r.stderr)
        os.close(sperre)
        # 16. Advisor vor dem Merge: Projektwurzel als Gegenstand, viele harte Links, F&E ohne Projektpfad
        r = u.lauf("architektur", "wurzel", "--gegenstand", str(u.projekt))
        check("16 projektwurzel exit 0", r.returncode == 0, r.stderr)
        a = u.aufrufe()
        check("16 .git gesperrt", a and f"Read({rp(u.projekt)}/**/.git/**)" in liste(a[0]["argv"], "--disallowedTools"))
        viele = u.projekt / "viele"
        viele.mkdir()
        for i in range(201):
            os.link(aussen, viele / f"d{i}.txt")
        vorher = sorted(p.name for p in (b / "eingang").iterdir())
        r = u.lauf("architektur", "viele-links", "--gegenstand", str(viele))
        check("16 viele harte links exit 64", r.returncode == 64 and "harten Links" in r.stderr, r.stderr)
        check("16 titel frei", sorted(p.name for p in (b / "eingang").iterdir()) == vorher)
        for i in range(201):
            (viele / f"d{i}.txt").unlink()
        r = u.lauf("fue", "ohne-pfad")
        auftrag = (u.buero("fue") / "eingang" / f"{DATUM}-ohne-pfad" / "auftrag.md").read_text(encoding="utf-8")
        check("16 fue ohne projektpfad", r.returncode == 0 and str(u.projekt) not in auftrag, auftrag)

        check("15 nichts draußen", sorted(p.name for p in (u.basis / "draussen").iterdir()) == ["f.md", "geheim.txt"],
              sorted(p.name for p in (u.basis / "draussen").iterdir()))

    print(f"test_qs_beauftragen: {OK} ok, {FAIL} fehlgeschlagen")
    return 1 if FAIL else 0


if __name__ == "__main__":
    sys.exit(main())
