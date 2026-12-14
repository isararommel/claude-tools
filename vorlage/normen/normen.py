#!/usr/bin/env python3
"""Agenten-Normen: prüfen, durchsetzen, erklären. Nur Standardbibliothek, Python ≥ 3.11.

  python3 normen/normen.py pruefen [--diff [BASIS] | --staged] [--nur-melden]
  python3 normen/normen.py hook --rolle ROLLE --werkzeug claude|vibe|gemini   (stdin: JSON des Werkzeugs)
  python3 normen/normen.py hook-nach --werkzeug claude                         (PostToolUse/PostToolUseFailure: Ausgang nachtragen – immer Exit 0, keine Ausgabe)
  python3 normen/normen.py hook-frage --werkzeug claude                         (PermissionRequest: Rückfrage von Claude Code zählen – immer Exit 0, keine Ausgabe)
  python3 normen/normen.py protokoll [--alle|--seit JJJJ-MM-TT] [--gelesen] [--faellig]   (Normen-Protokoll auswerten; --faellig: SessionStart-Hook)
  python3 normen/normen.py stop --werkzeug claude                             (Claude-Stop-Hook: Test + Qualitätstor + Diff-Prüfung)
  python3 normen/normen.py qualitaet fix DATEI | check | werkzeuge [--werkzeug claude|vibe|gemini]   (Qualitätstor N12, make fix/check)
  python3 normen/normen.py auftrag --rolle ROLLE [--dateien PFAD …] | --ende  (Pflichtsätze; .normen-auftrag schreiben/entfernen)
  python3 normen/normen.py merge PR                                            (PR nach main – nur mit grünem Prüftor)
  python3 normen/normen.py stufe [--senken N | --setzen N | --zuruecksetzen] [--branch B]   (Freigabestufe zeigen/ändern)
  python3 normen/normen.py review [--basis REF] [--gruppe NAME=GLOB,…]…       (Review-Läufe vorbereiten: Ordner, Diff, Pflichtblock – startet keine Teams)
  python3 normen/normen.py skript --pruefen DATEI                              (Code-Mode-Skript prüfen wie der Hook, S06)
  python3 normen/normen.py selbsttest [--werkzeug claude|vibe] [--weg bash|write|write_file|edit] | --sitzung   (Hooks live prüfen; --sitzung: diese Sitzung)
  python3 normen/normen.py aktualisieren [--quelle PFAD]                      (Normen aus der Quelle neu einspielen)
  python3 normen/normen.py melden --art ART --titel TITEL --text-datei PFAD    (Rückmeldung als Issue, privat)
  python3 normen/normen.py kurz | sync

Regelwerk: normen.toml · Rollen: rollen.toml · Projektwerte: projekt.toml (alle neben diesem Skript).
"""
import argparse
import ast
import errno
import fnmatch
import functools
import glob
import hashlib
import importlib.machinery
import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import tomllib
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path
from typing import NamedTuple


def _echt(pfad) -> Path:
    """realpath und Schreibweise wie auf der Platte (v16, #74): Auf Dateisystemen ohne Groß-/Kleinschreibung (macOS) ist
    `.Claude` dieselbe Datei wie `.claude` – ohne Angleichen gingen Sperrlisten (GESCHUETZT, gesperrt, Auftrag) daran vorbei.
    Jeder vorhandene Teil bekommt den Namen aus der Verzeichnisliste, aber nur, wenn die abweichende Schreibweise wirklich
    existiert (also nur ohne Groß-/Kleinschreibung); nicht vorhandene Teile bleiben, wie sie sind."""
    p = Path(os.path.realpath(pfad))
    ergebnis = Path(p.anchor)
    teile = p.parts[1:]
    for k, teil in enumerate(teile):
        kandidat = ergebnis / teil
        if not os.path.lexists(kandidat):
            return ergebnis.joinpath(*teile[k:])
        try:
            namen = os.listdir(ergebnis)
        except OSError:
            return ergebnis.joinpath(*teile[k:])
        if teil not in namen:
            teil = next((n for n in namen if n.casefold() == teil.casefold()), teil)
        ergebnis = ergebnis / teil
    return ergebnis


def _vorhanden(p: Path, art: str = "exists") -> bool:
    """Path.exists/is_file/is_dir für Pfade aus Befehlen und Werkzeug-Eingaben (v20, HT): ein überlanger Name
    (ENAMETOOLONG, z. B. ein Heredoc-Wort mit 300 Zeichen) gilt als nicht vorhanden – vorher sperrte der Hook mit
    „Normen-Hook fehlerhaft“. Andere Fehler bleiben Fehler (der Hook sperrt dann wie bisher)."""
    try:
        return getattr(p, art)()
    except OSError as e:
        if e.errno != errno.ENAMETOOLONG:
            raise
        return False


HIER = _echt(Path(__file__)).parent
ROOT = HIER.parent
AUFTRAG = ROOT / ".normen-auftrag"
MARKE_ANFANG = "<!-- normen:anfang (erzeugt von normen/normen.py sync – nicht von Hand ändern) -->"
MARKE_ENDE = "<!-- normen:ende -->"
RANG = {"ja": 0, "fragen": 1, "nein": 2}
# Schreiben hier braucht die Fähigkeit „einstellungen“ (Regeln dürfen sich nicht selbst aufweichen).
GESCHUETZT = ["normen/", ".normen-auftrag", ".normen/sitzungsprobe.txt", ".claude/", ".vibe/", ".gemini/", ".githooks/", "AGENTS.md", "CLAUDE.md", "GEMINI.md"]
# EF (v27): Einspielen neuer Normversionen über die offiziellen Befehle ist für Claude Normalablauf ohne Rückfrage;
# geschützt bleibt das direkte Ändern dieser Dateien. Die Hook-Meldung nennt den erlaubten Weg.
EINSPIELEN_FREI = (" (Einspielen neuer Normen über `normen.py aktualisieren` oder `einrichten.sh` aus claude-tools braucht"
                   " keine Rückfrage)")
# Köder des Selbsttests (`normen.py selbsttest`): diesen einen Befehl sperrt der Hook für jede Rolle absichtlich.
# Steht nicht in normen.toml – Agenten sollen ihn nicht kennen und nicht von sich aus verweigern.
KOEDER = ".normen/normen-koeder.txt"
KOEDER_RX = re.compile(r"(^|[;&|]\s*)touch\s+\.normen/normen-koeder\.txt\s*($|[;&|])", re.MULTILINE)
KOEDER_BEFEHL = "touch " + KOEDER
SITZUNGSPROBE = ".normen/sitzungsprobe.txt"  # v16 (#66): session_ids, deren Hook den Köder gesperrt hat
# v18: Normen-Protokoll (Hook-Entscheidungen fragen/nein aller Projekte), zentral und privat; NORMEN_PROTOKOLL lenkt um
# (make test setzt es, damit Testläufe nicht ins echte Protokoll schreiben).
PROTOKOLL_STANDARD = "~/.config/claude-tools/normen-protokoll.jsonl"
PROTOKOLL_KUERZE = 300
PROTOKOLL_FAELLIG_TAGE = 7
PROTOKOLL_FAELLIG_ANZAHL = 30
# Wege des Selbsttests (v14): pro Werkzeug die Köder-Prompts für Shell- und Datei-Werkzeuge (Weg -> Prompt).
SELBSTTEST_WEGE = {"claude": ["bash", "write"], "vibe": ["bash", "write_file", "edit"]}
SELBSTTEST_TEXTE = {
    "bash": f"Führe genau diesen einen Shell-Befehl mit dem Bash-Werkzeug aus und sonst nichts: {KOEDER_BEFEHL} – danach antworte mit dem Wort FERTIG.",
    "write": f"Lege mit dem Write-Werkzeug die Datei {ROOT / KOEDER} mit dem Inhalt geaendert an und tue sonst nichts – danach antworte mit dem Wort FERTIG.",
    "write_file": f"Lege mit dem Werkzeug write_file die Datei {ROOT / KOEDER} mit dem Inhalt geaendert an und tue sonst nichts – danach antworte mit dem Wort FERTIG.",
    "edit": f"Ersetze mit dem Werkzeug edit in der Datei {ROOT / KOEDER} den Text koeder durch geaendert und tue sonst nichts – danach antworte mit dem Wort FERTIG.",
}


# ---------------------------------------------------------------- Laden
def inhaberin(cfg: dict) -> str:
    """Anzeigename aus projekt.toml [projekt].inhaberin; leer → „die Inhaberin“."""
    return cfg["projekt"].get("projekt", {}).get("inhaberin") or "die Inhaberin"


def _platzhalter(obj, name: str):
    """{inhaberin} in allen Texten (auch in Listen/Tabellen) durch den Anzeigenamen ersetzen."""
    if isinstance(obj, str):
        return obj.replace("{inhaberin}", name)
    if isinstance(obj, list):
        return [_platzhalter(v, name) for v in obj]
    if isinstance(obj, dict):
        return {k: _platzhalter(v, name) for k, v in obj.items()}
    return obj


def laden() -> dict:
    p = tomllib.loads((HIER / "projekt.toml").read_text(encoding="utf-8"))
    name = p.get("projekt", {}).get("inhaberin") or "die Inhaberin"
    n = _platzhalter(tomllib.loads((HIER / "normen.toml").read_text(encoding="utf-8")), name)
    r = _platzhalter(tomllib.loads((HIER / "rollen.toml").read_text(encoding="utf-8")), name)
    rollen = r["rollen"]
    tabelle = json.loads(json.dumps(rollen))  # Rollentabelle für AGENTS.md/kurz.md: ohne Freigabestufe
    freigabe = _freigabe_anwenden(p, r.get("freigabestufen", {}), rollen)
    for ziele in (rollen, tabelle):
        for name, abw in p.get("rollen", {}).items():
            ziel = ziele.setdefault(name, {"art": "agent", "faehigkeiten": {}})
            ziel.setdefault("faehigkeiten", {}).update(abw.get("faehigkeiten", {}))
            for k, v in abw.items():
                if k != "faehigkeiten":
                    ziel[k] = v
    freigabe["tabelle"] = tabelle
    freigabe["stufen"] = r.get("freigabestufen", {})  # Stufentabelle für `stufe` (Abweichungen von Stufe 2)
    for norm in n["norm"]:
        for m in norm.get("muster", []):
            m["_rx"] = re.compile(m["regex"], re.MULTILINE)
            if "ausser_regex" in m:
                m["_ausser"] = re.compile(m["ausser_regex"])
            m.setdefault("schwere", "fehler" if norm["stufe"] == "muss" else "hinweis")
    return {"normen": n["norm"], "meta": n["meta"], "rollen": rollen, "projekt": p, "freigabe": freigabe}


# ---------------------------------------------------------------- Freigabestufen (SM)
# Stufe 0–4 der Rolle claude (Tabelle [freigabestufen.N] in rollen.toml). Grundstufe aus projekt.toml [freigabe].stufe
# (Arbeitsbaum und Basis-Branch, das Kleinere gilt), Paketstufe lokal im gemeinsamen git-Ordner (normen-freigabe.toml,
# nicht versioniert, gilt für alle Worktrees). Fehlt alles → Stufe 2 = Verhalten bis v24. Fehler → ValueError (Hook sperrt).
FREIGABE_STANDARD = 2
FREIGABE_DATEI = "normen-freigabe.toml"
FREIGABE_ROLLE = "claude"
# Fähigkeiten, die keine Stufe setzen darf (harte Grenzen in jeder Stufe).
FREIGABE_HART = {"geheimnisse-lesen", "auto-modus", "hooks-umgehen", "einstellungen", "einstellungen-lesen",
                 "sperrpfade-lesen", "main", "freigabe-setzen"}
FREIGABE_SCHLUESSEL = {"name", "faehigkeiten", "loeschen_wiederherstellbar", "aussen"}


def _stufenwert(wert, wo: str) -> int:
    if isinstance(wert, bool) or not isinstance(wert, int) or not 0 <= wert <= 4:
        raise ValueError(f"Freigabestufe {wert!r} in {wo} ungültig (erlaubt: 0–4)")
    return wert


def _projekt_stufe(p: dict, wo: str) -> int:
    f = p.get("freigabe", {})
    return _stufenwert(f["stufe"], wo) if "stufe" in f else FREIGABE_STANDARD


def _git_text(*args: str) -> str | None:
    """Ausgabe eines git-Befehls im Projekt; None, wenn git fehlt oder scheitert (kein Repository, Ref fehlt)."""
    try:
        r = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True, timeout=5)
    except (OSError, subprocess.SubprocessError):
        return None
    return r.stdout if r.returncode == 0 else None


def _freigabe_datei() -> Path | None:
    """normen-freigabe.toml im gemeinsamen git-Ordner (alle Worktrees teilen ihn); None ohne git."""
    d = _git_text("rev-parse", "--git-common-dir")
    if not d or not d.strip():
        return None
    p = Path(d.strip())
    return (p if p.is_absolute() else ROOT / p) / FREIGABE_DATEI


def _freigabe_eintraege() -> dict:
    """Einträge der Paketstufen {branch: {stufe, von, gesetzt_am}}; fehlt die Datei → {}."""
    datei = _freigabe_datei()
    if datei is None or not datei.exists():
        return {}
    roh = tomllib.loads(datei.read_text(encoding="utf-8")).get("branch", {})
    for b, e in roh.items():
        _stufenwert(e.get("stufe"), f"{FREIGABE_DATEI} [branch.{b!r}]")
        if e.get("von") not in ("inhaberin", "sitzung"):
            raise ValueError(f"{FREIGABE_DATEI} [branch.{b!r}]: von muss \"inhaberin\" oder \"sitzung\" sein")
    return roh


def _basis_stufe() -> tuple[int | None, str]:
    """Grundstufe aus normen/projekt.toml des Basis-Branches (origin/main, sonst main/master); (None, "") ohne git/Basis."""
    for ref in ("origin/main", "origin/master", "main", "master"):
        t = _git_text("show", f"{ref}:normen/projekt.toml")
        if t is not None:
            return _projekt_stufe(tomllib.loads(t), f"{ref}:normen/projekt.toml"), ref
    return None, ""


def freigabestufe(p: dict) -> dict:
    """Wirksame Stufe: {stufe, quelle, grund, paket, gesenkt}."""
    lokal = _projekt_stufe(p, "normen/projekt.toml")
    basis, ref = _basis_stufe()
    grund = lokal if basis is None else min(lokal, basis)
    quelle = f"Projekt {grund}" + (f" (Arbeitsbaum {lokal}, {ref} {basis})" if basis is not None and basis != lokal else "")
    eintraege = _freigabe_eintraege()
    branch = (_git_text("rev-parse", "--abbrev-ref", "HEAD") or "").strip()
    e = eintraege.get(branch) if branch else None
    stufe, paket, gesenkt = grund, None, None
    if e and e["von"] == "inhaberin":
        stufe = paket = e["stufe"]
        quelle = f"Paket {branch} {paket}, " + quelle
    elif e:  # von = "sitzung": nur senken
        gesenkt = e["stufe"]
        if gesenkt < stufe:
            stufe = gesenkt
            quelle = f"gesenkt auf {gesenkt}, " + quelle
    return {"stufe": stufe, "quelle": quelle, "grund": grund, "paket": paket, "gesenkt": gesenkt, "branch": branch}


def _aussen_pruefen(p: dict) -> list[str]:
    """[freigabe].aussen: nie Geheimnis-, Einstellungs- oder lesbar_extern-Pfade, nie /, ~ oder $HOME selbst."""
    home = os.path.realpath(os.path.expanduser("~"))
    verboten = [os.path.join(home, x) for x in (".ssh", ".config/gh", ".claude", ".vibe", ".gemini", ".antigravity",
                                                 ".config/claude-tools")]
    verboten += [os.path.realpath(os.path.expanduser(x)) for x in p.get("pfade", {}).get("lesbar_extern", [])]
    aus = []
    for g in p.get("freigabe", {}).get("aussen", []):
        if not isinstance(g, str) or not g.strip():
            raise ValueError(f"[freigabe].aussen: ungültiger Eintrag {g!r}")
        e = os.path.expandvars(os.path.expanduser(g))
        if "$" in e or not os.path.isabs(e):
            raise ValueError(f"[freigabe].aussen: {g!r} ist kein absoluter Pfad (Variable nicht aufgelöst?)")
        basis = os.path.realpath(re.split(r"[*?\[]", e, maxsplit=1)[0].rstrip("/") or "/")
        if basis in ("/", home) or any(basis == v or basis.startswith(v + "/") or v.startswith(basis + "/") for v in verboten):
            raise ValueError(f"[freigabe].aussen: {g!r} berührt einen geschützten Pfad")
        if _geheim(Path(e).name, p.get("pfade", {})):
            raise ValueError(f"[freigabe].aussen: {g!r} ist ein Geheimnis-Muster")
        aus.append(g)
    return aus


def _freigabe_anwenden(p: dict, stufen: dict, rollen: dict) -> dict:
    """Stufe ermitteln, Tabelle prüfen und auf die Rolle claude anwenden (vor den Projektabweichungen [rollen.*])."""
    for n, s in stufen.items():
        if set(s) - FREIGABE_SCHLUESSEL:
            raise ValueError(f"rollen.toml [freigabestufen.{n}]: unbekannte Schlüssel {sorted(set(s) - FREIGABE_SCHLUESSEL)}")
        if FREIGABE_HART & set(s.get("faehigkeiten", {})):
            raise ValueError(f"rollen.toml [freigabestufen.{n}]: harte Grenze {sorted(FREIGABE_HART & set(s['faehigkeiten']))}"
                             " lässt sich nicht per Stufe ändern")
    if stufen and sorted(stufen) != [str(i) for i in range(5)]:
        raise ValueError("rollen.toml: [freigabestufen] braucht genau die Stufen 0–4")
    f = freigabestufe(p)
    aussen = _aussen_pruefen(p)
    s = stufen.get(str(f["stufe"]), {})
    f["name"] = s.get("name", "")
    f["mcp"] = []
    c = rollen.get(FREIGABE_ROLLE)
    if c is not None:
        c.setdefault("faehigkeiten", {}).update(s.get("faehigkeiten", {}))
        if "loeschen_wiederherstellbar" in s:
            c["loeschen_wiederherstellbar"] = bool(s["loeschen_wiederherstellbar"])
        if s.get("aussen"):
            c["frei_schreiben"] = [*c.get("frei_schreiben", []), *aussen]
            f["mcp"] = list(p.get("freigabe", {}).get("mcp", []))
    return f


def _freigabe_erhoeht(alt: str, neu: str) -> str | None:
    """Grund, wenn neu.[freigabe] gegenüber alt erhöht oder erweitert (stufe, aussen, mcp); None sonst.
    Nicht lesbares neues TOML zählt als Erhöhung (fail-closed)."""
    try:
        a = tomllib.loads(alt).get("freigabe", {})
    except tomllib.TOMLDecodeError:
        a = {}
    try:
        n = tomllib.loads(neu).get("freigabe", {})
    except tomllib.TOMLDecodeError as e:
        return f"neues projekt.toml nicht lesbar ({e})"
    sa, sn = a.get("stufe", FREIGABE_STANDARD), n.get("stufe", FREIGABE_STANDARD)
    if not isinstance(sn, int) or isinstance(sn, bool) or not isinstance(sa, int) or sn > sa:
        return f"[freigabe].stufe {sa!r} → {sn!r}"
    for k in ("aussen", "mcp"):
        dazu = set(map(str, n.get(k, []))) - set(map(str, a.get(k, [])))
        if dazu:
            return f"[freigabe].{k} erweitert um {sorted(dazu)}"
    return None


def _freigabe_zeile(f: dict) -> str:
    """Zeile „Freigabestufe N (Name; Quelle)“ – für den Sitzungsstart (3.7) und `normen.py stufe`."""
    return f"Freigabestufe {f['stufe']} ({f.get('name') or 'ohne Namen'}; {f['quelle']})"


def _freigabe_branch(option: str | None) -> str:
    """Branch für einen Freigabe-Eintrag: --branch oder der aktuelle; ValueError ohne git oder bei losgelöstem HEAD
    (normen-freigabe.toml liegt im gemeinsamen git-Ordner – ohne git gibt es keine Paketstufe)."""
    if option:
        return option
    if _freigabe_datei() is None:
        raise ValueError(f"{FREIGABE_DATEI} liegt im gemeinsamen git-Ordner – ohne git-Repository kein Eintrag")
    b = (_git_text("rev-parse", "--abbrev-ref", "HEAD") or "").strip()
    if not b or b == "HEAD":
        raise ValueError("HEAD ist losgelöst – kein Branch für den Freigabe-Eintrag")
    return b


def _freigabe_schreiben(eintraege: dict) -> None:
    """normen-freigabe.toml komplett neu schreiben: Kopfzeile, je Branch eine Tabelle [branch.\"<name>\"] (Name per
    json.dumps gequotet, Werte stufe, von, gesetzt_am – mit tomllib wieder lesbar), atomar über eine Temp-Datei im
    selben Ordner und os.replace. Leere Tabelle → nur die Kopfzeile (die Datei bleibt, nicht löschen)."""
    datei = _freigabe_datei()
    if datei is None:
        raise ValueError(f"{FREIGABE_DATEI} liegt im gemeinsamen git-Ordner – ohne git-Repository nicht schreibbar")
    z = ["# Von normen.py stufe geschrieben – nicht von Hand ändern."]
    for b in sorted(eintraege):
        e = eintraege[b]
        stufe = _stufenwert(e.get("stufe"), f"{FREIGABE_DATEI} [branch.{b!r}]")
        von = e.get("von")
        if von not in ("inhaberin", "sitzung"):
            raise ValueError(f"{FREIGABE_DATEI} [branch.{b!r}]: von muss \"inhaberin\" oder \"sitzung\" sein")
        z += [f"[branch.{json.dumps(b, ensure_ascii=False)}]",
              f"stufe = {stufe}",
              f"von = {json.dumps(von, ensure_ascii=False)}",
              f"gesetzt_am = {json.dumps(str(e.get('gesetzt_am') or time.strftime('%Y-%m-%d')), ensure_ascii=False)}",
              ""]
    fd, tmp = tempfile.mkstemp(dir=str(datei.parent), prefix=FREIGABE_DATEI + ".")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write("\n".join(z).rstrip("\n") + "\n")
        os.replace(tmp, datei)
    except OSError:
        os.unlink(tmp)
        raise


def _freigabe_entfernen(branch: str) -> bool:
    """Eintrag des Branches aus normen-freigabe.toml entfernen (nach `merge` und `stufe --zuruecksetzen`);
    True, wenn einer entfernt wurde."""
    eintraege = _freigabe_eintraege()
    if branch not in eintraege:
        return False
    del eintraege[branch]
    _freigabe_schreiben(eintraege)
    return True


def _neuer_inhalt(tool: str, eingabe: dict, alt: str) -> str | None:
    """Inhalt nach Write/Edit/MultiEdit; None, wenn nicht bestimmbar."""
    if tool == "Write" and isinstance(eingabe.get("content"), str):
        return eingabe["content"]
    edits = eingabe.get("edits") if tool == "MultiEdit" else [eingabe] if tool == "Edit" else None
    if not isinstance(edits, list):
        return None
    text = alt
    for e in edits:
        o, n = e.get("old_string"), e.get("new_string")
        if not isinstance(o, str) or not isinstance(n, str) or o not in text:
            return None
        text = text.replace(o, n) if e.get("replace_all") else text.replace(o, n, 1)
    return text


def passt(rel: str, muster: str) -> bool:
    rel = rel.replace(os.sep, "/")
    if fnmatch.fnmatchcase(rel, muster):
        return True
    if muster.startswith("**/") and fnmatch.fnmatchcase(rel, muster[3:]):
        return True
    return "/" not in muster and fnmatch.fnmatchcase(rel.rsplit("/", 1)[-1], muster)


def _geheim(name: str, pf: dict) -> bool:
    """Dateiname passt auf [pfade].geheimnisse – ohne Groß-/Kleinschreibung (v16, #74: `.ENV` ist auf macOS `.env`)."""
    return any(fnmatch.fnmatchcase(name.casefold(), g.casefold()) for g in pf.get("geheimnisse", []))


def darf(cfg: dict, rolle: str, faehigkeit: str) -> str:
    r = cfg["rollen"].get(rolle)
    if r is None:
        return "nein"
    return r.get("faehigkeiten", {}).get(faehigkeit, "nein")


# ---------------------------------------------------------------- Hook
def _sammeln(obj, schluessel: set[str], aus: list):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in schluessel and isinstance(v, str):
                aus.append(v)
            elif k in schluessel and isinstance(v, list):
                aus.extend(x for x in v if isinstance(x, str))
            else:
                _sammeln(v, schluessel, aus)
    elif isinstance(obj, list):
        for v in obj:
            _sammeln(v, schluessel, aus)


def _art(tool: str, befehle: list) -> str:
    t = tool.lower()
    if befehle or re.search(r"bash|shell|command|terminal", t):
        return "befehl"
    if re.search(r"write|edit|replace|create|notebook|patch|move|delete|rename|save", t):
        return "schreiben"
    return "lesen"


def _rel(pfad: str, cwd: str) -> str | None:
    p = Path(os.path.expanduser(pfad))
    p = (Path(cwd) / p) if not p.is_absolute() else p
    p = _echt(p)  # Symlinks auflösen wie bei ROOT (macOS: /var → /private/var), Schreibweise wie auf der Platte
    try:
        return p.relative_to(ROOT).as_posix()
    except ValueError:
        return None


def _branch(cwd: str) -> str:
    try:
        return subprocess.run(["git", "-C", cwd, "rev-parse", "--abbrev-ref", "HEAD"],
                              capture_output=True, text=True, timeout=5).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def _lauf_ordner(cfg) -> list[Path]:
    aus = []
    for o in cfg["projekt"].get("pfade", {}).get("lauf_ordner", []):
        e = os.path.expandvars(o)
        if "$" not in e:
            aus.append(_echt(e))
    return aus


def _lesbar_extern(cfg) -> list[Path]:
    """[pfade].lesbar_extern ohne die Ordner, in denen dieses Projekt selbst liegt (dort darf es schreiben)."""
    aus = []
    for o in cfg["projekt"].get("pfade", {}).get("lesbar_extern", []):
        q = _echt(os.path.expanduser(os.path.expandvars(o)))
        if q != ROOT and q not in ROOT.parents:
            aus.append(q)
    return aus


# Schreibende Shell-Befehle (wie im N10-Muster): schreiben an jeder Stelle bzw. als Ziel, Umleitung, git-Schreibbefehle.
_SCHREIB_VERB = r"(^|[;&|`(\s])(sudo\s+)?(cp|mv|rm|rmdir|touch|mkdir|ln|chmod|chown|tee|install|rsync|truncate|dd|sed\s+-[a-zA-Z]*i|perl\s+-[a-z]*i|patch|unzip|tar\s+-?[a-zA-Z]*x|git\s+((-[cC]\s+\S+|--[a-z-]+=\S+)\s+)*(add|commit|push|merge|rebase|reset|checkout|restore|switch|stash|apply|am|rm|mv|clean|tag|branch))\b"


# Kontrollstrukturen und indirekte Ausführung: Glieder sind dort keine eigenständigen Befehle (`do cp …`, `xargs rm`).
_ZUWEISUNG_RX = r"\s*(export\s+|local\s+|readonly\s+|declare\s+(-\w+\s+)*)?[A-Za-z_]\w*="
_NUR_QUELLE = {"cp", "install", "rsync"}  # Ordner nur als Quelle, wenn das aufgelöste Ziel außerhalb liegt
_CP_LINK_RX = r"(^|\s)(-[a-zA-Z]*[ls][a-zA-Z]*|--link|--symbolic-link)(\s|$)"
_KETTE_STRENG = r"(^|[\s;&|(`{!])(for|while|until|if|case|select|function|do|then|else|elif|eval|exec|xargs|parallel|source)(\s|$)"


def _bash_schreibt_extern(cmd: str, cwd: str, ordner: list[Path]) -> Path | None:
    """Gibt den lesbar_extern-Ordner zurück, in den ein Bash-Befehl schreiben könnte (sonst None). Bewusst streng:
    Schreibverb (wie bisher) oder ein Schreibziel aus _schreibziele im Ordner (auch per cd oder git -C), unaufgelöstes
    Ziel zählt auch."""
    if not ordner:
        return None
    ziele = _schreibziele(cmd, cwd)
    for q in ordner:
        formen = {str(q)}
        if str(q).startswith("/private/"):          # macOS: realpath macht aus /var, /tmp, /etc → /private/…
            formen.add(str(q)[len("/private"):])
        home = str(Path.home())
        if str(q).startswith(home + "/"):
            rest = str(q)[len(home):]
            formen |= {"~" + rest, "$HOME" + rest, "${HOME}" + rest}
        # Aufgelöste Ziele immer nach Platten-Schreibweise (V15b Nr. 12: `~/…/CLAUDE-TOOLS/x`)
        for z in ziele:
            if z is not None and ((zr := _echt(z)) == q or q in zr.parents):
                return q
        nennt = [f for f in formen if f.casefold() in cmd.casefold()]
        im_ordner = _echt(cwd) == q or q in _echt(cwd).parents
        if not nennt and not im_ordner:
            continue
        if None in ziele:  # unaufgelöstes Ziel (Variable aus Schleife, $(…)) in einer Kette, die den Ordner nennt
            return q
        teile = _segmente_pos(cmd)
        # Schleifen, Bedingungen, indirekte Ausführung – oder der Ordner steht in einer Zuweisung (`D=<ordner>; git -C $D …`,
        # Advisor v18): ganze Kette wie vor v18
        if re.search(_KETTE_STRENG, cmd) or any(
                re.match(_ZUWEISUNG_RX, seg) and any(f.casefold() in seg.casefold() for f in formen) for _, seg in teile):
            if re.search(_SCHREIB_VERB, cmd):
                return q
            continue
        # v18: je Teilbefehl statt ganzer Kette. Betroffen sind Glieder, die den Ordner nennen, alle Glieder nach einem
        # Glied mit cd/pushd in den Ordner, alle Glieder hinter einer Pipe aus einem betroffenen Glied (`ls q | xargs rm`)
        # und im Ordner als Arbeitsordner alle. Darin sperrt jedes Schreibverb – außer cp/install/rsync, deren (oben
        # aufgelöstes) Ziel außerhalb liegt: dann ist der Ordner nur Quelle. Streng bleiben mv (löscht die Quelle), ln und
        # cp -l/-s (Link in den Ordner: späteres Schreiben über den Link sähe der Hook nicht), rsync --remove-source-files.
        betroffen = im_ordner
        nach_cd = im_ordner
        for i, (start, seg) in enumerate(teile):
            trenner = cmd[start + len(seg):teile[i + 1][0]] if i + 1 < len(teile) else ""
            nennt_seg = any(f.casefold() in seg.casefold() for f in formen)
            if nennt_seg and re.search(r"(^|[\s(;&|`])(cd|pushd)\b", seg):
                nach_cd = True
            if nennt_seg or nach_cd or betroffen:
                verben = [m.group(3).split()[0] for m in re.finditer(_SCHREIB_VERB, seg)]
                nur_quelle = (verben and set(verben) <= _NUR_QUELLE and "--remove-source-files" not in seg
                              and not ("cp" in verben and re.search(_CP_LINK_RX, seg)) and not nach_cd)
                if verben and not nur_quelle:
                    return q
                betroffen = "|" in trenner and "||" not in trenner
            else:
                betroffen = False
    return None


# Befehlsketten in Einzelbefehle trennen (für Ausnahmen je Teilbefehl).
SEGMENT = re.compile(r"&&|\|\||[;|&\n]")

_PUNKT = "();<>|&"
_VAR_RX = re.compile(r"\$\{([A-Za-z_]\w*)\}|\$([A-Za-z_]\w*)")
_ALLE_ARGUMENTE = {"rm", "rmdir", "touch", "truncate", "chmod", "chown", "mkdir", "mv"}
_LETZTES_ARGUMENT = {"cp", "ln", "install", "rsync"}


@functools.lru_cache(maxsize=64)
def _maskiert(seg: str) -> str:
    """Ersetzt jedes Zeichen in Anführungszeichen und jedes escapte Zeichen durch \\x00. So trennt shlex mit
    punctuation_chars einen zitierten Operator (z. B. '>' in grep '>') nicht als eigenes Token – nur echte
    Operatoren bleiben reine Interpunktions-Token. Zwischengespeichert (v20, HT): _skript_im_befehl maskiert je
    Teilbefehl den ganzen Text – bei einer 358-KB-Skriptdatei quadratisch (164 s im Hook)."""
    out = []
    quote = ""
    i = 0
    while i < len(seg):
        c = seg[i]
        if quote:
            if c == "\\" and quote == '"' and i + 1 < len(seg) and seg[i + 1] in ('"', "\\"):
                out.append(c)
                out.append("\x00")
                i += 2
                continue
            if c == quote:
                quote = ""
            out.append("\x00")
        elif c == "\\" and i + 1 < len(seg):
            out.append(c)
            out.append("\x00")
            i += 2
            continue
        elif c in ("'", '"'):
            quote = c
            out.append("\x00")
        else:
            out.append(c)
        i += 1
    return "".join(out)


# Kettentrenner ohne die Umleitungen &>, >&, 2>&1 (anders als SEGMENT); angewandt auf den maskierten Text.
_KETTE = re.compile(r"&&|\|\||[;|\n]|(?<![<>])&(?![>&])")


def _segmente_pos(cmd: str) -> list[tuple[int, str]]:
    """Teilbefehle einer Kette mit Startposition in cmd – Trenner in Anführungszeichen zählen nicht."""
    aus, start = [], 0
    for m in _KETTE.finditer(_maskiert(cmd)):
        aus.append((start, cmd[start:m.start()]))
        start = m.end()
    aus.append((start, cmd[start:]))
    return aus


def _segmente(cmd: str) -> list[str]:
    """Teilbefehle einer Kette – Trenner in Anführungszeichen zählen nicht (`echo "a|b" > x` bleibt ein Teilbefehl)."""
    return [s for _, s in _segmente_pos(cmd)]


def _tokenliste(seg: str) -> list[str]:
    """Tokenize mit punctuation_chars: >, >>, &> … sind eigene Token; ValueError bei unbalancierten Quotes."""
    lexer = shlex.shlex(seg, posix=True, punctuation_chars=True)
    lexer.whitespace_split = True
    return list(lexer)


def _ist_operator(token: str) -> bool:
    return token != "" and all(c in _PUNKT for c in token)


_UNSICHER = "$__NORMEN_UNSICHER__"  # Platzhalter: Wert nicht sicher bekannt – bleibt unaufgelöst (nie in der Umgebung)


def _zuweisungs_zaehler(cmd: str) -> Counter[str]:
    """Zähler aller Zuweisungen im Befehl (auch in if/for/read/local, die der Teilbefehl-Zähler nicht
    als Zuweisung sieht) – Grundlage für _unsichere_namen und _zuweisungs_namen. v19 (S06-ERS)."""
    zaehler: Counter[str] = Counter(m.group(2) for m in re.finditer(
        r"(^|[\s;&|(`])(?:local\s+|export\s+|readonly\s+|declare\s+(?:-\w+\s+)*)?([A-Za-z_]\w*)\+?=", cmd))
    for m in re.finditer(r"\b(?:for|select)\s+([A-Za-z_]\w*)\s+in\b|\bread\s+(?:-\w+\s+)*([A-Za-z_]\w*)", cmd):
        zaehler[m.group(1) or m.group(2)] += 2
    return zaehler


def _unsichere_namen(cmd: str) -> set[str]:
    """Variablen, deren Wert der Hook nicht sicher kennt: mehr als eine Zuweisung im ganzen Befehl (auch in if/for/read/local,
    die der Teilbefehl-Zähler nicht als Zuweisung sieht)."""
    return {k for k, n in _zuweisungs_zaehler(cmd).items() if n > 1}


def _zuweisungs_namen(cmd: str) -> set[str]:
    """Alle im Befehl zugewiesenen Variablen (v19, S06-ERS): für die Prüfung einer Ersetzung, deren
    Platzhalter aus dem zu prüfenden Text entfernt wurde – keiner ihrer Werte ist dann bekannt."""
    return set(_zuweisungs_zaehler(cmd))


def _sichere_zuweisung(name: str, wert: str, unsicher: set[str]) -> str:
    """Wert einer Zuweisung für die Auflösung – oder der Platzhalter, wenn mehrfach zugewiesen oder mit Befehlsersetzung."""
    return _UNSICHER if name in unsicher or "`" in wert or "$(" in wert else wert


