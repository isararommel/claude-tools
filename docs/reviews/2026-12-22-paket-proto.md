# Review: Branch `paket-proto` (Normen v31 „Prototyp-Modus“) – 2026-12-22

## Gegenstand
S16-PROTOTYP, Ausnahmen für `prototyp/` in `normen.py` (Hook, `pruefen`, Stop-Hook, Qualitätstor, Prüftor), gekürzte
Kurzzeilen S06/S11/S12, CHANGELOG v31, Versionsliterale in `tests/test_v4.py` und `tests/test_umstieg.py`, neuer Test
`tests/test_prototyp.py`. Entscheidung der Inhaberin 22.12. in dieser Sitzung (Wortlaut:
`docs/plaene/2026-12-22-prototyp-und-modelle.md`).

## Prüfer und Ablauf

| Prüfer | Gegenstand | Ergebnis |
|---|---|---|
| Opus-Sub-Agent (kontextfrei, nur lesen) | Umgehungen, Abstürze, Norm gegen Code; Abbruch wegen einer Berechtigungsabfrage, Bericht aus dem Gemessenen | 6 hoch, 4 mittel, 1 gering |
| Advisor (S07) | erster Stand | 2 blockierende Punkte, Probe als Test aufnehmen |
| Advisor (S07) | vor dem Merge | Normtext um Push-Verbot in öffentlichen Repositories und täglichen Commit ergänzt; Manifest-Weg als Grenze genannt; Testfälle für fremde venv |

## Befunde und Entscheidungen

| Befund | Erledigung |
|---|---|
| Absturz ohne Commit oder ohne git (beide) | behoben, getestet (ohne Commit) |
| npm ohne eigenes Manifest schreibt ins Projekt, bloßes `pip` systemweit (beide, gemessen) | nur mit Manifest bzw. venv in `prototyp/`, getestet |
| Sperrliste umgehbar (`"-g"`, Umgebungsvariablen, `--workspace` …) | durch Positivform ersetzt: ein Befehl, bekannte Optionen, Registernamen, `--ignore-scripts` |
| Prüftor übersah Umlautnamen, binäre und leere Dateien | Namensliste aus git, getestet |
| Symlink `prototyp` → anderer Ordner | keine Paketausnahme, getestet |
| Stop-Hook ohne Erinnerung bei sauberem Arbeitsbaum | behoben, getestet |
| Stop-Hook und Linter bremsen im Prototyp (Advisor) | entfallen, wenn nur dort geändert; sonst unverändert, getestet |
| Text ab Arbeitstag 3 | „Grenze überschritten“ |
| Installation über ein Skript (`bash inst.sh`) ohne Rückfrage | gemessen: auf main genauso, in und außerhalb von `prototyp/`; zurückgestellt nach RE |
| Reine Umbenennung aus `prototyp/` heraus entgeht `--diff` gegen HEAD | Grenze; das Prüftor vergleicht mit origin/main, dort ist die Datei neu |
| Liegt `prototyp/` schon auf main, lehnt das Tor Änderungen daran ab | gewollt |

## Nicht geprüft
- Ob der Hook nach eigenem `cd prototyp` in einer echten Sitzung diesen Ordner als `cwd` erhält. Tut er es nicht, fragt
  er wie bisher (sichere Seite); beim ersten Einsatz prüfen.
- Lockfile und Herkunftsnachweis erzwingt kein Hook.

## Bekannte Grenze
- `npm install --ignore-scripts` ohne Paketnamen und `uv sync` laufen ohne Rückfrage. Das Manifest im Prototyp ist frei
  änderbar, auch mit URL- oder git-Quellen: „nur Registernamen“ setzt der Hook nur auf der Befehlszeile durch.

## Ergebnis
- Alle 26 Testbefehle grün (`test_prototyp`: 56 ok), `make check` grün, `pruefen --diff origin/main` 0 Fehler.
- `kurz.md` 5483 Byte.

Mergereif: ja
