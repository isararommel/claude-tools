# Hinweise für Claude – claude-tools

@normen/kurz.md

Werkzeuge für Claude Code: Projektbaum `vorlage/` (Normen, Hooks, Ablauf), Einrichtung `agenten-normen/`, `multi-ki/`,
Gutachter-Büros (`qs/`, nicht eingespielt), Anleitung neue Repositories (`NEUES-REPOSITORY.md`).
Sprache: **Deutsch**. Konzept: `KONZEPT.md`.

## Das Repository ist ÖFFENTLICH
- Keine Geheimnisse, personenbezogenen Daten oder Namen von Servern, privaten Repositories, Pfaden, Projekten; Beispiele
  neutral (`~/Projekte/mein-projekt`). Vor jedem Commit den Diff darauf lesen (`make test` prüft zusätzlich gegen
  `~/.config/claude-tools/privat-begriffe.txt`). Die Inhaberin heißt in Texten nur `inhaberin`/`{inhaberin}`.
- Rückmeldungen (`normen.py melden`) nie als Issue hier. **Weiterleitung** zu Beginn jedes Pakets (nicht nach jedem
  /clear): offene Issues aus `gh issue list --repo "$(cat ~/.config/claude-tools/rueckmeldung-repo.txt)" --state open
  --json number,title,body,comments` (Datei fehlt → überspringen, melden) ohne Kommentar „In PLAN.md übertragen“ neutral
  unter „Rückmeldungen“ in PLAN.md eintragen, committen, Issue so kommentieren; schließen nur nach Rückfrage.

## Quelle und Kopie
- Quelle: `vorlage/`, `vorlage-benutzer/` (Skripte in `agenten-normen/`, `multi-ki/`). Eingespielte Kopie (wie in jedem Projekt): `normen/`, `.claude/`, `.vibe/`,
  `.githooks/`, `AGENTS.md`, `.geminiignore`, `docs/`. Normänderung nur mit Zustimmung der Inhaberin: Quelle ändern,
  `meta.version` erhöhen, CHANGELOG, `bash einrichten.sh . --test "make test"`. Projekte spielen aus diesem Arbeitsbaum
  ein – Normarbeit in einem eigenen Worktree (`.claude/worktrees/`).

<!-- multi-ki-abschnitt -->
## Arbeitsweise (Multi-KI, Kontext sparen)

- Sitzungsbeginn: nur den Kopf von `PLAN.md` lesen. Abschluss jeder Aufgabe nach S08.
- Rollen: Claude plant, legt Schnittstellen fest, schreibt heikle Kernlogik, prüft und committet; ein Opus-Sub-Agent
  prüft an den Pflichtstellen (S07). `mistral-team` setzt um, `gemini-analyst` analysiert viele Dateien und schreibt
  Doku, Explore sucht; Modelle nach S10.
- Vor jeder Delegation `docs/multi-ki-ablauf.md` lesen (Abschnitte 4 und 5; bei Recherche, Review,
  Prüfung (S07), Gutachten den Unterabschnitt von 5): Auftrag mit
  `python3 normen/normen.py auftrag`, Prompt-Datei mit dem Write-Werkzeug, `git status --short` vorher und nachher,
  Diff, Testbefehl und `normen.py pruefen --diff` selbst ausführen, danach `normen.py auftrag --ende`.
- Datenschutz: Geheimnisse an kein Team; Forschungs- und personenbezogene Daten nie an `gemini-analyst`, an
  `mistral-team` nur mit Freigabe der Inhaberin. Gesperrte Pfade (in keinem Auftrag, auch `.geminiignore`, `AGENTS.md`):
  `[pfade].gesperrt` in `normen/projekt.toml`, aufgeführt in `normen/kurz.md`.

# Compact instructions

Beim Komprimieren behalten: Funde mit Datei:Zeile, Entscheidungen der Inhaberin wörtlich mit Datum, offene Fragen, laufende
Teilsitzungen und Hintergrundläufe, Branch und nächster Schritt.
<!-- /multi-ki-abschnitt -->

