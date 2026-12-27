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
- Grundkontext einer Sitzung ohne Vorgeschichte: Median 94.000 Tokens (Abschnitt 3a).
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

### 3a. Ohne neue Läufe (Protokolle) – erledigt 27.12.2026

Gleicher Zeitraum und gleiche Gewichte wie in Abschnitt 1. Die Ausgangslage ließ sich wiederholen (112 Neuaufbauten, 18 %), die
Preise stimmen mit der Preisseite überein (platform.claude.com/docs/en/about-claude/pricing, abgerufen 24.12.), ungecachte
Eingabe fällt nicht ins Gewicht (0,0 %).

**Was vor den 112 Neuaufbauten nach einer Pause lag:**

| Auslöser | Fälle | Anteil am Verbrauch |
|---|---|---|
| **Ein Werkzeugaufruf blieb über eine Stunde offen** | 67 | **11,2 %** |
| Eingabe der Inhaberin | 16 | 2,5 % |
| Nachricht einer anderen Sitzung | 13 | 2,2 % |
| Eingabe ohne Herkunftsangabe im Protokoll | 8 | 1,5 % |
| Hintergrundmeldung | 8 | 1,1 % |

- In 66 der 67 Fälle liegt die Lücke zwischen der Hook-Prüfung und dem Ergebnis des Aufrufs, danach lief er durch. In 45 davon
  hatte **unser eigener Hook eine Rückfrage gestellt** (`ask`): S06 in 20, N10 in 15, N01 in 7, N11 in 4, N05 in 1
  (zwei Fälle mit S06 und N10 zugleich). Die Sitzung wartete also auf eine Freigabe.
- In den übrigen 22 ist keine Rückfrage unseres Hooks protokolliert. Freigabe-Dialog der App oder ruhender Rechner: nicht
  unterscheidbar.
- Dauer der Lücken: 1 bis 27 Stunden, mehrere Sitzungen warteten jeweils gleichzeitig.
- 11,2 % ist die Obergrenze der Ersparnis: Ohne Rückfrage wäre manche Sitzung später aus anderem Grund kalt geworden.

**Wovon die Schritte ausgelöst werden** (jeder Schritt zählt zum letzten Auslöser davor, Anteil am Gesamtverbrauch):
Nachrichten anderer Sitzungen **37–51 %**, Eingaben der Inhaberin 27 %, Hintergrundmeldungen 5–21 %, ohne Herkunftsangabe 6 %. Die Spanne
kommt daher, ob mitten im Schritt eingereihte Meldungen als neuer Auslöser zählen (niedriger Wert) oder nicht. Es heißt nicht, dass
diese Arbeit unnötig war, nur, dass sie von Sitzung zu Sitzung angestoßen wurde.

**Geplante Aufgaben:** eine Sitzung, unter 0,1 %. Kein Hebel.

**Grundkontext:** 35 Sitzungen, Median 94.000 Tokens (43.000 bis 114.000), in Projekten, Worktrees und Leitungen ähnlich.
Protokollierte Teile, Median in Zeichen; die Tokens sind mit 3 bis 4 Zeichen je Token geschätzt:

| Teil | Zeichen | Tokens etwa |
|---|---|---|
| Systemanweisung | 37.000 | 9.000–12.000 |
| Namen nachladbarer Werkzeuge (Median 491, davon 469 aus Connectoren und App) | 26.000 | 7.000–9.000 |
| Skill-Liste | 24.000 | 6.000–8.000 |
| Anleitungen der Connectoren | 16.000 | 4.000–5.000 |
| CLAUDE.md, Kurzfassung, Gedächtnis | 11.000 | 3.000–4.000 |
| Agentenliste | 7.000 | 2.000 |

Der Rest, etwa die Hälfte, steht nicht im Protokoll (vermutlich vor allem die fest geladenen Werkzeugbeschreibungen) und ist so
nicht aufteilbar. Unsere eigenen Texte sind also der kleinste Hebel, Connectoren, App-Werkzeuge und Skills der größere.

### 3b. Mit Läufen – offen

Drei Aufgaben aus der eigenen Geschichte mit bekanntem Ergebnis, zusammen 15 Läufe:

