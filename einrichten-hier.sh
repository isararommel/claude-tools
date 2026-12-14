#!/usr/bin/env bash
# einrichten-hier.sh – richtet Agenten-Normen und Multi-KI-Ablauf in DEM Ordner ein, in dem dieses Skript liegt.
# Verwendung: Skript in das neue Projekt kopieren, dort ausführen:
#   bash einrichten-hier.sh                                   (fragt nach Testbefehl und Sperrpfaden)
#   bash einrichten-hier.sh --test "make test" --sperre "daten/" [--name …] [--inhaberin …] [--benutzer-agents]
# Quelle: $CLAUDE_TOOLS, sonst ~/Documents/Projekte/claude-tools. v21: Nach erfolgreicher Einrichtung löscht es sich selbst
# und NEUES-REPOSITORY.md, wenn die Kopie byte-gleich mit einer eingecheckten Fassung der Quelle ist (aus claude-tools
# wiederherstellbar); geänderte Kopien bleiben liegen. Für eine erneute Einrichtung wieder aus claude-tools kopieren.
set -uo pipefail

ZIEL="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
QUELLE="${CLAUDE_TOOLS:-$HOME/Documents/Projekte/claude-tools}"

# Löscht die Einrichtungskopien nur, wenn ihr Inhalt in der git-Geschichte der Quelle unter demselben Namen vorkommt.
# Jeder git-Fehler (Quelle ohne .git usw.) heißt: Datei bleibt liegen.
aufraeumen() {
  local d h roh
  for d in NEUES-REPOSITORY.md einrichten-hier.sh; do
    if [ -L "$ZIEL/$d" ]; then # Review TD1: ein Symlink stammt nie aus claude-tools
      echo "  $d ist ein Symlink – bleibt liegen."
      continue
    fi
    [ -f "$ZIEL/$d" ] || continue
    # Ohne Pipe: `| grep -q` beendet sich beim ersten Treffer, git log bekäme SIGPIPE und pipefail meldete Fehlschlag.
    if h="$(git -C "$QUELLE" hash-object --no-filters -- "$ZIEL/$d" 2>/dev/null)" \
      && roh="$(git -C "$QUELLE" log --all --root --no-abbrev --raw --format= -- "$d" 2>/dev/null)" \
      && [ -n "$h" ] && [[ "$roh" == *" $h "* ]]; then
      if rm -- "${ZIEL:?}/$d"; then
        echo "  Einrichtungskopie gelöscht (aus claude-tools wiederherstellbar): $d"
      else
        echo "  $d ließ sich nicht löschen – bleibt liegen." >&2
      fi
    else
      echo "  $d weicht von claude-tools ab oder ist nicht prüfbar – bleibt liegen (von Hand löschen, wenn nicht mehr gebraucht)."
    fi
  done
  if [ ! -e "$ZIEL/NEUES-REPOSITORY.md" ]; then # Review TD1: Anleitung hat nach Schritt 4 noch weitere Schritte
    echo "  Anleitung weiter ab Schritt 5: $(cd "$QUELLE" && pwd)/NEUES-REPOSITORY.md"
  fi
  return 0 # Aufräumen ist Zugabe: die Einrichtung selbst war erfolgreich
}

main() {
  if [ ! -f "$QUELLE/einrichten.sh" ]; then
    echo "claude-tools nicht gefunden unter $QUELLE – Pfad mit CLAUDE_TOOLS=… angeben." >&2
    return 1
  fi
  if [ "$ZIEL" = "$(cd "$QUELLE" && pwd)" ]; then
    echo "Das Skript liegt in claude-tools selbst – erst in das neue Projekt kopieren." >&2
    return 1
  fi

  local ARGS=("$@") TEST SPERREN s JA status
  if [[ " $* " != *" --test "* ]]; then
    read -r -p "Testbefehl des Projekts (muss schon grün laufen, z. B. make test): " TEST
    [ -n "$TEST" ] || {
      echo "Ohne Testbefehl geht es nicht." >&2; return 64
    }
    ARGS+=(--test "$TEST")
    read -r -p "Gesperrte Pfade, nie an externe Teams (Leerzeichen-getrennt, leer = keine): " SPERREN
    for s in $SPERREN; do ARGS+=(--sperre "$s"); done
  fi

  if [ ! -d "$ZIEL/.git" ]; then
    read -r -p "$ZIEL ist kein Git-Repository. Jetzt mit 'git init -b main' anlegen? [j/N] " JA
    if [ "$JA" = "j" ]; then
      git -C "$ZIEL" init -b main || {
        echo "git init fehlgeschlagen." >&2; return 1
      }
    fi
  fi

  echo "Richte $ZIEL aus $QUELLE ein …"
  bash "$QUELLE/einrichten.sh" "$ZIEL" "${ARGS[@]}"
  status=$?
  if [ "$status" -ne 0 ]; then
    echo "Einrichten fehlgeschlagen (Exit $status)." >&2
    return "$status"
  fi
  echo
  echo "Fertig. Nächste Schritte:"
  echo "  1. git status und git diff in $ZIEL ansehen, dann committen."
  echo "  2. Claude Code im Projektordner neu starten – Hooks wirken erst dann."
  echo "Aufräumen:"
  aufraeumen
}

# Rumpf vollständig eingelesen, bevor aufraeumen() das Skript selbst löscht.
main "$@"; exit $?
