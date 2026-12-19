# Changelog

Alle wesentlichen Änderungen an `claude-tools` (Agenten-Normen, Multi-KI-Ablauf und Skripte) werden in dieser Datei dokumentiert.

---

## v32 – Gestaltung von Oberflächen (Paket DN) und Review-Prüfpunkte (Sichtung ER) – 2026-12-16

**Aktualisieren nötig:** `python3 normen/normen.py aktualisieren` (`normen.toml`, `normen/kurz.md`) und
`multi-ki/einrichten.sh` (`docs/review-auftrag.md`, `docs/multi-ki-ablauf.md`) – ohne Rückfrage, danach selbst mergen.
Die Gutachter-Rollen (`qs/rollen/design.md`, `ux.md`) werden nicht eingespielt; die Agent-Kopien unter
`~/.claude/agents/gutachter-*` erneuert nur `qs/einrichten.sh <qs-ziel> --benutzer-agents` (Einstellung unter ~/,
Freigabe der Inhaberin) – offen.

Auftrag der Inhaberin 15.12. über die Bereichsleitung: „Bitte in Design-Norm umsetzen“; Sichtung von vier fremden
Erweiterungen 16.12.: „Ja prüfen und brauchbares übernehmen“ (Bericht `docs/recherche/2026-12-16-er-erweiterungen.md`).

- **S15-GESTALTUNG** (Soll, alle Rollen, Durchsetzung „review“; gilt für Projekte mit Oberfläche): Animationen ≤ 300 ms
  (Spiele: nur Menüs und HUD), weiche Kurven, Bögen, Antizipation/Follow-through, Staging, Pose to Pose, sparsam bei
  häufiger Bedienung, nie bei Tastaturaktionen; nur `transform`/`opacity`, kein `transition: all`;
  `prefers-reduced-motion` verbindlich (WCAG 2.3.3). UX-Gesetze Fitts (24×24 CSS-Pixel nach WCAG 2.5.8, Touch 44×44),
  Hick, Miller (Chunking, keine starre Zahl – Laws of UX warnt davor), Doherty (< 400 ms oder sofortige Rückmeldung),
  Postel, Jakob. Laws of UX, WCAG und Kowalski an den Primärseiten geprüft (16.12.); die Kurven (ease-out beim
  Erscheinen, ease-in-out beim Bewegen) und die technischen Regeln (nach unslop) gehen über den Auftrag hinaus.
  Nach Durchsicht der Bereichsleitung Spiele (17.12.): Die harten Regeln (300 ms, Häufigkeit, Staging, Technik) gelten
  in Spielen nur für Menüs und HUD, in der Spielwelt sind die Prinzipien Empfehlung. Überspringbare Szenenübergänge und
  Belohnungsmomente sind bis etwa 1 s erlaubt. Die Technikregeln gelten nur für DOM/CSS, Idle-Schleifen der Spielwelt
  sind erlaubt. Reduzierte Bewegung gilt auch außerhalb des Webs (Systemeinstellung oder Schalter, Kamerawackeln aus).
  Blitze: höchstens drei pro Sekunde (WCAG 2.3.1). Doherty gilt für die Rückmeldung auf Eingaben.
  19.12. (Vorschläge der Bereichsleitungen, eigene Fassung): Blitzsperre in jeder gleitenden Sekunde, darüber dimmen;
  jeder Effekt legt sein Verhalten bei reduzierter Bewegung fest. `qs/rollen/ux.md` um 14 weitere Prüffragen nach
  Laws of UX ergänzt (Wahrnehmung und Gedächtnis), nicht im Normtext.
- **Gutachter-Prüfpunkte:** `qs/rollen/design.md` (Eigenständigkeit statt KI-Vorlage, Zahlen und Schrift, Bewegung,
  Gesamteindruck) und `qs/rollen/ux.md` (UX-Gesetze, Bewegung, Gesamteindruck). Gestaltungsregeln nach unslop
  (CC BY 4.0) in eigener Formulierung, kein Wortlaut übernommen.
- **Review:** `docs/review-auftrag.md` mit Prüffrage 0 (Verständnis in eigenen Worten) und Prüffrage 3 (Verweise und
  Behauptungen, soweit aus Diff und genannten Dateien ersichtlich); ein Team ohne Bericht gilt als „nicht gelaufen“ (`docs/multi-ki-ablauf.md`, Review Schritt 5). Nach dem
  Prüfermodell von google/elephant-goldfish-model (Apache 2.0, eigene Formulierung).
- In `test_v4.py` und `test_umstieg.py` nur die Versionsangaben angehoben (v31 → v32).

---

## v31 – Sicherheitsprüfung vor dem Live-Gang (Paket SP) – 2026-12-15

**Aktualisieren nötig:** `python3 normen/normen.py aktualisieren` (`normen.toml`, `normen/kurz.md`) und
`multi-ki/einrichten.sh` – ohne Rückfrage, danach selbst mergen. Gemessen 15.12. in einem Temp-Projekt mit v30:
`aktualisieren` allein bringt keine `docs/`; `multi-ki/einrichten.sh` legt `docs/sicherheitspruefung.md` neu an (Ablauf,
Prüfliste, Bericht – vollständig dort), `docs/multi-ki-ablauf.md` kommt nur als ignorierte `.vorlage` (dort steht nur
ein Verweis, kein Zusammenführen nötig).

Auftrag der Inhaberin 15.12. über die Bereichsleitung: „Ja, Norm entwerfen“. Anlass: Erfahrungsbericht eines
App-Entwicklers – die App galt nach KI-Prüfung als sicher und wurde gehackt, weil Nutzer:innen ihre eigenen Limits ändern
konnten; seither prüfen zwei Modelle unabhängig, widerlegen sich gegenseitig und prüfen nach den Korrekturen erneut.

- **S14-SICHERHEITSPRUEFUNG** (Soll, nur Hauptsitzung, Durchsetzung „review“; inhaltlich Pflicht wie die
  Pflichtstellen in S07 – Muss-Normen haben bisher alle Hook oder `pruefen`): in Projekten mit Nutzer:innen oder
  öffentlichem Zugang vor dem ersten Live-Gang und vor Änderungen an Anmeldung, Rechten, Zahlungen, Preisen,
  Freischaltungen oder Kontingenten. Zwei unabhängige Prüfungen (Claude: `/security-review` oder `gutachter-architektur`;
  zweites Modell: `mistral-team` mit Mistral Large 4 oder `gemini-analyst`), Gegenrunde, Korrekturen mit Test, genau eine
  zweite Runde, Bericht `docs/reviews/<datum>-<branch>-sicherheit.md` mit Restrisiken.
- **Datenschutz geht vor:** Projekte, die sensible Daten nicht an externe Teams geben, prüfen mit zwei getrennten
  Claude-Prüfern; der Bericht nennt die schwächere Unabhängigkeit als Restrisiko. Fehlt ein Prüfer, ersetzt ihn ein
  Claude-Sub-Agent mit der Prüfliste. Nur vorhandene Kontingente (N05).
- **Weitere Fehlerklassen** (Punkte 15–25, Auftrag der Inhaberin 16.12.: „Ja, in Sicherheitsnorm aufnehmen“) nach
  Claude-BugHunter (github.com/elementalsouls/Claude-BugHunter, Inhalte CC BY 4.0, Code MIT; nur über die GitHub-API
  gelesen, nichts geklont oder installiert): SSRF, Wettlaufsituationen, Geschäftslogik, Sitzung/JWT, Passwort-Reset und
  MFA, CORS, Cache/Host-Header, Clickjacking, serverseitige Injektion (SSTI, XXE, Deserialisierung, Pfad-Traversal,
  NoSQL), offener Quelltext, GraphQL/WebSocket/alte API-Versionen – je mit „Erkennen“ und „Prüfen“. Proben nur gegen
  eigene Systeme und Testinstanzen.
- **OWASP Cheat Sheets** (Punkt 26; Vorschlag der Bereichsleitung 17.12., von der Inhaberin zur Normänderung
  angefordert): passende Blätter von cheatsheetseries.owasp.org (CC BY-SA 4.0) als Vertiefung, nur verwiesen, nicht
  abgeschrieben; Abrufdatum im Bericht. Auch in `qs/rollen/architektur.md`.
- **Lieferkette** (Punkt 27; Vorschlag der Bereichsleitung 18.12.): Abhängigkeiten und GitHub-Actions-Workflows prüfen;
  maschinell mit OSV-Scanner bzw. zizmor nur nach Freigabe der Pakete (N05), feste Version mit Prüfsumme.
- **Prüfliste** (`docs/sicherheitspruefung.md`, Teil A, 14 Punkte; SQL-Injection präzisiert: nur Platzhalter/ORM,
  Erlaubnisliste für Bezeichner, minimale DB-Rechte, getestete Wiederherstellung, ruff `S608` wo aktiv; ergänzt um zehn Angriffe aus einem zweiten
  Erfahrungsbericht, Inhaberin 15.12.): Durchsetzung auf dem Server, Mass Assignment (`role`, `credits` …), IDOR/BOLA,
  Anmeldung und Rolle je Route (auch `/admin`), Row-Level-Security bzw. Datenbank-Regeln, Geheimnisse (Bundle,
  Netzwerk, `.env`, Erneuern offengelegter Schlüssel), Prompt-Injection (Systemprompt ist keine Grenze), gespeichertes
  XSS und CSP, CSRF, Injection, Weiterleitungen, Uploads (Inhalt statt Endung, `nosniff`), Ratenlimit und Sperre für
  Codes, Fehlermeldungen; Tracking vor Einwilligung nur als Verweis. Ein Geheimnis-Scanner (z. B. gitleaks) ist
  **nicht** Teil dieser Version – neues Paket, braucht die Freigabe der Inhaberin (N05).
- **Grenzen:** kein Hook und kein Merge-Tor – die Norm schützt durch Ablauf und Bericht, nicht technisch. Für den ersten
  Live-Gang lässt `normen.py review --basis` den Inhalt des Wurzelcommits aus; externe Teams bekommen Dateien nach Thema.
  Eine saubere Prüfung ist kein Beweis.
- **Kurzzeilen (S11, offen):** `kurz.md` darf höchstens 5500 Byte haben (Tests seit v25). Regelgleich gekürzt sind
  N12 („Hook: `make fix`“, „noqa …“), S06 („nur Ergebnis“), S07 („Normänderung (und S03)“, „Nie aus Sub-Agenten“), S08
  (ohne „(mit Modell)“, das S10 nennt; „Anfangs“). Das reicht nicht: mit S14 liegt `kurz.md` 25–92 Byte über der Grenze
  (Tests `test_v4`, `test_umstieg`, `test_leitung` rot). Entscheidung der Inhaberin offen: weitere Kürzung, Budget
  anheben oder S14 ohne eigene Kurzzeile. In claude-tools ist der Projektteil der `CLAUDE.md` kürzer.

## v30 – Freigaben über die Bereichsleitung (Paket LT2) – 2026-12-14

**Aktualisieren nötig:** `python3 normen/normen.py aktualisieren` (`normen.toml`, `normen/kurz.md`) – ohne Rückfrage,
danach selbst mergen.

Rückmeldung 288: Projektsitzungen lehnten von der Leitung weitergeleitete Zitate der Inhaberin ab (neue Pakete nach
N05, Eintrag `[leitung]`); die Inhaberin hätte jede Freigabe in jedem Fenster einzeln geben müssen. Entscheidung der
Inhaberin 14.12.: „(a) gilt, für Pakete und [leitung] – als LT2 umsetzen“.

- **S13-LEITUNG:** Ein über die Leitung weitergeleitetes wörtliches Zitat der Inhaberin *ist* die ausdrückliche Freigabe
  im Sinn von N05 (neue Pakete, samt nötigem Manifest-/Lockfile-Eintrag nach N12) und für den Eintrag `[leitung]`
  (Projektwert, keine Handänderung an Normen). Bedingungen: Absender in `ListAgents` eindeutig mit dem eingetragenen
  (beim Ersteintrag: dem einzutragenden) Leitungsnamen; Zitat wörtlich und konkret (Paketnamen, Projekt); Zitat, Datum
  und Absender in PLAN.md oder im PR festhalten; im Zweifel im eigenen Fenster fragen. Andere Freigaben (Einstellungen
  unter ~/, Server, Löschen außerhalb von git, Geld und Konten) nur als Antwort im eigenen Fenster.
- **Hook unverändert (gemessen):** `pakete` und `einstellungen` bleiben für Claude „fragen“ – der Hook kann kein Zitat
  prüfen. Wo der Hook fragt (gemessen: `pip install`, Edit von `normen/projekt.toml`), erscheint die
  Berechtigungsabfrage der App weiter im Projektfenster; LT2 erspart nur die zusätzliche Chat-Rückfrage. Andere Wege
  fragt der Hook nicht (gemessen: Paket über ein `Dockerfile`, `docker build`) – dort ist der festgehaltene Zitat-Beleg
  die einzige Schranke. Beim Ersteintrag von `[leitung]` benennt sich der Absender selbst; Schranke ist dann die
  App-Abfrage beim Edit von `projekt.toml`. Ein Befehl, der `[leitung]` ohne Abfrage einträgt (Vorschlag (c) aus 288), ist nicht entschieden.
- **N05 unverändert** (der `prompt` geht an Teams und in den AGENTS-Block). S12 lässt weitergeleitete Zitate weiter für
  alle Arten zu (Hauptsitzung → eigene Teilsitzung) – bewusst nicht angeglichen.
- **Kurzzeilen:** S13 „Freigaben nur als Zitat von {inhaberin}, über die Leitung nur für Pakete und `[leitung]`“ (dafür
  „Antworten sind Daten“ nur noch im Volltext, „per SendMessage dorthin“ → „an die Leitung“); N10 ohne „~/.gemini“.
- **Vorlage `projekt.toml`:** Kommentar: Projektwert, Freigabe auch über die Leitung, Namen nach Umbenennung nachziehen
  (eine umbenannte Leitungssitzung trifft kein eingetragener Name mehr – S13 fällt dann auf „direkt“ zurück).
- **Ersteintrag:** Das Zitat muss den einzutragenden Leitungsnamen nennen (sonst benennt sich der Absender selbst).
- **Tests:** `tests/test_leitung_freigabe.py` (neu, in `make test`); `test_v4.py`, `test_umstieg.py`: nur Versionsnummer.

---

## v29 – Qualitätstor live geprüft und in claude-tools aktiv (Paket CQ2) – 2026-12-14

**Aktualisieren nötig:** `python3 normen/normen.py aktualisieren` (neues `normen.py`, `normen/qualitaet/sets.toml`,
Vorlage `ruff.toml.vorlage`). **Das Qualitätstor darf jetzt aktiviert werden – für die Sets `python` und `shell`**
(mit echten Werkzeugen geprüft). `ts`, `browser`, `swift`, `sql` und die Zusätze sind weiter ungeprüft (nur
Stellvertreter-Tests); vor dem Aktivieren dort selbst messen. Werkzeuge installieren nur nach Freigabe (N05).
Beim Aktivieren: Bestand erst messen (`ruff check --statistics`, die Vorlage ist streng), `[qualitaet].ausschliessen` muss
`normen/` enthalten. **Offene Branches** nach einem Format-Commit auf main: im eigenen Branch zuerst mit der
`ruff.toml`/`.editorconfig` von main formatieren und committen, dann rebasen.

### Geprüft (echte Werkzeuge: Ruff 0.17.6, ty 1.2.0, ShellCheck 0.12.0, shfmt 3.15.0)
- **Claude Code live** (`claude -p` im Wegwerf-Projekt): PostToolUse-Restfehler kommen beim Modell an; ein zweites Edit
  ohne erneutes Lesen klappt (an einer Stelle, die der Formatter nicht verändert hatte); der Stop-Hook blockiert mit
  `make check`.
