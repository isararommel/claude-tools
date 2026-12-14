#!/usr/bin/env python3
"""Code-Doku-Portal: Sammelskript – baut aus einer Projektliste eine statische Doku-Site (nur Standardbibliothek).

Aufruf: sammeln.py PROJEKTLISTE ZIEL [--generator BEFEHL]
    Exportiert jedes Projekt gefiltert (portal.export) in einen Wegwerf-Ordner, baut die Site dort mit dem Generator
    (Vorgabe `zensical`) und prüft sie (portal.pruefen). Das Ziel entsteht erst, wenn alles sauber ist (fail-closed).
    Gelesen wird nur der Export; eine mkdocs.yml oder zensical.toml des Projekts wird nie verwendet.

Exit: 0 gebaut, 1 Prüfung meldet Funde, 2 Konfigurationsfehler, 3 Generator nicht startbar oder fehlgeschlagen.
"""

from __future__ import annotations

import argparse
import importlib
import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
portal = importlib.import_module("portal")

GENERATOR = "zensical"
GENERATOR_ZEIT = 1800  # Sekunden; ein hängender Generator soll den Bau nicht ewig blockieren
# Feste Liste: keine Erweiterung, die Dateien am Export vorbei liest (snippets, include, macros fehlen absichtlich).
MARKDOWN_ERWEITERUNGEN = [
    "abbr",
    "admonition",
    "attr_list",
    "def_list",
    "footnotes",
    "md_in_html",
    "tables",
    "toc",
    "pymdownx.details",
    "pymdownx.superfences",
    "pymdownx.highlight",
    "pymdownx.inlinehilite",
    "pymdownx.tabbed",
]
PORTAL_SCHLUESSEL = {"titel"}
PROJEKT_SCHLUESSEL = {"name", "repo", "python"}


class GeneratorFehler(Exception):
    """Generator nicht startbar oder mit Exit ≠ 0 beendet (Exit 3)."""


@dataclass
class Projekt:
    """Ein Eintrag der Projektliste; `sha`, `module` und `seiten` füllt erst der Bau."""

    name: str
    repo: Path
    python: list[str] = field(default_factory=list)
    sha: str = ""
    module: list[str] = field(default_factory=list)
    seiten: int = 0
    entschaerft: int = 0


def _projektliste_laden(pfad: Path) -> tuple[str, list[Projekt]]:
    """Liest und prüft die Projektliste vollständig, bevor irgendetwas angelegt wird."""
    try:
        text = pfad.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as fehler:
        raise portal.KonfigFehler(f"{pfad}: nicht lesbar ({fehler})") from fehler
    try:
        daten = tomllib.loads(text)
    except tomllib.TOMLDecodeError as fehler:
        raise portal.KonfigFehler(f"{pfad}: ungültiges TOML ({fehler})") from fehler
    if set(daten) - {"portal", "projekt"}:
        raise portal.KonfigFehler(f"{pfad}: unbekannter Abschnitt {sorted(set(daten) - {'portal', 'projekt'})[0]}")
    kopf = daten.get("portal")
    if not isinstance(kopf, dict):
        raise portal.KonfigFehler(f"{pfad}: Abschnitt [portal] fehlt")
    if set(kopf) - PORTAL_SCHLUESSEL:
        raise portal.KonfigFehler(f"{pfad}: unbekannter Schlüssel [portal].{sorted(set(kopf) - PORTAL_SCHLUESSEL)[0]}")
    titel = kopf.get("titel")
    if not isinstance(titel, str) or not titel.strip():
        raise portal.KonfigFehler(f"{pfad}: [portal].titel fehlt oder ist keine Zeichenkette")
    eintraege = daten.get("projekt")
    if not isinstance(eintraege, list) or not eintraege:
        raise portal.KonfigFehler(f"{pfad}: mindestens ein [[projekt]] nötig")
    projekte: list[Projekt] = []
    namen: set[str] = set()
    for nr, eintrag in enumerate(eintraege, 1):
        if not isinstance(eintrag, dict):
            raise portal.KonfigFehler(f"{pfad}: [[projekt]] Nr. {nr} ist keine Tabelle")
        if set(eintrag) - PROJEKT_SCHLUESSEL:
            raise portal.KonfigFehler(
                f"{pfad}: Projekt Nr. {nr}: unbekannter Schlüssel {sorted(set(eintrag) - PROJEKT_SCHLUESSEL)[0]}"
            )
        name = eintrag.get("name")
        if not isinstance(name, str) or not name or "/" in name or "\\" in name or name.startswith("."):
            raise portal.KonfigFehler(f"{pfad}: Projekt Nr. {nr}: name {name!r} ist kein einzelner Ordnername")
        if name in namen:
            raise portal.KonfigFehler(f"{pfad}: Projektname doppelt: {name}")
        namen.add(name)
        repo_roh = eintrag.get("repo")
        if not isinstance(repo_roh, str) or not repo_roh.strip():
            raise portal.KonfigFehler(f"{pfad}: Projekt {name}: repo fehlt oder ist keine Zeichenkette")
        repo = Path(repo_roh).expanduser()
        if not repo.is_dir():
            raise portal.KonfigFehler(f"{repo}: Repository von Projekt {name} fehlt")
        python = eintrag.get("python", [])
        if not isinstance(python, list) or not all(isinstance(p, str) for p in python):
            raise portal.KonfigFehler(f"{pfad}: Projekt {name}: python muss eine Liste von Zeichenketten sein")
        projekte.append(Projekt(name, repo, list(python)))
    return titel, projekte


