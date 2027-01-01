# Konzept: Anbieterunabhängige Arbeit (Arbeitstitel „LLM-Coding-Tools“)

Stand 19.12.2026. Das ist **nur ein Konzept**: Nichts wird umbenannt und keine Norm wird geändert, bis die Inhaberin
zustimmt.

Den Auftrag gab die Inhaberin über die Bereichsleitung (19.12.). Sinngemäß: Alle Projekte und claude-tools selbst sollen
auf anbieterunabhängige Arbeit umgestellt werden; aus claude-tools soll etwas wie „LLM-Coding-Tools“ werden. Das gilt
auch für die Bereichsleitungen.

Grundlage:
- Bestandsaufnahme der Quellen (Sub-Agent, Stichproben selbst geprüft).
- Doku von OpenCode, Gemini CLI und Codex CLI, abgerufen am 19.12.

## 0. Die Zielfrage zuerst

Zwei Lesarten führen zu sehr unterschiedlichem Aufwand:

- **(Z1) Ohne Claude arbeitsfähig:** Jedes Projekt lässt sich mit einem anderen Werkzeug als Hauptsitzung betreiben,
  etwa mit OpenCode, Gemini CLI, Codex oder Vibe über einen /v1-Endpunkt. Die Normen greifen dann trotzdem.
- **(Z2) Claude bleibt Standard, ist aber austauschbar:** Normen, Prüfungen, Rollen und Namen sind neutral. Die
  Hauptsitzung ist weiter Claude Code. Andere Werkzeuge arbeiten wie heute zu und sind gleich gut abgesichert.

Das Konzept ist für die wörtliche Lesart (Z1) geschrieben. Die Stufen in Abschnitt 4 sind so geschnitten, dass nach
Stufe 2 oder 3 ein Ausstieg mit Ergebnis (Z2) möglich ist.

## 1. Bestandsaufnahme: Was hängt heute an Claude Code?

**A – läuft schon ohne Claude Code:**
- `normen.py pruefen`, `merge`, `qualitaet check`/`fix`, `sync`
- der `pre-commit`-Hook (`.githooks/`) und `make test`
- Normen, Rollenfähigkeiten und Sperrlisten als TOML
- Protokoll und Rückmeldeweg (nur der Pfad heißt nach dem Repository)
- Im Code gibt es keine direkten Modellaufrufe: kein Anthropic-SDK, keine Modell-IDs. Modelle laufen nur über CLIs.

**B – austauschbar, Gegenstück vorhanden:**
- Die Hook-Logik (`normen.py hook`, Funktion `bewerten`) ist neutral. Das Ausgabeformat gibt es je `--werkzeug` (claude,
  vibe, gemini), Vibe hat gleichwertige Hooks (`.vibe/hooks.toml`).
- `AGENTS.md` wird schon aus `normen.toml` erzeugt (`erzeugt_kurz(fuer_agents=True)`).
- Die Rollen `mistral-team`, `gemini-analyst` und `explore` sind Werkzeuge mit festem Modell im Text.

**C – nur mit Claude Code oder der Desktop-App:**

| Baustein | Fundstelle |
|---|---|
| Hook-Verdrahtung (Ereignisse, Matcher, `$CLAUDE_PROJECT_DIR`, `onFailure`) | `vorlage/.claude/settings.json` |
| Stop-Hook (Test und Diff vor „fertig“) | `normen.py cmd_stop` |
| Stufe `fragen` | nur im Claude-Hook |
| `CLAUDE.md` mit `@normen/kurz.md` | S11-Prüfung |
| Advisor (S07) und Modellstufen Opus/Sonnet/Haiku (S10) | Normtexte |
| Agent-Definitionen | `~/.claude/agents/*.md`, Feld `model:` |
| Sitzungsfunktionen der App (S08 `clear_session`, S12 `start_session`, S13 `SendMessage`/`ListAgents`) | Normtexte |
| QS-Büros mit `claude -p` und Claude-Einstellungen | `qs/` |
| Selbsttest mit `claude -p` und Sitzungsbeleg `CLAUDE_CODE_SESSION_ID` | `normen.py` |
| Rollenschlüssel `claude`: Freigaben, Einspielen, Merge gelten nur für ihn | 13 Stellen in `normen.py`, 19 Testdateien |

