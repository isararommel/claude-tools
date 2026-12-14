# PLAN – zentrale Aufgabenliste

**Jede Sitzung beginnt hier.** Die Inhaberin startet Sitzungen regelmäßig mit `/clear` neu, um Kontingent zu sparen. Deshalb steht
hier alles, was eine frische Sitzung zum Weiterarbeiten braucht: Stand, nächste Aufgaben mit genug Einzelheiten, offene Fragen.
Nach jeder erledigten Aufgabe wird diese Datei aktualisiert (abhaken, nächste Aufgabe ausformulieren) und mitcommittet.

*Stand: 13.12.2026. **v28 (LT: S13-LEITUNG, Meldeweg an die Bereichsleitung über `[leitung]` in projekt.toml)** **gemergt** (PR #69),
Review `docs/reviews/2026-12-13-paket-lt.md`. Davor **v27 (EF: Normen ohne Rückfrage einspielen)** gemergt (PR #66). Davor
**v26 (SL: Sitzungen mergen selbst, Lebensende von Teilsitzungen) gemergt** (PR #57); davor
**v25 (CQ, Qualitätstor N12)** (PR #63; Folgepaket CQ2 – Projekte aktivieren das Tor erst danach) und v24 (VL, PR #56).
Nächste Aufgabe: **SK** (Skills; Modell: Opus), dann **DT** (Opus), **HD**; D2, E nach Entscheidung der Inhaberin; offen: A2 Punkte 4–6, G, H.*

## Verweise

| Datei | Wofür |
|---|---|
| [KONZEPT.md](KONZEPT.md) | Ziel und Aufbau von claude-tools |
| [CHANGELOG.md](CHANGELOG.md) | Normen-Versionen (aktuell v24; Einzelheiten aller früheren Pakete stehen dort) |
| [agenten-normen/](agenten-normen/LIES-MICH.md) | Quelle der Normen, Hooks, normen.py |
| [vorlage/docs/multi-ki-ablauf.md](vorlage/docs/multi-ki-ablauf.md) | Ablauf mit mistral-team / gemini-analyst |
| [NEUES-REPOSITORY.md](NEUES-REPOSITORY.md) | Neues Projekt einrichten |
| [buero-ansicht/](buero-ansicht/LIES-MICH.md) | Live-Büroansicht aller lokalen Sitzungen (Hooks → lokaler Dienst → SSE); Einrichten der Hooks in `~/.claude/settings.json` macht die Inhaberin |
| [docs/plaene/](docs/plaene/) | Entwürfe und Spikes (v6-Plan, v7-Entwurf, Sandbox-, Worktree-, Recherche-Spike) |
| [archiv/](archiv/) | Erledigte Pakete, Messprotokolle, alte Entscheidungen (aus PLAN.md verschoben, bis 05.12. und bis 12.12.) |

## Arbeitsweise (kurz)

- **Kontext sparen (v22):** nach jeder Aufgabe Stand hier committen, dann Sitzung leeren (S08); Leichtes an Sonnet (S10);
  diese Datei höchstens 300 Zeilen, Erledigtes nach `archiv/` (S11). Jede Aufgabe nennt ihr Modell.
- **Teilsitzungen (v23, S12):** eigenständige Teilaufgaben (eigener Branch/PR, anderes Repository) als untergeordnete
  Sitzung im eigenen Worktree starten; laufende Teilsitzungen hier mit Name, Branch und erwartetem Ergebnis eintragen;
  ohne Werkzeug letzte Zeile „Neue Sitzung möglich – Aufgabe X, Modell Y“. Paket **TS (v23)**: PR #55; nach dem
  Merge Haupt-Arbeitsbaum per Fast-Forward auf main (Version 23 prüfen), dann Ankündigung an die Projektsitzungen.
  Offen: globale CLAUDE.md um S12 ergänzen (Zustimmung der Inhaberin), Zustellung an geleerte Sitzung messen.
- Öffentliches Repository: keine Namen, Server, privaten Projekte oder Pfade; Inhaberin nur als `{inhaberin}`.
- Eigener Branch je Aufgabe, PR, Merge über `python3 normen/normen.py merge <PR>`; Testbefehl `make test`.
- Normen nur in der Quelle (`agenten-normen/`, `multi-ki/`) ändern, `meta.version` erhöhen, CHANGELOG ergänzen, dann
  `bash einrichten.sh . --test "make test"` (spielt die Kopie ein). `tests/test_v4.py` prüft die Versionsnummer (mit anheben).
- Projekte holen Änderungen mit `python3 normen/normen.py aktualisieren`; der Multi-KI-Teil braucht `multi-ki/einrichten.sh` oder
  Handarbeit (seit v22 ersetzt es den CLAUDE-Abschnitt zwischen den Marken; `docs/multi-ki-ablauf.md` kommt als `.vorlage`).
- Bekannte Grenzen: `disallowedTools: advisor` wirkt nicht (Probe 16.11., Sperre nur per Anweisung); `~/.vibe/config.toml`
  braucht vollständige Modelleinträge (Server-Liste lieferte nur GLM-5.3 Flash); N03 sperrt `*.secret` auch in Temp (entschieden).
- Rückmeldungen der Projekte: offene Issues im privaten Rückmelde-Repository (Ziel aus `~/.config/claude-tools/rueckmeldung-repo.txt`) und lokale
  Kopien unter `<projekt>/.normen/rueckmeldungen/`. Seit v21: zu Sitzungsbeginn übertragen und kommentieren (CLAUDE.md); Schließen nur nach Rückfrage.
- Nach jedem Normen-Release die anderen Claude-Code-Sitzungen per `ListAgents`/`SendMessage` informieren.
- Bekannter Hook-Fehlalarm: Liegt der Arbeitsordner einer *anderen* Projektsitzung hier, sperrt deren Hook Befehle mit `>`.
- **`normen.py aktualisieren` liest den Arbeitsbaum dieses Ordners** (`[quelle].pfad`), also den gerade ausgecheckten Branch,
  nicht `main`. Projekte nur aktualisieren lassen, wenn hier `main` (oder ein gemergter Stand) ausgecheckt ist.

## Nächste Aufgaben (in dieser Reihenfolge; nach jeder Aufgabe /clear, S08)

### KS. Kontext sparen (Normen v22) *(✅ gemergt 07.12., PR #54; Rückmeldungen offen)*

Drei Vorgaben der Inhaberin als Grundvoraussetzung in allen Repositories: /clear zwischen Aufgaben, Sonnet für leichte
Arbeit, kurze CLAUDE.md. **Entscheidungen der Inhaberin 05.12.:** Claude leert die Sitzung selbst; Claude stellt das
Modell selbst um; globale `~/.claude/CLAUDE.md` durch Kurzfassung ersetzen (alte als `.bak`). **Befund:** Die App
verweigert den Modellwechsel für die eigene Sitzung (`set_session_model`: „must not silently re-price its own turns“) –
umgesetzt als Sonnet-Sub-Agenten für Leichtes und Modell-Empfehlung je PLAN-Aufgabe (S10); `clear_session` mit `"self"`
ist erlaubt (S08).
**Messung vorher (claude-tools):** immer geladen ≈ 23 KB (globale CLAUDE.md 3,3 KB, Projekt-CLAUDE.md 5,8 KB,
`kurz.md` 13,7 KB), PLAN.md 1242 Zeilen. **Nachher (Worktree):** CLAUDE.md 2,8 KB + `kurz.md` 3,1 KB (≤ 6 KB, S11),
PLAN.md ≈ 200 Zeilen (Archiv `archiv/PLAN-bis-2026-12-05.md`, per Sonnet-Agent, Zeilenabgleich 0 fehlend); globale
CLAUDE.md nach dem Merge ≈ 1 KB.
**Umgesetzt (Advisor S07-1/S07-5 vorab):** S08 neu, S10, S11 (nur Hauptsitzung, Feld `kurz`), `kurz.md`-Generator knapp
(AGENTS-Block voll), S11-Hinweise in `pruefen`, CLAUDE-Abschnitt mit Endmarke und Ersetzen in `multi-ki/einrichten.sh`,
Ablauf Abschnitt 10, S07 modellneutral, CHANGELOG v22; Tests angepasst/ergänzt,
`make test` grün. **Zurückgestellt:** compact-Hook gibt `kurz.md` nach Kompaktierung doppelt aus (≈ 3 KB, Test hält
ihn bewusst) – in einem Projekt messen, dann entscheiden.
**Entscheidungen der Inhaberin 07.12.:** S10 bleibt „Sonnet-Sub-Agenten + Modell-Empfehlung je Aufgabe“ (Selbst-
Umstellen nicht möglich); Gutachter: Modell legt der Aufruf fest, Agent-Dateien ohne festes Modell.
**Nachträge nach Advisor (S07-4, 7d8db9b):** Umstiegstest v21→v22 (`tests/test_umstieg.py`, altes `normen.py`
aktualisiert, Sperrpfad bleibt), Muss-Normen mit Kurzsatz, Sperrliste im Abschnitt nur noch aus `projekt.toml`, S08-Ausweg
(Werkzeug fehlt/abgelehnt) und Bericht vorher in PLAN, Grenze 8000 Byte (6000 war Claudes Zahl). Selbst-Leeren im
Betrieb noch nicht gemessen.
**Gemini-Review (07.12.):** 14 Befunde, eingearbeitet (robuste Ersetzung, Sicherung, S10-Vorrang der Teams, S08 nicht
auf main, Kurzsätze, Doku); Advisor vor dem Merge: Sperrpfad-Prüfung beim Ersetzen, Meldung zu agy (Leseumfang) gesendet.
Review-Bericht `docs/reviews/2026-12-07-paket-ks.md`, PR #54 (Label `meilenstein`).
**✅ Gemergt 07.12.** (PR #54, main 0d004a1); Haupt-Arbeitsbaum per Fast-Forward auf 0d004a1 (Version 22, `kurz.md`
4901 Byte). Globale `~/.claude/CLAUDE.md` nach Zustimmung ersetzt (≈ 1,6 KB, alte als `.bak-2026-12-07`); auf Wunsch der
Inhaberin mit Haiku für sehr Einfaches (Suchen, Auflisten, Zusammenfassen ohne Urteil; Haiku 5.5: 1 Mio. Kontext,
≈ 1/20 der Sonnet-Kosten laut Modellreferenz). QS-S-Entscheidungen 07.12.: Startwerkzeug in allen eingerichteten
Projekten freischalten (in der Ankündigung), Probeaufträge und `CLAUDE.md.bak` in den Büros gelöscht (INDEX-Zeilen
bleiben). Ankündigung an 10 Projektsitzungen (aktualisieren, `multi-ki/einrichten.sh` mit denselben Angaben, PLAN
kürzen, Modell je Aufgabe, QS-Freigaben, Messwerte erbeten); Rückmeldungen hier eintragen.
**Offen:** (a) v23-Kandidat: Haiku-Stufe auch in S10/`kurz.md` aufnehmen (heute nur global). (b) Erste Messung des
Selbst-Leerens: vor dem Aufruf hier „ausgelöst am …“ notieren, die nächste Sitzung trägt das Ergebnis ein.
(c) Worktree `.claude/worktrees/ks` nach Rückfrage ohne `--force` entfernen. (d) Rückmeldungen der Projekte
(Bytes vorher/nachher, PLAN-Zeilen, clear_session). Modell: Sonnet für das Eintragen, Opus für (a).
**Rückmeldungen v22:** Projekt 1 (npm, 07.12.): v21 → v22 gemergt, Tests grün, `pruefen` 0 Fehler; CLAUDE.md + kurz.md
17 891 → 6 988 Byte; PLAN 253 → 250 Zeilen; alter Abschnitt ohne eigene Ergänzungen, `.vorlage` übernommen,
settings.json „ergänzt“ ohne inhaltliche Änderung (Meldung irreführend, vgl. #111); QS-Startwerkzeug freigeschaltet;
`clear_session` noch nicht erlebt (Sitzung endete mit offener Frage), `selbsttest --sitzung` steht aus.
Projekt 2 (Python, 08.12.): v21 → v23 gemergt, 220 Tests grün, `pruefen` 0 Fehler, `selbsttest` 5/5 gesperrt; CLAUDE.md +
kurz.md 20 330 → 9 472 Byte nach `einrichten.sh` (über 8000!), erst nach Kürzen des Projektteils 7 893; PLAN 908 → 135
Zeilen. Befunde: (e) `einrichten.sh`/Anleitung sollte melden bzw. anleiten, wenn der Projektteil die 8000 reißt;
(f) S11-Anleitung: beim Archivieren nach „offen“, „Restpunkt“, „Entscheidung“ suchen – drei offene Punkte wären sonst
verloren gegangen; (g) **`clear_session` „self“ scheitert im Auto-Modus:** ein Hook ergänzte die Eingabe um `session`
(Klassifizierer konnte nicht prüfen), zweiter Aufruf als „dangerous“ abgelehnt; Abhilfe evtl. Allow-Regel für
`mcp__ccd_session_mgmt__clear_session` – **Entscheidung der Inhaberin**; welcher Hook ergänzt, ist zu klären (Opus).

### CQ. Code-Qualität je Sprache – **Normen v25** *(Zustimmung der Inhaberin 07.12.; Branch `paket-cq`, PR #63; Review `Mergereif: ja`, Merge per `normen.py merge`)* — Modell: Opus

Plan und Entscheidungen 07.12.: [docs/plaene/code-qualitaet-plan.md](docs/plaene/code-qualitaet-plan.md); Review:
[docs/reviews/2026-12-09-paket-cq.md](docs/reviews/2026-12-09-paket-cq.md) (24 Befunde, alle bestätigten behoben).
Inhalt: N12-QUALITAETSTOR, Sets in `vorlage/normen/qualitaet/`, `normen.py qualitaet fix|check|werkzeuge`, Hooks Claude/Vibe,
Schreibschutz `konfig-aendern`, N05-Liste neuer Abhängigkeiten, S11 8500 Byte. Nach dem Merge: Hauptordner auf main,
Sitzungen ankündigen. **Offen für die Inhaberin:** globale `~/.claude/CLAUDE.md` nennt noch 8000 Byte (S11 jetzt 8500).

### CQ2. Qualitätstor in claude-tools aktiv – **Normen v28** *(Branch `paket-cq2`; Review `docs/reviews/2026-12-13-paket-cq2.md`)* — Modell: Opus
Werkzeuge installiert (Ruff, ty, ShellCheck, shfmt; Freigaben der Inhaberin 12.12.), Strenge „schlank“, live geprüft (Claude, Vibe).
**Nachzug (Sonnet):** nach Merge von PR #62 `buero-ansicht/` aus `[qualitaet].ausschliessen` nehmen, `ruff format` + 5 ty-Befunde.
**Offen:** Biome bei ignorierten Dateien (nicht freigegeben); Claude meldet bei PreToolUse ohne Ausgabe „no usable answer“, ein SessionStart-Hook endet mit Exit 7 (Ursache offen); Edit-/Stop-Hook greifen für Sitzungen mit Wurzel im Hauptordner nicht in deren Worktree (nur Pre-Commit/Merge-Tor).
**Rückmeldung (Projekt 4):** `multi-ki/einrichten.sh` bricht beim Ersetzen des CLAUDE-Abschnitts mit Exit 2 ab, wenn dort ein Glob (`*.sql` aus `forschungsdaten`) steht.

### A2. agy-Freigaben: Nacharbeiten — Modell: Opus (Freigaben, Sicherheit)

Paket A ist gemergt (PR #19, Bericht `docs/plaene/agy-freigaben-spike.md`). Entscheidungen der Inhaberin 18.11.:
- ✅ Kopie nach `~/.claude/agents/gemini-analyst.md`: erledigt 18.11. (vorher identisch mit der alten Repo-Fassung).
- Sperrpfade (`.geminiignore` sperrt in agy nichts): **nichts sperren** – `gemini-analyst` bleibt in allen Projekten nutzbar.
- Globale `~/.gemini/antigravity-cli/settings.json` (`deny` mit `*` und `Edit`/`Write`/`MultiEdit` wirkungslos,
  `"agentMode": ""`): an die Sitzung des privaten Server-Werkzeug-Projekts gemeldet; sie hat es der Inhaberin vorgelegt
  und ändert selbst nichts. Hier nichts ändern.
- `git … --output`/Lesen außerhalb: Die Inhaberin hat es an diese Sitzung übergeben; deren Empfehlung ist umgesetzt
  (enge Liste: keine `cat`/`grep`/`git log|diff|show` und keine Test-/Buildbefehle mehr, nur `read_file`;
  CHANGELOG „enge Liste“). Der geänderte Satz in `normen.py auftrag` kommt mit v14 (Paket B) in die Projekte.
  Die Kopie der neuen Fassung nach `~/.claude/agents/` braucht eine eigene Rückfrage.
Offen:
4. Projekte: `docs/multi-ki-ablauf.md` angleichen, projekteigene `command(x*)`-Einträge umstellen (mit Paket G).
5. Rückmelde-Issues zu agy-Freigaben (v7, v11) mit Verweis auf den PR schließen (Entscheidung 18.11.).
6. Hook-Prüfung, dass `agy -p` nie ohne `--mode` und ohne `"agentMode":""` startet: nicht in v14 aufgenommen (Umfang),
   Kandidat für die nächste Normen-Version.
7. ✅ 18.11. Rückmelde-Issues zu v14: `--dateien` geschlossen; „erster vibe-Lauf ungesperrt“ und Zeitlimit 540 s
   kommentiert und offen (warten auf Beleg-Log bzw. weitere 1200-s-Läufe).
8. **Unfertige Stände gelangen in Projekte** (Befund 18.11. aus einer Projektsitzung): Ein Projekt hatte „v14“ aus dem
   Arbeitsbaum von claude-tools eingespielt, während v14 noch auf dem Branch entstand – gleiche Versionsnummer, älteres
   `normen.py`; `aktualisieren` ersetzt die Datei zwar, aber weder es noch das Prüftor melden den Unterschied. Vorschlag:
   `einrichten.sh`/`aktualisieren` spielen nur von sauberem `main` ein (sonst Abbruch mit Hinweis) und `herkunft.toml`
   speichert den Commit der Quelle; `aktualisieren` meldet „gleiche Version, anderer Stand“. Kandidat für die nächste Version.

### HD. Skriptdateien wie Befehle zerlegen (Zitate, `$(…)`, Heredocs) *(Folgepaket aus HT, 26.11.; Reihenfolge: Inhaberin)* — Modell: Opus (Hook-Kernlogik)

Ziel: `bash -n`/`bash x.sh` auf große Skriptdateien (370 KB, base64-Heredoc) in < 2 s und ohne Scheingründe prüfen.
Befund (HT): `_maskiert`/`_segmente_pos` kennen `$(…)` in `"…"` nicht (`V="$(curl … | sed -n 's/.*"versi…'`), ein
Teilbefehl umfasst dann 4754 Zeilen; `shlex.read_token` ist bei langen Token quadratisch; Heredoc-Rümpfe der Datei
werden zeilenweise als Befehle gelesen (3004 Gründe „Skript H4sI… nicht gefunden“). Heute 20–50 s → Frist → `nein`
(Ergebnis wie vorher, aber Fehlalarme bei harmlosen großen Skripten möglich).
Schritte: (1) Advisor zu Plan/Schnittstellen; (2) `_shell_datei_bewerten` auf den `_Zerleger` aus v19 umstellen (Zitate,
`$(…)`, Heredoc-Rümpfe als Daten), `_maskiert` nur noch für einzelne Teilbefehle; (3) Abnahmetest vorher rot (Skript
mit `"$(… '"' …)"` und base64-Heredoc: Dauer-Verhältnis, keine Scheingründe, echte Befunde bleiben); (4) Alt/Neu-Vergleich
über Transkript-Befehle (Skripte `code-mode-runs/ht/vergleich.py`, `klassen.py` als Muster, nur Scratchpad) – Abweichungen
einzeln begründen, da Entscheidungen sich ändern; (5) Version, einspielen, Sitzungen informieren.
Offen mitnehmen: Vibe-Timeout mit `strict = true` messen (Probe-Hook `sleep` > `timeout` in Scratchpad-Projekt, `vibe -p`);
Beobachtung `fragen` im Auto-Modus (ein `ask` des Hooks lief ohne Eingabe der Inhaberin durch – nicht nachgestellt).

### Rückmeldungen bis 07.12. (privates Rückmelde-Repository und Projekt-Sitzungen, noch nicht eingeplant)

- **N02 sperrt eigene neue Testdateien** (#158, #174, #182, #193, #206, #215, #229, #242): Der Hook sperrt Teams das
  Fertigstellen einer im selben Auftrag neu angelegten, noch nicht eingecheckten Testdatei. Vorschlag: im Auftrag
  genannte neue Testdateien (`.normen-auftrag`) für den Lauf freigeben.
- **Vibe-Modelle/502** (#172, #177, #199, #207, #208, #212, #228, #181): Upstream-502/520 brechen Läufe ab; Warnung
  „Settings for model mistral-large-4-0 are ignored“, `active_model` fehlt im Export. Vorschlag: Modelleinträge in
  `~/.vibe` bereinigen, Wiederholungs-/Fortsetzungsregel (exit 3, `--resume`) festlegen.
- **agy-Modell veraltet** (#170, #176, #179, #211): Dokumentierte ID gemini-3.8-flash-high ist nicht mehr verfügbar,
  Läufe nutzen gemini-4-hydrogen-high. Vorschlag: Quelle und Abläufe auf die neue ID umstellen.
- **agy headless und Lesesperren** (#40, #48, #104, #171, #197, #198, #240; 27.11.): Freigaben greifen nicht (wc,
  read_file); headless „auto-denied“, wenn ein Befehl nötig wird (#104: Prompt hielt das Bildmodus-Format nicht ein);
  agy liest nur im Lauf-Ordner – Bilder des Auftrags müssen dort liegen (Meldung schlägt `--dangerously-skip-permissions`
  vor, N07), teils Lesen außerhalb trotz Freigabe; verlangtes `--print-timeout` eigenmächtig gesenkt. Vorschlag:
  Freigaben, Bildmodus-Vorlage und Ablauf Abschnitt 7 schärfen; verlangte Zeitgrenze übernehmen.
- **agy-Recherche: Belege** (#60): Suchtreffer als „belegt“, keine Seite geöffnet (Freigabeliste erlaubt keinen
  Abruf), mehrere falsche Fakten mit Quellenangabe. Vorschlag: Belegregeln und Stichprobenpflicht in der Vorlage.
- **Vibe Smart-Approve** (#86, #186, #201, #209, #216, #236; 27.11.): Lehnt freigegebene Edits, Testbefehle, Builds
  und neue Einrichtungsskripte ab; über die Schnittstelle (ohne Terminal) gibt es keine Bestätigung; Warnung „Create
  Unsafe Agents“ beim Standardaufruf. Vorschlag: solche Aufträge interaktiv im Terminal der Inhaberin; in Aufträgen
  nie „Sperre wiederholen“; Aufruf dokumentieren – Läufe enden sonst am Zeit- oder Rundenlimit.
- **Vibe umgeht Sperren** (#85, #109, #116, #182, #189, #202, #214, #232): Ausweichen per `cp -p` (Exec-Bit),
  `python -c` oder Einzelbefehle; Sperren werden nicht gemeldet; Hilfsdateien außerhalb des Lauf-Ordners; `chmod 644`
  gesperrt. Vorschlag: Meldepflicht bei Sperren im Auftrag, Sperren umgehungsfest machen, Exec-Bit-Fall regeln.
- **mistral-team-Schnittstelle** (#180, #185, #188, #191, #200, #210, #239): Lauf-Ordner im TMPDIR geht bei Neustart
  verloren; Zeitlimit wird auf 1800 s gekappt; vor-status.txt außerhalb; Zwischenstand statt Ergebnis; keine
  Fortsetzungsdatei ohne Write. Vorschlag: Lauf-Ordner dauerhaft, Schnittstelle und Pflichtschritte nachziehen.
- **Hook-Fehlalarme N06/S06** (#112, #113, #136, #145, #156, #166, #169, #173, #187, #190; 26.11.): lesende
  git-Unterbefehle gegen `lesbar_extern` (`git -C … log/merge-base/show/rev-parse/status` wie `diff` behandeln),
  lesendes `cp`, Variablenpfade, Browserprüfung, Attrappen im Scratchpad, kurze `python -c`, Testskripte mit
  Loopback-Testserver (#136) werden gesperrt; Absturz bei langer Zuweisung; Pflichtzeile mit Sperrpfaden löst den
  eigenen Hook aus. Vorschlag: Hook entschärfen, Testfälle aus den Meldungen nachstellen.
- **pruefen/auftrag** (#159, #168, #213, #219): `pruefen --diff` meldet untracked Altdateien als N06; N02 zählt
  entfernte Asserts nur global; `make test` kollidiert bei parallelen Sitzungen (feste Ports). Vorschlag:
  Ausgangsstand merken, Begründung je Assert, freie Ports.
- **Einrichten in fremden Repositorys** (#135): `aktualisieren`/`einrichten.sh` hängt Zeilen an die getrackte
  `.gitignore` an, bei der Ersteinrichtung wurde eine vorhandene ersetzt. Vorschlag: `.git/info/exclude` bzw. lokaler Modus.
- **N08 und Review-Bericht** (#150, #226): Dateinamenmuster sperrt `docs/reviews/…` bei Branch-Namen mit -v<Zahl>.
  Vorschlag: Review-Berichte von N08 ausnehmen.
- **Ollama-Zugang vom Mac** (#69, #125): OpenAI-kompatible Schnittstelle zu Ollama auf dem Server, Priorität hoch
  ({inhaberin}-Wunsch, blockiert zwei Projekte). Vorschlag: gemeinsam umsetzen, nur Ergänzungen aus #125.
- **Sonstiges** (#39, #111, #156): Erster Vibe-Selbsttest im neuen Projekt einmal wirkungslos (nicht nachstellbar);
  Vorlage `[review]` kritisch leer dokumentieren, einrichten.sh meldet „ergänzt“ ohne Änderung; rm-Probe in
  NEUES-REPOSITORY.md für Claude ungeeignet.

### VL. Eine Quelle `vorlage/` (Normen v24) *(✅ gemergt 08.12., PR #56; SL/v26 ✅ PR #57 – Einzelheiten `archiv/PLAN-bis-2026-12-12.md`)*

Offen: Symlink `agenten-normen/projekt` entfernen, wenn alle Projekte ≥ v24 sind. Befunde aus Rückmeldungen v24: (h) Branch `…-v22` ergibt Berichtsnamen, der unter das
N08-Muster fällt (wie bei v21) – Muster oder Namensregel prüfen; (i) `multi-ki/einrichten.sh` erkennt den Regelblock in
`AGENTS.md` nur an der Überschrift, neue Sperrpfade landen nicht in „Diese Pfade nicht lesen“; (j) LIES-MICH-Beispielpfad
`~/Projekte/claude-tools` weicht vom üblichen Ort ab (Beispiel neutral lassen, ggf. „anpassen“ dazuschreiben).

### RE. Reibung beim Einspielen beheben (Rückmeldungen zu v24–v26, 13.12.) — Modell: Opus (Hook/einrichten-Logik), Tests Sonnet

Alle angeschriebenen Projekte haben v26 eingespielt und selbst gemergt (globale CLAUDE.md der Inhaberin vom 13.12.
erlaubt Einspielen ohne Rückfrage). Dabei gemeldet, nach Dringlichkeit:
1. **Branchname ↔ N08** (dritte Meldung, auch (h) oben): Review-Tor verlangt `docs/reviews/<datum>-<branch>.md`, N08
   sperrt Versionszusätze wie `-v25` im Namen → Branch umbenennen schließt den PR. Lösung: N08-Muster für Review-Berichte
   ausnehmen oder Branch-Namensregel („normen-aktualisieren“) in Ablauf und `aktualisieren`-Ausgabe.
2. **einrichten.sh überschreibt projekteigene Texte** im markierten CLAUDE.md-Abschnitt (von Hand wiederhergestellt).
   Vor dem Ersetzen Inhalt außerhalb der Vorlage erkennen und abbrechen oder erhalten (wie Sperrpfad-Prüfung in v22).
3. **`.gitignore` mit `*.vorlage`** ignoriert 12 von 14 Dateien unter `normen/qualitaet/vorlagen/` → `aktualisieren`
   prüft und ergänzt Ausnahme bzw. benennt die Vorlagen um. Entscheidung: Projekte tracken die Vorlagen (wie
   claude-tools mit `!…/qualitaet/vorlagen/*.vorlage`); bis RE bleiben sie in den Projekten ungetrackt.
0. **Vorrang – `.geminiignore`-Vorlage verliert projekteigene Sperrliste** (Datenschutz): Einspielen darf
   projekteigene Sperrpfade nie entfernen; Test mit Projekt-Sperrliste.
4. **`normen.py merge` scheitert an ungetrackten Dateien** im Arbeitsbaum – nur getrackte Änderungen prüfen oder klar melden.
5. **einrichten.sh meldet „ergänzt .claude/settings.json“** und legt Sicherung an, obwohl nichts geändert wurde.
6. ~~Hook „einstellungen“~~ – erledigt durch EF/v27 (PR #66). Grenze: Teams auch bei `bash -n`/`git diff` auf
   `einrichten.sh` gesperrt.
7. **Prüftor ignoriert die CI:** `normen.py merge` prüft nur lokal; ein PR kam lokal grün (Node 24) durch, die CI
   (Node 22) war rot. Prüftor soll vorhandene GitHub-Checks des PRs abwarten/auswerten (ohne Takt-Abfrage, S01).
8. **Pre-Commit-Hook kommt aus dem Hauptbaum:** Ein Worktree-Branch auf älterer Normversion kann erst committen,
   nachdem main eingemergt ist (DOK-1).
9. **Vibe-Bash-Sperre bei fehlenden Pfaden:** `selbsttest` meldet `vibe/bash` „unklar“; die Lösch-Probe auf einen nicht
   vorhandenen Pfad lief ohne Sperre durch (Rückmeldung 278).
10. **Git-Worktree nicht erkannt:** `einrichten.sh` und `aktualisieren` melden „kein Git-Repository“, wenn `.git` eine
    Datei ist (Worktree) – `git rev-parse` statt Ordnerprüfung.
11. **N06-Fehlalarm seit v27:** rein lesendes `git -C <claude-tools> show <rev>:vorlage/… > <scratchpad>/…` wird als
    „schreibt in claude-tools“ gesperrt (Rückmeldung 282, zwei Projekte).
Abnahme: Tests je Punkt, `make test`, `pruefen --diff`, selbst mergen, Ankündigung. Als Teilsitzung (S12), nach CQ2.

### SK. Normabläufe als Skills statt CLAUDE.md-Text *(Wunsch der Inhaberin 09.12.)* — Modell: Opus (Plan, Schnittstellen), Umsetzung Sonnet/mistral-team

Ziel: Wiederkehrende Abläufe (z. B. Normen einspielen und selbst mergen, Teilsitzung starten/abschließen, Delegation an
ein Team, Gutachten beauftragen) als Claude-Code-Skills bündeln, die erst bei Bedarf geladen werden; CLAUDE.md und
`kurz.md` verweisen nur noch darauf (S11, weniger Dauer-Kontext). Vorbild: das öffentliche Repository
`anthropics/skills` (Aufbau `SKILL.md` mit Frontmatter `name`/`description`, Zusatzdateien), dazu `skill-creator`.
Schritte: 1. Ablauf-Abschnitte in `vorlage/docs/multi-ki-ablauf.md` und Normen-Prompts sichten: Welche sind Abläufe
(Skill), welche Regeln (bleiben Norm)? 2. Format und Ablageort klären (Projekt `.claude/skills/` über `vorlage/`,
eingespielt von `einrichten.sh`) – an der Doku der installierten Claude-Code-Version prüfen (S04), auch ob Skills in
Teilsitzungen und mit `claude -p` laden. 3. Plan mit Advisor (S07), Messung vorher/nachher (Byte immer geladen,
Auslösetreffer). 4. Pilot mit einem Skill, dann ausrollen. Abnahme: `make test`, `pruefen --diff`, Messwerte im Bericht,
Merge selbst über `normen.py merge`. Als Teilsitzung starten (S12), nach CQ/SM wegen gemeinsamer Normdateien.

### DT. Design-Team (Ersteller + Kritiker) als Sub-Agenten *(Wunsch der Inhaberin 23.11., nach P)* — Modell: Opus

Ziel: ein Designer-Team analog zu `mistral-team`/`gemini-analyst` – zwei Rollen: **Design-Ersteller** (experimentierfreudig,
kreativ: Entwürfe, Varianten, Mock-ups) und **Design-Kritiker** (kritisch: prüft Entwürfe auf Gestaltung, Lesbarkeit,
Barrierefreiheit, Konsistenz, begründet und priorisiert Befunde). Claude koordiniert: Ersteller liefert, Kritiker prüft,
Ersteller überarbeitet (begrenzte Runden).
Schritte (Vorschlag): (1) Advisor zu Plan/Schnittstellen; (2) Entscheidung der Inhaberin: welcher Anbieter/welches Modell
je Rolle (Claude-Sub-Agent z. B. Sonnet, oder extern über Mistral/Gemini – Kontingent und Datenschutz), Ausgabeformat
(HTML-/SVG-Entwürfe, Artifacts, Bilder?), wo Entwürfe landen; (3) Agenten-Definitionen in der Quelle (`multi-ki/`, wie
die bestehenden `.claude/agents/*.md`), Rollen in `rollen.toml` (Rechte wie gemini-analyst: lesen, schreiben nur Pfade
aus `.normen-auftrag`), Abschnitt im Ablauf (`multi-ki-ablauf.md`: wann delegieren, Auftragsvorlage, Kritik-Runden),
`CLAUDE.md`-Vorlage; (4) Tests (Rollen, Hook-Rechte); (5) Normen-Version, einspielen, Sitzungen informieren.
Offene Fragen an die Inhaberin: Anbieter je Rolle; nur Web-/UI-Design oder auch Grafik/Logos; Zahl der Kritik-Runden.

### D2. Sandbox einführen? *(Entscheidung der Inhaberin offen)* — Modell: Opus (Entscheidungsvorlage)

Grundlage: Nachtrag Paket D im Sandbox-Bericht. Weg 2 ist machbar, verlangt aber: (1) Sandbox-Block mit
`excludedCommands: ["vibe *", "agy *"]` in den **Benutzer-Einstellungen** (`~/.claude/settings.json`; Einstellungsänderung →
Freigabe; Projekt-Ebene laut Programmtext wirkungslos, ggf. mit einem Lauf belegen), (2) Aufrufform von `mistral-team`/`gemini-analyst` als bloßer Befehl (Pfade wörtlich, kein `RUN=`/`ALLOW=` davor,
keine Umleitung; Ergebnis über `--output-dir` bzw. Werkzeug-Ausgabe; agy-Freigaben als wörtliches `--settings`-JSON) – dafür
den Normen-Hook prüfen (findet er die Prompt-Datei ohne `RUN=`?), (3) fester Lauf-Ordner `/tmp/claude-<uid>/…` statt `${TMPDIR}`,
(4) `einrichten.sh`/`aktualisieren` außerhalb der Sandbox. Vorher nachmessen: `--output-dir` allein, agy im Hintergrund.
Abwägung: Im Auto-Modus kam bei ausgenommenem vibe (ein Lauf) keine Rückfrage; die Sandbox schützt dort vermutlich nur die
übrigen Bash-Befehle. Weitere Auto-Modus-Fälle (agy, Schreiben außerhalb) noch messen.
Nebenbei offen: Skill `fewer-permission-prompts` (häufige lesende Befehle → Allowlist-Vorschlag zeigen, nicht eintragen).
Treiber zum Nachmessen: Python-`pty`, `CLAUDE_CODE_FORCE_SESSION_PERSISTENCE=1`, `--permission-mode` ausdrücklich setzen,
Vertrauens-Dialog steht auf „No“ (Pfeil runter + Enter), Bildschirmtext ohne Leerzeichen vergleichen.

### E. `meta.ebenen` *(Frage 5, eingeplant)* — Modell: Sonnet

Entwurf in `docs/plaene/guardrails-v7-entwurf.md` Abschnitt 6: `[meta].ebenen` (Hooks / Sandbox / nachgelagert / Restgefahr)
in `normen.toml`, Ausgabe in `kurz.md`. Text an den Stand nach Paket D anpassen (Sandbox weiter „geplant“?). Normänderung:
Advisor vorher (S07 Punkt 5), Freigabe der Inhaberin.

### F. Worktree je Team-Lauf *(Frage 5, eingeplant, nach A–E)* — Modell: Opus

Grundlage `docs/plaene/worktree-spike.md` (nur innerhalb unter `.worktrees/`). Vorbedingungen aus den offenen Fragen: echter
Vibe-Lauf im Worktree, getrackte Sperrpfade/sparse-checkout, normales `git worktree remove` löscht git-ignorierte Dateien.

### H. Entschlacken und Archiv *(Wunsch der Inhaberin 18.11.)* — Modell: Sonnet (teilweise erledigt durch das Archiv in KS)

PLAN.md und ähnliche Dateien regelmäßig entschlacken: Erledigtes wandert in passende Dateien unter `./archiv/`; ebenso
alle anderen alten, nicht mehr benötigten Daten (z. B. erledigte Spikes und Entwürfe in `docs/plaene/`). Schritte:
1. In claude-tools selbst: `archiv/` anlegen (z. B. `archiv/plan-2026-11.md`, `archiv/plaene/`), Erledigt-Abschnitt und
   abgeschlossene Pakete aus PLAN.md dorthin, erledigte Pläne per `git mv`; Verweise (PLAN-Tabelle, CHANGELOG) anpassen.
2. Für alle Projekte: Regel in die PLAN-Vorlage (`vorlage/PLAN.md`) und ggf. als Ergänzung zu S08 – das wäre eine
   Normänderung (Advisor S07 Punkt 5, Freigabe der Inhaberin). Vorschlag: „Am Paketende Erledigtes nach `archiv/`
   verschieben, PLAN.md enthält nur Offenes und die letzten Schritte“.
3. Klären: wann „regelmäßig“ (je Paketende? ab N Zeilen?) und ob `archiv/` von `.geminiignore`/Tests ausgenommen wird.