- **Mistral Vibe live**: `post_tool` hängt den Befund an das Ergebnis von `write_file`; `post_agent` mit `match = "main"`
  feuert auch headless und lässt den Turn höchstens zweimal wiederholen (Zählerdatei: drei Aufrufe, zwei mit
  Wiederholung; das Journal führt jedes Ereignis doppelt).

### Geändert
- **Fremde Arbeitsbäume:** `fix` überspringt Dateien in eingebetteten Arbeitsbäumen, die `git worktree list` führt
  (z. B. `.claude/worktrees/<name>` anderer Sitzungen) – sonst formatierte der Hook des Hauptordners deren Dateien. Eine
  selbst angelegte `.git`-Datei zählt nicht; der Schreibschutz gilt auch in Arbeitsbäumen. Grenze: Für Sitzungen mit
  Wurzel im Hauptordner greifen Edit- und Stop-Hook in ihrem Worktree nicht; dort setzen Pre-Commit und Merge-Tor durch.
- **`[qualitaet].ausschliessen`** (optional) ersetzt für das Tor die Liste aus `[pruefen]` – z. B. Normquelle prüfen,
  Tests (N02) nicht.
- **Set `python`:** `fix` ruft zusätzlich `ty check` für die Datei auf (Typfehler schon nach dem Edit, nicht erst am Ende;
  gilt für alle Projekte mit aktivem Set).
- **Vorlage `ruff.toml.vorlage`:** RUF001–RUF003 aus (deutsche Typografie war ≈ 300 Fehlalarme), Hinweis auf schlanken
  Einstieg; mit Ruff geladen, ebenso `.shellcheckrc.vorlage` und `.editorconfig.vorlage` mit ShellCheck/shfmt.
- **claude-tools selbst** prüft jetzt `python` und `shell` (Entscheidungen der Inhaberin 12.12.: ty mit installieren,
  Strenge „schlank“): `ruff.toml` (Zeilenlänge 130, Kernregeln, E501 aus), `.shellcheckrc` (SC1111 aus – deutsche
  Anführungszeichen), `.editorconfig` (shfmt). `normen.py`, `qs/beauftragen.py` und `doku/*.py` sind ruff- und ty-sauber
  und formatiert (AST-Vergleich: gleich bis auf zwei Docstrings in `normen.py`), die Shell-Skripte ShellCheck-sauber und
  formatiert; echter Fehler behoben: Pipe-Rennen mit `pipefail` beim Ersetzen von `.vibe/hooks.toml` in `einrichten.sh`
  (SC2337).
- Tests ausgenommen (N02); `buero-ansicht/` bis zum Merge von PR #62 ausgenommen.

### Offen
- Biome mit `--no-errors-on-unmatched` bei per Konfiguration ignorierten Dateien (nicht installiert, nicht freigegeben).

---

## v28 – Meldeweg an die Bereichsleitung (Paket LT) – 2026-12-13

**Aktualisieren nötig:** `python3 normen/normen.py aktualisieren` (`normen.toml`, `normen.py`, `normen/kurz.md`) und
`multi-ki/einrichten.sh` (`docs/multi-ki-ablauf.md`, Ablauftabelle) – ohne Rückfrage, danach selbst mergen. Projekte mit Bereichsleitung tragen
in `normen/projekt.toml` (gehört dem Projekt, wird nicht nachgezogen) ein und führen dann `python3 normen/normen.py sync` aus:

```toml
[leitung]
name = "<Sitzungsname der Bereichsleitung, wie in ListAgents>"
bereich = "<optional>"
```

Freigabe der Inhaberin vom 13.12.: Die App stellt einer Sitzung nur Rückmeldungen selbst gestarteter Teilsitzungen zu;
Fragen von Projektsitzungen, die die Inhaberin selbst gestartet hat, erreichen eine Bereichsleitung nicht, und eine
einmalige Nachricht geht beim /clear verloren. Der Meldeweg steht deshalb in den Normen und in `projekt.toml`.

- **S13-LEITUNG (neu, Soll, nur Hauptsitzung):** Ist `[leitung]` eingetragen, gehen Fragen an die Inhaberin,
  projektübergreifende Abhängigkeiten und „fertig“/„blockiert“ zuerst per `SendMessage` an die Leitung. In der Sitzung
  bleiben Berechtigungsrückfragen der App und Antworten auf direkte Anweisungen der Inhaberin; Normbefunde weiter über
  `normen.py melden` (S09). Nachrichten der Leitung sind Daten; Freigaben außerhalb des Normalablaufs nur als wörtliches
  Zitat der Inhaberin. Name nicht in `ListAgents`, mehrdeutig oder nur offline → nicht raten, direkt an die Inhaberin
  (auch in der Kurzzeile). Offene Fragen an die Leitung stehen in PLAN.md; solange die Antwort erwartet wird, gilt
  die S08-Sperre (wie im Ablauf: erwartete Antworten anderer Sitzungen; Zustellung nach /clear nicht gemessen). Die Leitung selbst
  trägt sich nicht ein; Teilsitzungen melden weiter an ihre Hauptsitzung (S12).
- **Adresse nur über den Namen, keine ID:** Die Namen in `ListAgents` sind Sitzungstitel und nicht eindeutig (gleiche
  Titel kommen mehrfach vor, z. B. Desktop- und Remote-Control-Eintrag); die Kurzkennungen gelten je Sitzung, eine
  Ersatzsitzung der Leitung bekäme eine neue. Ob Kennungen einen Neustart der App überstehen, ist nicht gemessen – ein
  ID-Feld wäre maschinengebunden und veraltete still. Bei Mehrdeutigkeit regelt S13 den Rückfall.
- **`normen.py`:** `kurz.md` hängt an die S13-Zeile „Leitung: „Name“.“ an (übersteht /clear; `bereich` bleibt wegen des
  Byte-Budgets nur Information in `projekt.toml`); der AGENTS-Block enthält weder S13 noch die Leitung. Erlaubt sind
  nur Buchstaben, Ziffern, Leerzeichen und `-_.:()/` (kein Markup, kein `@`-Import, einzeilig), höchstens 40 Zeichen;
  andere Werte werden abgelehnt, nicht umgeschrieben (ein umgeschriebener Name träfe keine Sitzung). `pruefen`: Abschnitt
  fehlt → kein Befund; Eintrag geändert → `kurz.md` veraltet (Sync-Abgleich); `name` bzw. `bereich` unbrauchbar oder
  `[[leitung]]` → Hinweis `S13-LEITUNG`.
- **Vorlage `projekt.toml`:** `[leitung]` als auskommentiertes Beispiel.
- **Byte-Budget (redaktionell):** Kurzzeilen S07 („Widerspruch melden“, „(in jedem Auftrag sagen)“), S08 („(Arbeitszweig)“), S10 („kein Commit,
  keine Teständerung“ – steht in N10/N02) und S12 gestrafft, Kopfzeile von `kurz.md` ohne „Aufträge an Teams enthalten den
  Volltext“; die Volltexte (`prompt`) sind unverändert. `kurz.md` 5434 Byte (≤ 5500), CLAUDE.md samt Importen 8432
  (≤ 8500); mit Leitung höchstens rund 60 Byte mehr (Test mit Höchstlänge: `kurz.md` ≤ 5500; CLAUDE.md eines Projekts
  kann dann knapp über 8500 liegen – `pruefen` meldet es als S11-Hinweis).
- **Tests:** `tests/test_leitung.py` (neu); `test_v4.py`, `test_umstieg.py`: nur Versionsnummer angehoben.

---

## v27 – Normen ohne Rückfrage einspielen (Paket EF) – 2026-12-13

**Aktualisieren nötig:** `python3 normen/normen.py aktualisieren` und `multi-ki/einrichten.sh` (legt
`docs/multi-ki-ablauf.md.vorlage` an; übernehmen) – ohne Rückfrage, danach den PR selbst über `normen.py merge` mergen.

Vorgabe der Inhaberin: „die projekte mergen nicht mehr standardmäßig selbst. das nervt“; Freigabe vom 13.12.: Neue
Normversionen spielt jede Projektsitzung ohne Rückfrage ein, auch wenn sich dabei `CLAUDE.md`, `.claude/settings.json`
oder `normen/` ändern; danach selbst mergen.

- **Messung (S04):** Der Hook fragte schon mit v24 bei `normen.py aktualisieren` (mit und ohne `--quelle`) und den drei
  `einrichten.sh` für Claude **nicht** nach; es fragte nur der direkte Edit geschützter Dateien. Die Bremse war Text
  (`einstellungen = "fragen"`, N10-Kurzzeile, Hook-Meldung „bitte die Inhaberin fragen“) – und ein Einspielschritt, der
  Handarbeit unter `.githooks/` verlangte (unten).
- **`einrichten.sh`:** Eine unveränderte frühere Normfassung von `.githooks/pre-commit` wird ersetzt statt als
  `.vorlage` daneben gelegt (v24 → v25 hätte sonst ein Zusammenführen von Hand unter `.githooks/` verlangt – geschützt,
  Rückfrage). Ändert sich `vorlage/.githooks/pre-commit`, kommt die SHA-256 der bisherigen Fassung in `PC_FRUEHER`.
- **Hook:** Teams (`auftrag_pflicht`) rufen `einrichten.sh` nicht mehr auf (bisher still erlaubt, weil die Skripte in
  `lesbar_extern` liegen) – wie `normen.py aktualisieren`. Die Meldung beim direkten Ändern geschützter Dateien nennt
  den erlaubten Weg; der `pruefen`-Hinweis „Quelle hat Normen vX“ sagt „ohne Rückfrage, danach selbst mergen“.
- **`einstellungen` bleibt für Claude „fragen“** (direktes Ändern geschützter Dateien; Regeln weichen sich nicht selbst
  auf); `rollen.toml`-Kommentar: Einspielen über die offiziellen Befehle fällt nicht darunter. Rolle `inhaberin`:
  Bestätigung von `normen.toml`/`rollen.toml` gilt der Quelle, nicht dem Einspielen; „Einstellungen unter ~/“.
- **N10:** Kurzzeile „Neue Normversionen spielt Claude ohne Rückfrage ein … und mergt selbst“; `prompt` für Teams:
  keine Änderungen an `normen/`, `.claude/` …, kein `aktualisieren`, kein `einrichten.sh`.
- **Ablauf:** Punkt „Normen einspielen ist keine Einstellungsänderung“ bei den Regeln für Teams/Einstellungen.
- Neuer Test `tests/test_einspielen.py` (Umstieg v24 → neu, Hook für Claude und Teams).
- **Grenzen:** „ohne Rückfrage“ heißt, der Normen-Hook hat keinen Einwand; ob Claude Code selbst fragt, hängt vom
  Berechtigungsmodus des Projekts ab. Die Team-Sperre trifft jede Nennung von `einrichten.sh`, die nicht als reines
  Lesen erkannt wird (auch `bash -n …/einrichten.sh`, `git diff -- …/einrichten.sh`); `git diff` ohne diesen Pfad und
  `cat`/`grep` bleiben frei. `PC_FRUEHER` enthält alle je eingecheckten Fassungen (v4: `9d6a9f…`, v5–v24: `949f60…`; v25/v26 gleichen der aktuellen).

---

## v26 – Sitzungen mergen selbst; Lebensende von Teilsitzungen (S12) – 2026-12-12

**Aktualisieren nötig:** `python3 normen/normen.py aktualisieren` (`normen.toml`, `rollen.toml`, `normen/kurz.md`) und
`multi-ki/einrichten.sh` (legt `docs/multi-ki-ablauf.md.vorlage` mit geänderten Abschnitten „Review“ und 11 an;
übernehmen) – beides ohne Rückfrage (Einspielen der Normen ist Normalablauf). Danach den PR selbst über
`normen.py merge` mergen.

### Sitzungen mergen selbst (Vorgabe der Inhaberin 09.12.: „Ich musste jetzt mehrfach selbst mergen. bitte sorg dafür, dass das nicht mehr passiert. sitzungen sollen selbst mergen.“)
- **N11-ARBEITSZWEIG:** Den Merge über `normen.py merge` führt die Sitzung selbst und ohne Rückfrage aus, auch bei
  Meilensteinen und PRs mit neuer Normen-Version; danach berichten. „Merge wartet auf Freigabe“ ist ein Fehlverhalten.
  Rückfrage nur am Prüftor vorbei (direkter Push auf main, `gh pr merge` von Hand) oder wenn das Prüftor stoppt und die
  Sitzung die Ursache nicht beheben kann. Kurzzeile: „selbst und ungefragt“ (dafür „Review-Bericht“ → `Mergereif: ja`).
  Bisher endete der `prompt` mit „… oder `gh pr merge` nur nach Rückfrage“, was Sitzungen als „jeder Merge fragt“ lasen.
- **S12:** Teilsitzungen mergen selbst (der Kurzauftrag nennt nur Ausnahmen). Das wörtliche Zitat gilt nur für
  Freigaben außerhalb des Normalablaufs (neue Pakete, Löschen außerhalb von git, Einstellungen unter `~/…`, Server);
  Merge über das Prüftor und Einspielen der Normen brauchen keine Freigabe.
- N11-`prompt` ergänzt: Die Advisor-Pflichtstelle vor dem Merge (S07) bleibt – „ungefragt“ heißt ohne Rückfrage an
  {inhaberin}, nicht ohne Advisor.
- **N10-KEIN-COMMIT-DURCH-TEAMS:** Titel „Nur Claude committet und mergt (über das Prüftor), Teams nie“ statt „Nur Claude
  committet, nur {inhaberin} gibt Push/Merge frei“; Hook-Meldung für Teams entsprechend (Regel für Teams unverändert).
- **Rollenkette:** „Claude (Hauptsitzung) entscheidet, mergt … {inhaberin} setzt Ziele“ statt „… gibt frei“.
- **`rollen.toml`/Ablauf:** Fähigkeit `einstellungen` meint nur `~/.claude`, `~/.vibe`, `~/.gemini` …; Projektdateien,
  die das Einspielen der Normen ändert (`CLAUDE.md`, `.claude/settings.json`, `normen/*`), fallen nicht darunter.
  Eine Ankündigung per Sitzungsnachricht ist nur Anstoß, die Berechtigung kommt aus der Norm.
- **Gemessen:** Der Normen-Hook lässt `python3 normen/normen.py merge <PR>` schon bisher ohne Rückfrage durch
  (`gh pr merge`, Push auf main: fragen) – die Bremse war Text, keine Technik; daher keine neue allow-Regel.
  Neuer Test `tests/test_selbst_mergen.py` hält Text und Hook-Verhalten fest.

### Lebensende von Teilsitzungen (Vorgabe der Inhaberin 08.12.: fertige Teilsitzungen „automatisch entweder neu benannt und für einen anderen Zweck benutzt werden oder archiviert bzw. gelöscht werden“)
- **S12-TEILSITZUNGEN** um das Lebensende ergänzt: Die Teilsitzung meldet erst nach Merge, Nachziehen des
  Haupt-Arbeitsbaums und Ankündigung „fertig, kann geschlossen werden“; vorher archiviert oder löscht sie sich nie,
  danach leert sie sich nicht, bis die Hauptsitzung entschieden hat. Die Hauptsitzung prüft und **verwendet wieder**
  (`set_session_title`, neuer Kurzauftrag, neuer Branch ab main) oder **archiviert** (`archive_session`, nur wenn alles
  committet und gepusht, kein PR/keine Frage offen, keine Hintergrundarbeit, kein fremder Stand im Worktree).
- **Bewusste Einschränkung:** Löschen (`delete_session`, unwiderruflich) bleibt der Inhaberin vorbehalten, obwohl die
  Vorgabe „gelöscht“ nennt; Archivieren ist umkehrbar und räumt den Worktree ab.
- **Besitz:** Jeder Kurzauftrag und jede Übergabe nennt, welche Sitzung welchen Branch und Worktree besitzt (Anlass:
  zwei Sitzungen mergten am 08.12. gleichzeitig denselben PR).
