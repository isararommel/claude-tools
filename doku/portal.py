#!/usr/bin/env python3
"""Code-Doku-Portal: gefilterter Export eines Projekts und Prüfung der fertigen Site (nur Standardbibliothek).

export <repo> <ziel>
    Schreibt den Dateibaum von HEAD nach <ziel>, ohne gesperrte Pfade, Forschungsdaten, Geheimnis-Dateien, getrackte
    Dateien, die .gitignore trifft, Symlinks und Submodule. Fehlt oder bricht die normen/projekt.toml, wird nichts
    geschrieben (Exit 2).

pruefen <site> (--repo <repo> | --projekt <unterordner> <repo> <sha>) … (--verboten <text>) …
    Sucht in der gebauten Site nach gesperrten Pfaden, Zeilen aus ausgeschlossenen Dateien, Schlüsselformen und
    Kanarien-Texten. Gibt nur Fundstellen aus, nie Inhalte. Exit 0 sauber, 1 Funde, 2 Konfigurationsfehler.
"""

from __future__ import annotations

import argparse
import codecs
import fnmatch
import gzip
import html
import os
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unicodedata
import zlib
from dataclasses import dataclass, field
from pathlib import Path

# Mindestliste, die jede Projektliste ergänzt (nie ersetzt); deckt die Vorgabe aus vorlage/normen/projekt.toml ab.
GRUND_GEHEIMNISSE = [
    ".env",
    "*.env",
    ".env.*",
    "*.secret",
    "*.key",
    "*.pem",
    "*.ppk",
    "*.p12",
    "*.pfx",
    "id_rsa*",
    "id_ed25519*",
    "id_ecdsa*",
    "secrets.env",
    ".netrc",
    ".npmrc",
    ".pypirc",
    ".git-credentials",
    "credentials*.json",
    "*.tfstate*",
]
MIN_ZEICHEN = 16  # kürzere Zeilen (nach Normalisierung) sind als Leck-Beleg zu unspezifisch
MIN_WERT = 8  # Werte aus Geheimnis-Dateien (nach `=`/`:`) ab dieser Länge
BINAER_ERLAUBT = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".woff", ".woff2", ".ttf", ".otf", ".eot"}
GLOB_ZEICHEN = set("*?[]")

_STRICH = "-" * 5
SCHLUESSELFORMEN = [  # zur Laufzeit zusammengesetzt, damit die Quelle selbst keinen Treffer enthält
    ("privater Schlüssel (PEM)", re.compile(_STRICH + r"BEGIN [A-Z0-9 ]*PRIVATE KEY" + _STRICH)),
    ("GitHub-Token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{40,})")),
    ("AWS-Schlüssel", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("Anthropic-Schlüssel", re.compile(r"\bsk-" + "ant-" + r"[A-Za-z0-9_-]{20,}")),
    ("Slack-Token", re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}")),
    ("OpenAI-Schlüssel", re.compile(r"\bsk-" + "proj-" + r"[A-Za-z0-9_-]{20,}")),
    ("Google-API-Schlüssel", re.compile(r"\bAI" + "za" + r"[0-9A-Za-z_-]{35}")),
    ("Stripe-Schlüssel", re.compile(r"\b[sr]k_" + "live_" + r"[0-9A-Za-z]{20,}")),
    ("GitLab-Token", re.compile(r"\bgl" + "pat-" + r"[0-9A-Za-z_-]{20,}")),
    ("JWT", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}")),
]
# [pfade]-Schlüssel, die nach Sperrliste aussehen, aber nicht so heißen (Tippfehler wären sonst still unwirksam)
SPERR_SCHLUESSEL = {"gesperrt", "forschungsdaten", "geheimnisse"}
SPERR_AEHNLICH = ("gesperr", "sperr", "forsch", "geheim", "secret")


class KonfigFehler(Exception):
    """Konfiguration oder Aufruf ungültig: nichts wird geschrieben (Exit 2)."""


@dataclass
class Filter:
    """Sperrlisten eines Projekts (vereinigt aus HEAD und Arbeitsbaum)."""

    gesperrt: list[str] = field(default_factory=list)
    forschung: list[str] = field(default_factory=list)
    geheimnisse: list[str] = field(default_factory=lambda: list(GRUND_GEHEIMNISSE))