**Name und Pfade:**
- `~/.config/claude-tools` (Protokoll, Rückmeldeziel, Privat-Begriffe)
- `[quelle] name` in `herkunft.toml`
- `lesbar_extern` in jeder `projekt.toml`
- der Ordnerpfad in Doku und `einrichten-hier.sh`
- Tests: 4 Dateien mit `claude-tools`, eine mit dem Config-Pfad

**Andere Werkzeuge** (Doku 19.12.):

| Werkzeug | Anweisungsdatei | Hook vor dem Werkzeugaufruf | Sub-Agenten, eigener /v1-Endpunkt |
|---|---|---|---|
| OpenCode | liest `AGENTS.md` | keine Hook-API belegt, nur deklarative Rechte `allow`/`ask`/`deny` je Agent | ja, Sub-Agenten und OpenAI-kompatible Anbieter (`baseURL`) |
| Gemini CLI | `GEMINI.md`, umstellbar auf `AGENTS.md` | `BeforeTool` (Exit 2 oder `decision: deny`) | Sub-Agenten unter `.gemini/agents/` mit Feld `model`; /v1 nicht belegt |
| Codex CLI | `AGENTS.md` nicht belegt (Seite nicht erreicht) | „Lifecycle hooks“ erwähnt, Format offen | zu prüfen |

## 2. Ziel: Was wird anbieterunabhängig?

1. **Durchsetzung ohne Werkzeug-Hook, wo es geht.** Es gibt drei Ebenen:
   - Werkzeug-Hook: vor jedem Aufruf
   - git und CI: beim Commit, Push und Merge
   - nur Text: Anweisung ohne technische Durchsetzung

   Je Norm:

   | Norm | Werkzeug-Hook | git/CI | ohne Hook verloren |
   |---|---|---|---|
   | N01 Zerstörung, N03 Geheimnisse lesen, N06 Pfade, N07 Auto-Modus | ja | nur teilweise (Diff zeigt Folgen, nicht Lesen oder Löschen außerhalb) | **Schutz vor dem Schaden** |
   | N02 Tests, N08 Altlasten, N09 Muster, N12 Qualität | ja | ja (`pruefen --staged`, `qualitaet check`, CI) | wenig |
   | N04 Beleg, N10/N11 Commit/Merge | Stop-Hook | `merge`-Prüftor, Branch-Schutz, CI | der Abschluss-Stopp |
   | S-Normen | – | teils `pruefen` | nichts (Text) |

   **Vorschlag Mindestanforderung:** Ein Werkzeug ist für Projekte mit Normen zugelassen, wenn es (a) `AGENTS.md` liest
   und (b) einen sperrenden Hook vor Shell- und Schreibaufrufen hat oder Shell und Schreiben ohne Rückfrage sperrt.
   Dazu kommt, dass git-Hooks und CI im Projekt aktiv sind. Heute erfüllen das Claude Code und Vibe.
   - **Gemini CLI** hätte `BeforeTool`. Im Einsatz ist aber agy (Antigravity), und dafür gibt es in der Vorlage keine
     Hooks. Die Sperren dort sind laut PLAN (A2) wirkungslos.
   - **OpenCode:** die Hook-API ist zu prüfen (die Plugin-Seite war nicht erreichbar), belegt sind nur deklarative Rechte.
   - **Codex:** zu prüfen.

   **Stufe `fragen`:** Der Claude-Hook fragt bei Paketinstallation und Änderungen an `projekt.toml` nach, statt zu
   sperren. Werkzeuge ohne Rückfrage-Stufe bekommen dort „sperren mit Hinweis“. Die Planerin führt den Schritt dann nach
   Freigabe selbst aus.
