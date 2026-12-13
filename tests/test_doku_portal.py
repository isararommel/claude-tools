"""Tests für doku/portal.py (DOK-1): gefilterter Export und Prüfung der gebauten Site, mit der Fixture doku/fixture.sh."""

import contextlib
import gzip
import importlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
import zlib
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WURZEL / "doku"))
portal = importlib.import_module("portal")

# Git von der Umgebung entkoppeln (globale Excludes, Signaturen, Hooks verändern sonst das Ergebnis).
# Aus einem git-Hook gestartet, erben die Tests GIT_DIR/GIT_INDEX_FILE/GIT_WORK_TREE – die Fixture träfe sonst das
# echte Repository. Deshalb alle GIT_* entfernen.
for _k in [k for k in os.environ if k.startswith("GIT_")]:
    del os.environ[_k]
GIT_UMGEBUNG = {"GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_NOSYSTEM": "1", "GIT_TERMINAL_PROMPT": "0"}
os.environ.update(GIT_UMGEBUNG)

VERBOTEN = ["GEHEIM-MARKER-7f3a", "INTERN-MARKER-3e9d", "FORSCHUNG-MARKER-91c2", "SECRET-MARKER-c4e8",
            "IGNORE-MARKER-55d0", "LOG-MARKER-6b2f"]
ERLAUBT = "ERLAUBT-MARKER-0b1d"


def git(repo, *args):
    subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@example.invalid",
                    "-c", "commit.gpgsign=false", *args], check=True, capture_output=True)


def cli(*args):
    return subprocess.run([sys.executable, str(WURZEL / "doku" / "portal.py"), *map(str, args)],
                          capture_output=True, text=True, check=False)


class Basis(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="doku-test-"))
        self.repo = self.tmp / "fx"
        r = subprocess.run(["bash", str(WURZEL / "doku" / "fixture.sh"), str(self.repo)], capture_output=True,
                           text=True, check=False)
        self.assertEqual(r.returncode, 0, r.stderr)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def toml(self, text, commit=True):
        (self.repo / "normen" / "projekt.toml").write_text(text, encoding="utf-8")
        if commit:
            git(self.repo, "add", "normen/projekt.toml")
            git(self.repo, "commit", "-qm", "toml")

    def assert_ohne_marken(self, *ausgaben):
        for text in ausgaben:
            for m in VERBOTEN:
                self.assertNotIn(m, text)