@dataclass
class Eintrag:
    """Ein Pfad aus dem HEAD-Baum mit Blob-ID und ggf. Ausschlussgrund."""

    pfad: str
    blob: str
    grund: str | None  # None = wird exportiert


def _norm(text: str) -> str:
    return unicodedata.normalize("NFC", text).casefold()


def _git_lauf(repo: Path, *args: str, eingabe: bytes | None = None) -> subprocess.CompletedProcess:
    # Ohne GIT_DIR, GIT_INDEX_FILE, GIT_WORK_TREE … aus einem umgebenden Hook: sonst fremder Index oder fremdes Repo.
    umgebung = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    umgebung["GIT_TERMINAL_PROMPT"] = "0"
    for k in ("GIT_CONFIG_GLOBAL", "GIT_CONFIG_NOSYSTEM"):  # Entkopplung durch den Aufrufer (Tests) beibehalten
        if k in os.environ:
            umgebung[k] = os.environ[k]
    return subprocess.run(["git", "-C", str(repo), *args], input=eingabe, capture_output=True, env=umgebung, check=False)


def _git(repo: Path, *args: str, eingabe: bytes | None = None, ok: tuple[int, ...] = (0,)) -> bytes:
    r = _git_lauf(repo, *args, eingabe=eingabe)
    if r.returncode not in ok:
        raise KonfigFehler(f"git {args[0]} in {repo}: {r.stderr.decode(errors='replace').strip()}")
    return r.stdout


def _liste(pfade: dict, schluessel: str, pflicht: bool, quelle: str) -> list[str]:
    if schluessel not in pfade:
        if pflicht:
            raise KonfigFehler(f"{quelle}: [pfade].{schluessel} fehlt")
        return []
    werte = pfade[schluessel]
    if not isinstance(werte, list) or not all(isinstance(w, str) for w in werte):
        raise KonfigFehler(f"{quelle}: [pfade].{schluessel} muss eine Liste von Zeichenketten sein")
    return werte


def _sperreintrag(roh: str, quelle: str) -> str:
    e = roh.strip()
    while e.startswith("./"):
        e = e[2:]
    if not e or e in {".", "/"}:
        raise KonfigFehler(f"{quelle}: leerer Sperreintrag {roh!r}")
    if e.startswith(("/", "~")) or ".." in e.split("/"):
        raise KonfigFehler(f"{quelle}: Sperreintrag muss relativ und ohne '..' sein: {roh!r}")
    if GLOB_ZEICHEN & set(e):
        raise KonfigFehler(f"{quelle}: Sperreinträge sind Präfixe, keine Globs: {roh!r}")
    return _norm(e)


def _toml_lesen(text: str, quelle: str, f: Filter) -> None:
    try:
        daten = tomllib.loads(text)
    except tomllib.TOMLDecodeError as fehler:
        raise KonfigFehler(f"{quelle}: ungültiges TOML ({fehler})") from fehler
    pfade = daten.get("pfade")
    if not isinstance(pfade, dict):
        raise KonfigFehler(f"{quelle}: Abschnitt [pfade] fehlt")
    for schluessel in pfade:
        if schluessel not in SPERR_SCHLUESSEL and any(a in _norm(schluessel) for a in SPERR_AEHNLICH):
            raise KonfigFehler(f"{quelle}: unbekannter Schlüssel [pfade].{schluessel} – Tippfehler einer Sperrliste?")
    f.gesperrt += [_sperreintrag(e, quelle) for e in _liste(pfade, "gesperrt", True, quelle)]
    f.forschung += [_sperreintrag(e, quelle) for e in _liste(pfade, "forschungsdaten", False, quelle)]
    f.geheimnisse += [g.strip() for g in _liste(pfade, "geheimnisse", False, quelle) if g.strip()]


def filter_laden(repo: Path) -> Filter:
    """Liest normen/projekt.toml aus HEAD und Arbeitsbaum; vereinigt beide (strenger gewinnt)."""
    f = Filter()
    gefunden = False
    r = _git_lauf(repo, "show", "HEAD:normen/projekt.toml")
    if r.returncode == 0:
        try:
            text = r.stdout.decode("utf-8")
        except UnicodeDecodeError as fehler:
            raise KonfigFehler(f"HEAD:normen/projekt.toml: kein UTF-8 ({fehler.reason})") from fehler
        _toml_lesen(text, "HEAD:normen/projekt.toml", f)
        gefunden = True
    arbeitsbaum = repo / "normen" / "projekt.toml"
    if arbeitsbaum.exists():
        try:
            text = arbeitsbaum.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as fehler:
            raise KonfigFehler(f"{arbeitsbaum}: nicht lesbar ({fehler})") from fehler
        _toml_lesen(text, str(arbeitsbaum), f)
        gefunden = True
    if not gefunden:
        raise KonfigFehler(f"{repo}: normen/projekt.toml fehlt (weder in HEAD noch im Arbeitsbaum)")
    return f