def _module_bestimmen(arbeit: Path, projekte: list[Projekt]) -> list[str]:
    """Kopiert die gelisteten Module aus dem Export nach `arbeit/py/` – der einzige Suchpfad, damit mkdocstrings keine
    ungelisteten Geschwistermodule (auch anderer Projekte) findet. Doppelte Modulnamen sind ein Konfigurationsfehler."""
    gesehen: dict[str, str] = {}
    py = arbeit / "py"
    py.mkdir()
    for p in projekte:
        wurzel = arbeit / "export" / p.name
        for eintrag in p.python:
            if not eintrag or eintrag.startswith(("/", "~")) or ".." in Path(eintrag).parts:
                raise portal.KonfigFehler(f"Projekt {p.name}: python-Eintrag {eintrag!r} muss relativ und ohne '..' sein")
            pfad = wurzel / eintrag
            if eintrag.endswith(".py") and pfad.is_file():
                modul = pfad.stem
            elif pfad.is_dir() and (pfad / "__init__.py").is_file():
                modul = pfad.name
            else:
                raise portal.KonfigFehler(
                    f"Projekt {p.name}: python-Eintrag {eintrag!r} fehlt im Export oder ist weder .py-Datei noch Paket"
                )
            if modul in gesehen:
                raise portal.KonfigFehler(f"Modulname {modul} doppelt (Projekt {gesehen[modul]} und {p.name})")
            gesehen[modul] = p.name
            p.module.append(modul)
            if pfad.is_dir():
                shutil.copytree(pfad, py / modul)
            else:
                shutil.copyfile(pfad, py / pfad.name)
    return [str(py)]


# mkdocstrings-Direktiven (`::: modul` mit lokalem `options:` – show_source, force_inspection …) in Projekt-Markdown
# würden die feste Konfiguration umgehen. Markdown erkennt sie auch in Definitionslisten, Fußnoten und `<div markdown>`
# (mit Zensical nachgestellt), deshalb wird JEDES `:::` entschärft: ein Leerzeichen ohne Breite nach jedem Doppelpunkt,
# dem zwei weitere folgen. Die Anzeige bleibt gleich, auch in Codeblöcken.
_DREI_DOPPELPUNKTE = re.compile(r":(?=::)")


def _entschaerfen(text: str) -> tuple[str, int]:
    return _DREI_DOPPELPUNKTE.sub(":​", text), text.count(":::")