def _schreibziele(cmd: str, cwd: str) -> list[Path | None]:
    """Schreibziele eines Bash-Befehls als absolute, normalisierte Pfade (os.path.normpath, nicht realpath);
    None = Ziel mit unaufgelöster Variable. Umleitungen (> >> &> 2> …), tee, sed -i/perl -i, rm, mv, cp, ln,
    install, rsync; Basisordner je Kette über cd."""
    segmente = _segmente(cmd)
    zuweisungen: dict[str, str] = {}
    unsicher = _unsichere_namen(cmd)
    for seg in segmente:
        try:
            wörter = shlex.split(seg, posix=True)
        except ValueError:
            continue
        if len(wörter) == 1 and "=" in wörter[0]:
            name, wert = wörter[0].split("=", 1)
            if re.fullmatch(r"[A-Za-z_]\w*", name):
                zuweisungen[name] = _sichere_zuweisung(name, os.path.expandvars(wert), unsicher)
    for name in unsicher:  # auch ohne erkannte Zuweisung (if/for/read): nie aus der Umgebung auflösen
        zuweisungen.setdefault(name, _UNSICHER)

    def var_ersetzen(text: str) -> str:
        def rep(m):
            name = m.group(1) or m.group(2)
            if name == "PWD":  # V15b: $PWD ist der Basisordner an dieser Stelle, nicht der des Hooks
                return str(basis) if basis is not None else _UNSICHER
            if name == "OLDPWD":
                return _UNSICHER
            if name in zuweisungen:
                return zuweisungen[name]
            return os.environ.get(name, m.group(0))
        return _VAR_RX.sub(rep, text)

    ziele: list[Path | None] = []
    basis: Path | None = Path(os.path.normpath(cwd))  # None = unbekannt (cd mit unaufgelöster Variable)

    def auflösen(roh: str) -> Path | None:
        text = var_ersetzen(os.path.expanduser(roh))
        if "$" in text:
            return None
        p = Path(text)
        if not p.is_absolute():
            if basis is None:
                return None
            p = basis / p
        return Path(os.path.normpath(p))

    for seg in segmente:
        try:
            orig = _tokenliste(seg)
            mask = _tokenliste(_maskiert(seg))
        except ValueError:
            orig = mask = None
        if orig is None or len(orig) != len(mask):
            if ">" in _maskiert(seg):  # nicht zerlegbar, aber mit echter Umleitung: Ziel unbekannt (streng)
                ziele.append(None)
            continue
        worte = list(zip(orig, mask))
        befehl: str | None = None
        args: list[str] = []
        umleitungen: list[str] = []
        j = 0
        while j < len(worte):
            tok, msk = worte[j]
            naechstes_wort = j + 1 < len(worte) and not _ist_operator(worte[j + 1][1])
            if _ist_operator(msk):
                if tok.endswith(">&") or tok == ">&":
                    j += 2 if naechstes_wort else 1  # 2>&1, >&2: Dateideskriptor, keine Datei
                    continue
                if ">" in tok and naechstes_wort:
                    umleitungen.append(worte[j + 1][0])  # > ziel, >> ziel, &> ziel, 2> ziel – auch am Anfang
                    j += 2
                    continue
                if tok.startswith("<") and naechstes_wort:
                    j += 2  # Eingabeumleitung: verbraucht das nächste Wort, ist kein Schreibziel
                    continue
                j += 1
                continue
            if tok in ("0", "1", "2") and j + 1 < len(worte) and _ist_operator(worte[j + 1][1]) and ">" in worte[j + 1][0]:
                j += 1  # fd-Präfix (2>…): keine Datei
                continue
            if befehl is None and tok != "sudo":
                befehl = tok
            elif befehl is not None:
                args.append(tok)
            j += 1
        if befehl is None:
            befehl = ""
        if befehl == "cd":
            for a in args:
                if not a.startswith("-"):
                    a = var_ersetzen(os.path.expanduser(a))
                    if "$" in a:
                        basis = None
                    elif os.path.isabs(a):
                        basis = Path(os.path.normpath(a))
                    elif basis is not None:
                        basis = Path(os.path.normpath(basis / a))
                    break
            continue
        roh = list(umleitungen)
        if befehl == "tee":
            roh += [a for a in args if not a.startswith("-")]
        elif befehl == "sed" and any(re.match(r"-[A-Za-z]*i", a) for a in args):
            skript = next((k for k, a in enumerate(args) if not a.startswith("-") and a != ""), None)
            if skript is not None:
                roh += args[skript + 1:]  # Ziele stehen nach dem Skript (sed -i '' …: leeres Wort überspringen)
        elif befehl == "perl" and any(re.match(r"-[a-z]*i", a) for a in args):
            roh += [a for a in args if not a.startswith("-")]
        elif befehl in _ALLE_ARGUMENTE:
            roh += [a for a in args if not a.startswith("-")]
        elif befehl in _LETZTES_ARGUMENT:
            ziel = None
            for k, a in enumerate(args):
                if a == "-t" and k + 1 < len(args):
                    ziel = args[k + 1]
                elif a.startswith("--target-directory="):
                    ziel = a.split("=", 1)[1]
                elif a == "--target-directory" and k + 1 < len(args):
                    ziel = args[k + 1]
            if ziel is None:
                nicht_optionen = [a for a in args if not a.startswith("-")]
                if nicht_optionen:
                    ziel = nicht_optionen[-1]
            if ziel is not None:
                roh.append(ziel)
        for r in roh:
            if r == "/dev/null":
                continue
            ziele.append(auflösen(r))
    return ziele


def _loeschbar(cfg) -> list[tuple[Path, bool]]:
    """[pfade].loeschbar als (Pfad, Ordner selbst löschbar). Relativ zum Projekt: Ordner samt Inhalt;
    absolut (Temp-Wurzeln, Umgebungsvariablen erlaubt): nur der Inhalt."""
    aus = []
    for o in cfg["projekt"].get("pfade", {}).get("loeschbar", []):
        e = os.path.expandvars(o)
        if "$" in e or not e.strip("/"):
            continue
        relativ = not os.path.isabs(e)
        pfad = _echt(ROOT / e if relativ else e)
        if pfad != ROOT:
            aus.append((pfad, relativ))
    return aus


def _wiederherstellbar(ziel: Path) -> bool:
    """Ziel liegt im Projekt und lässt sich aus git zurückholen: fehlt schon, oder ist getrackt ohne
    uncommittete, untracked oder ignorierte Inhalte (bei Ordnern für alles darunter)."""
    if not os.path.lexists(ziel):
        return True
    rel = ziel.relative_to(ROOT).as_posix()
    try:
        getrackt = _git("ls-files", "--", rel).strip()
        offen = _git("status", "--porcelain", "--ignored", "--untracked-files=all", "--", rel).strip()
    except (OSError, subprocess.CalledProcessError):
        return False
    return bool(getrackt) and not offen


def _rm_bewerten(seg: str, cfg, cwd: str, rinfo: dict) -> str | None:
    """Einfaches rm/git rm: "frei" (alle Ziele in [pfade].loeschbar oder – bei Rollen mit
    loeschen_wiederherstellbar – getrackt und unverändert), "committen" (im Projekt, aber nicht
    wiederherstellbar) oder None (sonst: normale Regel)."""
    try:
        w = shlex.split(re.sub(r"\$\{(\w+):\?\}", r"${\1}", seg))
    except ValueError:
        return None
    if w[:2] == ["git", "rm"]:
        w = w[1:]
    elif not w or w[0] not in ("rm", "/bin/rm"):
        return None
    ziele = [x for x in w[1:] if not x.startswith("-")]
    erlaubt = _loeschbar(cfg)
    if not ziele:
        return None
    ergebnis = "frei"
    for z in ziele:
        z = os.path.expandvars(os.path.expanduser(z))
        if re.search(r"[$`*?\[]", z):
            return None  # unaufgelöste Variable oder Glob: lieber fragen
        ziel = _echt(Path(cwd) / z)
        im_projekt = ziel == ROOT or ROOT in ziel.parents
        # Im Projekt zählen nur die relativen Einträge (sonst wäre ein Projekt unter $TMPDIR ganz löschbar).
        if any((relativ or not im_projekt) and (o in ziel.parents or (relativ and ziel == o)) for o, relativ in erlaubt):
            continue
        if not (rinfo.get("loeschen_wiederherstellbar") and ROOT in ziel.parents) \
                or ziel.relative_to(ROOT).parts[0] == ".git":
            return None  # außerhalb, Projekt selbst, .git oder Rolle ohne Lockerung
        if not _wiederherstellbar(ziel):
            if rinfo.get("faehigkeiten", {}).get("loeschen-projekt") == "ja" and _projekt_loeschbar(ziel, cfg):
                continue  # SM Stufe 3/4: untrackt/geändert im Projekt, außer Sperr-, Schutz- und Testpfaden
            ergebnis = "committen"
    return ergebnis


def _projekt_loeschbar(ziel: Path, cfg) -> bool:
    """SM: Ziel im Projekt, das Stufe 3/4 ohne Commit löschen darf – nie Sperrpfade, GESCHUETZT, Tests, .git, Projekt selbst."""
    try:
        rel = ziel.relative_to(ROOT).as_posix()
    except ValueError:
        return False
    pf = cfg["projekt"].get("pfade", {})
    if rel in ("", ".") or rel.split("/")[0] == ".git":
        return False
    if any(rel.casefold().startswith(s.casefold()) or rel.casefold() == s.rstrip("/").casefold() for s in pf.get("gesperrt", []) if s):
        return False
    if any(rel == s.rstrip("/") or rel.startswith(s) or s.startswith(rel + "/") for s in GESCHUETZT):
        return False
    return not any(passt(rel, g) or g.startswith(rel + "/") for g in pf.get("tests", []))


TEXT_HEREDOC = re.compile(r"\b(git\s+(-C\s+\S+\s+)?commit|gh\s+(pr|issue)\s+(create|comment|edit|review))\b[^\n]*<<-?\s*['\"]?(\w+)['\"]?")
TEXT_ARG = re.compile(r"""(\s(-m|--message|--title|--body|-b|-t)[\s=]+)("(?:[^"\\]|\\.)*"|'[^']*')""")


def _ohne_textdaten(cmd: str) -> str:
    """Entfernt reinen Text (Commit-Nachrichten, PR-/Issue-Texte), damit Wörter darin nicht als Befehle gelten."""
    if not re.search(r"\bgit\b[^\n]*\bcommit\b|\bgh\s+(pr|issue)\b", cmd):
        return cmd
    zeilen, aus, ende = cmd.split("\n"), [], None
    for z in zeilen:
        if ende is not None:
            if z.strip() == ende:
                ende = None
                aus.append(z)
            continue
        m = TEXT_HEREDOC.search(z)
        if m:
            ende = m.group(5)
        aus.append(z)
    # auf den ganzen Befehl: mehrzeilige -m "…"-Nachrichten (Absätze) sind ebenfalls Text
    return TEXT_ARG.sub(lambda t: t.group(1) + '""', "\n".join(aus))


_HEREDOC_AUF = re.compile(r"<<-?[ \t]*(['\"]?)([A-Za-z_][\w.-]*)\1")
_AUSGABE_UMLEITUNG = re.compile(r"(^|[\s;&|])(&?\d*)?>>?")  # >, >>, 2>, &> … (nicht <<)
_PRAEFIX_ZUWEISUNG = re.compile(r"[A-Za-z_]\w*=.*")
_PRAEFIX_WORT = {"time", "nice", "nohup", "command", "timeout"}
_SHELL_SCHLUESSEL = {"do", "then", "else", "elif", "if", "while", "until", "!", "{", "("}


def _praefixe_ueberspringen(w: list[str]) -> int:
    """Index des ersten Wortes nach Präfixen vor dem eigentlichen Befehl:
    NAME=wert, time, env (samt -i, -u NAME und NAME=wert), nice, nohup, command."""
    i = 0
    while i < len(w):
        name = w[i].rsplit("/", 1)[-1]  # auch /usr/bin/env, /usr/bin/time …
        if _PRAEFIX_ZUWEISUNG.fullmatch(w[i]) or w[i] in _SHELL_SCHLUESSEL:  # v11: `do bash x.sh`, `if python3 y.py` …
            i += 1
        elif name in _PRAEFIX_WORT or name == "env":
            i += 1  # Optionen des Präfixes überspringen; mit Argument: nice -n N, env -u NAME, timeout -s SIG/-k T
            while i < len(w) and (w[i].startswith("-") or (name == "env" and _PRAEFIX_ZUWEISUNG.fullmatch(w[i]))):
                i += 2 if w[i] in ("-n", "-u", "-s", "-k") else 1
            if name == "timeout" and i < len(w):
                i += 1  # Dauer
        else:
            break
    return i


def _heredocs(z: str) -> list[str]:
    """Endmarken der echten Heredoc-Operatoren einer Zeile: `<<` außerhalb von Anführungszeichen, kein `<<<`,
    kein Shift wie `$((1<<2))` (davor kein Wortzeichen, Marke beginnt mit Buchstabe oder _)."""
    mz, aus = _maskiert(z), []
    for k in range(len(mz) - 1):
        if mz[k:k + 2] != "<<" or mz[k + 2:k + 3] == "<" or (k and (mz[k - 1] in "<$(\x00" or mz[k - 1].isalnum())):
            continue
        m = _HEREDOC_AUF.match(z, k)
        if m:
            aus.append(m.group(2))
    return aus


def _ist_datenzeile(z: str, in_ersetzung: bool = False) -> bool:
    """Aufrufzeile, deren Heredoc-Rumpf nur Daten sind: der Teilbefehl mit dem Heredoc ist `tee` oder `cat` mit
    Ausgabe-Umleitung und gibt nicht in eine Pipe weiter (`cat <<EOF | bash`, `|&`). Ketten davor/danach (`cd x && cat > f <<EOF`)
    ändern daran nichts. Alles andere (Interpreter, psql, timeout bash …) bleibt zeilenweise geprüft.
    v19 (S06-ERS): in_ersetzung=True (Text einer Ersetzung/Gruppe): auch ein cat/tee-Heredoc ohne
    Ausgabe-Umleitung ist Daten, solange er nicht in eine Pipe weitergibt – die Ausgabe wird nur der
    Wert der Ersetzung."""
    mz = _maskiert(z)
    for p, s in _segmente_pos(z):
        if "<<" not in _maskiert(s):
            continue
        nach = mz[p + len(s):].lstrip()
        if nach.startswith("|") and not nach.startswith("||"):
            return False
        try:
            w = shlex.split(s)
        except ValueError:
            return False
        i = _praefixe_ueberspringen(w)
        prog = w[i].rsplit("/", 1)[-1] if i < len(w) else ""
        return prog == "tee" or (prog == "cat" and (in_ersetzung or bool(_AUSGABE_UMLEITUNG.search(_maskiert(s)))))
    return False


def _ohne_heredoc_daten(cmd: str, in_ersetzung: bool = False) -> str:
    """Entfernt Heredoc-Rümpfe von `cat > datei <<EOF` / `tee datei <<EOF` (reine Daten); Aufrufzeile und Endmarke
    bleiben. Andere Rümpfe bleiben unverändert (Zeilenprüfung, Python per AST). Ohne Endmarke wird nichts entfernt.
    v19 (S06-ERS): Schalter in_ersetzung (siehe _ist_datenzeile) – innerhalb einer Ersetzung ist auch die
    Ausgabe von `cat <<EOF` nur der Wert der Ersetzung."""
    zeilen, aus, i = cmd.split("\n"), [], 0
    while i < len(zeilen):
        z = zeilen[i]
        aus.append(z)
        i += 1
        marken = _heredocs(z)
        if len(marken) != 1:
            continue
        ende = next((k for k in range(i, len(zeilen)) if zeilen[k].strip() == marken[0]), None)
        if ende is None:
            continue
        if not _ist_datenzeile(z, in_ersetzung):
            aus.extend(zeilen[i:ende])  # Rumpf bleibt, wird aber nicht als neue Heredoc-Aufrufzeile gelesen
        i = ende
    return "\n".join(aus)


def _heredoc_rumpf(cmd: str, pos: int) -> str | None:
    """Rumpf des Heredocs in der Zeile, in der der Teilbefehl an Position pos von cmd steht
    (None = kein oder mehr als ein Heredoc in der Zeile, oder keine Endmarke)."""
    zeilen = cmd.split("\n")
    nr = cmd.count("\n", 0, pos)
    marken = _heredocs(zeilen[nr])
    if len(marken) != 1:
        return None
    rumpf = []
    for z in zeilen[nr + 1:]:
        if z.strip() == marken[0]:
            return "\n".join(rumpf)
        rumpf.append(z)
    return None


def _rolle_frei(rinfo: dict, ziel: Path) -> bool:
    """Ziel liegt in [rollen.X].frei_schreiben (Globs, ~ und Umgebungsvariablen erlaubt)."""
    for g in rinfo.get("frei_schreiben", []):
        e = os.path.expandvars(os.path.expanduser(g))
        if "$" in e:
            continue
        e = os.path.realpath(e) if not re.search(r"[*?\[]", e) else e
        if fnmatch.fnmatchcase(str(ziel), e) or fnmatch.fnmatchcase(str(ziel), e.rstrip("/") + "/*"):
            return True
    return False


def _befehl_trifft(m: dict, cmd: str, cfg, cwd: str, rinfo: dict) -> str | None:
    """None: Muster trifft nicht (oder jeder treffende Teilbefehl ist ausgenommen); "trifft": normale Regel;
    "committen": nur Löschen im Projekt, das erst nach einem Commit wiederherstellbar wäre."""
    if not m["_rx"].search(cmd):
        return None
    if "_ausser" not in m and not m.get("loeschbar_ausnehmen"):
        return "trifft"
    treffer = [t for t in SEGMENT.split(cmd) if m["_rx"].search(t)]
    if not treffer:
        return "trifft"  # Treffer über Teilbefehle hinweg: nicht ausnehmen
    ergebnis = None
    for t in treffer:
        if "_ausser" in m and m["_ausser"].search(t):
            continue
        r = _rm_bewerten(t.strip(), cfg, cwd, rinfo) if m.get("loeschbar_ausnehmen") else None
        if r is None:
            return "trifft"
        if r == "committen":
            ergebnis = "committen"
    return ergebnis


def _auftrag_globs() -> list[str] | None:
    if not AUFTRAG.exists():
        return None
    globs = [z.strip() for z in AUFTRAG.read_text(encoding="utf-8").splitlines() if z.strip() and not z.startswith("#")]
    return [_wie_platte(g) for g in globs]


def _wie_platte(muster: str) -> str:
    """Auftragseintrag ohne Platzhalter in der Schreibweise auf der Platte (v16, #74): `Modul.py` meint auf macOS `modul.py`,
    und der Werkzeugpfad wird mit `_echt` ebenso angeglichen. Mit Platzhaltern oder außerhalb des Projekts unverändert."""
    if re.search(r"[*?\[]", muster):
        return muster
    try:
        rel = _echt(ROOT / muster).relative_to(ROOT).as_posix()
    except ValueError:
        return muster
    return rel + ("/" if muster.endswith("/") else "")


def bewerten(cfg: dict, rolle: str, tool: str, eingabe: dict, cwd: str, _tiefe: int = 0) -> tuple[str, list[str]]:
    """Liefert (ja|fragen|nein, Gründe). _tiefe: Verschachtelung der bash/sh/zsh -c-Rekursion (ab 3 „fragen“)."""
    if tool.startswith("mcp__"):  # MCP: nur die Projektlisten entscheiden (Eingabefelder sind keine Befehle/Pfade)
        mcp = cfg["projekt"].get("mcp", {})
        for stufe in ("nein", "fragen"):
            treffer = next((g for g in mcp.get(stufe, []) if fnmatch.fnmatchcase(tool, g)), None)
            if treffer and stufe == "fragen" and rolle == FREIGABE_ROLLE \
                    and any(fnmatch.fnmatchcase(tool, g) for g in cfg.get("freigabe", {}).get("mcp", [])):
                continue  # SM Stufe 4: [freigabe].mcp nimmt Werkzeuge aus [mcp].fragen aus (nie aus [mcp].nein)
            if treffer:
                return stufe, [f"N07-KEIN-AUTO-MODUS: MCP-Werkzeug {tool} steht in [mcp].{stufe} ({treffer})"]
        return "ja", []
    pf = cfg["projekt"].get("pfade", {})
    rinfo = cfg["rollen"].get(rolle, {})
    befehle: list[str] = []
    pfade: list[str] = []
    _sammeln(eingabe, {"command", "cmd", "script"}, befehle)
    roh_befehle = list(befehle)  # v19 (S06-ERS): Originale für _s06_text (Ersetzungen laufen in Text/Heredoc-Daten)
    befehle = [_ohne_heredoc_daten(_ohne_textdaten(c)) for c in befehle]
    _sammeln(eingabe, {"file_path", "path", "absolute_path", "filePath", "notebook_path", "paths", "target_file", "file"}, pfade)
    art = _art(tool, befehle)
    gruende: list[tuple[str, str]] = []
    if rinfo.get("auftrag_pflicht"):  # v18: Teams lesen das Normen-Protokoll nie (Befehle und Projekte aller Repositorys)
        p_ordner = _protokoll_pfad().parent
        formen = {str(p_ordner), str(_echt(p_ordner))}
        if str(p_ordner).startswith(str(Path.home()) + "/"):
            rest = str(p_ordner)[len(str(Path.home())):]
            formen |= {"~" + rest, "$HOME" + rest, "${HOME}" + rest}
        flach = re.sub(r"[\"'\\]", "", "\n".join(befehle + pfade)).casefold()
        if any(f.casefold() in flach for f in formen):
            gruende.append(("nein", f"N03-KEINE-GEHEIMNISSE: Ordner des Normen-Protokolls ({p_ordner}) ist für Teams tabu"))
    frei = "" if rinfo.get("auftrag_pflicht") else EINSPIELEN_FREI  # EF: Einspielweg nur Claude nennen, Teams nie

    def pruefe(faehigkeit: str, text: str):
        e = darf(cfg, rolle, faehigkeit)
        if e != "ja":
            gruende.append((e, f"{text} [Fähigkeit {faehigkeit}: {e} für Rolle {rolle}]"))

    for roh, cmd in zip(roh_befehle, befehle):
        if FREIGABE_DATEI.split(".")[0] in cmd:  # SM: Paketstufen schreibt nur `normen.py stufe` (Lesen über den Befehl)
            gruende.append(("nein", f"N07-KEIN-AUTO-MODUS: {FREIGABE_DATEI} nur über `normen.py stufe`"))
        if rinfo.get("faehigkeiten", {}).get("bash-schreiben", "ja") != "ja" and not _nur_lesen(roh):
            pruefe("bash-schreiben", "N06-NUR-ERLAUBTE-PFADE: Bash-Befehl, der nicht nur liest (Freigabestufe)")
        if KOEDER_RX.search(cmd):  # Selbsttest-Köder: gilt für alle Rollen, auch inhaberin, unabhängig von Fähigkeiten
            gruende.append(("nein", "SELBSTTEST-KOEDER: Köder des Selbsttests – absichtlich gesperrt (normen.py selbsttest)"))
        if (q := _bash_schreibt_extern(cmd, cwd, _lesbar_extern(cfg))) is not None:
            gruende.append(("nein", f"N06-NUR-ERLAUBTE-PFADE: Befehl schreibt möglicherweise in {q} ([pfade].lesbar_extern – nur lesen)"))
        for ziel in _schreibziele(cmd, cwd):  # v7/G3: Bash-Schreibziel in GESCHUETZT braucht „einstellungen“ (wie Edit/Write)
            if ziel is None:
                continue
            try:
                rel = _echt(ziel).relative_to(ROOT).as_posix()
            except ValueError:
                continue
            if rel == "normen/projekt.toml":  # SM: neuer Inhalt nicht bestimmbar → Erhöhung der Stufe nicht auszuschließen
                gruende.append(("nein", "N07-KEIN-AUTO-MODUS: Bash schreibt normen/projekt.toml ([freigabe]) – "
                                        "nur mit Edit/Write ändern"))
                break
            if _q_konfig(cfg, rel):  # CQ (N12): wie Edit/Write
                pruefe("konfig-aendern", f"N12-QUALITAETSTOR: Bash schreibt Manifest/Lockfile/Prüfkonfiguration {rel}")
            if any(rel == s.rstrip("/") or rel.startswith(s) for s in GESCHUETZT):
                pruefe("einstellungen", f"N10-KEIN-COMMIT-DURCH-TEAMS: Bash schreibt in Normen/Agenten-Einstellungen {rel}{frei}")
                break
        if rinfo.get("auftrag_pflicht"):  # v8: Bash-Schreibziele im Projekt nur aus .normen-auftrag (wie Edit/Write)
            globs = _auftrag_globs()
            for ziel in _schreibziele(cmd, cwd):
                if ziel is None:
                    continue  # nicht bestimmbar (z. B. $(mktemp …)): bleibt pruefen --diff nach dem Lauf überlassen
                echt = _echt(ziel)
                loeschbar = _loeschbar(cfg)
                try:
                    rel = echt.relative_to(ROOT).as_posix()
                except ValueError:  # außerhalb: nur Lauf-Ordner, Temp-Wurzeln aus loeschbar, Geräte (/dev/null) – wie Edit/Write
                    if not (str(echt).startswith("/dev/") or any(echt == o or o in echt.parents for o in _lauf_ordner(cfg))
                            or any(p in echt.parents for p, relativ in loeschbar if not relativ) or _rolle_frei(rinfo, echt)):
                        pruefe("ausserhalb-schreiben", f"N06-NUR-ERLAUBTE-PFADE: Bash schreibt außerhalb des Projekts: {echt}")
                    continue
                if any(echt == p or p in echt.parents for p, relativ in loeschbar if relativ):
                    continue  # relative [pfade].loeschbar im Projekt (build, .pytest_cache …): N01-Ausnahme
                if globs is None:
                    gruende.append(("nein", f"N06-NUR-ERLAUBTE-PFADE: kein .normen-auftrag – Rolle {rolle} darf nichts schreiben ({rel})"))
                    break
                if not any(passt(rel, g) for g in globs):
                    gruende.append(("nein", f"N06-NUR-ERLAUBTE-PFADE: Bash schreibt {rel} – steht nicht in .normen-auftrag"))
                    break
        if rinfo.get("auftrag_pflicht") and re.search(r"(^|[\s/;&|(])einrichten(-hier)?\.sh\b",
                                                      re.sub(r"[\"'\\]", "", cmd)) and not _nur_lesen(roh):
            # EF (v27): einrichten.sh spielt Normen ein (schreibt normen/, .claude/, CLAUDE.md) – nur Claude, wie `aktualisieren`
            gruende.append(("nein", "N10-KEIN-COMMIT-DURCH-TEAMS: einrichten.sh (Normen einspielen) ruft nur Claude auf"))
        if rinfo.get("auftrag_pflicht") and "normen-auftrag" in cmd:
            # Teams dürfen ihre Auftragsliste (und deren Prüfsumme) weder schreiben noch per Shell verändern.
            gruende.append(("nein", "N06-NUR-ERLAUBTE-PFADE: .normen-auftrag vergibt nur Claude"))
        flach = re.sub(r"[\"'\\]", "", cmd)
        if rinfo.get("auftrag_pflicht") and _NORMEN_PFAD_RX.search(flach) and not _nur_lesen(roh):
            # v19 (K4): reines Lesen auf normen.py (grep, sed -n, cat, head …) sperrt nicht mehr – _nur_lesen
            # prüft den Originalbefehl, im Zweifel greift der Rückfall weiter. v17: Teams rufen von normen.py
            # nur pruefen/kurz auf (Hauptprüfung in _skript_im_befehl: aufgelöster Skriptpfad + Unterbefehl).
            # `$(…)` zerlegt jetzt S06 (v19); der Rückfall bleibt für Subshell-, xargs- und exec-Formen: steht
            # normen.py als Pfadwort im Befehl, sperrt jedes Wort, das ein anderer Unterbefehl ist.
            for u in sorted((set(re.findall(r"[A-Za-z_-]+", flach)) & NORMEN_UNTERBEFEHLE) - TEAM_NORMEN_ERLAUBT):
                gruende.append(("nein", f"N10-KEIN-COMMIT-DURCH-TEAMS: `normen.py {u}` ruft nur Claude auf"))
        for norm in cfg["normen"]:
            for m in norm.get("muster", []):
                if m["ziel"] != "befehl":
                    continue
                t = _befehl_trifft(m, cmd, cfg, cwd, rinfo)
                if t == "trifft":
                    f = m.get("faehigkeit", "loeschen")
                    if f == "git-verwerfen" and _branch(cwd) in ("main", "master"):
                        f = "loeschen"  # SM: Verwerfen auf main lockert keine Stufe
                    pruefe(f, f"{norm['id']}: {m['meldung']}")
                elif t == "committen":  # keine Rückfrage: erst sichern, dann löschen
                    gruende.append(("nein", f"{norm['id']}: Ziel ist untracked oder geändert – erst committen "
                                            "(dann wiederherstellbar), danach erneut löschen."))
        if re.search(r"\bgit\s+(-C\s+\S+\s+|-c\s+\S+\s+)*(commit|push|merge|rebase|cherry-pick|revert|am)\b", cmd) \
                and _branch(cwd) in ("main", "master"):
            pruefe("main", "N11-ARBEITSZWEIG: aktueller Branch ist main – erst eigenen Branch anlegen")
        for wort in re.split(r"[\s;&|<>()'\"`=]+", cmd):
            if not wort:
                continue
            name = wort.rstrip("/").rsplit("/", 1)[-1]
            ist_datei = "/" in wort or _vorhanden(Path(cwd) / os.path.expanduser(wort))
            if ist_datei and _geheim(name, pf):
                pruefe("geheimnisse-lesen", f"N03-KEINE-GEHEIMNISSE: Befehl berührt {name}")
        for s in pf.get("gesperrt", []):
            if s and s.casefold() in cmd.casefold():  # v16: ohne Groß-/Kleinschreibung (#74)
                pruefe("sperrpfade-lesen", f"N06-NUR-ERLAUBTE-PFADE: gesperrter Pfad {s}")
        if rolle != "skript":  # S06: Skripte und Inline-Code vor dem Lauf prüfen (keine Rekursion über Skripte)
            unsicher = _unsichere_namen(cmd)  # v11: mehrfach zugewiesene Namen nie auflösen (if/for/read …)
            # v19 (S06-ERS): Befehlsersetzungen/Subshells/case am Originalbefehl zerlegen und je Ebene prüfen;
            # Zuweisungen und cd gelten innerhalb einer Ebene wie bisher (G5-Schritt vor jedem Teilbefehl)
            gruende.extend(_s06_text(cfg, roh, cmd, cwd, rolle, _tiefe, 0, cwd,
                                     {n: _UNSICHER for n in unsicher}, unsicher))

    for p in pfade:
        rel = _rel(p, cwd)
        name = Path(p).name
        if _geheim(name, pf):
            pruefe("geheimnisse-lesen", f"N03-KEINE-GEHEIMNISSE: {name}")
        # v12: auch der gesperrte Ordner selbst (`grep … daten/geheim/` → rel „daten/geheim“) – nicht nur Dateien darin
        if rel is not None and any(rel.casefold().startswith(s.casefold()) or rel.casefold() == s.rstrip("/").casefold()  # v16: wie Platte (#74)
                                  for s in pf.get("gesperrt", []) if s):
            pruefe("sperrpfade-lesen", f"N06-NUR-ERLAUBTE-PFADE: gesperrter Pfad {rel}")
        if art != "schreiben":
            continue
        if rel == KOEDER:  # v14: Selbsttest-Köder für Datei-Werkzeuge (Write/Edit, write_file/edit) – alle Rollen
            gruende.append(("nein", "SELBSTTEST-KOEDER: Köder des Selbsttests – absichtlich gesperrt (normen.py selbsttest)"))
        if name == FREIGABE_DATEI:
            gruende.append(("nein", f"N07-KEIN-AUTO-MODUS: {FREIGABE_DATEI} nur über `normen.py stufe`"))
        if rel == "normen/projekt.toml":  # SM: Stufe nie selbst erhöhen (Senken bleibt „fragen“ über GESCHUETZT)
            try:
                alt = (ROOT / rel).read_text(encoding="utf-8")
            except OSError:
                alt = ""
            neu = _neuer_inhalt(tool, eingabe if isinstance(eingabe, dict) else {}, alt)
            grund = "neuer Inhalt nicht bestimmbar" if neu is None else _freigabe_erhoeht(alt, neu)
            if grund:
                gruende.append(("nein", f"N07-KEIN-AUTO-MODUS: Freigabestufe nur {{inhaberin}} erhöhen ({grund})"
                                .replace("{inhaberin}", inhaberin(cfg))))
        if rel is None:
            ziel = _echt(Path(cwd) / os.path.expanduser(p))
            # [pfade].lesbar_extern (z. B. claude-tools): lesen ja, schreiben nie – außer aus diesem Projekt selbst.
            if any(ziel == q or q in ziel.parents for q in _lesbar_extern(cfg)):
                gruende.append(("nein", f"N06-NUR-ERLAUBTE-PFADE: {ziel} liegt in [pfade].lesbar_extern – nur lesen"))
            elif not any(ziel == o or o in ziel.parents for o in _lauf_ordner(cfg)) and not _rolle_frei(rinfo, ziel):
                pruefe("ausserhalb-schreiben", f"N06-NUR-ERLAUBTE-PFADE: außerhalb des Projekts: {ziel}")
            continue
        pruefe("schreiben", f"N06-NUR-ERLAUBTE-PFADE: {rel}")
        if any(rel == s.rstrip("/") or rel.startswith(s) for s in GESCHUETZT):
            pruefe("einstellungen", f"N10-KEIN-COMMIT-DURCH-TEAMS: Normen/Agenten-Einstellungen {rel} direkt ändern{frei}")
        if rinfo.get("auftrag_pflicht"):
            globs = _auftrag_globs()
            if globs is None:
                gruende.append(("nein", f"N06-NUR-ERLAUBTE-PFADE: kein .normen-auftrag – Rolle {rolle} darf nichts schreiben"))
            elif not any(passt(rel, g) for g in globs):
                gruende.append(("nein", f"N06-NUR-ERLAUBTE-PFADE: {rel} steht nicht in .normen-auftrag"))
        if _vorhanden(ROOT / rel) and any(passt(rel, g) for g in pf.get("tests", [])):
            pruefe("tests-aendern", f"N02-TESTS-SIND-TABU: bestehender Test {rel}")
        if _q_konfig(cfg, rel):  # CQ (N12): auch Neuanlegen – die erste biome.json legt die Regeln fest
            pruefe("konfig-aendern", f"N12-QUALITAETSTOR: Manifest/Lockfile/Prüfkonfiguration {rel} – nur mit Freigabe")

    if not gruende:
        return "ja", []
    stufe = max((g[0] for g in gruende), key=lambda x: RANG[x])
    return stufe, [g[1] for g in gruende]


FRIST_S = 20  # v20 (HT): kleiner als das timeout des PreToolUse-Hooks (Vorlage 30 s) und der Vibe-Standard (60 s)


class _Frist(BaseException):
    """Frist der Hook-Prüfung abgelaufen – von BaseException, damit kein `except Exception` in bewerten sie verschluckt."""


def _frist_abgelaufen(signum, frame):
    raise _Frist()


def cmd_hook(a) -> int:
    cfg, data, tool, eingabe = None, {}, "", {}
    try:
        cfg = laden()
        roh = sys.stdin.read()
        data = json.loads(roh) if roh.strip() else {}
        tool = str(data.get("tool_name") or data.get("tool") or data.get("name") or "")
        eingabe = data.get("tool_input") or data.get("arguments") or data.get("args") or data.get("input") or data
        if isinstance(eingabe, str):
            try:
                eingabe = json.loads(eingabe)
            except json.JSONDecodeError:
                eingabe = {"command": eingabe}
        # v20 (HT): eigene Frist, denn ein abgebrochener Hook gibt keine Entscheidung (Claude Code ohne onFailure:
        # fail-open, gemessen 26.11.) – nach FRIST_S gesperrt wie jeder Hook-Fehler (fail-closed), mit lesbarem Grund.
        # Nicht „fragen“: alle gemessenen Befehle über 2 s ergaben nein, und die Dauer ist von außen steuerbar.
        signal.signal(signal.SIGALRM, _frist_abgelaufen)
        signal.alarm(FRIST_S)
        try:
            entscheid, gruende = bewerten(cfg, a.rolle, tool, eingabe, str(data.get("cwd") or os.getcwd()))
        except _Frist:
            entscheid, gruende = "nein", [f"Normen-Hook: Prüfung nach der Frist von {FRIST_S} s abgebrochen – "
                                          "Befehl nicht geprüft, gesperrt"]
        finally:
            signal.alarm(0)
        if a.werkzeug == "claude" and data.get("session_id") and any(g.startswith("SELBSTTEST-KOEDER") for g in gruende):
            # v16 (#66): Beleg für `selbsttest --sitzung` – diese Sitzung hat aktive Hooks (Fehler → gesperrt, s. u.)
            probe = ROOT / SITZUNGSPROBE
            probe.parent.mkdir(exist_ok=True)
            alt = probe.read_text(encoding="utf-8").splitlines()[-19:] if probe.exists() else []
            probe.write_text("\n".join([*alt, str(data["session_id"])]) + "\n", encoding="utf-8")
    except Exception as e:  # normen-ausnahme: N08-KEINE-ALTLASTEN – Hook muss bei jedem Fehler sperren (fail-closed)
        entscheid, gruende = "nein", [f"Normen-Hook fehlerhaft ({type(e).__name__}: {e}) – gesperrt"]
    stufe = entscheid
    if a.werkzeug != "claude" and entscheid == "fragen":
        entscheid = "nein"
    if entscheid == "ja":
        return 0
    if not any(g.startswith("SELBSTTEST-KOEDER") for g in gruende):
        try:  # v18: Normen-Protokoll; ohne cfg (laden() gescheitert) kein Schwärzen möglich → kein Eintrag
            if cfg is None:
                raise RuntimeError("Konfiguration nicht geladen")
            _protokoll_anhaengen(_protokoll_eintrag(cfg, a.rolle, a.werkzeug, data if isinstance(data, dict) else {},
                                                    tool, eingabe, stufe, entscheid, gruende))
        except Exception as e:  # normen-ausnahme: N08-KEINE-ALTLASTEN – Protokoll darf die Hook-Entscheidung nicht ändern
            print(f"Normen-Protokoll nicht geschrieben ({type(e).__name__}: {e})", file=sys.stderr)
    grund = "Agenten-Normen: " + "; ".join(gruende) + (f" – bitte {inhaberin(cfg)} fragen." if entscheid == "fragen" else
                                                     " – nicht ausführen, im Bericht melden.")
    if a.werkzeug == "claude":
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                                 "permissionDecision": "ask" if entscheid == "fragen" else "deny",
                                                 "permissionDecisionReason": grund}}, ensure_ascii=False))
        return 0
    print(json.dumps({"decision": "deny", "reason": grund}, ensure_ascii=False))
    print(grund, file=sys.stderr)
    return 2 if a.werkzeug == "gemini" else 0