def _passt_praefix(pfad: str, eintraege: list[str]) -> bool:
    p = _norm(pfad)
    return any(p.startswith(e) or p == e.rstrip("/") for e in eintraege)


def _ist_geheimnis(pfad: str, muster: list[str]) -> bool:
    p = _norm(pfad)
    teile = p.split("/")
    for m in (_norm(m) for m in muster):
        if m.endswith("/"):  # Ordnermuster wie `secrets/`: jedes Pfadsegment außer dem Dateinamen
            if any(fnmatch.fnmatchcase(t, m.rstrip("/")) for t in teile[:-1]):
                return True
        elif fnmatch.fnmatchcase(teile[-1], m) or fnmatch.fnmatchcase(p, m):
            return True
    return False


def repo_pruefen(repo: Path) -> tuple[Path, str]:
    """Liefert die Wurzel des Arbeitsbaums und die aufgelöste HEAD-SHA."""
    if not repo.is_dir():
        raise KonfigFehler(f"{repo}: kein Ordner")
    wurzel = Path(_git(repo, "rev-parse", "--show-toplevel").decode().strip())
    if wurzel.resolve() != repo.resolve():
        raise KonfigFehler(f"{repo}: nicht die Wurzel des Repositorys ({wurzel})")
    sha = _git(repo, "rev-parse", "--verify", "HEAD^{commit}").decode().strip()
    return wurzel, sha


def eintraege(repo: Path, sha: str, f: Filter) -> list[Eintrag]:
    """Alle Pfade des Commits mit Ausschlussgrund (gesperrt, forschung, sperrliste, symlink, submodul, geheimnis,
    ignoriert)."""
    baum = []
    for zeile in _git(repo, "ls-tree", "-r", "-z", "--full-tree", sha).decode("utf-8", "surrogateescape").split("\0"):
        if not zeile:
            continue
        kopf, pfad = zeile.split("\t", 1)
        modus, art, blob = kopf.split()
        if any(t in {"", ".", "..", ".git"} for t in pfad.split("/")):
            raise KonfigFehler(f"{repo}: unzulässiger Pfad im Baum: {pfad!r}")
        baum.append((pfad, modus, art, blob))
    # Ignorier-Status für die Pfade aus HEAD selbst (nicht aus dem Index): --no-index prüft auch getrackte Dateien.
    anfrage = b"".join(p.encode("utf-8", "surrogateescape") + b"\0" for p, *_ in baum)
    roh = _git(repo, "check-ignore", "--no-index", "-z", "--stdin", eingabe=anfrage, ok=(0, 1))
    ignoriert = {_norm(p) for p in roh.decode("utf-8", "surrogateescape").split("\0") if p}
    liste = []
    for pfad, modus, art, blob in baum:
        if _passt_praefix(pfad, f.gesperrt):
            grund = "gesperrt"
        elif _passt_praefix(pfad, f.forschung):
            grund = "forschung"
        elif _norm(pfad) == "normen/projekt.toml":
            grund = "sperrliste"  # nennt die Namen gesperrter Ordner
        elif modus == "120000":
            grund = "symlink"
        elif art == "commit":
            grund = "submodul"
        elif _ist_geheimnis(pfad, f.geheimnisse):
            grund = "geheimnis"
        elif _norm(pfad) in ignoriert:
            grund = "ignoriert"
        else:
            grund = None
        liste.append(Eintrag(pfad, blob, grund))
    return liste


def _blobs(repo: Path, ids: list[str]) -> dict[str, bytes]:
    """Liest Blobs als Strom über `git cat-file --batch`."""
    if not ids:
        return {}
    roh = _git(repo, "cat-file", "--batch", eingabe=("\n".join(ids) + "\n").encode())
    inhalt, pos = {}, 0
    for blob in ids:
        ende = roh.index(b"\n", pos)
        teile = roh[pos:ende].split()
        if len(teile) != 3 or teile[1] != b"blob":
            raise KonfigFehler(f"Blob {blob} nicht lesbar")
        groesse = int(teile[2])
        inhalt[blob] = roh[ende + 1 : ende + 1 + groesse]
        pos = ende + 1 + groesse + 1
    return inhalt


