#!/usr/bin/env bash
# einrichten.sh – richtet den Multi-KI-Ablauf (Claude + Mistral Vibe + Google Antigravity) in einem Projekt ein. Läuft auf dem Mac.
#   bash einrichten.sh <ziel-repository> --test "<testbefehl>" [--sperre <pfad>]… [--benutzer-agents]
#   Beispiel: bash einrichten.sh ~/Documents/Projekte/mein-projekt --test "make test" --sperre "daten/geheim.json" --sperre "daten/"
# Legt an bzw. ergänzt (überschreibt nichts; abweichende Fassungen landen als <datei>.vorlage daneben):
#   docs/multi-ki-ablauf.md, AGENTS.md, .geminiignore, docs/uebergabe-vorlage.md, docs/recherche-{auftrag,bericht}.md,
#   docs/review-{auftrag,bericht}.md, docs/rueckmeldung-vorlage.md, .claude/settings.json (zusammengeführt),
#   CLAUDE.md (Abschnitt angehängt), PLAN.md (nur wenn sie fehlt), .gitignore (Lauf-Reste).
#   Die Agenten-Normen (normen/, Hooks) richtet ../agenten-normen/einrichten.sh ein – vorher oder danach ausführen.
# --benutzer-agents: kopiert mistral-team.md, gemini-analyst.md und Explore.md nach ~/.claude/agents/ – nur wenn dort noch keine liegen.
set -euo pipefail
QUELLE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
V="$(cd "$QUELLE/../vorlage" && pwd)" # v24: eine Quelle für den Projektbaum
ZIEL=""
TEST=""
SPERREN=()
BENUTZER=0
while [ $# -gt 0 ]; do case "$1" in
  --test)
    TEST="${2:?}"; shift 2
    ;;
  --sperre)
    SPERREN+=("${2:?}"); shift 2
    ;;
  --benutzer-agents)
    BENUTZER=1; shift
    ;;
  -*)
    echo "Unbekannte Option: $1" >&2; exit 64
    ;;
  *)
    ZIEL="$1"; shift
    ;;
esac; done
[ -n "$ZIEL" ] && [ -n "$TEST" ] || {
  echo "Aufruf: bash einrichten.sh <ziel> --test \"<testbefehl>\" [--sperre pfad]… [--benutzer-agents]" >&2; exit 64
}
ZIEL="$(cd "$ZIEL" && pwd)"
HEUTE="$(date +%F)"
[ -d "$ZIEL/.git" ] || echo "Hinweis: $ZIEL ist kein Git-Repository."
SP_MD=""
SP_ROH=""
for s in "${SPERREN[@]+"${SPERREN[@]}"}"; do
  SP_MD="$SP_MD  - \`$s\`"$'\n'
  SP_ROH="$SP_ROH$s"$'\n'
done
[ -n "$SP_MD" ] || SP_MD="  - (keine projektspezifischen Sperren)"$'\n'
TMP="$(mktemp -d)"
trap 'rm -rf "${TMP:?}"' EXIT
fuelle() { # Platzhalter ersetzen: $1 Quelle, $2 Ziel
  python3 - "$1" "$2" "$TEST" "$SP_MD" "$SP_ROH" <<'PY'
import sys
q, z, test, md, roh = sys.argv[1:6]
s = open(q, encoding="utf-8").read()
s = s.replace("@@TESTBEFEHL@@", test).replace("@@SPERRLISTE@@\n", md).replace("@@SPERRLISTE_ROH@@\n", roh)
open(z, "w", encoding="utf-8").write(s)
PY
}
lege() { # $1 fertige Datei, $2 relativer Zielpfad
  local z="$ZIEL/$2"
  mkdir -p "$(dirname "$z")"
  if [ ! -e "$z" ]; then
    cp "$1" "$z"
    echo "  neu        $2"
  elif cmp -s "$1" "$z"; then
    echo "  gleich     $2"
  else
    cp "$1" "$z.vorlage"
    echo "  vorhanden  $2  → neue Fassung als $2.vorlage daneben (bitte zusammenführen)"
  fi
}
echo "Multi-KI-Ablauf → $ZIEL (Testbefehl: $TEST)"
lege "$V/docs/multi-ki-ablauf.md" docs/multi-ki-ablauf.md
fuelle "$V/AGENTS.md" "$TMP/AGENTS.md"
# AGENTS.md teilen sich Normen-Block (agenten-normen) und diese Regeln: fehlen sie, anhängen statt .vorlage daneben.
UEBERSCHRIFT="$(head -n 1 "$TMP/AGENTS.md")"
if [ ! -e "$ZIEL/AGENTS.md" ]; then
  lege "$TMP/AGENTS.md" AGENTS.md