2. **Neu: CI und pre-push.** Ein GitHub-Workflow `normen.yml` (`pruefen --diff`, `qualitaet check`, Testbefehl) und ein
   `pre-push`-Hook. Damit greifen N02, N08, N09 und N12 unabhängig vom Werkzeug.
   - **Voraussetzung #311:** Solange `normen.py merge` die GitHub-Checks nicht liest, bleibt der Workflow ohne Wirkung
     auf den Merge.
   - **Branch-Schutz:** In öffentlichen Repositories verfügbar. Für private Repositories hängt er vom GitHub-Tarif ab
     (zu prüfen). Ohne ihn ersetzt das Prüftor in `merge` den Schutz.
3. **Eine Quelle, zwei Fassungen.** Heute sind es zwei Fassungen aus `normen.toml`:

   | Fassung | Inhalt | Größe |
   |---|---|---|
   | `AGENTS.md`-Block | volle Prompts, **ohne** die Normen nur für die Hauptsitzung (`nur_rollen`) | 13 123 Byte in claude-tools |
   | `kurz.md` | Kurzzeilen aller Normen | 5485 Byte |

   `CLAUDE.md = @AGENTS.md` würde die 8500-Byte-Grenze (S11) sprengen. Vorschlag:
   - **`kurz.md` wird die gemeinsame Kurzfassung für jede Hauptsitzung**, gleich welches Werkzeug. Sie wird
     werkzeugneutral geschrieben und mit den Normen der Planerin.
   - **`AGENTS.md` bleibt die Fassung für zuarbeitende Teams**, mit vollen Prompts und ohne die Normen der Planerin.
   - Je Werkzeug eine dünne Datei, die die passende Fassung lädt:
     - `CLAUDE.md`: `@normen/kurz.md` plus Claude-Eigenes
     - Gemini CLI: `context.fileName`
     - OpenCode: eigene Regeldatei

   Paket CK (Kürzung des CLAUDE.md-Blocks) wird Teil von Stufe 1.
4. **Rollen nach Fähigkeit.** Schlüssel in `rollen.toml`:

   | Neu | Bisher |
   |---|---|
   | `planerin` | Hauptsitzung, heute `claude` |
   | `pruefende` | Advisor, Gutachter |
   | `umsetzerin` | heute `mistral-team` |
   | `analystin` | heute `gemini-analyst` |
   | `sucherin` | heute `explore` |
   | `lokal` | bleibt |

   Modell und Werkzeug je Rolle stehen in einer Tabelle `[besetzung]` in `projekt.toml` (Standard aus der Vorlage).
   Die Normtexte sagen „Planerin“ statt „Claude“ und „stärkstes Modell“ statt „Opus“. Das passt zu #293
   (generisches Femininum). Übergang: Die alten Schlüssel bleiben genau eine Version als Alias, Enddatum im CHANGELOG
   (N08).

   **Offener Entwurfspunkt – woran der Hook die Rolle erkennt:** Heute steht sie fest in der Hook-Konfiguration je
   Werkzeug: `--rolle claude` in `.claude/settings.json`, `--rolle mistral-team` in `.vibe/hooks.toml`. Diese Dateien
   sind gegen Teams geschützt. An der Rolle hängen Merge, Einspielen und Freigaben (N10, N11).

   Bei Z1 kann dasselbe Werkzeug einmal Planerin und einmal Umsetzerin sein. Dann braucht es ein Merkmal, das ein Team
   nicht selbst setzen kann. Zwei Möglichkeiten:
   - **(R1)** Eine Rolle je Werkzeug und Projekt, festgelegt in `[besetzung]`, sodass dasselbe Werkzeug nicht beide
     Rollen hat.
   - **(R2)** Getrennte Konfigurationen je Rolle: eigener Konfigurationsordner oder Profil, die Planerin startet die
     Teams mit dem Team-Profil.

   Eine Umgebungsvariable allein reicht nicht, weil ein Team sie selbst setzen kann. Ohne diese Klärung ist N10 bei Z1
   nicht durchsetzbar.
