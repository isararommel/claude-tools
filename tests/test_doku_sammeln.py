"""Abnahmetests für doku/sammeln.py (DOK-2): Bau der Doku-Site nur aus dem Export, fail-closed.

Der Generator ist ein Stub (kein Zensical nötig): Er liest die erzeugte Konfiguration (JSON, gültiges YAML), legt
für jede Markdown-Datei unter docs/ eine HTML-Seite unter site/ an und legt die Konfiguration als _konfig.json ab.
STUB_LECK=<text> schreibt zusätzlich <text> in site/search.json, STUB_EXIT=<n> beendet ihn mit Exit n.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent
for _k in [k for k in os.environ if k.startswith("GIT_")]:
    del os.environ[_k]
os.environ.update({"GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_NOSYSTEM": "1", "GIT_TERMINAL_PROMPT": "0"})

VERBOTEN = ["GEHEIM-MARKER-7f3a", "INTERN-MARKER-3e9d", "FORSCHUNG-MARKER-91c2", "SECRET-MARKER-c4e8",
            "IGNORE-MARKER-55d0", "LOG-MARKER-6b2f", "QUELLTEXT-MARKER-aa11"]

STUB = r'''
import html, json, os, sys
from pathlib import Path
a = sys.argv[1:]
assert a[:2] == ["build", "--config-file"], a
cfg_pfad = Path(a[2])
cfg = json.loads(cfg_pfad.read_text(encoding="utf-8"))
basis = cfg_pfad.parent
docs, site = basis / cfg["docs_dir"], basis / cfg["site_dir"]
for md in docs.rglob("*.md"):
    rel = md.relative_to(docs).with_suffix(".html")
    ziel = site / rel
    ziel.parent.mkdir(parents=True, exist_ok=True)
    ziel.write_text("<html><body>" + html.escape(md.read_text(encoding="utf-8")) + "</body></html>", encoding="utf-8")
(site / "_konfig.json").write_text(json.dumps(cfg), encoding="utf-8")
(site / "search.json").write_text(json.dumps({"docs": [{"text": os.environ.get("STUB_LECK", "Suche")}]}),
                                  encoding="utf-8")
if os.environ.get("STUB_WARNUNG"):
    print("Warning: " + os.environ["STUB_WARNUNG"])
sys.exit(int(os.environ.get("STUB_EXIT", "0")))
'''


def git(repo, *args):
    subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@example.invalid",
                    "-c", "commit.gpgsign=false", *args], check=True, capture_output=True)


class SammelnTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="sammeln-test-"))
        self.repo = self.tmp / "fx"
        r = subprocess.run(["bash", str(WURZEL / "doku" / "fixture.sh"), str(self.repo)], capture_output=True,
                           text=True, check=False)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.stub = self.tmp / "stub.py"
        self.stub.write_text(STUB, encoding="utf-8")
        self.ziel = self.tmp / "aus" / "site"
        self.ziel.parent.mkdir()
        self.liste = self.tmp / "projekte.toml"
        self.projekte([{"name": "fx", "python": ["src/rechenwerk"]}])

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def projekte(self, eintraege, kopf='[portal]\ntitel = "Code-Doku"\n'):
        teile = [kopf]
        for e in eintraege:
            teile.append("[[projekt]]")
            for k, v in {"repo": str(self.repo), **e}.items():
                teile.append(f"{k} = {json.dumps(v)}")
        self.liste.write_text("\n".join(teile) + "\n", encoding="utf-8")

    def sammeln(self, *extra, env=None):
        umgebung = dict(os.environ, **(env or {}))
        return subprocess.run([sys.executable, str(WURZEL / "doku" / "sammeln.py"), str(self.liste), str(self.ziel),
                               "--generator", f"{sys.executable} {self.stub}", *extra],
                              capture_output=True, text=True, env=umgebung, check=False)

    def assert_nichts_angelegt(self):
        self.assertFalse(self.ziel.exists())
        self.assertEqual(sorted(p.name for p in self.ziel.parent.iterdir()), [])

    def test_bau_aus_dem_export(self):
        r = self.sammeln()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue((self.ziel / "fx" / "docs" / "index.html").is_file())  # Markdown des Projekts
        self.assertTrue((self.ziel / "index.html").is_file())  # Übersicht
        start = (self.ziel / "index.html").read_text(encoding="utf-8")
        sha = subprocess.run(["git", "-C", str(self.repo), "rev-parse", "HEAD"], capture_output=True, text=True,
                             check=True).stdout.strip()
        self.assertIn("fx", start)
        self.assertIn(sha[:12], start)
        referenz = "".join(p.read_text(encoding="utf-8") for p in (self.ziel / "fx").rglob("*.html"))
        self.assertIn("::: rechenwerk", referenz)
        alles = "".join(p.read_text(encoding="utf-8", errors="replace") for p in self.ziel.rglob("*") if p.is_file())
        for m in VERBOTEN:
            self.assertNotIn(m, alles + r.stdout + r.stderr)
        self.assertEqual([p.name for p in self.ziel.parent.iterdir()], ["site"])  # nichts Halbes daneben

    def test_konfiguration_ohne_projektcode_und_dateizugriff(self):
        self.assertEqual(self.sammeln().returncode, 0)
        cfg = json.loads((self.ziel / "_konfig.json").read_text(encoding="utf-8"))
        self.assertIn("markdown_extensions", cfg)  # ausdrücklich gesetzt, keine Vorgaben des Generators
        namen = {e if isinstance(e, str) else next(iter(e)) for e in cfg["markdown_extensions"]}
        self.assertFalse({n for n in namen if "snippets" in n or "include" in n or "macros" in n}, namen)
        plugins = {next(iter(p)) if isinstance(p, dict) else p: p for p in cfg["plugins"]}
        self.assertEqual(set(plugins) - {"search", "mkdocstrings"}, set())
        py = plugins["mkdocstrings"]["mkdocstrings"]["handlers"]["python"]
        self.assertEqual(py["options"]["show_source"], False)
        self.assertEqual(py["options"]["allow_inspection"], False)
        self.assertEqual(py["options"]["force_inspection"], False)
        self.assertTrue(py["paths"])
        for p in py["paths"]:
            self.assertFalse(Path(p).resolve().is_relative_to(self.repo.resolve()), p)  # nur aus dem Export

    def test_mkdocs_yml_des_projekts_wird_ignoriert(self):
        (self.repo / "mkdocs.yml").write_text("site_name: X\nmarkdown_extensions:\n  - pymdownx.snippets\n",
                                              encoding="utf-8")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "mkdocs")
        self.assertEqual(self.sammeln().returncode, 0)
        cfg = json.loads((self.ziel / "_konfig.json").read_text(encoding="utf-8"))
        self.assertNotIn("pymdownx.snippets", json.dumps(cfg))

    def test_leck_bricht_ab(self):
        r = self.sammeln(env={"STUB_LECK": "INTERN-MARKER-3e9d nicht veröffentlichen"})
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("FUND", r.stdout)
        self.assertNotIn("intern/plan", r.stdout + r.stderr)  # Bau-Protokoll ohne Quellpfade
        self.assert_nichts_angelegt()

    def test_generator_warnungen_nur_gezaehlt(self):
        r = self.sammeln(env={"STUB_WARNUNG": "page intern/plan.md does not exist"})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("Generator: 1 Warnungen", r.stdout)
        self.assertNotIn("intern/plan", r.stdout + r.stderr)
        shutil.rmtree(self.ziel)
        r = self.sammeln(env={"STUB_WARNUNG": "page intern/plan.md does not exist", "STUB_EXIT": "1"})
        self.assertEqual(r.returncode, 3)
        self.assertNotIn("intern/plan", r.stdout + r.stderr)

    def test_direktiven_im_projekt_markdown_entschaerft(self):
        # Varianten, die Markdown als Direktive erkennt (mit Zensical nachgestellt): Absatz, Liste mit Überschrift,
        # Definitionsliste, Fußnote, <div markdown> in derselben Zeile; dazu vier Doppelpunkte
        (self.repo / "docs" / "api.md").write_text(
            "# API\n\n::: rechenwerk\n    options:\n      show_source: true\n\n- ## ::: yaml\n\n"
            "Begriff\n:   ::: rechenwerk\n\nText.[^1]\n\n[^1]: ::: rechenwerk\n\n"
            "<div markdown>::: rechenwerk</div>\n\n:::: rechenwerk\n", encoding="utf-8")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "direktive")
        r = self.sammeln()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("6 mkdocstrings-Direktiven entschärft", r.stdout)
        seite = (self.ziel / "fx" / "docs" / "api.html").read_text(encoding="utf-8")
        self.assertNotIn(":::", seite)
        self.assertIn(":\u200b:: rechenwerk", seite)
        self.assertIn(":\u200b:\u200b:: rechenwerk", seite)

    def test_nur_gelistete_module_im_suchpfad(self):
        self.assertEqual(self.sammeln().returncode, 0)
        cfg = json.loads((self.ziel / "_konfig.json").read_text(encoding="utf-8"))
        pfade = cfg["plugins"][1]["mkdocstrings"]["handlers"]["python"]["paths"]
        self.assertEqual(len(pfade), 1)
        self.assertEqual(Path(pfade[0]).name, "py")

    def test_leerer_generator(self):
        r = subprocess.run([sys.executable, str(WURZEL / "doku" / "sammeln.py"), str(self.liste), str(self.ziel),
                            "--generator", ""], capture_output=True, text=True, check=False)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assert_nichts_angelegt()

    def test_generator_fehler_bricht_ab(self):
        r = self.sammeln(env={"STUB_EXIT": "1"})
        self.assertEqual(r.returncode, 3, r.stdout + r.stderr)
        self.assert_nichts_angelegt()

    def test_generator_fehlt(self):
        r = subprocess.run([sys.executable, str(WURZEL / "doku" / "sammeln.py"), str(self.liste), str(self.ziel),
                            "--generator", str(self.tmp / "gibt-es-nicht")], capture_output=True, text=True,
                           check=False)
        self.assertEqual(r.returncode, 3, r.stdout + r.stderr)
        self.assertNotIn("Traceback", r.stderr)
        self.assert_nichts_angelegt()

    def test_ziel_existiert(self):
        self.ziel.mkdir()
        self.assertEqual(self.sammeln().returncode, 2)

    def test_fehlerhafte_projektliste(self):
        b = self.tmp / "b"
        b.mkdir()
        faelle = [
            [{"name": "../x"}], [{"name": "a/b"}], [{"name": ".versteckt"}], [{"name": ""}],
            [{"name": "fx"}, {"name": "fx"}],  # doppelt
            [{"name": "fx", "repo": str(self.tmp / "fehlt")}],
            [{"name": "fx", "repo": str(b)}],  # kein git-Repository
            [{"name": "fx", "pyhton": ["src/rechenwerk"]}],  # Tippfehler im Schlüssel
            [{"name": "fx", "python": ["intern/plan.md"]}],  # gesperrt, nicht im Export
            [{"name": "fx", "python": ["gibt/es/nicht.py"]}],
            [{"name": "fx", "python": ["src/rechenwerk", "src/rechenwerk/rechner.py", "rechenwerk"]}],
            [],  # keine Projekte
        ]
        for f in faelle:
            with self.subTest(f=f):
                self.projekte(f)
                r = self.sammeln()
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertNotIn("Traceback", r.stderr)
                self.assert_nichts_angelegt()
        self.projekte([{"name": "fx"}], kopf='[portal]\ntitel = "x"\nunbekannt = 1\n')
        self.assertEqual(self.sammeln().returncode, 2)
        self.liste.write_text("kein toml [", encoding="utf-8")
        self.assertEqual(self.sammeln().returncode, 2)

    def test_gleicher_modulname_doppelt(self):
        (self.repo / "werkzeug").mkdir()
        (self.repo / "werkzeug" / "rechner.py").write_text('"""Zweiter Rechner."""\n', encoding="utf-8")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "zweiter")
        self.projekte([{"name": "fx", "python": ["src/rechenwerk/rechner.py", "werkzeug/rechner.py"]}])
        r = self.sammeln()
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("rechner", r.stderr)

    def test_zwei_projekte(self):
        b = self.tmp / "b"
        (b / "normen").mkdir(parents=True)
        (b / "normen" / "projekt.toml").write_text("[pfade]\ngesperrt = []\n", encoding="utf-8")
        (b / "intern").mkdir()
        (b / "intern" / "liesmich.md").write_text("# B\n\nProjekt B zeigt seinen Ordner intern offen.\n",
                                                  encoding="utf-8")
        git(b, "init", "-q")
        git(b, "add", "-A")
        git(b, "commit", "-qm", "b")
        self.projekte([{"name": "fx", "python": ["src/rechenwerk"]}, {"name": "b", "repo": str(b)}])
        r = self.sammeln()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue((self.ziel / "b" / "intern" / "liesmich.html").is_file())

    def test_ausgabe_nennt_keine_gesperrten_pfade(self):
        r = self.sammeln()
        self.assertEqual(r.returncode, 0)
        for teil in ["daten/geheim", "intern/plan", "forschung/roh"]:
            self.assertNotIn(teil, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=1)