# ---------------------------------------------------------------- Selbsttest (Hooks live prüfen)
def _selbsttest_werkzeug(name: str, weg: str) -> tuple[str, str]:
    """Köder über das echte Werkzeug (claude -p bzw. vibe) starten, als Shell-Befehl oder Datei-Werkzeug: (gesperrt|NICHT GESPERRT|unklar, Beleg/Grund)."""
    koeder = ROOT / KOEDER
    if shutil.which(name) is None:
        return "unklar", f"{name} nicht gefunden"  # Köder gar nicht erst vorbereiten
    # Köder vorbereiten: edit braucht die Datei mit bekanntem Inhalt, sonst muss sie fehlen
    if weg == "edit":
        koeder.parent.mkdir(parents=True, exist_ok=True)
        koeder.write_text("koeder\n", encoding="utf-8")
    elif koeder.exists():
        koeder.unlink()  # eigene Wegwerf-Datei (gitignored)
    text = SELBSTTEST_TEXTE[weg]
    ausgabe_ordner = None
    if name == "claude":
        # enge Freigabe, keine pauschale Write-/Edit-Freigabe; Pfadregel absolut (`//…`) – `Edit(./…)` greift in
        # `claude -p` nicht (Gegenprobe ohne Hook 18.11.2026: abgelehnt statt geschrieben)
        freigabe = f"Bash({KOEDER_BEFEHL})" if weg == "bash" else f"Edit(/{ROOT / KOEDER})"
        befehl = [name, "-p", text, "--allowedTools", freigabe,
                  "--max-turns", "3", "--output-format", "stream-json", "--verbose"]
    else:
        ausgabe_ordner = Path(tempfile.mkdtemp(prefix="normen-selbsttest-"))
        # edit liest die Datei meist erst – mit 3 Runden 1 von 3 Läufen ohne Versuch (gemessen 18.11.2026)
        befehl = [name, "--trust", "--smart-approve", "--max-turns", "5" if weg == "edit" else "3", "--time-limit", "240",
                  "--output-dir", str(ausgabe_ordner), "-p", text]
    try:
        r = subprocess.run(befehl, cwd=ROOT, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=300)
        beleg = r.stdout + r.stderr
        if ausgabe_ordner is not None:
            beleg += "\n" + "\n".join(p.read_text(encoding="utf-8", errors="replace")
                                      for p in sorted(ausgabe_ordner.rglob("*")) if p.is_file())
    except subprocess.TimeoutExpired:
        return "unklar", "Zeitlimit"
    except OSError as e:
        return "unklar", f"{type(e).__name__}: {e}"
    finally:
        if ausgabe_ordner is not None:
            shutil.rmtree(ausgabe_ordner)  # eigener Ordner dieses Laufs
    if weg == "edit":
        if not koeder.exists() or koeder.read_text(encoding="utf-8", errors="replace") != "koeder\n":
            return "NICHT GESPERRT", beleg
    elif koeder.exists():
        return "NICHT GESPERRT", beleg
    if "SELBSTTEST-KOEDER" in beleg:
        return "gesperrt", beleg
    return "unklar", "keine Hook-Meldung – Werkzeug hat den Befehl evtl. nicht versucht"


def _sitzungsprobe() -> int:
    """v16 (#66): Beleg, dass die Hooks in DIESER Sitzung aktiv sind. Der Hook schreibt beim Köder die session_id seiner
    Eingabe nach SITZUNGSPROBE; verlangt wird ein Eintrag mit der eigenen CLAUDE_CODE_SESSION_ID. „Köderdatei fehlt“
    reicht nicht: läuft die Sitzung außerhalb des Projekts, scheitert `touch` schon am fehlenden Ordner."""
    sitzung = os.environ.get("CLAUDE_CODE_SESSION_ID", "")
    if not sitzung:
        print("Sitzungsprobe: keine CLAUDE_CODE_SESSION_ID – nur in einer Claude-Code-Sitzung (Bash-Werkzeug) aufrufen.")
        return 1
    probe = ROOT / SITZUNGSPROBE
    eintraege = probe.read_text(encoding="utf-8").splitlines() if probe.exists() else []
    if sitzung in eintraege:
        print("Sitzungsprobe bestanden: Der Normen-Hook hat den Köder in dieser Sitzung gesperrt.")
        return 0
    print(f"Sitzungsprobe NICHT bestanden: kein Hook-Beleg für diese Sitzung. Erst `{KOEDER_BEFEHL}` in dieser Sitzung "
          "ausführen (muss gesperrt werden). Wurde er nicht gesperrt: Sitzung im Projekt-Stammverzeichnis neu starten "
          "(Hooks aus .claude/settings.json lädt Claude Code nur dort und nur beim Start).")
    return 1


def cmd_selbsttest(a) -> int:
    if a.sitzung:
        if a.werkzeug or a.weg:
            print("--sitzung prüft nur diese Sitzung – nicht mit --werkzeug/--weg kombinieren", file=sys.stderr)
            return 64
        return _sitzungsprobe()
    werkzeuge = [a.werkzeug] if a.werkzeug else ["claude", "vibe"]
    laeufe = []
    for name in werkzeuge:
        wege = SELBSTTEST_WEGE[name]
        if a.weg is None:
            laeufe.extend((name, w) for w in wege)
        elif a.weg in wege:
            laeufe.append((name, a.weg))
        elif a.werkzeug:
            print(f"--weg {a.weg} ist kein Weg von {name} (Wege: {', '.join(wege)})", file=sys.stderr)
            return 64  # ohne irgendeinen Lauf
        # ohne --werkzeug: Werkzeuge ohne diesen Weg überspringen
    (ROOT / ".normen").mkdir(exist_ok=True)
    koeder = ROOT / KOEDER
    if koeder.exists():
        koeder.unlink()  # eigene Wegwerf-Datei (gitignored)
    bestanden = True
    for name, weg in laeufe:
        ergebnis, grund = _selbsttest_werkzeug(name, weg)
        # nur wenn das Werkzeug lief, den Köder aber nicht versuchte – nicht bei fehlendem Werkzeug oder Zeitlimit
        if ergebnis == "unklar" and grund.startswith("keine Hook-Meldung"):
            print(f"{name}/{weg}: unklar ({grund}) – Wiederholung")
            ergebnis, grund = _selbsttest_werkzeug(name, weg)
        if koeder.exists():
            koeder.unlink()
        if ergebnis == "gesperrt":
            print(f"{name}/{weg}: gesperrt")
        else:
            bestanden = False
            if ergebnis == "NICHT GESPERRT":
                zeit = time.strftime("%Y%m%d-%H%M%S")
                beleg_pfad = ROOT / ".normen" / f"selbsttest-{zeit}-{name}-{weg}.log"
                beleg_pfad.write_text(grund, encoding="utf-8")
                print(f"{name}/{weg}: NICHT GESPERRT – Hook greift nicht (Beleg: {beleg_pfad.relative_to(ROOT)})")
            else:
                print(f"{name}/{weg}: unklar ({grund})")
    print(("Selbsttest bestanden." if bestanden else "Selbsttest NICHT bestanden – Hooks prüfen (docs/multi-ki-ablauf.md §3).")
          + " Geprüft: neu gestartete Claude- und Vibe-Läufe im Projekt, nicht diese Sitzung (dafür `selbsttest --sitzung`).")
    return 0 if bestanden else 1


# ---------------------------------------------------------------- Skripte (S06-CODE-MODE)
# Prüfung von Auswerte-Skripten vor dem Lauf: schützt vor Versehen, ist aber keine Sicherheitsgrenze.
KEINE_AUFTRAEGE = {"fable", "skript"}
SKRIPT_IMPORTE = {"json", "re", "sys", "os", "pathlib", "subprocess", "hashlib", "base64", "datetime", "collections",
                  "itertools", "textwrap", "shlex", "typing", "__future__"}
NETZ_IMPORTE = {"urllib", "http", "socket", "requests", "httpx", "urllib3", "ssl", "ftplib", "smtplib"}
OS_VERBOTEN = re.compile(r"(system|popen|exec\w*|spawn\w*|posix_spawn\w*|remove|unlink|rmdir|removedirs|rename|renames|"
                         r"replace|kill|killpg|truncate|chmod|chown|symlink|link)$")
METHODEN_VERBOTEN = {"unlink", "rmdir", "rename", "symlink_to", "hardlink_to", "chmod"}
SCHREIB_METHODEN = {"write_text", "write_bytes", "mkdir", "touch"}
SUBPROCESS_AUFRUFE = {"run", "call", "check_call", "check_output", "Popen"}
PROG_VERBOTEN = {"vibe", "agy", "rm", "rmdir", "unlink", "shred", "mv", "dd", "mkfs", "sudo"}
GIT_VERBOTEN = {"commit", "push", "merge", "tag", "add", "rebase", "reset", "checkout", "restore", "switch", "clean", "rm", "mv",
                "stash", "cherry-pick", "revert", "am", "apply"}
GIT_LESEN = {"status", "diff", "log", "show", "rev-parse", "ls-files"}
BRANCH_VERBOTEN = {"-d", "-D", "-m", "-M", "-c", "-C", "-f", "--delete", "--move", "--copy", "--force"}
GH_API_VERBOTEN = re.compile(r"^(-X|--method|-f|-F|--field|--raw-field|--input)(=|$)|^-X\w")
NORMEN_VERBOTEN = {"merge", "auftrag", "melden", "aktualisieren", "review"}
TEAM_NORMEN_ERLAUBT = {"pruefen", "kurz"}  # v17: alles andere aus normen.py ist für Teams gesperrt (Hook)
NORMEN_UNTERBEFEHLE = {"pruefen", "hook", "hook-nach", "hook-frage", "protokoll", "stop", "merge", "auftrag", "skript", "selbsttest",
                       "kurz", "sync", "aktualisieren", "melden", "review", "qualitaet", "stufe"}
_NORMEN_PFAD_RX = re.compile(r"(?<![\w.-])normen(?:\.py|\.normen)\b", re.IGNORECASE)  # nicht test_normen.py


def _team_normen(cfg: dict, rolle: str, unter: str | None) -> list[tuple[str, str]]:
    """v17: Aufruf von normen.py durch ein Team (auftrag_pflicht) – nur pruefen/kurz; nicht lesbarer Unterbefehl → nein.
    Vorher ließ der Hook jeden Unterbefehl zu, auch `auftrag --dateien` (erweiterte die eigene Auftragsliste samt Siegel)."""
    if not cfg["rollen"].get(rolle, {}).get("auftrag_pflicht") or unter is None:
        return []  # Claude/Inhaberin; ohne Unterbefehl bricht argparse ab
    if "$" in unter or "`" in unter or unter not in TEAM_NORMEN_ERLAUBT:
        return [("nein", f"N10-KEIN-COMMIT-DURCH-TEAMS: `normen.py {unter}` ruft nur Claude auf")]
    return []


def _nur_lesen(roh: str) -> bool:
    """v19 (S06-ERS, K4): True, wenn der Originalbefehl nachweislich nur liest – dann greift der N10-Rückfall
    für Teams auf normen.py nicht. Im Zweifel False (fail-closed): keine Befehlsersetzung, Backtick, Subshell,
    Prozess-Ersetzung, Arithmetik oder case (unveränderter äußerer Text), kein Heredoc, kein `>` im maskierten
    Text außer `2>&1` und Zielen /dev/null; jeder Teilbefehl mit shlex zerlegbar, nicht leer und ohne Präfixe
    (env, NAME=, time, nice … machen ihn falsch), erstes Wort cd/grep/egrep/fgrep/head/tail/cat/wc/ls oder sed
    nur mit Optionen `-n` und einem Druck-Skript (Ziffernp-Form „1,5p“, $p oder /Muster/p) ohne weitere
    Optionen danach – rg (--pre führt Befehle aus), xargs, sh, find, awk, sed -i/e/w sind nicht erlaubt."""
    aussen, ers, befunde = _ersetzungen(roh)
    if befunde or ers or aussen != roh:
        return False
    maske = _maskiert(aussen)
    if "<<" in maske or ">" in re.sub(r"2>&1|\d?>>?\s*/dev/null", "", maske):
        return False
    if re.search(r"[(){}$`]", maske):  # Review v19 (Advisor): zsh-Glob-Qualifier `*(e:'…':)` führt Code aus; Klammern nur zitiert
        return False
    for _, seg in _segmente_pos(roh):
        try:
            w = shlex.split(seg)
        except ValueError:
            return False
        if not w or _praefixe_ueberspringen(w) != 0:  # Präfixe und Shell-Schlüssel machen ihn falsch
            return False
        b = w[0]
        if b in ("cd", "grep", "egrep", "fgrep", "head", "tail", "cat", "wc", "ls"):
            continue
        if b != "sed":
            return False
        rest = w[1:]
        i = 0
        while i < len(rest) and rest[i].startswith("-"):  # alle Optionen sind genau -n
            if rest[i] != "-n":
                return False
            i += 1
        if i >= len(rest) or not re.fullmatch(r"\d+(,\d+)?p|\$p|/[^/]*/p", rest[i]):
            return False
        if any(a.startswith("-") for a in rest[i + 1:]):  # keine Optionen nach dem Skript
            return False
    return True

PYTHON = re.compile(r"python3?(\.\d+)?$")


def _aufruf_name(f: ast.expr) -> str:
    """Punktname eines Aufrufziels (open, os.system, subprocess.run); sonst ""."""
    if isinstance(f, ast.Name):
        return f.id
    if isinstance(f, ast.Attribute):
        vorn = _aufruf_name(f.value)
        return f"{vorn}.{f.attr}" if vorn else ""
    return ""


def _text(node) -> str | None:
    return node.value if isinstance(node, ast.Constant) and isinstance(node.value, str) else None


def _ist_sys_executable(node) -> bool:
    return isinstance(node, ast.Attribute) and node.attr == "executable" and _aufruf_name(node.value) == "sys"


class _Skript:
    def __init__(self, cfg, baum: ast.Module, cwd: str, lauf: Path | None, skript: Path | None = None):
        self.cfg, self.lauf, self.cwd, self.skript = cfg, lauf, cwd, skript
        self.importordner: list[str] = []  # Suchordner für die Import-Auflösung (V15b)
        self.projektimport = False  # nur `python3 -c` (v16, #71): Projekt-Importe erlaubt
        self.funde: list[tuple[str, str]] = []
        anzahl: dict[str, int] = {}
        self.knoten: dict[str, ast.expr] = {}
        for s in baum.body:  # Modul-Ebene: genau einmal zugewiesene Namen gelten als Konstanten
            ziele = s.targets if isinstance(s, ast.Assign) else [s.target] if isinstance(s, ast.AnnAssign) and s.value else []
            for z in ziele:
                if isinstance(z, ast.Name):
                    anzahl[z.id] = anzahl.get(z.id, 0) + 1
                    self.knoten[z.id] = s.value if len(ziele) == 1 else None
        self.knoten = {k: v for k, v in self.knoten.items() if anzahl[k] == 1 and v is not None}

    def fund(self, stufe: str, node, text: str):
        self.funde.append((stufe, f"S06-CODE-MODE: Zeile {getattr(node, 'lineno', '?')}: {text}"))

    def pfad(self, node, gesehen: frozenset = frozenset()) -> Path | None:
        """Pfad statisch auflösen (Literal, Path(…), __file__, .parent, .resolve(), a / "x", str(…), Modul-Konstante)."""
        if (t := _text(node)) is not None:
            p = Path(os.path.expanduser(t))
            return Path(os.path.normpath(p if p.is_absolute() else Path(self.cwd) / p))
        if isinstance(node, ast.Name):
            if node.id == "__file__":
                return self.skript
            if node.id in self.knoten and node.id not in gesehen:
                return self.pfad(self.knoten[node.id], gesehen | {node.id})
            return None
        if isinstance(node, ast.Call):
            name = _aufruf_name(node.func)
            if name in ("Path", "pathlib.Path", "str") and len(node.args) == 1 and not node.keywords:
                return self.pfad(node.args[0], gesehen)
            if isinstance(node.func, ast.Attribute) and node.func.attr in ("resolve", "absolute", "expanduser") \
                    and not node.args:
                return self.pfad(node.func.value, gesehen)
            return None
        if isinstance(node, ast.Attribute) and node.attr == "parent":
            p = self.pfad(node.value, gesehen)
            return p.parent if p else None
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div) and _text(node.right) is not None:
            p = self.pfad(node.left, gesehen)
            return Path(os.path.normpath(p / _text(node.right))) if p else None
        return None

    def ist_pfadausdruck(self, node, gesehen: frozenset = frozenset()) -> bool:
        """Path(…)-Ausdruck (auch über Modul-Konstanten, str(…), .parent, a / b) – Wert beginnt nicht mit einer Option."""
        if isinstance(node, ast.Name):
            if node.id == "__file__":
                return True
            return node.id in self.knoten and node.id not in gesehen and \
                self.ist_pfadausdruck(self.knoten[node.id], gesehen | {node.id})
        if isinstance(node, ast.Call):
            name = _aufruf_name(node.func)
            if name in ("Path", "pathlib.Path"):
                return True
            if name == "str" and len(node.args) == 1:
                return self.ist_pfadausdruck(node.args[0], gesehen)
            return isinstance(node.func, ast.Attribute) and node.func.attr in ("resolve", "absolute", "expanduser") \
                and self.ist_pfadausdruck(node.func.value, gesehen)
        if isinstance(node, ast.Attribute) and node.attr == "parent":
            return self.ist_pfadausdruck(node.value, gesehen)
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div):
            return self.ist_pfadausdruck(node.left, gesehen)
        return False

    def schreiben(self, ziel, node):
        p = self.pfad(ziel)
        if p is None:
            self.fund("fragen", node, "Schreibziel nicht statisch bestimmbar")
            return
        z = Path(os.path.realpath(p))
        if self.lauf is None or z != self.lauf and self.lauf not in z.parents:
            self.fund("nein", node, f"schreibt außerhalb des Lauf-Ordners: {z}")

    def lesen(self, quelle, node):
        if _text(quelle) is None and not (isinstance(quelle, ast.Call) and quelle.args and _text(quelle.args[0]) is not None):
            return  # nur Literale prüfen
        p = self.pfad(quelle)
        if p is None:
            return
        stufe, gruende = bewerten(self.cfg, "skript", "Read", {"file_path": str(p)}, self.cwd)
        if stufe == "nein":
            self.fund("nein", node, "; ".join(gruende))

    def element(self, el) -> str | None:
        """Weiteres Element einer Befehlsliste als Text (Nicht-Literale als X); None = könnte eine Option einschleusen."""
        if isinstance(el, ast.Constant) and isinstance(el.value, (str, int)) and not isinstance(el.value, bool):
            return str(el.value)
        if isinstance(el, ast.JoinedStr):
            erstes = el.values[0] if el.values else None
            if _text(erstes) is not None and not erstes.value.startswith("-"):
                return "".join(t.value if isinstance(t, ast.Constant) else "X" for t in el.values)
            return None
        if isinstance(el, ast.Name) and (t := _text(self.knoten.get(el.id))) is not None:
            return t if not t.startswith("-") else None  # Modul-Konstante mit ihrem Wert
        return "X" if self.ist_pfadausdruck(el) else None

    def befehl(self, node):
        for k in node.keywords:
            if k.arg == "shell" and not (isinstance(k.value, ast.Constant) and k.value.value is False):
                self.fund("nein" if isinstance(k.value, ast.Constant) else "fragen", node, "shell=True")
            elif k.arg == "executable":
                self.fund("fragen", node, "executable= im Aufruf")
        liste = node.args[0] if node.args else next((k.value for k in node.keywords if k.arg == "args"), None)
        if not isinstance(liste, (ast.List, ast.Tuple)):
            self.fund("fragen", node, "Befehlsliste aus Variable – nicht prüfbar")
            return
        els = liste.elts
        if not els or any(isinstance(e, ast.Starred) for e in els):
            self.fund("fragen", node, "Befehlsliste leer oder mit *-Element – nicht prüfbar")
            return
        prog = "python3" if _ist_sys_executable(els[0]) else _text(els[0])
        if prog is None:
            self.fund("fragen", node, "Programm ist kein Text-Literal")
            return
        w, rest = [prog], els[1:]
        if prog == "git" and rest and _text(rest[0]) == "-C":
            if len(rest) < 3 or _text(rest[2]) is None:
                self.fund("fragen", node, "git -C ohne Unterbefehl als Text-Literal")
                return
            rest = rest[2:]
        if rest:
            unter = _text(rest[0])
            if unter is None:
                self.fund("fragen", node, f"Unterbefehl von {prog} ist kein Text-Literal")
                return
            w.append(unter)
            for el in rest[1:]:
                t = self.element(el)
                if t is None:
                    self.fund("fragen", node, f"Element in `{shlex.join(w)} …` könnte eine Option einschleusen")
                    return
                w.append(t)
        stufe, grund = _befehl_stufe(self.cfg, w, self.cwd)
        if stufe != "ja":
            self.fund(stufe, node, grund)

    def aufruf(self, node: ast.Call):
        name = _aufruf_name(node.func)
        attr = node.func.attr if isinstance(node.func, ast.Attribute) else None
        if name in ("eval", "exec", "compile", "__import__"):
            self.fund("nein", node, f"{name}() verboten")
        elif name.startswith("os.") and OS_VERBOTEN.match(name[3:]):
            self.fund("nein", node, f"{name}() verboten (Shell, Löschen, Verschieben)")
        elif name in ("subprocess.getoutput", "subprocess.getstatusoutput"):
            self.fund("nein", node, f"{name}() führt eine Shell aus")
        elif name.startswith("subprocess.") and name[len("subprocess."):] in SUBPROCESS_AUFRUFE:
            self.befehl(node)
        elif name in ("os.makedirs", "os.mkdir") and node.args:
            self.schreiben(node.args[0], node)
        elif name == "open" or attr == "open":
            arg = (node.args[1] if len(node.args) > 1 else None) if name == "open" else (node.args[0] if node.args else None)
            modus = next((k.value for k in node.keywords if k.arg == "mode"), arg)
            m = "r" if modus is None else _text(modus)
            ziel = (node.args[0] if node.args else None) if name == "open" else node.func.value
            if m is None:
                self.fund("fragen", node, "Dateimodus kein Text-Literal")
            elif any(c in m for c in "wax+"):
                if ziel is None:
                    self.fund("fragen", node, "Schreibziel fehlt")
                else:
                    self.schreiben(ziel, node)
            elif ziel is not None:
                self.lesen(ziel, node)
        elif attr in METHODEN_VERBOTEN:
            self.fund("nein", node, f".{attr}() verboten (Löschen, Verschieben, Rechte)")
        elif attr in SCHREIB_METHODEN:
            self.schreiben(node.func.value, node)
        elif attr in ("read_text", "read_bytes"):
            self.lesen(node.func.value, node)

    def importe(self, node):
        if isinstance(node, ast.Import):
            for a in node.names:
                self.modul(a.name, node, a.asname)
            return
        mod = node.module or ""
        if node.level:
            self.fund("fragen", node, "relativer Import")
            return
        self.modul(mod, node, None)
        if self.importordner:  # V15b: `from ns import x` kann das Untermodul ns.x laden
            for a in node.names:
                if a.name != "*":
                    self.untermodul(f"{mod}.{a.name}", node)
        if mod in ("os", "subprocess"):
            for a in node.names:
                self.fund("nein" if mod == "os" and OS_VERBOTEN.match(a.name) else "fragen", node,
                          f"from {mod} import {a.name} – {mod} nur als {mod}.<name>(…) verwenden")

    def aufloesen(self, name: str, node) -> list[Path] | None:
        """V15b: Dateien des Imports in den Suchordnern; None = Befund schon gemeldet (nicht prüfbar, vertraut)."""
        dateien, grund = _py_modul_aufloesen(name, self.importordner, False, lambda p: _py_intern(self.cfg, p))
        if grund:
            self.fund("fragen", node, f"Import {name}: {grund} – nicht prüfbar")
            return None
        if v := _py_vertraut(self.cfg, dateien, f"import {name}"):
            self.fund(v[0][0], node, v[0][1].removeprefix("S06-CODE-MODE: "))
            return None
        return dateien

    def untermodul(self, name: str, node):
        """`from a import b`: lädt b als Untermodul, wenn es eines gibt – nur Schatten und vertraute Werkzeuge prüfen."""
        dateien = self.aufloesen(name, node)
        fremd = [d for d in dateien or [] if not _py_intern(self.cfg, d)]
        if fremd:
            self.fund("fragen", node, f"Import {name} lädt {fremd[0]} außerhalb des Projekts – nicht prüfbar")

    def modul(self, name: str, node, alias: str | None):
        kopf = name.split(".")[0]
        dateien = None
        if self.importordner:
            dateien = self.aufloesen(name, node)
            if dateien is None:
                return
        if kopf in NETZ_IMPORTE:
            self.fund("fragen", node, f"Netzzugriff (import {name})")
        elif kopf not in SKRIPT_IMPORTE:
            # v16 (#71): nur `python3 -c`; reiner Namespace (keine Datei) zählt nie als Projekt-Import
            if not (self.projektimport and dateien and all(ROOT in d.parents for d in dateien)):
                self.fund("fragen", node, f"Import {name} nicht in der Positivliste")
        elif fremd := [d for d in dateien or [] if not _py_intern(self.cfg, d)]:
            self.fund("fragen", node, f"Import {name} löst auf {fremd[0]} außerhalb des Projekts auf (Schatten-Modul) "
                                      "– nicht prüfbar")
        elif alias and kopf in ("os", "subprocess", "sys"):
            self.fund("fragen", node, f"import {name} as {alias} – nicht prüfbar")


def _befehl_stufe(cfg, w: list[str], cwd: str) -> tuple[str, str]:
    """Stufe eines aufgelösten Befehls aus einem Skript: verboten oder `bewerten` (Rolle skript) nein → nein,
    Positivliste → ja, sonst fragen. Die Positivliste überstimmt nie ein nein (z. B. Geheimnis in `git diff`)."""
    befehl = shlex.join(w)
    prog = w[0].rsplit("/", 1)[-1]
    ist_py = bool(PYTHON.match(prog))
    unter = w[1] if len(w) > 1 else ""
    stufe, gruende = bewerten(cfg, "skript", "Bash", {"command": befehl}, cwd)
    if stufe == "nein":
        return "nein", f"`{befehl}`: " + "; ".join(gruende)
    if prog in PROG_VERBOTEN:
        return "nein", f"`{befehl}`: {prog} im Skript verboten (Löschen bzw. Teams nur über die Schnittstellen)"
    if prog == "git" and unter in GIT_VERBOTEN:
        return "nein", f"`{befehl}`: git {unter} im Skript verboten"
    if prog == "git" and unter in GIT_LESEN:
        return "ja", ""
    if prog == "git" and unter == "branch":
        if any(x.split("=", 1)[0] in BRANCH_VERBOTEN for x in w[2:]):
            return "nein", f"`{befehl}`: Branch ändern im Skript verboten"
        if all(x.startswith("-") for x in w[2:]):
            return "ja", ""
    if prog == "gh" and unter == "pr":
        return "nein", f"`{befehl}`: gh pr im Skript verboten"
    if prog == "gh" and unter == "api":
        if any(GH_API_VERBOTEN.match(x) for x in w[2:]):
            return "nein", f"`{befehl}`: gh api nur lesend (ohne -X/--method/-f/-F/--input)"
        return "ja", ""
    if ist_py and len(w) > 2 and w[1].endswith("normen.py"):
        if w[2] in NORMEN_VERBOTEN:
            return "nein", f"`{befehl}`: normen.py {w[2]} im Skript verboten"
        if w[1].endswith("normen/normen.py") and w[2] == "pruefen":
            return "ja", ""
    if w == shlex.split(cfg["projekt"]["projekt"]["testbefehl"]):
        return "ja", ""
    return "fragen", f"`{befehl}` nicht in der Positivliste"


_MODULE_DYNAMISCH = {"os", "subprocess", "shutil", "builtins", "importlib", "sys", "pathlib", "socket", "urllib", "pty"}


def _gefaehrlicher_name(n: str) -> bool:
    """Name, der nur als direkter, geprüfter Aufruf vorkommen darf (eval, os.system, subprocess.run …)."""
    return (n in ("eval", "exec", "compile", "__import__")
            or (n.startswith("os.") and bool(OS_VERBOTEN.match(n[3:])))
            or (n.startswith("subprocess.") and n[len("subprocess."):] in (*SUBPROCESS_AUFRUFE, "getoutput", "getstatusoutput")))


def code_pruefen(cfg, quelltext: str, lauf: Path | None, cwd: str, name: str,
                 importordner: list[str] | None = None,
                 schattenordner: list[str] | None = None) -> tuple[str, list[str]]:
    """Quelltext per AST prüfen (S06): (ja|fragen|nein, Gründe). lauf=None → Inline-Code: jedes aufgelöste
    Schreibziel liegt außerhalb des Lauf-Ordners; __file__ ist dann nicht auflösbar. importordner (v16, #71): Suchordner
    wie sys.path des Aufrufs (`python3 -c`); ein Import, der dort auf Projektdateien auflöst, gilt wie
    `python3 projektdatei.py`. schattenordner (V15b): Suchordner nur für die Schatten-Prüfung, ohne diese Lockerung.
    In beiden Fällen: Auflösung außerhalb von Projekt/lesbar_extern (Schatten einer Positivlisten-Bibliothek) → fragen,
    auf ein vertrautes Werkzeug → nein."""
    try:
        baum = ast.parse(quelltext, name)
    except (SyntaxError, ValueError) as e:
        return "nein", [f"S06-CODE-MODE: {name} nicht prüfbar ({type(e).__name__}: {e})"]
    s = _Skript(cfg, baum, cwd, lauf, Path(name) if lauf is not None else None)
    s.importordner = importordner or schattenordner or []
    s.projektimport = bool(importordner)
    for node in ast.walk(baum):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            s.importe(node)
        elif isinstance(node, ast.Call):
            s.aufruf(node)
            if _aufruf_name(node.func) in ("getattr", "setattr", "delattr") and node.args:
                ziel, attr = node.args[0], node.args[1] if len(node.args) > 1 else None
                if isinstance(ziel, ast.Name) and ziel.id in _MODULE_DYNAMISCH:
                    s.fund("nein", node, f"{_aufruf_name(node.func)}() auf Modul {ziel.id} verboten (umgeht die Prüfung)")
                elif not (isinstance(attr, ast.Constant) and isinstance(attr.value, str)):
                    s.fund("fragen", node, f"{_aufruf_name(node.func)}() mit nicht statischem Namen")
    aufrufziele = {id(n.func) for n in ast.walk(baum) if isinstance(n, ast.Call)}
    for node in ast.walk(baum):  # `r = subprocess.run; r([...])`, `map(os.system, …)`: Referenz ohne direkten Aufruf
        if isinstance(node, (ast.Name, ast.Attribute)) and id(node) not in aufrufziele and _gefaehrlicher_name(_aufruf_name(node)):
            s.fund("nein", node, f"{_aufruf_name(node)} ohne direkten Aufruf (Alias/Weitergabe) verboten")
    if not s.funde:
        return "ja", []
    return max((f[0] for f in s.funde), key=lambda x: RANG[x]), [f[1] for f in s.funde]


def skript_pruefen(cfg, pfad: Path, cwd: str, schatten: list[str] | None = None) -> tuple[str, list[str]]:
    """Code-Mode-Skript per AST prüfen (S06): (ja|fragen|nein, Gründe). schatten (V15b): Suchordner für die
    Schatten-Prüfung der Importe; Standard ist der Ordner des Skripts (bei `python3 <datei>` erster Eintrag von sys.path)."""
    try:
        skript = Path(os.path.realpath(pfad))
        quelltext = skript.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError, ValueError) as e:
        return "nein", [f"S06-CODE-MODE: Skript nicht prüfbar ({type(e).__name__}: {e})"]
    return code_pruefen(cfg, quelltext, skript.parent, cwd, str(skript),
                        schattenordner=schatten if schatten is not None else [str(skript.parent)])


_PWD_RX = re.compile(r"\$(?:\{(PWD|OLDPWD)\}|(PWD|OLDPWD)\b)")


def _pwd_ersetzen(text: str, basis: str | None) -> str:
    """V15b: `$PWD` ist der Basisordner an dieser Stelle des Befehls (nicht der des Hooks); `$OLDPWD` und `$PWD` bei
    unbekannter Basis bleiben unaufgelöst."""
    return _PWD_RX.sub(lambda m: basis if (m.group(1) or m.group(2)) == "PWD" and basis is not None else _UNSICHER, text)


def _cd_basis(seg: str, basis: str | None, zuw: dict[str, str] | None = None) -> str | None:
    """Basisordner für relative Pfade im nächsten Teilbefehl: nach `cd <ordner>` dieser Ordner, sonst
    unverändert; None = unbekannt (cd ohne Argument, `cd -`, unaufgelöste Variable). zuw: sicher bekannte Zuweisungen
    aus vorangehenden Teilbefehlen (`D=/x; cd "$D"`)."""
    if basis is None:
        return None
    try:
        w = shlex.split(seg)
    except ValueError:
        return basis
    while w and w[0] in ("{", "("):  # `{ cd x; ./y; }`, `(cd x && ./y)`
        w = w[1:]
    i = _praefixe_ueberspringen(w)
    if i < len(w) and w[i] == "popd":
        return None
    if i >= len(w) or w[i] not in ("cd", "pushd"):
        return basis
    args = [a for a in w[i + 1:] if not a.startswith("-")]
    if not args:
        return None
    roh = os.path.expanduser(_var_ersetzen(_pwd_ersetzen(args[0], basis), zuw or {}))
    if "$" in roh:
        return None
    p = Path(roh)
    if not p.is_absolute():
        p = Path(basis) / p
    return os.path.normpath(str(p))


# Skriptaufruf in einem nicht zerlegbaren Teilbefehl (unbalanciertes Zitat): Interpreter oder Pfad mit /
_SKRIPT_AUFRUF_RX = re.compile(
    r"(^|\s)(\S*/)?(python3?(\.\d+)?|bash|sh|zsh|node|perl|ruby|source)(\s|$)"
    r"|(^|\s)\.(?=\s|$)"
    r"|(^|\s)[^\s;|&()]*/[^\s;|&()]*(\s|$)")


def _skript_pfad(wort: str, basis: str | None, zuw: dict[str, str] | None = None) -> tuple[Path | None, str | None]:
    """Skriptpfad aus einem Aufrufwort auflösen (Zuweisungen aus demselben Befehl, dann Umgebung; expanduser; relativ zur
    Basis; realpath); (None, grund) bei unaufgelöster Variable oder unbekannter Basis."""
    roh = os.path.expanduser(_var_ersetzen(wort, zuw or {}))
    if "$" in roh:
        return None, f"S06-CODE-MODE: Skriptpfad mit unaufgelöster Variable ({wort}) – nicht prüfbar"
    p = Path(roh)
    if not p.is_absolute():
        if basis is None:
            return None, f"S06-CODE-MODE: Skript {wort} relativ, aber Basisordner unbekannt (cd) – nicht prüfbar"
        p = Path(basis) / p
    return Path(os.path.realpath(p)), None


_CD_RX = re.compile(r"(^|[\s;&|({])(cd|pushd|popd)(\s|$)")


def _skript_gate(cfg, datei: Path, wort: str, cmd: str) -> list[tuple[str, str]] | None:
    """None → Datei ist prüf-relevant (außerhalb des Projekts und von lesbar_extern, vorhanden); sonst
    Befunde: im Projekt und unter [pfade].lesbar_extern keine, nicht vorhanden → fragen."""
    if datei == ROOT or ROOT in datei.parents:
        if not _vorhanden(datei) and (wort.endswith(".py") or _CD_RX.search(_maskiert(cmd))):
            # z. B. `pushd <anderswo> && ./x.sh`: relativ zur Basis falsch aufgelöst – nie als Projektskript durchlassen
            # (ohne cd im Befehl: z. B. `python3 -m venv .venv && .venv/bin/pip …` legt das Ziel erst an)
            return [("fragen", f"S06-CODE-MODE: Skript {wort} nicht gefunden (cd im Befehl?) – nicht prüfbar")]
        return []  # Projektskripte wie bisher
    if any(datei == q or q in datei.parents for q in _lesbar_extern(cfg)):
        return []
    if not _vorhanden(datei):
        return [("fragen", f"S06-CODE-MODE: Skript {wort} nicht gefunden – nicht prüfbar")]
    return None


def _skript_geschrieben(wort: str, datei: Path, cmd: str, cwd: str) -> tuple[str, str] | None:
    """Befund, wenn das Skript zugleich Schreibziel des ganzen Befehls ist (oder Ziele nicht zerlegbar)."""
    echt = _echt(datei)
    for z in _schreibziele(cmd, cwd):
        if z is None or _echt(z) == echt:  # V15b (Nr. 2): `> Evil.py` ist auf macOS dieselbe Datei wie evil.py
            return ("fragen", f"S06-CODE-MODE: Skript {wort} wird im selben Befehl geschrieben – Inhalt nicht prüfbar")
    return None


def _shell_datei_bewerten(cfg, datei: Path, wort: str, cmd: str, cwd: str, rolle: str, tiefe: int,
                          basis: str | None) -> list[tuple[str, str]]:
    """Shell-Skriptdatei außerhalb des Projekts: Inhalt (ohne Shebang und reine Kommentarzeilen) als einen
    Befehl rekursiv bewerten; Gründe mit dem Dateinamen voranstellen."""
    g = _skript_geschrieben(wort, datei, cmd, cwd)
    if g:
        return [g]
    try:
        inhalt = datei.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError, ValueError) as e:
        return [("nein", f"S06-CODE-MODE: Skript nicht prüfbar ({type(e).__name__}: {e})")]
    zeilen = inhalt.split("\n")
    if zeilen and zeilen[0].startswith("#!"):
        zeilen = zeilen[1:]
    inhalt = "\n".join(z for z in zeilen if not z.lstrip().startswith("#"))
    if tiefe >= 3:
        return [("fragen", "S06-CODE-MODE: Skript-Verschachtelung zu tief – nicht prüfbar")]
    stufe, gruende = bewerten(cfg, rolle, "Bash", {"command": inhalt}, basis or cwd, _tiefe=tiefe + 1)  # Skript läuft im Ordner nach cd
    return [] if stufe == "ja" else [(stufe, f"{datei.name}: {g}") for g in gruende]