def _innerhalb_repo(ordner: Path) -> bool:
    r = _git_lauf(ordner, "rev-parse", "--is-inside-work-tree")
    return r.returncode == 0 and r.stdout.strip() == b"true"


def export(repo: Path, ziel: Path, ausfuehrlich: bool = False) -> str:
    """Gefilterter Export von HEAD nach `ziel` (atomar über einen Geschwister-Ordner); gibt die HEAD-SHA zurück."""
    repo, sha = repo_pruefen(repo)
    f = filter_laden(repo)
    ziel = ziel.absolute()
    if ziel.exists() or ziel.is_symlink():
        raise KonfigFehler(f"{ziel}: existiert schon")
    if not ziel.parent.is_dir():
        raise KonfigFehler(f"{ziel.parent}: Elternordner fehlt")
    if _innerhalb_repo(ziel.parent):
        raise KonfigFehler(f"{ziel}: liegt in einem git-Repository – Export nur in einen Wegwerf-Ordner")
    liste = eintraege(repo, sha, f)
    behalten = [e for e in liste if e.grund is None]
    inhalt = _blobs(repo, [e.blob for e in behalten])
    tmp = Path(tempfile.mkdtemp(prefix=f".{ziel.name}.tmp-", dir=ziel.parent))
    try:
        for e in behalten:
            datei = tmp / e.pfad
            datei.parent.mkdir(parents=True, exist_ok=True)
            datei.write_bytes(inhalt[e.blob])
        tmp.rename(ziel)
    except BaseException:  # normen-ausnahme: N08-KEINE-ALTLASTEN – räumt den halben Export weg und wirft weiter
        shutil.rmtree(tmp, ignore_errors=True)
        raise
    weg = [e for e in liste if e.grund]
    print(f"export {repo.name} @ {sha[:12]}: {len(behalten)} Dateien nach {ziel}, {len(weg)} weggelassen")
    gruende: dict[str, int] = {}
    for e in weg:
        if e.grund:  # weg enthält nur Einträge mit Grund (Filter oben); verengt den Typ für ty
            gruende[e.grund] = gruende.get(e.grund, 0) + 1
    print("  " + ", ".join(f"{g}: {n}" for g, n in sorted(gruende.items())))
    if ausfuehrlich:  # Pfade nennen die Namen gesperrter Ordner – nur auf Wunsch, nicht in Bau-Protokolle
        for e in weg:
            print(f"  weggelassen ({e.grund}): {e.pfad}")
    return sha


# --- Prüfung der fertigen Site -------------------------------------------------------------------------------------

_JSON_U = re.compile(r"\\u([0-9a-fA-F]{4})")
_TAG = re.compile(r"<[^>]*>")


def _json_frei(text: str) -> str:
    text = _JSON_U.sub(lambda m: chr(int(m.group(1), 16)), text)
    return text.replace("\\n", " ").replace('\\"', '"').replace("\\/", "/").replace("\\\\", "\\")


def kanon(text: str, tags: bool = True) -> str:
    """Normalisiert Text für den Vergleich: JSON-Escapes, (Tags,) Entities weg; nur Buchstaben/Ziffern, casefold."""
    text = _json_frei(text)
    if tags:
        text = _TAG.sub("", text)
    text = html.unescape(html.unescape(text))
    return "".join(z for z in _norm(text) if z.isalnum())


def site_varianten(text: str) -> set[str]:
    """Kanonische Formen einer Site-Datei: echte Tags zuerst entfernen (`&lt;…&gt;` bleibt Text), oder erst JSON
    dekodieren (Tags im Suchindex als \\u003c…), oder ohne Tag-Entfernung."""
    zuerst_tags = "".join(z for z in _norm(html.unescape(html.unescape(_json_frei(_TAG.sub("", text))))) if z.isalnum())
    return {zuerst_tags, kanon(text), kanon(text, tags=False)}


def quell_varianten(zeile: str) -> set[str]:
    """Kanonische Formen einer Quellzeile: mit und ohne Tag-Entfernung (Inline-HTML gegen `a < b > c`)."""
    return {kanon(zeile), kanon(zeile, tags=False)}


