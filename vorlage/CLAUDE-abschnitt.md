<!-- multi-ki-abschnitt -->
## Arbeitsweise (Multi-KI, Kontext sparen)

- Sitzungsbeginn: nur den Kopf von `PLAN.md` lesen. Abschluss jeder Aufgabe nach S08.
- Rollen: Claude plant, legt Schnittstellen fest, schreibt heikle Kernlogik, prüft und committet; ein Opus-Sub-Agent
  prüft an den Pflichtstellen (S07). `mistral-team` setzt um, `gemini-analyst` analysiert viele Dateien und schreibt
  Doku, Explore sucht; Modelle nach S10.
- Vor jeder Delegation `docs/multi-ki-ablauf.md` lesen (Abschnitte 4 und 5; bei Recherche, Review,
  Prüfung (S07), Gutachten den Unterabschnitt von 5): Auftrag mit
  `python3 normen/normen.py auftrag`, Prompt-Datei mit dem Write-Werkzeug, `git status --short` vorher und nachher,
  Diff, Testbefehl und `normen.py pruefen --diff` selbst ausführen, danach `normen.py auftrag --ende`.
- Datenschutz: Geheimnisse an kein Team; Forschungs- und personenbezogene Daten nie an `gemini-analyst`, an
  `mistral-team` nur mit Freigabe der Inhaberin. Gesperrte Pfade (in keinem Auftrag, auch `.geminiignore`, `AGENTS.md`):
  `[pfade].gesperrt` in `normen/projekt.toml`, aufgeführt in `normen/kurz.md`.

# Compact instructions

Beim Komprimieren behalten: Funde mit Datei:Zeile, Entscheidungen der Inhaberin wörtlich mit Datum, offene Fragen, laufende
Teilsitzungen und Hintergrundläufe, Branch und nächster Schritt.
<!-- /multi-ki-abschnitt -->