elif grep -qxF "$UEBERSCHRIFT" "$ZIEL/AGENTS.md"; then
  echo "  gleich     AGENTS.md (Regeln schon vorhanden – bei Änderungen von Hand anpassen)"
else
  {
    echo
    cat "$TMP/AGENTS.md"
  } >>"$ZIEL/AGENTS.md"
  echo "  ergänzt    AGENTS.md (Regeln für externe Agenten)"
fi
fuelle "$V/.geminiignore" "$TMP/.geminiignore"
lege "$TMP/.geminiignore" .geminiignore
lege "$V/docs/uebergabe-vorlage.md" docs/uebergabe-vorlage.md
lege "$V/docs/recherche-auftrag.md" docs/recherche-auftrag.md
lege "$V/docs/recherche-bericht.md" docs/recherche-bericht.md
lege "$V/docs/review-auftrag.md" docs/review-auftrag.md
lege "$V/docs/review-bericht.md" docs/review-bericht.md
lege "$V/docs/sicherheitspruefung.md" docs/sicherheitspruefung.md
lege "$V/docs/rueckmeldung-vorlage.md" docs/rueckmeldung-vorlage.md
S="$ZIEL/.claude/settings.json"
mkdir -p "$ZIEL/.claude"
# Die Vorlage teilen sich beide Einrichtungen: hier nur permissions.allow/deny, Hooks ergänzt agenten-normen/einrichten.sh.
if [ ! -e "$S" ]; then
  python3 - "$S" "$V/.claude/settings.json" <<'PY'
import json, sys
z, v = sys.argv[1:3]
b = json.load(open(v))["permissions"]
json.dump({"permissions": {k: b[k] for k in ("allow", "deny")}}, open(z, "w"), indent=2, ensure_ascii=False)
open(z, "a").write("\n")
PY
  echo "  neu        .claude/settings.json"
else
  cp -p "$S" "$S.bak-$HEUTE"
  python3 - "$S" "$V/.claude/settings.json" <<'PY'
import json, sys
z, v = sys.argv[1:3]
a, b = json.load(open(z)), json.load(open(v))
p = a.setdefault("permissions", {})
for k in ("allow", "deny"):
    alt = p.get(k, []); p[k] = alt + [x for x in b["permissions"].get(k, []) if x not in alt]
json.dump(a, open(z, "w"), indent=2, ensure_ascii=False); open(z, "a").write("\n")
PY
  echo "  ergänzt    .claude/settings.json (Sicherung settings.json.bak-$HEUTE)"
fi
C="$ZIEL/CLAUDE.md"
MARKE='<!-- multi-ki-abschnitt -->'
# Einmalige Umstellung der früheren Marke (<!-- …-vorlage: multi-ki-claude-gemini-mistral -->) auf die neue
if [ -e "$C" ] && grep -qE '<!-- [a-z]+-vorlage: multi-ki-claude-gemini-mistral -->' "$C"; then
  sed -i.bak-"$HEUTE" -E "s/<!-- [a-z]+-vorlage: multi-ki-claude-gemini-mistral -->/$MARKE/" "$C"
  echo "  umgestellt CLAUDE.md (Marke des Multi-KI-Abschnitts)"
fi
if [ -e "$C" ] && grep -qF "$MARKE" "$C"; then
  # v22 (S11): Abschnitt ersetzen – zwischen den Marken, bei alten Fassungen ohne Endmarke bis zur nächsten Überschrift
  fuelle "$V/CLAUDE-abschnitt.md" "$TMP/abschnitt.md"
  ergebnis=0
  python3 - "$C" "$TMP/abschnitt.md" "$TMP/claude-neu.md" <<'PY' || ergebnis=$?
import re
import sys
alt_pfad, abschnitt_pfad, neu_pfad = sys.argv[1:4]
ANFANG, ENDE = "<!-- multi-ki-abschnitt -->", "<!-- /multi-ki-abschnitt -->"
alt = open(alt_pfad, encoding="utf-8").read()
abschnitt = open(abschnitt_pfad, encoding="utf-8").read()
zeilen = alt.split("\n")
anf = [i for i, z in enumerate(zeilen) if z.strip() == ANFANG]  # Marken zählen nur als ganze Zeile
end = [i for i, z in enumerate(zeilen) if z.strip() == ENDE]
if len(anf) != 1 or len(end) > 1 or (end and end[0] < anf[0]):
    print(f"CLAUDE.md: Marken nicht eindeutig ({len(anf)}× Anfang, {len(end)}× Ende) – von Hand bereinigen, "
          "nichts geändert", file=sys.stderr)
    sys.exit(2)
a = anf[0]
if end:
    i = end[0] + 1