class ExportTest(Basis):
    def export(self, *extra):
        ziel = self.tmp / "export"
        r = cli("export", self.repo, ziel, *extra)
        return ziel, r

    def dateien(self, ziel):
        return sorted(p.relative_to(ziel).as_posix() for p in ziel.rglob("*") if p.is_file() or p.is_symlink())

    def test_positiv_und_ausschluesse(self):
        ziel, r = self.export()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.dateien(ziel), [".gitignore", "compose.yml", "docs/architektur.md", "docs/index.md",
                                              "src/rechenwerk/__init__.py", "src/rechenwerk/rechner.py", "web/app.ts"])
        inhalt = "".join(p.read_text(encoding="utf-8") for p in ziel.rglob("*") if p.is_file())
        self.assertIn(ERLAUBT, inhalt)
        self.assert_ohne_marken(inhalt, r.stdout, r.stderr)
        # Ohne --ausfuehrlich nur Anzahlen je Grund, keine Namen gesperrter Ordner
        self.assertIn("forschung: 1, geheimnis: 1, gesperrt: 2, ignoriert: 1, sperrliste: 1, symlink: 1", r.stdout)
        self.assertNotIn("daten/geheim", r.stdout)
        self.assertFalse(any(p.name.startswith(".export.tmp") for p in self.tmp.iterdir()))
        shutil.rmtree(ziel)
        ziel, r = self.export("--ausfuehrlich")
        for pfad, grund in [("daten/geheim/kunden.csv", "gesperrt"), ("intern/plan.md", "gesperrt"),
                            ("forschung/roh.txt", "forschung"), ("dienst.secret", "geheimnis"),
                            ("bau.log", "ignoriert"), ("docs/kunden-link.csv", "symlink"),
                            ("normen/projekt.toml", "sperrliste")]:
            self.assertIn(f"weggelassen ({grund}): {pfad}", r.stdout)

    def test_ignoriert_nach_head_nicht_nach_index(self):
        # In HEAD getrackt, ignoriert, aber nur im Index entfernt (git rm --cached, nicht committet)
        (self.repo / "notiz.log").write_text("INDEX-MARKER-41aa nur im Index entfernt", encoding="utf-8")
        git(self.repo, "add", "-f", "notiz.log")
        git(self.repo, "commit", "-qm", "log")
        git(self.repo, "rm", "-q", "--cached", "notiz.log")
        ziel, r = self.export()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse((ziel / "notiz.log").exists())

    def test_git_umgebung_eines_hooks_wird_ignoriert(self):
        fremd = self.tmp / "fremd"
        fremd.mkdir()
        git(fremd, "init", "-q")
        umgebung = dict(os.environ, GIT_DIR=str(fremd / ".git"), GIT_WORK_TREE=str(fremd))
        r = subprocess.run([sys.executable, str(WURZEL / "doku" / "portal.py"), "export", str(self.repo),
                            str(self.tmp / "export")], capture_output=True, text=True, env=umgebung, check=False)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue((self.tmp / "export" / "web" / "app.ts").exists())

    def test_tippfehler_im_sperrschluessel(self):
        self.toml('[pfade]\ngesperrt = []\nforschungs_daten = ["forschung/"]\n')
        ziel, r = self.export()
        self.assertEqual(r.returncode, 2)
        self.assertIn("forschungs_daten", r.stderr)
        self.assertFalse(ziel.exists())

    def test_ordnermuster_fuer_geheimnisse(self):
        self.toml('[pfade]\ngesperrt = []\ngeheimnisse = [" zugang/ "]\n')
        (self.repo / "zugang").mkdir()
        (self.repo / "zugang" / "daten.txt").write_text("x", encoding="utf-8")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "zugang")
        ziel, r = self.export()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse((ziel / "zugang").exists())

    def test_head_toml_kein_utf8(self):
        (self.repo / "normen" / "projekt.toml").write_bytes(b"[pfade]\ngesperrt = [\"\xff\"]\n")
        git(self.repo, "add", "normen/projekt.toml")
        git(self.repo, "commit", "-qm", "kaputt")
        ziel, r = self.export()
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertNotIn("Traceback", r.stderr)

    def test_export_nimmt_head_nicht_arbeitsbaum(self):
        (self.repo / "docs" / "neu.md").write_text("ungetrackt", encoding="utf-8")
        (self.repo / "docs" / "index.md").write_text("geändert, nicht committet", encoding="utf-8")
        ziel, r = self.export()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse((ziel / "docs" / "neu.md").exists())
        self.assertIn("Testprojekt", (ziel / "docs" / "index.md").read_text(encoding="utf-8"))

    def test_sperrliste_aus_arbeitsbaum_wirkt_zusaetzlich(self):
        self.toml('[pfade]\ngesperrt = ["daten/geheim/", "Intern", "web/"]\nforschungsdaten = ["forschung/"]\n',
                  commit=False)
        ziel, r = self.export()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse((ziel / "web").exists())

    def test_sperrliste_aus_head_wirkt_weiter(self):
        (self.repo / "normen" / "projekt.toml").write_text("[pfade]\ngesperrt = []\n", encoding="utf-8")
        ziel, r = self.export()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse((ziel / "daten").exists())
        self.assertFalse((ziel / "intern").exists())

    def test_abbrueche_ohne_ziel(self):
        faelle = {
            "fehlt": None,
            "kaputt": "[pfade\ngesperrt = [",
            "ohne pfade": "[projekt]\nname = 'x'\n",
            "ohne gesperrt": "[pfade]\nforschungsdaten = []\n",
            "kein array": '[pfade]\ngesperrt = "daten/"\n',
            "leerer eintrag": '[pfade]\ngesperrt = [" "]\n',
            "glob": '[pfade]\ngesperrt = ["daten/*"]\n',
            "absolut": '[pfade]\ngesperrt = ["/etc"]\n',
            "punktpunkt": '[pfade]\ngesperrt = ["a/../daten"]\n',
            "forschung kein array": '[pfade]\ngesperrt = []\nforschungsdaten = "x"\n',
        }
        for name, text in faelle.items():
            with self.subTest(name):
                datei = self.repo / "normen" / "projekt.toml"
                if text is None:
                    git(self.repo, "rm", "-q", "normen/projekt.toml")
                    git(self.repo, "commit", "-qm", "weg")
                else:
                    if not datei.exists():
                        datei.parent.mkdir(exist_ok=True)
                    self.toml(text)
                ziel, r = self.export()
                self.assertEqual(r.returncode, 2, (name, r.stdout, r.stderr))
                self.assertFalse(ziel.exists(), name)
                self.assertEqual([p for p in self.tmp.iterdir() if p.name != "fx"], [], name)

    def test_arbeitsbaum_kaputt_bricht_ab(self):
        self.toml("[pfade\n", commit=False)
        ziel, r = self.export()
        self.assertEqual(r.returncode, 2)
        self.assertFalse(ziel.exists())

    def test_ziel_existiert_oder_liegt_im_repo(self):
        r = cli("export", self.repo, self.tmp / "fehlt" / "export")
        self.assertEqual(r.returncode, 2)
        self.assertIn("Elternordner fehlt", r.stderr)
        self.assertFalse((self.tmp / "fehlt").exists())
        (self.tmp / "export").mkdir()
        self.assertEqual(self.export()[1].returncode, 2)
        r = cli("export", self.repo, self.repo / "docs" / "export")
        self.assertEqual(r.returncode, 2)
        self.assertFalse((self.repo / "docs" / "export").exists())

    def test_kein_repo_oder_unterordner(self):
        self.assertEqual(cli("export", self.tmp / "gibtsnicht", self.tmp / "e").returncode, 2)
        self.assertEqual(cli("export", self.repo / "docs", self.tmp / "e").returncode, 2)

    def test_geheimnisse_ohne_projektliste_und_gross_klein(self):
        self.toml('[pfade]\ngesperrt = ["daten/geheim/", "Intern"]\nforschungsdaten = ["forschung/"]\n')
        (self.repo / "Server.PEM").write_text("x", encoding="utf-8")
        (self.repo / ".ENV").write_text("x", encoding="utf-8")
        git(self.repo, "add", "-f", "Server.PEM", ".ENV")
        git(self.repo, "commit", "-qm", "geheim")
        ziel, r = self.export()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse((ziel / "Server.PEM").exists())
        self.assertFalse((ziel / ".ENV").exists())
        self.assertFalse((ziel / "dienst.secret").exists())

    def test_grundliste_deckt_vorlage(self):
        # Die Vorlage enthält Platzhalter (@@…@@) und ist kein gültiges TOML – nur die geheimnisse-Zeile lesen.
        text = (WURZEL / "vorlage" / "normen" / "projekt.toml").read_text(encoding="utf-8")
        zeile = next(z for z in text.splitlines() if z.startswith("geheimnisse ="))
        vorgabe = tomllib.loads(zeile)["geheimnisse"]
        self.assertTrue(vorgabe)
        self.assertTrue(set(vorgabe) <= set(portal.GRUND_GEHEIMNISSE), set(vorgabe) - set(portal.GRUND_GEHEIMNISSE))

    def test_umlaute_nfd(self):
        self.toml('[pfade]\ngesperrt = ["Prüfung/"]\n')
        nfd = "Prüfung"
        (self.repo / nfd).mkdir()
        (self.repo / nfd / "a.txt").write_text("x", encoding="utf-8")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "nfd")
        ziel, r = self.export()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual([p for p in ziel.rglob("a.txt")], [])


