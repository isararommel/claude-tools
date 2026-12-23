# Review: Branch `paket-kontext` (Normen v34 „Kontext sparen“) – 2026-12-23

## Gegenstand
S11, S07 bis S09 (Kurzfassung), `CLAUDE-abschnitt.md`, `multi-ki-ablauf.md` Abschnitt 10, CHANGELOG, Versionsnummern in
`tests/test_v4.py` und `tests/test_umstieg.py`. Entscheidung der Inhaberin 23.12.: „Ja, alle drei“.

## Prüfer und Ablauf

| Prüfer | Gegenstand | Ergebnis |
|---|---|---|
| Opus-Sub-Agent (kontextfrei) | Commit 0664662 | „tragfähig: ja“, fünf Befunde, keiner blockiert |

Gemessen hat er unter anderem das Einsetzen des CLAUDE-Abschnitts (sieben Fälle, je zwei Läufe) und das Beispiel für lange
Ausgaben am Hook, mit Gegenprobe. Die Nachbesserungen hat die Hauptsitzung selbst abgeglichen, kein zweiter Prüflauf.

## Befunde und Entscheidungen

| Befund | Erledigung |
|---|---|
| 1. Fehlt die Endmarke des neuen Abschnitts, steht „Compact instructions“ danach doppelt | nur bei Handlöschung; in PLAN.md unter RE |
| 2. Ohne `multi-ki/einrichten.sh` kommt der CLAUDE-Abschnitt nicht an | CHANGELOG nennt beide Schritte, ebenso die Mitteilung an die Projekte |
| 3. Projektregeln hinter dem Block liegen formal unter „Compact instructions“ | Hinweis in Abschnitt 10 |
| 4. Beispiel zeigte frühere Fehler nicht, fester Dateiname | `grep` auf Fehler, Projektname im Dateinamen |
| 5. Leerzeile am Ende von CLAUDE.md | entfernt |

Nach der Prüfung ergänzt: S07-Kurzfassung „Opus nicht verfügbar → weiter“ (Klarstellung, der Volltext ist unverändert).

## Nicht geprüft
- Ob das Komprimieren die Vorgabe in einer echten Sitzung befolgt.
- Einspielen in echte Projekte.

Mergereif: ja
