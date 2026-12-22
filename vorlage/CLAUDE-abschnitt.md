<!-- multi-ki-abschnitt -->
## Arbeitsweise (Multi-KI, Kontext sparen)

- Sitzungsbeginn: nur den Kopf von `PLAN.md` lesen. Nach jeder Aufgabe Stand und nächste Aufgabe (mit Modell) in
  `PLAN.md` committen und pushen, dann die Sitzung leeren (S08).
- Rollen: Claude plant, legt Schnittstellen fest, schreibt heikle Kernlogik, prüft und committet; ein Opus-Sub-Agent
  prüft an den Pflichtstellen (S07). `mistral-team` setzt um, `gemini-analyst` analysiert viele Dateien und schreibt
  Doku, Explore sucht; Sitzungen laufen mit Sonnet, Einfaches geht an Haiku (S10).
- Vor jeder Delegation `docs/multi-ki-ablauf.md` lesen (Abschnitte 4 und 5; bei Recherche, Review, Prüfung (S07), Gutachten den
  jeweiligen Unterabschnitt von 5): Auftrag mit
  `python3 normen/normen.py auftrag`, Prompt-Datei mit dem Write-Werkzeug, `git status --short` vorher und nachher,
  Diff, Testbefehl und `normen.py pruefen --diff` selbst ausführen, danach `normen.py auftrag --ende`.
- Datenschutz: Geheimnisse an kein Team; Forschungs- und personenbezogene Daten nie an `gemini-analyst`, an
  `mistral-team` nur mit Freigabe der Inhaberin. Gesperrte Pfade (in keinem Auftrag, auch `.geminiignore`, `AGENTS.md`):
  `[pfade].gesperrt` in `normen/projekt.toml`, aufgeführt in `normen/kurz.md`.
<!-- /multi-ki-abschnitt -->