| Aufgabe | Einstellungen | Maßstab |
|---|---|---|
| A Einfaches: Fundstellen suchen, Testlog zusammenfassen | Haiku `low`, `medium`; Sonnet `low` | vollständig, keine erfundene Stelle |
| B Umsetzung: kleiner Punkt aus RE mit Test, Wegwerf-Klon | Sub-Agent Sonnet `low`, `medium`, Opus `low`; `mistral-team`; Hauptsitzung (`claude -p`) Sonnet `low`, `medium` | Tests grün, Schritte, Versuche; beim Team auch Auftrag, Diff-Lesen und Nacharbeit |
| C Prüfung: Stand c060a21 (v33) mit bekannten Befunden | Opus `low`, `medium` je zweimal; Opus `high`, Sonnet `medium` einmal | Befund 1 gefunden, Fehlalarme |

Ein Lauf je Einstellung zeigt nur grobe Unterschiede; das steht so im Ergebnis. Eichung der Gewichte: Anzeige des Limits vor
und nach dem Messblock ablesen und mit den Tokens vergleichen (nur ganze Prozent, nur wenn sonst nichts läuft).

Konkret, alle Läufe in Wegwerf-Klonen von claude-tools:

- **A1:** alle Stellen mit `.config/claude-tools`, mit Pfad und Zeile. Soll: Ausgabe von `git grep -nF` im selben Klon.
  **A2:** gespeichertes Protokoll eines Testlaufs mit zwei absichtlich roten Tests zusammenfassen. Soll: genau diese zwei.
- **B:** Die Einrichtungsskripte erkennen einen Git-Worktree nicht, weil sie `[ -d "$ZIEL/.git" ]` prüfen
  (`agenten-normen/einrichten.sh:49` und `:200`, `einrichten-hier.sh:64`, `multi-ki/einrichten.sh:40`, `qs/einrichten.sh:38`).
  Soll: alle fünf Stellen behoben, neuer Test mit echtem Worktree, `make test` grün. Den besten Lauf danach übernehmen.
- **C:** Auftrag nach der Prüfvorlage im Ablauf auf Commit c060a21, Klon ohne spätere Commits und ohne den Bericht
  `docs/reviews/2026-12-23-paket-fable-stufe.md`. Soll: Befund 1 (Kurzfassung S10 hebt die Entscheidung auf), dazu 2 und 3.

## 4. Vorschläge, die danach zur Entscheidung kommen

1. S10 als Tabelle: Aufgabenart → Fähigkeitsstufe und Aufwand, die Modelle je Anbieter in einer eigenen Spalte (passt zu AG);
   Hauptsitzungen auf der mittleren Stufe, Umsetzung an die Teams, wo es sich rechnet.
2. **Rückfragen der eigenen Hooks (neu, nach 3a einer der größten Einzelhebel):** wo möglich „sperren mit Hinweis“ statt „fragen“.
   Die Sitzung arbeitet weiter und bündelt offene Freigaben am Ende (S05). Zuerst S06 und N10; je Regel prüfen, dass kein Schutz
   verloren geht. Das AG-Konzept braucht dieselbe Änderung, weil andere Werkzeuge keine Rückfrage-Stufe haben.
3. Nachrichten zwischen Sitzungen (nach 3a gestärkt): sammeln, ruhende Sitzungen nicht einzeln wecken (S13 kürzen); vor einer
   längeren Pause leeren. Feste Kontextgrenze (z. B. leeren ab 100.000 Tokens über dem Grundkontext).
4. Grundkontext (nach 3a gestärkt): je Projekt nur nötige Connectoren, Skills und Plugins (Einstellungen außerhalb des
   Projekts, Freigabe nötig). CLAUDE.md weiter zu kürzen bringt dagegen wenig.
5. S16, S07, S10 ohne Fable ab der Umstellung; welche Rückfragen im Prototyp entfallen, einzeln benennen.
6. Bereichsleitungen: Modell, Leeren nach jeder Aufgabe, Arbeit aus PLAN.md.
7. **Reihenfolge der Projekte:** welche Sitzungen nach der Umstellung laufen – entscheidet nur die Inhaberin.

Ziel: gewichteter Wochenverbrauch höchstens 20 % des Bezugszeitraums; Kontrolle mit demselben Skript.

## 5. Ablauf

Messung bis 30.12., Vorschlag an die Inhaberin bis 04.01., Norm vor dem 10.01., eine Woche Probe vor der Umstellung.
Modell: Sonnet misst und schreibt, Opus oder die Leitung prüft. Gegenprüfung dieses Plans: Bereichsleiterin Software,
24.12., „tragfähig: ja“, 13 Befunde, eingearbeitet.
