# Review: Branch `paket-prototyp-modell` (Normen v35 „Prototypen mit Fable“) – 2026-12-23

## Gegenstand
S16, S10, Rolle `fable`, `multi-ki-ablauf.md` (Rollentabelle, Modellwahl, Abschnitt 11), CHANGELOG, Versionsnummern in
`tests/test_v4.py` und `tests/test_umstieg.py`. Entscheidung der Inhaberin 23.12.: Prototypen immer mit Fable 5.2, außer
es wird ausdrücklich etwas anderes verlangt („Ja soll kommen“).

## Prüfer und Ablauf

| Prüfer | Gegenstand | Ergebnis |
|---|---|---|
| Bereichsleiterin Software (eigene Sitzung, nur lesend) | Branch-Diff gegen main | „tragfähig: ja“, fünf Befunde, keiner blockiert |

Die Inhaberin hat am 23.12. gewünscht, dass Gegenprüfungen für claude-tools an die Bereichsleiterin gehen; ein eigener
Opus-Sub-Agent (S07) lief deshalb nicht. Die Nachbesserungen hat die Hauptsitzung selbst abgeglichen.

## Befunde und Entscheidungen

| Befund | Erledigung |
|---|---|
| B1. Die globale CLAUDE.md der Inhaberin nennt Fable nur für große Entwürfe | liegt außerhalb des Projekts, Freigabe wird erfragt |
| B2. Kurzfassung S16 nennt das Modell nicht, nur S10 | bleibt so (Budget `kurz.md`) |
| B3. Kurzname `fable` statt fester Version 5.2 | bleibt (S10), wird der Inhaberin gesagt |
| B4. Unklar, was eine Sitzung mit anderem Modell tut | S16: Teilsitzung mit `fable` starten oder vorher melden |
| B5. Satz zu Worktrees zu allgemein | Bedingung genau benannt (Startordner mit Normen), am Hook-Code geprüft |

## Nicht geprüft
- Start einer Prototyp-Sitzung nach der neuen Regel.

Mergereif: ja
