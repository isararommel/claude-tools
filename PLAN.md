# PLAN – zentrale Aufgabenliste

**Jede Sitzung beginnt hier.** Die Inhaberin startet Sitzungen regelmäßig mit `/clear` neu, um Kontingent zu sparen. Deshalb steht
hier alles, was eine frische Sitzung zum Weiterarbeiten braucht: Stand, nächste Aufgaben mit genug Einzelheiten, offene Fragen.
Nach jeder erledigten Aufgabe wird diese Datei aktualisiert (abhaken, nächste Aufgabe ausformulieren) und mitcommittet.

*Stand: 01.01.2027. Aktuell **v36** (Teilsitzungen in Orca S12, Tests nur lokal N11; offen für RE: N07-Hook sperrt `orca agent launch`/`--agent` nicht, Weg noch nicht mit echtem Auftrag durchgespielt). **Übergabe mit allen Einzelheiten und Zitaten:
[docs/plaene/2026-12-22-prototyp-und-modelle.md](docs/plaene/2026-12-22-prototyp-und-modelle.md).** Reihenfolge (Inhaberin 22.12.):
1. ✅ PROTO (v31; erster Einsatz 23.12.: vier `npm install` nach `cd prototyp` ohne Rückfrage, aber im Auto-Modus; offen: Hook-Protokoll, Gegenprobe außerhalb). 2. ✅ MODELLE
(v32, Variante C). 3. **Als Nächstes KT – Kontingent** (Auftrag der Inhaberin 23.12., Stichtag etwa 17.01.2027: danach rund ein Fünftel des Kontingents, Fable laut Preisseite nicht enthalten): [Plan](docs/plaene/2026-12-24-kontingent.md); ✅ Protokollmessung 27.12. (Abschnitt 3a: lange offene Rückfragen eigener Hooks kosten bis 8 %, andere offene Aufrufe weitere 3 %; Nachrichten zwischen Sitzungen stoßen 35–40 % an). ✅ Läufe 3b (29./31.12.: 14 von 15, `mistral-team` durch S06 gesperrt, offen). **Nächster Schritt: Vorschlag an die Inhaberin bis 04.01.** (Plan Abschnitt 4; Sonnet, Opus prüft; Datum der Umstellung nachfragen). Dringlich für RE: #363. 4. **AG – anbieterunabhängiger Umbau** (vorgezogen, Inhaberin 28.12.). 5. SP, DN (Nummern bei Merge vergeben; Entscheidungen der Inhaberin offen). ✅ v35 (Inhaberin 23.12. „Ja soll kommen“): Prototyp-Sitzungen immer mit Fable – befristet bis zur Umstellung, Nachfolge in KT. Aus dem ersten Prototyp noch prüfen (RE): S06 sperrt Skript-Schreibzugriffe auch in `prototyp/`, S02-Hinweis dort ohne Wert, `.claude/launch.json` liegt außerhalb, Stillstand nach Abbruch.
**Befund für RE (23.12.):** `bash x.sh` mit `npm install -g` im Skript fragt nicht nach (N05; gemessen, auch vor v31). Prüftor/Hook soll „v32“ im Namen eines Review-Berichts sperren (gemeldet, nicht nachgestellt). `multi-ki/einrichten.sh`: fehlt die Endmarke des neuen CLAUDE-Abschnitts, steht „Compact instructions“ danach doppelt (gemessen, nur bei Handlöschung).
claude-tools meldet über `[leitung]` „Bereichsleiterin Software“; generisches Femininum für alle Rollen (#293, offen).
**Teilsitzungen:** DOK-3 (Branch `paket-dok-3` gepusht, ohne PR: TS/OpenAPI/CSP fertig, TypeDoc-Dateilese-Tags entschärft; offen: CSP im
Browser messen, Tests, LIES-MICH, main einmergen, PR/Merge, Portal-Repository, vHost-Auftrag; Opus; Notiz `dok-vis.md`) · SM
(Stufenmodell, vollständig auf `origin/claude/paket-sm-v28` df14ffe, ohne PR; alter Branch `claude/paket-sm-47352d`
veraltet, Löschen nach Merge nur mit Freigabe) · LT/LT2 gemergt (PR #69/#71/#76). Versionen: nächste freie Nummer vor
jedem Merge per `git fetch` bestimmen.
**Seit v32: „Modell: Opus“ in älteren Aufgaben heißt Sonnet leitet, Opus prüft** (außer die Inhaberin startet mit Opus). Nach dem 5.1.: Advisor-Satz aus Agent-Dateien und `test_code_mode.py`. **Offene Fragen an die Inhaberin:** `[leitung]` beim
Einspielen als Normalablauf (`aktualisieren --leitung`); dazu SP, DN, CK (unten).
**Befund für RE (14.12.):** Aus einer Sitzung in claude-tools sperrt der S06-Hook `python3 normen/normen.py …` eines
*anderen* Projekts als Wegwerf-Skript; das `normen.py` von claude-tools wirkt nur auf `ROOT` = eigener Ordner (kein
Projektpfad). Fremde Projekte lassen sich von hier also weder mit `pruefen` noch mit `merge` bedienen (Ersatz: dortiger
pre-commit-Hook, `gh pr merge` nach eigenem Prüftor). Vorschlag: vertrautes `normen.py` per Hash/Herkunft erkennen
oder `--projekt PFAD`. Dasselbe trifft Worktrees neben dem Projekt (23.12. in einem Projekt, nachgestellt); Umweg in der Ablauf-Doku, Abschnitt 11.
**In Arbeit: SP** (Sicherheitsprüfung mit OWASP Cheat Sheets, Nummer nach MODELLE neu vergeben, Entwurfs-PR #80, Worktree
`.claude/worktrees/paket-sp`): wartet auf sieben Entscheidungen der Inhaberin (im PR).
**In Arbeit: DN + ER** (Nummer nach SP, Entwurfs-PR #83 auf Basis `paket-sp`, Worktree `.claude/worktrees/paket-dn`):
S15-GESTALTUNG (Bewegung ≤ 300 ms, reduced-motion, UX-Gesetze), Prüfpunkte `qs/rollen/design.md`/`ux.md`,
Review-Prüffragen 0/3 nach Elephant Goldfish, Bericht `docs/recherche/2026-12-16-er-erweiterungen.md` (Ponytail und
Setup-Plugin verworfen, unslop übernommen). Wartet auf fünf Entscheidungen der Inhaberin (im PR); die Bereichsleiterin
Spiele hat nach zwei Runden keine Einwände mehr (17./18.12., eingearbeitet). `make test` rot nur am kurz.md-Budget (= SP-Entscheidung 5). Nach SP-Merge: auf main umstellen,
S15 umnummerieren, falls SP zu N13 wird; Review mit `Mergereif: ja`.
OSV-Scanner/zizmor (SP, Punkt 27) nur nach Freigabe. **Idee der Inhaberin (23.12., nicht eilig, Entscheidung offen; Vorlage mit Empfehlung zusammen mit SP/DN):** Prüfmethode aus `FareedKhan-dev/kimi-k3-in-c` (bisher nur README gelesen): bei Umbau, Optimierung, Portierung „gleiche Eingabe, exakt gleiche Ausgabe“ gegen eingecheckte Vergleichsdaten (N04, Review-Vorlage); Größe/Prüfsumme nach großen Downloads; eigener Exit-Code für „lief durch, Ergebnis unbrauchbar“.
Danach **RE** (Opus, Tests Sonnet), #293, #294/#296; in RE auch: `pruefen` meldet
`testbefehl = "true"` und einen `[leitung].name`, der in keinem Projekt sonst vorkommt (Vorschlag der Leitung 18.12.).
**CK** (Opus, Normänderung, Zustimmung der Inhaberin nötig; Vorschlag der Leitung 18.12.): den Block
`multi-ki-abschnitt` aus `vorlage/CLAUDE-abschnitt.md` (steht in allen Projekt-CLAUDE.md, wiederholt S07/S08/S10 und die
globale CLAUDE.md) auf Verweis auf `docs/multi-ki-ablauf.md` plus Datenschutzsatz kürzen; spart ≈ 1 KB je Projekt und
löst die 8500-Byte-Grenze in claude-tools (Stand v34 knapp darunter, mit SP/DN darüber).
**AG – anbieterunabhängig** (Konzept 19.12., `docs/plaene/anbieterunabhaengig-konzept.md`; Auftrag der Inhaberin über
die Leitung; **Inhaberin 27.12.: „Bitte daran denken da ganze Projekt Anbieter-agnostisch umzubauen“** – also Umbau des ganzen Projekts, nicht nur Konzept; bis dahin neue Normtexte schon anbieterneutral schreiben, zuerst KT; Reihenfolge: **„Wir folgen deine Empfehlung“** (Inhaberin 28.12.) auf „direkt nach KT, vor SP und DN“). Erster Schritt: Konzept neu fassen (Übergabe, Abschnitt 4; Opus prüft) und der Inhaberin vorlegen; die zehn Entscheidungen ruhen bis dahin. Bisherige Stufen: 0 SP/DN/RE (entfällt als Vorbedingung, beim Neufassen prüfen), 1 AGENTS.md als Quelle (mit CK),
Rollen nach Fähigkeit, 2 pre-push (ohne CI auf GitHub, v36), 3 Adapter, 4 Orchestrierung ohne App, 5 Umbenennung (`llm-coding-tools`). Opus.
**graphify freigegeben** (Zitat „Ja“ der Inhaberin, 19.12., über die Bereichsleiterin Software, auf „einmaliger Lauf ohne
Installation und ohne MCP“): graphifyy 0.9.131 über uv, nur `extract --code-only` + `export callflow-html`, nie `install`/
Hooks/MCP; erster Lauf im größten Projekt nach /v1-Umstellung (Leitung meldet). Archiv: `hook_no_verdict`, v24–v28.
Nach der Reihenfolge oben: **SK** (Skills; Modell: Opus), dann **DT** (Opus), **HD**; D2, E nach Entscheidung der Inhaberin; offen: A2 Punkte 4–6, G, H.*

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

- **Kontext sparen (v22):** nach jeder Aufgabe Stand hier committen, dann Sitzung leeren (S08); Einfaches an Haiku (S10);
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

### KS. Kontext sparen (Normen v22) *(✅ gemergt 07.12., PR #54; Einzelheiten `archiv/PLAN-bis-2026-12-12.md`)*

Offen: (b) Messung `selbsttest --sitzung`; (e) `einrichten.sh` warnt, wenn der
Projektteil 8500 Byte reißt; (f) S11-Anleitung: beim Archivieren nach „offen“, „Restpunkt“, „Entscheidung“ suchen;
(g) `clear_session` „self“ im Auto-Modus abgelehnt (Hook ergänzt `session`) – Allow-Regel? **Entscheidung der Inhaberin**.
### Rückmeldungen bis 16.12. (übertragen am 16.12., Einplanung in RE bzw. eigene Pakete)
- **#311 entfällt** (`merge` liest keine GitHub-Checks): Vorgabe der Inhaberin 01.01.2027, keine Tests auf oder durch GitHub (v36, N11).
  Issue nach Rückfrage schließen; Tests wie `e2e` gehören in den lokalen Testbefehl.
- **#302 Worktrees:** `aktualisieren` meldet im Worktree „kein Git-Repository“ (`git rev-parse` statt `.git`-Ordner);
  `merge` scheitert ohne `.venv` (Hinweis in der Meldung); ignorierte Vorlagen (= #296). **#299** Köder-Hook greift bei
  absolutem Pfad nicht (Pfad normalisieren, Selbsttest ergänzen). → RE.
- **#305 Qualitätstor-Baseline** für große Projekte (Befunde je Datei/Regel festhalten, nur neue sperren, Baseline
  schrumpft nur; Formatierung dateiweise) – eigenes Paket nach RE (Opus), Entscheidung der Inhaberin 14.12. liegt vor.
- **Abläufe:** #309 Teilsitzungen melden nicht an die Leitung (Pflichtsatz in Delegation/`start_session`-Brief, mit
  S13); #304 Befehle für die Inhaberin immer mit vollem Pfad (Ablauf-Regel); #301 Musteraufruf Vibe `--time-limit 1200`
  und `run_in_background`; #313 Vibe-Modellname `mistral-large-4-0` vs. `-0-3` abgleichen (mit #250/#268).

### Rückmeldungen bis 14.12. (übertragen am 14.12., Einplanung in RE bzw. eigene Pakete)
- **#293 Generisches Femininum** (Vorgabe der Inhaberin 14.12.): alle Rollen im generischen Femininum, in Fließtext
  über Personen allgemein mit Doppelpunkt (Nutzer:innen). Betrifft `rollen.toml`, `gutachter-*`, `vorlage/`, `docs/`,
  `normen.toml`, `kurz.md` – Normänderung (Opus). **#294** S13-Kurzfassung: „Zitat von die Inhaberin“ – Platzhalter
  `{inhaberin}` passt nicht zur Präposition; Satz umstellen. **#296** `.gitignore`-Vorlage `*.vorlage` verschluckt
  `normen/qualitaet/vorlagen/*.vorlage` – Muster auf `docs/*.vorlage` einschränken (RE).
- **Neu bis 27.12. (20 Issues, #319–#355):** [docs/plaene/2026-12-27-rueckmeldungen.md](docs/plaene/2026-12-27-rueckmeldungen.md), Einplanung in RE.
- **Hooks zu streng:** N02 sperrt im Lauf neu angelegte Testdateien aus `.normen-auftrag` (#245); N06 wertet Skripte
  bzw. `cp`-Quellen aus `lesbar_extern` als Schreibziel (#247, #271, #282 → RE 11); S06 erkennt Schreibzugriffe in
  Heredocs an Interpreter nicht (#267). **Abläufe:** `normen.py merge`/`melden` scheitern in Cloud-Sitzungen an gesperrtem
  GraphQL – `gh api` REST statt `gh pr` (#259); Auto-Modus sperrt Vibe-Start mit `--trust` (#253); `selbsttest --sitzung`
  Köder selbst auslösen (#255); feste Testports kollidieren (#248, Vorlage: freie Ports). **Modelle:** Vibe-Modellnamen
  und Beleg `active_model` (#250, #268), Gemini-Modell in Vorlage und Agent angleichen, ggf. Wert in projekt.toml (#266).
  Bereits in RE: #274 (RE 1/2), #278 (RE 9). #288 erledigt (LT2, v30; geschlossen 14.12.).

### CQ2. Qualitätstor in claude-tools aktiv – **Normen v29** *(Branch `paket-cq2`; Review `docs/reviews/2026-12-13-paket-cq2.md`)* — Modell: Opus
Werkzeuge installiert (Ruff, ty, ShellCheck, shfmt; Freigaben der Inhaberin 12.12.), Strenge „schlank“, live geprüft (Claude, Vibe).
**Nachzug (Sonnet):** nach Merge von PR #62 `buero-ansicht/` aus `[qualitaet].ausschliessen` nehmen, `ruff format` + 5 ty-Befunde.
**Offen:** Biome bei ignorierten Dateien (nicht freigegeben); Claude meldet bei PreToolUse ohne Ausgabe „no usable answer“, ein SessionStart-Hook endet mit Exit 7 (Ursache offen); Edit-/Stop-Hook greifen für Sitzungen mit Wurzel im Hauptordner nicht in deren Worktree (nur Pre-Commit/Merge-Tor).
**Rückmeldung (Projekt 4):** `multi-ki/einrichten.sh` bricht beim Ersetzen des CLAUDE-Abschnitts mit Exit 2 ab, wenn dort ein Glob (`*.sql` aus `forschungsdaten`) steht.

### A2. agy-Freigaben: Nacharbeiten — Modell: Opus (Freigaben, Sicherheit)

Paket A ist gemergt (PR #19, Bericht `docs/plaene/agy-freigaben-spike.md`). Entscheidungen der Inhaberin 18.11. und
erledigte Punkte (1–3, 7): `archiv/PLAN-bis-2026-12-16.md`. Offen:
4. Projekte: `docs/multi-ki-ablauf.md` angleichen, projekteigene `command(x*)`-Einträge umstellen (mit Paket G).
5. Rückmelde-Issues zu agy-Freigaben (v7, v11) mit Verweis auf den PR schließen (Entscheidung 18.11.).
6. Hook-Prüfung, dass `agy -p` nie ohne `--mode` und ohne `"agentMode":""` startet: nicht in v14 aufgenommen (Umfang),
   Kandidat für die nächste Normen-Version.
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
Schritte: (1) Opus-Prüfung (S07) zu Plan/Schnittstellen; (2) `_shell_datei_bewerten` auf den `_Zerleger` aus v19 umstellen (Zitate,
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

### LT2. Weitergeleitete Freigaben über die Leitung *(Rückmeldung 288; Entscheidung der Inhaberin 14.12.: „(a) gilt, für Pakete und [leitung] – als LT2 umsetzen“; **v30**, Branch `paket-lt2`)* — Modell: Opus. S13: wörtliches Zitat der Inhaberin über die Leitung = Freigabe nach N05 und für `[leitung]`; Hook-Rückfrage bleibt; (c) `aktualisieren --leitung` nicht entschieden.

### SK. Normabläufe als Skills statt CLAUDE.md-Text *(Wunsch der Inhaberin 09.12.)* — Modell: Opus (Plan, Schnittstellen), Umsetzung Sonnet/mistral-team

Ziel: Wiederkehrende Abläufe (z. B. Normen einspielen und selbst mergen, Teilsitzung starten/abschließen, Delegation an
ein Team, Gutachten beauftragen) als Claude-Code-Skills bündeln, die erst bei Bedarf geladen werden; CLAUDE.md und
`kurz.md` verweisen nur noch darauf (S11, weniger Dauer-Kontext). Vorbild: das öffentliche Repository
`anthropics/skills` (Aufbau `SKILL.md` mit Frontmatter `name`/`description`, Zusatzdateien), dazu `skill-creator`.
Schritte: 1. Ablauf-Abschnitte in `vorlage/docs/multi-ki-ablauf.md` und Normen-Prompts sichten: Welche sind Abläufe
(Skill), welche Regeln (bleiben Norm)? 2. Format und Ablageort klären (Projekt `.claude/skills/` über `vorlage/`,
eingespielt von `einrichten.sh`) – an der Doku der installierten Claude-Code-Version prüfen (S04), auch ob Skills in
Teilsitzungen und mit `claude -p` laden. 3. Plan mit Opus-Prüfung (S07), Messung vorher/nachher (Byte immer geladen,
Auslösetreffer). 4. Pilot mit einem Skill, dann ausrollen. Abnahme: `make test`, `pruefen --diff`, Messwerte im Bericht,
Merge selbst über `normen.py merge`. Als Teilsitzung starten (S12), nach CQ/SM wegen gemeinsamer Normdateien.

### DT. Design-Team (Ersteller + Kritiker) als Sub-Agenten *(Wunsch der Inhaberin 23.11., nach P)* — Modell: Opus

Ziel: ein Designer-Team analog zu `mistral-team`/`gemini-analyst` – zwei Rollen: **Design-Ersteller** (experimentierfreudig,
kreativ: Entwürfe, Varianten, Mock-ups) und **Design-Kritiker** (kritisch: prüft Entwürfe auf Gestaltung, Lesbarkeit,
Barrierefreiheit, Konsistenz, begründet und priorisiert Befunde). Claude koordiniert: Ersteller liefert, Kritiker prüft,
Ersteller überarbeitet (begrenzte Runden).
Schritte (Vorschlag): (1) Opus-Prüfung (S07) zu Plan/Schnittstellen; (2) Entscheidung der Inhaberin: welcher Anbieter/welches Modell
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
Opus-Prüfung vorher (S07 Punkt 5), Freigabe der Inhaberin.

### F. Worktree je Team-Lauf *(Frage 5, eingeplant, nach A–E)* — Modell: Opus

Grundlage `docs/plaene/worktree-spike.md` (nur innerhalb unter `.worktrees/`). Vorbedingungen aus den offenen Fragen: echter
Vibe-Lauf im Worktree, getrackte Sperrpfade/sparse-checkout, normales `git worktree remove` löscht git-ignorierte Dateien.

### H. Entschlacken und Archiv *(Wunsch der Inhaberin 18.11.)* — Modell: Sonnet (teilweise erledigt durch das Archiv in KS)

PLAN.md und ähnliche Dateien regelmäßig entschlacken: Erledigtes wandert in passende Dateien unter `./archiv/`; ebenso
alle anderen alten, nicht mehr benötigten Daten (z. B. erledigte Spikes und Entwürfe in `docs/plaene/`). Schritte:
1. In claude-tools selbst: `archiv/` anlegen (z. B. `archiv/plan-2026-11.md`, `archiv/plaene/`), Erledigt-Abschnitt und
   abgeschlossene Pakete aus PLAN.md dorthin, erledigte Pläne per `git mv`; Verweise (PLAN-Tabelle, CHANGELOG) anpassen.
2. Für alle Projekte: Regel in die PLAN-Vorlage (`vorlage/PLAN.md`) und ggf. als Ergänzung zu S08 – das wäre eine
   Normänderung (Opus-Prüfung S07 Punkt 5, Freigabe der Inhaberin). Vorschlag: „Am Paketende Erledigtes nach `archiv/`
   verschieben, PLAN.md enthält nur Offenes und die letzten Schritte“.
3. Klären: wann „regelmäßig“ (je Paketende? ab N Zeilen?) und ob `archiv/` von `.geminiignore`/Tests ausgenommen wird.