def _text(daten: bytes) -> str | None:
    try:
        return codecs.decode(daten, "utf-8")
    except UnicodeDecodeError:
        return None


@dataclass
class Verboten:
    """Kanonische Zeilen aus ausgeschlossenen Dateien, indiziert nach ihren ersten MIN_ZEICHEN Zeichen."""

    index: dict[str, list[tuple[str, str]]] = field(default_factory=dict)
    kurz: list[tuple[str, str]] = field(default_factory=list)  # kürzere Texte: einfache Teilstring-Suche
    nicht_pruefbar: list[str] = field(default_factory=list)

    def neu(self, kanonisch: str, quelle: str) -> None:
        self.index.setdefault(kanonisch[:MIN_ZEICHEN], []).append((kanonisch, quelle))

    def suche(self, text: str) -> list[str]:
        funde = []
        for i in range(len(text) - MIN_ZEICHEN + 1):
            kandidaten = self.index.get(text[i : i + MIN_ZEICHEN])
            if kandidaten:
                funde += [q for k, q in kandidaten if text.startswith(k, i)]
        return sorted(set(funde))


@dataclass
class Quelle:
    """Ein Repository für `pruefen`. `unterordner`: Site-Ordner des Projekts (seine Pfadregeln gelten nur dort);
    `sha`: HEAD-SHA aus dem Export – weicht HEAD ab, bricht die Prüfung ab."""

    pfad: Path
    unterordner: str | None = None
    sha: str | None = None


@dataclass
class _Sammlung:
    f: Filter
    erlaubt: set[str]
    zeilen: list[tuple[str, str]]  # (kanonisch, Quelle)
    werte: list[tuple[str, str]]  # kurze Werte aus Geheimnis-Dateien
    nicht_pruefbar: list[str]


def _sammeln(q: Quelle) -> _Sammlung:
    """Erlaubte Zeilen (exportierte Dateien) und Kandidaten (ausgeschlossene Dateien) eines Repositorys."""
    repo, sha = repo_pruefen(q.pfad)
    if q.sha is not None and q.sha != sha:
        raise KonfigFehler(f"{repo.name}: HEAD {sha[:12]} weicht vom Export {q.sha[:12]} ab – neu exportieren")
    f = filter_laden(repo)
    liste = [e for e in eintraege(repo, sha, f) if e.grund not in {"symlink", "submodul"}]
    inhalt = _blobs(repo, sorted({e.blob for e in liste}))
    s = _Sammlung(f, set(), [], [], [])
    for e in liste:
        if e.grund is None and (t := _text(inhalt[e.blob])) is not None:
            for z in t.splitlines():
                s.erlaubt |= quell_varianten(z)
    for e in liste:
        # Die Sperrliste selbst ist Konfiguration (Kommentare, Pfade wie in der Doku): nur weglassen, nicht abgleichen.
        if e.grund is None or e.grund == "sperrliste":
            continue
        t = _text(inhalt[e.blob])
        if t is None:
            s.nicht_pruefbar.append(f"{repo.name}:{e.pfad}")
            continue
        quelle = f"{repo.name}:{e.pfad} ({e.grund})"
        for zeile in t.splitlines():
            s.zeilen += [(k, quelle) for k in quell_varianten(zeile) if len(k) >= MIN_ZEICHEN]
            if e.grund == "geheimnis":  # Werte wie `PW=Xk9q2LmZ` sind kürzer als eine Zeilenmarke
                wert = kanon(re.split(r"[=:]", zeile, maxsplit=1)[-1], tags=False)
                # nur gemischte Werte: reine Wörter wie `production`/`localhost` (.env.example) wären Fehlalarme
                if len(wert) >= MIN_WERT and any(z.isdigit() for z in wert) and any(z.isalpha() for z in wert):
                    s.werte.append((wert, quelle))
    return s


def _unterordner(name: str) -> str:
    if not name or "/" in name or "\\" in name or name in {".", ".."} or name.startswith("."):
        raise KonfigFehler(f"Unterordner {name!r}: ein einzelner Ordnername nötig")
    return name


_OHNE_PFAD = re.compile(r":.* (\(\w+\))$")


