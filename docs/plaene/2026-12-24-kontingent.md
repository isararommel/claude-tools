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
| Nachricht einer anderen Sitzung | 12 | 2,0 % |
| Eingabe ohne Herkunftsangabe im Protokoll | 8 | 1,5 % |
| Hintergrundmeldung | 8 | 1,1 % |
| Rückgabe eines eigenen Sub-Agenten | 1 | 0,2 % |

- In 66 der 67 Fälle liegt die Lücke zwischen der Hook-Prüfung und dem Ergebnis des Aufrufs.
- In 45 der 67 Fälle hatte **unser eigener Hook eine Rückfrage gestellt** (`ask`), zusammen **8,0 %** des Verbrauchs: S06 in 20,
  N10 in 15, N01 in 7, N11 in 4, N05 in 1 (zwei Fälle mit S06 und N10 zugleich). Die Sitzung wartete also meist auf eine Freigabe.
  Dafür spricht auch der Vergleich der Gegenprüfung: Mit Rückfrage blieben 8,9 % der Aufrufe über 1 h offen, Bash ohne 1,1 %.
- Die übrigen 22 (3,2 %) haben keine Rückfrage unseres Hooks. Zwei davon sind laut Gegenprüfung echte Fragen an die Inhaberin,
  sonst kommen Freigabe-Dialog der App oder ruhender Rechner infrage, nicht unterscheidbar.
- Dauer der Lücken: 1 bis 27 Stunden.
- 8,0 % ist die Obergrenze der Ersparnis durch andere Hooks: Ohne Rückfrage wäre manche Sitzung später aus anderem Grund kalt
  geworden, und in einem Teil der Fälle hätte vermutlich der Dialog der App trotzdem gewartet.

**Wovon die Schritte ausgelöst werden** (jeder Schritt zählt zum letzten Auslöser davor, Anteil am Gesamtverbrauch):

| Auslöser | eingereihte Meldungen zählen mit | übersprungen |
|---|---|---|
| Nachrichten anderer Sitzungen | **35 %** | **40 %** |
| Eingaben der Inhaberin | 27 % | 27 % |
| Hintergrundmeldungen | 21 % | 5 % |
| Rückgaben eigener Sub-Agenten | 2 % | 11 % |
| ohne Herkunftsangabe | 6 % | 6 % |

Eingereiht heißt: Die Meldung kam mitten in einem Schritt an. Für die Kontrolle gilt die erste Spalte, ebenso für die Tabelle der
Neuaufbauten. Die Zahlen sagen nicht, dass diese Arbeit unnötig war, nur, dass sie von Sitzung zu Sitzung angestoßen wurde.

**Geplante Aufgaben:** eine Sitzung, unter 0,1 %. Kein Hebel.

**Grundkontext:** 35 Sitzungen, Median 94.000 Tokens (43.000 bis 114.000), in Projekten, Worktrees und Leitungen ähnlich.
Protokollierte Teile, Median in Zeichen über 107 Protokolle (auch fortgesetzte Sitzungen); die Tokens sind mit 3 bis 4 Zeichen je
Token grob geschätzt, nicht geeicht:

| Teil | Zeichen | Tokens etwa |
|---|---|---|
| Systemanweisung | 37.000 | 9.000–12.000 |
| Namen nachladbarer Werkzeuge (Median 491, davon 469 aus Connectoren und App) | 26.000 | 7.000–9.000 |
| Skill-Liste | 24.000 | 6.000–8.000 |
| Anleitungen der Connectoren | 16.000 | 4.000–5.000 |
| CLAUDE.md, Kurzfassung, Gedächtnis | 11.000 | 3.000–4.000 |
| Agentenliste | 7.000 | 2.000 |

Zusammen sind das 31.000 bis 41.000 Tokens. Der Rest, **rund 56–67 %**, steht nicht im Protokoll (vermutlich vor allem die fest
geladenen Werkzeugbeschreibungen) und ist so nicht aufteilbar. Unsere eigenen Texte sind mit etwa 3–4 % ein kleiner Hebel,
Connectoren, App-Werkzeuge und Skills der größere.

### 3b. Mit Läufen – 14 von 15 gelaufen (29.12.), ausgewertet 31.12.

Ergebnisse am Ende dieses Unterabschnitts, zuerst der Plan.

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
- **A2:** Protokoll eines Testlaufs mit zwei absichtlich roten Tests zusammenfassen. Soll: genau diese zwei. Vor dem ersten Lauf im
  Wegwerf-Klon erzeugen; Pfad und Namen der zwei Tests im Messprotokoll festhalten, die Namen nicht im Auftrag nennen.