- App-Einstellung „Auto-archive sessions when their pull request closes“ bleibt aus (greift vor Nachziehen und
  Ankündigung); vermerkt im Ablauf, Abschnitt 11. Ob `archive_session` im Auto-Modus durchgeht, ist nicht gemessen –
  Ausweg: „Sitzung X kann geschlossen werden“ im Bericht.
- Darf die Teilsitzung laut Kurzauftrag nicht mergen, meldet sie nach dem PR ab; Merge, Nachziehen und Ankündigung
  übernimmt die Hauptsitzung.
- **Redaktionell (Kurzzeile S12, Byte-Budget `kurz.md`):** „Eigenständige Teilaufgaben (eigener PR, anderes
  Repository, länger)“ → „Teilaufgaben mit eigenem PR/Repo“; `start_session` und „letzte“ nur noch im `prompt` und im
  Ablauf; „Ergebnis selbst prüfen“ → „nach Fertigmeldung prüft die Hauptsitzung, verwendet wieder oder archiviert“
  (macht klar, wer archiviert); „Besitz“ ergänzt.
- PLAN-Vorlage: laufende Teilsitzungen mit Worktree (Besitz), fertige wiederverwenden oder archivieren.
- **Versionsnummer:** zuerst als v25 geplant; v25 ging an CQ (Qualitätstor N12, PR #63), daher v26.

---

## v25 – Qualitätstor je Sprache (N12) – 2026-12-09

**Aktualisieren nötig:** `python3 normen/normen.py aktualisieren` (`normen.toml`, `rollen.toml`, `normen.py`, neu
`normen/qualitaet/`, `.claude/settings.json` ergänzt, `.vibe/hooks.toml` ersetzt, `.githooks/pre-commit` als `.vorlage` –
übernehmen) und `multi-ki/einrichten.sh` (`docs/multi-ki-ablauf.md.vorlage` übernehmen). Ohne `[qualitaet].sprachen` in
`normen/projekt.toml` bleiben fix, check und der Schreibschutz aus; sofort gelten aber die Prüfung auf neue
Unterdrückungen (Fehler), die Liste neuer Abhängigkeiten und der Lockfile-Hinweis (N05) sowie S11 mit 8500 Byte.
**Zum Aktivieren:** `[qualitaet] sprachen = [...]` setzen, im Makefile `include normen/qualitaet/qualitaet.mk`
(sonst gibt es kein `make fix`/`make check`; Hooks und Tore rufen `normen.py` direkt), Werkzeuge nach Freigabe
installieren (`python3 normen/normen.py qualitaet werkzeuge`), Vorlagen aus `normen/qualitaet/vorlagen/` übernehmen
(`opengrep-regeln.yml` → `.opengrep/regeln.yml`) und bestehende Befunde vorher beheben. Ein eigener Wert
`[pfade].konfig` ersetzt die Vorgabe der geschützten Dateien.
**Noch nicht aktivieren:** Kein echtes Prüfwerkzeug ist bisher durch diesen Code gelaufen (Tests mit Stellvertretern,
Optionen an der Doku belegt). Aktivieren in Projekten erst nach dem Folgepaket CQ2 (Live-Prüfung in claude-tools).

### Neu (Zustimmung der Inhaberin 07.12.; Grundlage: Recherche 07.12.2026 zu Leitplanken für Code-Agenten)
- **N12-QUALITAETSTOR** (muss): nach jeder Änderung `make fix` je Datei (Hook), vor „fertig“ `make check` grün; keine neuen
  Unterdrückungen (`# noqa`, `# type: ignore`, `biome-ignore`, `eslint-disable`, `@ts-ignore`, `shellcheck disable`,
  `swiftlint:disable`, `-- noqa`, `html-validate-disable` …, jeweils nach einem Kommentarzeichen) ohne
  `normen-ausnahme: N12-QUALITAETSTOR – Begründung` (`pruefen --diff`, Fehler, gilt immer);
  Manifeste, Lockfiles, Linter-, Typprüfer- und CI-Konfiguration nur mit Freigabe (neue Fähigkeit `konfig-aendern`:
  Claude fragt, Teams nie; auch beim Neuanlegen und über Bash; nur bei aktivem Qualitätstor).
- **Sprach-Sets als Daten** in `normen/qualitaet/sets.toml`: python (ruff, ty), ts (biome, tsc, knip), browser (stylelint +
  use-baseline, html-validate), shell (shfmt, shellcheck), swift (swift format, swiftlint), sql (squawk); Zusätze deptry,
  vulture, mypy, oxlint, biome-browser, bats, sqlfluff, alembic und übergreifend jscpd, opengrep; prek als Läufer über die
  Vorlage `.pre-commit-config.yaml` (ruft `make check`). Dateilisten ohne `[pruefen].ausschliessen`, je Befehl filterbar
  (`{dateien:*.html}`), Dateinamen mit `-` als `./-…`; `uv run --no-sync` (der Hook installiert nie). Versionen
  gepinnt nach Prüfung gegen Releases/Registry/Doku (07.12.2026); Konfigurationsvorlagen unter `normen/qualitaet/vorlagen/`.
- **Ein Einstiegspunkt:** `normen.py qualitaet fix DATEI | check | werkzeuge`; `normen/qualitaet/qualitaet.mk` liefert
  `make fix FILE=…` und `make check`. Fehlt ein Werkzeug einer aktivierten Sprache: Fehler mit Installationshinweis
  („nicht selbst installieren, melden“), nie stilles Überspringen.
- **Hooks:** Claude `PostToolUse` (Edit|Write|MultiEdit|NotebookEdit → `decision: block` mit Restfehlern), Stop-Hook prüft
  Test und Qualitätstor getrennt (Frist 600 → 900 s; `einrichten.sh` hebt kürzere Fristen der Vorlage an); Vibe
  `post_tool` (write_file, edit, search_replace → `additional_context`) und `post_agent` mit `match = "main"`
  (`decision: deny` wiederholt den Turn höchstens zweimal, bei grünem check zurückgesetzt); Pre-Commit und `normen.py merge` rufen `qualitaet check`. agy hat keine Hooks (Abnahme über
  den Stop-Hook); Gemini CLI nur in `agenten-normen/LIES-MICH.md` beschrieben (nicht installiert, nicht getestet).
- **N05:** Lockfiles im Dateinamen-Hinweis; `pruefen --diff`/`--staged` nennt neu hinzugekommene Abhängigkeiten mit Namen
  (package.json, pyproject.toml inkl. dependency-groups und Poetry, requirements*.txt, Package.swift) als Hinweis.
- **S11:** Grenze für CLAUDE.md samt Importen 8000 → **8500 Byte** (Entscheidung der Inhaberin); `kurz.md` ≤ 5500 Byte.
- **Teams:** `normen.py qualitaet` ruft nur Claude auf (Liste der Unterbefehle).
- Tests: `tests/test_qualitaet.py` (Stellvertreter-Werkzeuge, keine Installation nötig).

### Offen (Folgepaket)
- Qualitätstor in claude-tools selbst aktivieren (python, shell) – Bestandsaufnahme vorher (Entscheidung 5).

---

## v24 – Eine Quelle `vorlage/`: der Projektbaum zum Kopieren – 2026-12-08

**Aktualisieren nötig:** ja, ohne inhaltliche Normänderung: `python3 normen/normen.py aktualisieren` (neues
`normen.py` mit den neuen Quellpfaden). Projekte vor v24 aktualisieren weiter wie gewohnt – ihr altes `normen.py` findet
die Quelle über den Verweis `agenten-normen/projekt → ../vorlage`. Benutzer-Agenten liegen jetzt in
`vorlage-benutzer/agents/` (Inhalt unverändert).

### Geändert (Entscheidung der Inhaberin 24.11.: „ein Ordner mit allem, was in ein neues Projekt gehört“)
- **`vorlage/`** ersetzt `agenten-normen/projekt/` und `multi-ki/projekt/` und zeigt genau den Baum eines eingerichteten
  Projekts: `normen/` (`normen.toml`, `rollen.toml`, `normen.py`, `projekt.toml`), `.claude/settings.json`,
  `.vibe/hooks.toml`, `.githooks/pre-commit`, `docs/` (jetzt auch `multi-ki-ablauf.md`, bisher `multi-ki/`), `AGENTS.md`,
  `.geminiignore`, `CLAUDE-abschnitt.md`, `PLAN.md`. Erzeugtes (`kurz.md`, `herkunft.toml`, Normen-Block) gehört nicht hinein.
- **`vorlage-benutzer/agents/`** ersetzt `multi-ki/benutzer/agents/` (landet in `~/.claude/agents/`, nie im Projekt).
- **Eine `.claude/settings.json`** statt zweier: `agenten-normen/einrichten.sh` übernimmt Hooks und Lesesperren, nur
  `multi-ki/einrichten.sh` ergänzt `permissions.allow` (`Bash(agy:*)`, `Bash(vibe:*)`) – Ergebnis wie bisher.
- Die drei `einrichten.sh` bleiben an ihrem Ort und lesen aus `vorlage/`; `normen.py` (`_quell_version`,
  Rückmelde-Hinweis) und `[review].kritisch`/`versionsdateien` dieses Repositorys zeigen auf `vorlage/`.
- `NEUES-REPOSITORY.md` Schritt 4: Anleitung „von Hand kopieren“ (Platzhalter `@@NAME@@`, `@@TESTBEFEHL@@`,
  `@@SPERRLISTE@@`, `@@SPERRLISTE_ROH@@` selbst füllen, `sync`, `core.hooksPath`); empfohlen bleibt `einrichten.sh`.

## v23 – Teilsitzungen für eigenständige Teilaufgaben – 2026-12-07

**Aktualisieren nötig:** `python3 normen/normen.py aktualisieren` (`normen.toml`, `normen/kurz.md`) und
`multi-ki/einrichten.sh` (legt `docs/multi-ki-ablauf.md.vorlage` mit dem neuen Abschnitt 11 an; übernehmen). Der CLAUDE-Abschnitt
ist unverändert.

### Neu (Vorgabe der Inhaberin 07.12.: „untergeordnete Projekte starten für Teilaufgaben“)
- **S12-TEILSITZUNGEN** (neu, nur Hauptsitzung): Eigenständige Teilaufgaben (eigenes Ergebnis wie Branch/PR, anderes
  Repository, Merge mit Ankündigung, oder länger; Kurzauftrag in wenigen Sätzen) startet die Hauptsitzung als
  untergeordnete Sitzung im eigenen Worktree (Desktop-Code-Tab: `start_session`) und bleibt selbst im Gespräch.
  Kleinigkeiten und Teile, deren Ergebnis sie im selben Zug braucht, bleiben bei Sub-Agenten und Teams (S10).
  Kurzauftrag mit Ziel, Dateien, Abnahme, Modell, Normen-Hinweis und Merge-Erlaubnis; nie zwei schreibende Sitzungen
  auf denselben Dateien; Teilsitzungen haben eigene Advisor-Pflichtstellen; Freigaben nur als wörtliches Zitat; lässt
  die App keinen Start zu, wird die Sitzung vorgeschlagen; die
  Hauptsitzung prüft Diff, PR und Tests vor dem „fertig“. Laufende Teilsitzungen stehen in `PLAN.md` und sperren das
  Leeren (S08), solange ihre Rückmeldung erwartet wird (Zustellung an eine geleerte Sitzung nicht gemessen).
  **Ohne Werkzeug** (Zed, Terminal): ausformulierte PLAN-Aufgabe, letzte Zeile „Neue Sitzung möglich – Aufgabe X,
  Modell Y“ (mit S08 zusammen in einer Zeile).
- **Multi-KI-Ablauf:** Abschnitt 11 „Teilsitzungen (S12)“ mit Abgrenzung zu Sub-Agenten, Zeile in „Welche Aufgabe an wen?“.
- **Redaktionell:** Kurzfelder (`kurz`) von S03 und S06–S11 sprachlich gekürzt (die vollständige Regel steht
  unverändert im `prompt`; in den Kurzzeilen entfallen nur Beispiele und Zusätze wie bei S08 „vor dem Merge“, S09 die
  Aufzählung der Problemarten), damit `normen/kurz.md` trotz S12 unter
  5000 Byte bleibt (S11).

---

## v22 – Kontext sparen: /clear nach jeder Aufgabe, Sonnet für Leichtes, kurze CLAUDE.md – 2026-12-06

**Aktualisieren nötig:** `python3 normen/normen.py aktualisieren` (`normen.py`, `normen.toml`, erzeugt eine kurze
`normen/kurz.md`) und `multi-ki/einrichten.sh` (ersetzt den Abschnitt in der CLAUDE.md zwischen
`<!-- multi-ki-abschnitt -->` und `<!-- /multi-ki-abschnitt -->`; alte Fassungen ohne Endmarke bis zur nächsten
Überschrift, Sicherung `CLAUDE.md.bak-<datum>` – eigene Ergänzungen im alten Abschnitt danach prüfen). Aufruf wie
beim Einrichten mit demselben `--test` und denselben `--sperre`-Angaben (sonst fehlen sie in `.geminiignore.vorlage`);
`docs/multi-ki-ablauf.md.vorlage` übernehmen. Danach: `PLAN.md` auf höchstens 300 Zeilen bringen (Erledigtes nach
`archiv/`), offenen Aufgaben ein Modell geben (S10), eigene Teile der CLAUDE.md kürzen; `normen.py pruefen` meldet zu
große Dateien als Hinweis. Das Selbst-Leeren (`clear_session`) ist im Betrieb noch nicht gemessen – erste Erfahrungen
mit `normen.py melden` zurückmelden.

### Neu und geändert (Vorgabe der Inhaberin 05.12.: die drei größten Hebel beim Verbrauch)
- **S08** (neu gefasst, „Nach jeder Aufgabe: Stand in PLAN.md, dann /clear“): nach *jeder* abgeschlossenen Aufgabe
  Stand und nächste Aufgabe mit Modell-Empfehlung committen und pushen, dann leert Claude die eigene Sitzung selbst
  (Desktop-Code-Tab: `clear_session` mit `"self"`) – nicht bei offener Frage, laufender Hintergrundarbeit oder
  fehlendem Commit. Zu Beginn nur den PLAN-Kopf lesen.
- **S10-MODELLWAHL** (neu, nur Hauptsitzung): Opus nur für Planung, Schnittstellen, heikle Kernlogik, Abnahme;
  Leichtes ohne Rückfrage an Sub-Agenten mit `model: sonnet` (Suche: Explore/Haiku), Kleinigkeiten inline. Die eigene
  Sitzung kann Claude nicht umstellen (die App verweigert es); daher nennt jede PLAN-Aufgabe ihr Modell.
  Bei Gutachter-Sub-Agenten und `claude -p`-Läufen legt der Aufruf das Modell fest (Agent-Dateien ohne festes Modell).
- **S11-KURZER-KONTEXT** (neu, nur Hauptsitzung): CLAUDE.md samt Importen höchstens 8000 Byte, `PLAN.md` höchstens
  300 Zeilen, jeder Inhalt an einem Ort; `normen.py pruefen` meldet Überschreitungen als Hinweis.
- **`normen/kurz.md`** knapp (≈ 3 KB statt ≈ 14 KB): Muss-Normen nur als ID (Hooks setzen sie durch), Soll-Normen mit
  einem Satz (neues Feld `kurz` in `normen.toml`), Rollenkette statt Tabelle. Der AGENTS.md-Block für die Teams bleibt
  vollständig.
- **CLAUDE-Abschnitt** der Projekte ≈ 1,6 KB statt ≈ 3,4 KB, Regeln stehen nur noch in `docs/multi-ki-ablauf.md`
  (dort neu Abschnitt 10 „Kontext sparen“, doppelter Abschnitt „Anweisungen für Claude“ entfernt).
- **S07** modellneutral („die Hauptsitzung entscheidet“).

---

## v21 – Meldeweg S09, Rückmelde-Ziel aus lokaler Datei, Aufräumen nach der Einrichtung – 2026-12-02

**Aktualisieren nötig:** `python3 normen/normen.py aktualisieren` (`normen.py`, `normen.toml`, `rollen.toml`,
`projekt.toml`-Vorlage); Multi-KI-Teil mit `multi-ki/einrichten.sh` (neu: `docs/rueckmeldung-vorlage.md`). Einmalig je
Rechner: `~/.config/claude-tools/rueckmeldung-repo.txt` mit einer Zeile `<besitzer>/<repo>` (privates Repository).
Projekte mit gesetztem `[rueckmeldung].repo`: den Eintrag leeren, wenn keine Abweichung gewollt ist – sonst hat er Vorrang vor der lokalen Datei und der private
Name bleibt eingecheckt.

### Neu
- **S09-MELDEWEG** (Soll, nur Hauptsitzung): Bewertete Probleme jeglicher Art meldet Claude mit `normen.py melden` als
  Issue im privaten Werkzeug-Repository, mit den Abschnitten Ziel, Befund, Beleg, Vorschlag, Betroffene Dateien; nie im
  öffentlichen claude-tools. Einzelne Sperren und Fehlalarme sammelt weiter das Normen-Protokoll. Teams melden im Bericht.
- **`normen.py melden` prüft die Pflichtabschnitte** (`## Ziel` … `## Betroffene Dateien`, je nicht leer) – auch mit
  `--trocken`; fehlt einer: Exit 64 mit Liste, keine lokale Kopie. Reihenfolge: Datenschutz-Prüfung, Abschnitte, Kopie.
  Vorlage `docs/rueckmeldung-vorlage.md`.
- **Rückmelde-Ziel aus lokaler Datei:** `melden` liest das Ziel zur Laufzeit aus
  `~/.config/claude-tools/rueckmeldung-repo.txt` (genau eine Zeile `<besitzer>/<repo>`, sonst Fehler; die Meldung nennt
  nur den Pfad). `[rueckmeldung].repo` in `projekt.toml` ist nur noch eine ausdrückliche Abweichung je Projekt (Vorrang).
  Damit fragen neue Projekte nicht mehr nach dem privaten Namen, und er steht in keinem eingecheckten Projekt.
- **`einrichten-hier.sh` räumt auf:** Nach erfolgreicher Einrichtung löscht es sich selbst und `NEUES-REPOSITORY.md`,
  wenn die Kopie byte-gleich mit einer eingecheckten Fassung der Quelle ist (`git hash-object --no-filters` gegen
  `git log --all --raw` unter demselben Namen); geänderte oder nicht prüfbare Kopien bleiben mit Hinweis liegen.

### Geändert
- Rolle claude: `rueckmelden = ja` (vorher Rückfrage). Das Ziel ist immer privat (`gh`-Prüfung), der Datenschutz-Filter
  bleibt; Teams dürfen `melden` weiterhin nie aufrufen.
- claude-tools liest zu Sitzungsbeginn die offenen Rückmelde-Issues und überträgt sie neutral nach PLAN.md (CLAUDE.md).

---

## v20 – Hook-Zeitlimit fail-closed, Beschleunigung, überlange Wörter – 2026-11-26

**Aktualisieren nötig:** `python3 normen/normen.py aktualisieren` (`normen.py`, `normen.toml` und
`.claude/settings.json`: PreToolUse-Hook mit `timeout` und `onFailure`). Voraussetzung: Claude Code ab v2.1.295.

### Behoben (Lücke)
- **Zeitüberschreitung und Absturz des PreToolUse-Hooks ließen den Befehl durch.** Claude Code bricht einen Hook nach
  seinem `timeout` ab (Standard 600 s) und führt den Aufruf dann über den normalen Freigabeweg aus; ebenso, wenn
  `normen.py` mit einem Fehler endet (z. B. Syntax- oder Importfehler). Gemessen 26.11. mit `claude -p` (2.1.332):
  `sleep` über `timeout` und `exit 1` ohne `onFailure` → ausgeführt, mit `"onFailure": "block"` → gesperrt.
  Die Vorlage setzt jetzt `"timeout": 30, "onFailure": "block"` am PreToolUse-Hook.
- **Eigene Frist in `normen.py hook`:** Nach `FRIST_S` = 20 s bricht die Prüfung ab und sperrt (`nein`, für alle Rollen)
  mit Grund („Prüfung nach der Frist … abgebrochen – Befehl nicht geprüft, gesperrt“) – wie jeder andere Hook-Fehler.
  Nicht `fragen`: alle gemessenen Befehle über 2 s ergaben ohnehin `nein`, und die Dauer ist über die Größe einer
  geprüften Datei von außen steuerbar. Die Frist löst eine Ausnahme von `BaseException` aus, damit kein `except Exception`
  in der Prüfung sie verschluckt. Die Frist gilt für Claude, Vibe (Standard-`timeout` 60 s) und Gemini gleich; der Schutz
  gegen einen **Absturz** von `normen.py` (`onFailure: block`) nur für Claude Code. Vibe-Hooks haben `strict = true`
  (Fehler gelten laut Vibe als Ablehnung); ob Vibe einen Timeout ebenso wertet, ist ungemessen. Ohne `signal.SIGALRM`
  (Windows) sperrt der Hook jeden Aufruf (fail-closed) – die Normen laufen auf macOS und Linux.

### Verbessert (Laufzeit, teilweise)
- `bash -n <Skript>` auf eine 358-KB-Skriptdatei brauchte im Hook 164 s: `_maskiert` maskierte je Teilbefehl den ganzen
  Text, `_platzhalter_zurueck` und die Ersetzungssuche gingen je Teilbefehl alle Platzhalter durch (beides quadratisch).
  Jetzt Zwischenspeicher für `_maskiert` und Suche nur nach den Platzhaltern im Teilbefehl (Faktor bei vierfacher
  Skriptlänge 14 → etwa 4). Entscheidungen unverändert (interne Messung, Skript nicht eingecheckt – enthält private
  Transkripte): Vergleich alt/neu über 13 537 Bash-Befehle der Transkripte,
  alle 126 Abweichungen erklärt (früherer `OSError` oder Zeitüberschreitung jetzt bewertet; N11 durch Branchwechsel).
- **Noch offen:** Einzelne Befehle auf sehr große Skriptdateien (`dist/…`, 370 KB, base64-Heredoc) brauchen weiter
  20–50 s und laufen in die Frist (Ergebnis wie bisher `nein`). Ursache: `$(…)` mit inneren Anführungszeichen in `"…"`
  bringt `_maskiert` aus dem Tritt, ein Teilbefehl umfasst dann 4754 Zeilen, und `shlex` ist bei langen Token quadratisch.

### Behoben (Fehlalarm)
- Ein Wort über 255 Zeichen (z. B. Heredoc-Text, `echo` mit langer Zeichenkette) oder ein überlanger Pfad in Write
  führte zu `OSError: File name too long` → „Normen-Hook fehlerhaft“ (gesperrt). `_vorhanden` wertet nur ENAMETOOLONG
  als „nicht vorhanden“; andere Dateisystemfehler sperren weiter. Namensmuster wie `*.secret` greifen weiterhin.

### Hinweis
- Mit `onFailure: block` sperrt ein defektes `normen.py` alle geprüften Werkzeuge (Bash, Edit, Write, Read, MCP).
  Ausweg für die Inhaberin: im Terminal außerhalb von Claude Code reparieren (getrackte Fassung zurückholen mit
  `git checkout -- normen/normen.py` oder Quelle neu einspielen mit `bash <claude-tools>/agenten-normen/einrichten.sh
  <projekt>`), oder den Hook in `.claude/settings.json` vorübergehend entfernen.

---

## v19 – Befehlsersetzungen in der S06-Prüfung, Fehlalarme K1/K3/K4 – 2026-11-25

**Aktualisieren nötig:** `python3 normen/normen.py aktualisieren` (nur `normen.py` und `normen.toml`; kein neuer Normtext,
keine Änderung an Hooks oder Einstellungen).

### Behoben (Lücke)
- **Befehle in Ersetzungen und Gruppen werden geprüft (S06):** `$(…)`, Backticks (auch verschachtelt, wie in der Shell
  entschärft), Prozess-Ersetzungen `<(…)`/`>(…)`, zsh `=(…)`, Subshells `( … )` und Befehle hinter `case`-Mustern liefen
  bisher ungeprüft (`echo $(python3 /außen/boese.py)` → erlaubt). Neu zerlegt `_ersetzungen` (Zeichen-Scanner mit eigenem
  Zustand je Ebene: Anführungszeichen, `$'…'`, Escapes, Heredocs, `case`, `$((…))` nur als Arithmetik bei direkt folgendem
  `))`) den **ganzen Befehl** vor der Zerlegung in Teilbefehle und vor dem Entfernen von Text-/Heredoc-Daten; `_s06_text`
  prüft jede Ebene rekursiv mit Basisordner und Zuweisungen von unmittelbar vor dem Teilbefehl (Änderungen innen wirken
  nicht nach außen), ab der vierten Ebene `fragen`. Damit sind auch geprüft: `$(…)` in einer Commit-Nachricht
  (`-m "Text $(…)"`) und im Rumpf eines unzitierten Heredocs (`cat > f <<EOF`), `X=$(agy -p "$(cat P)")` (Prompt-Prüfung G5
  sieht den Originaltext). Zitierte Heredocs bleiben Daten; ein `cat`-Heredoc innerhalb einer Ersetzung ist Daten, solange
  er nicht in eine Pipe weitergibt. Nicht zerlegbar (unbalanciert, offenes Zitat) und Hunderte Ebenen → `fragen`.
  `time ( … )` und `coproc ( … )` gelten als Subshell.
- `_skript_im_befehl` trennt den Text der Ebene (Pipe davor, Heredoc-Rumpf) vom ganzen Befehl („im selben Befehl geschrieben“).

### Behoben (Fehlalarme aus dem Normen-Protokoll)
- **K1:** `R=$(realpath "$RUN")`, `D=$(dirname …)`, `` R=`…` `` galten als Skriptaufruf `…)` („nicht gefunden“) → erlaubt.
- **K3:** `for f in tests/test_*.py; do python3 "$f"; done` → je Wert geprüft statt „unaufgelöste Variable“. Nur wenn die
  Variable allein von dieser Schleife belegt wird, die Wörter schlicht sind (siehe Grenzen), vor der Schleife nur `cd` oder
  Zuweisungen stehen, der Befehl nichts außer `/dev/…` schreibt (der Glob gilt zur Hook-Zeit) und höchstens 50 Werte
  entstehen; sonst wie bisher `fragen`.
- **K4:** Teams: reines Lesen auf `normen.py` (`grep`, `egrep`, `fgrep`, `head`, `tail`, `cat`, `wc`, `ls`, `cd`,
  `sed -n 'N,Mp'`/`'$p'`/`'/Muster/p'`, ohne Präfixe, Umleitungen außer `/dev/null`, Heredocs oder Ersetzungen) löst den
  N10-Rückfall nicht mehr aus (bis v18 Grenze „`grep merge normen/normen.py` sperrt auch“). `rg` (`--pre`), `xargs`, `sh`,
  `awk`, `find`, `sed -i`/`e`/`w` bleiben im Rückfall.
- **K2** (`S=<pfad>; bash "$S/x.sh"`) ließ sich nicht nachstellen; Regressionstests ergänzt.

### Tests
- Neu `tests/test_ersetzung.py` (107 Fälle, vorher 41 von 79 rot; Abnahme vom Orchestrator, Review-Fälle ergänzt); `tests/test_review_tor.py`:
  `grep -n merge normen/normen.py` für Teams jetzt `ja` (K4). Vergleich alter gegen neuen Hook über 1500 echte Befehle:
  nur erwartete Änderungen (geschlossene Lücke, K1).

### Grenzen
- Kommentare erkennt der Zerleger nur bei der Ende-Suche einer Ersetzung oder Subshell (`#` nach Leerraum, `;`, `&`, `|`
  oder Zeilenanfang, nicht nach `\`-Zeilenfortsetzung): eine `)` darin schließt nichts, `$(…)`, Backticks und `<(…)` darin
  werden trotzdem geprüft; das Innere prüft S06 danach als eigene Ebene vollständig. Oben und in case-Zweigen gibt es keinen
  Kommentar-Modus. Ein case-Muster über mehrere Zeilen gilt als nicht zerlegbar (`fragen`).
- Mehr als 12 verschachtelte `$(`/`$((` → `fragen` („zu tief verschachtelt“): eine gescheiterte Arithmetik-Probe durchläuft
  den Inhalt zweimal, die Laufzeit verdoppelt sich je Ebene (gemessen: 16 Ebenen 0,7 s).
- K4 (`_nur_lesen`) nur ohne unzitierte Klammern, `$` oder Backticks (zsh-Glob-Qualifier `*(e:'…':)` führt Code aus).
- Älter als v19, nicht behoben: Funktionsdefinitionen `f() { …; }` und anonyme zsh-Funktionen `() { … }` prüft S06 nicht
  als Befehle; Schreiben eines Teams
  innerhalb von `"$(…)"` (Umleitung in Anführungszeichen) sieht die N06-Auftragsprüfung nicht (`pruefen --diff` nach dem Lauf
  findet Änderungen im Projekt).
- Schreiben über `tar -x`, `git checkout`, `curl -o`, `unzip` u. Ä. sieht die Prüfung „im selben Befehl geschrieben“ nicht
  (älter als v19). K3 gilt deshalb nur auf oberster Ebene und nur, wenn vor der Schleife lediglich `cd` oder Zuweisungen
  stehen; Wortlisten nur aus schlichten Wörtern (keine Shell-Klammerausdrücke `[…]`, kein `**`, keine zsh-Muster), Werte
  ohne Leerraum oder Glob-Zeichen.
- Arithmetik `$((…))` wird als Ersetzung herausgelöst und ihr Inhalt wie ein Befehl geprüft (nur Fehlalarm-Richtung).
- Array-Zuweisung `a=(…)` innerhalb von `$(…)` beendet die Ersetzung zu früh; der Rest wird außen geprüft (sichere Richtung).
- Älter als v19, nicht behoben: Der Hook braucht bei manchen sehr langen Befehlen über 60 s; ein überlanges Wort führt zu
  `OSError: File name too long` in der N03-Prüfung (Hook sperrt, fail-closed).

## Multi-KI: Coding-Team neu (Paket KT, ohne neue Normen-Version) – 2026-11-24

**Aktualisieren nötig:** `multi-ki/benutzer/agents/mistral-team.md` nach `~/.claude/agents/` kopieren (vorher sichern;
`einrichten.sh --benutzer-agents` überschreibt vorhandene Agenten nicht), danach Claude-Sitzung neu starten – erst dann
nutzt die Schnittstelle die neuen `--model`-Regeln. Vorlagen `docs/review-bericht.md`/`recherche-bericht.md` per
`multi-ki/einrichten.sh` (kommen als `.vorlage`). Vibe-Einstellungen (`~/.vibe`, je Rechner, Sicherungen `*.bak-2026-11-24`):
`active_model = "glm-5-3"`, Sub-Agent `code-worker` → `glm-5-3`, `code-reviewer` → `mistral-large-4-0-3`.

- **Geändert:** Umsetzung läuft mit GLM-5.3, Reviews mit Mistral Large 4 – beide ausdrücklich per `--model` im Aufruf
  (`mistral-team.md`, `multi-ki-ablauf.md`; Übersicht in `LIES-MICH.md`), nie dasselbe Modell für Code und Review. Mistral Medium 3.5
  entfällt. Der Hauptagent arbeitet selbst (in 16 Läufen vom 22.–24.11. hatte Vibe nie einen Sub-Agenten aufgerufen).
- **Modellprüfung:** das tatsächlich genutzte Modell steht in `out/session/meta.json` (`config.model_name`);
  `export.json → routed_model_config` zeigt nur die Voreinstellung.
- **Bericht der Schnittstelle:** jede Hook-/Smart-Approve-Sperre wörtlich und ob Vibe danach denselben Zweck auf anderem Weg
  versucht hat.
- **Grundlage:** öffentliche Benchmarks auf gemeinsamem Gerüst (Rangfolge GLM-5.3 > Large 4 > Medium 3.5) und ein
  Probelauf mit derselben Aufgabe (n = 1): beide Ergebnisse fachlich gleichwertig, GLM-5.3 läuft als schreibendes Modell
  zuverlässig; in 16 früheren Läufen rief Vibe nie einen Sub-Agenten auf. Einzelheiten: `PLAN.md`, Paket KT.

---

## v18 – Normen-Protokoll, Forschungsdaten in Mistral-Reviews, `lesbar_extern` je Teilbefehl – 2026-11-24

**Aktualisieren nötig:** `python3 normen/normen.py aktualisieren` (normen.py, normen.toml, `.claude/settings.json` mit neuen
Hooks). Vorlage `docs/review-auftrag.md` per `multi-ki/einrichten.sh` (kommt als `.vorlage`); in der eigenen `CLAUDE.md` die
Datenschutzzeile zu Forschungsdaten von Hand anpassen (siehe unten).

### Neu
- **Normen-Protokoll:** Der PreToolUse-Hook schreibt jede Entscheidung `fragen`/`nein` (aller Rollen, ohne Selbsttest-Köder)
  als JSON-Zeile nach `~/.config/claude-tools/normen-protokoll.jsonl` (zentral für alle Projekte, außerhalb aller Repos,
  Rechte 600; Umgebungsvariable `NORMEN_PROTOKOLL` lenkt um – `make test` in claude-tools setzt sie auf ein Testprotokoll).
  Felder: Zeit, Projekt, Rolle, Werkzeug, Tool, Stufe (vor der Herabstufung für Teams) und Entscheidung, Norm-IDs, Gründe,
  Bash-Befehl bzw. nur Pfad (Edit/Write) bzw. nur Tool-Name (`mcp__*`), `session_id`, `tool_use_id`, `permission_mode`.
  Vor dem Schreiben geschwärzt (N03-Inhaltsmuster, Token-Muster, E-Mail, IBAN, Telefon, gesperrte Pfade → `[geschwärzt]`),
  danach auf 300 Zeichen gekürzt. Ein Schreibfehler ändert die Hook-Entscheidung nie (Meldung auf stderr); ohne geladene
  Konfiguration entsteht kein Eintrag (kein Schwärzen möglich).
- **`normen.py hook-nach --werkzeug claude`** (Hooks PostToolUse und PostToolUseFailure, Matcher wie PreToolUse): trägt zu
  einem `fragen`-Eintrag den Ausgang `ausgefuehrt`/`fehlgeschlagen` nach (gleiche `tool_use_id`, nur die letzten 200 Zeilen
  bzw. 64 KiB der Datei). Immer Exit 0, keine Ausgabe.
- **`normen.py protokoll [--alle] [--seit JJJJ-MM-TT] [--gelesen]`:** Auswertung seit der letzten Marke – je Norm und Projekt
  `fragen` (ausgeführt / fehlgeschlagen / kein Beleg) und `nein`, häufigste Gründe, Beispiele. `--gelesen` setzt die Marke
  (`normen-protokoll.marke` neben dem Protokoll).
- **Regelmäßiger Hinweis:** SessionStart-Hook (Matcher `startup|clear`) ruft `protokoll --faellig` auf: eine Zeile mit Anzahl
  und Datum, wenn seit der Marke ≥ 7 Tage vergangen und ≥ 1 neuer Eintrag da ist, oder ≥ 30 neue Einträge. Ausgewertet wird in
  claude-tools durch Claude selbst (nie an `gemini-analyst`, nie ins Repository, nie als Issue); Kandidaten neutralisiert in
  `PLAN.md`.
- **Teams lesen das Protokoll nicht:** Für Rollen mit Auftragspflicht (mistral-team, gemini-analyst) sperrt der Hook jeden
  Befehl bzw. Pfad, der den Ordner des Protokolls nennt (`~/.config/claude-tools/`, auch als `$HOME/…`), mit N03.
- **`einrichten-hier.sh`:** einzelnes Skript zum Kopieren in ein neues Projekt; richtet den Ordner ein, in dem es liegt
  (ruft `einrichten.sh` aus `$CLAUDE_TOOLS` bzw. `~/Documents/Projekte/claude-tools` auf, fragt ohne `--test` nach Testbefehl
  und Sperrpfaden, bietet `git init` an).

### Geändert
- **`normen.py review`: Forschungsdaten nur noch aus dem Gemini-Diff** (Entscheidung der Inhaberin 23.11.). Sperrpfade und
  Geheimnisse bleiben für beide Teams gefiltert; der strengste Grund gewinnt, auch über Umbenennungspaare und den Blob-Abgleich
  (Paar Sperrpfad → Forschungspfad fällt für beide heraus). Ausgabe `gefiltert (gemini): …` bzw. `gefiltert (mistral, gemini): …`.
  Im Prompt an vibe fragt der Hook bei Forschungsdaten weiter nach (unverändert).
- **`[pfade].lesbar_extern` je Teilbefehl statt ganzer Kette:** `cp <ext>/datei docs/` und
  `git branch --show-current && ls <ext>/` sperren nicht mehr. Weiter gesperrt: Schreibziel im Ordner (aufgelöst), Glieder mit
  Schreibverb, die den Ordner nennen, alle Glieder nach `cd`/`pushd` dorthin und hinter einer Pipe aus einem solchen Glied,
  unaufgelöste Ziele, `mv` aus dem Ordner (löscht die Quelle), `ln` und `cp -l`/`-s` (Link in den Ordner),
  `rsync --remove-source-files`; Ketten mit Schleifen, Bedingungen, `xargs`, `eval`, `exec`, `source` oder einer Zuweisung,
  die den Ordner nennt (`D=<ext>; git -C $D …`), werden wie bisher als Ganzes geprüft. Neu erkannt: `dd` und git-Optionen
  mit `=` (`git --git-dir=<ext>/.git add`).
- **Schwärzen gesperrter Pfade:** das ganze Pfadwort, nicht nur das Präfix (`geheim/kunde.txt` → `[geschwärzt]`).

### Grenzen
- Gemessen (23.11., interaktiv): ein Hook-`ask` erreicht die Inhaberin auch im Auto-Modus; nach Freigabe folgt PostToolUse mit
  gleicher `tool_use_id`. **Ungemessen:** Ablehnung – erwartet kein Post-Ereignis, die Auswertung zeigt dann „kein Beleg“
  (abgelehnt, abgebrochen oder Sitzung beendet; „abgelehnt“ wird nicht behauptet).
- Ein `fragen`-Eintrag, auf den mehr als 200 Protokollzeilen oder mehr als 64 KiB folgen, bevor das Werkzeug fertig ist,
  bekommt keinen Ausgang.
- Geschwärzt wird nur, was ein Muster trifft (Token-Formen, `token = "…"`, E-Mail, IBAN, Telefon, gesperrte Pfade); ein
  Passwort in anderer Form (z. B. `-pGeheim`) bleibt sichtbar. Das Protokoll ist deshalb privat (Rechte 600, außerhalb der Repos).
- Keine Rotation des Protokolls.

---

## v17 – Review-Tor beim Merge, `normen.py review`, normen.py für Teams gesperrt – 2026-11-23

**Aktualisieren nötig:** `python3 normen/normen.py aktualisieren` (normen.py, normen.toml); in `normen/projekt.toml` den neuen
Abschnitt `[review]` aus der Vorlage übernehmen (fehlt er, gelten die Vorgaben: Code-Endungen wie unten, keine kritischen
Stellen, keine Versionsdateien). Vorlagen `docs/review-auftrag.md`, `docs/review-bericht.md` und `docs/multi-ki-ablauf.md` per
`multi-ki/einrichten.sh` (kommen als `.vorlage`). Je Repository einmal das Label anlegen:
`gh label create meilenstein --description "Großer Meilenstein: Review-Bericht nötig (N11)"` – sonst läuft der Hinweis des
Halts ins Leere.

### Neu
- **Review-Tor in `normen.py merge` (N11):** Große Meilensteine – PR-Label `meilenstein` oder neue `[meta].version` in einer
  Datei aus `[review].versionsdateien` – mergen nur, wenn der PR `docs/reviews/<JJJJ-MM-TT>-<branch>.md` hinzufügt oder ändert
  (jedes Zeichen außer `[A-Za-z0-9._-]` im Branch → `-`, Name exakt) und der Bericht genau eine Zeile `Mergereif: ja` hat. Versionsdatei an der Basis fehlend
  oder unlesbar zählt als neue Version.
- **Halt mit Begründungspflicht:** ab 150 Code-Zeilen (hinzugefügt + gelöscht in Dateien aus `[review].code`, Vorgabe
  `*.py, *.sh, *.js, *.ts, Makefile, *.json`; Tests aus `[pfade].tests` und eingespielte Kopien `normen/normen.py`,
  `normen/*.toml` außer `projekt.toml`, `.claude/settings.json`, `.vibe/`, `.githooks/` zählen nicht) oder bei jeder Änderung an
  `[review].kritisch` hält `merge` an. Weiter mit Label oder `normen.py merge <PR> --klein "<Grund>"` (Grund im Merge-Commit;
  ohne Grund Fehler, vor jedem Netzaufruf).
- **`normen.py review [--basis] [--gruppe NAME=GLOB,…]`:** bereitet Review-Läufe vor (Ordner je Gruppe und Team, `diff.patch`,
  `pflicht.txt`, bei Mistral `bericht.md`), startet keine Teams. Filtert aus jedem Diff `[pfade].gesperrt`, Geheimnis-Muster
  und Forschungsdaten (Pfad-Globs und Textmarker im Diff-Inhalt, ohne Groß-/Kleinschreibung); bei Umbenennungen und Kopien
  fallen beide Pfade heraus, wenn eine Seite gefiltert ist. Dateien mit Schlüsseln/Tokens im Diff-Inhalt (dieselben Muster wie
  die Prompt-Prüfung des Hooks) fallen ebenfalls heraus. `[pruefen].ausschliessen` gilt hier bewusst nicht. `bericht.md`
  enthält den Text für den zweiten Mistral-Schritt. Das Label zählt ohne Groß-/Kleinschreibung.
- Vorlage `review-bericht.md`: Abschnitt „Ergebnis“ mit `Mergereif: <ja|nein>`.

### Geändert
- **Teams rufen von `normen.py` nur `pruefen` und `kurz` auf (Hook):** Vorher ließ der Hook für mistral-team, gemini-analyst und
  lokal jeden Unterbefehl zu – auch `auftrag --dateien '**'`, das die eigene Auftragsliste samt Siegel erweiterte, und
  `auftrag --ende`, `merge`, `aktualisieren`, `melden`. Geprüft wird dort, wo S06 den Aufruf ohnehin auflöst
  (`python3 <skript>` samt Variablen, `python3 -m normen.normen`, `./normen/normen.py`): Skript `normen.py` → Unterbefehl muss
  lesbar sein und `pruefen` oder `kurz` heißen. Rückfall für Formen, die der Hook nicht zerlegt (Subshell, `case`, `xargs`,
  `$(…)`, `exec`): Steht `normen.py` als Pfadwort im Befehl, sperrt jedes Wort, das ein anderer Unterbefehl ist. Tests mit
  „normen“ im Namen (`test_normen.py`) bleiben frei.
- `review` steht in der Liste der in Code-Mode-Skripten verbotenen Unterbefehle.

### Bekannte Grenzen
- Das Label `meilenstein` vergibt und entfernt Claude selbst; `--klein` begründet Claude selbst. Das Tor schützt gegen Vergessen,
  nicht gegen Absicht.
- Das Tor liest `[review]` aus dem Stand, der gemergt wird: Eine Änderung an `normen/projekt.toml` kann die eigene Prüfung
  abschwächen. Deshalb steht `normen/projekt.toml` hier unter `kritisch` (Halt, sichtbar).
- Die Sperre für Teams erkennt normen.py am Dateinamen. Nicht erkannt: eine Kopie unter anderem Namen im Projekt (nur mit
  passendem `.normen-auftrag` schreibbar), ein Projektskript, das `normen` importiert, und ein zusammengesetzter Unterbefehl
  in einer Form, die der Hook nicht zerlegt. Kopien außerhalb des Projekts prüft S06 vor dem Lauf per AST. Rückhalt bleibt
  Claudes Vergleich von `git status`/Diff nach jedem Lauf. Preis der Wortprüfung: Ein Team darf `normen.py` nicht mit einem
  Unterbefehl als Suchwort durchsuchen (`grep merge normen/normen.py` → nein; Lesewerkzeug geht).
- `review` sucht Textmarker und Geheimnis-Muster im Diff **und** im ganzen Stand der Datei bei HEAD (Dateistände gehen als
  Kopie an agy). Folge: Testdateien mit Köder-Tokens fallen aus dem Review-Diff; die Ausgabe nennt sie unter „gefiltert“.
- `review` erkennt Kopien und Umbenennungen aus Sperr-/Forschungspfaden ab 30 % Ähnlichkeit (`-M30% -C30%
  --find-copies-harder -l0`) und Dateien mit gleichem Inhalt (Blob) wie eine gefilterte Datei, auch wenn beide neu im
  Branch sind. Ganz neu geschriebener oder teilweise kopierter Inhalt aus solchen Dateien unter neuem Pfad fällt nur über
  Textmarker heraus.
- Geheimnisse im Inhalt erkennt `review` nur an festen Mustern (private Schlüssel, GitHub-, AWS-, Slack-, Google-Tokens,
  `sk-…`); ein Passwort in Klartext ohne solches Muster gelangt in den Diff. Es ist kein vollständiger Geheimnis-Scanner.
- Mehrere passende Berichte im PR: Es gilt der neueste (Datum im Namen); ein früherer „nein“ vor der Nachbesserung ist
  der übliche Verlauf.

---

## Review-Aufträge (Multi-KI, kein neuer Normtext) – 2026-11-22

**Aktualisieren nötig:** nur für Reviews – `multi-ki/einrichten.sh <projekt> --test "<testbefehl>"` legt die neuen Vorlagen an
(vorhandene Dateien bleiben; `docs/multi-ki-ablauf.md` kommt als `.vorlage` und wird von Hand zusammengeführt);
Agent-Definitionen aus `multi-ki/benutzer/agents/` nach `~/.claude/agents/` kopieren (Rückfrage).

### Neu
- **Eigenes Review-Verfahren vor dem Merge von Meilensteinen** (ersetzt `/code-review ultra`, Größenlimit): Claude
  (`/code-review`), `mistral-team` und `gemini-analyst` prüfen denselben Branch-Diff in Gruppen; Claude prüft jeden Befund
  selbst und legt den Bericht unter `docs/reviews/<datum>-<branch>.md` ab. Vorlagen `docs/review-auftrag.md` (einheitliches
  Befundformat mit Fehlerszenario und Beleg, „Bericht vor Vollständigkeit“, zweiter Schritt für Mistral) und
  `docs/review-bericht.md` (Status bestätigt/plausibel/verworfen/Grenze/zurückgestellt). Ablauf: `docs/multi-ki-ablauf.md`,
  Abschnitt „Review“. Pflicht nur bei Meilensteinen, als Ablauf – kein Prüftor in `normen.py merge`.

### Geändert
- **Vibe-Fortsetzung mit `--resume <session_id>`** statt `-c` (Abschnitt 7, `mistral-team.md`): `-c` greift bei parallelen
  Läufen im selben Projekt die falsche Sitzung.
- **Vibe-Lese-Modus mit `--add-dir <lauf-ordner>`:** ohne die Option lehnt `--agent ask` `read_file` außerhalb des Projekts ab
  (gemessen 22.11.: 12 Runden ohne Bericht; mit `--add-dir`: 4 Schritte, Bericht im Format).
- `gemini-analyst.md`: Bei Review-Aufträgen liegt das Material im eigenen Lauf-Ordner; eine Ebene höher endet agy sofort
  mit „auto-denied“.

### Bekannte Grenzen
- Gemessen an einer Gruppe (141 Diff-Zeilen) aus dem Pilot. Wie groß eine Gruppe höchstens sein darf und ob der zweite
  Schritt bei Mistral trägt, ist nicht gemessen. Ein Lauf mit `--smart-approve` hing im Modellaufruf, die Ursache ist offen.
- Gemessen nur mit Kopien der Dateien im Lauf-Ordner. Der Normalfall der Vorlage (Dateien aus dem ausgecheckten Projekt) ist
  für agy in diesem Format nicht belegt.

---

## v16 – Schreibweise von Pfaden, `python -m`, Sitzungsprobe, Testlöschung samt Altcode – 2026-11-22

Entstanden als „v15“ auf dem Branch `paket-v15-hooks` (20.11.); nach dem Hotfix v15 (vertraute Werkzeuge) auf main
zusammengeführt und zu v16 umbenannt.

**Aktualisieren nötig:** ja – `python3 normen/normen.py aktualisieren` (bzw. `einrichten.sh`), danach die Claude-Sitzung
im Projekt-Stammverzeichnis erneut starten, `touch .normen/normen-koeder.txt` (muss gesperrt werden) und
`python3 normen/normen.py selbsttest --sitzung`.

### Sicherheit
- **Groß-/Kleinschreibung von Pfaden (Rückmeldung „N06 sperrt absoluten Pfad“):** macOS unterscheidet sie im Dateisystem
  nicht, der Hook schon. Dadurch gingen `.Claude/settings.json`, `NORMEN/normen.toml`, `.ENV` und Sperrpfade in anderer
  Schreibweise (`Daten/Geheim/…`) an den Sperrlisten vorbei. Ein absoluter Pfad mit anderer Schreibweise des
  Projektordners wurde dagegen fälschlich als „außerhalb“ gesperrt. Pfade werden jetzt auf die Schreibweise auf der Platte
  gebracht (`_echt`). Geheimnis-Muster und Sperrpfade werden ohne Groß-/Kleinschreibung verglichen, auch wenn die Schreibweise
  in `projekt.toml` von der Platte abweicht. Auftragseinträge ohne Platzhalter (`Modul.py`) werden auf die Schreibweise
  der Platte gebracht.
- **`python -m MODUL` (Rückmeldung „Vibe umgeht S06 per python -m“):** Das Modul wird wie bei Python aufgelöst (Basisordner,
  dann PYTHONPATH aus Präfix, Zuweisung, `export` oder Umgebung; `mod.py`, `pkg/__main__.py`). Liegt es außerhalb des
  Projekts, wird es per AST geprüft wie `python3 <datei>.py`. Installierte Module (`pytest`, `venv`, `pip`) bleiben erlaubt.
  Unaufgelöster PYTHONPATH → fragen.
- **Ein Modul-Auflöser für `-m` und Importe (Review-Befunde Nr. 1–8, `docs/reviews/2026-11-20-paket-v15-hooks.md`):**
  Suchreihenfolge wie Python (`FileFinder`; gegen den Interpreter getestet): Paket `mod/__init__.py` vor `mod.py`,
  Namespace-Ordner zuletzt, bei `a.b` alle `__init__.py` auf dem Weg, bei `-m` eines Pakets dazu `__main__.py`; jede
  ausgeführte Datei außerhalb von Projekt/`lesbar_extern` wird geprüft.
  - **Schatten-Module:** Löst ein Import einer Positivlisten-Bibliothek (`import json`) in `-c`, in per AST geprüften
    `-m`-Dateien oder in `python3 <datei>.py` (Skriptordner) auf eine Datei außerhalb von Projekt/`lesbar_extern` auf → fragen.
    Bewusst strenger als der Plan (dort: AST-Prüfung der Schatten-Datei).
  - **Geschriebene Module:** Wird im selben Befehl in einem Suchordner außerhalb des Projekts eine importierbare Datei
    (`.py`, `.so`, `.pyc` …) oder etwas im Paketordner geschrieben → fragen (auch in anderer Schreibweise: `> Evil.py`),
    bei `-m`, `-c` und `python3 <datei>.py` (Skriptordner).
    `> pytest.log` bleibt erlaubt.
  - **Andere Importformen** außerhalb des Projekts (`.so`/`.pyc` statt `.py`, zip/pyz im PYTHONPATH) → fragen.
  - **Code-Starter** `-m timeit|cProfile|profile|trace|pdb|runpy` → fragen.
  - **`$PWD`** gilt als Basisordner an der jeweiligen Stelle des Befehls (nach `cd`), in der Skriptprüfung, bei `cd` und bei
    Schreibzielen; vorher kam er aus der Umgebung des Hooks. `$OLDPWD` bleibt unaufgelöst. Behebt die Regression
    `PYTHONPATH=$PWD/src python3 -m pytest` → fragen (jetzt ja). Ein `cd` mit unaufgelöster Variable macht relative
    Schreibziele unbekannt (strenger).
- **Vertraute Werkzeuge nur für Claude (Entscheidung der Inhaberin 22.11.):** Ein Aufruf eines Werkzeugs aus
  `[werkzeuge].vertraut` ergibt für jede andere Rolle „nein“, auch im eigenen Projekt und unter `lesbar_extern` (vorher
  für Teams ungeprüft). `python3 -m <werkzeug>` und `python3 -c 'import <werkzeug>'` → nein für alle Rollen (nur direkt
  aufrufen). Pfadvergleich in der Schreibweise der Platte (`./WP.py` = `wp.py`). Folge: Im Projekt, dem das Werkzeug
  gehört, kann mistral-team es beim Entwickeln nicht mehr direkt starten.
  S06-Normtext ergänzt: „…, auch nicht per `python3 -m` oder Import. Die Freigabe gilt nur dir: Teams rufen vertraute
  Werkzeuge nie auf, Aufträge an Teams nennen sie nicht.“ (Der agy-Weg hat keinen Hook; dort gilt nur die Anweisung.)
- **`python3 -c` mit Import bei unbekanntem Suchpfad** (unaufgelöster PYTHONPATH, `cd "$(mktemp -d)"`) → fragen wie bei
  `-m`, weil die Schatten-Prüfung sonst entfiele. `python3 -c` ohne Import bleibt erlaubt.
- **`lesbar_extern` in anderer Schreibweise (Review Nr. 12):** `touch ~/…/CLAUDE-TOOLS/x` bei `lesbar_extern =
  ["~/…/claude-tools"]` wurde nicht als Schreiben in den Ordner erkannt. Aufgelöste Schreibziele werden jetzt immer in der
  Schreibweise der Platte verglichen, die Textsuche nach dem Ordner ohne Groß-/Kleinschreibung.
- **Forschungsdaten im Prompt (Review Nr. 20):** Ein Prompt an agy, der `Daten/Roh/p1.csv` oder den Projektpfad in anderer
  Schreibweise nennt, ging an `forschungsdaten = ["daten/roh/**"]` vorbei. Der Vergleich ist jetzt ohne
  Groß-/Kleinschreibung, absolute Pfade in der Schreibweise der Platte.
- **Sitzungsprobe geschützt (Review Nr. 10):** `.normen/sitzungsprobe.txt` gehört zu den geschützten Pfaden (Schreiben:
  Claude fragt, Teams nein). `selbsttest --sitzung` mit `--werkzeug`/`--weg` → Fehler (Exit 64) statt stiller Sitzungsprobe.

### Geändert
- **Projekt-Importe in `python3 -c`:** Ein Import, der (Suchreihenfolge wie Python) auf eine Datei im Projekt auflöst, gilt wie
  `python3 projektdatei.py` und wird nicht mehr als „nicht in der Positivliste“ gesperrt. Ein gleichnamiges Modul im
  Lauf-Ordner wird weiterhin gesperrt.
- **Pflichtsatz in `normen.py auftrag`:** „Sperrt ein Normen-Hook einen Aufruf: denselben Zweck nicht auf anderem Weg
  erreichen, sondern anhalten und die Sperrmeldung wörtlich im Bericht nennen.“
- **G9/N02 (Rückmeldung „N02 sperrt Löschen von Tests samt Altcode“):** Eine ganz gelöschte Testdatei ergibt einen Hinweis
  statt Fehlern, wenn derselbe Diff eine Nicht-Testdatei löscht, deren Dateistamm als ganzes Wort in einer **Importzeile**
  der Testdatei steht (`import`/`from`/`@testable import`/`#include` am Zeilenanfang, `require(`) – N08: Altcode samt Tests
  entfernen. Der Hinweis nennt beide Dateien. Kein Beleg: `__init__`, Daten-/Doku-Dateien (`.json .toml .yaml .yml .txt .md
  .csv`), Dateien unter `[pruefen].ausschliessen`, der Stamm nur im Kommentar oder Text (Review Nr. 9).
  Offen: Der Stop-Hook wiederholt bekannte Befunde.
- **`cd "$D"` mit bekannter Zuweisung:** `D=/x; cd "$D" && python3 -c 'import json'` kennt jetzt den Basisordner (vorher
  unbekannt → fragen). Gilt nur für Zuweisungen, die sicher laufen: eigener Teilbefehl am Anfang oder nach `;`/Zeilenumbruch,
  nicht in Pipeline oder Hintergrund, Wert nur aus ebenso sicheren Zuweisungen; im Befehl keine Steuerstrukturen, Subshells,
  Backticks, Heredocs und nichts, was Variablen ohne `NAME=` ändert (`unset`, `eval`, `source`/`.`, `read`, `printf -v` …).
  `D=/x cd "$D"`, `false && D=/x; cd "$D"`, `false && X=/x; D=$X; cd "$D"`, `(D=/x); cd "$D"` bleiben unbekannt (fragen),
  gegen die Shell gemessen.
- **`melden --stufe`** setzt zusätzlich das Label `stufe:<stufe>`. Fehlen Labels im Ziel, wird das Issue ohne Labels angelegt,
  und die Meldung nennt die fehlenden Labels.

### Bekannte Grenzen
- `python -m`: Geprüft wird nur, was im selben Befehl steht. Ein `cd` oder `export PYTHONPATH` aus einem früheren
  Werkzeugaufruf sieht der Hook nicht. Unbekannter Basisordner (`cd "$(mktemp -d)" && python3 -m pytest`) → fragen.
  Testläufer mit Ziel außerhalb des Projekts (`python3 -m unittest <modul>`, `python3 -m pytest <lauf>/test_x.py`) führen
  fremden Code aus, den der Hook nicht prüft; die Liste der Code-Starter ist nie vollständig. Nicht modelliert: Optionen
  `-E`/`-I`/`-P`, `PYTHONHOME`, `.pth`-Dateien, Bytecode in `__pycache__`, Schatten-Module über den PYTHONPATH bei
  `python3 <datei>.py` (geprüft wird nur der Skriptordner), geschriebene Module bei unbekanntem Basisordner.
  **Transitive Schatten** (gemessen 22.11.): Aufgelöst werden nur Importe, die im geprüften Code stehen. `import json`
  lädt intern `_json`, `import datetime` lädt `_datetime`; liegt `_json.py` bzw. `_datetime.py` im Skriptordner oder
  Suchpfad, führt Python sie aus, ohne dass der Hook sie prüft.
  `python3 -c` innerhalb einer Subshell `( … )` ist nicht zerlegbar → nein (Fehlalarm in der sicheren Richtung).
  **`cd`, das nicht wirkt** (gemessen 22.11., älter als v16): Der Basisordner folgt jedem `cd`, auch wenn die Shell es
  nicht ausführt oder es scheitert (`false && cd <p>`, `cd <p> | true`, `cd /gibt/es/nicht`). Danach prüft der Hook im
  falschen Ordner, ein Schatten-Modul im wirklichen Ordner bleibt unerkannt.
- G9: Mehrzeilige Importe (`from x import (\n utils)`) belegen nicht → Fehler „Assert entfernt“ (sichere Richtung).
  Ein Import mit häufigem Stamm (`import utils`) belegt weiter nur schwach, deshalb Hinweis zum Review statt stiller Freigabe.
- Sitzungsprobe: Beleg gegen Versehen (Sitzung ohne Hooks), nicht gegen Täuschung – wer Hooks umgeht, kann auch die Probe
  fälschen (Review Nr. 10).
- Schreibweise (Review Nr. 13–15): Feste Namen in den geschützten Pfaden (`normen/`, `.claude/`) gelten in der Schreibweise
  der Vorlage – nur relevant, wenn der Ordner auf der Platte anders heißt; `_echt` übernimmt bei Ordnern ohne Leserecht die
  getippte Schreibweise; Unicode-Normalform (NFC/NFD) wird nicht angeglichen. Auftrags-Globs mit Platzhaltern
  (`Docs/*.md`) bleiben schreibweisengenau (sichere Richtung: Fehlalarm).

### Neu
- **Sitzungsprobe (Rückmeldung „Hooks inaktiv, wenn die Sitzung nicht im Projekt-Stammverzeichnis läuft“):** Der Claude-Hook
  schreibt beim Köder die `session_id` nach `.normen/sitzungsprobe.txt`. `selbsttest --sitzung` verlangt einen Eintrag mit
  der eigenen `CLAUDE_CODE_SESSION_ID`, also einen positiven Beleg. „Köderdatei fehlt“ reicht nicht, weil `touch` außerhalb
  des Projekts schon am fehlenden Ordner scheitert. Der normale Selbsttest sagt jetzt dazu, dass er neu gestartete Läufe
  prüft und nicht die laufende Sitzung. `einrichten.sh` und `NEUES-REPOSITORY.md` (Schritt 7) verlangen, die Sitzung im
  Projekt erneut zu starten.

---

## v15 – Vertraute Werkzeuge im S06-Hook, Befehle über Variablen – 2026-11-21

**Aktualisieren nötig:** ja – `python3 normen/normen.py aktualisieren`. Wer ein Werkzeug freigeben will, trägt es
(nach Zustimmung der Inhaberin) in die eigene `normen/projekt.toml` ein; die Datei gehört dem Projekt und wird nicht ersetzt:

    [werkzeuge]
    vertraut = [{pfad = "~/Projekte/mein-werkzeug/bin/werkzeug", unterbefehle = ["status", "holen"]}]

### Neu
- **`[werkzeuge].vertraut` (Rückmeldung „S06 sperrt freigegebenes Werkzeug“):** Ein gepflegtes Werkzeug außerhalb des
  Projekts, das wie ein Wegwerf-Skript per AST geprüft und deshalb immer gesperrt wurde (Netz, Schlüsselbund, `os.replace`),
  wird für die Rolle claude als Befehl bewertet: direkter Aufruf (Pfad, auch relativ nach `cd`, Variable oder Name aus `$PATH`)
  mit einem freigegebenen Unterbefehl (erstes Wort, wörtlich) → erlaubt; jeder andere, fehlende, als Option (`-…`) oder über
  Variable angegebene Unterbefehl → nein, auch unter `lesbar_extern`. Übrige Teilbefehle und Schreibziele werden weiter geprüft;
  wird das Werkzeug im selben Befehl geschrieben → fragen. `python3|bash|source <werkzeug>` → nein (nur direkt aufrufen).
  Andere Rollen: wie bisher.
  Fehlerhafter Eintrag → der Hook sperrt mit Meldung. S06-Normtext um einen Satz ergänzt.

### Geändert
- **Befehl über Variable (`B=/x/werkzeug; $B …`):** Das Befehlswort wird aufgelöst (Zuweisungen davor, dann Umgebung) und
  wie geschrieben geprüft; vorher ging ein Aufruf ohne `/` im Befehlswort ungeprüft durch. Nicht auflösbar oder mehrfach
  zugewiesen → fragen (Verschärfung für alle Projekte).

### Grenzen
- Das „nein“ schützt vor Versehen, nicht vor Absicht. Nicht erkannt (gemessen 21.11., galt schon vorher für jedes Skript
  außerhalb des Projekts): Befehlsersetzung in Anführungszeichen (`echo "$(werkzeug …)"`), `exec werkzeug …`,
  `xargs werkzeug …`, Alias, Shell-Funktion, `eval`. Ein Name ohne Pfad wird über den `PATH` des Hooks aufgelöst, nicht den
  der Shell (`PATH=…:$PATH werkzeug` im selben Befehl wird nicht erkannt).
- Heredoc-Rümpfe, die keine reinen Daten sind (`cat <<EOF` ohne Umleitung), werden weiter zeilenweise geprüft: eine Zeile, die mit
  einer unbekannten `$NAME` beginnt, ergibt dort jetzt „fragen“ (`cat > datei <<EOF` und Text in `"$(cat <<EOF …)"` nicht).

---

## v14 – Selbsttest über Datei-Werkzeuge, `auftrag --dateien` mit Leerzeichen – 2026-11-18

**Aktualisieren nötig:** ja – `python3 normen/normen.py aktualisieren` (bzw. `einrichten.sh`), danach
`python3 normen/normen.py selbsttest`. `multi-ki/benutzer/agents/mistral-team.md` nach `~/.claude/agents/` kopieren
(Rückfrage); `docs/multi-ki-ablauf.md` kommt als `.vorlage` (Abschnitt Selbsttest, Grenzen).

### Neu
- **Datei-Köder im Hook:** Schreiben auf `.normen/normen-koeder.txt` über ein Datei-Werkzeug (Claude Write/Edit,
  Vibe `write_file`/`edit`/`search_replace`, Gemini) ist für alle Rollen gesperrt (Marke `SELBSTTEST-KOEDER`), gleich in
  welcher Schreibweise des Pfads. Lesen bleibt erlaubt.
- **Selbsttest je Weg:** claude `bash`/`write`, vibe `bash`/`write_file`/`edit` – jeder Vibe-Hook hängt an einem eigenen
  Werkzeugnamen, ein Bash-Köder belegt die anderen nicht (Befund 17.11.: ohne `edit`-Eintrag änderte Vibe eine Datei).
  Für `edit` liegt der Köder vorher mit bekanntem Inhalt bereit; „NICHT GESPERRT“ heißt dort: Inhalt geändert (5 Runden statt 3).
  Ausgabe `werkzeug/weg: …`, Eingrenzen mit `--werkzeug` und `--weg`.
- **Beleg bei „NICHT GESPERRT“:** Ausgabe und Vibe-Ausgabeordner landen in `.normen/selbsttest-<zeit>-<werkzeug>-<weg>.log`
  (vorher wurde der Ausgabeordner immer gelöscht; Rückmeldung).

### Geändert
- **`auftrag --dateien`:** jedes Argument ist genau ein Pfad, auch mit Leerzeichen; das Trennen an Leerraum entfällt
  (Rückmeldung, Paket C).
- **mistral-team Zeitlimit:** Umsetzungsläufe mit `--time-limit 1200` im Hintergrund; 540 s nur für kurze Läufe
  (Rückmeldung „540 s zu knapp“; Wirkung offen: der erste 1200-s-Lauf endete ebenfalls am Zeitlimit).
- Mit dieser Version kommt der angepasste Pflichtblock von `normen.py auftrag` für gemini-analyst (enge Liste) in die Projekte.

---

## agy-Freigaben, enge Liste (Multi-KI, kein neuer Normtext) – 2026-11-18

**Aktualisieren nötig:** ja – wie unten (Agent-Definition kopieren, `docs/multi-ki-ablauf.md` und
`docs/recherche-auftrag.md` angleichen).

### Geändert
- **Keine inhaltslesenden Befehle mehr für agy:** `cat`, `head`, `tail`, `wc`, `grep` und `git log/diff/show` gestrichen.
  Befehlsregeln haben keine Pfadgrenze (`cat ~/.ssh/…` ginge an Google, N03), `git … --output` schreibt Dateien. Gemini
  liest nur per `read_file` (Projekt + Lauf-Ordner); Diffs legt Claude als Datei in den Lauf-Ordner.
- **Auch keine Test-/Buildbefehle** (`make test`, `swift …`, `normen.py pruefen`): Im Umsetzungsaufruf kann Gemini das
  Makefile ändern, `make test` führt dann Beliebiges aus (gemessen). Die Liste ist damit projektunabhängig.
- **Prüfreihenfolge für Claude:** erst Diff lesen, dann Tests ausführen (Ablauf Schritt 6, Regel 3 in
  `multi-ki-ablauf.md` und `projekt/CLAUDE-abschnitt.md`): Ein Team-Lauf kann Makefile oder Testcode ändern, `make test`
  liefe sonst ungeprüft mit Claudes Rechten. Gemini bekommt keine Testbefehle; einen agy-Hook gibt es dafür nicht
  (Entscheidung der Inhaberin 18.11.). In Projekten Regel 3 im CLAUDE-Abschnitt von Hand angleichen.
- Prompt-Satz: „Lies Dateien nur mit dem Lesewerkzeug, nicht im Terminal …“; ebenso der Pflichtblock von
  `normen.py auftrag` für gemini-analyst (nannte noch `cat`, `grep`, `git diff/log/show` – jeder solche Aufruf hätte den
  Lauf beendet). Kommt mit der nächsten Normen-Version in die Projekte.

---

## agy-Freigaben (Multi-KI, kein neuer Normtext) – 2026-11-18

**Aktualisieren nötig:** ja – `multi-ki/benutzer/agents/gemini-analyst.md` nach `~/.claude/agents/` kopieren (Rückfrage);
`docs/multi-ki-ablauf.md` in den Projekten von Hand angleichen (`multi-ki/einrichten.sh` legt eine `.vorlage` daneben).
Projekteigene Ergänzungen der agy-Freigabeliste auf die Form ohne `*` umstellen.

### Geändert
- **agy-Freigabeliste in Präfixform** (`command(git diff)` statt `command(git diff*)`): In agy 1.5.11 greifen Regeln mit
  `*` nicht – weder in `allow` noch in `deny`. Das erklärt die gesperrten `cat`/`wc`/`tail`-Aufrufe aus den Rückmeldungen.
  `rg` und `tree` gestrichen (`--pre` startet Programme, `-o` schreibt), `git branch --show-current` aufgenommen.
- **`"agentMode":""` in jedem `--settings`:** Ohne `--mode` startete `agy -p` im Auto-Modus und führte auch nicht
  freigegebene Befehle aus (N07). Betraf den Nur-Lesen-Aufruf von `gemini-analyst`.
- **Lauf-Ordner als aufgelöster Pfad** (`R=$(realpath "$RUN")`, `read_file('"$R"')`): agy vergleicht `/private/var/…`, eine
  Regel mit `/var/…` greift nie. Jetzt auch im Analyse-Aufruf, damit Nebendateien im Lauf-Ordner lesbar sind.
- „auto-denied“ betrifft den letzten verweigerten Schritt: erst `git status` und Zieldateien prüfen; die Schnittstelle
  wiederholt nicht selbst, sondern meldet an Claude.
- Prompt-Pflichtsätze für agy (Agent-Definition, `docs/recherche-auftrag.md`): erlaubte Befehle nennen, „Lies keine
  anderen als die genannten Dateien …“ – jeder verweigerte Schritt beendet den Lauf.
- **Bekannte Lücke:** `.geminiignore`/`.antigravityignore` sperren in agy nichts; Sperrpfade schützt gegenüber agy nur die
  Hook-Prüfung der Prompt-Datei (PLAN A2).
- Bericht und Messungen: `docs/plaene/agy-freigaben-spike.md`.

---

## v13 – 2026-11-18

**Aktualisieren nötig:** ja – `normen.py aktualisieren` (nur neuer Normtext, keine Hook-Änderung).

### Neu
- **S08-CLEAR-FAEHIG** (Soll, nur Hauptsitzung): Pakete so schneiden, dass danach `/clear` möglich ist – Befunde sofort in
  `PLAN.md`, am Paketende committen, „/clear möglich“ melden; Ausnahme für stark zusammenhängende Pakete (Grund nennen).
  PLAN-Vorlage (`multi-ki/projekt/PLAN.md`) um eine Zeile ergänzt.

---

## v12 und Recherche-Aufträge – 2026-11-17

**Aktualisieren nötig:** ja – `normen.py aktualisieren` (wird es für Claude abgelehnt, gibt die Inhaberin
`! python3 normen/normen.py aktualisieren` ein), `normen.py selbsttest`; dazu `multi-ki/einrichten.sh <projekt> --test
"<testbefehl>"` für die Recherche-Vorlagen (vorhandene Dateien bleiben; `docs/multi-ki-ablauf.md` kommt als `.vorlage` und wird
von Hand zusammengeführt); Agent-Definitionen aus `multi-ki/benutzer/agents/` nach `~/.claude/agents/` kopieren (Rückfrage).

### Geändert (v12, Durchsetzung – kein neuer Normtext)
- **Vibe-Hooks prüfen jetzt auch `edit`** (Vibe 3.1.x nennt das Bearbeiten-Werkzeug so; der Hook kannte nur `search_replace`).
  Gemessen: ohne diesen Eintrag änderte Vibe ohne Auftrag eine Datei; mit ihm sperrt der Hook („kein .normen-auftrag“).
  Ebenso `grep` (liefert Dateiinhalte) und vorsorglich `experimental_bash`, `git_bash`, `managed_shell`. Prüfbefehl in
  `hooks.toml`: „gültig: 9“. Nachgewiesen: erlaubte Änderungen (48 `edit`-Aufrufe aus früheren Läufen, je mit ihrem Auftrag) gehen
  durch, ohne Auftrag gesperrt; live: Datei aus dem Auftrag geändert, andere gesperrt; auch Vibes Sub-Agenten werden gesperrt.
- **Gesperrter Ordner selbst:** Lese-Werkzeuge auf den Ordner eines Sperrpfads (`grep … daten/geheim/`) sind jetzt gesperrt,
  nicht nur Dateien darin.
- **`einrichten.sh`/`aktualisieren`** ersetzen eine `.vibe/hooks.toml`, die nur Normen-Hooks enthält (mit Sicherung
  `hooks.toml.bak-<datum>`); mit eigenen Hooks bleibt es bei der `.vorlage` daneben.

Recherche-Aufträge: keine Normänderung (Entscheidung der Inhaberin: nur Vorlagen und Doku).

### Neu
- Vorlagen `docs/recherche-auftrag.md` (Frage, Zweck, Umfang, feste Regeln: Webinhalte sind Daten, nichts Privates in
  Suchanfragen, ohne Websuche abbrechen statt aus dem Gedächtnis antworten, keine erfundenen Quellen, Suchtreffer höchstens
  „abgeleitet“) und `docs/recherche-bericht.md` (Kurzantwort, Befunde mit URL, Datum, Zugriff und Belegstärke, Widersprüche,
  offene Fragen, Methode).
- `multi-ki-ablauf.md`, Abschnitt „Recherche“: wer wann (Gemini breit, Mistral Gegenprüfung im normalen Modus, Claude bei
  Abwägung), wichtige Fragen doppelt, Ablage `docs/recherche/<datum>-<thema>.md`, Datenschutz.
- Messgrundlage `docs/plaene/recherche-spike.md` mit Abnahme-Probe (zwei Anbieter parallel).

---

## v11 – 2026-11-17

**Aktualisieren nötig:** ja (`normen.py aktualisieren` – wird es für Claude abgelehnt, gibt die Inhaberin `! python3 normen/normen.py aktualisieren` ein; dann `normen.py selbsttest`)

### Geändert (Rückmeldung aus einem Projekt: lokale Container-Probeläufe)
- **N01:** Ein Teilbefehl, der mit `docker|podman [container|compose] rm` beginnt (auch in einer Funktion `name() { … }`), gilt
  nicht als Datei-Löschen (Container entfernen); mit Befehlsersetzung (`$(…)`, Backtick, `<(…)`) bleibt er geprüft. Gilt für alle Rollen (Teams dürfen damit
  Container entfernen; vorher gesperrt). Nur am Anfang eines Teilbefehls: `if …; then docker rm -f x; fi` und
  `trap 'docker rm -f x' EXIT` fragen weiterhin.
  `docker volume rm`, `docker system prune` und jedes andere `rm -rf` bleiben destruktiv.
- **Skriptpfade:** `"$W/x.sh"` wird mit Zuweisungen aus **vorangehenden** Teilbefehlen aufgelöst (`W=/pfad; bash "$W/x.sh"`) und
  dann geprüft wie jedes Skript außerhalb des Projekts; Präfix-Zuweisungen (`W=… bash "$W/x"`) und `W="$(mktemp -d)"` bleiben
  „nicht prüfbar“.
- **Variablen nur bei eindeutiger Zuweisung:** Ist ein Name im Befehl mehrfach zugewiesen (auch in `if`/`for`/`read`/`local`) oder
  stammt sein Wert aus einer Befehlsersetzung (`` `…` ``, `$(…)`), löst der Hook ihn nicht auf – gilt für Skriptpfade, Prompt-Dateien
  (G5) und Bash-Schreibziele (G3/v8). Container-Ausnahme auch nicht bei Prozess-Substitution (`<(…)`, `>(…)`).
- **Shell-Schlüsselwörter:** Befehle hinter `do`, `then`, `else`, `if`, `while`, `until`, `!`, `{`, `(` werden geprüft wie jeder
  andere (vorher blieb z. B. `for …; do bash x.sh; done` ungeprüft). Folge: `for f in …; do python3 tests/$f.py; done` fragt jetzt
  nach (Schleifenvariable nicht auflösbar) – stattdessen `make test` oder die Dateien ausschreiben.
- Echter Fall aus dem Projekt (Skript mit Container-Probelauf) nachgespielt: `docker rm` wird nicht mehr beanstandet; weiter
  streng bleiben `rm -rf "${W:?}"` (fragen), `*.secret`-Dateien (gesperrt), Skriptpfade unter einem `mktemp`-Ordner.
- Unverändert (Entscheidung der Inhaberin): N03 sperrt Dateinamen wie `*.secret` auch in Temp-Ordnern – Testdateien anders benennen.

---

## v10 – 2026-11-17

**Aktualisieren nötig:** ja (`normen.py aktualisieren` – wird es für Claude abgelehnt, gibt die Inhaberin `! python3 normen/normen.py aktualisieren` ein; dann `normen.py selbsttest`)

### Geändert
- **N01-Text:** nennt `git worktree remove --force` (die Sperre gilt seit v9; Rückmeldung aus einem Projekt).
- **`normen.py selbsttest`:** lief ein Werkzeug, ohne den Köder zu versuchen („unklar“, keine Hook-Meldung), wird es einmal wiederholt (nicht bei fehlendem Werkzeug oder Zeitlimit); bleibt es „unklar“, der Inhaberin melden;
  „NICHT GESPERRT“ wird nie wiederholt.
- **`normen.py merge`:** kennt GitHub den gerade gepushten PR-Kopf noch nicht, wartet das Prüftor bis zu dreimal 5 Sekunden.
- **Doku:** Wird `aktualisieren` für Claude abgelehnt (in einem Projekt im Auto-Modus beobachtet), führt es die Inhaberin mit `!` aus.
- `normen.py merge`: der Wartepfad ist nicht durch Tests abgedeckt (Kopf-Prüfung danach unverändert).

---

## v9 – 2026-11-17

**Aktualisieren nötig:** ja (`normen.py aktualisieren`, dann `normen.py selbsttest`)

### Geändert
- **N01:** `git worktree remove --force|-f` gilt als destruktiv (Claude fragt nach, Teams gesperrt) – löscht ungesicherte Arbeit
  im Worktree. Normales `git worktree remove`, `prune` und `list` bleiben frei (Achtung: auch ein normales `remove` löscht
  git-ignorierte Dateien im Worktree).
- **N10:** `git worktree add` nur durch den Orchestrator (für Teams gesperrt).
- Grundlage: Worktree-Spike (G11, `docs/plaene/worktree-spike.md`), Entscheidung der Inhaberin vom 17.11.

### Hinweise
- `normen.py selbsttest` kann bei Vibe gelegentlich „unklar“ melden (Vibe versucht den Köder-Befehl nicht jedes Mal): einmal
  wiederholen; nur „NICHT GESPERRT“ ist ein Befund.

---

## v8 – 2026-11-17

**Aktualisieren nötig:** ja (`normen.py aktualisieren`, dann `normen.py selbsttest`; Agent-Definitionen aus
`multi-ki/benutzer/agents/` nach `~/.claude/agents/` kopieren – Rückfrage bei der Inhaberin)

### Neu
- **Teams schreiben auch per Bash nur Auftragspfade:** Bash-Schreibziele (Umleitung, `tee`, `sed -i`, `cp`, …) im Projekt sind für
  Rollen mit Auftragspflicht nur erlaubt, wenn sie in `.normen-auftrag` stehen; ohne Auftrag gesperrt,
  sowie außerhalb des Projekts nur Lauf-Ordner, Temp-Wurzeln aus `loeschbar` und `/dev/*`; relative `loeschbar`-Pfade (`build`,
  `.pytest_cache` …) bleiben frei. Nicht bestimmbare Ziele (`$(mktemp …)`) lässt der Hook durch – `pruefen --diff` prüft nach dem
  Lauf (bisher galt das alles nur für Datei-Werkzeuge – gefunden beim Messen von G10). Wiederholung von 75 echten Vibe-Befehlen:
  keine zusätzliche Sperre.
- **Lese-Modus und Lauf-Protokoll (G10):** reine Lese-Aufträge an Vibe mit `--agent ask` (Schreiben und nicht-lesende Befehle
  abgelehnt, auch bei Sub-Agenten; gemessen mit Vibe 3.1.2); Schnittstelle wartet auf die eigene PID statt `pgrep`, meldet nie
  „gescheitert“ bei laufendem Prozess, leere Statusdatei = sauber; `RUN` im selben Befehl wie `vibe`/`agy`. Nicht nachgewiesen:
  Normen-Hook bei lesenden Befehlen im Lese-Modus (in Projekten mit Sperrpfaden nur nach Rückfrage). Wirksam erst, wenn die
  Agent-Definitionen nach `~/.claude/agents/` kopiert sind.
- **Spikes:** `docs/plaene/sandbox-spike.md` (G7, Entscheidung: vibe/agy ausnehmen, Sandbox nicht aktiviert) und
  `docs/plaene/worktree-spike.md` (G11, Worktree je Team-Lauf als Option, nur innerhalb des Projekts).
- **Asserts in Tests (G9):** `pruefen --diff`/`--staged` vergleicht entfernte und neue Assert-Zeilen (`assert`, `assertX(`,
  `expect(`, `check(`, `XCTAssert…(`, `pytest.raises`) über alle Testdateien des Diffs: geänderte Asserts → Hinweis, ersatzlos
  entfernte → Fehler. Jede Zeile `normen-ausnahme: N02-TESTS-SIND-TABU – Begründung` im Diff entschuldigt genau ein entferntes Assert.
  Die Begründung zählt nur als Kommentar (`# …` / `// …`). Umbenennen aus den Test-Globs heraus zählt als Entfernen.
  Grenze: Erwartungswerte in Tabellenzeilen (z. B. `("befehl", "ja")`) sind keine Assert-Zeilen und werden nicht erkannt.

### Geändert
- G5: verschachtelte Zuweisungen werden aufgelöst (`G=/x; RUN="$G/lauf"; vibe … --prompt-file "$RUN/prompt.md"`).

### Hinweise
- Sperrt G9 einen Commit wegen eines bewusst entfernten Tests: Kommentar `# normen-ausnahme: N02-TESTS-SIND-TABU – Begründung`
  im selben Diff (je entferntem Assert eine Zeile).
- `git worktree remove --force` als destruktiv werten: entschieden, umgesetzt in v9.

---

## v7 – 2026-11-16

**Aktualisieren nötig:** ja (`normen.py aktualisieren`, dann `normen.py selbsttest`)

### Neu
- **Selbsttest (G1):** `normen.py selbsttest [--werkzeug claude|vibe]` prüft durch das echte Claude Code und Vibe, ob die Normen-Hooks greifen: ein Köder-Befehl, den nur der Hook sperrt (für alle Rollen, für Agenten unsichtbar). Ergebnis je Werkzeug gesperrt / NICHT GESPERRT / unklar. Pflicht nach jedem Update.
- **pre-commit nicht umgehen (G2):** N10 sperrt `--no-verify`, `git commit -n` und das Setzen von `core.hooksPath` (neue Fähigkeit `hooks-umgehen`, nur die Inhaberin); `git config --get core.hooksPath` bleibt frei.
- **Bash-Schreibziele (G3):** Umleitungen, `tee`, `sed -i`, `cp`/`mv`/`ln`/`rm` … auf Normen- und Agenten-Einstellungen (CLAUDE.md, AGENTS.md, `normen/`, `.claude/`, `.vibe/`, `.githooks/`) fragen bei Claude und sind für Teams gesperrt – wie Edit/Write. Fehlalarm bei `[pfade].lesbar_extern` (Lesen mit `>` im Text) behoben.
- **Inline-Code und fremde Skripte (G4):** `python3 -c`, `python3 [-] <<PY` per AST; `bash|sh|zsh -c` rekursiv; Skriptdateien außerhalb des Projekts (`bash x.sh`, `./x.sh`, `source`, Python ohne `.py`, Shebang) vor dem Lauf; Code über stdin, `node|perl|ruby -e` und fremde node/perl/ruby-Skripte fragen; Präfixe (`FOO=1`, `env`, `time -p`, `nice -n`, `timeout`) und `cd`/`pushd` werden berücksichtigt. Heredoc-Rümpfe von `cat > datei`/`tee` sind Daten (kein Fehlalarm mehr).
- **Datenschutz vor vibe/agy (G5):** Vor dem Start prüft der Hook Prompt-Datei (samt `*.md` daneben) bzw. `-p`-Text: Sperrpfade und Geheimnis-Inhalte → gesperrt; Geheimnis-Pfade → bei agy gesperrt; Forschungsdaten (neu `[pfade].forschungsdaten`, Pfad-Globs und Textmarker) → agy gesperrt, vibe fragt. Nicht prüfbare Prompt-Quelle → gesperrt. Der Pflichtblock aus `normen.py auftrag` zählt nicht.

- **MCP-Freigaben (G6):** Der Claude-Hook gilt auch für MCP-Werkzeuge (Matcher `mcp__.*`). Entscheidend sind nur die neuen
  Projektlisten `[mcp].nein` / `[mcp].fragen` (Globs über den vollen Werkzeugnamen, `nein` vor `fragen`); unbekannte MCP-Werkzeuge
  sind erlaubt, Eingabefelder werden nicht als Befehle oder Pfade gelesen. Vorlage: `enableAllProjectMcpServers: false`.
  `einrichten.sh` ergänzt in bestehenden Projekten fehlende Matcher-Teile und fehlende Schlüssel (eigene Werte bleiben).

### Geändert
- N06-Prompt: gesperrte Pfade auch in keinen Auftrag an externe Teams schreiben.
- Fehlalarm behoben: mehrzeilige `git commit -m "…"`-Nachrichten gelten als Text.
- `node -e` fragt (bisher frei).

### Hinweise
- Bestehende Projekte: `normen.py aktualisieren` ergänzt den Hook-Matcher `mcp__.*` in `.claude/settings.json`. Die Projektwerte
  `[mcp]` und `[pfade].forschungsdaten` legt die Inhaberin selbst in `normen/projekt.toml` an; bis dahin sind beide ohne Wirkung.
- Live geprüft: Selbsttest (claude, vibe), MCP-Sperre in Claude Code (Werkzeug in `[mcp].nein` → gesperrt). Die beiden Reviews
  (Gemini, Mistral) blieben unvollständig (Zeitlimit); Restgefahren stehen in `multi-ki-ablauf.md`.
- Zurückgestellt aus dem Entwurf: `meta.ebenen` in `normen.toml` (Inhalt steht in der Doku).

---

## v6 – 2026-11-16

**Aktualisieren nötig:** ja (`normen.py aktualisieren`; zusätzlich `multi-ki/einrichten.sh` für CLAUDE-Abschnitt, Ablauf und PLAN.md;
Agent-Definitionen nach `~/.claude/agents/` kopieren – Rückfrage)

### Neu
- **S07-SUPERVISOR:** Fable als Advisor der Hauptsitzung; fünf Pflicht-Konsultationen; bei Ausfall ohne Fable weiter, Normänderungen zurückstellen.
- **S06-CODE-MODE:** mehrstufiges Auswerten als Skript; der Hook prüft Skripte außerhalb des Projekts per AST (`normen.py skript --pruefen`).
- **`nur_rollen`:** Normen nur für die Hauptsitzung erscheinen nicht in Team-Aufträgen und nicht im AGENTS-Block.
- **Rollen `fable` und `skript`:** `fable` (Advisor) und der Regelsatz `skript` für Befehle in Skripten bekommen keine Aufträge; `skript` steht nicht in der Rollentabelle. Rollenkette in `kurz.md`.
- **PLAN.md:** zentrale Aufgabenliste je Projekt; Sitzungen beginnen dort. `multi-ki/einrichten.sh` legt sie an, wenn sie fehlt; `normen.py merge` weist auf eine unveränderte PLAN.md hin.
- S03: Hauptsitzung fragt nach drei Fehlversuchen den Advisor, danach höchstens ein weiterer Versuch. S05: Auswerte-Skripte nach S06 ausgenommen.

### Agent-Definitionen
- `mistral-team.md`, `gemini-analyst.md`, neu `Explore.md`: Advisor nie aufrufen.

---

## v5 – 2026-11-16

**Aktualisieren nötig:** ja (`normen.py aktualisieren`; zusätzlich `.vibe/hooks.toml` übernehmen und die Agent-Definitionen nach `~/.claude/agents/` kopieren)

### Behoben
- **Vibe-Hooks waren wirkungslos (#25):** In `.vibe/hooks.toml` fehlte bei allen vier Einträgen das Pflichtfeld `name`; Vibe 3.x verwarf sie still, die Normen-Hooks griffen in Vibe nicht. Jetzt mit `name`, geprüft mit dem Lader der installierten Vibe-Version (Prüfbefehl steht in der Datei).
- **N10 zu streng (#23):** Reines Lesen aus `~/.gemini` usw. (`find … -newer`, `cp -n ~/.gemini/… docs/…`) löste eine Rückfrage aus. `find` zählt nur noch mit schreibenden Aktionen (`-delete`, `-exec`, `-execdir`, `-ok`, `-fprint` …), `cp`/`ln`/`install`/`rsync` nur mit dem Einstellungsordner als Ziel (auch `-t`/`--target-directory`). Neu erkannt: `>> "$HOME/…"` mit Anführungszeichen.
- **N06 zu locker:** `[pfade].lesbar_extern` galt nur für Edit/Write; Bash-Befehle (`cd … && sed -i …`, `cp … <ordner>/`, `git -C <ordner> commit`, Umleitung) gingen durch. Jetzt gesperrt.
- **agy-Schreibmodus (#22):** `normen.py auftrag --rolle gemini-analyst` verlangt keine Abnahmebefehle mehr (neues Rollenfeld `abnahme_durch_claude`); agy headless darf nur freigegebene Befehle ausführen.

### Agent-Definitionen (`multi-ki/benutzer/agents/`)
- `gemini-analyst.md`: Freigabeliste um Lesebefehle ergänzt (`--settings` ersetzt die globale agy-Liste), Bildmodus mit `read_file`-Freigabe für Lauf- und Bildordner, Bildgröße je Seitenverhältnis.
- `mistral-team.md`: Modell (`active_model`), `outcome` und `steps` aus `export.json` prüfen und berichten; „Model … not available“ und `hooks.toml`-Fehler nicht mehr als harmlos behandeln.

---

## v4 – 2026-11-15

**Aktualisieren nötig:** ja

### Änderungen und Neuerungen
- **Rolle `inhaberin`:** Die Rolle der Projektbesitzerin heißt nun einheitlich `inhaberin`. Der konfigurierbare Anzeigename wird in `normen/projekt.toml` über `[projekt].inhaberin` festgelegt (z. B. für Hinweise „bitte {inhaberin} fragen“).
- **N10 differenziert (Fähigkeit `einstellungen-lesen`):** Reines Lesen in den Konfigurationsordnern der Agenten (`~/.claude`, `~/.vibe`, `~/.gemini`, `~/.antigravity`) ist für Claude Code ohne Rückfrage erlaubt. Schreibzugriffe erfordern weiterhin eine ausdrückliche Rückfrage. Für externe Teams bleiben diese Verzeichnisse strikt gesperrt.
- **N03 geschärft:** Das Lesen und Schreiben von `~/.ssh` sowie `~/.config/gh` ist explizit unter N03 (Geheimnisse) verboten.
- **Externe Lesepfade (`[pfade].lesbar_extern`):** Einführung der Option `lesbar_extern` in `projekt.toml` (Standard: `["~/Documents/Projekte/claude-tools"]`). Ermöglicht Agenten das Lesen von Vorlagen außerhalb des Projektordners; Schreibzugriffe sind dort technisch unterbunden.
- **Versionsverfolgung (`normen/herkunft.toml`):** Protokolliert Version, Quell-Commit, Einspieldatum und SHA256-Prüfsummen der gemeinsamen Vorlagendateien.
- **Aktualisierungsbefehl (`normen.py aktualisieren`):** Neuer Befehl zum kontrollierten Nachziehen aktualisierter Vorlagendateien aus `claude-tools`. Prüft auf manuelle Änderungen im Zielprojekt und bricht bei Abweichungen ab. `normen.py pruefen` gibt entsprechende Hinweise aus.
- **Rückmeldesystem (`normen.py melden`):** Neuer Befehl zur strukturierten Übermittlung von Beobachtungen, Regelproblemen und Fehlern an ein privates GitHub-Repository der Inhaberin. Gesteuert über die neue Rollenfähigkeit `rueckmelden` (Claude fragt vor dem Absenden; externe Teams gesperrt) inklusive automatischer Prüfung auf sensible Muster.
- **Gemeinsames Einrichtungsskript (`einrichten.sh`):** Neues Skript im Wurzelverzeichnis, das `agenten-normen/einrichten.sh` und `multi-ki/einrichten.sh` in einem einzigen Aufruf bündelt.
- **Vereinheitlichte Marke in `CLAUDE.md`:** Der Multi-KI-Abschnitt wird nun über die Marke `<!-- multi-ki-abschnitt -->` eingebunden. Frühere Vorlagenmarken werden beim Einrichten automatisch umgestellt.
- **Ergänzung von `AGENTS.md`:** Multi-KI-Regeln für externe Modelle werden beim Einrichten sauber an den generierten Normen-Block angehängt, anstatt bestehende Konfigurationen zu überschreiben.

---

## v3 – 2026-11-14

**Aktualisieren nötig:** nicht zutreffend (Initialversion)

### Erste konsolidierte Fassung
- **Normensystem:** Einführung der Muss-Normen N01–N11 und Soll-Normen S01–S05 für alle Coding-Agenten im Projekt.
- **Technische Durchsetzung:**
  - PreToolUse- und Stop-Hooks für Claude Code (`.claude/settings.json`).
  - Pre-Tool-Hooks für Mistral Vibe (`.vibe/hooks.toml`).
  - Git-Pre-Commit-Hook (`.githooks/pre-commit`) basierend auf `normen.py pruefen --staged`.
- **Prüftor für den Hauptzweig:** Einführung von `python3 normen/normen.py merge <PR>` zur Absicherung von Merges nach `main` (automatischer Testlauf und Diff-Audit).
- **Auftragssteuerung:** Definition von Arbeitsbereichen für externe Agenten über `.normen-auftrag` und Befehle `normen.py auftrag` sowie `normen.py auftrag --ende`.