def _docs_aufbauen(arbeit: Path, titel: str, projekte: list[Projekt]) -> None:
    """Kopiert die Markdown-Seiten je Projekt, ergänzt die API-Seiten und schreibt die Übersicht."""
    docs = arbeit / "docs"
    docs.mkdir()
    for p in projekte:
        quelle, ordner = arbeit / "export" / p.name, docs / p.name
        ordner.mkdir()
        p.seiten = 0
        for md in sorted(quelle.rglob("*.md")):  # nur Markdown, alles andere bleibt im Export
            datei = ordner / md.relative_to(quelle)
            datei.parent.mkdir(parents=True, exist_ok=True)
            text, n = _entschaerfen(md.read_text(encoding="utf-8", errors="replace"))
            datei.write_text(text, encoding="utf-8")
            p.seiten += 1
            p.entschaerft += n
        for modul in p.module:
            api = ordner / "api" / f"{modul}.md"
            if api.exists():
                raise portal.KonfigFehler(f"Projekt {p.name}: Seite api/{modul}.md existiert schon im Projekt")
            api.parent.mkdir(parents=True, exist_ok=True)
            api.write_text(f"# {modul}\n\n::: {modul}\n", encoding="utf-8")
    zeilen = [f"# {titel}", ""] + [f"- {p.name} @ {p.sha[:12]}" for p in projekte]
    (docs / "index.md").write_text("\n".join(zeilen) + "\n", encoding="utf-8")


def _konfig_schreiben(arbeit: Path, titel: str, suchpfade: list[str]) -> None:
    """Schreibt die Generator-Konfiguration als JSON (gültiges YAML) mit fester, sicherer Erweiterungsliste."""
    config = {
        "site_name": titel,
        "docs_dir": "docs",
        "site_dir": "site",
        "markdown_extensions": MARKDOWN_ERWEITERUNGEN,
        "plugins": [
            {"search": {}},
            {
                "mkdocstrings": {
                    "handlers": {
                        "python": {
                            "paths": suchpfade,
                            "options": {
                                "show_source": False,
                                "allow_inspection": False,
                                "force_inspection": False,
                                "show_submodules": True,
                            },
                        }
                    }
                }
            },
        ],
    }
    (arbeit / "mkdocs.yml").write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")


def _generator_aufrufen(arbeit: Path, befehl: list[str], ausfuehrlich: bool) -> None:
    """Ruft den Generator im Arbeitsordner auf – ohne Shell, ohne GIT_*-Variablen, mit Zeitgrenze.

    Seine Ausgabe kann Linkziele in gesperrte Ordner nennen (tote Links); sie erscheint daher nur mit --ausfuehrlich,
    sonst nur die Zahl der Warnungen."""
    umgebung = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    # Ohne --strict: Warnungen (z. B. Links in Vorlagen) sollen den Bau nicht verhindern; die Leck-Schranke ist pruefen
    aufruf = [*befehl, "build", "--config-file", str(arbeit / "mkdocs.yml")]
    try:
        fertig = subprocess.run(aufruf, cwd=arbeit, env=umgebung, capture_output=True, check=False, timeout=GENERATOR_ZEIT)
    except subprocess.TimeoutExpired:
        raise GeneratorFehler(f"Generator nach {GENERATOR_ZEIT} s abgebrochen") from None
    except OSError as fehler:
        raise GeneratorFehler(f"Generator nicht startbar: {fehler.strerror or fehler}") from None
    ausgabe = re.sub(r"\x1b\[[0-9;]*m", "", (fertig.stdout + fertig.stderr).decode("utf-8", "replace"))
    warnungen = [z.strip() for z in ausgabe.splitlines() if z.lstrip().casefold().startswith("warning")]
    details = "".join(f"\n  {z}" for z in ausgabe.strip().splitlines()) if ausfuehrlich else ""
    if fertig.returncode != 0:
        raise GeneratorFehler(
            f"Generator endete mit Exit {fertig.returncode}, {len(warnungen)} Warnungen"
            + (details or " (Ausgabe mit --ausfuehrlich)")
        )
    print(f"Generator: {len(warnungen)} Warnungen" + details)