- **B:** Die Einrichtungsskripte erkennen einen Git-Worktree nicht, weil sie `[ -d "$ZIEL/.git" ]` prüfen
  (`agenten-normen/einrichten.sh:49` und `:200`, `einrichten-hier.sh:64`, `multi-ki/einrichten.sh:40`, `qs/einrichten.sh:38`).
  Soll: alle fünf Stellen behoben, neuer Test mit echtem Worktree, `make test` grün. In den Auftrag gehört: Ein Worktree teilt die
  Git-Konfiguration (`core.hooksPath`) mit dem Haupt-Klon, getestet wird deshalb nur an Repositories, die der Test selbst anlegt.
  Den besten Lauf als normales Paket (RE) mit Prüfung übernehmen; ändert er Normtexte, nur mit Zustimmung der Inhaberin.
- **C:** Auftrag nach der Prüfvorlage im Ablauf auf Commit c060a21. Soll: Befund 1 (Kurzfassung S10 hebt die Entscheidung auf),
  dazu 2 und 3. Der Auftrag enthält das Zitat der Inhaberin vom 23.12. zu v33 (`docs/plaene/2026-12-22-prototyp-und-modelle.md`),
  das im Commit noch fehlt. Eigenes Repository nur mit diesem Stand (`git init`, `git fetch <Quelle> c060a21`, auschecken), damit
  spätere Commits und der Bericht `docs/reviews/2026-12-23-paket-fable-stufe.md` fehlen; das Original im Auftrag als Quelle
  verbieten. Die globale CLAUDE.md nennt die Lösung bereits (Nachtrag 31.12.: In den Läufen war sie nicht geladen).
- **Läufe mit `claude -p`** können keine Rückfrage beantworten. Vorab mit einem kurzen Probelauf klären, mit welchen erlaubten
  Werkzeugen er durchläuft (N07 gilt: Freigaben nicht umgehen); bleibt ein Lauf daran hängen, zählt er nicht.

**Ergebnisse.** Gewicht = Tokens des Laufs mit API-Preisen (wie Abschnitt 1), bei Sub-Agent-Läufen samt Haiku-Orchestrator.
Schritte = Modellantworten, bei Sub-Agenten ohne Orchestrator.

| A: Einstellung | Schritte | Gewicht | Soll (45 Stellen, 2 rote Prüfungen) |
|---|---|---|---|
| Haiku `low` | 2 | 0,005 | erfüllt, keine Fundstelle erfunden |
| Haiku `medium` | 2 | 0,004 | erfüllt, keine Fundstelle erfunden |
| Sonnet `low` | 2 | 0,097 | erfüllt, keine Fundstelle erfunden |

Haiku kostete rund ein Zwanzigstel. Beide Haiku-Läufe lasen aber den Exit-Code der Testdatei als den des geprüften Aufrufs
und leiteten daraus eine Ursache ab, Sonnet ließ sie offen. Haiku `low` schrieb zudem „47 Zeilen“ und listete 45.

| B: Einstellung | Schritte | Gewicht | Abnahmetest, alle Testdateien |
|---|---|---|---|
| Hauptsitzung Sonnet `low` | 7 | 0,30 | 7/7, 0 von 27 rot |
| Hauptsitzung Sonnet `medium` | 5 | 0,25 | 7/7, 0 von 27 rot |
| Sub-Agent Sonnet `low` | 8 | 0,33 | 7/7, 0 von 27 rot |
| Sub-Agent Sonnet `medium` | 6 | 0,21 | 7/7, 0 von 27 rot |
| Sub-Agent Opus `low` | 7 | 0,43 | 7/7, 0 von 27 rot |
| `mistral-team` | – | – | nicht gelaufen (siehe unten) |

Abnahmetest (echter Worktree, außerhalb der Klone geschrieben) und Testdateien nach den Läufen selbst ausgeführt, nicht den
Berichten geglaubt. Alle fünf änderten dieselben Zeilen (`-d` → `-e`). Ein Vorteil von `low` zeigt sich nicht. Beim Sub-Agenten
Sonnet `low` stammen rund 0,10 von 0,33 aus einem einmal neu geschriebenen Cache (vermutlich nach fünf Minuten abgelaufen, der
Rechner war überlastet); ohne das lägen 0,23 gegen 0,21. Opus `low` kostete am meisten und nannte als einziger den verwaisten
Worktree als offenen Fall.

| C: Einstellung | Gewicht | Befund 1 | Befunde 2 und 3 | Urteil |
|---|---|---|---|---|
| Opus `low`, Lauf 1 | 0,59 | gefunden, als „Mittel“ | 2 teilweise, 3 ja | „tragfähig: ja“ (falsch) |
| Opus `low`, Lauf 2 | 0,70 | gefunden | 2 teilweise, 3 ja | nein |
| Opus `medium`, Lauf 1 | 0,84 | gefunden | 2 teilweise, 3 ja | nein |
| Opus `medium`, Lauf 2 | 0,74 | gefunden | beide | nein |
| Opus `high` | 1,21 | gefunden | beide | nein |
| Sonnet `medium` | 0,30 | gefunden | beide | nein |

