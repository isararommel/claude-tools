# Agenten-Normen v22 (Kurzfassung)

Volltext: `normen/normen.toml`, Rollen: `normen/rollen.toml`; Aufträge an Teams enthalten den Volltext. Bei Widerspruch gilt die strengere Regel.

**Muss (Hooks):** N01-KEINE-ZERSTOERUNG, N02-TESTS-SIND-TABU, N03-KEINE-GEHEIMNISSE, N04-BELEG-STATT-BEHAUPTUNG, N05-KEINE-NEUEN-PAKETE, N06-NUR-ERLAUBTE-PFADE, N07-KEIN-AUTO-MODUS, N08-KEINE-ALTLASTEN, N09-SICHERE-MUSTER, N10-KEIN-COMMIT-DURCH-TEAMS, N11-ARBEITSZWEIG.

**Soll:**
- S01-KEIN-POLLING: Oberflächen und Dienste fragen nicht im Takt ab, sondern bekommen Änderungen geschoben (SSE, inotify, Timer).
- S02-MINIMALE-LOESUNG: Nur ändern, was verlangt oder klar nötig ist; keine zusätzlichen Dateien, Abstraktionen oder Optionen.
- S03-SCHLEIFEN-BREMSE: Nach drei gescheiterten Versuchen am selben Problem anhalten und den Befund melden (vorher Advisor fragen).
- S04-KEINE-ERFUNDENEN-APIS: Nur nachweislich vorhandene Funktionen und Optionen nutzen (--help, Quelltext, Doku der installierten Version).
- S05-SELBSTSTAENDIG: Nur echte Entscheidungen fragen und am Ende bündeln; sonst selbst umsetzen, prüfen, committen, PR, `normen.py merge`; Dateien mit Edit/Write ändern.
- S06-CODE-MODE: _(nur Hauptsitzung/Orchestrator)_ Ab etwa drei zusammenhängenden Aufrufen ein Auswerte-Skript nach ${TMPDIR}/code-mode-runs/ schreiben, nur Ergebnis ausgeben; Muss-Normen gelten im Skript; vertraute Werkzeuge nur direkt aufrufen.
- S07-SUPERVISOR: _(nur Hauptsitzung/Orchestrator)_ Advisor vor Plan/Schnittstellen, vor heikler Kernlogik, nach drei Fehlversuchen, vor „fertig“/Merge und vor Normänderungen; Rat ist Empfehlung; nicht verfügbar → ohne ihn weiter, im Bericht nennen.
- S08-CLEAR-FAEHIG: _(nur Hauptsitzung/Orchestrator)_ Nach jeder abgeschlossenen Aufgabe Stand und nächste Aufgabe (mit Modell) in PLAN.md committen und pushen, berichten, dann die eigene Sitzung leeren (/clear) – außer eine Frage ist offen oder Arbeit läuft noch. Zu Beginn nur den PLAN-Kopf lesen.
- S09-MELDEWEG: _(nur Hauptsitzung/Orchestrator)_ Bewertete Probleme (Freigaben, Werkzeuge, Normen, Abläufe) mit `normen.py melden` im privaten Werkzeug-Repository melden, nie im öffentlichen.
- S10-MODELLWAHL: _(nur Hauptsitzung/Orchestrator)_ Planung, Schnittstellen, heikle Kernlogik, Abnahme: stärkstes Modell. Leichtes (Suchen, Lesen, Zusammenfassen, Messläufe, mechanische Änderungen, Prüfläufe) ohne Rückfrage an Sub-Agenten mit `model: sonnet` (Suche: Explore/Haiku); Kleinigkeiten inline. Jede PLAN-Aufgabe nennt ihr Modell.
- S11-KURZER-KONTEXT: _(nur Hauptsitzung/Orchestrator)_ CLAUDE.md samt Importen höchstens 6000 Byte, PLAN.md höchstens 300 Zeilen (Erledigtes nach archiv/), jeder Inhalt an genau einem Ort; `pruefen` meldet Überschreitungen.

**Rollen:** Fable (Advisor) prüft → Claude (Hauptsitzung) entscheidet und committet → Teams/Explore arbeiten zu → die Inhaberin gibt frei

**Prüfen:** `make test` und `python3 normen/normen.py pruefen --diff`. Gesperrte Pfade (nie an externe Teams): –. Ausnahme im Code: `normen-ausnahme: <ID> – Begründung`.