def _veroeffentlichen(site: Path, ziel: Path) -> None:
    """Kopiert die geprüfte Site atomar an ihr Ziel; daneben bleibt nichts liegen, auch nicht bei Fehlern."""
    huelle = Path(tempfile.mkdtemp(prefix=f".{ziel.name}.tmp-", dir=ziel.parent))
    try:
        shutil.copytree(site, huelle / ziel.name)
        (huelle / ziel.name).rename(ziel)
    except OSError as fehler:
        raise portal.KonfigFehler(f"Veröffentlichen nach {ziel} gescheitert ({fehler})") from fehler
    finally:
        shutil.rmtree(huelle, ignore_errors=True)


def bauen(liste: Path, ziel: Path, generator: str, ausfuehrlich: bool = False) -> int:
    """Baut die Site aus der Projektliste; das Ziel entsteht nur bei sauberem Prüfergebnis."""
    titel, projekte = _projektliste_laden(liste)
    ziel = ziel.absolute()
    if ziel.exists() or ziel.is_symlink():
        raise portal.KonfigFehler(f"{ziel}: existiert schon")
    if not ziel.parent.is_dir():
        raise portal.KonfigFehler(f"{ziel.parent}: Elternordner fehlt")
    try:
        befehl = shlex.split(generator)
    except ValueError as fehler:
        raise portal.KonfigFehler(f"Generator-Angabe ungültig ({fehler})") from fehler
    if not befehl:
        raise portal.KonfigFehler("Generator-Angabe ist leer")
    arbeit = Path(tempfile.mkdtemp(prefix="doku-bau-"))
    try:
        export = arbeit / "export"
        export.mkdir()
        for p in projekte:
            p.sha = portal.export(p.repo, export / p.name)  # Ausgabe nennt nur Anzahlen, nie ausfuehrlich=True
        suchpfade = _module_bestimmen(arbeit, projekte)
        _docs_aufbauen(arbeit, titel, projekte)
        _konfig_schreiben(arbeit, titel, suchpfade)
        _generator_aufrufen(arbeit, befehl, ausfuehrlich)
        quellen = [portal.Quelle(p.repo, p.name, p.sha) for p in projekte]
        if portal.pruefen(arbeit / "site", quellen, [], ausfuehrlich, quellpfade=ausfuehrlich) != 0:
            return 1
        _veroeffentlichen(arbeit / "site", ziel)
    finally:
        shutil.rmtree(arbeit, ignore_errors=True)
    for p in projekte:
        seiten = f"{p.seiten} Markdown-Seite" if p.seiten == 1 else f"{p.seiten} Markdown-Seiten"
        module = f"{len(p.module)} Modul" if len(p.module) == 1 else f"{len(p.module)} Module"
        hinweis = f", {p.entschaerft} mkdocstrings-Direktiven entschärft" if p.entschaerft else ""
        print(f"{p.name} @ {p.sha[:12]}: {seiten}, {module}{hinweis}")
    print(f"gebaut: {ziel}")
    return 0


def main(argv: list[str] | None = None) -> int:
    """Kommandozeile."""
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0], allow_abbrev=False)
    ap.add_argument("projektliste", type=Path)
    ap.add_argument("ziel", type=Path)
    ap.add_argument(
        "--generator",
        default=GENERATOR,
        metavar="BEFEHL",
        help="Befehlszeile des Generators (Vorgabe: %(default)s), zerlegt mit shlex.split",
    )
    ap.add_argument(
        "--ausfuehrlich",
        action="store_true",
        help="Generator-Ausgabe und Quellpfade der Funde zeigen (nennt gesperrte Pfade – nicht für Bau-Protokolle)",
    )
    a = ap.parse_args(argv)
    # SIGTERM wie Strg-C behandeln, damit die finally-Blöcke Arbeitsordner und halbe Ziele wegräumen
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))
    try:
        return bauen(a.projektliste, a.ziel, a.generator, a.ausfuehrlich)
    except portal.KonfigFehler as fehler:
        print(f"Fehler: {fehler}", file=sys.stderr)
        return 2
    except GeneratorFehler as fehler:
        print(f"Fehler: {fehler}", file=sys.stderr)
        return 3
    except OSError as fehler:
        print(f"Fehler: {fehler}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