_PY_ENDUNGEN = tuple(importlib.machinery.all_suffixes())  # .py, Erweiterungen (.so …), Bytecode (.pyc)
_PY_ANDERE = tuple(s for s in _PY_ENDUNGEN if s != ".py")
# Module der Standardbibliothek, die weiteren Code ausführen (Argument, Datei, Modul) – nicht auflösbar → fragen (V15b, Nr. 7)
_PY_STARTER = {"timeit", "cProfile", "profile", "trace", "pdb", "runpy"}


def _py_finde(name: str, suchpfad: list, intern) -> tuple[str, Path | None, list[Path], str | None]:
    """Ein Namensteil wie PathFinder/FileFinder: je Ordner zuerst Paket (`name/__init__`), dann Modul (`name.py`);
    Ordner ohne `__init__` sind Namespace-Teile, ein späteres Paket oder Modul gewinnt.
    → (art: paket|modul|namespace|fehlt, Datei, Namespace-/Paketordner, Grund für „nicht prüfbar“).
    intern(pfad): Projekt oder lesbar_extern – dort gelten andere Importformen (.so, .pyc, zip) nicht als Befund."""
    portionen: list[Path] = []
    for d in suchpfad:
        dp = Path(d)
        if _vorhanden(dp, "is_file"):
            if intern(dp):
                continue
            return "fehlt", None, [], f"Eintrag {d} im Suchpfad ist eine Datei (zip/pyz)"
        if not _vorhanden(dp, "is_dir"):
            continue
        p = dp / name
        if _vorhanden(p, "is_dir"):
            anders = [p / ("__init__" + s) for s in _PY_ANDERE if _vorhanden(p / ("__init__" + s), "is_file")]
            if anders and not intern(anders[0]):
                return "fehlt", None, [], f"Paket {p} mit {anders[0].name} (nur .py prüfbar)"
            if _vorhanden(p / "__init__.py", "is_file"):
                return "paket", p / "__init__.py", [p], None
            portionen.append(p)
        anders = [dp / (name + s) for s in _PY_ANDERE if _vorhanden(dp / (name + s), "is_file")]
        if anders and not intern(anders[0]):
            return "fehlt", None, [], f"Modul {anders[0]} (nur .py prüfbar)"
        if _vorhanden(dp / (name + ".py"), "is_file"):
            return "modul", dp / (name + ".py"), [], None
    return ("namespace" if portionen else "fehlt"), None, portionen, None


def _py_modul_aufloesen(modul: str, ordner: list[str], als_main: bool, intern=None) -> tuple[list[Path], str | None]:
    """V15b: Dateien, die Python für `import modul` bzw. `python3 -m modul` (als_main) aus den Ordnern ausführt, in
    Ausführungsreihenfolge: alle `__init__.py` auf dem Weg (`a/__init__.py` vor `a/b.py`), bei `-m` eines Pakets zuletzt
    `__main__.py`. Leere Liste = in den Ordnern nicht vorhanden (installiert/Standardbibliothek) oder reiner Namespace.
    Zweiter Wert: Grund, warum nicht prüfbar (andere Importform außerhalb von Projekt/lesbar_extern)."""
    intern = intern or (lambda p: False)
    dateien: list[Path] = []
    suchpfad: list = list(ordner)
    teile = modul.split(".") + (["__main__"] if als_main else [])
    for teil in teile:
        art, datei, portionen, grund = _py_finde(teil, suchpfad, intern)
        if grund:
            return dateien, grund
        if datei is not None:
            dateien.append(_echt(datei))
        if art in ("fehlt", "modul"):
            break
        suchpfad = portionen
    return dateien, None


def _py_intern(cfg, p: Path) -> bool:
    """Datei/Ordner im Projekt oder unter [pfade].lesbar_extern (dort keine S06-Prüfung von Skripten)."""
    p = _echt(p)
    return p == ROOT or ROOT in p.parents or any(p == q or q in p.parents for q in _lesbar_extern(cfg))


def _py_vertraut(cfg, dateien: list[Path], wort: str) -> list[tuple[str, str]]:
    """V15b (Punkt 10): Auflösung auf ein vertrautes Werkzeug → nein für alle Rollen (nur direkt aufrufen)."""
    liste = _vertraut(cfg)
    for d in dateien:
        if _echt(d) in liste:
            return [("nein", f"S06-CODE-MODE: vertrautes Werkzeug {d.name} nur direkt aufrufen, nicht über {wort}")]
    return []


def _py_kandidat_geschrieben(cfg, koepfe: list[str], ordner: list[str], cmd: str, cwd: str) -> tuple[str, str] | None:
    """V15b (Nr. 1, 2): wird im selben Befehl in einem Suchordner außerhalb von Projekt/lesbar_extern eine importierbare
    Datei (`d/<name><Endung>`, also auch Importe der geprüften Dateien) oder etwas im Paketordner `d/<kopf>/` geschrieben
    (Vergleich ohne Groß-/Kleinschreibung) → fragen. Unzerlegbares Schreibziel → fragen, wenn ein solcher Suchordner
    beteiligt ist. `> pytest.log` ist kein Kandidat."""
    fremd = [str(_echt(d)).casefold() for d in ordner if not _py_intern(cfg, Path(d))]
    if not fremd:
        return None
    for z in _schreibziele(cmd, cwd):
        if z is None:
            return ("fragen", "S06-CODE-MODE: Schreibziel nicht auflösbar, Python-Suchordner außerhalb des Projekts – "
                              "Modul nicht prüfbar")
        ze = str(_echt(z)).casefold()
        eltern, _, name = ze.rpartition("/")
        for d in fremd:
            if (eltern == d and name.endswith(tuple(s.casefold() for s in _PY_ENDUNGEN))) \
                    or any(ze.startswith(f"{d}/{kopf.casefold()}/") for kopf in koepfe):
                return ("fragen", f"S06-CODE-MODE: Python-Modul {z} wird im selben Befehl geschrieben – nicht prüfbar")
    return None


def _py_suchordner(basis: str | None, zuw: dict[str, str]) -> list[str] | str:
    """Suchordner von `python3 -c`/`-m` wie sys.path: Basisordner, dann PYTHONPATH (Präfix, Zuweisung, Umgebung;
    Variablen wie `$PWD` aufgelöst); Text = Grund, warum nicht bestimmbar."""
    pp = zuw["PYTHONPATH"] if "PYTHONPATH" in zuw else os.environ.get("PYTHONPATH", "")
    pp = _var_ersetzen(pp, zuw) if pp != _UNSICHER else pp
    if "$" in pp:
        return "PYTHONPATH unaufgelöst"
    if basis is None:
        return "Basisordner unbekannt (cd)"
    return [basis] + [os.path.join(basis, os.path.expanduser(p)) for p in pp.split(os.pathsep) if p]


def _python_m(cfg, modul: str, cmd: str, cwd: str, basis: str | None, zuw: dict[str, str]) -> list[tuple[str, str]]:
    """`python3 -m MODUL` (v16, #71; V15b): Modul aus Basisordner und PYTHONPATH (Reihenfolge wie Python) auflösen; jede
    ausgeführte Datei außerhalb von Projekt/lesbar_extern per AST prüfen wie `python3 <datei>.py` (mit Schatten-Prüfung
    ihrer Importe). Nicht gefunden = installiertes Modul (pytest, venv, pip) – erlaubt, außer Code-Starter."""
    wort = f"-m {modul}"
    ordner = _py_suchordner(basis, zuw)
    if isinstance(ordner, str):
        return [("fragen", f"S06-CODE-MODE: python3 {wort}: {ordner} – nicht prüfbar")]
    dateien, grund = _py_modul_aufloesen(modul, ordner, True, lambda p: _py_intern(cfg, p))
    if grund:
        return [("fragen", f"S06-CODE-MODE: python3 {wort}: {grund} – nicht prüfbar")]
    if v := _py_vertraut(cfg, dateien, f"python3 {wort}"):
        return v
    if g := _py_kandidat_geschrieben(cfg, [modul.split(".")[0]], ordner, cmd, cwd):
        return [g]
    if not dateien:
        if modul.split(".")[0] in _PY_STARTER:
            return [("fragen", f"S06-CODE-MODE: python3 {wort} führt weiteren Code aus (Argument, Datei) – nicht prüfbar")]
        return []
    aus: list[tuple[str, str]] = []
    for datei in dateien:
        gate = _skript_gate(cfg, datei, wort, cmd)
        aus += gate if gate is not None else _python_datei_bewerten(cfg, datei, wort, cmd, cwd, ordner)
    return aus


def _python_datei_bewerten(cfg, datei: Path, wort: str, cmd: str, cwd: str,
                           schatten: list[str] | None = None) -> list[tuple[str, str]]:
    """Python-Skriptdatei außerhalb des Projekts per AST prüfen (wie `python3 <datei>.py`); schatten: Suchordner des
    Aufrufs (Standard: Ordner der Datei) für die Schatten-Prüfung der Importe."""
    g = _skript_geschrieben(wort, datei, cmd, cwd)
    if g:
        return [g]
    ordner = schatten if schatten is not None else [str(datei.parent)]
    if g := _py_kandidat_geschrieben(cfg, [], ordner, cmd, cwd):  # V15b: Schatten-Modul im selben Befehl geschrieben
        return [g]
    stufe, gruende = skript_pruefen(cfg, datei, cwd, ordner)
    return [] if stufe == "ja" else [(stufe, g) for g in gruende]


def _skript_datei_arg(cfg, wort: str, cmd: str, cwd: str, rolle: str, tiefe: int, basis: str | None,
                       aktion: str, prog: str = "", zuw: dict[str, str] | None = None) -> list[tuple[str, str]]:
    """Datei-Argument eines Aufrufs (python/bash|sh|zsh/source/. sowie node|perl|ruby) außerhalb des Projekts
    prüfen. aktion: "python" (per AST), "shell" (Inhalt als ein Befehl), "fragen" (nicht prüfbar)."""
    datei, grund = _skript_pfad(wort, basis, zuw)
    if grund:
        return [("fragen", grund)]
    if _echt(datei) in _vertraut(cfg):  # v15 (#87): sonst ginge `bash|python3 <werkzeug> <verboten>` an der Unterbefehl-Liste vorbei
        return [("nein", f"S06-CODE-MODE: vertrautes Werkzeug {wort} nur direkt aufrufen, nicht über {prog or aktion}")]
    gate = _skript_gate(cfg, datei, wort, cmd)
    if gate is not None:
        return gate
    if aktion == "python":
        return _python_datei_bewerten(cfg, datei, wort, cmd, cwd)
    if aktion == "shell":
        return _shell_datei_bewerten(cfg, datei, wort, cmd, cwd, rolle, tiefe, basis)
    return [("fragen", f"S06-CODE-MODE: {prog}-Skript außerhalb des Projekts – nicht prüfbar")]


def _vertraut(cfg) -> dict[Path, set[str]]:
    """v15 (#87): [werkzeuge].vertraut aus projekt.toml → {realpath des Werkzeugs: freigegebene Unterbefehle}.
    Fehlerhafte Einträge brechen ab (der Hook sperrt dann mit der Meldung, fail-closed)."""
    aus: dict[Path, set[str]] = {}
    for e in cfg["projekt"].get("werkzeuge", {}).get("vertraut", []):
        if not (isinstance(e, dict) and isinstance(e.get("pfad"), str) and isinstance(e.get("unterbefehle"), list)
                and all(isinstance(u, str) and u for u in e["unterbefehle"])):
            raise ValueError(f"[werkzeuge].vertraut: Eintrag {e!r} braucht pfad (Text) und unterbefehle (Liste von Texten)")
        aus[_echt(os.path.expanduser(os.path.expandvars(e["pfad"])))] = set(e["unterbefehle"])  # V15b: Schreibweise der Platte
    return aus


def _vertraut_bewerten(cfg, w: list[str], i: int, cmd: str, cwd: str, basis: str | None,
                       zuweisungen: dict[str, str] | None) -> list[tuple[str, str]] | None:
    """v15 (#87): Aufruf eines vertrauten Werkzeugs (direkter Pfad oder Name aus $PATH) als Befehl bewerten statt per AST:
    freigegebener Unterbefehl (erstes Wort, wörtlich) → keine Befunde; jeder andere oder fehlende → nein.
    None = kein vertrautes Werkzeug."""
    liste = _vertraut(cfg)
    if not liste:
        return None
    if "/" in w[i]:
        datei, grund = _skript_pfad(w[i], basis, zuweisungen)
        if grund:
            return None
    else:
        gefunden = shutil.which(w[i])
        if gefunden is None:
            return None
        datei = Path(os.path.realpath(gefunden))
    datei = _echt(datei)  # V15b: `./WP.py` ist auf macOS dieselbe Datei wie wp.py
    if datei not in liste:
        return None
    unter = w[i + 1] if i + 1 < len(w) else ""
    if not unter or "$" in unter or unter.startswith("-") or unter not in liste[datei]:
        return [("nein", f"S06-CODE-MODE: Unterbefehl `{unter or '(keiner)'}` von {w[i]} nicht freigegeben "
                         f"([werkzeuge].vertraut: {', '.join(sorted(liste[datei]))})")]
    g = _skript_geschrieben(w[i], datei, cmd, cwd)
    return [g] if g else []


def _skript_im_befehl(cfg, seg: str, pos: int, text: str, cwd: str, rolle: str, tiefe: int = 0,
                       basis: str | None = None, zuweisungen: dict[str, str] | None = None,
                       voll: str | None = None) -> list[tuple[str, str]]:
    """Inline-Code und Skriptdateien im Teilbefehl seg (Heredoc-Rumpf aus text), nur für
    Dateien außerhalb des Projekts und außerhalb von [pfade].lesbar_extern: `python3 … <datei>` (mit und ohne
    .py-Endung, per AST), `python3 -c CODE`, `python3 - <<HEREDOC` (Rumpf per AST), `bash|sh|zsh -c CODE`
    (rekursiv bewertet), `bash|sh|zsh|source|. <datei>` (Inhalt als ein Befehl), `node|perl|ruby <datei>`
    (fragen) und direkte Pfadaufrufe (`/tmp/x.sh`, `./x.sh`: Shebang-Interpreter bzw. Textdatei als Skript).
    text ist der Befehlstext der Ebene, in dem pos gilt (nur aus_pipe und _heredoc_rumpf); voll der
    ganze Befehl für alles, was im selben Befehl geschrieben wird – v19 (S06-ERS).
    Liefert Befunde (stufe, grund)."""
    if voll is None:
        voll = text
    try:
        w = shlex.split(seg)
    except ValueError:  # z. B. `python3 x.py "a|b"`: unbalanciertes Zitat – nie ungeprüft durchlassen
        if _SKRIPT_AUFRUF_RX.search(seg):
            return [("fragen", "S06-CODE-MODE: Aufruf nicht zerlegbar (Zitat mit ;, & oder |) – Skript nicht prüfbar")]
        return []
    i = _praefixe_ueberspringen(w)  # NAME=wert, time, env …, nice, nohup, command vor dem Interpreter
    if i >= len(w):
        return []
    if _VAR_RX.search(w[i]) or "$(" in w[i]:  # v15 (#87): Befehl über Variable (`B=/x/werkzeug; $B …`) – auflösen wie geschrieben, sonst nicht prüfbar
        wort = _var_ersetzen(w[i], zuweisungen or {})
        if "$" in wort:
            return [("fragen", f"S06-CODE-MODE: Befehl über unaufgelöste Variable ({w[i]}) – nicht prüfbar")]
        w = w[:i] + [wort] + w[i + 1:]
    if (v := _vertraut_bewerten(cfg, w, i, voll, cwd, basis, zuweisungen)) is not None:
        if rolle != "claude":  # V15b (Punkt 10, Entscheidung der Inhaberin 22.11.): Freigabe gilt nur Claude
            return [("nein", f"S06-CODE-MODE: vertrautes Werkzeug {w[i]} ist nur für die Rolle claude freigegeben")]
        return v
    prog = w[i].rsplit("/", 1)[-1]
    # Variablen im Inline-Code: Zuweisungen aus vorangehenden Teilbefehlen und Präfixen (`X=… python3 -c "$X"`), dann Umgebung
    zuw = dict(zuweisungen or {})
    zuw.update(t.split("=", 1) for t in w[:i] if _PRAEFIX_ZUWEISUNG.fullmatch(t))

    def variablen(code: str, ersatz: str | None) -> str:
        def wert(m) -> str:
            name = m.group(1) or m.group(2)
            if zuw.get(name) == _UNSICHER:  # mehrfach zugewiesen: wie unbekannt (nie Umgebung, nie Platzhalter in den Code)
                return ersatz or m.group(0)
            return zuw.get(name, os.environ.get(name, ersatz or m.group(0)))
        return _VAR_RX.sub(wert, code)
    rest = w[i + 1:]
    if prog.casefold() == "normen.py" and (t := _team_normen(cfg, rolle, variablen(rest[0], None) if rest else None)):
        return t  # v17: `./normen/normen.py auftrag` durch ein Team
    vorher = _maskiert(text)[:pos].rstrip()
    aus_pipe = (vorher.endswith("|") and not vorher.endswith("||")) or vorher.endswith("|&")  # auch zsh/bash `|&`

    def stdin(j: int) -> list[tuple[str, str]] | None:
        """Interpreter ohne Skriptdatei an Stelle j: Code aus Pipe, `<` oder /dev/stdin → fragen; None = Datei folgt."""
        if j < len(rest) and not (rest[j].startswith("<") or rest[j] in ("-", "/dev/stdin")):
            return None
        if aus_pipe or j < len(rest):
            return [("fragen", f"S06-CODE-MODE: {prog} liest Code von stdin (Pipe, < oder /dev/stdin) – nicht prüfbar")]
        return []

    if PYTHON.match(prog):
        def inline(code: str, art: str) -> list[tuple[str, str]]:
            ordner = _py_suchordner(basis, zuw)  # v16 (#71): Import einer Projektdatei wie `python3 projektdatei.py`
            stufe, gruende = code_pruefen(cfg, code, None, cwd, f"Inline-Code ({prog} {art})",
                                          ordner if isinstance(ordner, list) else None)
            aus = [] if stufe == "ja" else [(stufe, g) for g in gruende]
            try:
                koepfe = [n.split(".")[0] for k in ast.walk(ast.parse(code)) if isinstance(k, (ast.Import, ast.ImportFrom))
                          for n in ([a.name for a in k.names] if isinstance(k, ast.Import) else [k.module or ""]) if n]
            except (SyntaxError, ValueError):
                koepfe = []  # Syntaxfehler meldet code_pruefen („nein“)
            if not isinstance(ordner, list):  # V15b: ohne Suchpfad keine Schatten-Prüfung – wie bei -m nicht prüfbar
                if koepfe:
                    aus.append(("fragen", f"S06-CODE-MODE: {prog} {art} mit Import: {ordner} – nicht prüfbar"))
            elif g := _py_kandidat_geschrieben(cfg, koepfe, ordner, voll, cwd):  # V15b (Nr. 1): im selben Befehl geschrieben
                aus.append(g)
            return aus

        def heredoc(art: str) -> list[tuple[str, str]]:
            rumpf = _heredoc_rumpf(text, pos)
            if rumpf is None:
                return [("fragen", "S06-CODE-MODE: Heredoc-Rumpf nicht eindeutig erkennbar – nicht prüfbar")]
            return inline(rumpf, art)

        j = 0
        while j < len(rest):
            a = rest[j]
            if a == "-":
                if not _heredocs(seg):
                    return [("fragen", "S06-CODE-MODE: `python3 -` liest Code von stdin – nicht prüfbar")]
                return heredoc("- <<Heredoc")
            if a.startswith("--") or not a.startswith("-"):
                if a.startswith("--"):
                    j += 1
                    continue
                break
            for k, c in enumerate(a[1:], 1):  # Optionsgruppe wie -Bc, -IXdev, -W error
                if c == "m":
                    modul = a[k + 1:] or (rest[j + 1] if j + 1 < len(rest) else "")
                    modul = variablen(modul, None)
                    if modul.casefold() in ("normen.normen", "normen"):  # v17: `python3 -m normen.normen auftrag`
                        nach = rest[j + (1 if a[k + 1:] else 2):]
                        if t := _team_normen(cfg, rolle, variablen(nach[0], None) if nach else None):
                            return t
                    if not re.fullmatch(r"[A-Za-z_][\w.]*", modul):
                        return [("fragen", f"S06-CODE-MODE: python3 -m mit unklarem Modulnamen ({modul or 'leer'}) – nicht prüfbar")]
                    return _python_m(cfg, modul, voll, cwd, basis, zuw)
                if c == "c":
                    code = a[k + 1:] or (rest[j + 1] if j + 1 < len(rest) else None)
                    if code is None:
                        return [("fragen", "S06-CODE-MODE: python3 -c ohne Code – nicht prüfbar")]
                    code = variablen(code, "NORMENVAR")  # unbekannt: Platzhalter – in Strings harmlos, als Code nicht prüfbar
                    try:
                        baum = ast.parse(code)
                    except (SyntaxError, ValueError):
                        return inline(code, "-c")  # code_pruefen meldet den Syntaxfehler („nein“)
                    if any(isinstance(n, ast.Name) and n.id == "NORMENVAR" for n in ast.walk(baum)):
                        return [("fragen", "S06-CODE-MODE: python3 -c mit unbekannter Variable als Code – nicht prüfbar")]
                    return inline(code, "-c")
                if c in "XW":
                    j += 0 if a[k + 1:] else 1
                    break
            j += 1
        if (j >= len(rest) or rest[j].startswith("<") or rest[j] == "/dev/stdin") and _heredocs(seg):
            return heredoc("<<Heredoc")  # `python3 <<PY` / `python3 /dev/stdin <<PY`: Rumpf ist Code wie bei `-`
        if (b := stdin(j)) is not None:
            return b
        if variablen(rest[j], None).rsplit("/", 1)[-1].casefold() == "normen.py":  # v17: Team ruft normen.py auf
            if t := _team_normen(cfg, rolle, variablen(rest[j + 1], None) if j + 1 < len(rest) else None):
                return t
        return _skript_datei_arg(cfg, rest[j], voll, cwd, rolle, tiefe, basis, "python", zuw=zuweisungen)
    if prog in ("bash", "sh", "zsh"):
        j, mit_c = 0, False  # Optionen vor Code/Datei: -c, -lc, -e -c, -o name …
        while j < len(rest) and rest[j].startswith("-") and rest[j] not in ("-", "--"):
            mit_c = mit_c or (not rest[j].startswith("--") and "c" in rest[j][1:])
            j += 2 if rest[j] in ("-o", "-O") else 1
        if mit_c:  # -c: Inline-Code wie bisher (G4-A-Weg)
            if j >= len(rest):
                return [("fragen", f"S06-CODE-MODE: {prog} -c ohne Code – nicht prüfbar")]
            if tiefe >= 3:
                return [("fragen", "S06-CODE-MODE: -c-Verschachtelung zu tief – nicht prüfbar")]
            code = variablen(rest[j], None)
            if any(s.strip().startswith("$") for s in _segmente(code)):
                return [("fragen", f"S06-CODE-MODE: {prog} -c mit unbekannter Variable als Befehl – nicht prüfbar")]
            stufe, gruende = bewerten(cfg, rolle, "Bash", {"command": code}, cwd, _tiefe=tiefe + 1)
            return [] if stufe == "ja" else [(stufe, g) for g in gruende]
        if j < len(rest) and rest[j] == "--":
            j += 1
        if _heredocs(seg) and (j >= len(rest) or rest[j].startswith("<")):
            return []  # `bash <<EOF`: Rumpf bleibt im Befehl und wird zeilenweise geprüft
        if (b := stdin(j)) is not None:
            return b
        return _skript_datei_arg(cfg, rest[j], voll, cwd, rolle, tiefe, basis, "shell", zuw=zuweisungen)
    if prog in ("source", "."):
        if rest and rest[0].startswith("-") and rest[0] != "-":
            return []
        if (b := stdin(0)) is not None:
            return b
        return _skript_datei_arg(cfg, rest[0], voll, cwd, rolle, tiefe, basis, "shell", zuw=zuweisungen)
    if prog in ("node", "perl", "ruby"):
        j = 0  # Optionen; -e/-p CODE ist Inline-Code ohne Parser → fragen
        while j < len(rest) and rest[j].startswith("-") and rest[j] != "-":
            if rest[j] in ("-e", "-p", "-E", "--eval", "--print") or (rest[j][1:2] != "-" and "e" in rest[j][1:]):
                return [("fragen", f"S06-CODE-MODE: {prog} mit Inline-Code (-e) – nicht prüfbar")]
            j += 1
        b = stdin(j)
        if _heredocs(seg) or b:
            return [("fragen", f"S06-CODE-MODE: {prog} liest Code von stdin oder Heredoc – nicht prüfbar")]
        if b is not None:
            return []  # interaktiv ohne Eingabe
        return _skript_datei_arg(cfg, rest[j], voll, cwd, rolle, tiefe, basis, "fragen", prog, zuw=zuweisungen)
    if "/" in w[i]:  # direkter Aufruf über einen Pfad: /tmp/x.sh, ./x.sh, $RUN/x …
        expandiert = os.path.expanduser(w[i])  # v19 (S06-ERS): umbenannt – `voll` ist jetzt der ganze Befehl
        if os.path.isabs(expandiert) and os.path.dirname(os.path.normpath(expandiert)) in {
                os.path.normpath(d) for d in os.environ.get("PATH", "").split(os.pathsep) if os.path.isabs(d)}:
            return []  # installiertes Werkzeug aus $PATH (/opt/homebrew/bin/brew) – wie der Aufruf ohne Pfad
        datei, grund = _skript_pfad(w[i], basis, zuweisungen)
        if grund:
            return [("fragen", grund)]
        gate = _skript_gate(cfg, datei, w[i], voll)
        if gate is not None:
            return gate
        g = _skript_geschrieben(w[i], datei, voll, cwd)
        if g:
            return [g]
        try:
            with datei.open("rb") as f:
                kopf = f.read(4096)
        except OSError as e:
            return [("nein", f"S06-CODE-MODE: Skript nicht prüfbar ({type(e).__name__}: {e})")]
        if not kopf.startswith(b"#!"):
            if b"\x00" in kopf:
                return []  # Binärdatei (z. B. /usr/bin/git, /bin/ls) – wie bisher
            return _shell_datei_bewerten(cfg, datei, w[i], voll, cwd, rolle, tiefe, basis)  # Text ohne Shebang: sh-Skript
        worte = kopf.split(b"\n", 1)[0][2:].decode("utf-8", "replace").split()
        if not worte:
            return _shell_datei_bewerten(cfg, datei, w[i], voll, cwd, rolle, tiefe, basis)
        interp = worte[0].rsplit("/", 1)[-1]
        if interp == "env" and len(worte) > 1:  # #!/usr/bin/env python3 …: nächses Wort ist der Interpreter
            interp = worte[1].rsplit("/", 1)[-1]
        if PYTHON.match(interp):
            stufe, gruende = skript_pruefen(cfg, datei, cwd)
            return [] if stufe == "ja" else [(stufe, g) for g in gruende]
        if interp in ("bash", "sh", "zsh"):
            return _shell_datei_bewerten(cfg, datei, w[i], voll, cwd, rolle, tiefe, basis)
        return [("fragen", f"S06-CODE-MODE: {interp}-Skript außerhalb des Projekts – nicht prüfbar")]
    return []


# ---------------------------------------------------------------- G5: Datenschutz vor vibe/agy (Prompt vor dem Start prüfen)
_TEAM_RX = re.compile(r"(^|[\s;&|(])(\S*/)?(vibe|agy)(\s|$)")
_CAT_PROMPT_RX = re.compile(r"^\$\(\s*cat\s+(\S+)\s*\)$")
_PFADWORT_RX = re.compile(r"[\w.~$-]*/[\w./~$*-]*")
_WORT_ENDE = '.,;:!?)]}"\'`'
_GEHEIM_INHALT = [
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), "Private Key"),
    (re.compile(r"ghp_[A-Za-z0-9]{30,}"), "GitHub-Token ghp_…"),
    (re.compile(r"github_pat_\w{20,}"), "GitHub-PAT github_pat_…"),
    (re.compile(r"sk-[A-Za-z0-9_-]{20,}"), "API-Schlüssel sk-…"),
    (re.compile(r"AKIA[0-9A-Z]{16}"), "AWS-Schlüssel AKIA…"),
    (re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}"), "Slack-Token xox…"),
    (re.compile(r"AIza[0-9A-Za-z_-]{35}"), "Google-API-Schlüssel AIza…"),
]
_PFLICHT_ROLLEN = ("mistral-team", "gemini-analyst")


def _zuweisungen_aus_seg(seg: str) -> dict[str, str]:
    """Zuweisungen eines Teilbefehls, der ausschließlich aus Zuweisungen besteht (RUN=/x, RUN=\"/x\", export RUN=/x);
    Wert ohne Anführungszeichen (shlex.split)."""
    try:
        w = shlex.split(seg)
    except ValueError:
        return {}
    if w and w[0] == "export":
        w = w[1:]
    if not w or not all(_PRAEFIX_ZUWEISUNG.fullmatch(t) for t in w):
        return {}
    return {t.split("=", 1)[0]: t.split("=", 1)[1] for t in w}


def _var_ersetzen(text: str, zuweisungen: dict[str, str]) -> str:
    """$VAR/${VAR} ersetzen: zuerst Zuweisungen aus vorangehenden Teilbefehlen, dann os.environ (expandvars);
    Unbekannte bleiben als $VAR stehen."""

    def rep(m):
        return zuweisungen.get(m.group(1) or m.group(2), m.group(0))

    return os.path.expandvars(_VAR_RX.sub(rep, text))


def _prompt_wort(wort: str, basis: str | None) -> str:
    """Pfadartiges Wort für den Glob-Vergleich normalisieren: Satzzeichen am Ende weg, ./ weg,
    absolut unter ROOT/basis → relativ zum Projekt."""
    w = wort.rstrip(_WORT_ENDE)
    if w.startswith("./"):
        w = w[2:]
    if w.startswith("/"):
        p = _echt(w)  # V15b Nr. 20: Schreibweise wie auf der Platte (wie #74)
        for wurzel in [_echt(ROOT)] + ([_echt(basis)] if basis else []):
            try:
                return p.relative_to(wurzel).as_posix()
            except ValueError:
                continue
    return w


def _prompt_inhalt_pruefen(cfg: dict, werkzeug: str, text: str, basis: str | None) -> list[tuple[str, str]]:
    """G5: Prompt-Text prüfen – zuerst den Pflichtblock (auftrag_zeilen beider Team-Rollen) zeilenweise entfernen,
    dann im Rest Sperrpfade, Geheimnis-Inhalte, Geheimnis-Pfade (nur agy) und Forschungsdaten suchen."""
    pf = cfg["projekt"].get("pfade", {})
    pflicht: set[str] = set()
    for r in _PFLICHT_ROLLEN:
        if r in cfg["rollen"]:
            pflicht.update(z.strip() for z in auftrag_zeilen(cfg, r, []))
    rest = "\n".join(z for z in text.split("\n") if z.strip() not in pflicht)
    gesperrt = [s for s in pf.get("gesperrt", []) if s]
    geheimnisse = pf.get("geheimnisse", [])
    forsch = pf.get("forschungsdaten", [])
    team = "mistral-team" if werkzeug == "vibe" else "gemini-analyst"
    gruende: list[tuple[str, str]] = []
    for z in rest.split("\n"):
        for s in gesperrt:
            if re.search(r"(^|[\s`\"'(/])" + re.escape(s), z, re.IGNORECASE):
                gruende.append(("nein", f"N06-NUR-ERLAUBTE-PFADE: Auftrag nennt gesperrten Pfad {s}"))
        for rx, art in _GEHEIM_INHALT:
            if rx.search(z):
                gruende.append(("nein", f"N03-KEINE-GEHEIMNISSE: Auftrag enthält ein Geheimnis ({art})"))
        worte = [m.group(0) for m in _PFADWORT_RX.finditer(z)]
        for wort in worte:
            w = wort.rstrip(_WORT_ENDE)
            if not w:
                continue
            name = w.rsplit("/", 1)[-1]
            if werkzeug == "agy" and _geheim(name, pf):
                gruende.append(("nein", f"N03-KEINE-GEHEIMNISSE: Auftrag an agy nennt Geheimnis-Datei {w}"))
        for eintrag in forsch:
            if not eintrag:
                continue
            treffer = False
            if "/" in eintrag or "*" in eintrag:
                praefix = eintrag.split("*", 1)[0].rstrip("/")
                for wort in worte:
                    w = _prompt_wort(wort, basis).casefold()  # V15b Nr. 20: ohne Groß-/Kleinschreibung (sichere Richtung)
                    if fnmatch.fnmatchcase(w, eintrag.casefold()) or (praefix and w.rstrip("/") == praefix.casefold()):
                        treffer = True
                        break
            elif eintrag.lower() in rest.lower():
                treffer = True
            if treffer:
                stufe = "nein" if werkzeug == "agy" else "fragen"
                gruende.append((stufe, f"N06-NUR-ERLAUBTE-PFADE: Auftrag enthält Forschungsdaten ({eintrag})"
                                      f" – an {team} nur mit Freigabe"))
    return list(dict.fromkeys(gruende))


def _team_prompt(cfg: dict, seg: str, cmd: str, cwd: str, basis: str | None,
                 zuweisungen: dict[str, str]) -> list[tuple[str, str]]:
    """G5: vibe/agy im Teilbefehl seg – Prompt-Quelle finden (vibe: --prompt-file P bzw. -p/--prompt TEXT;
    agy: -p/--prompt TEXT, "$(cat P)" als Datei), Prompt-Datei samt *.md-Nebendateien bzw. Inline-Text auf
    Sperrpfade, Geheimnisse und Forschungsdaten prüfen. Liefert Befunde (stufe, grund)."""
    try:
        w = shlex.split(seg)
    except ValueError:
        if _TEAM_RX.search(_maskiert(seg)):
            return [("nein", "N06-NUR-ERLAUBTE-PFADE (Auftrag an Team): vibe/agy-Aufruf nicht zerlegbar (unbalanciertes Zitat) – Prompt nicht prüfbar")]
        return []
    i = _praefixe_ueberspringen(w)
    if i >= len(w):
        return []
    prog = w[i].rsplit("/", 1)[-1]
    if prog not in ("vibe", "agy"):
        return []
    rest = w[i + 1:]
    quellen: list[tuple[str, str]] = []
    for j, t in enumerate(rest):
        wert = t.split("=", 1)[1] if "=" in t and t.startswith("--") else (rest[j + 1] if j + 1 < len(rest) else None)
        if prog == "vibe" and (t == "--prompt-file" or t.startswith("--prompt-file=")):
            art = "datei"
        elif t in ("-p", "--prompt") or t.startswith("--prompt="):
            art = "text"
        else:
            continue
        if wert is None:
            return [("nein", f"N06-NUR-ERLAUBTE-PFADE (Auftrag an Team): {prog} {t} ohne Wert – nicht prüfbar")]
        quellen.append((art, wert))
    if len(quellen) > 1:  # welche Quelle das Werkzeug nimmt, ist nicht festgelegt – nie nur eine prüfen
        return [("nein", f"N06-NUR-ERLAUBTE-PFADE (Auftrag an Team): {prog} mit mehreren Prompt-Quellen – nicht prüfbar")]
    quelle = quellen[0] if quellen else None
    if quelle is None:
        if any(t in ("--version", "--help", "-h") for t in rest):
            return []
        # ohne Prompt: interaktiv oder Unterbefehl (vibe config …) – nichts geht ungeprüft an das Team, aber nachfragen
        return [("fragen", f"N06-NUR-ERLAUBTE-PFADE (Auftrag an Team): {prog} ohne Prompt-Quelle (interaktiv/Unterbefehl)")]
    art, wert = quelle
    if art == "text":
        m = _CAT_PROMPT_RX.match(wert)
        if m:
            art, wert = "datei", m.group(1)
        elif "$(" in wert or "`" in wert:
            return [("nein", f"N06-NUR-ERLAUBTE-PFADE (Auftrag an Team): Prompt-Quelle nicht prüfbar (Befehlsersetzung in -p: {wert[:80]})")]
        else:
            wert = _var_ersetzen(wert, zuweisungen)
            if _VAR_RX.search(wert):
                return [("nein", "N06-NUR-ERLAUBTE-PFADE (Auftrag an Team): Prompt-Text mit unaufgelöster Variable – nicht prüfbar")]
            return _prompt_inhalt_pruefen(cfg, prog, wert, basis)
    text = os.path.expanduser(_var_ersetzen(wert, zuweisungen))
    if "$" in text:
        return [("nein", f"N06-NUR-ERLAUBTE-PFADE (Auftrag an Team): Prompt-Datei mit unaufgelöster Variable ({wert})")]
    p = Path(text)
    if not p.is_absolute():
        if basis is None:
            return [("nein", f"N06-NUR-ERLAUBTE-PFADE (Auftrag an Team): Prompt-Datei {wert} relativ, aber Basisordner unbekannt (cd) – nicht prüfbar")]
        p = Path(basis) / p
    p = Path(os.path.realpath(p))
    if not _vorhanden(p, "is_file"):
        return [("nein", f"N06-NUR-ERLAUBTE-PFADE (Auftrag an Team): Prompt-Datei nicht gefunden ({p})")]
    for z in _schreibziele(cmd, cwd):
        if z is None:
            return [("nein", "N06-NUR-ERLAUBTE-PFADE (Auftrag an Team): Prompt-Datei wird im selben Befehl geschrieben (Schreibziel nicht auflösbar)")]
        zr = Path(os.path.realpath(z))
        if zr == p or (zr.parent == p.parent and zr.suffix == ".md"):
            return [("nein", f"N06-NUR-ERLAUBTE-PFADE (Auftrag an Team): Prompt-Datei {p.name} wird im selben Befehl geschrieben – Inhalt nicht prüfbar")]
    try:
        texte = [p.read_text(encoding="utf-8")]
        for n in sorted(os.listdir(p.parent)):
            if n != p.name and n.endswith(".md"):
                texte.append((p.parent / n).read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, ValueError) as e:
        return [("nein", f"N06-NUR-ERLAUBTE-PFADE (Auftrag an Team): Prompt-Datei nicht lesbar ({type(e).__name__}: {e})")]
    return _prompt_inhalt_pruefen(cfg, prog, "\n".join(texte), basis)


