# Übergabe 22.12.2026: Prototyp-Modus, Modellverteilung, Kontext-Ergänzungen

## Entscheidungen der Inhaberin (22.12., in dieser Sitzung, wörtlich)

- Modelle: „dass die ganz simplen primitiven Aufgaben an Haiku gehen, die Standentwicklungsaufgaben, das heißt die
  Orchestrierung innerhalb der Projekte, über Sonnet 5.6 läuft und Opus 5.6 überall quasi als Berater, als Advisor genutzt
  wird. Fable soll nur noch in Ausnahmefällen für wirklich große und erhebliche Aufgaben benutzt werden“.
- Prototyp-Modus: „eigener Ordner Prototyp“; Zeitgrenze „nicht einfach nur die normale Tageszeit, sondern die tatsächliche
  Arbeitszeit. Wenn ich mal einen Tag nicht reagiere oder nichts bestätige, dann soll das bitte nicht verloren gehen“;
  Assets: „statt tonnenweise Spiel- und Grafikmaterial […] selbst zu bauen, sollen bitte vorhandene Assets-Sets, die
  kostenlos und nutzbar sind, dafür herangezogen werden“; übrige Punkte „okay“.
- „Ja, alles wie vorgeschlagen“ – auf den Vorschlag: Prototyp-Modus, Variante C, `claude update`, und die Reihenfolge
  Prototyp-Modus → Modellverteilung → SP und DN (neue Nummern) → AG.
- 23.12. (v33): „Ich möchte, dass, wenn die Rücksprache zwischen Advisor und Modell, also Sonnet und Opus, nicht sinnvoll zum
  Ergebnis führt, dann Fable befragt werden darf.“

## 1. PROTO (v31, Branch `paket-proto`, Worktree `.claude/worktrees/paket-proto`) – erledigt 23.12.

Fertig (Commit ddb59e1): Norm S16-PROTOTYP, Ausnahmen in `normen.py`, CHANGELOG, Versionsliterale der Tests. Alle 25 Testbefehle grün,
`pruefen --diff` 0 Fehler, `kurz.md` 5483 Byte (dafür Kurzzeilen S06, S11, S12 um Nebensätze gekürzt).

Vor dem Merge behoben (23.12.; Ergebnis in `docs/reviews/2026-12-22-paket-proto.md`), offen nur Punkt 5:
1. **Pakete außerhalb des Ordners (gemessen):** Ohne eigenes `package.json` in `prototyp/` zeigt `npm prefix` auf die
   Projektwurzel. Ausnahme nur, wenn zwischen Startordner und `prototyp/` ein eigenes Manifest liegt (npm/pnpm/yarn/bun:
   `package.json`; uv/poetry add: `pyproject.toml`); `pip` nur aus einer venv im Ordner, bloßes `pip install` fragt weiter.
2. **Repository ohne Commit (vermutet):** `git log` in `_prototyp_tage` schlägt fehl und wird nicht abgefangen; mit
   `pruefen --staged` und `stop` messen.
3. **Stop-Hook und Qualitätstor:** laufen weiter über `prototyp/`. `PROTOTYP` in `_q_lauf` zu `aus_praefixe` nehmen; in
   `cmd_stop` Testbefehl und Tor überspringen, wenn nur Dateien in `prototyp/` geändert sind. CHANGELOG-Zeile „Grenze“ anpassen.
4. Text ab Arbeitstag 3 („überschritten“ statt „am Ende dieses Tages“).
5. `cwd` im Hook nach eigenem `cd prototyp` einmal in einer echten Sitzung belegen.
6. Probe als `tests/test_prototyp.py` aufnehmen, Review-Bericht `docs/reviews/2026-12-22-paket-proto.md` mit `Mergereif: ja`.
7. Befunde des unabhängigen Prüfers: siehe unten.

Der Inhaberin zu sagen: Jeder Tag mit einem Commit zählt als ganzer Arbeitstag. Das vorgeschlagene Feld `modus` in
`projekt.toml` und der Abschnitt in `multi-ki-ablauf.md` entfallen (der Ordner genügt). Danach der Bereichsleiterin Spiele
Zeitpunkt und Form melden (erster Einsatz: spielbarer Stand eines ihrer Projekte).

Befunde des unabhängigen Prüfers: eingearbeitet, siehe Review-Bericht.

## 2. Modellverteilung, Variante C (v32, Branch `paket-modelle`) – erledigt 23.12.

- Sonnet 5.6 leitet; an den Pflichtstellen von S07 prüft ein Opus-5.6-Sub-Agent mit festem Kurzauftrag; Haiku für Einfaches;
  Fable nur für große Entwürfe. Grund: Das Advisor-Werkzeug endet für Abos am 5.1.2027
  (code.claude.com/docs/en/advisor.md); danach nur mit `CLAUDE_CODE_ENABLE_DEPRECATED_ADVISOR=1`, nicht empfohlen.
- Betroffen: S07, S10 (die Aussage „Sitzung kann ihr Modell nicht umstellen“ ist überholt: `set_session_model`), S03,
  `rollen_kette`, `rollen.toml`, `multi-ki-ablauf.md`, Agent-Dateien, `qs/`. Dazu die globale CLAUDE.md: nur mit Freigabe.
- Ein Test verlangt „Fable (Advisor) prüft → Claude …“ in `kurz.md` (`tests/test_code_mode.py:82`): Anpassung im PR nennen.
- Übergangsregel laut Bereichsleiterin Software (22.12.): Sitzungen mit Sonnet 5.6, Advisor ist Opus 5.6.

## 3. Kontext-Ergänzungen (Vorschlag der Bereichsleiterin Software, 22.12.) – erledigt 23.12. (v34)

„Sollen diese drei Ergänzungen zu S11 und `multi-ki-ablauf.md` Abschnitt 10 in die Normen?“ Inhaberin 23.12.: „Ja, alle drei“.
1. Funde sofort als eine Zeile mit Datei:Zeile notieren, nicht erst beim Abschluss.
2. Lange Ausgaben in eine Datei umleiten, in den Kontext nur Ergebniszeile und Fehler.
3. „Compact Instructions“ in `vorlage/CLAUDE-abschnitt.md`: Funde mit Fundstelle, Entscheidungen wörtlich mit Datum, offene
   Fragen und laufende Teilsitzungen behalten (8500-Byte-Grenze beachten).

## 4. AG-Konzept neu fassen (nach SP und DN)

Klarstellung der Inhaberin: Es geht darum, „bei den Projekten auch mal die verantwortlichen für die orchestrierung zu
ändern, wenn bspw. limits voll sind“ (Vibe oder agy übernehmen die Projektleitung, später wieder Claude), nicht um /v1.
Zu klären: Übergabeformat über S08 hinaus; AGENTS.md als gemeinsame Quelle; Durchsetzung ohne Claude-Hooks; Fähigkeiten von
Vibe und agy als Leitung; Datenschutz (Forschungs- und personenbezogene Daten nie an `gemini-analyst`, an `mistral-team` nur
mit Freigabe; Feld in `projekt.toml`); Auslöser, Rückkehr und nur eine Schreibende je Repository; Bereichsleitungen;
Umbenennung. Nur Konzept. Die Prüfrolle aus Abschnitt 2 dort wiederverwenden.