class PruefenTest(Basis):
    def setUp(self):
        super().setUp()
        self.site = self.tmp / "site"
        (self.site / "fixture" / "referenz").mkdir(parents=True)
        (self.site / "index.html").write_text(
            "<h1>Fixture-Portal</h1><p>Testprojekt für das Doku-Portal.</p>"
            "<p>Beispielprojekt Rechenwerk, Lizenz MIT</p>", encoding="utf-8")
        (self.site / "fixture" / "referenz" / "index.html").write_text(
            f"<p>{ERLAUBT}</p><p>Addiert zwei Zahlen.</p>", encoding="utf-8")
        (self.site / "search.json").write_text(json.dumps({"docs": [{"text": "Addiert zwei Zahlen"}]}),
                                               encoding="utf-8")
        (self.site / "logo.png").write_bytes(b"\x89PNG\r\n\x1a\n\xff\xfe")

    def pruefen(self, *extra):
        return cli("pruefen", self.site, "--repo", self.repo, *extra)

    def test_saubere_site(self):
        r = self.pruefen()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("0 Funde", r.stdout)

    def test_leck_varianten(self):
        varianten = {
            "klar.html": "<p>GEHEIM-MARKER-7f3a;123</p>",
            "entity.html": "<p>FORSCHUNG&#45;MARKER&#x2D;91c2 Rohdaten</p>",
            "zerlegt.html": "<p>INTERN-<span class='hl'>MARKER</span>-3e9d nicht ver&ouml;ffentlichen</p>",
            "index.json": json.dumps({"text": "token=SECRET-MARKER-c4e8"}).replace("=", "\\u003d"),
            "log.html": "<pre>LOG-MARKER-6b2f\nProtokollzeile</pre>",
        }
        for name, inhalt in varianten.items():
            with self.subTest(name):
                datei = self.site / name
                datei.write_text(inhalt, encoding="utf-8")
                r = self.pruefen()
                datei.unlink()
                self.assertEqual(r.returncode, 1, (name, r.stdout))
                self.assertIn(f"FUND {name}: enthält Zeile aus fx:", r.stdout)
                self.assert_ohne_marken(r.stdout, r.stderr)

    def test_leck_in_gz(self):
        (self.site / "sitemap.xml.gz").write_bytes(gzip.compress(b"<x>GEHEIM-MARKER-7f3a;123</x>"))
        r = self.pruefen()
        self.assertEqual(r.returncode, 1)
        self.assertIn("FUND sitemap.xml.gz: enthält Zeile", r.stdout)
        self.assert_ohne_marken(r.stdout, r.stderr)

    def test_pfad_leck(self):
        for rel in ["fixture/daten/geheim/kunden/index.html", "fixture/Intern/plan.html", "x/forschung/a.html"]:
            with self.subTest(rel):
                datei = self.site / rel
                datei.parent.mkdir(parents=True, exist_ok=True)
                datei.write_text("leer", encoding="utf-8")
                r = self.pruefen()
                shutil.rmtree(self.site / rel.split("/")[0] / rel.split("/")[1])
                self.assertEqual(r.returncode, 1, (rel, r.stdout))
                self.assertIn("Pfad trifft Sperreintrag", r.stdout)

    def test_teilpfad_ist_kein_fund(self):
        datei = self.site / "fixture" / "daten" / "index.html"
        datei.parent.mkdir(parents=True)
        datei.write_text("Übersicht", encoding="utf-8")
        self.assertEqual(self.pruefen().returncode, 0)

    def test_geheimnis_dateiname(self):
        (self.site / "dienst.secret").write_text("leer", encoding="utf-8")
        r = self.pruefen()
        self.assertEqual(r.returncode, 1)
        self.assertIn("Geheimnis-Muster", r.stdout)

    def test_schluesselformen(self):
        strich = "-" * 5
        proben = [strich + "BEGIN OPENSSH PRIVATE KEY" + strich, "gh" + "p_" + "A" * 36, "AK" + "IA" + "B" * 16,
                  "sk-" + "ant-" + "x" * 24, "xo" + "xb-" + "1" * 12]
        for probe in proben:
            with self.subTest(probe[:6]):
                (self.site / "k.html").write_text(f"<code>{probe}</code>", encoding="utf-8")
                r = self.pruefen()
                self.assertEqual(r.returncode, 1, r.stdout)
                self.assertNotIn(probe, r.stdout + r.stderr)

    def test_verboten_kanarie(self):
        (self.site / "q.html").write_text("<pre># QUELLTEXT-MARKER-aa11</pre>", encoding="utf-8")
        r = self.pruefen("--verboten", "QUELLTEXT-MARKER-aa11")
        self.assertEqual(r.returncode, 1)
        self.assertIn("--verboten Nr. 1", r.stdout)
        self.assertNotIn("QUELLTEXT", r.stdout)

    def test_binaer_ohne_bildendung(self):
        (self.site / "daten.bin").write_bytes(b"\xff\xfe\x00\x01")
        r = self.pruefen()
        self.assertEqual(r.returncode, 1)
        self.assertIn("nicht prüfbar", r.stdout)

    def test_symlink_in_site(self):
        (self.site / "link.html").symlink_to(self.site / "index.html")
        self.assertEqual(self.pruefen().returncode, 1)

    def zusatz(self, pfad, inhalt):
        """Legt eine weitere ausgeschlossene Datei im Repository an und committet sie."""
        datei = self.repo / pfad
        datei.parent.mkdir(parents=True, exist_ok=True)
        datei.write_text(inhalt, encoding="utf-8")
        git(self.repo, "add", "-f", pfad)
        git(self.repo, "commit", "-qm", "zusatz")

    def test_leck_mit_spitzen_klammern(self):
        self.zusatz("daten/geheim/regel.py", "if betrag < grenze and konto > 0: kunde_geheim_123\n")
        (self.site / "regel.html").write_text(
            "<pre><code>if betrag &lt; grenze and konto &gt; 0: kunde_geheim_123</code></pre>", encoding="utf-8")
        r = self.pruefen()
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("FUND regel.html: enthält Zeile aus fx:daten/geheim/regel.py", r.stdout)
        (self.site / "regel.html").unlink()
        (self.site / "index.json").write_text(json.dumps({"t": "<code>if betrag &lt; grenze and konto &gt; 0: "
                                                               "kunde_geheim_123</code>"}).replace("<", "\\u003c"),
                                              encoding="utf-8")
        self.assertEqual(self.pruefen().returncode, 1)

    def test_kurzer_geheimer_wert(self):
        self.zusatz("zugang.secret", "PW=Xk9q2LmZ\n")
        (self.site / "w.html").write_text("<p>Passwort: Xk9q2LmZ</p>", encoding="utf-8")
        r = self.pruefen()
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("enthält Text aus fx:zugang.secret", r.stdout)
        self.assertNotIn("Xk9q2LmZ", r.stdout + r.stderr)

    def test_kurze_wortwerte_kein_fund(self):
        self.zusatz(".env.example", "MODE=production\nHOST=localhost\n")
        (self.site / "w.html").write_text("<p>Läuft in production auf localhost.</p>", encoding="utf-8")
        self.assertEqual(self.pruefen().returncode, 0)

    def test_pfadregel_ganze_segmente(self):
        ok = self.site / "referenz" / "rechenwerk" / "interner_cache" / "index.html"
        ok.parent.mkdir(parents=True)
        ok.write_text("leer", encoding="utf-8")
        self.assertEqual(self.pruefen().returncode, 0)
        self.toml('[pfade]\ngesperrt = ["daten/geheim/", "Intern", "notizen.md"]\nforschungsdaten = ["forschung/"]\n')
        seite = self.site / "fixture" / "notizen" / "index.html"
        seite.parent.mkdir(parents=True)
        seite.write_text("leer", encoding="utf-8")
        r = self.pruefen()
        self.assertEqual(r.returncode, 1)
        self.assertIn("FUND fixture/notizen/index.html: Pfad trifft Sperreintrag notizen.md", r.stdout)

    def test_gz_kaputt(self):
        (self.site / "x.gz").write_bytes(gzip.compress(b"abc")[:12] + b"\x00" * 8)
        r = self.pruefen()
        self.assertEqual(r.returncode, 1)
        self.assertIn(".gz nicht lesbar", r.stdout)
        self.assertNotIn("Traceback", r.stderr)

    def test_sperrliste_wird_nicht_abgeglichen(self):
        # Zeilen der projekt.toml (Kommentare, Pfade) stehen oft auch in der Doku – kein Fund.
        (self.site / "konfig.html").write_text('<pre>geheimnisse = [".env", "*.env", "*.secret", "*.key", "*.pem"]'
                                               "</pre>", encoding="utf-8")
        self.assertEqual(self.pruefen().returncode, 0)

    def test_objects_inv(self):
        kopf = b"# Sphinx inventory version 2\n# Project: P\n# Version: 0\n# zlib\n"
        (self.site / "objects.inv").write_bytes(kopf + zlib.compress(b"rechenwerk.addiere py:function 1 a.html -\n"))
        self.assertEqual(self.pruefen().returncode, 0)
        (self.site / "objects.inv").write_bytes(kopf + zlib.compress(b"GEHEIM-MARKER-7f3a;123\n"))
        r = self.pruefen()
        self.assertEqual(r.returncode, 1)
        self.assertIn("FUND objects.inv: enthält Zeile", r.stdout)

    def test_konfigfehler(self):
        leer = self.tmp / "leer"
        leer.mkdir()
        self.assertEqual(cli("pruefen", leer, "--repo", self.repo).returncode, 2)
        self.assertEqual(cli("pruefen", self.site).returncode, 2)
        self.assertEqual(cli("pruefen", self.tmp / "fehlt", "--repo", self.repo).returncode, 2)
        self.toml("[pfade]\n")
        self.assertEqual(self.pruefen().returncode, 2)


