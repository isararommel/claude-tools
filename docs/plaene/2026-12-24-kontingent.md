# KT – Aus dem Kontingent mehr herausholen (Plan, 24.12.2026)

Auftrag der Inhaberin vom 23.12. (über die Leitung): „aus dem vorhandenen Kontingent so viel wie möglich rauszuholen“.
Ab etwa 17.01.2027 steht nur noch rund ein Fünftel des heutigen Kontingents zur Verfügung. Je Aufgabenaufwand soll
feststehen, ob Opus oder Sonnet arbeitet und mit welchem Denkaufwand; niedriger Aufwand ist ausdrücklich erwünscht.
Prototyp-Sitzungen behalten danach ihre Arbeitsweise („deutlich mehr Freiräume“, „deutlich weniger Rückfragen“), werden
aber günstiger; denkbar ist Opus als Orchestrator mit Sub-Agenten nach den normalen Verteilregeln.

Neue Regeln gelten erst nach Bestätigung der Inhaberin in dieser Sitzung (Normänderung).

## 1. Ausgangslage (gemessen, sieben Tage, lokale Sitzungsprotokolle)

Gewichtet mit den API-Preisen als Näherung. Wie das Abo intern gewichtet, ist nicht veröffentlicht. Für Opus 5.5 und
Sonnet 5.5 sind die Preise der Version 5.6 angenommen, für Sitzungen eine Cache-Dauer von 1 h, für Sub-Agenten 5 min.

| Posten | Anteil |
|---|---|
| Cache schreiben (Kontext neu aufbauen) | ≈ 51 % |
| Cache lesen (Verlauf bei jedem Schritt) | ≈ 33 % |
| Ausgabe (hier wirkt der Denkaufwand direkt) | ≈ 16 % |

| Wer | Anteil |
|---|---|
| Hauptsitzungen Opus (5.5 und 5.6) | ≈ 55 % |
| Hauptsitzungen Fable | ≈ 20 % |
| Hauptsitzungen Sonnet | ≈ 16 % |
| alle Sub-Agenten | ≈ 9 % |

- Mittlerer Kontext je Schritt einer Hauptsitzung: rund 220.000 Tokens. Fast alles lief mit Aufwand `medium`, nichts mit `low`.
- Folgerung: Der Denkaufwand allein reicht nicht. Er senkt die Ausgabe und die Zahl der Werkzeugaufrufe; die großen Hebel
  sind kleiner Kontext, weniger Schritte, weniger Neuaufbau und das Modell der Hauptsitzung.
- Vermutung, zu messen: Neuaufbau entsteht vor allem, wenn eine Sitzung mit großem Kontext nach mehr als einer Stunde
  Pause weiterläuft – auch durch Nachrichten anderer Sitzungen. Rundmeldungen an viele Sitzungen wären dann teuer.

## 2. Fakten aus der Doku (abgerufen 24.12.2026)

- Stufen `low`, `medium`, `high`, `xhigh`, `max`; Standard `medium`. Setzen: `/effort`, `--effort`, Frontmatter `effort:` in
  Agent-Dateien und Skills, Parameter `effort` je Sub-Agent (code.claude.com/docs/en/model-config, …/sub-agents).
- `low` für einfache Aufgaben wie Sub-Agenten, `high` für schwieriges Schließen und Programmieren
  (platform.claude.com/docs/en/build-with-claude/effort). Zahlen zur Ersparnis nennt die Doku nicht.
- **Fable ist im kleineren Plan nicht enthalten**, nur gegen zusätzliche Bezahlung (claude.com/pricing). Betroffen:
  S16 (Prototyp), S07 (zweite Stufe), S10 (große Entwürfe) und Sitzungen, die heute mit Fable laufen.
- Preisverhältnis je Token (Ausgabe) laut Preisliste: Haiku 1, Sonnet 20, Opus 40, Fable 80.

## 3. Messung

Drei Aufgaben aus der eigenen Geschichte mit bekanntem Ergebnis, je Einstellung zwei Läufe als Sub-Agent:

| Aufgabe | Einstellungen | Maßstab |
|---|---|---|
| A Einfaches: Fundstellen suchen, Testlog zusammenfassen | Haiku `low`/`medium`, Sonnet `low` | vollständig, keine erfundene Stelle |
| B Umsetzung: kleiner Punkt aus RE mit Test, in einem Wegwerf-Klon | Sonnet `low`/`medium`, Opus `low` | Tests grün, Diff klein, Zahl der Versuche |
| C Prüfung: Stand c060a21 (v33) mit bekannten Befunden | Opus `low`/`medium`/`high`, Sonnet `medium` | Befund 1 gefunden, Fehlalarme |

Erfasst werden Tokens nach Art, gewichteter Verbrauch, Schritte und Ergebnis. Das sind 20 Läufe. Nach Aufgabe A wird der
Verbrauch angesehen; ist er zu hoch, je Einstellung nur ein Lauf. Zwei Läufe zeigen nur grobe Unterschiede – das steht
dann so im Ergebnis. Dazu aus den Protokollen: Anteil des Neuaufbaus nach Pausen über einer Stunde.

## 4. Vorschläge, die danach zur Entscheidung kommen

1. S10 als Tabelle: Aufgabenart → Modell und Aufwand.
2. Kontext: Grenze, ab der eine Sitzung nach der Aufgabe leert; Meldungen sammeln statt einzeln an alle Sitzungen.
3. S16, S07, S10 ohne Fable ab der Umstellung; Prototyp mit weniger Rückfragen (welche entfallen, einzeln benennen).
4. Zahl gleichzeitiger Sitzungen, Modell der Bereichsleitungen, mehr Arbeit an die Teams (eigenes Kontingent).
5. Ziel: gewichteter Wochenverbrauch höchstens ein Fünftel von heute; Kontrolle mit demselben Messskript.

## 5. Ablauf

Messung bis 30.12., Vorschlag an die Inhaberin bis 04.01., Norm vor dem 10.01., eine Woche Probe vor der Umstellung.
Modell: Sonnet misst und schreibt, Opus oder die Leitung prüft.