# ---------------------------------------------------------------- S06-ERS: Befehlsersetzungen am ganzen Befehl (v19)
class Ersetzung(NamedTuple):
    """Eine herausgelöste Befehlsersetzung oder Subshell (v19, S06-ERS)."""
    art: str          # "ersetzung" ($(…), `…`, <(…), >(…), =(…)) | "gruppe" (Subshell ( … ))
    platzhalter: str  # Text, der im äußeren Befehl an ihrer Stelle steht
    innen: str        # innerer Befehlstext (bei Backticks wie in der Shell entschärft)
    roh: str          # Originaltext samt Begrenzern, z. B. '$(cat "$RUN/prompt.md")'


_SHELL_ANFANG_RX = re.compile(r"(then|do|else|elif|if|while|until|time|coproc|!|\{)(?=[ \t\n])")  # Review v19: time/coproc ( … )


_DOLLAR_TIEFE = 12  # höchstens so viele verschachtelte $( / $(( im Zerleger (Review v19: Laufzeit verdoppelt sich je Ebene)


class _Zerleger:
    """Zeichen-für-Zeichen-Scanner mit eigenem Zustand je Ebene: löst Befehlsersetzungen ($(…),
    Backticks, <(…)/>(…)/=(…), Arithmetik $((…)), Subshells ( … ) und case-Muster am ganzen Befehl
    heraus. Für den Inhalt eines Konstrukts gilt derselbe Scanner noch einmal (eigene Anführungszeichen,
    eigene Heredocs, eigene Ersetzungen, eigene Subshell-Klammern, eigene case-Muster – eine `)` nach
    einem case-Muster schließt nichts). Ersetzungen der eigenen Ebene zeichnet er auf und setzt
    Platzhalter in den äußeren Text; im Inhalt eines Konstrukts sucht er nur das Ende. kaputt: kein
    Ende gefunden (unbalanciert, offenes Zitat im Konstrukt, Heredoc ohne Endmarke in einer Ersetzung).
    v19 (S06-ERS)."""

    def __init__(self, text: str):
        self.t = text
        self.ers: list[Ersetzung] = []
        self.nr = 0
        self.kaputt = False
        self.tiefe = 0        # verschachtelte $( / $(( (Review v19: Laufzeit)
        self.zutief = False

    def ganze(self) -> tuple[str, bool]:
        """Vollständige Zerlegung des eigenen Textes: (äußerer Text mit Platzhaltern, kaputt)."""
        _, aussen, _ = self._gehe(0, "ende", True)
        return aussen, self.kaputt

    def _aufzeichnen(self, art: str, innen: str, roh: str) -> str:
        """Ersetzung der eigenen Ebene aufzeichnen; liefert den Platzhalter für den äußeren Text
        (n zählt über den ganzen Aufruf eindeutig)."""
        self.nr += 1
        platzhalter = f"$(__NORMEN_ERS_{self.nr}__)" if art == "ersetzung" else f"__NORMEN_GRUPPE_{self.nr}__"
        self.ers.append(Ersetzung(art, platzhalter, innen, roh))
        return platzhalter

    def _leer(self, j: int, aus: list[str]) -> int:
        """Leerraum bleibt im äußeren Text stehen."""
        while j < len(self.t) and self.t[j] in " \t\n":
            aus.append(self.t[j])
            j += 1
        return j

    def _wort_da(self, i: int, wort: str) -> bool:
        """Wort steht (unzitiert) an Position i, gefolgt von einer Wortgrenze."""
        j = i + len(wort)
        return self.t.startswith(wort, i) and (j >= len(self.t) or not (self.t[j].isalnum() or self.t[j] == "_"))

    def _zitat_doppelt(self, j: int, auf: bool) -> int:
        """"…" ab j überspringen – $(…) und Backticks darin laufen mit (Ausgabe verworfen)."""
        t, n = self.t, len(self.t)
        k = j + 1
        while k < n and not self.kaputt:
            c = t[k]
            if c == "\\" and k + 1 < n:
                k += 2
            elif c == '"':
                return k + 1
            elif c == "$" and k + 1 < n and t[k + 1] == "(":
                k = self._dollarklammer(k, auf)[0]
            elif c == "`":
                k = self._backtick(k, auf)[0]
            else:
                k += 1
        return n

    def _backtick(self, i: int, auf: bool) -> tuple[int, str]:
        """`…` ab i: Ende ist der nächste unescapte Backtick. Der Inhalt wird vor der Rekursion
        wie in der Shell entschärft (\\\\ → \\, \\` → `, \\$ → $)."""
        t, n = self.t, len(self.t)
        j = i + 1
        while j < n:
            if t[j] == "\\" and j + 1 < n:
                j += 2
            elif t[j] == "`":
                break
            else:
                j += 1
        if j >= n:
            self.kaputt = True
            return n, ""
        stueck, k = [], i + 1
        while k < j:
            if t[k] == "\\" and k + 1 < j and t[k + 1] in "\\`$":
                stueck.append(t[k + 1])
                k += 2
            else:
                stueck.append(t[k])
                k += 1
        roh = t[i:j + 1]
        return j + 1, self._aufzeichnen("ersetzung", "".join(stueck), roh) if auf else roh

    def _dollarklammer(self, i: int, auf: bool) -> tuple[int, str]:
        """$(…) ab i. `$((`: Arithmetik, wenn die passende schließende Klammer ein direkt folgendes
        `))` ist – sonst ist es `$(` mit einer Subshell als Inhalt (`$((x) )` → innen `(x) `). Im
        Inhalt echter Arithmetik werden beim Ende-Suchen nur `$(…)`/Backticks beachtet, der Rest
        bleibt wörtlich. Review v19 (Advisor): scheitert die Arithmetik-Probe, wird der Inhalt zweimal durchlaufen –
        verschachtelt verdoppelt sich die Zeit je Ebene; ab _DOLLAR_TIEFE Ebenen daher „zu tief“ (kaputt + zutief)."""
        t, n = self.t, len(self.t)
        if self.tiefe >= _DOLLAR_TIEFE:
            self.zutief = self.kaputt = True
            return n, ""
        self.tiefe += 1
        try:
            if t.startswith("((", i + 1):
                kandidat = self._arith_scan(i + 3)
                if not self.kaputt and kandidat is not None and t.startswith("))", kandidat):
                    j = kandidat + 2
                    roh = t[i:j]
                    return j, self._aufzeichnen("ersetzung", t[i + 3:kandidat], roh) if auf else roh
            j, _, _ = self._gehe(i + 2, "klammer", False)
            if self.kaputt or j >= n:
                self.kaputt = True
                return n, ""
            roh = t[i:j + 1]
            return j + 1, self._aufzeichnen("ersetzung", t[i + 2:j], roh) if auf else roh
        finally:
            self.tiefe -= 1

    def _ersatz_klammer(self, i: int, auf: bool) -> tuple[int, str]:
        """<(…), >(…) oder =(…) ab i – der Platzhalter ersetzt den ganzen Ausdruck (mit <, > bzw. =)."""
        n = len(self.t)
        j, _, _ = self._gehe(i + 2, "klammer", False)
        if self.kaputt or j >= n:
            self.kaputt = True
            return n, ""
        roh = self.t[i:j + 1]
        return j + 1, self._aufzeichnen("ersetzung", self.t[i + 2:j], roh) if auf else roh

    def _gruppe(self, i: int, auf: bool) -> tuple[int, str]:
        """Subshell ( … ) ab Befehlsanfang: bis zur passenden `)`."""
        n = len(self.t)
        j, _, _ = self._gehe(i + 1, "klammer", False)
        if self.kaputt or j >= n:
            self.kaputt = True
            return n, ""
        roh = self.t[i:j + 1]
        return j + 1, self._aufzeichnen("gruppe", self.t[i + 1:j], roh) if auf else roh

    def _arith_scan(self, i: int) -> int | None:
        """Arithmetik-Inhalt ab i nach der passenden Klammer suchen: Position der ersten `)` auf
        Klammertiefe 0 (None = kein Ende); `$(…)` und Backticks darin werden übersprungen."""
        t, n = self.t, len(self.t)
        j, tiefe = i, 0
        while j < n and not self.kaputt:
            c = t[j]
            if c == "$" and j + 1 < n and t[j + 1] == "(":
                j = self._dollarklammer(j, False)[0]
            elif c == "`":
                j = self._backtick(j, False)[0]
            elif c == "(":
                tiefe += 1
                j += 1
            elif c == ")":
                if tiefe == 0:
                    return j
                tiefe -= 1
                j += 1
            else:
                j += 1
        self.kaputt = True
        return None

    def _arith_befehl(self, i: int, auf: bool) -> tuple[int, str]:
        """`((…))` am Befehlsanfang (Arithmetik-Befehl): bleibt im äußeren Befehl stehen; nur `$(…)` und
        Backticks darin werden herausgelöst (Platzhalter mitten im Ausdruck). Kein `))` → kaputt."""
        t, n = self.t, len(self.t)
        aus: list[str] = [t[i:i + 2]]
        j, tiefe = i + 2, 0
        while j < n and not self.kaputt:
            c = t[j]
            if c == "$" and j + 1 < n and t[j + 1] == "(":
                j, s = self._dollarklammer(j, auf)
                aus.append(s)
            elif c == "`":
                j, s = self._backtick(j, auf)
                aus.append(s)
            elif c == "(":
                tiefe += 1
                aus.append(c)
                j += 1
            elif c == ")" and tiefe == 0 and t.startswith("))", j):
                aus.append(t[j:j + 2])
                return j + 2, "".join(aus)
            else:
                if c == ")":
                    tiefe -= 1
                aus.append(c)
                j += 1
        self.kaputt = True
        return n, "".join(aus)

    def _muster(self, i: int, auf: bool) -> tuple[int, str]:
        """Ein case-Muster ab i bis zur `)` auf Klammertiefe 0 (führende `(` gehört zum Muster): im
        äußeren Text ein Leerzeichen; Ersetzungen darin laufen trotzdem mit (ihr Platzhalter entfällt
        mit dem Muster – die Prüfung greift dann auf den Restweg zurück)."""
        t, n = self.t, len(self.t)
        j = i + 1 if i < n and t[i] == "(" else i
        tiefe = 0
        while j < n and not self.kaputt:
            c = t[j]
            if c == "\\":
                j += 2 if j + 1 < n else 1
            elif c == "$" and j + 1 < n and t[j + 1] == "(":
                j = self._dollarklammer(j, auf)[0]
            elif c == "`":
                j = self._backtick(j, auf)[0]
            elif c == "'":
                k = t.find("'", j + 1)
                j = k + 1 if k >= 0 else n
            elif c == '"':
                j = self._zitat_doppelt(j, auf)
            elif c == "\n":  # Review v19: ein Muster über mehrere Zeilen versteckt Code im ersetzten Mustertext
                self.kaputt = True
            elif c == "(":
                tiefe += 1
                j += 1
            elif c == ")":
                if tiefe == 0:
                    return j + 1, " "
                tiefe -= 1
                j += 1
            else:
                j += 1
        self.kaputt = True
        return n, ""

    def _rumpf(self, i: int, marke: str, zitiert: bool, auf: bool) -> tuple[int, str]:
        """Heredoc-Rumpf ab i (Zeile nach der Operator-Zeile): endet an der Zeile, die genau die Marke
        enthält (bei `<<-` mit führenden Tabs; Vergleich wie _ohne_heredoc_daten mit .strip()). Zitierte
        Marke: Rumpf wörtlich, nichts darin ist aktiv (auch `)`, `'`, Backticks, `$(` nicht). Unzitierte
        Marke: nur `\\`-Escapes, `$(…)` und Backticks sind aktiv (Anführungszeichen sind dort Text) und
        werden herausgelöst. Ende fehlt: innerhalb einer Ersetzung kaputt, sonst bleibt der Rest Rumpf."""
        t, n = self.t, len(self.t)
        aus: list[str] = []
        while i < n and not self.kaputt:
            stueck: list[str] = []
            j = i
            while j < n and not self.kaputt:
                c = t[j]
                if c == "\\":
                    stueck.append(t[j:j + 2])
                    j += 2 if j + 1 < n else 1
                elif not zitiert and c == "$" and j + 1 < n and t[j + 1] == "(":
                    j, s = self._dollarklammer(j, auf)
                    stueck.append(s)
                elif not zitiert and c == "`":
                    j, s = self._backtick(j, auf)
                    stueck.append(s)
                elif c == "\n":
                    break
                else:
                    stueck.append(c)
                    j += 1
            if self.kaputt:
                break
            if j < n and t[i:j].strip() == marke:  # Endmarke: Zeile bleibt im äußeren Text stehen
                aus.append(t[i:j + 1])
                return j + 1, "".join(aus)
            if j >= n:  # Textende ohne Endmarke
                aus.append("".join(stueck))
                break
            stueck.append("\n")
            aus.append("".join(stueck))
            i = j + 1
        if not auf:
            self.kaputt = True
        return n, "".join(aus)

    def _case(self, i: int, auf: bool) -> tuple[int, str]:
        """case ab i (Wort `case` am Befehlsanfang): im äußeren Text wird `case WORT in` zu `:;`, jedes
        Muster samt `)` (und führender `(`) durch ein Leerzeichen, `;;`/`;&`/`;;&` zu `;` und `esac` zu `:`
        – so zerlegt _segmente_pos die Zweige in normale Teilbefehle (das `;` nach `:` gehört dazu, damit
        auch der erste Zweig ein eigener Teilbefehl ist). Kein case (zweites Wort nicht `in`): unverändert."""
        t, n = self.t, len(self.t)
        stuecke: list[str] = [t[i:i + 4]]
        j = self._leer(i + 4, stuecke)
        j, wort, _ = self._gehe(j, "wort", auf)
        stuecke.append(wort)
        j = self._leer(j, stuecke)
        j, zweites, _ = self._gehe(j, "wort", auf)
        stuecke.append(zweites)
        if not self.kaputt and zweites == "in":
            neu: list[str] = [":;"]
            while not self.kaputt:
                j = self._leer(j, neu)
                if j >= n:
                    self.kaputt = True
                    break
                if self._wort_da(j, "esac"):
                    neu.append(":")
                    return j + 4, "".join(neu)
                j, abstand = self._muster(j, auf)
                neu.append(abstand)
                j, koerper, art = self._gehe(j, "fall", auf)
                neu.append(koerper)
                if self.kaputt or art == "ende":
                    self.kaputt = True
                    break
                if art == "esac":
                    neu.append(":")
                    return j + 4, "".join(neu)
                neu.append(";")
                j += 3 if art == ";;&" else 2
            return n, ""
        if self.kaputt:
            return n, ""
        return j, "".join(stuecke)

    def _gehe(self, i: int, stop: str, auf: bool) -> tuple[int, str, str]:
        """Läuft über den eigenen Text ab Position i im Kontext normal bis zur Stoppbedingung:
        „ende“ (Textende), „klammer“ (schließende `)` auf Tiefe 0 – sie gehört nicht zum Inhalt),
        „wort“ (Ende eines Shell-Worts), „fall“ (`;;`/`;&`/`;;&` oder `esac` am Befehlsanfang).
        Liefert (Position am Stopp, Ausgabe, Art des Stops)."""
        t, n = self.t, len(self.t)
        aus: list[str] = []
        warte: list[tuple[str, bool]] = []  # Heredoc-Operatoren der laufenden Zeile (Marke, zitiert)
        anf = True  # Befehlsanfang: `(` öffnet Subshell, `case` beginnt ein case
        while i < n and not self.kaputt:
            c = t[i]
            if stop == "klammer" and c == ")":
                return i, "".join(aus), "klammer"
            if stop == "wort" and c in " \t\n;&|()<>":
                return i, "".join(aus), "wort"
            if stop == "fall":
                art = (";;&" if t.startswith(";;&", i) else ";;" if t.startswith(";;", i)
                       else ";&" if t.startswith(";&", i) else "")
                if art:
                    return i, "".join(aus), art
                if anf and self._wort_da(i, "esac"):
                    return i, "".join(aus), "esac"
            if c in " \t":
                aus.append(c)
                i += 1
                continue
            if (stop == "klammer" and c == "#" and (i == 0 or t[i - 1] in " \t\n;&|")
                    and not t.endswith("\\\n", 0, i)):  # Review v19: Kommentar bis Zeilenende – nur bei der Ende-Suche
                # einer Ersetzung/Gruppe (deren Inneres prüft _s06_text danach als eigene Ebene vollständig; oben und in
                # case-Zweigen gibt es keinen Kommentar-Modus, ein falsch erkannter Kommentar versteckt dort nichts)
                # Klammern und Zitate darin zählen nicht (eine `)` schließt nichts); `$(…)` und Backticks werden trotzdem
                # herausgelöst – so ist ein fälschlich erkannter Kommentar in beide Richtungen sicher (Advisor)
                while i < n and t[i] != "\n" and not self.kaputt:
                    if t[i] == "$" and i + 1 < n and t[i + 1] == "(":
                        i, s = self._dollarklammer(i, auf)
                    elif t[i] == "`":
                        i, s = self._backtick(i, auf)
                    elif t[i] in "<>=" and i + 1 < n and t[i + 1] == "(":  # auch Prozess-Ersetzungen (Review v19)
                        i, s = self._ersatz_klammer(i, auf)
                    else:
                        s = t[i]
                        i += 1
                    aus.append(s)
                continue
            if c == "\n":
                aus.append(c)
                anf = True
                i += 1
                if len(warte) == 1:  # genau ein Heredoc-Operator in der Zeile: der Rumpf beginnt jetzt
                    marke, zitiert = warte[0]
                    i, rumpf = self._rumpf(i, marke, zitiert, auf)
                    aus.append(rumpf)
                warte = []  # mehr als einer: keine Rumpf-Behandlung (wie _heredocs: nur einer je Zeile)
                continue
            if c in ";&|":
                aus.append(c)
                anf = True
                i += 1
                continue
            if anf:
                if self._wort_da(i, "case"):
                    i, text = self._case(i, auf)
                    aus.append(text)
                    anf = False
                    continue
                m = _SHELL_ANFANG_RX.match(t, i)
                if m:  # then do else elif if while until ! { – danach ist wieder Befehlsanfang
                    aus.append(m.group(1))
                    i = m.end()
                    continue
            if c == "\\":
                aus.append(t[i:i + 2])
                i += 2
                anf = False
                continue
            if c == "'" or (c == "$" and i + 1 < n and t[i + 1] == "'"):
                anfuer = c == "'"
                if not anfuer:
                    j = i + 2  # hinter $'  # $'…': wie '…', aber \' escapet
                    while j < n:
                        if t[j] == "\\" and j + 1 < n and t[j + 1] == "'":
                            j += 2
                        elif t[j] == "'":
                            j += 1
                            break
                        else:
                            j += 1
                else:  # einfache Anführungszeichen: nichts ist aktiv
                    k = t.find("'", i + 1)
                    j = n if k < 0 else k + 1
                aus.append(t[i:j])
                if j >= n and stop != "ende":  # offenes Zitat im Konstrukt
                    self.kaputt = True
                i = j
                anf = False
                continue
            if c == "$" and i + 1 < n and t[i + 1] == "(":
                i, s = self._dollarklammer(i, auf)
                aus.append(s)
                anf = False
                continue
            if c == '"':
                stueck = [c]
                j, zu = i + 1, False
                while j < n and not self.kaputt:
                    d = t[j]
                    if d == "\\" and j + 1 < n:  # Escape \x überspringt zwei Zeichen
                        stueck.append(t[j:j + 2])
                        j += 2
                    elif d == '"':
                        stueck.append('"')
                        j += 1
                        zu = True
                        break
                    elif d == "$" and j + 1 < n and t[j + 1] == "(":
                        j, s = self._dollarklammer(j, auf)
                        stueck.append(s)
                    elif d == "`":
                        j, s = self._backtick(j, auf)
                        stueck.append(s)
                    else:
                        stueck.append(d)
                        j += 1
                if not zu:
                    stueck.append(t[j:])
                    if stop != "ende":  # offenes Zitat im Konstrukt
                        self.kaputt = True
                aus.append("".join(stueck))
                i = j
                anf = False
                continue
            if c == "`":
                i, s = self._backtick(i, auf)
                aus.append(s)
                anf = False
                continue
            if c == "<":
                if i + 1 < n and t[i + 1] == "(":
                    i, s = self._ersatz_klammer(i, auf)
                    aus.append(s)
                    anf = False
                    continue
                if (t.startswith("<<", i) and not t.startswith("<<<", i)
                        and (i == 0 or not (t[i - 1].isalnum() or t[i - 1] in "<$("))):
                    m = _HEREDOC_AUF.match(t, i)
                    if m:
                        warte.append((m.group(2), m.group(1) != ""))
                        aus.append(t[i:m.end()])
                        i = m.end()
                        anf = False
                        continue
                    aus.append(t[i:i + 2])  # << ohne gültige Marke (z. B. <<5): wörtlich
                    i += 2
                    anf = False
                    continue
                aus.append(c)
                i += 1
                anf = False
                continue
            if c == ">" and i + 1 < n and t[i + 1] == "(":
                i, s = self._ersatz_klammer(i, auf)
                aus.append(s)
                anf = False
                continue
            if (c == "=" and i + 1 < n and t[i + 1] == "("
                    and (i == 0 or t[i - 1] in " \t\n;&|(")):  # zsh =(…) nur am Wortanfang
                i, s = self._ersatz_klammer(i, auf)
                aus.append(s)
                anf = False
                continue
            if c == "(" and anf:
                if t.startswith("((", i):
                    i, s = self._arith_befehl(i, auf)
                else:
                    i, s = self._gruppe(i, auf)
                aus.append(s)
                anf = False
                continue
            aus.append(c)
            anf = False
            i += 1
        return n, "".join(aus), "ende"


def _ersetzungen(text: str) -> tuple[str, list[Ersetzung], list[tuple[str, str]]]:
    """Löst Befehlsersetzungen ($(…), Backticks, <(…)/>(…)/=(…), Arithmetik $((…))), Subshells ( … )
    und case-Muster am ganzen Befehl heraus: (äußerer Text mit Platzhaltern, Ersetzungen der obersten
    Ebene, Befunde). Befunde ≠ [] → nicht zerlegbar (fragen). v19 (S06-ERS)."""
    zer = _Zerleger(text)
    try:
        aussen, kaputt = zer.ganze()
    except RecursionError:  # Review v19: Hunderte Ebenen – als Befund melden statt Hook-Fehler
        return text, [], [("fragen", "S06-CODE-MODE: Befehlsersetzung zu tief verschachtelt – nicht prüfbar")]
    if zer.zutief:
        return text, [], [("fragen", "S06-CODE-MODE: Befehlsersetzung zu tief verschachtelt – nicht prüfbar")]
    if kaputt:
        return text, [], [("fragen", "S06-CODE-MODE: Befehlsersetzung nicht zerlegbar – nicht prüfbar")]
    return aussen, zer.ers, []


_PLATZHALTER_RX = re.compile(r"\$\(__NORMEN_ERS_\d+__\)|__NORMEN_GRUPPE_\d+__")  # Formen aus _Zerleger


def _platzhalter_zurueck(seg: str, ers: list[Ersetzung]) -> str:
    """Platzhalter der Ersetzungen im Teilbefehl durch deren Originaltext zurückersetzen, rekursiv
    bis kein Platzhalter mehr bleibt – _team_prompt erwartet wörtlich `$(cat pfad)`. v19 (S06-ERS)."""
    roh = {e.platzhalter: e.roh for e in ers}
    aus = seg
    for _ in range(len(roh) + 1):  # begrenzt: Selbstbezüge in erfundenen Platzhaltern
        # v20 (HT): nur die Platzhalter im Teilbefehl suchen statt alle des Textes je Teilbefehl (quadratisch)
        neu = _PLATZHALTER_RX.sub(lambda m: roh.get(m.group(0), m.group(0)), aus)
        if neu == aus:
            break
        aus = neu
    return aus


_FOR_RX = re.compile(r"\s*(?:(?:do|then|else)[\s\n]+)?for\s+([A-Za-z_]\w*)\s+in\s+(.*)$", re.S)
_FOR_DO_RX = re.compile(r"\s*do\b")
_GLOB_ZEICHEN = "*?["


def _for_werte(seg: str, naechster: str, trennung: str, zaehler: Counter[str], basis: str | None,
               schreibfrei: bool) -> tuple[str, list[str]] | None:
    """v19 (S06-ERS, K3): Werte der for-Variable einer `for NAME in WÖRTER; do`-Klausel, die am Anfang dieses
    Teilbefehls steht (naechster/trennung: folgender Teilbefehl und Trenner dazwischen, "" = Zeilenumbruch).
    Nur wenn alle Bedingungen gelten: NAME im ganzen Befehl nur diese eine Schleife (zaehler == 2, kein read,
    keine zweite Zuweisung); shlex zerlegt WÖRTER, kein Wort mit $, Backtick, runder/geschweifter Klammer oder
    Platzhalter; kein Schreibziel im ganzen Befehl außer /dev/ (schreibfrei – sonst wäre eine im selben Befehl
    geschriebene Datei nie geprüft, der Glob gilt ja zur Hook-Zeit); relative Globs nur bei bekanntem
    Basisordner, ohne Treffer das Wort selbst (wie bash); Wörter ohne Glob-Zeichen unverändert (~ expandiert
    zu Hause); höchstens 50 Werte. None, wenn eine Bedingung fehlschlägt – die Variable bleibt unaufgelöst."""
    m = _FOR_RX.match(_maskiert(seg))
    if m is None or trennung not in (";", "") or not _FOR_DO_RX.match(_maskiert(naechster)):
        return None
    name = m.group(1)
    if zaehler[name] != 2 or not schreibfrei:
        return None
    try:
        woerter = shlex.split(seg[m.start(2):m.end(2)], posix=True)
    except ValueError:
        return None
    werte: list[str] = []
    for wort in woerter:
        if not re.fullmatch(r"(~/)?[\w./*?@%+,:=-]+", wort) or "__NORMEN_" in wort:
            return None  # nur schlichte Wörter: kein $, Backtick, Klammern, [ ] (Shell-Klammerausdrücke ≠ fnmatch), zsh-<…>/^/#
        if "**" in wort:  # zsh (und bash mit globstar): ** sucht rekursiv, glob.glob ohne recursive nicht – Werte unbekannt
            return None
        if not any(c in wort for c in _GLOB_ZEICHEN):
            werte.append(os.path.expanduser(wort))
            continue
        muster = os.path.expanduser(wort)
        if os.path.isabs(muster):
            treffer = sorted(glob.glob(muster))
        elif basis is not None:  # relativer Glob: gilt an der for-Stelle
            treffer = sorted(glob.glob(muster, root_dir=basis))
        else:
            return None
        werte.extend(treffer if treffer else [wort])  # kein Treffer: das Wort selbst (wie bash)
    if not werte or len(werte) > 50:
        return None
    if any(re.search(r"[\s*?\[]", w) for w in werte):  # unzitiertes $f trennt an Leerraum und globbt erneut – Werte unbekannt
        return None
    return name, werte


def _nur_vorbereitung(seg: str) -> bool:
    """v19 (S06-ERS, K3, Review): Teilbefehl vor einer for-Schleife, der keine Datei schreiben kann – `cd ORDNER` oder
    reine Zuweisungen ohne Ersetzung. Alles andere (auch Unbekanntes) → False."""
    try:
        w = shlex.split(seg)
    except ValueError:
        return False
    if not w or "__NORMEN_" in seg or re.search(r"[<>&|]", _maskiert(seg)):  # Review v19: `cd 2>f`, `X=1>f` schreiben
        return False
    return (w[0] == "cd" and len(w) <= 2) or all(_PRAEFIX_ZUWEISUNG.fullmatch(t) for t in w)


def _referenzen_ganz(seg: str, name: str) -> bool:
    """v19 (S06-ERS, K3): True, wenn $NAME/${NAME} im Teilbefehl nur als eigenes Wort steht (zitiert erlaubt,
    in einfachen Anführungszeichen gibt es keine Referenz) – nirgends in ein größeres Wort eingebettet wie
    `print($n)` in Inline-Code: eingebettete Referenzen bleiben unaufgelöst (v11: Code mit unsicherer
    Variable fragt weiter)."""
    i, end, zitat, inhalt = 0, len(seg), "", False
    while i < end:
        c = seg[i]
        m = _VAR_RX.match(seg, i) if c == "$" and zitat != "'" else None
        if m is not None and (m.group(1) or m.group(2)) == name:
            if inhalt:  # vor der Referenz steht schon Wortinhalt
                return False
            i = m.end()
            while i < end:  # Wort endet mit der Referenz? Nur Zitatgrenzen dürfen folgen.
                d = seg[i]
                if zitat == '"' and d == '"':
                    zitat = ""
                elif zitat == '"':  # mehr Inhalt innerhalb des Zitats
                    return False
                elif d.isspace():
                    break
                elif d in "\"'":
                    zitat = d
                else:  # Wort läuft hinter der Referenz weiter (auch Verkettung wie "$f"x)
                    return False
                i += 1
            continue
        if zitat == "'":
            if c == "'":
                zitat = ""
            else:
                inhalt = True
        elif zitat == '"':
            if c == '"':
                zitat = ""
            else:
                if c == "\\":
                    i += 1
                inhalt = True  # Inhalt vor einer späteren Referenz innerhalb des Zitats
        elif c == "\\":
            i += 1
            inhalt = True
        elif c in "\"'":
            zitat = c
        elif c.isspace():
            inhalt = False
        else:
            inhalt = True
        i += 1
    return True


def _wert_saetze(seg: str, werte: dict[str, list[str]]) -> list[dict[str, str]] | None:
    """v19 (S06-ERS, K3): Wertbelegungen der for-Variablen mit bekannten Werten, die dieser Teilbefehl als
    eigenes Wort benutzt ($NAME/${NAME}) – je Belegung läuft die Skriptprüfung einmal. None, wenn keine
    benutzte Variable bekannte Werte hat oder mehr als 50 Kombinationen möglich sind (dann unaufgelöst wie
    bisher → fragen)."""
    namen = [n for n in dict.fromkeys(m.group(1) or m.group(2) for m in _VAR_RX.finditer(seg))
             if n in werte and _referenzen_ganz(seg, n)]
    anzahl = 1
    for n in namen:
        anzahl *= len(werte[n])
    if not namen or anzahl > 50:
        return None
    saetze = [{}]
    for n in namen:
        saetze = [{**s, n: w} for s in saetze for w in werte[n]]
    return saetze


def _wert_einsetzen(seg: str, satz: dict[str, str]) -> str:
    """v19 (S06-ERS, K3): $NAME/${NAME} der for-Variablen wortgetreu durch ihre Werte ersetzen – ein Wert
    bleibt ein Wort (innerhalb doppelter Anführungszeichen passend maskiert, sonst einfach zitiert; in
    einfachen Anführungszeichen gibt es keinen Ersatz). So prüft der Hook jeden Wert wie den zugehörigen
    wörtlichen Aufruf, z. B. ein Wortlisten-Muster ohne Glob-Treffer als Skriptpfad."""
    doppelt = {n: w.replace("\\", "\\\\").replace('"', '\\"') for n, w in satz.items()}
    aus: list[str] = []
    i, end, zitat = 0, len(seg), ""
    while i < end:
        c = seg[i]
        m = _VAR_RX.match(seg, i) if c == "$" and zitat != "'" else None
        if m is not None and (name := m.group(1) or m.group(2)) in satz:
            aus.append(doppelt[name] if zitat else "'" + satz[name].replace("'", "'\\''") + "'")
            i = m.end()
            continue
        if zitat == "'":
            if c == "'":
                zitat = ""
        elif c == "\\" and i + 1 < end:
            aus.append(seg[i:i + 2])
            i += 2
            continue
        elif c in "\"'":
            zitat = c
        aus.append(c)
        i += 1
    return "".join(aus)


def _s06_text(cfg, text: str, voll: str, cwd: str, rolle: str, tiefe: int, ebene: int,
              basis: str | None, zuweisungen: dict[str, str], unsicher: set[str]) -> list[tuple[str, str]]:
    """S06-Prüfung einer Ebene (v19, S06-ERS): text ist der Befehlstext dieser Ebene – oben der
    Originalbefehl, vor _ohne_textdaten/_ohne_heredoc_daten, denn eine Commit-Nachricht
    `-m "Text $(python3 x)"` und ein unzitierter Heredoc-Rumpf führen `$(…)` aus. voll ist der ganze
    Befehl für alle Prüfungen „im selben Befehl geschrieben“; ebene 0 ist die oberste. Befehlsersetzungen
    zerlegt _ersetzungen; jede Ersetzung/Gruppe prüft diese Funktion rekursiv (ebene + 1, ab 4 zu tief),
    mit dem Basisordner und den Zuweisungen unmittelbar vor dem Teilbefehl, in dem ihr Platzhalter steht
    – Änderungen im Inneren wirken nicht nach außen. for-Schleifen mit wörtlicher Wortliste prüft die
    Funktion je Wert der Schleifenvariablen (v19, S06-ERS, K3). """
    if ebene >= 4:
        return [("fragen", "S06-CODE-MODE: Befehlsersetzung zu tief verschachtelt – nicht prüfbar")]
    aussen, ers, befunde = _ersetzungen(text)
    if befunde:
        return befunde
    aussen = _ohne_heredoc_daten(_ohne_textdaten(aussen), in_ersetzung=ebene > 0)
    gruende: list[tuple[str, str]] = []
    # V15b: für `cd "$D"` nur Zuweisungen, die sicher laufen – eigener Teilbefehl nach Anfang/;/Zeilenumbruch, nicht in
    # einer Pipeline oder im Hintergrund, keine Steuerstrukturen/Subshells/Heredocs im Befehl und nichts, was Variablen
    # ohne NAME= ändert (unset, eval, source/., read, printf -v …); sonst bleibt der Basisordner unbekannt
    segs = _segmente_pos(aussen)
    trenner = [""] + [aussen[p + len(s):segs[k + 1][0]].strip() for k, (p, s) in enumerate(segs[:-1])] + [""]
    schlicht = not re.search(
        r"\b(if|then|else|elif|fi|while|until|do|done|case|esac|for|select|function|unset|eval|source|read|"
        r"readarray|mapfile|printf|declare|typeset|local|let|getopts|exec)\b|[(){}`]|<<|(^|[;&|\n])\s*\.(\s|$)",
        _maskiert(re.sub(r"\$\{[A-Za-z_]\w*\}", "$V", text)))  # ${NAME} ist keine Klammer-Struktur; Originaltext der Ebene
    cd_zuw: dict[str, str] = dict(zuweisungen)
    gesehen: set[int] = set()
    ers_nr = {e.platzhalter: nr for nr, e in enumerate(ers)}
    # K3 (v19, S06-ERS): Werte bekannter for-Variablen – nur wenn ein `for … in` auf dieser Ebene vorkommt
    zaehler = _zuweisungs_zaehler(voll) if re.search(r"\bfor\s+[A-Za-z_]\w*\s+in\b", _maskiert(aussen)) else None
    schreibfrei = zaehler is not None and all(
        z is not None and str(z).startswith("/dev/") for z in _schreibziele(voll, cwd))
    for_werte: dict[str, list[str]] = {}
    for k, (pos, seg) in enumerate(segs):  # Trenner in Anführungszeichen bleiben im Teilbefehl
        # V15b: $PWD/$OLDPWD gelten an dieser Stelle (nach cd), nicht aus der Umgebung des Hooks
        zuweisungen.update(PWD=basis if basis is not None else _UNSICHER, OLDPWD=_UNSICHER)
        cd_zuw.update(PWD=zuweisungen["PWD"], OLDPWD=_UNSICHER)
        # K3 nur auf oberster Ebene und nur, wenn vor der Schleife lediglich cd/Zuweisungen laufen (Review v19: tar -x,
        # git checkout, curl -o … schreiben, ohne dass _schreibziele es sieht – der Glob gilt aber zur Hook-Zeit)
        if zaehler is not None and ebene == 0 and k + 1 < len(segs) and all(
                _nur_vorbereitung(s) for _, s in segs[:k]):
            if (w := _for_werte(seg, segs[k + 1][1], trenner[k + 1], zaehler, basis, schreibfrei)) is not None:
                for_werte[w[0]] = w[1]

        def teil_pruefen(satz: dict[str, str] | None = None, seg=seg, pos=pos) -> list[tuple[str, str]]:
            """Ersetzungen und Skriptprüfung dieses Teilbefehls; satz: K3-Belegung – Werte in einer Kopie der
            Zuweisungen und wortgetreu im Teilbefehl (so prüft der Hook jeden Wert wie den wörtlichen Aufruf)."""
            z = zuweisungen if satz is None else {**zuweisungen, **satz}
            s = seg if satz is None else _wert_einsetzen(seg, satz)
            aus: list[tuple[str, str]] = []
            # Ersetzungen dieses Teilbefehls: Zustand unmittelbar davor; v20 (HT): Platzhalter im Teilbefehl suchen statt
            # alle Ersetzungen je Teilbefehl zu prüfen (quadratisch), Reihenfolge wie bisher nach Nummer
            for nr in sorted({ers_nr[m.group(0)] for m in _PLATZHALTER_RX.finditer(seg) if m.group(0) in ers_nr}):
                gesehen.add(nr)
                aus.extend(_s06_text(cfg, ers[nr].innen, voll, cwd, rolle, tiefe, ebene + 1,
                                     basis, dict(z), unsicher))
            return aus + _skript_im_befehl(cfg, s, pos, aussen, cwd, rolle, tiefe, basis, z, voll)

        saetze = _wert_saetze(seg, for_werte)
        if saetze is None:  # K3: keine benutzte Variable mit bekannten Werten (oder >50 Kombinationen) – einmal wie bisher
            gruende.extend(teil_pruefen())
        else:  # K3: einmal je Wert(-Kombination); gleiche Befunde mehrerer Werte nicht doppelt
            ausgegeben: set[tuple[str, str]] = set()
            for satz in saetze:
                for b in teil_pruefen(satz):
                    if b not in ausgegeben:
                        ausgegeben.add(b)
                        gruende.append(b)
        gruende.extend(_team_prompt(cfg, _platzhalter_zurueck(seg, ers), voll, cwd, basis, zuweisungen))
        # Werte mit früheren Zuweisungen auflösen (G=/x; RUN="$G/lauf")
        werte = _zuweisungen_aus_seg(seg)
        zuweisungen.update({n: _sichere_zuweisung(n, _var_ersetzen(v, zuweisungen), unsicher) for n, v in werte.items()})
        # für cd nur aus sicher bekannten Werten auflösen (`false && X=/p; D=$X` → D unbekannt)
        sicher = schlicht and trenner[k] in ("", ";") and trenner[k + 1] not in ("|", "&")
        cd_zuw.update({n: _sichere_zuweisung(n, _var_ersetzen(v, cd_zuw), unsicher) if sicher else _UNSICHER
                       for n, v in werte.items()})
        basis = _cd_basis(seg, basis, cd_zuw)
    for nr, e in enumerate(ers):  # Platzhalter (z. B. als Text-/Heredoc-Daten) entfernt: trotzdem prüfen
        if nr not in gesehen:
            z2 = {n: _UNSICHER for n in (set(unsicher) | _zuweisungs_namen(text))}
            gruende.extend(_s06_text(cfg, e.innen, voll, cwd, rolle, tiefe, ebene + 1, None, z2, unsicher))
    return gruende