def _pfad_fund(rel: str, eintraege_: list[str]) -> str | None:
    """Sperreintrag als zusammenhängende ganze Segmente irgendwo im Site-Pfad (die Site hat eigene Projektordner).
    Das letzte Segment passt auch ohne Endung (`notizen.md` → Seite `notizen/index.html`)."""
    teile = _norm(rel).split("/")
    for e in eintraege_:
        muster = e.rstrip("/").split("/")
        letztes = {muster[-1], muster[-1].rsplit(".", 1)[0]} - {""}
        for i in range(len(teile) - len(muster) + 1):
            stueck = teile[i : i + len(muster)]
            kandidat = {stueck[-1], stueck[-1].rsplit(".", 1)[0]}
            if stueck[:-1] == muster[:-1] and letztes & kandidat:
                return e
    return None


def _pfad_fund_verankert(rest: str, eintraege_: list[str]) -> str | None:
    """Sperreintrag am Anfang des Pfads im Projekt-Unterordner, wie der Export (Präfix); das letzte Segment passt
    auch ohne Endung als ganzes Segment (`notizen.md` → `notizen/index.html`, aber nicht `notizenbuch/`)."""
    rest = _norm(rest)
    for e in eintraege_:
        stamm = e.rstrip("/")
        kopf, _, letztes = stamm.rpartition("/")
        ohne = (kopf + "/" if kopf else "") + letztes.rsplit(".", 1)[0] if "." in letztes else stamm
        if rest.startswith(e) or any(rest == x or rest.startswith((x + "/", x + ".")) for x in {stamm, ohne} - {""}):
            return e
    return None


def pruefen(
    site: Path, quellen: list[Quelle], verboten_texte: list[str], ausfuehrlich: bool = False, quellpfade: bool = True
) -> int:
    """Prüft die gebaute Site; gibt nur Fundstellen aus (mit `quellpfade=False` ohne Sperreinträge und Pfade der
    Quelldateien, nur Repository und Grund – für Bau-Protokolle).

    Inhalte werden gegen alle Repositories zugleich geprüft (der Suchindex ist gemeinsam); Zeilen, die irgendein
    Repository exportiert, sind kein Fund. Pfadregeln eines Repositorys mit Unterordner gelten nur in diesem Ordner und
    sind am Anfang des Pfads verankert (wie der Export); Dateien außerhalb aller Projekt-Unterordner prüfen verankert
    gegen alle diese Regeln. Pfadregeln von `--repo` ohne Unterordner treffen ganze Segmente überall."""
    if not site.is_dir():
        raise KonfigFehler(f"{site}: kein Ordner")
    if not quellen:
        raise KonfigFehler("mindestens ein --repo oder --projekt nötig")
    namen = [_unterordner(q.unterordner) for q in quellen if q.unterordner is not None]
    if len(namen) != len(set(namen)):
        raise KonfigFehler("Unterordner doppelt vergeben")
    gesamt = Verboten()
    sammlungen = [(q, _sammeln(q)) for q in quellen]
    erlaubt = set().union(*(s.erlaubt for _, s in sammlungen))
    erlaubt_text = "\n".join(erlaubt)
    ueberall, je_ordner, geheim = [], {}, list(GRUND_GEHEIMNISSE)
    for q, s in sammlungen:
        regeln = s.f.gesperrt + s.f.forschung
        if q.unterordner is None:
            ueberall += regeln
        else:
            je_ordner[q.unterordner] = regeln
        geheim += s.f.geheimnisse
        for k, quelle in s.zeilen:
            if k not in erlaubt:
                gesamt.neu(k, quelle)
        gesamt.kurz += [(w, quelle) for w, quelle in s.werte if w not in erlaubt_text]
        gesamt.nicht_pruefbar += s.nicht_pruefbar
    alle_ordnerregeln = [r for regeln in je_ordner.values() for r in regeln]
    for i, t in enumerate(verboten_texte):
        k = kanon(t)
        if len(k) < 4:
            raise KonfigFehler(f"--verboten zu kurz: Text Nr. {i + 1}")
        if len(k) >= MIN_ZEICHEN:
            gesamt.neu(k, f"--verboten Nr. {i + 1}")
        else:
            gesamt.kurz.append((k, f"--verboten Nr. {i + 1}"))

    funde = []
    dateien = sorted(p for p in site.rglob("*") if p.is_file() or p.is_symlink())
    if not dateien:
        raise KonfigFehler(f"{site}: leer – nichts zu prüfen")
    for datei in dateien:
        rel = datei.relative_to(site).as_posix()
        if datei.is_symlink():
            funde.append(f"{rel}: Symlink in der Site")
            continue
        erster, _, rest = rel.partition("/")
        if erster in je_ordner and rest:
            e = _pfad_fund(rel, ueberall) or _pfad_fund_verankert(rest, je_ordner[erster])
        else:
            e = _pfad_fund(rel, ueberall) or _pfad_fund_verankert(rel, alle_ordnerregeln)
        if e is not None:
            funde.append(f"{rel}: Pfad trifft Sperreintrag {e}" if quellpfade else f"{rel}: Pfad trifft Sperreintrag")
        if _ist_geheimnis(rel, geheim):
            funde.append(f"{rel}: Dateiname trifft Geheimnis-Muster")
        daten = datei.read_bytes()
        if rel.endswith(".gz"):
            try:
                daten = gzip.decompress(daten)
            except (OSError, EOFError, zlib.error):
                funde.append(f"{rel}: .gz nicht lesbar")
                continue
        elif datei.name == "objects.inv":  # Sphinx-Inventar (mkdocstrings): vier Kopfzeilen, dann zlib
            kopf = daten.split(b"\n", 4)
            try:
                daten = b"\n".join(kopf[:4]) + b"\n" + zlib.decompress(kopf[4])
            except (IndexError, zlib.error):
                funde.append(f"{rel}: objects.inv nicht lesbar")
                continue
        text = _text(daten)
        if text is None:
            if datei.suffix.casefold() not in BINAER_ERLAUBT:
                funde.append(f"{rel}: nicht als UTF-8 lesbar und kein Bild/Font – inhaltlich nicht prüfbar")
            continue
        funde += [f"{rel}: {name}" for name, muster in SCHLUESSELFORMEN if muster.search(text)]
        varianten = site_varianten(text)
        zeilen = set().union(*(gesamt.suche(k) for k in varianten))
        kurz = {q for kt, q in gesamt.kurz if any(kt in k for k in varianten)}
        if not quellpfade:  # `repo:pfad (grund)` → `repo (grund)`
            zeilen, kurz = ({_OHNE_PFAD.sub(r" \1", q) for q in m} for m in (zeilen, kurz))
        funde += [f"{rel}: enthält Zeile aus {q}" for q in sorted(zeilen)]
        funde += [f"{rel}: enthält Text aus {q}" for q in sorted(kurz)]
    if gesamt.nicht_pruefbar:
        print(f"Hinweis: {len(gesamt.nicht_pruefbar)} ausgeschlossene Dateien sind binär und nur über den Pfad geprüft")
        if ausfuehrlich:
            for q in gesamt.nicht_pruefbar:
                print(f"  binär: {q}")
    for fund in funde:
        print(f"FUND {fund}")
    print(f"pruefen {site}: {len(funde)} Funde")
    return 1 if funde else 0


