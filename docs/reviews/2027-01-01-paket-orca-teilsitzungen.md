# Review: Branch `paket-ot` (Normen v36 „Teilsitzungen in Orca“) – 2027-01-01

## Gegenstand
S12 (Kurz- und Volltext), `multi-ki-ablauf.md` Abschnitt 11, CHANGELOG, Versionsnummern in `tests/test_v4.py` und
`tests/test_umstieg.py`. Vorgabe der Inhaberin 31.12., weitergegeben über die Bereichsleitungen: „notiert diesen Weg als festen Weg“.

## Prüfer und Ablauf

| Prüfer | Gegenstand | Ergebnis |
|---|---|---|
| Opus-Sub-Agent (kontextfrei) | erster Commit | „tragfähig: nein“, acht Befunde |
| derselbe | Korrekturen | „tragfähig: ja“, zwei Klarstellungen, danach eingearbeitet |

## Befunde und Entscheidungen

| Befund | Erledigung |
|---|---|
| 1. Nachrichtenbefehl ohne Pflichtangabe `--subject`, Standardtyp weckt niemanden | vollständiger Befehl mit `--type handoff` |
| 2. Bypass-Kontrolle ohne `--screen` unzuverlässig | `--screen`, Auftrag nur bei sichtbarem „auto mode on“ |
| 3. Hauptsitzung kann im Orca-Arbeitsbereich nicht mergen (S06) | dort mergt immer die Teilsitzung |
| 4. `normen.py merge` endet im Worktree mit Exit 1 trotz Merge | erklärt, mit Befehl zum Nachziehen |
| 5. Verbot der Orca-Agentenstarts nur im Text | Kurztext verweist auf Abschnitt 11; Hook-Muster als RE-Punkt in PLAN.md |
| 6. Quelle der Leitung nennt Merge durch die Projektsitzung | wird der Leitung gemeldet |
| 7.–8. Wortlaut zum Bypass, PLAN-Kopf | angepasst |

## Nicht geprüft
- Vollständiger Durchlauf des Wegs mit echtem Auftrag; ob `handoff` eine ruhende Sitzung weckt.

Mergereif: ja