class KanonTest(unittest.TestCase):
    def test_kanon(self):
        self.assertEqual(portal.kanon("A-<b>b</b> &amp; \\u00fc"), portal.kanon("ab & ü"))
        self.assertEqual(portal.kanon("----- ==== ****"), "")


class ProjektTest(Basis):
    """Mehrere Projekte in einer Site (DOK-2): Unterordner je Projekt, SHA-Bindung, erlaubte Zeilen gemeinsam."""

    def setUp(self):
        super().setUp()
        self.b = self.tmp / "b"
        (self.b / "normen").mkdir(parents=True)
        (self.b / "normen" / "projekt.toml").write_text("[pfade]\ngesperrt = []\n", encoding="utf-8")
        (self.b / "intern").mkdir()
        (self.b / "intern" / "liesmich.md").write_text("Projekt B zeigt seinen Ordner intern offen.\n",
                                                       encoding="utf-8")
        git(self.b, "init", "-q")
        git(self.b, "add", "-A")
        git(self.b, "commit", "-qm", "b")
        self.site = self.tmp / "site"
        (self.site / "b" / "intern").mkdir(parents=True)
        (self.site / "b" / "intern" / "index.html").write_text("<p>Projekt B zeigt seinen Ordner intern offen.</p>",
                                                              encoding="utf-8")

    def sha(self, repo):
        return subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True, text=True,
                              check=True).stdout.strip()

    def pruefen(self, *extra):
        return cli("pruefen", self.site, "--projekt", "fx", self.repo, self.sha(self.repo),
                   "--projekt", "b", self.b, self.sha(self.b), *extra)

    def test_pfadregel_nur_im_eigenen_unterordner(self):
        r = self.pruefen()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        (self.site / "fx" / "intern").mkdir(parents=True)
        (self.site / "fx" / "intern" / "index.html").write_text("leer", encoding="utf-8")
        r = self.pruefen()
        self.assertEqual(r.returncode, 1)
        self.assertIn("FUND fx/intern/index.html: Pfad trifft Sperreintrag intern", r.stdout)
        self.assertNotIn("FUND b/", r.stdout)

    def test_ausserhalb_der_unterordner_gelten_alle_regeln(self):
        (self.site / "intern").mkdir()
        (self.site / "intern" / "x.html").write_text("leer", encoding="utf-8")
        r = self.pruefen()
        self.assertEqual(r.returncode, 1)
        self.assertIn("FUND intern/x.html", r.stdout)

    def test_repo_ohne_unterordner_gilt_ueberall(self):
        r = cli("pruefen", self.site, "--repo", self.repo, "--projekt", "b", self.b, self.sha(self.b))
        self.assertEqual(r.returncode, 1)
        self.assertIn("FUND b/intern/index.html: Pfad trifft Sperreintrag intern", r.stdout)

    def test_sha_abweichung_bricht_ab(self):
        r = cli("pruefen", self.site, "--projekt", "fx", self.repo, "0" * 40, "--projekt", "b", self.b,
                self.sha(self.b))
        self.assertEqual(r.returncode, 2)
        self.assertIn("weicht vom Export", r.stderr)

    def test_unzulaessige_unterordner(self):
        for name in ["../x", "a/b", ".", ""]:
            r = cli("pruefen", self.site, "--projekt", name, self.b, self.sha(self.b))
            self.assertEqual(r.returncode, 2, name)
        r = cli("pruefen", self.site, "--projekt", "b", self.b, self.sha(self.b), "--projekt", "b", self.b,
                self.sha(self.b))
        self.assertEqual(r.returncode, 2)
        self.assertIn("doppelt", r.stderr)

    def test_erlaubte_zeilen_gelten_ueber_alle_projekte(self):
        # Projekt B exportiert eine Zeile, die in fx gesperrt ist: Sie ist dann ohnehin veröffentlicht, kein Fund.
        (self.b / "plan.md").write_text("INTERN-MARKER-3e9d nicht veröffentlichen\n", encoding="utf-8")
        git(self.b, "add", "-A")
        git(self.b, "commit", "-qm", "plan")
        (self.site / "b" / "plan.html").write_text("<p>INTERN-MARKER-3e9d nicht veröffentlichen</p>",
                                                  encoding="utf-8")
        self.assertEqual(self.pruefen().returncode, 0)
        r = cli("pruefen", self.site, "--projekt", "fx", self.repo, self.sha(self.repo))
        self.assertEqual(r.returncode, 1)
        self.assertIn("enthält Zeile aus fx:intern/plan.md", r.stdout)

    def test_ordnerregeln_am_anfang_verankert(self):
        # `Intern` ist in fx gesperrt; eine API-Seite fx/api/intern/ oder fx/src/intern/ ist kein Pfadleck
        for teil in ["api/intern", "src/intern"]:
            seite = self.site / "fx" / teil / "index.html"
            seite.parent.mkdir(parents=True)
            seite.write_text("leer", encoding="utf-8")
        self.assertEqual(self.pruefen().returncode, 0)
        (self.site / "fx" / "daten" / "geheim").mkdir(parents=True)
        (self.site / "fx" / "daten" / "geheim" / "kunden.html").write_text("leer", encoding="utf-8")
        r = self.pruefen()
        self.assertEqual(r.returncode, 1)
        self.assertIn("FUND fx/daten/geheim/kunden.html: Pfad trifft Sperreintrag daten/geheim/", r.stdout)

    def test_knappe_ausgabe_ohne_quellpfade(self):
        (self.site / "b" / "leck.html").write_text("<p>INTERN-MARKER-3e9d nicht veröffentlichen</p>",
                                                  encoding="utf-8")
        (self.site / "fx" / "intern").mkdir(parents=True)
        (self.site / "fx" / "intern" / "x.html").write_text("leer", encoding="utf-8")
        quellen = [portal.Quelle(self.repo, "fx", self.sha(self.repo)), portal.Quelle(self.b, "b", self.sha(self.b))]
        puffer = io.StringIO()
        with contextlib.redirect_stdout(puffer):
            self.assertEqual(portal.pruefen(self.site, quellen, [], quellpfade=False), 1)
        aus = puffer.getvalue()
        self.assertIn("FUND b/leck.html: enthält Zeile aus fx (gesperrt)", aus)
        self.assertIn("FUND fx/intern/x.html: Pfad trifft Sperreintrag\n", aus)
        self.assertNotIn("plan.md", aus)

    def test_export_gibt_sha_zurueck(self):
        self.assertEqual(portal.export(self.b, self.tmp / "exp-b"), self.sha(self.b))


if __name__ == "__main__":
    unittest.main(verbosity=1)
