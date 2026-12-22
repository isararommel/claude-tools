# Review: Branch `paket-modelle` (Normen v32 „Modellverteilung“) – 2026-12-23

## Gegenstand
S07 und S10 neu, Folgetexte in S03, S06, S08, S12, S16, N11, `rollen_kette`, `rollen.toml`, `multi-ki-ablauf.md` (neuer
Abschnitt „Prüfung an den Pflichtstellen“), CLAUDE-Abschnitt, Vorlagen, CHANGELOG. Entscheidung der Inhaberin 22.12.
(Wortlaut: `docs/plaene/2026-12-22-prototyp-und-modelle.md`).

## Prüfer und Ablauf

| Prüfer | Gegenstand | Ergebnis |
|---|---|---|
| Opus-Sub-Agent (kontextfrei, Kurzauftrag nach der neuen Vorlage) | Commit dab4db4 | „tragfähig: nein“; mergefähig, sobald Befunde 1–3 behoben sind und dieser Bericht vorliegt |

Das Werkzeug `advisor` wurde für dieses Paket nicht benutzt. Die Nachbesserungen hat die Hauptsitzung selbst gegen die
Befunde abgeglichen, kein zweiter Prüflauf.

## Befunde und Entscheidungen

| Befund | Erledigung |
|---|---|
| Kurzfassung und CLAUDE-Abschnitt führen nicht zur Vorlage des Prüfauftrags | Verweis in beiden ergänzt |
| Globale CLAUDE.md der Inhaberin nennt noch Fable als Advisor und Opus für Planung | außerhalb des Projekts, nur mit Freigabe: als offene Frage in PLAN.md und Bericht |
| Weniger Prüfungen bei kleinen Aufgaben: nicht entschieden | gestrichen, alle fünf Pflichtstellen gelten wie bisher |
| Opus führt schwierige Pakete: nicht entschieden | gestrichen; Opus führt eine Sitzung nur, wenn die Inhaberin das entscheidet |
| Vorlage verbot dem Sub-Agenten das Werkzeug `advisor` nicht | ergänzt |
| Nur-Lesen ist nicht erzwungen | im Ablauf genannt, `git status` vorher und nachher |
| Rolle `pruefende` ungetestet | in die Schleife in `tests/test_code_mode.py` aufgenommen |
| Reste der alten Regel in Vorlagen, PLAN, Übergabe; Fehler im CHANGELOG | behoben |
| Agent-Dateien nennen `advisor` (Fable) | bis 05.01.2027 richtig, danach entfernen (PLAN) |

## Geänderte Zusicherungen
`tests/test_code_mode.py`: Rollenkette „Opus (Prüfende) prüft → Claude (Hauptsitzung) entscheidet“ statt „Fable (Advisor)
…“, gleiche Strenge, folgt aus der Entscheidung. `tests/test_v4.py`, `tests/test_umstieg.py`: nur Versionsnummern.

## Nicht geprüft
- Verhalten einer echten Sonnet-Sitzung mit den neuen Texten.
- Dass Sitzungen mit Sonnet starten, erzwingt nichts; es hängt am Modell, mit dem die Sitzung gestartet wird.

Mergereif: ja