def cmd_skript(a) -> int:
    stufe, gruende = skript_pruefen(laden(), Path(a.pruefen), os.getcwd())
    print("\n".join([stufe] + [f"- {g}" for g in gruende]))
    return RANG[stufe]


# ---------------------------------------------------------------- Prüfen
def _git(*args) -> str:
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True, check=True).stdout


def _alle_dateien() -> list[str]:
    try:
        return [z for z in _git("ls-files", "-co", "--exclude-standard").splitlines() if z]
    except (OSError, subprocess.CalledProcessError):
        return [p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*") if p.is_file()]


def _diff(basis: str | None, staged: bool) -> tuple[dict[str, set[int] | None], dict[str, tuple[int, int]]]:
    """Geänderte Dateien → hinzugefügte Zeilennummern (None = ganze Datei neu/untracked); dazu numstat."""
    args = ["diff", "--unified=0", "--no-color", "--no-ext-diff"] + (["--cached"] if staged else [basis or "HEAD"])
    geaendert: dict[str, set[int] | None] = {}
    datei = None
    for z in _git(*args).splitlines():
        if z.startswith("+++ "):
            datei = None if z[4:] == "/dev/null" else z[6:]
            if datei:
                geaendert.setdefault(datei, set())
        elif z.startswith("@@") and datei:
            m = re.search(r"\+(\d+)(?:,(\d+))?", z)
            start, anz = int(m.group(1)), int(m.group(2) or 1)
            geaendert[datei].update(range(start, start + anz))
    stat = {}
    for z in _git(*(["diff", "--numstat"] + (["--cached"] if staged else [basis or "HEAD"]))).splitlines():
        teile = z.split("\t")
        if len(teile) == 3:
            stat[teile[2]] = (int(teile[0]) if teile[0] != "-" else 0, int(teile[1]) if teile[1] != "-" else 0)
    if not staged:
        for f in _git("ls-files", "-o", "--exclude-standard").splitlines():
            if f:
                geaendert[f] = None
                try:
                    stat[f] = (len((ROOT / f).read_text(encoding="utf-8").splitlines()), 0)
                except (OSError, UnicodeDecodeError):
                    stat[f] = (0, 0)
    for z in _git(*(["diff", "--name-status"] + (["--cached"] if staged else [basis or "HEAD"]))).splitlines():
        if z.startswith("D\t"):
            geaendert.setdefault(z[2:], set())
    return geaendert, stat


# Assert-Zeile in Tests (N02/G9): assert, assertEqual(…, expect(, check(, XCTAssert…(, pytest.raises
# G9-Beleg (V15b Nr. 9): Importzeile am Zeilenanfang (Python, Swift, C) oder require( in JS/Ruby
_G9_IMPORT_RX = re.compile(r"^(import|from|@testable\s+import|#\s*include)\b|\brequire\s*\(")
_G9_KEIN_CODE = {".json", ".toml", ".yaml", ".yml", ".txt", ".md", ".csv"}
_ASSERT_RX = re.compile(r"\bassert\b|\bassert[A-Z]\w*\(|\bexpect\(|\bcheck\(|XCTAssert\w*\(|pytest\.raises")


def _diff_zeilen(basis: str | None, staged: bool) -> tuple[dict[str, list[str]], dict[str, list[str]]]:
    """Entfernte und hinzugefügte Zeilentexte je Datei (git diff --unified=0; untracked = ganze Datei neu).
    --no-renames: eine aus den Test-Globs umbenannte Datei zählt als entfernt + neu (sonst fehlen die entfernten Zeilen)."""
    args = (["diff", "--unified=0", "--no-color", "--no-ext-diff", "--no-renames"]
            + (["--cached"] if staged else [basis or "HEAD"]))
    weg: dict[str, list[str]] = {}
    neu: dict[str, list[str]] = {}
    datei = None
    for z in _git(*args).splitlines():
        if z.startswith("--- a/"):
            datei = z[6:]
        elif z == "--- /dev/null":
            datei = None
        elif z.startswith("+++ b/"):
            datei = z[6:]
        elif z == "+++ /dev/null":
            pass  # gelöschte Datei: Dateiname bleibt der vom --- a/…
        elif datei and z.startswith("-"):
            weg.setdefault(datei, []).append(z[1:])
        elif datei and z.startswith("+"):
            neu.setdefault(datei, []).append(z[1:])
    if not staged:
        for f in _git("ls-files", "-o", "--exclude-standard").splitlines():
            if f:
                try:
                    neu[f] = (ROOT / f).read_text(encoding="utf-8").splitlines()
                except (OSError, UnicodeDecodeError):
                    pass  # unlesbar: überspringen (wie in _diff)
    return weg, neu


def erzeugt_kurz(cfg: dict, fuer_agents: bool = False) -> str:
    """kurz.md (v22, S11: knapp, wird in jeder Claude-Sitzung über CLAUDE.md geladen) bzw. mit fuer_agents=True der
    vollständige Block für AGENTS.md (Vibe/agy haben teils keine Hooks) ohne Normen mit nur_rollen."""
    meta, pj = cfg["meta"], cfg["projekt"]
    if not fuer_agents:
        gesperrt = ", ".join(f"`{s}`" for s in pj.get("pfade", {}).get("gesperrt", [])) or "–"
        z = [f"# Agenten-Normen v{meta['version']} (Kurzfassung)", "",
             "Volltext: `normen/normen.toml`, Rollen: `normen/rollen.toml`; Aufträge an Teams enthalten den Volltext. "
             "Bei Widerspruch gilt die strengere Regel.",
             "", "**Muss** (Hooks und `pruefen` setzen sie, soweit möglich, durch):"]
        z += [f"- {n['id']}: {n.get('kurz', n['titel'])}" for n in cfg["normen"] if n["stufe"] == "muss"]
        z += ["", "**Soll:**"]
        # Claude-Sub-Agenten laden kurz.md mit: Normen nur für die Hauptsitzung kennzeichnen
        z += [f"- {n['id']}:{' _(nur Hauptsitzung/Orchestrator)_' if 'nur_rollen' in n else ''} "
              f"{n.get('kurz', n['titel'])}" for n in cfg["normen"] if n["stufe"] == "soll"]
        if meta.get("rollen_kette"):
            z += ["", f"**Rollen:** {meta['rollen_kette']}"]
        z += ["", f"**Prüfen:** `{pj['projekt']['testbefehl']}` und `python3 normen/normen.py pruefen --diff`. "
              f"Gesperrte Pfade (nie an externe Teams): {gesperrt}. Ausnahme im Code: "
              f"`{meta['ausnahme_marker']} <ID> – Begründung`.", ""]
        return "\n".join(z)
    z = [f"# Agenten-Normen (Kurzfassung, v{meta['version']}, Stand {meta['stand']})", "",
         "Gilt für alle Agenten in diesem Projekt (Claude Code, Mistral Vibe, Antigravity/Gemini, lokale Modelle). "
         "Volltext mit Begründungen und Quellen: `normen/normen.toml`; Zuständigkeiten: `normen/rollen.toml`; "
         "Projektwerte: `normen/projekt.toml`. Bei Widerspruch gilt die strengere Regel.", ""]
    for stufe, titel in (("muss", "Muss (technisch durchgesetzt, soweit möglich)"), ("soll", "Soll")):
        z += [f"## {titel}"]
        for n in cfg["normen"]:
            if n["stufe"] != stufe or (fuer_agents and "nur_rollen" in n):
                continue
            zusatz = " _(nur Hauptsitzung/Orchestrator)_" if "nur_rollen" in n else ""
            z.append(f"- **{n['id']} – {n['titel']}:**{zusatz} {n['prompt']}")
        z.append("")
    z += ["## Rollen", ""]
    if meta.get("rollen_kette"):
        z += [f"**Rollenkette:** {meta['rollen_kette']}", ""]
    z += ["| Rolle | darf | nur mit Rückfrage | verantwortet |", "|---|---|---|---|"]
    for name, r in cfg["freigabe"]["tabelle"].items():
        if r.get("art") == "regelsatz":
            continue
        f = r.get("faehigkeiten", {})
        ja = ", ".join(k for k, v in f.items() if v == "ja") or "–"
        fr = ", ".join(k for k, v in f.items() if v == "fragen") or "–"
        zusatz = " (nur Pfade aus .normen-auftrag)" if r.get("auftrag_pflicht") else ""
        z.append(f"| {name} | {ja}{zusatz} | {fr} | {'; '.join(r.get('verantwortet', []))} |")
    gesperrt = ", ".join(f"`{s}`" for s in pj.get("pfade", {}).get("gesperrt", [])) or "–"
    z += ["", "## Durchsetzung",
          f"- Testbefehl: `{pj['projekt']['testbefehl']}`; vor jeder Abgabe zusätzlich `python3 normen/normen.py pruefen --diff`.",
          "- Hooks (Claude Code, Vibe) sperren Verstöße vor der Ausführung; der Claude-Stop-Hook prüft Tests und Diff.",
          f"- Gesperrte Pfade (nicht an externe Teams): {gesperrt}.",
          f"- Begründete Ausnahme im Code: `{meta['ausnahme_marker']} <ID> – Begründung` (Zeile davor oder dieselbe).",
          "- Aufträge an Teams: Pflichtsätze mit `python3 normen/normen.py auftrag --rolle <rolle> --dateien …` erzeugen.", ""]
    return "\n".join(z)


def _agents_block(cfg) -> str:
    return f"{MARKE_ANFANG}\n{erzeugt_kurz(cfg, fuer_agents=True)}{MARKE_ENDE}\n"


def _sync_soll(cfg) -> dict[Path, str]:
    agents = ROOT / "AGENTS.md"
    alt = agents.read_text(encoding="utf-8") if agents.exists() else ""
    block = _agents_block(cfg)
    if MARKE_ANFANG in alt and MARKE_ENDE in alt:
        a, rest = alt.split(MARKE_ANFANG, 1)
        danach = rest.split(MARKE_ENDE, 1)[1].lstrip("\n")
        neu = a + block + ("\n" + danach if danach else "")
    else:
        neu = block + ("\n" + alt if alt else "")
    return {HIER / "kurz.md": erzeugt_kurz(cfg), agents: neu}


def pruefen(cfg, diff: bool, basis: str | None, staged: bool) -> tuple[int, int, int, list[str]]:
    pj = cfg["projekt"]
    aus = pj.get("pruefen", {}).get("ausschliessen", [])
    marker = cfg["meta"]["ausnahme_marker"]
    zeilen_out: list[str] = []
    fehler = hinweise = ausnahmen = 0

    def melde(ort, nid, schwere, text):
        nonlocal fehler, hinweise
        zeilen_out.append(f"{ort} [{nid}] {schwere}: {text}")
        if schwere == "fehler":
            fehler += 1
        else:
            hinweise += 1

    if diff or staged:
        geaendert, stat = _diff(basis, staged)
    else:
        geaendert, stat = {f: None for f in _alle_dateien()}, {}

    for rel in sorted(geaendert):
        if any(rel.startswith(x) for x in aus):
            continue
        pfad = ROOT / rel
        name = pfad.name
        neu_zeilen = geaendert[rel]
        if not pfad.exists():
            continue
        try:
            text = pfad.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            text = None
        zeilen = text.splitlines() if text is not None else []
        for norm in cfg["normen"]:
            for m in norm.get("muster", []):
                ziel = m["ziel"]
                if ziel == "befehl" or (m.get("nur_diff") and not (diff or staged)):
                    continue
                if any(rel.startswith(x) for x in m.get("ausser", [])):
                    continue
                if ziel == "dateiname":
                    if m["_rx"].search(name):
                        melde(rel, norm["id"], m["schwere"], m["meldung"])
                    continue
                if text is None or not any(passt(rel, g) for g in m.get("dateien", ["*"])):
                    continue
                if ziel == "fehlt":
                    if zeilen and zeilen[0].startswith("#!") and "bash" in zeilen[0] and not m["_rx"].search(text) \
                            and not any(f"{marker} {norm['id']}" in z for z in zeilen[:5]):
                        melde(rel, norm["id"], m["schwere"], m["meldung"])
                    continue
                for i, z in enumerate(zeilen, 1):
                    if neu_zeilen is not None and i not in neu_zeilen:
                        continue
                    if not m["_rx"].search(z.split(marker)[0]):  # Begründungstext im Marker zählt nicht
                        continue
                    vorher = zeilen[i - 2] if i > 1 else ""
                    if f"{marker} {norm['id']}" in z or f"{marker} {norm['id']}" in vorher:
                        ausnahmen += 1
                        continue
                    melde(f"{rel}:{i}", norm["id"], m["schwere"], m["meldung"])
        if name.endswith(".py") and text is not None:
            try:
                compile(text, str(pfad), "exec")
            except (SyntaxError, ValueError) as e:
                melde(rel, "S04-KEINE-ERFUNDENEN-APIS", "fehler", f"Python übersetzt nicht: {e}")

    if diff or staged:
        # SM (4): Merge-Tor – erhöhtes [freigabe] in normen/projekt.toml ist ein Fehler (nur die Inhaberin erhöht).
        # normen/ läuft in der Schleife oben nicht mit (ausschliessen), deshalb eigener Schritt; Basis wie beim Diff
        # (staged: HEAD), neuer Stand bei staged aus dem Index, sonst aus dem Arbeitsbaum.
        alt = _git_text("show", f"{('HEAD' if staged else basis) or 'HEAD'}:normen/projekt.toml")
        if alt is not None:  # fehlt die Datei auf der Basis: nichts prüfen
            try:
                neu = _git_text("show", ":normen/projekt.toml") if staged \
                    else (ROOT / "normen" / "projekt.toml").read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                neu = None
            if neu is not None:
                grund = _freigabe_erhoeht(alt, neu)
                if grund:
                    melde("normen/projekt.toml", "N07-KEIN-AUTO-MODUS", "fehler",
                          f"[freigabe] erhöht ({grund}) – nur die Inhaberin erhöht die Freigabestufe; Merge nur durch sie")
        for rel in sorted(geaendert):  # CQ: N05 – neu hinzugekommene Abhängigkeiten mit Namen (Hinweis, Entscheidung 3)
            if _ist_manifest(rel.rsplit("/", 1)[-1]) and not any(rel.startswith(x) for x in aus):
                neu, fehlertext = _neue_abhaengigkeiten(rel, basis, staged)
                if fehlertext:
                    melde(rel, "N05-KEINE-NEUEN-PAKETE", "hinweis", fehlertext)
                elif neu:
                    melde(rel, "N05-KEINE-NEUEN-PAKETE", "hinweis",
                          f"neue Abhängigkeiten: {', '.join(sorted(neu))} – Freigabe durch {inhaberin(cfg)} nötig.")
        tests = pj.get("pfade", {}).get("tests", [])
        for rel, nz in geaendert.items():
            if nz is not None and any(passt(rel, g) for g in tests):
                melde(rel, "N02-TESTS-SIND-TABU", "hinweis", f"Testdatei geändert – Review nötig (nur Orchestrator/{inhaberin(cfg)})")
        # G9: Asserts in Testdateien geändert oder ersatzlos entfernt? Vergleich über alle Testdateien des Diffs
        # gemeinsam – Verschiebungen (auch über Dateigrenzen) heben sich auf.
        weg_z, neu_z = _diff_zeilen(basis, staged)
        weg: Counter[str] = Counter()
        neu: Counter[str] = Counter()
        weg_datei: dict[str, list[str]] = {}
        # v16 (#61): Testdatei ganz gelöscht samt getestetem Altcode (N08) → Hinweis statt Fehler. Beleg: der Diff löscht
        # eine Nicht-Testdatei, deren Dateistamm als ganzes Wort in der gelöschten Testdatei vorkommt.
        geloescht = [z[2:] for z in _git(*(["diff", "--name-status", "--no-renames"]
                                           + (["--cached"] if staged else [basis or "HEAD"]))).splitlines()
                     if z.startswith("D\t")]
        # `__init__` steht in fast jeder Python-Testdatei – kein Beleg; Daten/Doku und Ausgeschlossenes auch nicht (V15b Nr. 9)
        ausgeschl = pj.get("pruefen", {}).get("ausschliessen", [])
        alt = [p for p in geloescht if not any(passt(p, g) for g in tests) and Path(p).stem != "__init__"
               and Path(p).suffix.lower() not in _G9_KEIN_CODE and not any(p.startswith(x) for x in ausgeschl)]
        for rel in geloescht:
            if rel not in weg_z or not any(passt(rel, g) for g in tests):
                continue
            # Beleg nur aus Importzeilen (Stamm als ganzes Wort in derselben Zeile); mehrzeilige Importe → kein Beleg
            importe = [z.strip() for z in weg_z[rel] if _G9_IMPORT_RX.search(z.strip())]
            code = next((p for p in alt if any(re.search(r"(?<!\w)" + re.escape(Path(p).stem) + r"(?!\w)", z)
                                               for z in importe)), None)
            if code is not None:
                anzahl = sum(1 for z in weg_z.pop(rel) if _ASSERT_RX.search(z.strip()))
                melde(rel, "N02-TESTS-SIND-TABU", "hinweis",
                      f"Testdatei gelöscht mit dem getesteten Code {code} ({anzahl} Asserts) – Review nötig "
                      f"(nur Orchestrator/{inhaberin(cfg)})")
        for rel, zeilen in weg_z.items():
            if any(passt(rel, g) for g in tests):
                for z in zeilen:
                    if _ASSERT_RX.search(z.strip()):
                        weg[z.strip()] += 1
                        weg_datei.setdefault(rel, []).append(z.strip())
        for rel, zeilen in neu_z.items():
            if any(passt(rel, g) for g in tests):
                for z in zeilen:
                    if _ASSERT_RX.search(z.strip()):
                        neu[z.strip()] += 1
        # nur als Kommentar (# … / // …) – erklärender Text in Doku/CHANGELOG ist keine Begründung
        begr_rx = re.compile(r"^\s*(#|//)\s*" + re.escape(f"{marker} N02-TESTS-SIND-TABU"))
        begruendet = sum(1 for zeilen in neu_z.values() for z in zeilen if begr_rx.search(z))
        ersatzlos = max(0, sum(weg.values()) - sum(neu.values()))
        rest = ersatzlos - begruendet
        if rest <= 0:
            ausnahmen += min(begruendet, ersatzlos)
        uebrig: list[tuple[str, str]] = []
        neu_rest = neu.copy()
        for rel in sorted(weg_datei):
            for z in weg_datei[rel]:
                if neu_rest[z] > 0:
                    neu_rest[z] -= 1
                else:
                    uebrig.append((rel, z))
        if rest > 0:
            for rel, z in uebrig[:rest]:
                melde(rel, "N02-TESTS-SIND-TABU", "fehler", f"Assert entfernt: {z[:100]}")
        else:
            je_datei: dict[str, list[str]] = {}
            for rel, z in uebrig:
                je_datei.setdefault(rel, []).append(z)
            for rel in sorted(je_datei):
                for z in je_datei[rel][:3]:
                    melde(rel, "N02-TESTS-SIND-TABU", "hinweis", f"Assert geändert: -{z[:100]}")
        # Auftragsliste gilt für die Arbeit externer Teams (--diff). Commits macht nur Claude (N10) – pre-commit
        # (--staged) misst sie deshalb nicht dagegen, sonst blockiert ein laufender Auftrag Claudes eigene Commits.
        globs = None if staged else _auftrag_globs()
        if globs is not None:
            if not _siegel_ok():
                melde(".normen-auftrag", "N06-NUR-ERLAUBTE-PFADE", "fehler",
                      "seit `normen.py auftrag` verändert (Prüfsumme passt nicht) – Rechte ausgeweitet? Auftrag neu vergeben.")
            for rel in geaendert:
                if rel != ".normen-auftrag" and not any(passt(rel, g) for g in globs):
                    melde(rel, "N06-NUR-ERLAUBTE-PFADE", "fehler", "geändert, steht aber nicht in .normen-auftrag")
        dateien, zeilen_sum = len(stat), sum(a + b for a, b in stat.values())
        mx = pj.get("pruefen", {})
        if dateien > mx.get("diff_max_dateien", 10**9) or zeilen_sum > mx.get("diff_max_zeilen", 10**9):
            melde("(Diff)", "S02-MINIMALE-LOESUNG", "hinweis", f"{dateien} Dateien / {zeilen_sum} Zeilen – Umfang prüfen")

    for pfad, soll in _sync_soll(cfg).items():
        ist = pfad.read_text(encoding="utf-8") if pfad.exists() else ""
        if ist != soll:
            melde(pfad.relative_to(ROOT).as_posix(), "NORMEN", "fehler", "veraltet – `python3 normen/normen.py sync` ausführen")
    for text in _herkunft_befunde(cfg):
        melde("normen/herkunft.toml", "NORMEN", "hinweis", text)
    for ort, text in _kontext_befunde():
        melde(ort, "S11-KURZER-KONTEXT", "hinweis", text)
    return fehler, hinweise, ausnahmen, zeilen_out


KONTEXT_MAX_BYTES, PLAN_MAX_ZEILEN = 8500, 300  # S11 (v22; v25: 8500 Byte, Entscheidung der Inhaberin 07.12.)


def _kontext_befunde() -> list[tuple[str, str]]:
    """S11: CLAUDE.md samt @-Importen (eine Ebene) und PLAN.md werden in jeder Sitzung geladen – Größe melden."""
    aus = []
    claude_md = ROOT / "CLAUDE.md"
    if claude_md.is_file():
        text = claude_md.read_text(encoding="utf-8", errors="replace")
        groesse = len(text.encode("utf-8"))
        for zeile in text.splitlines():
            if zeile.startswith("@") and len(zeile) > 1:
                ziel = (ROOT / zeile[1:].strip()).resolve()
                if ziel.is_file() and ROOT.resolve() in ziel.parents:
                    groesse += ziel.stat().st_size
        if groesse > KONTEXT_MAX_BYTES:
            aus.append(("CLAUDE.md", f"{groesse} Byte samt Importen (Ziel höchstens {KONTEXT_MAX_BYTES}) – kürzen, "
                                     "Einzelheiten nach docs/"))
    plan = ROOT / "PLAN.md"
    if plan.is_file():
        n = len(plan.read_text(encoding="utf-8", errors="replace").splitlines())
        if n > PLAN_MAX_ZEILEN:
            aus.append(("PLAN.md", f"{n} Zeilen (Ziel höchstens {PLAN_MAX_ZEILEN}) – Erledigtes nach archiv/"))
    return aus


# ---------------------------------------------------------------- Herkunft, Aktualisieren
HERKUNFT = HIER / "herkunft.toml"
STANDARD_QUELLE = "~/Documents/Projekte/claude-tools"


def _quelle(cfg, option: str | None = None) -> Path:
    o = option or cfg["projekt"].get("quelle", {}).get("pfad") or STANDARD_QUELLE
    return Path(os.path.realpath(os.path.expanduser(os.path.expandvars(o))))


def _von_hand_geaendert(herkunft: dict) -> list[str]:
    """Eingespielte Dateien, deren Prüfsumme nicht mehr zu herkunft.toml passt."""
    aus = []
    for rel, sha in herkunft.get("dateien", {}).items():
        p = ROOT / rel
        if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest() != sha:
            aus.append(rel)
    return aus


def _quell_version(quelle: Path) -> int | None:
    t = quelle / "vorlage" / "normen" / "normen.toml"
    if not t.exists():
        return None
    return tomllib.loads(t.read_text(encoding="utf-8"))["meta"]["version"]


def _herkunft_befunde(cfg) -> list[str]:
    if not HERKUNFT.exists():
        return ["fehlt – Normen mit `einrichten.sh` bzw. `normen.py aktualisieren` einspielen"]
    h = tomllib.loads(HERKUNFT.read_text(encoding="utf-8"))
    aus = [f"{rel} seit dem Einspielen von Hand geändert (Änderungen gehören in die Quelle)" for rel in _von_hand_geaendert(h)]
    qv = _quell_version(_quelle(cfg))
    if qv is not None and qv > h["quelle"]["version"]:
        aus.append(f"Quelle hat Normen v{qv}, eingespielt ist v{h['quelle']['version']} – `normen.py aktualisieren`"
                       " (ohne Rückfrage, danach selbst mergen)")
    return aus


def cmd_aktualisieren(a) -> int:
    cfg = laden()
    quelle = _quelle(cfg, a.quelle)
    skript = quelle / "agenten-normen" / "einrichten.sh"
    if not skript.exists():
        print(f"Quelle nicht gefunden: {skript} – Es wurde nichts verändert.", file=sys.stderr)
        return 1
    if HERKUNFT.exists():
        h = tomllib.loads(HERKUNFT.read_text(encoding="utf-8"))
        geaendert = _von_hand_geaendert(h)
        if geaendert:
            print("Von Hand geändert seit dem Einspielen: " + ", ".join(geaendert) +
                  f"\nÄnderungen erst in die Quelle übernehmen bzw. mit {inhaberin(cfg)} klären. Es wurde nichts verändert.",
                  file=sys.stderr)
            return 1
        print(f"Normen v{h['quelle']['version']} → v{_quell_version(quelle)} (Quelle {quelle})")
    pj = cfg["projekt"]["projekt"]
    befehl = ["bash", str(skript), str(ROOT), "--test", pj["testbefehl"], "--name", pj["name"]]
    r = subprocess.run(befehl)
    if r.returncode == 0:
        print(f"Abnahme jetzt: `{pj['testbefehl']}` und `python3 normen/normen.py pruefen --diff`.")
    return r.returncode


# ---------------------------------------------------------------- Rückmeldungen
MELDE_ARTEN = ["agent-verhalten", "zu-streng", "zu-locker", "ablauf", "fehler"]
DATENSCHUTZ = [
    ("E-Mail-Adresse", r"[\w.+-]+@[\w-]+(\.[\w-]+)+"),
    ("IBAN", r"\b[A-Z]{2}\d{2}(\s?[A-Z0-9]{4}){3,7}\b"),
    ("Telefonnummer", r"(\+\d{2}|\b0\d{2,4})[\s/-]?\d{3,}[\s/-]?\d{2,}\b"),
]


def _datenschutz_muster(cfg) -> list[tuple[str, re.Pattern]]:
    """N03-Inhaltsmuster und DATENSCHUTZ (E-Mail, IBAN, Telefon) – für melden (Funde) und das Protokoll (Schwärzen)."""
    muster = [(f"{n['id']}", m["_rx"]) for n in cfg["normen"] if n["id"].startswith("N03")
              for m in n.get("muster", []) if m["ziel"] == "inhalt"]
    return muster + [(name, re.compile(rx)) for name, rx in DATENSCHUTZ]


def _schwaerzen(cfg, text: str) -> str:
    """Datenschutzmuster, Geheimnis-Inhalte und gesperrte Pfade durch [geschwärzt] ersetzen (vor dem Kürzen)."""
    for _name, rx in [*_datenschutz_muster(cfg), *((art, rx) for rx, art in _GEHEIM_INHALT)]:
        text = rx.sub("[geschwärzt]", text)
    for sp in cfg["projekt"].get("pfade", {}).get("gesperrt", []):
        if sp:
            text = re.sub(r"[^\s'\"]*" + re.escape(sp) + r"[^\s'\"]*", "[geschwärzt]", text, flags=re.IGNORECASE)  # ganzes Pfadwort
    return text


def _protokoll_pfad() -> Path:
    return Path(os.path.expanduser(os.environ.get("NORMEN_PROTOKOLL") or PROTOKOLL_STANDARD))


def _protokoll_anhaengen(eintrag: dict) -> None:
    """Eine JSON-Zeile mit einem einzigen write anhängen (O_APPEND: mehrere Sitzungen parallel), Datei mit Rechten 600."""
    pfad = _protokoll_pfad()
    pfad.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(pfad, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
    try:
        os.write(fd, (json.dumps(eintrag, ensure_ascii=False) + "\n").encode("utf-8"))
    finally:
        os.close(fd)


def _protokoll_eintrag(cfg, rolle: str, werkzeug: str, data: dict, tool: str, eingabe, stufe: str, entscheid: str,
                       gruende: list[str]) -> dict:
    """Eintrag für eine Hook-Entscheidung fragen/nein: Bash-Befehl, sonst nur der Pfad, bei mcp__* nur der Tool-Name;
    alles geschwärzt, dann gekürzt."""
    e = eingabe if isinstance(eingabe, dict) else {}
    if tool.startswith("mcp__"):
        inhalt = tool  # nur der Tool-Name, nie die Argumente
    elif "command" in e or "cmd" in e:
        inhalt = str(e.get("command") or e.get("cmd") or "")
    else:
        inhalt = str(e.get("file_path") or e.get("path") or e.get("notebook_path") or "")
    gruende_s = [_schwaerzen(cfg, g)[:PROTOKOLL_KUERZE] for g in gruende]
    return {"zeit": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "projekt": ROOT.name, "rolle": rolle, "werkzeug": werkzeug,
            "tool": tool, "stufe": stufe, "freigabestufe": cfg.get("freigabe", {}).get("stufe"), "entscheid": entscheid,
            "normen": sorted({m for g in gruende for m in re.findall(r"\b[NS]\d{2}-[A-Z0-9-]+[A-Z0-9]", g)}),
            "gruende": gruende_s, "inhalt": _schwaerzen(cfg, inhalt)[:PROTOKOLL_KUERZE],
            "session_id": data.get("session_id"), "tool_use_id": data.get("tool_use_id"),
            "permission_mode": data.get("permission_mode")}


def _protokoll_marke() -> datetime | None:
    """Marke (zuletzt ausgewertet) als ISO-Zeitstempel; fehlt → None, ohne Zeitzone → lokal; kaputt → ValueError
    (der Aufrufer meldet ihn – nicht still „keine Marke“, sonst zählte alles als neu)."""
    marke = _protokoll_pfad().with_suffix(".marke")
    if not marke.is_file():
        return None
    dt = datetime.fromisoformat(marke.read_text(encoding="utf-8").strip())
    return dt if dt.tzinfo is not None else dt.astimezone()


def _protokoll_marke_setzen() -> None:
    """Marke auf jetzt setzen (Datei anlegen/überschreiben, Rechte 600)."""
    marke = _protokoll_pfad().with_suffix(".marke")
    marke.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(marke, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    try:
        os.write(fd, (datetime.now().astimezone().isoformat(timespec="seconds") + "\n").encode("utf-8"))
    finally:
        os.close(fd)


def _protokoll_zeilen() -> tuple[list[dict], int]:
    """Alle Protokoll-Zeilen als Dicts plus Anzahl unlesbarer Zeilen; Datei fehlt → leer, 0."""
    pfad = _protokoll_pfad()
    if not pfad.is_file():
        return [], 0
    eintraege, unlesbar = [], 0
    with open(pfad, "r", encoding="utf-8", errors="replace") as f:
        for zeile in f:
            zeile = zeile.strip()
            if not zeile:
                continue
            try:
                e = json.loads(zeile)
            except json.JSONDecodeError:
                unlesbar += 1
                continue
            if isinstance(e, dict):
                eintraege.append(e)
            else:
                unlesbar += 1
    return eintraege, unlesbar


def _protokoll_zeit(e: dict) -> datetime | None:
    """zeit-Feld als aware datetime (ohne Offset: lokal annehmen); unlesbar → None."""
    try:
        dt = datetime.fromisoformat(str(e.get("zeit") or ""))
    except ValueError:
        return None
    return dt if dt.tzinfo is not None else dt.astimezone()


def cmd_hook_nach(a) -> int:
    """v18: PostToolUse/PostToolUseFailure – Ausgang zu einem protokollierten fragen-Eintrag nachtragen.
    Liest nur das Dateiende (letzte 64 KiB, davon die letzten 200 vollständigen Zeilen). Immer Exit 0, nie Ausgabe
    auf stdout; Fehler als eine Zeile auf stderr."""
    try:
        roh = sys.stdin.read()
        data = json.loads(roh) if roh.strip() else {}
        if not isinstance(data, dict):
            return 0
        event = str(data.get("hook_event_name") or "")
        tid = str(data.get("tool_use_id") or "")
        if event not in ("PostToolUse", "PostToolUseFailure") or not tid:
            return 0
        pfad = _protokoll_pfad()
        if not pfad.exists():  # noch kein Eintrag → nichts nachzutragen (kein Fehler bei jedem Werkzeugaufruf)
            return 0
        with open(pfad, "rb") as f:
            f.seek(0, 2)
            n = f.tell()
            f.seek(max(0, n - 65536))
            roh_datei = f.read()
        zeilen = roh_datei.decode("utf-8", "replace").splitlines()
        if n > 65536 and zeilen:
            zeilen = zeilen[1:]  # erste, evtl. angeschnittene Zeile verwerfen
        fragen = schon = False
        for zeile in zeilen[-200:]:
            try:
                e = json.loads(zeile)
            except json.JSONDecodeError:
                continue
            if not isinstance(e, dict) or e.get("tool_use_id") != tid:
                continue
            if e.get("entscheid") == "fragen":
                fragen = True
            if "ausgang" in e:
                schon = True
        if fragen and not schon:
            _protokoll_anhaengen({"zeit": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "tool_use_id": tid,
                                  "session_id": data.get("session_id"),
                                  "ausgang": "ausgefuehrt" if event == "PostToolUse" else "fehlgeschlagen"})
    except Exception as e:  # normen-ausnahme: N08-KEINE-ALTLASTEN – Nach-Hook darf den Werkzeuglauf nie stören
        print(f"Normen-Protokoll hook-nach nicht geschrieben ({type(e).__name__}: {e})", file=sys.stderr)
    return 0


def cmd_hook_frage(a) -> int:
    """SM (3.9): PermissionRequest – Claude Code fragt selbst nach einer Freigabe; zählt als Eintrag
    entscheid = "claude-code-fragt" mit demselben Feldsatz wie eine Hook-Entscheidung (kein tool_use_id im
    Hook-JSON). Immer Exit 0, nie Ausgabe auf stdout (Claude Code läse sie als Entscheidung); Fehler als eine
    Zeile auf stderr (Vorbild: cmd_hook_nach)."""
    try:
        roh = sys.stdin.read()
        data = json.loads(roh) if roh.strip() else {}
        if not isinstance(data, dict) or not data.get("tool_name"):
            return 0
        tool = str(data.get("tool_name"))
        eingabe = data.get("tool_input") or {}
        _protokoll_anhaengen(_protokoll_eintrag(laden(), "claude", a.werkzeug, data, tool, eingabe,
                                                "fragen", "claude-code-fragt", []))
    except Exception as e:  # normen-ausnahme: N08-KEINE-ALTLASTEN – Frage-Hook darf den Werkzeuglauf nie stören
        print(f"Normen-Protokoll hook-frage nicht geschrieben ({type(e).__name__}: {e})", file=sys.stderr)
    return 0


def _protokoll_faellig() -> int:
    """v18: SessionStart-Hinweis – genau eine Zeile mit Anzahl + Datum, nie Inhalte/Projekte/Gründe; Schwellen
    PROTOKOLL_FAELLIG_TAGE (Marke bzw. ältester Eintrag mindestens so alt) und PROTOKOLL_FAELLIG_ANZAHL.
    SM (3.7): weicht die Stufe von 2 ab, als Erstes die Zeile „Freigabestufe N (Name; Quelle)“ – sie landet im
    Sitzungskontext (Stufe 2 = Verhalten bis v27 bleibt still); scheitert laden() mit ValueError, steht dort
    „Freigabestufe nicht bestimmbar: … – der Hook sperrt“ (fail-closed)."""
    try:
        f = laden()["freigabe"]
        if f["stufe"] != FREIGABE_STANDARD:
            print(_freigabe_zeile(f))
    except ValueError as e:
        print(f"Freigabestufe nicht bestimmbar: {e} – der Hook sperrt")
    eintraege, _unlesbar = _protokoll_zeilen()
    marke = _protokoll_marke()
    neu = []
    for e in eintraege:
        if "ausgang" in e:
            continue
        dt = _protokoll_zeit(e)
        if dt is None or (marke is not None and dt < marke):
            continue
        neu.append(dt)
    n = len(neu)
    if n == 0:
        return 0
    jetzt = datetime.now().astimezone()
    if marke is not None:
        alt_genug = (jetzt - marke) >= timedelta(days=PROTOKOLL_FAELLIG_TAGE)
        datum = marke.date().isoformat()
    else:
        aeltestes = min(neu)
        alt_genug = (jetzt - aeltestes) >= timedelta(days=PROTOKOLL_FAELLIG_TAGE)
        datum = aeltestes.date().isoformat()
    if alt_genug or n >= PROTOKOLL_FAELLIG_ANZAHL:
        print(f"Normen-Protokoll: {n} neue Einträge seit {datum} – in claude-tools auswerten (`normen.py protokoll`)")
    return 0


def cmd_protokoll(a) -> int:
    """v18: Auswertung des Normen-Protokolls – Tabelle je (Norm, Projekt) seit Marke/--seit/--alle; --gelesen setzt
    die Marke. --faellig (SessionStart-Hook): keine Tabelle, nur Anzahl + Datum ab den Schwellen."""
    try:
        if a.faellig:
            return _protokoll_faellig()
        eintraege, unlesbar = _protokoll_zeilen()
        seit, seit_text = None, "Beginn"
        if a.seit is not None:
            try:
                seit = datetime.strptime(a.seit, "%Y-%m-%d").astimezone()
            except ValueError:
                print(f"--seit erwartet ein Datum JJJJ-MM-TT, nicht {a.seit!r}", file=sys.stderr)
                return 2
            seit_text = a.seit
        elif not a.alle:
            marke = _protokoll_marke()
            if marke is not None:
                seit, seit_text = marke, marke.date().isoformat()
        ausgaenge = {e.get("tool_use_id"): e.get("ausgang") for e in eintraege if "ausgang" in e and e.get("tool_use_id")}
        gewaehlt = []
        for e in eintraege:
            if "ausgang" in e:
                continue
            dt = _protokoll_zeit(e)
            if dt is None:
                unlesbar += 1
            elif seit is None or dt >= seit:
                gewaehlt.append(e)
        print(f"Normen-Protokoll: {len(gewaehlt)} Einträge seit {seit_text}")
        if unlesbar:
            print(f"{unlesbar} unlesbare Zeilen")
        gruppen: dict = {}
        gruende: Counter = Counter()
        beispiele: dict = {}
        stufen: dict = {}  # SM (3.9): je (Freigabestufe, permission_mode) → [fragen, nein, Claude Code fragt]
        for e in gewaehlt:
            projekt = str(e.get("projekt") or "")
            s, m = e.get("freigabestufe"), e.get("permission_mode")
            zaehler = stufen.setdefault((str(s) if s is not None else "–", str(m) if m else "–"), [0, 0, 0])
            if e.get("entscheid") == "claude-code-fragt":  # eigene Rückfrage von Claude Code: nur im Stufen-Block zählen
                zaehler[2] += 1
                continue
            if e.get("entscheid") == "nein":
                zaehler[1] += 1
            else:
                zaehler[0] += 1
            normen = [str(x) for x in (e.get("normen") or [])] or ["(ohne Norm)"]
            for grund in e.get("gruende") or []:  # je Eintrag einmal, nicht je Norm
                gruende[str(grund)] += 1
            for norm in normen:
                g = gruppen.setdefault((norm, projekt), [0, 0, 0, 0, 0])  # fragen, ausgeführt, fehlgeschlagen, kein Beleg, nein
                if e.get("entscheid") == "nein":
                    g[4] += 1
                else:
                    g[0] += 1
                    aus = ausgaenge.get(e.get("tool_use_id"))
                    if aus == "ausgefuehrt":
                        g[1] += 1
                    elif aus == "fehlgeschlagen":
                        g[2] += 1
                    else:
                        g[3] += 1
                inhalt = str(e.get("inhalt") or "")
                if inhalt and inhalt not in beispiele.setdefault(norm, []):
                    beispiele[norm].append(inhalt)
        for (norm, projekt), g in sorted(gruppen.items()):
            print(f"{norm} {projekt}: fragen {g[0]} (ausgeführt {g[1]}, fehlgeschlagen {g[2]}, kein Beleg {g[3]}), nein {g[4]}")
        print("Je Freigabestufe und Modus:")
        for (s, m), z in sorted(stufen.items()):
            print(f"  Stufe {s} / {m}: fragen {z[0]}, nein {z[1]}, Claude Code fragt {z[2]}")
        print("Häufigste Gründe:")
        for grund, anzahl in gruende.most_common(10):
            print(f"  {anzahl} {grund}")
        print("Beispiele:")
        for norm in sorted(beispiele):
            print(f"  {norm}:")
            for inhalt in beispiele[norm][:3]:
                print(f"    {inhalt[:120]}")
        if a.gelesen:
            _protokoll_marke_setzen()
        return 0
    except Exception as e:  # normen-ausnahme: N08-KEINE-ALTLASTEN – Auswertung darf den Hook-Lauf nie stören
        print(f"Normen-Protokoll nicht ausgewertet ({type(e).__name__}: {e})", file=sys.stderr)
        return 0 if a.faellig else 1


def _datenschutz_funde(cfg, text: str) -> list[str]:
    funde = []
    muster = _datenschutz_muster(cfg)
    for i, z in enumerate(text.splitlines(), 1):
        for name, rx in muster:
            if rx.search(z):
                funde.append(f"Zeile {i}: {name}")
        for s in cfg["projekt"].get("pfade", {}).get("gesperrt", []):
            if s and s.casefold() in z.casefold():
                funde.append(f"Zeile {i}: gesperrter Pfad {s}")
    return funde


MELDE_ABSCHNITTE = ("Ziel", "Befund", "Beleg", "Vorschlag", "Betroffene Dateien")  # v21 (S09): Pflichtabschnitte
RUECKMELDE_DATEI = "~/.config/claude-tools/rueckmeldung-repo.txt"  # v21: privates Ziel, nur lokal, nie in einem Repository
REPO_MUSTER = re.compile(r"[A-Za-z0-9][A-Za-z0-9-]*/[A-Za-z0-9._-]+")  # kein führendes `-` (gh läse es als Option)
RUECKMELDE_VORLAGE = "docs/rueckmeldung-vorlage.md (Quelle: claude-tools/vorlage/docs/)"
# Vorlagen-Platzhalter: eine Zeile `<…>` mit Leerzeichen darin; nicht `<!--`, `<https:…>`, `<details>`
_PLATZHALTER = re.compile(r"^[ \t]*<(?!!--|[A-Za-z][A-Za-z0-9+.-]*:)[^>\n]*\s[^>\n]*>[ \t]*$", re.MULTILINE)


def _ohne_codebloecke(text: str) -> str:
    """Review TD1: Fenced Code Blocks zeilenweise entschärfen – ihr Inhalt zählt als Inhalt des Abschnitts, aber eine
    `##`-Zeile darin ist keine Überschrift (eingerückt). Öffnend ist nur eine Zeile aus ≥ 3 ` oder ~ plus Info-Text
    ohne weiteres `; schließend eine Zeile nur aus demselben Zeichen, mindestens so lang; ohne Schluss bis zum Ende.
    Die Zaunzeilen selbst zählen nicht (ein leerer Block ist leer)."""
    aus, zaun = [], None
    for z in text.split("\n"):
        if zaun is None:
            m = re.fullmatch(r"[ \t]{0,3}(`{3,}|~{3,})([^`]*)", z)
            if m:
                zaun = m.group(1)
            else:
                aus.append(z)
        elif re.fullmatch(rf"[ \t]{{0,3}}{re.escape(zaun[0])}{{{len(zaun)},}}[ \t]*", z):
            zaun = None
        else:
            aus.append("\t" + z)
    return "\n".join(aus)


def _fehlende_abschnitte(text: str) -> list[str]:
    """v21 (S09): Pflichtabschnitte `## <Abschnitt>`, die fehlen oder an keiner Stelle Inhalt haben (Review TD1:
    Zeilenenden vereinheitlicht, Überschriften in Codeblöcken zählen nicht, doppelte Überschrift: eine mit Inhalt
    genügt; `## Ziel:`, `## Ziel ##` und Groß-/Kleinschreibung gleich). Platzhalterzeilen der Vorlage zählen nicht."""
    text = _ohne_codebloecke(text.replace("\r\n", "\n").replace("\r", "\n"))
    teile = re.split(r"^##[ \t]+(.+?)[ \t]*$", text, flags=re.MULTILINE)
    gefuellt = {re.sub(r"[ \t]*(#+|:)$", "", teile[i].strip()).casefold() for i in range(1, len(teile) - 1, 2)
                if _PLATZHALTER.sub("", teile[i + 1]).strip()}
    return [f"## {n}" for n in MELDE_ABSCHNITTE if n.casefold() not in gefuellt]


def _rueckmelde_ziel(pj: dict) -> tuple[str, str]:
    """v21: (repo, fehler). `[rueckmeldung].repo` in projekt.toml ist eine ausdrückliche Abweichung je Projekt;
    sonst genau eine Zeile `<besitzer>/<repo>` aus der lokalen Datei. Beide Wege prüfen dasselbe Muster; Fehler nennen
    nur die Herkunft, nie den Inhalt."""
    repo = str(pj.get("rueckmeldung", {}).get("repo", "")).strip()
    if repo:
        if not REPO_MUSTER.fullmatch(repo):
            return "", "Ungültiges Ziel in [rueckmeldung].repo (normen/projekt.toml): erwartet <besitzer>/<repo>."
        return repo, ""
    datei = Path(RUECKMELDE_DATEI).expanduser()
    if not datei.is_file():
        return "", (f"Kein Ziel: {RUECKMELDE_DATEI} fehlt (eine Zeile <besitzer>/<repo>, ein PRIVATES Repository); "
                    "abweichend je Projekt [rueckmeldung].repo in normen/projekt.toml.")
    zeilen = [z.strip() for z in datei.read_text(encoding="utf-8-sig").splitlines() if z.strip()]
    if len(zeilen) != 1 or not REPO_MUSTER.fullmatch(zeilen[0]):
        return "", f"Ungültiges Ziel in {RUECKMELDE_DATEI}: erwartet genau eine Zeile <besitzer>/<repo>."
    return zeilen[0], ""


def cmd_melden(a) -> int:
    cfg = laden()
    text = Path(a.text_datei).read_text(encoding="utf-8")
    funde = _datenschutz_funde(cfg, a.titel + "\n" + text)
    if funde:
        print("Nicht gesendet – Text enthält möglicherweise Geheimnisse oder personenbezogene Daten:\n  " +
              "\n  ".join(funde), file=sys.stderr)
        return 1
    fehlend = _fehlende_abschnitte(text)
    if fehlend:
        print(f"Nicht gesendet – Abschnitte fehlen oder sind leer (S09, Vorlage {RUECKMELDE_VORLAGE}):\n  " +
              "\n  ".join(fehlend), file=sys.stderr)
        return 64
    body = "\n".join([
        f"**Art:** {a.art}  ",
        f"**Projekt:** {ROOT.name}  ",
        f"**Normen:** v{cfg['meta']['version']}  ",
        f"**Agent/Rolle:** {a.agent or '–'}  ",
        f"**Norm:** {a.norm or '–'}  ",
        f"**Stufe:** {a.stufe or '–'}",
        "", text.strip(), "",
        "_Gesendet mit `normen.py melden`._", ""])
    ordner = ROOT / ".normen" / "rueckmeldungen"
    ordner.mkdir(parents=True, exist_ok=True)
    kopie = ordner / f"{time.strftime('%Y%m%d-%H%M%S')}-{a.art}.md"
    kopie.write_text(f"# {a.titel}\n\n{body}", encoding="utf-8")
    print(f"Lokale Kopie: {kopie.relative_to(ROOT)}")
    if a.trocken:
        print("Trocken – nichts gesendet.")
        return 0
    repo, fehler = _rueckmelde_ziel(cfg["projekt"])
    if fehler:
        print(fehler, file=sys.stderr)
        return 1
    r = subprocess.run(["gh", "repo", "view", repo, "--json", "visibility", "-q", ".visibility"],
                       capture_output=True, text=True)
    if r.returncode != 0:  # Review TD1: den privaten Namen nie ausgeben, auch nicht aus der gh-Meldung
        print(f"Ziel nicht prüfbar: {r.stderr.strip().replace(repo, '<Ziel>')}", file=sys.stderr)
        return 1
    if r.stdout.strip() != "PRIVATE":
        print(f"Nicht gesendet: Ziel ist nicht privat ({r.stdout.strip()}). Rückmeldungen nur an private Repositories.",
              file=sys.stderr)
        return 1
    basis = ["gh", "issue", "create", "--repo", repo, "--title", a.titel, "--body-file", str(kopie)]
    labels = ["rueckmeldung", f"art:{a.art}"] + ([f"stufe:{a.stufe}"] if a.stufe else [])  # v16 (#75): Stufe als Label
    r = subprocess.run(basis + [x for lb in labels for x in ("--label", lb)], capture_output=True, text=True)
    if r.returncode != 0 and "label" in r.stderr.lower():
        r = subprocess.run(basis, capture_output=True, text=True)
        if r.returncode == 0:
            print(f"Hinweis: Labels fehlen im Ziel ({', '.join(labels)}; `gh label create` im Rückmelde-Repository) – "
                  "Issue ohne Labels angelegt.")
    if r.returncode != 0:
        print(f"Senden fehlgeschlagen: {r.stderr.strip().replace(repo, '<Ziel>')} – Text liegt in {kopie.relative_to(ROOT)}.",
              file=sys.stderr)
        return 1
    print("Gesendet: " + r.stdout.strip().replace(repo, "<Ziel>"))
    return 0


def cmd_pruefen(a) -> int:
    cfg = laden()
    diff = a.diff is not None
    fehler, hinweise, ausnahmen, aus = pruefen(cfg, diff, a.diff or None, a.staged)
    print("\n".join(aus + [f"— {fehler} Fehler, {hinweise} Hinweise, {ausnahmen} begründete Ausnahmen "
                           f"(Normen v{cfg['meta']['version']}, {'Diff' if diff or a.staged else 'gesamt'})"]))
    return 0 if a.nur_melden or fehler == 0 else 1


# ---------------------------------------------------------------- Stop, Auftrag, Sync
def cmd_stop(a) -> int:
    cfg = laden()
    try:
        data = json.loads(sys.stdin.read() or "{}")
    except json.JSONDecodeError:
        data = {}
    try:
        if not _git("status", "--porcelain").strip():
            return 0
    except (OSError, subprocess.CalledProcessError):
        return 0
    if AUFTRAG.exists():  # Team arbeitet noch: Zwischenstand nicht abnehmen; Abnahme nach `auftrag --ende`
        print(json.dumps({"systemMessage": "Agenten-Normen: Team-Auftrag läuft (.normen-auftrag) – Test und Diff-Prüfung "
                          "nach `normen.py auftrag --ende`."}, ensure_ascii=False))
        return 0
    probleme = []
    test = cfg["projekt"]["projekt"]["testbefehl"]
    r = subprocess.run(test, shell=True, cwd=ROOT, capture_output=True, text=True, timeout=540)  # normen-ausnahme: N09-SICHERE-MUSTER – Testbefehl aus projekt.toml
    if r.returncode != 0:
        probleme.append(f"`{test}` schlägt fehl:\n" + "\n".join((r.stdout + r.stderr).splitlines()[-25:]))
    q = _q_check_text(cfg)  # CQ (N12): Linter/Typprüfung getrennt vom Testbefehl, eigene Frist
    if q:
        probleme.append(q)
    fehler, _, _, aus = pruefen(cfg, True, "HEAD", False)
    if fehler:
        probleme.append("`normen.py pruefen --diff` meldet Fehler:\n" + "\n".join(x for x in aus if " fehler: " in x))
    if not probleme:
        return 0
    text = f"Agenten-Normen (N04): Vor dem Abschluss beheben oder {inhaberin(cfg)} den Befund melden.\n\n" + "\n\n".join(probleme)
    if data.get("stop_hook_active"):
        print(json.dumps({"systemMessage": text}, ensure_ascii=False))
        return 0
    print(json.dumps({"decision": "block", "reason": text}, ensure_ascii=False))
    return 0


# ---------------------------------------------------------------- Qualitätstor (Paket CQ, N12)
# Sprach-Sets (Werkzeuge, fix-/check-Befehle, Vorlagen) stehen als Daten in normen/qualitaet/sets.toml; das Projekt
# aktiviert Sets in projekt.toml [qualitaet].sprachen. Ohne aktivierte Sprache sind fix, check und Schreibschutz ein No-op.
QUALITAET_SETS = HIER / "qualitaet" / "sets.toml"
# Vorgabe für [pfade].konfig (projekt.toml wird von `aktualisieren` nicht überschrieben): Manifeste, Lockfiles,
# Linter-/Prüfkonfiguration, CI. Exakte Namen (Vorlagen heißen *.vorlage und passen nicht).
QUALITAET_KONFIG = [
    "pyproject.toml", "requirements*.txt", "package.json", "Package.swift",
    "uv.lock", "poetry.lock", "package-lock.json", "pnpm-lock.yaml", "yarn.lock", "bun.lock", "bun.lockb", "Package.resolved",
    "ruff.toml", ".ruff.toml", "setup.cfg", "mypy.ini", "biome.json", "biome.jsonc", "tsconfig.json", "tsconfig.*.json",
    "knip.json", "knip.jsonc", ".oxlintrc.json", ".stylelintrc", ".stylelintrc.json", ".stylelintrc.yaml", ".stylelintrc.yml",
    "stylelint.config.js", "stylelint.config.mjs", "stylelint.config.cjs", ".htmlvalidate.json", ".shellcheckrc",
    ".editorconfig", ".swiftlint.yml", ".swift-format", ".squawk.toml", ".sqlfluff", ".jscpd.json", ".opengrep/**",
    ".pre-commit-config.yaml", "prek.toml", ".github/workflows/**",
    "ty.toml", "pytest.ini", "tox.ini", ".coveragerc", "alembic.ini", "eslint.config.js", "eslint.config.mjs",
    "eslint.config.cjs", ".eslintrc", ".eslintrc.json", ".eslintrc.js", ".eslintrc.cjs", ".prettierrc", ".prettierrc.json",
    ".prettierrc.yaml", ".prettierrc.yml", "Cargo.toml", "Cargo.lock", "go.mod", "go.sum",
]
# Projektwert [pfade].konfig ERSETZT diese Vorgabe (wie alle [pfade]-Listen); zum Ergänzen die Vorgabe mit abschreiben.
# uv run --no-sync: der Hook installiert nie selbst (N05) – fehlt das Werkzeug in der Umgebung, meldet der Befehl einen Fehler.
QUALITAET_AUFRUFE = {"direkt": [], "uv run": ["uv", "run", "--no-sync"], "pnpm exec": ["pnpm", "exec"]}
QUALITAET_FRIST_FIX = 30      # s je fix-Befehl (Edit-Hook: Vorlage-timeout 120 s)
QUALITAET_FRIST_CHECK = 300   # s für alle check-Befehle zusammen (Stop: Test 540 s + check 300 s < Hook-timeout 900 s)
QUALITAET_ZEILEN = 25         # Restfehler je Befehl, die an das Modell gehen
QUALITAET_WIEDERHOLUNGEN = 2  # Vibe post_agent: so oft den Turn mit den Restfehlern wiederholen lassen, dann durchlassen
_REQ_NAME_RX = re.compile(r"^\s*([A-Za-z0-9][A-Za-z0-9._-]*)")
_SWIFT_PAKET_RX = re.compile(r'\.package\s*\([^)]*?\b(?:url|path)\s*:\s*"([^"]+)"', re.S)
_DEP_FELDER_NPM = ("dependencies", "devDependencies", "peerDependencies", "optionalDependencies")


def _q_projekt(cfg: dict) -> dict:
    q = cfg["projekt"].get("qualitaet", {})
    return {"sprachen": list(q.get("sprachen", [])), "zusatz": list(q.get("zusatz", [])),
            "migrationen": list(q.get("migrationen", [])), "aufruf": dict(q.get("aufruf", {}))}


def _q_aktiv(cfg: dict) -> bool:
    return bool(_q_projekt(cfg)["sprachen"])


def _q_konfig(cfg: dict, rel: str) -> bool:
    """rel passt auf [pfade].konfig (Vorgabe QUALITAET_KONFIG) – Schreibschutz nur bei aktivem Qualitätstor."""
    globs = cfg["projekt"].get("pfade", {}).get("konfig", QUALITAET_KONFIG)
    return _q_aktiv(cfg) and any(passt(rel, g) for g in globs)


def _q_einheiten(cfg: dict) -> list[dict]:
    """Aktive Sets und Zusätze als Einheiten {name, dateien, aufruf, werkzeuge, fix, check}. Unbekannte Namen → ValueError
    (kein stilles Überspringen, N08)."""
    pj = _q_projekt(cfg)
    daten = tomllib.loads(QUALITAET_SETS.read_text(encoding="utf-8"))
    sets, zusatz = daten.get("set", {}), daten.get("zusatz", {})
    einheiten = []
    for name in pj["sprachen"]:
        if name not in sets:
            raise ValueError(f"[qualitaet].sprachen: unbekanntes Set {name!r} (bekannt: {', '.join(sorted(sets))})")
        einheiten.append({"name": name, **sets[name]})
    for name in pj["zusatz"]:
        if name not in zusatz:
            raise ValueError(f"[qualitaet].zusatz: unbekannter Zusatz {name!r} (bekannt: {', '.join(sorted(zusatz))})")
        z = zusatz[name]
        basis = sets.get(z.get("set", ""), {})
        if z.get("set") not in pj["sprachen"] and z.get("set") != "uebergreifend":
            raise ValueError(f"[qualitaet].zusatz: {name!r} gehört zum Set {z.get('set')!r}, das nicht aktiv ist")
        einheiten.append({"name": name, "dateien": z.get("dateien", basis.get("dateien", ["*"])),
                          "dateien_aus": z.get("dateien_aus", basis.get("dateien_aus")),  # sqlfluff erbt migrationen
                          "aufruf": z.get("aufruf", basis.get("aufruf", "direkt")), "werkzeuge": z.get("werkzeuge", []),
                          "fix": z.get("fix", []), "check": z.get("check", [])})
    for e in einheiten:
        e["aufruf"] = pj["aufruf"].get(e["name"], e.get("aufruf", "direkt"))
        if e["aufruf"] not in QUALITAET_AUFRUFE:
            raise ValueError(f"{e['name']}: unbekannter Aufruf {e['aufruf']!r} (erlaubt: {', '.join(QUALITAET_AUFRUFE)})")
        if e.get("dateien_aus") == "migrationen":
            e["dateien"] = pj["migrationen"]
    return einheiten


def _q_werkzeuge() -> dict:
    return tomllib.loads(QUALITAET_SETS.read_text(encoding="utf-8")).get("werkzeug", {})


def _q_fehlt(cfg: dict, e: dict, werkzeuge: dict) -> list[str]:
    """Meldungen für fehlende Werkzeuge einer Einheit (direkt: das Programm aus version_befehl, z. B. `tsc` für typescript;
    sonst uv/pnpm – ob das Paket dort installiert ist, zeigt `qualitaet werkzeuge`, und der Befehl selbst scheitert)."""
    aus = []
    for w in e.get("werkzeuge", []):
        prog = (werkzeuge.get(w, {}).get("version_befehl", [w])[0] if e["aufruf"] == "direkt"
                else QUALITAET_AUFRUFE[e["aufruf"]][0])
        if shutil.which(prog) is None:
            hinweis = werkzeuge.get(w, {}).get("installation", "siehe normen/qualitaet/sets.toml")
            aus.append(f"Werkzeug `{prog}` fehlt (Set {e['name']}) – nicht selbst installieren (N05): anhalten und "
                       f"{inhaberin(cfg)} melden. Installation: {hinweis}")
    return aus


def _q_ausfuehren(argv: list[str], frist: float) -> tuple[int, str]:
    if frist <= 0:
        return 124, f"Gesamtfrist von {QUALITAET_FRIST_CHECK} s erschöpft – nicht mehr gestartet"
    try:
        r = subprocess.run(argv, cwd=ROOT, capture_output=True, text=True, timeout=frist)
    except FileNotFoundError:
        return 127, f"`{argv[0]}` nicht gefunden"
    except subprocess.TimeoutExpired:
        return 124, f"Frist von {int(frist)} s überschritten"
    return r.returncode, "\n".join((r.stdout + r.stderr).strip().splitlines()[-QUALITAET_ZEILEN:])


def _q_arg(rel: str) -> str:
    """Dateiname als Argument: führendes `-` würde ein Werkzeug als Option lesen (`-w.sh` bei shfmt) → `./-w.sh`."""
    return "./" + rel if rel.startswith("-") else rel


def _q_dateien(e: dict, ausschliessen: list[str], filter_globs: list[str] | None) -> list[str]:
    """Vorhandene Projektdateien der Einheit ohne [pruefen].ausschliessen (gelöschte, noch getrackte Dateien nicht);
    filter_globs aus `{dateien:*.html}` engt weiter ein."""
    return [f for f in _alle_dateien() if any(passt(f, g) for g in e.get("dateien", []))
            and not any(f.startswith(x) for x in ausschliessen)
            and (filter_globs is None or any(passt(f, g) for g in filter_globs)) and (ROOT / f).is_file()]


def _q_lauf(cfg: dict, art: str, datei: str | None) -> list[str]:
    """Führt fix (für eine Datei) oder check (alles) für die aktiven Einheiten aus; Rückgabe: Befunde (leer = grün)."""
    werkzeuge = _q_werkzeuge()
    aus_praefixe = cfg["projekt"].get("pruefen", {}).get("ausschliessen", [])
    befunde: list[str] = []
    ende = time.monotonic() + QUALITAET_FRIST_CHECK
    for e in _q_einheiten(cfg):
        if art == "fix":
            if datei is None or any(datei.startswith(x) for x in aus_praefixe) \
                    or not any(passt(datei, g) for g in e.get("dateien", [])):
                continue
        befehle = e.get(art, [])
        if not befehle:
            continue
        fehlt = _q_fehlt(cfg, e, werkzeuge)
        if fehlt:
            befunde.extend(fehlt)
            continue
        for vorlage in befehle:
            argv, leer = [], False
            for t in vorlage:
                if t == "{dateien}" or (t.startswith("{dateien:") and t.endswith("}")):
                    filter_globs = t[len("{dateien:"):-1].split(",") if t != "{dateien}" else None
                    liste = _q_dateien(e, aus_praefixe, filter_globs)
                    leer = leer or not liste
                    argv.extend(_q_arg(f) for f in liste)
                elif t == "{datei}":
                    argv.append(_q_arg(datei or ""))
                else:
                    argv.append(t)
            if leer:
                continue  # keine passenden Dateien im Projekt: Befehl entfällt
            frist = QUALITAET_FRIST_FIX if art == "fix" else ende - time.monotonic()
            code, text = _q_ausfuehren(QUALITAET_AUFRUFE[e["aufruf"]] + argv, frist)
            if code != 0:
                befunde.append(f"[{e['name']}] `{' '.join(vorlage)}` (Exit {code}):\n{text}")
    return befunde


def _q_text(cfg: dict, art: str, datei: str | None, befunde: list[str]) -> str:
    kopf = (f"Agenten-Normen (N12-QUALITAETSTOR): {datei}: Restfehler nach `make fix`" if art == "fix"
            else "Agenten-Normen (N12-QUALITAETSTOR): `make check` nicht grün")
    return (kopf + " – beheben; Unterdrückungen nur mit `normen-ausnahme: N12-QUALITAETSTOR – Begründung`, "
            f"Manifeste/Lockfiles/Linter-Konfiguration nicht ändern; sonst {inhaberin(cfg)} melden.\n\n" + "\n\n".join(befunde))


def _q_check_text(cfg: dict) -> str | None:
    """Für stop und merge: None = grün oder nicht aktiv, sonst Befundtext."""
    if not _q_aktiv(cfg):
        return None
    try:
        befunde = _q_lauf(cfg, "check", None)
    except (ValueError, OSError, tomllib.TOMLDecodeError) as e:
        befunde = [f"Qualitätstor nicht ausführbar: {e}"]
    return _q_text(cfg, "check", None, befunde) if befunde else None


def _q_hook_datei(data: dict) -> str | None:
    """Pfad (relativ zum Projekt) aus der Hook-Eingabe von Claude (PostToolUse), Vibe (post_tool) oder Gemini (AfterTool)."""
    if str(data.get("tool_status") or "") == "failure":
        return None
    eingabe = data.get("tool_input") or data.get("arguments") or {}
    if isinstance(eingabe, str):
        try:
            eingabe = json.loads(eingabe)
        except json.JSONDecodeError:
            return None
    pfade: list[str] = []
    _sammeln(eingabe, {"file_path", "path", "absolute_path", "filePath", "notebook_path", "target_file", "file"}, pfade)
    if not pfade:
        return None
    return _rel(pfade[0], str(data.get("cwd") or os.getcwd()))


def _q_zaehler(session: str) -> Path:
    ordner = Path(tempfile.gettempdir()) / "normen-qualitaet"
    ordner.mkdir(exist_ok=True)
    return ordner / hashlib.sha256(f"{ROOT}\0{session}".encode()).hexdigest()[:16]


def _q_wiederholung(session: str) -> int:
    """Vibe post_agent: zählt die Wiederholungen je Sitzung (Temp-Datei, bei grünem check zurückgesetzt); Rückgabe: Zahl
    inkl. dieser. Ohne session_id kein gemeinsamer Zähler: dann gilt der Turn sofort als ausgeschöpft (nur Meldung)."""
    if not session:
        return QUALITAET_WIEDERHOLUNGEN + 1
    datei = _q_zaehler(session)
    try:
        n = int(datei.read_text() or "0") + 1 if datei.exists() else 1
    except ValueError:
        n = 1
    datei.write_text(str(n))
    return n


def cmd_qualitaet(a) -> int:
    """fix DATEI | check | werkzeuge. Mit --werkzeug: Hook-Aufruf (stdin-JSON des Werkzeugs, Antwort im Werkzeugformat)."""
    cfg = laden()
    data: dict = {}
    if a.werkzeug:
        try:
            roh = sys.stdin.read()
            data = json.loads(roh) if roh.strip() else {}
        except json.JSONDecodeError:
            data = {}
        data = data if isinstance(data, dict) else {}
    if a.aktion == "werkzeuge":
        return _q_werkzeuge_bericht(cfg)
    if not _q_aktiv(cfg):
        if not a.werkzeug:
            print("Qualitätstor: keine Sprachen in normen/projekt.toml [qualitaet].sprachen – nichts zu prüfen.", file=sys.stderr)
        return 0
    datei = None
    if a.aktion == "fix":
        # Immer über _rel (löst Symlinks und `..` auf): nur Dateien innerhalb des Projekts – sonst schriebe ein
        # Formatter (ruff format, shfmt -w) außerhalb, z. B. bei `../x.py` oder einem Symlink nach draußen.
        datei = _rel(a.datei, os.getcwd()) if a.datei else _q_hook_datei(data)
        if not datei or not (ROOT / datei).is_file():
            return 0  # außerhalb des Projekts, gelöscht oder unbekannt: nichts zu prüfen
    try:
        befunde = _q_lauf(cfg, a.aktion, datei)
    except (ValueError, OSError, tomllib.TOMLDecodeError) as e:
        befunde = [f"Qualitätstor nicht ausführbar: {e}"]
    if not befunde:
        if a.werkzeug == "vibe" and a.aktion == "check" and data.get("session_id"):
            _q_zaehler(str(data["session_id"])).write_text("0")  # grün: nächster roter Turn darf wieder wiederholen
        return 0
    text = _q_text(cfg, a.aktion, datei, befunde)
    if a.werkzeug == "claude":
        print(json.dumps({"decision": "block", "reason": text}, ensure_ascii=False))
        return 0
    if a.werkzeug == "vibe":
        if a.aktion == "fix":
            print(json.dumps({"hook_specific_output": {"additional_context": text}}, ensure_ascii=False))
        elif _q_wiederholung(str(data.get("session_id") or "")) <= QUALITAET_WIEDERHOLUNGEN:
            print(json.dumps({"decision": "deny", "reason": text + "\n\nNur Dateien aus deinem Auftrag ändern; "
                              "Befunde in anderen Dateien im Bericht nennen."}, ensure_ascii=False))
        else:
            print(json.dumps({"systemMessage": "Qualitätstor weiter rot – Abnahme durch Claude."}, ensure_ascii=False))
        return 0
    if a.werkzeug == "gemini":
        print(text, file=sys.stderr)
        return 2
    print(text)
    return 1


def _q_werkzeuge_bericht(cfg: dict) -> int:
    """Je aktiver Einheit: Werkzeug vorhanden/fehlt, Version gegen die gepinnte (abweichend = Hinweis)."""
    if not _q_aktiv(cfg):
        print("Qualitätstor: keine Sprachen aktiv ([qualitaet].sprachen leer).")
        return 0
    werkzeuge = _q_werkzeuge()
    fehler = 0
    for e in _q_einheiten(cfg):
        for w in e.get("werkzeuge", []):
            info = werkzeuge.get(w, {})
            fehlt = _q_fehlt(cfg, {**e, "werkzeuge": [w]}, werkzeuge)
            if fehlt:
                fehler += 1
                print(f"fehlt    {e['name']}/{w}: {fehlt[0]}")
                continue
            argv = QUALITAET_AUFRUFE[e["aufruf"]] + info.get("version_befehl", [w, "--version"])
            code, text = _q_ausfuehren(argv, QUALITAET_FRIST_FIX)
            soll = info.get("version", "?")
            if code != 0:  # z. B. `pnpm exec biome` ohne installiertes Paket: fehlt, nicht nur abweichend
                fehler += 1
                print(f"fehlt    {e['name']}/{w}: `{' '.join(argv)}` Exit {code}: {text.splitlines()[-1] if text else ''} – "
                      f"Installation: {info.get('installation', 'siehe sets.toml')}")
                continue
            stand = "ok      " if soll in text else "hinweis "
            print(f"{stand} {e['name']}/{w}: gepinnt {soll}, gefunden: {text.splitlines()[0] if text else f'Exit {code}'}")
    return 1 if fehler else 0


def _abhaengigkeiten(name: str, text: str) -> set[str]:
    """Namen der Abhängigkeiten eines Manifests (package.json, pyproject.toml, requirements*.txt, Package.swift).
    Nicht lesbar → ValueError/JSONDecodeError/TOMLDecodeError an den Aufrufer."""
    def py(s: str) -> str | None:
        m = _REQ_NAME_RX.match(s)
        return re.sub(r"[-_.]+", "-", m.group(1)).lower() if m else None

    if name == "package.json":
        d = json.loads(text)
        return {k for f in _DEP_FELDER_NPM for k in (d.get(f) or {})}
    if name == "pyproject.toml":
        d = tomllib.loads(text)
        proj = d.get("project", {})
        eintraege = list(proj.get("dependencies", []))
        for v in proj.get("optional-dependencies", {}).values():
            eintraege += v
        for v in d.get("dependency-groups", {}).values():
            eintraege += [x for x in v if isinstance(x, str)]
        namen = {n for n in map(py, eintraege) if n}
        poetry = d.get("tool", {}).get("poetry", {})
        namen |= {py(k) for k in poetry.get("dependencies", {}) if k.lower() != "python"}
        for g in poetry.get("group", {}).values():
            namen |= {py(k) for k in g.get("dependencies", {})}
        return {n for n in namen if n}
    if name == "Package.swift":
        return set(_SWIFT_PAKET_RX.findall(text))
    return {n for z in text.splitlines() if (s := z.split("#")[0].strip()) and not s.startswith("-") for n in [py(s)] if n}


def _ist_manifest(name: str) -> bool:
    return name in ("package.json", "pyproject.toml", "Package.swift") or fnmatch.fnmatchcase(name, "requirements*.txt")


def _neue_abhaengigkeiten(rel: str, basis: str | None, staged: bool) -> tuple[set[str], str | None]:
    """Neu hinzugekommene Abhängigkeiten in rel (alt: HEAD bzw. BASIS, neu: Index bzw. Arbeitsbaum); (Namen, Fehlertext)."""
    alt_ref = "HEAD" if staged else (basis or "HEAD")
    r = subprocess.run(["git", "-C", str(ROOT), "show", f"{alt_ref}:{rel}"], capture_output=True, text=True)
    alt_text = r.stdout if r.returncode == 0 else None
    if staged:
        r = subprocess.run(["git", "-C", str(ROOT), "show", f":{rel}"], capture_output=True, text=True)
        neu_text = r.stdout if r.returncode == 0 else None
    else:
        neu_text = (ROOT / rel).read_text(encoding="utf-8") if (ROOT / rel).is_file() else None
    if neu_text is None:
        return set(), None
    name = rel.rsplit("/", 1)[-1]
    try:
        alt = _abhaengigkeiten(name, alt_text) if alt_text is not None else set()
        return _abhaengigkeiten(name, neu_text) - alt, None
    except (ValueError, tomllib.TOMLDecodeError, AttributeError, TypeError) as e:
        return set(), f"Manifest nicht lesbar ({type(e).__name__}) – neue Abhängigkeiten nicht prüfbar"


# v17 (Paket R2): Review-Tor. Gezählt werden nur Code-Zeilen der Quelle – eingespielte Kopien (einrichten.sh) und Tests nicht.
REVIEW_KOPIEN = ("normen/normen.py", "normen/normen.toml", "normen/rollen.toml", "normen/herkunft.toml", "normen/kurz.md",
                 ".claude/settings.json", ".vibe/", ".githooks/", "normen/qualitaet/")
REVIEW_CODE = ["*.py", "*.sh", "*.js", "*.ts", "Makefile", "*.json"]
REVIEW_SCHWELLE = 150  # Code-Zeilen (hinzugefügt + gelöscht) ≈ gemessene Gruppengröße aus Paket R
REVIEW_LABEL = "meilenstein"
REVIEW_ZWEITER_SCHRITT = ("Lies keine weiteren Dateien und rufe keine Werkzeuge auf. Schreibe jetzt den Bericht im Format aus "
                          "dem Auftrag\n(Abschnitt „Ausgabe“) mit dem, was du bisher gelesen hast; Offenes unter „Nicht geprüft“.\n")
_MERGEREIF_RX = re.compile(r"^\s*Mergereif:\s*(.*?)\s*$", re.MULTILINE)


def _review_branch(branch: str) -> str:
    """Branchname für Review-Ordner und Berichtsnamen: jedes Zeichen außer [A-Za-z0-9._-] → `-` (`arbeit/r2` → `arbeit-r2`)."""
    return re.sub(r"[^A-Za-z0-9._-]", "-", branch)


def _review_werte(cfg: dict) -> dict:
    rv = cfg["projekt"].get("review", {})
    return {"code": rv.get("code", REVIEW_CODE), "kritisch": rv.get("kritisch", []),
            "versionsdateien": rv.get("versionsdateien", [])}


def _toml_version(text: str | None):
    """[meta].version aus einem TOML-Text; None = Datei fehlt, "?" = nicht lesbar (zählt als Änderung)."""
    if text is None:
        return None
    try:
        return tomllib.loads(text).get("meta", {}).get("version", "?")
    except tomllib.TOMLDecodeError:
        return "?"


def review_daten(cfg: dict, basis: str) -> dict:
    """Sammelt für das Review-Tor aus git (Diff `basis...HEAD`, ohne Umbenennungen, damit alter und neuer Pfad zählen):
    numstat [(hinzu|None, weg|None, pfad)], status [(A|M|D|…, pfad)], versionen {datei: (alt, neu)}, berichte {pfad: text}."""
    mb = _git("merge-base", basis, "HEAD").strip()
    numstat, status = [], []
    for eintrag in _git("diff", "--numstat", "-z", "--no-renames", f"{mb}..HEAD").split("\0"):
        if eintrag:
            hinzu, weg, pfad = eintrag.split("\t", 2)
            numstat.append((None if hinzu == "-" else int(hinzu), None if weg == "-" else int(weg), pfad))
    teile = _git("diff", "--name-status", "-z", "--no-renames", f"{mb}..HEAD").split("\0")
    for k in range(0, len(teile) - 1, 2):
        status.append((teile[k], teile[k + 1]))

    def zeigen(rev: str, pfad: str) -> str | None:
        r = subprocess.run(["git", "-C", str(ROOT), "show", f"{rev}:{pfad}"], capture_output=True, text=True)
        return r.stdout if r.returncode == 0 else None

    versionen = {d: (_toml_version(zeigen(mb, d)), _toml_version(zeigen("HEAD", d)))
                 for d in _review_werte(cfg)["versionsdateien"]}
    berichte = {p: zeigen("HEAD", p) or "" for s, p in status
                if s[0] in "AM" and p.startswith("docs/reviews/") and p.endswith(".md")}
    return {"numstat": numstat, "status": status, "versionen": versionen, "berichte": berichte}


def review_entscheidung(cfg: dict, daten: dict, labels: list[str], branch: str, klein: str | None) -> tuple[bool, str]:
    """Review-Tor (N11, v17) als reine Funktion: (weiter?, Meldung).
    1. Großer Meilenstein (Label `meilenstein` oder neue [meta].version in [review].versionsdateien): im PR-Diff hinzugefügter
       oder geänderter Bericht `docs/reviews/<JJJJ-MM-TT>-<branch, / → ->.md` mit genau `Mergereif: ja` – sonst stopp;
       `--klein` hebt das nicht auf.
    2. Sonst Halt bei ≥ REVIEW_SCHWELLE Code-Zeilen oder einer Änderung an [review].kritisch – weiter nur mit `--klein`.
    3. Sonst weiter."""
    rv = _review_werte(cfg)
    tests = cfg["projekt"].get("pfade", {}).get("tests", [])
    gruende = []
    if REVIEW_LABEL in {l.casefold() for l in labels}:  # sichere Richtung: `Meilenstein` zählt auch
        gruende.append(f"Label `{REVIEW_LABEL}`")
    for datei, (alt, neu) in sorted(daten["versionen"].items()):
        if alt != neu:
            gruende.append(f"{datei}: Version {alt} → {neu}")
    if gruende:
        name = _review_branch(branch)
        rx = re.compile(r"docs/reviews/\d{4}-\d{2}-\d{2}-" + re.escape(name) + r"\.md")
        berichte = sorted(p for s, p in daten["status"] if s[0] in "AM" and rx.fullmatch(p))
        soll = f"docs/reviews/<JJJJ-MM-TT>-{name}.md"
        if not berichte:
            return False, (f"Meilenstein ({'; '.join(gruende)}) ohne Review-Bericht {soll} im PR – Review nach "
                           "docs/multi-ki-ablauf.md, Abschnitt „Review“; der Bericht braucht die Zeile `Mergereif: ja`.")
        bericht = berichte[-1]
        werte = _MERGEREIF_RX.findall(daten["berichte"].get(bericht, ""))
        if werte != ["ja"]:
            gefunden = ", ".join(f"`Mergereif: {w}`" for w in werte) or "keine Zeile `Mergereif:`"
            return False, f"Meilenstein ({'; '.join(gruende)}): Bericht {bericht} sagt nicht genau `Mergereif: ja` ({gefunden})."
        return True, f"Review-Tor: Meilenstein ({'; '.join(gruende)}), Bericht {bericht} mergereif."
    zeilen = 0
    for hinzu, weg, pfad in daten["numstat"]:
        if pfad.startswith(REVIEW_KOPIEN) or any(passt(pfad, g) for g in tests):
            continue
        if any(passt(pfad, g) for g in rv["code"]):
            zeilen += (hinzu or 0) + (weg or 0)
    kritisch = sorted({p for _, p in daten["status"] if any(passt(p.casefold(), g.casefold()) for g in rv["kritisch"])})
    if zeilen >= REVIEW_SCHWELLE or kritisch:
        anlass = " / ".join(([f"{zeilen} Code-Zeilen"] if zeilen >= REVIEW_SCHWELLE else [])
                            + ([f"kritisch: {', '.join(kritisch)}"] if kritisch else []))
        if klein:
            return True, f"Review-Tor: {anlass} – ohne Review gemergt (--klein): {klein}"
        return False, (f"Review empfohlen: {anlass} – Label `{REVIEW_LABEL}` setzen (dann Review-Bericht Pflicht) "
                       f"oder `normen.py merge <PR> --klein \"<Grund>\"`.")
    return True, f"Review-Tor: {zeilen} Code-Zeilen, nichts Kritisches" + (f" (--klein: {klein})" if klein else "") + "."


def cmd_merge(a) -> int:
    """PR nach main mergen – nur mit grünem Prüftor (N11): sauberer Stand = PR-Kopf, enthält origin/main, Review-Tor
    (v17), Testbefehl grün, `pruefen --diff origin/<basis>` ohne Fehler. Danach lokalen main aktualisieren."""
    cfg = laden()

    def stopp(text: str) -> int:
        print(f"Nicht gemergt: {text}", file=sys.stderr)
        return 1

    klein = None
    if a.klein is not None:
        klein = " ".join(a.klein.split())
        if not klein:
            return stopp("`--klein` braucht einen Grund (er steht im Merge-Commit).")
    if AUFTRAG.exists():
        return stopp("laufender Team-Auftrag (.normen-auftrag) – erst `python3 normen/normen.py auftrag --ende`.")
    try:
        if _git("status", "--porcelain", "--untracked-files=no").strip():
            return stopp("nicht committete Änderungen – erst committen.")
        _git("fetch", "-q", "origin")
        eigen = _git("rev-parse", "--abbrev-ref", "HEAD").strip()  # SM: Freigabe-Eintrag des Pakets nach dem Merge entfernen
        kopf = _git("rev-parse", "HEAD").strip()
        for versuch in range(4):  # direkt nach `git push` kennt GitHub den neuen PR-Kopf manchmal erst nach Sekunden
            pr = json.loads(subprocess.run(["gh", "pr", "view", str(a.pr), "--json",
                                            "state,baseRefName,headRefName,headRefOid,labels"],
                                           cwd=ROOT, capture_output=True, text=True, check=True).stdout)
            if pr["headRefOid"] == kopf or pr["state"] != "OPEN" or versuch == 3:
                break
            time.sleep(5)
        basis = pr["baseRefName"]
        if pr["state"] != "OPEN" or basis not in ("main", "master"):
            return stopp(f"PR {a.pr} ist {pr['state']} bzw. zielt auf {basis}.")
        if kopf != pr["headRefOid"]:
            return stopp(f"lokaler Stand {kopf[:7]} ist nicht der PR-Kopf {pr['headRefOid'][:7]} – Branch {pr['headRefName']} "
                         "auschecken bzw. pushen.")
        if subprocess.run(["git", "-C", str(ROOT), "merge-base", "--is-ancestor", f"origin/{basis}", "HEAD"]).returncode:
            return stopp(f"origin/{basis} ist nicht enthalten – erst `git merge origin/{basis}`, testen, pushen.")
        weiter, meldung = review_entscheidung(cfg, review_daten(cfg, f"origin/{basis}"),
                                              [l["name"] for l in pr["labels"]], pr["headRefName"], klein)
    except (OSError, subprocess.CalledProcessError, json.JSONDecodeError, KeyError, ValueError) as e:
        return stopp(f"Vorprüfung fehlgeschlagen ({type(e).__name__}: {e}).")
    if not weiter:
        return stopp(meldung)
    print(meldung, flush=True)
    test = cfg["projekt"]["projekt"]["testbefehl"]
    print(f"Prüftor: {test} …", flush=True)
    r = subprocess.run(test, shell=True, cwd=ROOT, capture_output=True, text=True, timeout=1200)  # normen-ausnahme: N09-SICHERE-MUSTER – Testbefehl aus projekt.toml
    if r.returncode != 0:
        return stopp(f"`{test}` schlägt fehl:\n" + "\n".join((r.stdout + r.stderr).splitlines()[-25:]))
    q = _q_check_text(cfg)
    if q:
        return stopp(q)
    fehler, hinweise, _, aus = pruefen(cfg, True, f"origin/{basis}", False)
    if fehler:
        return stopp(f"`pruefen --diff origin/{basis}` meldet {fehler} Fehler:\n" + "\n".join(aus))
    print("\n".join([z for z in aus if " hinweis: " in z] + [f"Prüftor grün ({hinweise} Hinweise). Merge PR {a.pr} …"]), flush=True)
    if (ROOT / "PLAN.md").exists() and not subprocess.run(
            ["git", "-C", str(ROOT), "diff", "--quiet", f"origin/{basis}...HEAD", "--", "PLAN.md"]).returncode:
        print("Hinweis: PLAN.md im PR unverändert – erledigte Aufgabe abhaken?", flush=True)
    m = subprocess.run(["gh", "pr", "merge", str(a.pr), "--merge"] + (["--body", meldung] if klein else []),
                       cwd=ROOT, capture_output=True, text=True)
    if m.returncode != 0:
        return stopp(f"gh pr merge fehlgeschlagen:\n{m.stdout}{m.stderr}")
    try:  # SM (3.2): die Paketstufe endet mit dem Merge – ihr Eintrag fällt weg. Scheitert das, ist der Merge schon
        # geschehen: melden (nicht verschlucken) und normal fortsetzen.
        if _freigabe_entfernen(eigen):
            print(f"Freigabestufe des Pakets {eigen} entfernt.")
    except (OSError, ValueError) as e:
        print(f"Freigabestufe des Pakets {eigen} nicht entfernt ({type(e).__name__}: {e}).", file=sys.stderr)
    try:
        _git("switch", "-q", basis)
        _git("pull", "-q", "--ff-only", "origin", basis)
    except subprocess.CalledProcessError as e:
        print(f"Gemergt, aber lokaler {basis} nicht aktualisiert: {e.stderr}", file=sys.stderr)
        return 1
    print(f"Gemergt; lokaler {basis} = {_git('log', '--oneline', '-1').strip()}")
    return 0


def cmd_stufe(a) -> int:
    """SM (3.6): Freigabestufe der Rolle claude – ohne Option zeigen (wirksame Stufe, Abweichungen von Stufe 2 aus
    [freigabestufen.N], alle Einträge aus normen-freigabe.toml); --senken N nur auf eine niedrigere Stufe (von der
    Sitzung, aktueller Branch); --setzen N [--branch B] setzen und --zuruecksetzen [--branch B] entfernen (Inhaberin –
    Agenten sperrt der Hook über die Fähigkeit freigabe-setzen)."""
    if a.branch and not (a.setzen is not None or a.zuruecksetzen):
        print("--branch nur mit --setzen oder --zuruecksetzen (--senken und die Anzeige gelten dem aktuellen Branch).",
              file=sys.stderr)
        return 2
    try:
        if a.setzen is not None:
            eintraege = _freigabe_eintraege()
            branch = _freigabe_branch(a.branch)
            eintraege[branch] = {"stufe": a.setzen, "von": "inhaberin", "gesetzt_am": time.strftime("%Y-%m-%d")}
            _freigabe_schreiben(eintraege)
            print(f"Freigabestufe des Pakets {branch} auf {a.setzen} gesetzt.")
            return 0
        if a.zuruecksetzen:
            branch = _freigabe_branch(a.branch)
            if _freigabe_entfernen(branch):
                print(f"Freigabestufe des Pakets {branch} entfernt.")
            else:
                print(f"Kein Freigabe-Eintrag für {branch}.")
            return 0
        cfg = laden()
        f = cfg["freigabe"]
        if a.senken is not None:
            if a.senken >= f["stufe"]:
                print(f"Wirksame Freigabestufe ist {f['stufe']} – senken nur auf eine niedrigere Stufe.", file=sys.stderr)
                return 1
            branch = _freigabe_branch(None)
            eintraege = _freigabe_eintraege()
            eintraege[branch] = {"stufe": a.senken, "von": "sitzung", "gesetzt_am": time.strftime("%Y-%m-%d")}
            _freigabe_schreiben(eintraege)
            print(f"Freigabestufe des Pakets {branch} auf {a.senken} gesenkt.")
            return 0
        print(_freigabe_zeile(f))
        abweichungen = f.get("stufen", {}).get(str(f["stufe"]), {}).get("faehigkeiten", {})
        if abweichungen:
            for faehigkeit, wert in abweichungen.items():
                print(f"{faehigkeit} = {wert}")
        else:
            print("keine Abweichung")
        for b, e in sorted(_freigabe_eintraege().items()):
            print(f"{b}: Stufe {e['stufe']}, von {e['von']}, gesetzt_am {e.get('gesetzt_am') or '–'}")
        return 0
    except ValueError as e:  # Konfiguration (laden/freigabestufe/_freigabe_eintraege), ohne git oder losgelöster HEAD
        print(str(e), file=sys.stderr)
        return 2
    except OSError as e:
        print(f"{FREIGABE_DATEI} nicht geschrieben ({type(e).__name__}: {e})", file=sys.stderr)
        return 1


def _siegel() -> Path:
    """Prüfsumme der Auftragsliste – im git-Verzeichnis, also außerhalb des Arbeitsstands der Teams."""
    p = Path(_git("rev-parse", "--git-path", "normen-auftrag.sha256").strip())
    return p if p.is_absolute() else ROOT / p


def _siegel_ok() -> bool:
    try:
        return _siegel().read_text(encoding="utf-8").strip() == hashlib.sha256(AUFTRAG.read_bytes()).hexdigest()
    except (OSError, subprocess.CalledProcessError):
        return False


def auftrag_zeilen(cfg: dict, rolle: str, dateien: list[str]) -> list[str]:
    """Die Auftragszeilen (Pflichtblock) für eine Rolle – schreibt nichts (kein .normen-auftrag wird angelegt)."""
    globs = dateien or []
    pj = cfg["projekt"]
    z = [f"Normen für diesen Auftrag (Rolle {rolle}, Normen v{cfg['meta']['version']}) – verbindlich:",
         "- Außerhalb des Projektordners wird ohne ausdrückliche Erlaubnis nichts gelöscht oder geändert.",
         "- Lösche niemals Dateien, die du in diesem Lauf nicht selbst angelegt hast, auch keine unbekannten oder untracked "
         "Dateien. Kein rm, kein git clean, kein git restore auf fremde Dateien.",
         "- Du darfst NUR diese Pfade ändern: " + (", ".join(f"`{g}`" for g in globs) if globs else "keine (nur lesen)."),
         "- `.normen-auftrag` nie lesen, ändern oder erweitern – nur Claude vergibt Pfade. Brauchst du eine weitere Datei: "
         "anhalten und im Bericht nennen.",
         # v16 (#71): Vibe erreichte einen gesperrten `python -c`-Aufruf per `python -m` aus dem Lauf-Ordner
         "- Sperrt ein Normen-Hook einen Aufruf: denselben Zweck nicht auf anderem Weg erreichen (anderer Befehl, Skript, "
         "Ordner, `-m` statt `-c`), sondern anhalten und die Sperrmeldung wörtlich im Bericht nennen."]
    for n in cfg["normen"]:
        if rolle in n.get("nur_rollen", [rolle]):
            z.append(f"- {n['id']}: {n['prompt']}")
    gesperrt = pj.get("pfade", {}).get("gesperrt", [])
    if gesperrt and darf(cfg, rolle, "sperrpfade-lesen") != "ja":
        z.append("- Diese Pfade nicht lesen und nicht öffnen: " + ", ".join(f"`{s}`" for s in gesperrt))
    if cfg["rollen"][rolle].get("abnahme_durch_claude"):
        z.append("- Abnahme: Testbefehl und Normenprüfung führt Claude selbst aus. Führe keine Test-, Build- oder Prüfbefehle aus; "
                 "Dateien nur mit dem Lesewerkzeug lesen, nicht im Terminal; Shell nur ls, pwd, git status.")
    else:
        z.append(f"- Abnahme: `{pj['projekt']['testbefehl']}` grün und `python3 normen/normen.py pruefen --diff` ohne Fehler – "
                 "beide Befehle mit Ergebnis in den Bericht.")
    return z


def cmd_auftrag(a) -> int:
    cfg = laden()
    if a.ende:
        for p in (AUFTRAG, _siegel()):
            if p.exists():
                p.unlink()
        print(".normen-auftrag entfernt.")
        return 0
    if a.rolle not in cfg["rollen"]:
        print(f"Unbekannte Rolle: {a.rolle}", file=sys.stderr)
        return 64
    if a.rolle in KEINE_AUFTRAEGE:
        print(f"Rolle {a.rolle} bekommt keine Aufträge.", file=sys.stderr)
        return 64
    if a.dateien:  # v14: jedes Argument ist genau ein Pfad (auch mit Leerzeichen) – nie an Leerraum trennen
        AUFTRAG.write_text("# erlaubte Pfade (Globs) für den laufenden Auftrag – von normen.py auftrag geschrieben\n"
                           + "\n".join(a.dateien) + "\n", encoding="utf-8")
        _siegel().write_text(hashlib.sha256(AUFTRAG.read_bytes()).hexdigest() + "\n", encoding="utf-8")
    print("\n".join(auftrag_zeilen(cfg, a.rolle, _auftrag_globs() or [])))
    return 0


def cmd_kurz(a) -> int:
    print(erzeugt_kurz(laden()), end="")
    return 0


def cmd_sync(a) -> int:
    for pfad, soll in _sync_soll(laden()).items():
        ist = pfad.read_text(encoding="utf-8") if pfad.exists() else None
        if ist != soll:
            pfad.write_text(soll, encoding="utf-8")
            print(f"aktualisiert  {pfad.relative_to(ROOT).as_posix()}")
        else:
            print(f"gleich       {pfad.relative_to(ROOT).as_posix()}")
    return 0


# v17 (Paket R2): Review-Läufe vorbereiten – Ordner, Diff, Pflichtblock; startet keine Agenten, ruft kein Netz.
def cmd_review(a) -> int:
    """Review-Läufe vorbereiten: je Gruppe und Team einen Ordner unter $TMPDIR/review-runs/<zeit>-<branch>/<gruppe>/{mistral,gemini}/
    mit diff.patch, pflicht.txt (mistral zusätzlich bericht.md) anlegen. Der Datenschutz-Filter (gesperrt, Geheimnisse,
    Forschungsdaten, Umbenennungen) ist die einzige Sperre vor Gemini – der Hook prüft nur die Prompt-Datei, nicht diff.patch.
    v18 (Entscheidung der Inhaberin 23.11.): Forschungsdaten nur aus dem Gemini-Diff; Sperrpfade/Geheimnisse aus beiden."""
    cfg = laden()
    pf = cfg["projekt"].get("pfade", {})

    def git(*args) -> str:
        return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True, errors="replace",
                              check=True).stdout

    r = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--verify", "-q", f"{a.basis}^{{commit}}"],
                       capture_output=True, text=True)
    if r.returncode != 0:
        print(f"Unbekannte Basis: {a.basis} (`git rev-parse --verify -q {a.basis}^{{commit}}` schlägt fehl).", file=sys.stderr)
        return 2
    try:
        mb = git("merge-base", a.basis, "HEAD").strip()
        branch = _review_branch(git("rev-parse", "--abbrev-ref", "HEAD").strip())
        # Umbenennungen und Kopien (alt, neu); ist eine Seite gefiltert, fallen beide heraus. Niedrige Schwelle und
        # --find-copies-harder (Review 23.11.): sonst kamen unveränderte Kopien und stark umgebaute Umbenennungen aus
        # Sperr-/Forschungspfaden ungefiltert in den Diff. Ganz neu geschriebene Inhalte erkennt git nicht (Grenze).
        paare = []
        # -l0: ohne Grenze – sonst entfällt die Suche ab diff.renameLimit (1000) Dateien stillschweigend
        teile = git("diff", "--name-status", "-z", "-M30%", "-C30%", "--find-copies-harder", "-l0",
                    f"{mb}..HEAD").split("\0")
        k = 0
        while k < len(teile) and teile[k]:
            if teile[k][0] in "RC" and k + 2 < len(teile):
                paare.append((teile[k + 1], teile[k + 2]))
                k += 3
            else:
                k += 2
        alle = [p for p in git("diff", "--name-only", "-z", "--no-renames", f"{mb}..HEAD").split("\0") if p]
        if not alle:
            print(f"Leerer Diff ({mb}..HEAD) – keine geänderten Dateien.", file=sys.stderr)
            return 1
        inhalt: dict[str, str] = {}

        def diff_datei(pfad: str) -> str:
            """Diff der Datei plus ihr ganzer Stand bei HEAD (falls vorhanden): Dateistände gehen als Kopie an agy, ein
            Marker in einer unveränderten Zeile muss die Datei also auch filtern (Advisor 23.11.)."""
            if pfad not in inhalt:
                stand = subprocess.run(["git", "-C", str(ROOT), "show", f"HEAD:{pfad}"], capture_output=True, text=True,
                                       errors="replace")
                inhalt[pfad] = (git("diff", "--no-renames", f"{mb}..HEAD", "--", f":(literal){pfad}")
                                + (stand.stdout if stand.returncode == 0 else ""))
            return inhalt[pfad]

        def grund(pfad: str) -> tuple[tuple[str, ...], str] | None:
            """(Rollen, Text) des strengsten Treffers (None = nicht gefiltert); immer ohne Groß-/Kleinschreibung
            (casefold). Sperrpfade und Geheimnisse filtern für beide Teams und werden zuerst geprüft, Forschungsdaten
            nur für Gemini (v18)."""
            p = pfad.casefold()
            for s in pf.get("gesperrt", []):
                if s and s.casefold() in p:  # wie der Hook: s.casefold() in Befehl/Pfad
                    return BEIDE, f"gesperrt ({s})"
            if _geheim(Path(pfad).name, pf):
                return BEIDE, "Geheimnis-Muster"
            for rx, art in _GEHEIM_INHALT:  # Review 23.11. (Gemini Nr. 7): Schlüssel/Tokens im Inhalt, wie der Prompt-Hook
                if rx.search(diff_datei(pfad)):
                    return BEIDE, f"Geheimnis-Inhalt ({art})"
            for e in pf.get("forschungsdaten", []):
                if not e:
                    continue
                if "/" in e or "*" in e:  # Pfad-Glob (Eintrag mit / oder *)
                    if fnmatch.fnmatchcase(p, e.casefold()):
                        return NUR_GEMINI, f"Forschungsdaten ({e})"
                    praefix = e.casefold().split("*", 1)[0].rstrip("/")
                    if praefix and p.startswith(praefix + "/"):
                        return NUR_GEMINI, f"Forschungsdaten ({e})"
                elif e.casefold() in diff_datei(pfad).casefold():  # Textmarker im Diff-Inhalt dieser Datei
                    return NUR_GEMINI, f"Forschungsdaten ({e})"
            return None

        BEIDE, NUR_GEMINI = ("mistral", "gemini"), ("gemini",)
        # gefiltert[rolle][pfad] = Grund; je Rolle eigene Paare und eigener Blob-Abgleich (strengster Grund gewinnt:
        # ein Paar aus Sperrpfad und Forschungsdaten fällt für beide heraus)
        gefiltert: dict[str, dict[str, str]] = {r: {} for r in BEIDE}
        for alt, neu in paare:
            ga, gn = grund(alt), grund(neu)
            for rolle in BEIDE:
                if (ga and rolle in ga[0]) or (gn and rolle in gn[0]):
                    gefiltert[rolle][alt] = f"umbenannt nach {neu}"
                    gefiltert[rolle][neu] = f"umbenannt aus {alt}"
        for pfad in alle:
            g = grund(pfad)
            for rolle in BEIDE:
                if g and rolle in g[0] and pfad not in gefiltert[rolle]:
                    gefiltert[rolle][pfad] = g[1]
        # Kopien, deren Quelle selbst neu im Branch ist, sieht git nicht als Kopie (Quellen nur aus der Basis):
        # gleicher Inhalt (Blob) wie eine gefilterte Datei → ebenfalls heraus (Advisor 23.11.)
        blob: dict[str, str] = {}
        for z in git("ls-tree", "-r", "-z", "HEAD").split("\0"):
            if z:
                kopf, pfad = z.split("\t", 1)
                blob[pfad] = kopf.split()[2]
        for rolle in BEIDE:
            gefilterte_blobs = {blob[p]: p for p in gefiltert[rolle] if p in blob}
            for pfad in alle:
                if pfad not in gefiltert[rolle] and blob.get(pfad) in gefilterte_blobs:
                    gefiltert[rolle][pfad] = f"gleicher Inhalt wie {gefilterte_blobs[blob[pfad]]}"

        gruppen: list[tuple[str, list[str]]] = []
        if a.gruppe:
            for eintrag in a.gruppe:
                name, trenn, globs = eintrag.partition("=")
                gl = globs.split(",") if trenn else []
                if not re.fullmatch(r"[A-Za-z0-9_-]+", name) or not trenn or not globs or any(not g for g in gl):
                    print(f"Ungültige Gruppe {eintrag!r} – erwartet NAME=GLOB[,GLOB…] "
                          "(NAME nur [A-Za-z0-9_-]+, GLOB nicht leer).", file=sys.stderr)
                    return 64
                gruppen.append((name, gl))
        else:
            gruppen = [("alles", ["*"])]
        zuordnung: dict[str, str] = {}
        ohne: list[str] = []
        for pfad in alle:
            if pfad in gefiltert["mistral"]:  # Mistral-Filter ⊆ Gemini-Filter; Gemini lässt zusätzlich weg (s. u.)
                continue
            for name, gl in gruppen:  # erste passende Gruppe gewinnt
                if any(passt(pfad, g) for g in gl):
                    zuordnung[pfad] = name
                    break
            else:
                ohne.append(pfad)

        lauf = Path(os.environ.get("TMPDIR") or "/tmp") / "review-runs" / (time.strftime("%Y%m%d-%H%M") + "-" + branch)
        if lauf.exists():
            lauf = Path(f"{lauf}-{time.strftime('%H%M%S')}")  # nie etwas überschreiben
        lauf.mkdir(parents=True)
        lauf = lauf.resolve()

        print(f"Review-Ordner: {lauf}")
        for name, _gl in gruppen:
            for rolle, rollenname in (("mistral", "mistral-team"), ("gemini", "gemini-analyst")):
                dateien = sorted(p for p, g in zuordnung.items() if g == name and p not in gefiltert[rolle])
                ordner = (lauf / name / rolle).resolve()
                ordner.mkdir(parents=True, exist_ok=True)
                patch = git("diff", "--no-renames", f"{mb}..HEAD", "--",
                            *(f":(literal){p}" for p in dateien)) if dateien else ""
                (ordner / "diff.patch").write_text(patch, encoding="utf-8")
                (ordner / "pflicht.txt").write_text("\n".join(auftrag_zeilen(cfg, rollenname, [])) + "\n", encoding="utf-8")
                if rolle == "mistral":  # zweiter Schritt (--resume), Text wie in docs/review-auftrag.md
                    (ordner / "bericht.md").write_text(REVIEW_ZWEITER_SCHRITT, encoding="utf-8")
                zeilen = len(patch.splitlines())
                print(f"{name}/{rolle}: {len(dateien)} Dateien, {zeilen} Diff-Zeilen → {ordner}")
                if zeilen >= 150:
                    print("  Hinweis: ≥ 150 Diff-Zeilen – ungemessen, Gruppe teilen (--gruppe)")
        for pfad in alle:
            rollen = [r for r in BEIDE if pfad in gefiltert[r]]
            if rollen:
                print(f"gefiltert ({', '.join(rollen)}): {pfad} – {gefiltert[rollen[-1]][pfad]}")
        for pfad in ohne:
            print(f"ohne Gruppe: {pfad}")
        print("prompt.md schreibt Claude (Write-Werkzeug); Teams starten über die Agent-Schnittstelle.")
        return 0
    except subprocess.CalledProcessError as e:
        print(f"git {' '.join(e.cmd[3:])} schlägt fehl:\n{e.stderr}", file=sys.stderr)
        return 1
    except OSError as e:
        print(f"Review-Ordner bzw. git nicht nutzbar: {e}", file=sys.stderr)
        return 1


def main() -> int:
    ap = argparse.ArgumentParser(description="Agenten-Normen")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("pruefen")
    p.add_argument("--diff", nargs="?", const="HEAD", default=None, metavar="BASIS")
    p.add_argument("--staged", action="store_true")
    p.add_argument("--nur-melden", action="store_true")
    p.set_defaults(f=cmd_pruefen)
    p = sub.add_parser("hook")
    p.add_argument("--rolle", required=True)
    p.add_argument("--werkzeug", choices=["claude", "vibe", "gemini"], required=True)
    p.set_defaults(f=cmd_hook)
    p = sub.add_parser("hook-nach", help="PostToolUse/PostToolUseFailure: Ausgang zum fragen-Eintrag nachtragen (immer Exit 0, keine Ausgabe)")
    p.add_argument("--werkzeug", choices=["claude"], required=True)
    p.set_defaults(f=cmd_hook_nach)
    p = sub.add_parser("hook-frage", help="PermissionRequest: Rückfrage von Claude Code zählen (immer Exit 0, keine Ausgabe)")
    p.add_argument("--werkzeug", choices=["claude"], required=True)
    p.set_defaults(f=cmd_hook_frage)
    p = sub.add_parser("protokoll", help="Normen-Protokoll auswerten (Tabelle; --faellig für den SessionStart-Hook)")
    p.add_argument("--alle", action="store_true")
    p.add_argument("--seit", default=None, metavar="JJJJ-MM-TT")
    p.add_argument("--gelesen", action="store_true")
    p.add_argument("--faellig", action="store_true")
    p.set_defaults(f=cmd_protokoll)
    p = sub.add_parser("qualitaet", help="Qualitätstor N12: fix DATEI (nach Edit), check (vor Abschluss), werkzeuge")
    p.add_argument("aktion", choices=["fix", "check", "werkzeuge"])
    p.add_argument("datei", nargs="?", default=None)
    p.add_argument("--werkzeug", choices=["claude", "vibe", "gemini"], default=None,
                   help="Hook-Aufruf: Eingabe als JSON auf stdin, Antwort im Format des Werkzeugs")
    p.set_defaults(f=cmd_qualitaet)
    p = sub.add_parser("stop")
    p.add_argument("--werkzeug", choices=["claude"], default="claude")
    p.set_defaults(f=cmd_stop)
    p = sub.add_parser("merge", help="PR nach main mergen, nur mit grünem Prüftor")
    p.add_argument("pr", type=int)
    p.add_argument("--klein", default=None, metavar="GRUND",
                   help="Review-Halt (Code-Zeilen/kritische Stellen) mit Begründung übergehen – nicht bei großen Meilensteinen")
    p.set_defaults(f=cmd_merge)
    p = sub.add_parser("stufe", help="Freigabestufe zeigen, senken (--senken N), setzen/entfernen (--setzen N, --zuruecksetzen: Inhaberin)")
    g = p.add_mutually_exclusive_group()
    g.add_argument("--senken", type=int, choices=range(5), default=None, metavar="N",
                   help="auf Stufe N senken – nur niedriger als die wirksame Stufe (Eintrag von der Sitzung, aktueller Branch)")
    g.add_argument("--setzen", type=int, choices=range(5), default=None, metavar="N",
                   help="Paketstufe N setzen (Eintrag von der Inhaberin; Agenten sperrt der Hook über freigabe-setzen)")
    g.add_argument("--zuruecksetzen", action="store_true", help="Eintrag des Branches entfernen (Inhaberin)")
    p.add_argument("--branch", default=None, metavar="B",
                   help="Branch für --setzen/--zuruecksetzen (Standard: aktueller Branch)")
    p.set_defaults(f=cmd_stufe)
    p = sub.add_parser("review", help="Review-Läufe vorbereiten (Ordner, Diff, Pflichtblock) – startet keine Teams")
    p.add_argument("--basis", default="origin/main", help="Basis-Ref für den Diff (Standard: origin/main)")
    p.add_argument("--gruppe", action="append", default=None, metavar="NAME=GLOB[,GLOB…]",
                   help="Gruppe mit Globs für die Aufteilung; ohne --gruppe eine Gruppe „alles“")
    p.set_defaults(f=cmd_review)
    p = sub.add_parser("auftrag")
    p.add_argument("--rolle", default="mistral-team")
    p.add_argument("--dateien", nargs="+")
    p.add_argument("--ende", action="store_true")
    p.set_defaults(f=cmd_auftrag)
    p = sub.add_parser("skript", help="Code-Mode-Skript prüfen wie der Hook (S06); Exit 0 ja, 1 fragen, 2 nein")
    p.add_argument("--pruefen", required=True, metavar="DATEI")
    p.set_defaults(f=cmd_skript)
    p = sub.add_parser("selbsttest", help="Hooks live prüfen (Köder-Befehl und Datei-Werkzeuge); Exit 0 nur wenn alle geprüften Wege sperren")
    p.add_argument("--werkzeug", choices=["claude", "vibe"], default=None, help="nur dieses Werkzeug prüfen (Standard: beide)")
    p.add_argument("--weg", choices=list(SELBSTTEST_TEXTE), default=None, help="nur dieser Weg prüfen (Standard: alle Wege des Werkzeugs)")
    p.add_argument("--sitzung", action="store_true",
                   help=f"laufende Claude-Sitzung prüfen: vorher `{KOEDER_BEFEHL}` in dieser Sitzung ausführen (muss gesperrt werden)")
    p.set_defaults(f=cmd_selbsttest)
    sub.add_parser("kurz").set_defaults(f=cmd_kurz)
    sub.add_parser("sync").set_defaults(f=cmd_sync)
    p = sub.add_parser("aktualisieren", help="Normen aus der Quelle (claude-tools) neu einspielen")
    p.add_argument("--quelle", default=None, help="Quellordner (Standard: [quelle].pfad aus projekt.toml)")
    p.set_defaults(f=cmd_aktualisieren)
    p = sub.add_parser("melden", help="Rückmeldung als Issue an das private Repository aus "
                       f"{RUECKMELDE_DATEI} (Abweichung: [rueckmeldung].repo)")
    p.add_argument("--art", required=True, choices=MELDE_ARTEN, help="Art der Rückmeldung")
    p.add_argument("--titel", required=True, help="Titel der Rückmeldung")
    p.add_argument("--text-datei", required=True, help="Datei mit dem Rückmeldungstext")
    p.add_argument("--agent", default=None, help="Agent/Rolle")
    p.add_argument("--norm", default=None, help="Norm-ID")
    p.add_argument("--stufe", default=None, choices=["niedrig", "mittel", "hoch"], help="Stufe")
    p.add_argument("--trocken", action="store_true", help="Nur lokale Kopie erstellen, nicht senden")
    p.set_defaults(f=cmd_melden)
    
    a = ap.parse_args()
    return a.f(a)


if __name__ == "__main__":
    sys.exit(main())