5. **Leitung und Orchestrierung ohne Claude.** Der werkzeugneutrale Kanal gibt es schon: PLAN.md und Issues im
   Rückmelde-Repository. Vorschlag:
   - S13 bekommt zwei Wege: (a) `SendMessage`, wo die App es bietet; (b) sonst einen Eintrag in PLAN.md unter „An die
     Leitung“ plus Issue mit Label `leitung`, den die Leitung bei Sitzungsbeginn abholt.
   - S08 und S12 haben schon Ausweichzeilen ohne Werkzeug („/clear möglich …“, „Neue Sitzung möglich …“).
   - Advisor (S07): ohne Claude eine zweite Meinung über ein anderes starkes Modell (Rolle `pruefende`) an denselben
     Pflichtstellen; Advisor-Aufruf bleibt die Claude-Anpassung.
6. **Sprachmodell-Aufrufe im Programmcode (/v1).** Vorschlag einer Norm: Aufrufe nur über eine OpenAI-kompatible
   /v1-Schnittstelle mit Endpunkt und Modell aus der Konfiguration, nie fest im Code. Zur Regel gehört eine Liste
   **erlaubter Endpunkte** in `projekt.toml` (`[llm].endpunkte`). Für Projekte mit Forschungs- oder personenbezogenen
   Daten sind nur lokale oder vertraglich geprüfte Endpunkte erlaubt. Ein frei wählbarer Endpunkt allein würde den
   Datenschutz aushebeln. `pruefen` meldet feste Endpunkte und Modell-IDs im Code.

7. **Datenschutz für die Hauptsitzung.** Bei Z1 liest ein anderer Anbieter als Hauptsitzung das ganze Projekt, auch
   gesperrte Pfade und Forschungsdaten. Heute ist genau das für `gemini-analyst` verboten. Vorschlag: In `projekt.toml`
   steht unter `[besetzung].hauptsitzung_erlaubt`, welche Anbieter Hauptsitzung sein dürfen. In Projekten mit
   `[pfade].gesperrt` oder `[pfade].forschungsdaten` dürfen das nur Anbieter, die dafür freigegeben sind (wie heute
   Claude, oder ein lokales Modell). `pruefen` und der Selbsttest melden einen Verstoß.

## 3. Umbenennung

**Namensvorschläge** (alle am 19.12. unter dem Konto frei):
- `llm-coding-tools` (Wortlaut der Inhaberin)
- `agenten-werkzeuge`
- `coding-normen`
- `ki-werkbank`

Empfehlung: `llm-coding-tools`, weil es der Vorgabe folgt und international lesbar ist. Der Ordnerpfad entsprechend.

**Folgen:**
- **GitHub:** Umbenennen leitet Web, Klonen und API weiter. Die Weiterleitung bricht, sobald jemand den alten Namen
  neu vergibt, darum den alten Namen nie wieder verwenden. Remotes in allen Arbeitskopien umstellen.
- **Ordnerpfad:**
  - Claude Code legt Gedächtnis und Sitzungen unter `~/.claude/projects/<pfad-kodiert>/` ab. Ein neuer Pfad bedeutet
    neues Gedächtnis, das alte muss von Hand übertragen werden (Freigabe, `~/`).
  - Worktrees haben absolute Pfade (`git worktree repair` nach dem Umzug).
  - Laufende Sitzungen müssen neu starten.
- **Projekte:** `lesbar_extern` in jeder `projekt.toml`, `herkunft.toml` (`[quelle] name`), Verweise in jeder
  Projekt-CLAUDE.md und in der globalen `~/.claude/CLAUDE.md` (Freigabe, `~/`).
- **`~/.config/claude-tools`:** wird `~/.config/llm-coding-tools`. `normen.py` liest eine Version lang beide Pfade und
  meldet den alten (Enddatum, N08).
- **Tests:** 4 Testdateien nennen den Namen, eine den Config-Pfad. Anpassen ist eine Änderung bestehender Tests (N02)
  und braucht die Zustimmung der Inhaberin. Sie ist im Umbenennungspaket ausdrücklich zu nennen.
- **Öffentliches Repository:** Der neue Name ist neutral. Die Prüfung gegen die Privat-Begriffe läuft weiter.

**Reihenfolge ohne Bruch:**
1. Eine Normversion „Name neutral“: `normen.py` liest Quellname und Config-Pfad aus einer Variablen, beide alten Werte
   gelten weiter. Projekte spielen ein.