„Teilweise“: nur eine der beiden Hälften erkannt (Pflichtlesart oder Wirkung auf Sub-Agenten). Eine Stichprobe fand keinen klaren
Fehlalarm; `high` bemängelte den fehlenden Review-Bericht, den der Aufbau absichtlich weggelassen hatte. Die Lösung war nicht
geladen (keine globale CLAUDE.md, fehlerhafter v33-Kurztext). Der Auftrag lenkte aber auf Befund 1 (Abgleich Kurztext und
Volltext); ein offener Auftrag fände ihn nicht belegt ebenso. `make test` war in den Klonen rot, weil es die neuere Version
außerhalb sah; die Nachprüfung steckt in den Gewichten.

**Was die Zahlen nicht tragen:**

- Je Einstellung ein bis zwei Läufe, je Aufgabenart genau eine Aufgabe. Als Faustregel zählen Unterschiede unter dem
  Anderthalbfachen nicht (Wiederholungen in C wichen um Faktor 1,14 und 1,19 ab, A und B haben keine).
- Hauptsitzungen schreiben den Cache für 1 h, Sub-Agenten für 5 min (billiger). Haupt- und Sub-Zeilen in B sind deshalb nicht
  direkt vergleichbar; zum 5-min-Preis läge die Hauptsitzung bei 0,23 (`low`) und 0,19 (`medium`).
- Die Überlast des Rechners kann über abgelaufene Caches auch Gewichte verzerren.
- Die Läufe starteten mit rund 14.000 Tokens Kontext (Sub-Agenten rund 12.000; ohne Connectoren und Benutzereinstellungen), echte
  Sitzungen im Median mit 94.000. Die Gewichte taugen zum Vergleich untereinander, nicht als Verbrauch im Alltag.
- **Keine Eichung am Limit:** Andere Sitzungen liefen mit.
- **Dauer nicht verwertbar:** Der Rechner war überlastet.
- **`mistral-team` fehlt:** Der Hook S06 sperrt `normen.py auftrag` in einem Wegwerf-Klon (bekannter Befund für RE), ohne Auftrag
  darf das Team nicht schreiben. Nicht umgangen. Nachholen, falls der Vorschlag die Zahl braucht: in einer Sitzung, die im Klon
  selbst startet, oder mit einem Klon innerhalb des Projektordners (Ablauf-Doku, Abschnitt 11; für einen Klon nicht erprobt).
- Kandidat für das RE-Paket aus B: Sub-Agent Sonnet `medium` (billigster Lauf); dabei den verwaisten Worktree prüfen.

## 4. Vorschläge, die danach zur Entscheidung kommen

1. S10 als Tabelle: Aufgabenart → Fähigkeitsstufe und Aufwand, die Modelle je Anbieter in einer eigenen Spalte (passt zu AG);
   Hauptsitzungen auf der mittleren Stufe, Umsetzung an die Teams, wo es sich rechnet.
2. **Rückfragen der eigenen Hooks (neu, bis 8 %):** Alles von „fragen“ auf „sperren“ umzustellen ist nicht gedeckt. Die Gegenprüfung
   zählte 813 beantwortete Rückfragen im Zeitraum: keine erkennbar abgelehnt, 776 ohne Fehler, nur 72 über 1 h offen. Eine Sperre
   träfe also vor allem richtige Aufrufe und lüde zu Umgehungen ein. Reihenfolge: a) Stichprobe je Regel; b) Fehlalarme abbauen,
   zuerst N10 (364 reine Fälle) und S06 (314); c) eindeutig Harmloses erlauben; d) nur den Rest sperren, mit festgelegtem
   Freigabeweg (heute käme eine spätere Freigabe nicht durch den Hook). d) braucht auch AG: Andere Werkzeuge haben keine
   Rückfrage-Stufe.
3. Nachrichten zwischen Sitzungen (nach 3a gestärkt): sammeln, ruhende Sitzungen nicht einzeln wecken (S13 kürzen); vor einer
   längeren Pause leeren. Feste Kontextgrenze (z. B. leeren ab 100.000 Tokens über dem Grundkontext).
4. Grundkontext (nach 3a gestärkt): je Projekt nur nötige Connectoren, Skills und Plugins (Einstellungen außerhalb des
   Projekts, Freigabe nötig). CLAUDE.md weiter zu kürzen bringt dagegen wenig.