else:  # alte Fassung: ab der eigenen Überschrift bis zur nächsten Überschrift (#–###) außerhalb von Codeblöcken
    k = a + 1
    while k < len(zeilen) and not zeilen[k].strip():
        k += 1
    im_code, i = False, len(zeilen)
    for j in range(k + 1, len(zeilen)):
        if zeilen[j].lstrip().startswith("```"):
            im_code = not im_code
        elif not im_code and re.match(r"#{1,3} ", zeilen[j]):
            i = j
            break
nach = zeilen[i:]
# Sperrpfade des alten Abschnitts (Zeilen „  - `pfad`“) müssen in normen/projekt.toml stehen – der neue Abschnitt
# verweist nur noch dorthin; sonst ginge ein von Hand eingetragener Pfad still verloren.
alte_sperren = [m.group(1) for z in zeilen[a:i] if (m := re.fullmatch(r"\s*- `([^`]+)`\s*", z))]
if alte_sperren:
    import os
    import tomllib
    pj = os.path.join(os.path.dirname(os.path.abspath(alt_pfad)), "normen", "projekt.toml")
    try:
        gesperrt = tomllib.load(open(pj, "rb")).get("pfade", {}).get("gesperrt", [])
    except (OSError, tomllib.TOMLDecodeError):
        gesperrt = []
    fehlt = [s for s in alte_sperren if s not in gesperrt]
    if fehlt:
        print("CLAUDE.md: gesperrte Pfade im alten Abschnitt fehlen in normen/projekt.toml [pfade].gesperrt: "
              + ", ".join(fehlt) + " – erst dort eintragen (oder mit --sperre einrichten), nichts geändert", file=sys.stderr)
        sys.exit(2)
while nach and not nach[0].strip():
    nach = nach[1:]
vor = "\n".join(zeilen[:a])
neu = (vor + "\n" if vor else "") + abschnitt + ("\n" + "\n".join(nach) if "".join(nach).strip() else "")
open(neu_pfad, "w", encoding="utf-8").write(neu)
sys.exit(0 if neu != alt else 3)
PY
  if [ "$ergebnis" -eq 0 ]; then
    [ -e "$C.bak-$HEUTE" ] || cp -p "$C" "$C.bak-$HEUTE"
    cp "$TMP/claude-neu.md" "$C"
    echo "  ersetzt    CLAUDE.md (Abschnitt „Arbeitsweise“, Sicherung CLAUDE.md.bak-$HEUTE – eigene Ergänzungen im alten Abschnitt prüfen)"
  elif [ "$ergebnis" -eq 3 ]; then
    echo "  gleich     CLAUDE.md (Abschnitt aktuell)"
  else
    echo "Fehler beim Ersetzen des Abschnitts in CLAUDE.md (Exit $ergebnis)" >&2; exit 1
  fi
else
  fuelle "$V/CLAUDE-abschnitt.md" "$TMP/abschnitt.md"
  if [ -e "$C" ] && [ ! -e "$C.bak-$HEUTE" ]; then cp -p "$C" "$C.bak-$HEUTE"; fi
  if [ -e "$C" ]; then echo >>"$C"; fi
  cat "$TMP/abschnitt.md" >>"$C"
  echo "  ergänzt    CLAUDE.md (Abschnitt „Arbeitsweise“)"
fi
if [ -e "$ZIEL/PLAN.md" ]; then
  echo "  vorhanden  PLAN.md (unverändert)"
else
  cp "$V/PLAN.md" "$ZIEL/PLAN.md"
  echo "  neu        PLAN.md (zentrale Aufgabenliste – ausfüllen)"
fi
G="$ZIEL/.gitignore"
touch "$G"
for e in ".claude/settings.local.json" "*.vorlage" "*.bak-*"; do grep -qxF "$e" "$G" || {
  echo "$e" >>"$G"
  echo "  ergänzt    .gitignore: $e"
}; done
if [ "$BENUTZER" = 1 ]; then
  mkdir -p "$HOME/.claude/agents"
  for a in mistral-team gemini-analyst Explore; do
    q="$QUELLE/../vorlage-benutzer/agents/$a.md"
    [ -f "$q" ] || {
      echo "  fehlt      Vorlage $a.md"; continue
    }
    if [ -e "$HOME/.claude/agents/$a.md" ]; then
      echo "  vorhanden  ~/.claude/agents/$a.md (unverändert)"
    else
      cp "$q" "$HOME/.claude/agents/$a.md"
      echo "  neu        ~/.claude/agents/$a.md (aus $(basename "$q"))"
    fi
  done
fi
echo "Fertig. Prüfen: cd \"$ZIEL\" && git status && git diff"