2. GitHub-Umbenennung, Remote in claude-tools umstellen.
3. Ordner umziehen, `git worktree repair`, Gedächtnis übertragen (Freigabe), globale CLAUDE.md anpassen (Freigabe).
4. Projekte spielen die nächste Version ein (neuer `lesbar_extern`, `herkunft`); ihre Sitzungen starten neu.
5. Config-Ordner umziehen; nach dem Enddatum entfernt eine Version die alten Werte.

## 4. Stufen (jede für sich nützlich)

| Stufe | Inhalt | Ausstieg möglich |
|---|---|---|
| 0 | SP, DN, RE mergen (laufende Entwürfe zuerst) | – |
| 1 | `AGENTS.md` als einzige Quelle, CK eingeschlossen; neutrale Normtexte; Rollen nach Fähigkeit mit Alias | Z2 teilweise |
| 2 | CI-Workflow und pre-push in der Vorlage; Mindestanforderung an Werkzeuge | **Z2 erreicht** |
| 3 | Adapter: Gemini CLI `BeforeTool`-Hook und `context.fileName`, OpenCode-Rechte, Codex nach Prüfung; Selbsttest je Werkzeug | Z1 für Umsetzung |
| 4 | Orchestrierung ohne App: S13 mit PLAN/Issue-Weg, S07 mit Rolle `pruefende`, QS-Büros mit wählbarem CLI statt `claude -p` | **Z1 erreicht** |
| 5 | Umbenennung nach Abschnitt 3 | – |
| neben 1–4 | /v1-Norm mit Endpunktliste (eigene Normversion, parallel zur Code-Umstellung der Projekte) | – |

## 5. Bereichsleitungen

Für das private Repository der Bereichsleitungen gilt dasselbe:
- Seine CLAUDE.md wird `AGENTS.md` plus dünne Anpassung.
- S13 bekommt den PLAN/Issue-Weg (Stufe 4), die Leitungssitzung kann dann auch ein anderes Werkzeug sein.
- Der Sitzungsablauf der Leitung (Abholen bei Sitzungsbeginn, Weiterleiten mit wörtlichem Zitat) wird werkzeugneutral
  beschrieben.

Die Umsetzung macht die Leitungssitzung selbst nach den Vorlagen aus Stufe 1 und 4.

## 6. Entscheidungen der Inhaberin

1. **Zielfrage:** Z1 („ohne Claude arbeitsfähig“) oder Z2 („Claude Standard, aber austauschbar“)?
2. **Mindestanforderung an Werkzeuge:** Ist „liest AGENTS.md und sperrt vor Shell/Schreiben, plus git-Hooks und CI“
   die Schwelle? Reichen OpenCode mit deklarativen Rechten und agy ohne Hooks dafür nicht aus?
3. **CI-Workflow: entschieden, nein** (Inhaberin 01.01.2027: keine Tests auf oder durch GitHub, N11). Beim Neufassen überall
   „CI“ durch lokale Prüfung ersetzen (`pre-push`, `normen.py merge`). Offen: Branch-Schutz, wo der Tarif ihn erlaubt?
3a. **Rollenerkennung:** R1 (eine Rolle je Werkzeug und Projekt) oder R2 (getrennte Profile je Rolle)?
3b. **Hauptsitzung und Datenschutz:** Welche Anbieter dürfen in Projekten mit gesperrten Pfaden oder Forschungsdaten
    Hauptsitzung sein?
4. **Rollennamen:** `planerin`/`umsetzerin`/`analystin`/`pruefende`/`sucherin` mit einer Version Alias?
5. **/v1-Norm** mit Liste erlaubter Endpunkte je Projekt?
6. **Name:** `llm-coding-tools` oder ein anderer Vorschlag? Umbenennen erst nach Stufe 2 oder gleich?
7. **Freigaben unter `~/`** für Stufe 5: Gedächtnis übertragen, globale CLAUDE.md, Config-Ordner.
8. **Testanpassungen (N02)** für Umbenennung und Rollenschlüssel (rund 20 Testdateien) im jeweiligen Paket?