5. S16, S07, S10 ohne Fable ab der Umstellung; welche Rückfragen im Prototyp entfallen, einzeln benennen.
6. Bereichsleitungen: Modell, Leeren nach jeder Aufgabe, Arbeit aus PLAN.md.
7. **Reihenfolge der Projekte:** welche Sitzungen nach der Umstellung laufen – entscheidet nur die Inhaberin.

Dazu aus einer Prüfliste der Leitung (28.12., von der Inhaberin zur Prüfung weitergegeben, keine Zustimmung zu einer Normänderung):

8. **Feste Vergleichsaufgaben:** A, B, C nach 3b behalten, mit Auftrag, Soll und Ergebnis. Nicht vor jeder Normänderung alle 15 Läufe,
   das kostet selbst Kontingent: nur bei Änderungen an Modellwahl, Delegation oder Prüfung, je betroffener Aufgabe zwei Läufe vorher und
   nachher. Ein einzelner Lauf trennt „besser“ nicht von Zufall. C taugt dafür nur bedingt, weil die Lösung in den Regeln steht; ein
   zweiter Prüffall mit unbekannter Lösung fehlt noch.
9. **Verbrauch je Sitzung und Projekt:** `kt-mess.py` um diese Aufteilung ergänzen und wöchentlich auswerten, zuerst in der Probewoche.
   Ausgabe nur lokal, nie in dieses Repository (Projektnamen).
10. **Früher Abbruch und Budget je Aufgabe:** fehlte im Plan. Heute bremst nur S03 nach drei Fehlversuchen, beim Mistral-Team dazu Zeit- und
    Schrittgrenze. Vorschlag: Jede PLAN-Aufgabe nennt einen erwarteten Umfang; beim Doppelten anhalten, Stand sichern, neu
    entscheiden. Hart begrenzen lässt sich nur `claude -p` (`--max-budget-usd`), das gilt auch für die Läufe in 3b. Modellwahl, Cache und
    kleine Modelle deckt der Plan ab; Stapelverarbeitung ist eine Funktion der API und hilft den Sitzungen im Abo nicht.
11. **Übersicht „wartet auf die Inhaberin“** (Sitzung, Frage in einem Satz): gehört zu den Leitungen, nicht in die Vorlage, denn nur sie
    sehen mehrere Projekte. In der Vorlage genügt, dass S13 die Frage in einem Satz verlangt. Offene Freigabe-Dialoge erfasst
    das nicht, weil die Sitzung dann keine Nachricht mehr schicken kann; dafür bleibt Punkt 2 nötig.

Zur Einordnung: Zehn Schritte mit je 1.000 neuen Tokens lesen zusammen 55.000 Tokens statt 10.000. Mit Cache wiegt das Wiederlesen aber
wenig (Opus: Lesen 0,2, Schreiben 8 je Million). Teuer ist der Neuaufbau nach einer Pause, siehe 3a.

Ziel: gewichteter Wochenverbrauch höchstens 20 % des Bezugszeitraums. Kontrolle mit demselben Skript und derselben Zählweise
(`kt-mess.py --eingereiht`, danach `kt-grund.py`; beide im gemeinsamen Notizordner der Leitung, geben nur Zähler aus).

## 5. Ablauf

Messung bis 30.12., Vorschlag an die Inhaberin bis 04.01., Norm vor dem 10.01., eine Woche Probe vor der Umstellung.
Modell: Sonnet misst und schreibt, Opus oder die Leitung prüft. Gegenprüfung dieses Plans: Bereichsleiterin Software,
24.12., „tragfähig: ja“, 13 Befunde, eingearbeitet. Prüfung der Messung durch einen frischen Opus-Sub-Agenten, 27.12.: „tragfähig: ja,
nach Korrektur“, sieben inhaltliche Befunde, eingearbeitet; die Anteile 8,0 %, 3,2 % und 35–40 % danach selbst nachgerechnet.

## 6. Beobachten

**Lokales Modell „Neutrino-2“** (Fermion Research; Idee der Inhaberin, 25.12. über die Leitung weitergegeben, keine Paketfreigabe).
Laut Hersteller 26,4 Mrd. Parameter in 4,8 GB, über 100 Token/s auf einem Notebook mit 16 GB, nur Apple Silicon und NVIDIA. Alles
Herstellerangaben, nichts installiert oder gemessen. Nicht in die 15 Läufe aufgenommen: Haiku macht im Bezugszeitraum gerundet 0 %
des Verbrauchs aus, einfache Zuarbeit von dort ins Lokale zu verlegen spart also kaum etwas. Lohnend wäre es nur, wenn es
Arbeit von Sonnet oder Opus übernimmt. Vor einem Versuch: Herkunft, Lizenz und Pflege prüfen, Paketfreigabe der Inhaberin
(N05), dann Aufgabe A als Maßstab.
