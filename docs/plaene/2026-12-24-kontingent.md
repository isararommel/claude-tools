# KT – Aus dem Kontingent mehr herausholen (Plan, 24.12.2026)

Auftrag der Inhaberin vom 23.12. (über die Leitung): „aus dem vorhandenen Kontingent so viel wie möglich rauszuholen“.
Ab etwa 17.01.2027 (Datum unsicher, beim Vorschlag nachfragen) steht nur noch rund ein Fünftel des heutigen Kontingents
zur Verfügung. Je Aufgabenaufwand soll feststehen, ob Opus oder Sonnet arbeitet und mit welchem Denkaufwand; niedriger
Aufwand ist ausdrücklich erwünscht.

Prototyp-Sitzungen laufen **bis zur Umstellung weiter mit Fable** (S16, v35). Danach behalten sie ihre Arbeitsweise
(„deutlich mehr Freiräume“, „deutlich weniger Rückfragen“), werden aber günstiger; denkbar ist Opus als Orchestrator mit
Sub-Agenten nach den normalen Verteilregeln. Neue Regeln gelten erst nach Bestätigung der Inhaberin (Normänderung).

## 1. Ausgangslage (gemessen, Bezugszeitraum 17.–23.12.2026)

Quelle: Zähler der lokalen Sitzungsprotokolle, 8290 Aufrufe in 48 Hauptsitzungen samt Sub-Agenten. Gewichtet mit
API-Preisen, das ist eine Näherung: Wie das Abo intern gewichtet, ist nicht veröffentlicht. Für ältere Modellversionen
sind die Preise der aktuellen angenommen. An 19.12. und 23.12. fiel mehr als die Hälfte an, der Zeitraum ist also ungleichmäßig.

| Anteil am Verbrauch | |
|---|---|
| Hauptsitzungen Opus / Fable / Sonnet | 57 % / 19 % / 16 % |
| alle Sub-Agenten | 8 % |
| Cache schreiben / Cache lesen / Ausgabe | 50 % / 33 % / 16 % |
| davon **Neuaufbau nach einer Pause über 1 h** | **18 %** (nur 112 Vorgänge) |
| davon laufender Zuwachs des Gesprächs | 14 % |
| davon nach Komprimieren oder Leeren | 6 % |
| Sitzungen im Startordner der Bereichsleitungen | 17 % |

- Kontext je Schritt: Median 221.000 Tokens; nur 1 % der Schritte liegen unter 100.000. S08 greift praktisch nicht.
- Der erste Schritt einer Sitzung im Zeitraum hat im Median 94.000, im günstigsten Fall 43.000 Tokens. Nicht jede davon war
  frisch, der Grundkontext ist also noch genau zu messen.
- Ein Schritt mit 200.000–300.000 Tokens Kontext kostet nur rund 15 % mehr als einer mit 100.000–200.000. Kleiner Kontext
  spart vor allem beim Neuaufbau, weniger beim einzelnen Schritt.

**Überschlag:** Opus und Fable in den Hauptsitzungen durch Sonnet ersetzt ergibt rund 60 % des Bezugswerts, ohne
Neuaufbau nach Pausen rund 50 %. Für 20 % fehlt danach noch mehr als die Hälfte. Effizienz allein reicht vermutlich nicht;
nötig ist auch eine Entscheidung, welche Sitzungen überhaupt laufen.

## 2. Fakten aus der Doku (abgerufen 24.12.2026)

- Stufen `low`, `medium`, `high`, `xhigh`, `max`; Standard `medium`. Setzen: `/effort`, `--effort`, Frontmatter `effort:` in
  Agent-Dateien und Skills, Parameter `effort` je Sub-Agent (code.claude.com/docs/en/model-config, …/sub-agents).
- `low` für einfache Aufgaben wie Sub-Agenten, `high` für schwieriges Schließen und Programmieren; niedriger Aufwand
  senkt auch die Zahl der Werkzeugaufrufe (platform.claude.com/docs/en/build-with-claude/effort). Zahlen nennt sie nicht.
- **Fable ist im kleineren Plan nicht enthalten**, nur gegen zusätzliche Bezahlung; Opus, Sonnet und Haiku sind es
  (claude.com/pricing). Offen: Größe des Kontextfensters und eigene Opus-Grenzen im kleineren Plan.
- Cache: Hauptsitzung 1 h, Sub-Agent 5 min; danach wird der ganze Kontext neu geschrieben (…/prompt-caching).

## 3. Messung

**Ohne neue Läufe (Protokolle):** Grundkontext einer frischen Sitzung und seine Teile (Connectoren, Skills, Werkzeugnamen);
was die Sitzungen nach Pausen weckt (Nachricht, Inhaberin, geplante Aufgabe); Verbrauch geplanter Aufgaben.

**Mit Läufen,** drei Aufgaben aus der eigenen Geschichte mit bekanntem Ergebnis, zusammen 15 Läufe:

| Aufgabe | Einstellungen | Maßstab |
|---|---|---|
| A Einfaches: Fundstellen suchen, Testlog zusammenfassen | Haiku `low`, `medium`; Sonnet `low` | vollständig, keine erfundene Stelle |
| B Umsetzung: kleiner Punkt aus RE mit Test, Wegwerf-Klon | Sub-Agent Sonnet `low`, `medium`, Opus `low`; `mistral-team`; Hauptsitzung (`claude -p`) Sonnet `low`, `medium` | Tests grün, Schritte, Versuche; beim Team auch Auftrag, Diff-Lesen und Nacharbeit |
| C Prüfung: Stand c060a21 (v33) mit bekannten Befunden | Opus `low`, `medium` je zweimal; Opus `high`, Sonnet `medium` einmal | Befund 1 gefunden, Fehlalarme |

Ein Lauf je Einstellung zeigt nur grobe Unterschiede; das steht so im Ergebnis. Eichung der Gewichte: Anzeige des Limits vor
und nach dem Messblock ablesen und mit den Tokens vergleichen (nur ganze Prozent, nur wenn sonst nichts läuft).

## 4. Vorschläge, die danach zur Entscheidung kommen

1. S10 als Tabelle: Aufgabenart → Modell und Aufwand; Hauptsitzungen auf Sonnet, Umsetzung an die Teams, wo es sich rechnet.
2. Pausen: Sitzung vor einer längeren Pause leeren; Meldungen sammeln, ruhende Sitzungen nicht einzeln wecken (S13 kürzen).
3. Feste Kontextgrenze (z. B. leeren ab 100.000 Tokens über dem Grundkontext).
4. Grundkontext: je Projekt nur nötige Connectoren und Plugins (Einstellungen außerhalb des Projekts, Freigabe nötig).
5. S16, S07, S10 ohne Fable ab der Umstellung; welche Rückfragen im Prototyp entfallen, einzeln benennen.
6. Bereichsleitungen: Modell, Leeren nach jeder Aufgabe, Arbeit aus PLAN.md.
7. **Reihenfolge der Projekte:** welche Sitzungen nach der Umstellung laufen – entscheidet nur die Inhaberin.

Ziel: gewichteter Wochenverbrauch höchstens 20 % des Bezugszeitraums; Kontrolle mit demselben Skript.

## 5. Ablauf

Messung bis 30.12., Vorschlag an die Inhaberin bis 04.01., Norm vor dem 10.01., eine Woche Probe vor der Umstellung.
Modell: Sonnet misst und schreibt, Opus oder die Leitung prüft. Gegenprüfung dieses Plans: Bereichsleiterin Software,
24.12., „tragfähig: ja“, 13 Befunde, eingearbeitet.