def main(argv: list[str] | None = None) -> int:
    """Kommandozeile."""
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="befehl", required=True)
    ex = sub.add_parser("export", help="gefilterter Export von HEAD")
    ex.add_argument("repo", type=Path)
    ex.add_argument("ziel", type=Path)
    pr = sub.add_parser("pruefen", help="gebaute Site auf Lecks prüfen")
    pr.add_argument("site", type=Path)
    pr.add_argument(
        "--repo", type=Path, action="append", default=[], help="Repository; seine Pfadregeln gelten für die ganze Site"
    )
    pr.add_argument(
        "--projekt",
        nargs=3,
        action="append",
        default=[],
        metavar=("UNTERORDNER", "REPO", "SHA"),
        help="Repository mit eigenem Site-Unterordner und der HEAD-SHA aus dem Export",
    )
    pr.add_argument("--verboten", action="append", default=[])
    for p in (ex, pr):
        p.add_argument(
            "--ausfuehrlich", action="store_true", help="ausgeschlossene Pfade einzeln nennen (nennt Namen gesperrter Ordner)"
        )
    a = ap.parse_args(argv)
    try:
        if a.befehl == "export":
            export(a.repo, a.ziel, a.ausfuehrlich)
            return 0
        quellen = [Quelle(r) for r in a.repo] + [Quelle(Path(r), u, s) for u, r, s in a.projekt]
        return pruefen(a.site, quellen, a.verboten, a.ausfuehrlich)
    except KonfigFehler as fehler:
        print(f"Fehler: {fehler}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
