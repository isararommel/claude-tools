#!/usr/bin/env python3
"""Code-Doku-Portal: Sammelskript – baut aus einer Projektliste eine statische Doku-Site (nur Standardbibliothek).

Aufruf: sammeln.py PROJEKTLISTE ZIEL [--generator BEFEHL] [--typedoc BEFEHL] [--redoc DATEI] [--csp DATEI]
    Exportiert jedes Projekt gefiltert (portal.export) in einen Wegwerf-Ordner, baut die Site dort mit dem Generator
    (Vorgabe `zensical`) und prüft sie (portal.pruefen). Das Ziel entsteht erst, wenn alles sauber ist (fail-closed).
    Gelesen wird nur der Export; eine mkdocs.yml, zensical.toml, tsconfig.json oder typedoc.json des Projekts wird nie
    verwendet. TypeScript-Referenz über TypeDoc (Markdown), OpenAPI über das Redoc-Bündel; beides liegt vor dem
    Generatorlauf in docs/ und damit unter derselben Prüfung.

Exit: 0 gebaut, 1 Prüfung meldet Funde, 2 Konfigurationsfehler, 3 Generator nicht startbar oder fehlgeschlagen.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import importlib
import json
import os
import re
import shlex
import signal
import shutil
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
MARKDOWN_ERWEITERUNGEN = ["abbr", "admonition", "attr_list", "def_list", "footnotes", "md_in_html", "tables", "toc",
                          "pymdownx.details", "pymdownx.superfences", "pymdownx.highlight", "pymdownx.inlinehilite",
                          "pymdownx.tabbed"]
PORTAL_SCHLUESSEL = {"titel"}
PROJEKT_SCHLUESSEL = {"name", "repo", "python", "typescript", "openapi"}
# Namen, die der Generator oder dieses Skript selbst in der Site-Wurzel belegen
RESERVIERT = {"assets", "search"}
TS_ENDUNGEN = (".ts", ".tsx", ".mts", ".cts")
OPENAPI_ENDUNGEN = (".yaml", ".yml", ".json")
TYPEDOC = "typedoc"
# TypeDoc liest über diese Tags beliebige Dateien des Rechners ein (`{@include /pfad}`, `@includeCode`, `@document`;
# nachgestellt mit TypeDoc 0.28.20). In der TS-Kopie bekommt jedes `@` davor ein Leerzeichen ohne Breite.
_TYPEDOC_DATEI_TAGS = re.compile(r"@(?=(?:include|document))", re.IGNORECASE)
# Tiefe, bis zu der die CSP die ortsabhängigen Theme-Skripte zulässt (je Ordnerebene ein `../` mehr)
CSP_TIEFE = 12
CSP_FEST = ("default-src 'none'; script-src 'self'{hashes}; style-src 'self' 'unsafe-inline'; img-src 'self' data:; "
            "font-src 'self' data:; connect-src 'self'; worker-src 'self'; manifest-src 'self'; base-uri 'none'; "
            "form-action 'none'; frame-ancestors 'none'; object-src 'none'")


class GeneratorFehler(Exception):
    """Generator nicht startbar oder mit Exit ≠ 0 beendet (Exit 3)."""


@dataclass
class Projekt:
    """Ein Eintrag der Projektliste; `sha`, `module` und `seiten` füllt erst der Bau."""

    name: str
    repo: Path
    python: list[str] = field(default_factory=list)
    typescript: list[str] = field(default_factory=list)
    openapi: list[str] = field(default_factory=list)
    sha: str = ""
    module: list[str] = field(default_factory=list)
    seiten: int = 0
    entschaerft: int = 0
    ts_seiten: int = 0
    ts_tags: int = 0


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
                f"{pfad}: Projekt Nr. {nr}: unbekannter Schlüssel {sorted(set(eintrag) - PROJEKT_SCHLUESSEL)[0]}")
        name = eintrag.get("name")
        if not isinstance(name, str) or not name or "/" in name or "\\" in name or name.startswith("."):
            raise portal.KonfigFehler(f"{pfad}: Projekt Nr. {nr}: name {name!r} ist kein einzelner Ordnername")
        if name.casefold() in RESERVIERT:
            raise portal.KonfigFehler(f"{pfad}: Projektname {name} ist reserviert ({', '.join(sorted(RESERVIERT))})")
        if name in namen:
            raise portal.KonfigFehler(f"{pfad}: Projektname doppelt: {name}")
        namen.add(name)
        repo_roh = eintrag.get("repo")
        if not isinstance(repo_roh, str) or not repo_roh.strip():
            raise portal.KonfigFehler(f"{pfad}: Projekt {name}: repo fehlt oder ist keine Zeichenkette")
        repo = Path(repo_roh).expanduser()
        if not repo.is_dir():
            raise portal.KonfigFehler(f"{repo}: Repository von Projekt {name} fehlt")
        listen: dict[str, list[str]] = {}
        for schluessel in ("python", "typescript", "openapi"):
            wert = eintrag.get(schluessel, [])
            if not isinstance(wert, list) or not all(isinstance(w, str) for w in wert):
                raise portal.KonfigFehler(
                    f"{pfad}: Projekt {name}: {schluessel} muss eine Liste von Zeichenketten sein")
            for w in wert:
                if not w or w.startswith(("/", "~")) or ".." in Path(w).parts:
                    raise portal.KonfigFehler(
                        f"Projekt {name}: {schluessel}-Eintrag {w!r} muss relativ und ohne '..' sein")
            listen[schluessel] = list(wert)
        projekte.append(Projekt(name, repo, **listen))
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
            pfad = wurzel / eintrag
            if eintrag.endswith(".py") and pfad.is_file():
                modul = pfad.stem
            elif pfad.is_dir() and (pfad / "__init__.py").is_file():
                modul = pfad.name
            else:
                raise portal.KonfigFehler(f"Projekt {p.name}: python-Eintrag {eintrag!r} fehlt im Export oder ist "
                                          "weder .py-Datei noch Paket")
            if modul in gesehen:
                raise portal.KonfigFehler(f"Modulname {modul} doppelt (Projekt {gesehen[modul]} und {p.name})")
            gesehen[modul] = p.name
            p.module.append(modul)
            if pfad.is_dir():
                shutil.copytree(pfad, py / modul)
            else:
                shutil.copyfile(pfad, py / pfad.name)
    return [str(py)]


def _eintrag_dateien(wurzel: Path, p: Projekt, schluessel: str, eintrag: str, endungen: tuple[str, ...]) -> list[Path]:
    """Dateien eines typescript- oder openapi-Eintrags im Export (Ordner: alle passenden Dateien darin)."""
    pfad = wurzel / eintrag
    if pfad.is_file() and pfad.name.endswith(endungen):
        return [pfad]
    if pfad.is_dir():
        dateien = sorted(d for d in pfad.rglob("*") if d.is_file() and d.name.endswith(endungen))
        if dateien:
            return dateien
    raise portal.KonfigFehler(f"Projekt {p.name}: {schluessel}-Eintrag {eintrag!r} fehlt im Export oder enthält "
                              f"keine Datei mit {'/'.join(endungen)}")


def _typedoc_aufrufen(arbeit: Path, p: Projekt, befehl: list[str], ausfuehrlich: bool) -> Path:
    """Erzeugt die TS-Referenz als Markdown aus einer Kopie der gelisteten TS-Dateien; liefert den Ausgabeordner.

    TypeDoc bekommt nur eigene Dateien: tsconfig.json und typedoc.json liegen außerhalb der Kopie, das Arbeitsverzeichnis
    enthält keine Konfiguration des Projekts. `noResolve` hält Importe und `/// <reference>` aus dem Programm,
    `types: []` die @types-Pakete. Dateien lesende Tags sind in der Kopie entschärft (_TYPEDOC_DATEI_TAGS)."""
    wurzel, ts = arbeit / "export" / p.name, arbeit / "ts" / p.name
    quelle = ts / "src"
    for eintrag in p.typescript:
        for datei in _eintrag_dateien(wurzel, p, "typescript", eintrag, TS_ENDUNGEN):
            ziel = quelle / datei.relative_to(wurzel)
            ziel.parent.mkdir(parents=True, exist_ok=True)
            text = datei.read_text(encoding="utf-8", errors="replace")
            p.ts_tags += len(_TYPEDOC_DATEI_TAGS.findall(text))
            ziel.write_text(_TYPEDOC_DATEI_TAGS.sub("@​", text), encoding="utf-8")
    tsconfig = {"compilerOptions": {"noEmit": True, "noResolve": True, "skipLibCheck": True, "types": [],
                                    "allowJs": False, "target": "ES2022", "module": "ESNext",
                                    "moduleResolution": "bundler", "jsx": "preserve"},
                "include": [f"src/**/*{e}" for e in TS_ENDUNGEN]}
    (ts / "tsconfig.json").write_text(json.dumps(tsconfig, indent=2) + "\n", encoding="utf-8")
    aus = ts / "out"
    optionen = {"entryPoints": [str(quelle)], "entryPointStrategy": "expand", "tsconfig": str(ts / "tsconfig.json"),
                "out": str(aus), "plugin": ["typedoc-plugin-markdown"], "name": p.name, "readme": "none",
                "disableSources": True, "disableGit": True, "skipErrorChecking": True,
                "excludeExternals": True, "hideGenerator": True, "includeVersion": False, "projectDocuments": []}
    (ts / "typedoc.json").write_text(json.dumps(optionen, indent=2) + "\n", encoding="utf-8")
    _werkzeug_aufrufen("TypeDoc", [*befehl, "--options", str(ts / "typedoc.json")], ts, ausfuehrlich)
    fremd = [d for d in aus.rglob("*") if d.is_symlink() or (d.is_file() and d.suffix != ".md")] if aus.is_dir() else []
    if not aus.is_dir() or fremd:
        raise GeneratorFehler(f"TypeDoc für Projekt {p.name}: " + (
            f"{len(fremd)} Ausgabedateien sind kein Markdown" if aus.is_dir() else "keine Ausgabe"))
    return aus


def _openapi_seiten(arbeit: Path, p: Projekt, ordner: Path, redoc_url: str) -> None:
    """Legt je OpenAPI-Datei die Spec (gleicher Ursprung, nie inline) und eine Seite mit dem Redoc-Element an.

    Die Seite `api/openapi/<stamm>.md` wird zu `api/openapi/<stamm>/index.html`; Spec und Bündel sind relativ dazu
    adressiert. Redoc lädt die Spec selbst (`connect-src 'self'`), ein eigenes Inline-Skript gibt es nicht."""
    wurzel = arbeit / "export" / p.name
    ziel = ordner / "api" / "openapi"
    stamm_gesehen: set[str] = set()
    for eintrag in p.openapi:
        for datei in _eintrag_dateien(wurzel, p, "openapi", eintrag, OPENAPI_ENDUNGEN):
            stamm = datei.stem
            if stamm.casefold() in stamm_gesehen or (ziel / datei.name).exists() or (ziel / f"{stamm}.md").exists():
                raise portal.KonfigFehler(f"Projekt {p.name}: OpenAPI-Datei {stamm} doppelt oder schon im Projekt")
            stamm_gesehen.add(stamm.casefold())
            ziel.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(datei, ziel / datei.name)
            tiefe = len((ziel / stamm).relative_to(arbeit / "docs").parts)
            zurueck = "../" * tiefe
            (ziel / f"{stamm}.md").write_text(
                f"# {stamm}\n\n<redoc spec-url=\"../{datei.name}\"></redoc>\n"
                f"<script src=\"{zurueck}{redoc_url}\"></script>\n", encoding="utf-8")


# mkdocstrings-Direktiven (`::: modul` mit lokalem `options:` – show_source, force_inspection …) in Projekt-Markdown
# würden die feste Konfiguration umgehen. Markdown erkennt sie auch in Definitionslisten, Fußnoten und `<div markdown>`
# (mit Zensical nachgestellt), deshalb wird JEDES `:::` entschärft: ein Leerzeichen ohne Breite nach jedem Doppelpunkt,
# dem zwei weitere folgen. Die Anzeige bleibt gleich, auch in Codeblöcken.
_DREI_DOPPELPUNKTE = re.compile(r":(?=::)")


def _entschaerfen(text: str) -> tuple[str, int]:
    return _DREI_DOPPELPUNKTE.sub(":​", text), text.count(":::")


def _docs_aufbauen(arbeit: Path, titel: str, projekte: list[Projekt], ts_ausgaben: dict[str, Path],
                   redoc: Path | None) -> None:
    """Kopiert die Markdown-Seiten je Projekt, ergänzt die API-Seiten (Python, TS, OpenAPI) und schreibt die
    Übersicht. Erzeugtes TypeDoc-Markdown wird wie Projekt-Markdown entschärft: TSDoc-Kommentare können `:::`
    enthalten."""
    docs = arbeit / "docs"
    docs.mkdir()
    redoc_url = "assets/redoc/redoc.standalone.js"
    if redoc is not None:
        (docs / redoc_url).parent.mkdir(parents=True)
        shutil.copyfile(redoc, docs / redoc_url)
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
        if p.name in ts_ausgaben:
            ts_ziel = ordner / "api" / "ts"
            if ts_ziel.exists():
                raise portal.KonfigFehler(f"Projekt {p.name}: Ordner api/ts existiert schon im Projekt")
            aus = ts_ausgaben[p.name]
            for md in sorted(aus.rglob("*.md")):
                datei = ts_ziel / md.relative_to(aus)
                datei.parent.mkdir(parents=True, exist_ok=True)
                text, n = _entschaerfen(md.read_text(encoding="utf-8", errors="replace"))
                datei.write_text(text, encoding="utf-8")
                p.ts_seiten += 1
                p.entschaerft += n
        if p.openapi:
            _openapi_seiten(arbeit, p, ordner, redoc_url)
    zeilen = [f"# {titel}", ""] + [f"- {p.name} @ {p.sha[:12]}" for p in projekte]
    (docs / "index.md").write_text("\n".join(zeilen) + "\n", encoding="utf-8")


def _konfig_schreiben(arbeit: Path, titel: str, suchpfade: list[str]) -> None:
    """Schreibt die Generator-Konfiguration als JSON (gültiges YAML) mit fester, sicherer Erweiterungsliste."""
    config = {
        "site_name": titel,
        "docs_dir": "docs",
        "site_dir": "site",
        "use_directory_urls": True,  # die OpenAPI-Seiten adressieren Spec und Bündel relativ zu <seite>/index.html
        "theme": {"font": False},  # keine Schriften von fremden Servern (CSP, Datenschutz)
        "markdown_extensions": MARKDOWN_ERWEITERUNGEN,
        "plugins": [
            {"search": {}},
            {"mkdocstrings": {"handlers": {"python": {"paths": suchpfade, "options": {
                "show_source": False, "allow_inspection": False, "force_inspection": False,
                "show_submodules": True}}}}},
        ],
    }
    (arbeit / "mkdocs.yml").write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")


def _werkzeug_aufrufen(name: str, aufruf: list[str], cwd: Path, ausfuehrlich: bool) -> None:
    """Ruft Generator oder TypeDoc auf – ohne Shell, ohne GIT_*-Variablen, mit Zeitgrenze.

    Die Ausgabe kann Linkziele in gesperrte Ordner oder Quelltextzeilen nennen; sie erscheint daher nur mit
    --ausfuehrlich, sonst nur die Zahl der Warnungen."""
    umgebung = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    try:
        fertig = subprocess.run(aufruf, cwd=cwd, env=umgebung, capture_output=True, check=False,
                                timeout=GENERATOR_ZEIT)
    except subprocess.TimeoutExpired:
        raise GeneratorFehler(f"{name} nach {GENERATOR_ZEIT} s abgebrochen") from None
    except OSError as fehler:
        raise GeneratorFehler(f"{name} nicht startbar: {fehler.strerror or fehler}") from None
    ausgabe = re.sub(r"\x1b\[[0-9;]*m", "", (fertig.stdout + fertig.stderr).decode("utf-8", "replace"))
    warnungen = [z for z in ausgabe.splitlines() if z.lstrip("[ ").casefold().startswith("warning")]
    details = "".join(f"\n  {z}" for z in ausgabe.strip().splitlines()) if ausfuehrlich else ""
    if fertig.returncode != 0:
        raise GeneratorFehler(f"{name} endete mit Exit {fertig.returncode}, {len(warnungen)} Warnungen"
                              + (details or " (Ausgabe mit --ausfuehrlich)"))
    print(f"{name}: {len(warnungen)} Warnungen" + details)


def _generator_aufrufen(arbeit: Path, befehl: list[str], ausfuehrlich: bool) -> None:
    """Generator-Bau ohne --strict: Warnungen (z. B. Links in Vorlagen) sollen den Bau nicht verhindern; die
    Leck-Schranke ist pruefen."""
    _werkzeug_aufrufen("Generator", [*befehl, "build", "--config-file", str(arbeit / "mkdocs.yml")], arbeit,
                       ausfuehrlich)


# Ortsabhängiges Theme-Skript: `__md_scope=new URL("<basis>",location)…`; die Basis ist ".", "/" oder "../" je Ebene
_SKRIPT = re.compile(r"<script(?P<attr>[^>]*)>(?P<inhalt>.*?)</script\s*>", re.IGNORECASE | re.DOTALL)
_BASIS = re.compile(r'^(?P<vor>__md_scope=new URL\(")(?P<basis>[^"]*)(?P<nach>",location\).*)$', re.DOTALL)


def _inline_skripte(html: str) -> list[str]:
    """Inhalte ausführbarer Inline-Skripte (ohne src, ohne JSON-Typ)."""
    erg = []
    for m in _SKRIPT.finditer(html):
        attr = m["attr"].casefold()
        if re.search(r"\ssrc\s*=", attr):
            continue
        typ = re.search(r"\stype\s*=\s*[\"']?([^\"'\s>]+)", attr)
        if typ and typ[1] not in ("text/javascript", "module", "application/javascript"):
            continue
        erg.append(m["inhalt"])
    return erg


def _sha256(text: str) -> str:
    return "'sha256-" + base64.b64encode(hashlib.sha256(text.encode("utf-8")).digest()).decode() + "'"


def csp_berechnen(site: Path) -> tuple[str, int, int]:
    """CSP-Kopfzeile für die Site; dazu Zahl der Seiten und der Inline-Skripte, die die CSP blockiert.

    Zugelassen werden nur die Inline-Skripte der Startseite. Die erzeugt dieses Skript selbst aus Namen und SHA, ohne
    Projektinhalt; ihre Skripte stammen also vom Theme. Das ortsabhängige Skript wird für jede Basis bis CSP_TIEFE
    Ebenen zugelassen, damit die Kopfzeile von Bau zu Bau gleich bleibt, solange das Theme gleich bleibt. Inline-
    Skripte aus Projekt-Markdown (rohes HTML) stehen nie in der Liste: Der Browser blockiert sie."""
    start = site / "index.html"
    if not start.is_file():
        raise GeneratorFehler("CSP: Startseite index.html fehlt in der Site")
    erlaubt: set[str] = set()
    for inhalt in _inline_skripte(start.read_text(encoding="utf-8")):
        m = _BASIS.match(inhalt)
        if m:
            for basis in [".", "/", *("/".join([".."] * k) for k in range(1, CSP_TIEFE + 1))]:
                erlaubt.add(_sha256(m["vor"] + basis + m["nach"]))
        else:
            erlaubt.add(_sha256(inhalt))
    seiten = blockiert = 0
    for seite in site.rglob("*.html"):
        seiten += 1
        blockiert += sum(_sha256(i) not in erlaubt for i in _inline_skripte(seite.read_text(encoding="utf-8",
                                                                                              errors="replace")))
    hashes = "".join(" " + h for h in sorted(erlaubt))
    return CSP_FEST.format(hashes=hashes), seiten, blockiert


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


def _befehl(angabe: str, wofuer: str) -> list[str]:
    try:
        befehl = shlex.split(angabe)
    except ValueError as fehler:
        raise portal.KonfigFehler(f"{wofuer}-Angabe ungültig ({fehler})") from fehler
    if not befehl:
        raise portal.KonfigFehler(f"{wofuer}-Angabe ist leer")
    return befehl


def bauen(liste: Path, ziel: Path, generator: str, ausfuehrlich: bool = False, typedoc: str = TYPEDOC,
          redoc: Path | None = None, csp: Path | None = None) -> int:
    """Baut die Site aus der Projektliste; das Ziel entsteht nur bei sauberem Prüfergebnis.

    `redoc` ist das Redoc-Bündel (redoc.standalone.js), nötig, sobald ein Projekt `openapi` nennt. `csp` erhält die
    CSP-Kopfzeile der Site (für den vHost und die Prüfung im Einspielskript)."""
    titel, projekte = _projektliste_laden(liste)
    ziel = ziel.absolute()
    if ziel.exists() or ziel.is_symlink():
        raise portal.KonfigFehler(f"{ziel}: existiert schon")
    if not ziel.parent.is_dir():
        raise portal.KonfigFehler(f"{ziel.parent}: Elternordner fehlt")
    befehl = _befehl(generator, "Generator")
    ts_befehl = _befehl(typedoc, "TypeDoc") if any(p.typescript for p in projekte) else []
    if any(p.openapi for p in projekte):
        if redoc is None or not redoc.is_file():
            raise portal.KonfigFehler("OpenAPI braucht --redoc mit dem Pfad zu redoc.standalone.js")
    else:
        redoc = None
    if csp is not None and not csp.absolute().parent.is_dir():
        raise portal.KonfigFehler(f"{csp.absolute().parent}: Elternordner der CSP-Datei fehlt")
    arbeit = Path(tempfile.mkdtemp(prefix="doku-bau-"))
    try:
        export = arbeit / "export"
        export.mkdir()
        for p in projekte:
            p.sha = portal.export(p.repo, export / p.name)  # Ausgabe nennt nur Anzahlen, nie ausfuehrlich=True
        suchpfade = _module_bestimmen(arbeit, projekte)
        ts_ausgaben = {p.name: _typedoc_aufrufen(arbeit, p, ts_befehl, ausfuehrlich) for p in projekte
                       if p.typescript}
        _docs_aufbauen(arbeit, titel, projekte, ts_ausgaben, redoc)
        _konfig_schreiben(arbeit, titel, suchpfade)
        _generator_aufrufen(arbeit, befehl, ausfuehrlich)
        quellen = [portal.Quelle(p.repo, p.name, p.sha) for p in projekte]
        if portal.pruefen(arbeit / "site", quellen, [], ausfuehrlich, quellpfade=ausfuehrlich) != 0:
            return 1
        if csp is not None:
            kopf, seiten, blockiert = csp_berechnen(arbeit / "site")
            neu = csp.absolute().with_name(f".{csp.name}.neu")
            neu.write_text(kopf + "\n", encoding="utf-8")
            neu.replace(csp)
            print(f"CSP: {seiten} Seiten, {blockiert} Inline-Skripte aus Projektinhalt blockiert")
        _veroeffentlichen(arbeit / "site", ziel)
    finally:
        shutil.rmtree(arbeit, ignore_errors=True)
    for p in projekte:
        seiten = f"{p.seiten} Markdown-Seite" if p.seiten == 1 else f"{p.seiten} Markdown-Seiten"
        module = f"{len(p.module)} Modul" if len(p.module) == 1 else f"{len(p.module)} Module"
        hinweis = f", {p.entschaerft} mkdocstrings-Direktiven entschärft" if p.entschaerft else ""
        ts = f", {p.ts_seiten} TS-Seiten" if p.typescript else ""
        ts += f", {p.ts_tags} TypeDoc-Dateitags entschärft" if p.ts_tags else ""
        api = f", {len(p.openapi)} OpenAPI-Einträge" if p.openapi else ""
        print(f"{p.name} @ {p.sha[:12]}: {seiten}, {module}{ts}{api}{hinweis}")
    print(f"gebaut: {ziel}")
    return 0


def main(argv: list[str] | None = None) -> int:
    """Kommandozeile."""
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0], allow_abbrev=False)
    ap.add_argument("projektliste", type=Path)
    ap.add_argument("ziel", type=Path)
    ap.add_argument("--generator", default=GENERATOR, metavar="BEFEHL",
                    help="Befehlszeile des Generators (Vorgabe: %(default)s), zerlegt mit shlex.split")
    ap.add_argument("--typedoc", default=TYPEDOC, metavar="BEFEHL",
                    help="Befehlszeile von TypeDoc mit typedoc-plugin-markdown (Vorgabe: %(default)s)")
    ap.add_argument("--redoc", type=Path, metavar="DATEI", help="redoc.standalone.js, nötig für openapi-Einträge")
    ap.add_argument("--csp", type=Path, metavar="DATEI", help="schreibt die CSP-Kopfzeile der Site in DATEI")
    ap.add_argument("--ausfuehrlich", action="store_true",
                    help="Generator-Ausgabe und Quellpfade der Funde zeigen (nennt gesperrte Pfade – nicht für "
                         "Bau-Protokolle)")
    a = ap.parse_args(argv)
    # SIGTERM wie Strg-C behandeln, damit die finally-Blöcke Arbeitsordner und halbe Ziele wegräumen
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))
    try:
        return bauen(a.projektliste, a.ziel, a.generator, a.ausfuehrlich, a.typedoc, a.redoc, a.csp)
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
