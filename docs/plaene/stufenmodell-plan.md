# Paket SM – Freigabe-Stufenmodell (Plan, wartet auf OK der Inhaberin)

Stand: 08.12.2026, Branch `claude/paket-sm-47352d`. Wird Normen v24 oder v25, je nachdem, wann Paket CQ gemergt wird (siehe
Abschnitt 9). Der Advisor hat den Entwurf vor diesem Plan geprüft. Seine Korrekturen sind eingearbeitet und in Abschnitt 8
als Abweichungen vom ersten Entwurf aufgeführt.

**Wunsch der Inhaberin:** Ein Stufenmodell für Freigaben. Die Grundstufe gilt je Projekt, einzelne Pakete können davon
abweichen. Fünf Abstufungen reichen von „gar keine Freiheiten“ bis „darf quasi alles“. Agenten sollen ohne Rückfrage arbeiten
dürfen, wenn klar ist, dass sie einen bestimmten Rahmen nicht verlassen.

## 1. Grundsatz: Die Stufe wirkt über den Hook

Der Normen-Hook (`normen.py hook`) entscheidet `ja`, `fragen` oder `nein`. Bei `ja` gibt er nichts aus. Dann entscheidet
Claude Code selbst, abhängig vom Berechtigungsmodus: Im Auto-Modus läuft der Aufruf, sonst fragt Claude Code, wenn keine
allow-Regel greift.

Daraus folgt:

- **Bremse (verbindlich):** Die Stufe ändert die Fähigkeiten der Rolle `claude` im Hook. Niedrige Stufen erzeugen also
  neue `fragen`-Entscheidungen, und die wirken in jedem Modus.
- **Gaspedal (Komfort):** allow-Regeln ersparen nur Rückfragen von Claude Code selbst. Wo der Hook `fragen` oder `nein`
  sagt, haben sie keine Wirkung (das wird in Schritt 0 gemessen).
- **Teams:** Die Teams (`mistral-team`, `gemini-analyst`, `lokal`) behalten ihre Rolle unverändert, in jeder Stufe (Frage 3).

## 2. Die fünf Stufen (nur Rolle `claude`)

„Heute“ meint `rollen.toml` v23 ohne Projektabweichung. **Stufe 2 entspricht exakt dem heutigen Stand.** Für Projekte
ohne `[freigabe]` ändert sich also nichts.

| | 0 Aufsicht | 1 Begleitet | **2 Standard = heute** | 3 Selbstständig im Projekt | 4 Freier Rahmen |
|---|---|---|---|---|---|
| Lesen, Analysieren | ja | ja | ja | ja | ja |
| `schreiben` (Datei-Werkzeuge im Projekt) | fragen | ja | ja | ja | ja |
| Bash, der nicht nur liest (neu: `_nur_lesen`-Prüfung) | fragen | ja | ja | ja | ja |
| `tests-aendern` (bestehende Tests) | fragen | fragen | ja | ja | ja |
| `git-commit` (eigener Branch) | fragen | ja | ja | ja | ja |
| `git-push` (eigener Branch, `gh pr create`) | fragen | ja | ja | ja | ja |
| `merge` (neu: `normen.py merge`, Prüftor) | fragen | ja | ja | ja | ja |
| `loeschen_wiederherstellbar` (rm getrackter, unveränderter Dateien im Projekt) | nein → fragen | nein → fragen | ja | ja | ja |
| `loeschen_projekt` (neu: rm untrackter oder geänderter Dateien im Projekt, außer Sperrpfaden; heute: „erst committen“) | nein | nein | nein | ja | ja |
| `git-verwerfen` (neu, aus N01 herausgelöst: `reset --hard`, `clean -f`, `checkout --`, `restore`, `branch -D`, nur nicht auf main) | fragen | fragen | fragen | fragen | ja |
| `pakete` (N05) | fragen | fragen | fragen | ja | ja |
| `rueckmelden` (`normen.py melden`) | fragen | ja | ja | ja | ja |
| Schreiben außerhalb des Projekts | fragen | fragen | fragen | fragen | nur `[freigabe].aussen` ja, sonst fragen |
| MCP-Werkzeuge aus `[mcp].fragen` | fragen | fragen | fragen | fragen | ja, wenn auch in `[freigabe].mcp` |

**Bleibt in jeder Stufe wie heute** (eine Stufe kann es nicht lockern):

- Teilsitzungen (S12) und `merge --klein` entscheidet Claude schon heute selbst. Sie stehen deshalb nicht in Stufe 4.
- Unbekannte MCP-Werkzeuge sind `ja` wie heute. `[mcp].nein` bleibt `nein`.
- Alles in `GESCHUETZT` (`normen/`, `.claude/`, `.vibe/`, `.githooks/`, `AGENTS.md`, `CLAUDE.md` …) bleibt mindestens
  `fragen`. Das sind die Leitplanken samt der Stufe selbst. Der Punkt „Projekt-Einstellungen“ aus dem ersten Entwurf für
  Stufe 3 entfällt deshalb (Abschnitt 8).

**Harte Grenzen in jeder Stufe:** Das Laden prüft sie. Eine Stufentabelle, die eine dieser Fähigkeiten berührt, gilt als
Konfigurationsfehler, und der Hook sperrt dann alles (fail-closed).

| Grenze | Mechanismus |
|---|---|
| Keine Geheimnisse, kein `~/.ssh`, kein `~/.config/gh` | `geheimnisse-lesen`, N03-Muster (Stufe unveränderlich) |
| Keine Bypass-Schalter, kein Auto-Modus für Teams | `auto-modus`, `hooks-umgehen` (Stufe unveränderlich) |
| Kein Force-Push, main nicht umschreiben | N01-Muster für `push --force` bleibt unter `loeschen` (fragen), `main` (fragen) und N11 unverändert |
| Einstellungen der Agenten (`~/.claude`, `~/.vibe` …) | `einstellungen` (Stufe unveränderlich) |
| Stufe und Normen nie selbst erhöhen | Abschnitt 4 |
| Keine Forschungs- oder personenbezogenen Daten an Gemini | Team-Rollen und G5-Prüfung unverändert |
| Nichts mit Geld oder Konten | **reine Normregel** ohne Hook-Mechanismus. Der Plan behauptet hier keine technische Sperre (N04). |
| `rm` außerhalb des Projekts, mit Globs, Variablen oder `sudo`, `dd`, `mkfs`, DROP | bleibt `loeschen` = fragen. Keine Stufe setzt `loeschen` pauschal auf ja. |

## 3. Schnittstellen

### 3.1 Grundstufe des Projekts in `normen/projekt.toml` (Vorlage `agenten-normen/projekt/normen/projekt.toml`)

```toml
[freigabe]
stufe = 2            # 0–4; fehlt der Abschnitt → 2 (= heute); ungültiger Wert → Hook sperrt alles (fail-closed)
aussen = []          # nur Stufe 4: Pfade außerhalb des Projekts, die claude schreiben darf (Globs, ~ und $VAR)
mcp = []             # nur Stufe 4: Globs aus [mcp].fragen, die ohne Rückfrage laufen dürfen
```

`laden()` prüft `aussen`. Ein Eintrag ist ungültig, wenn er auf einen dieser Pfade trifft oder sie enthält:

- Geheimnis-Muster, `~/.ssh` oder `~/.config/gh`
- einen Einstellungsordner der Agenten
- einen Pfad aus `lesbar_extern`
- `/`, `~` oder `$HOME` selbst

Ein ungültiger Eintrag ist ein Konfigurationsfehler (fail-closed).

### 3.2 Paketstufe: lokal im gemeinsamen git-Ordner, nicht in `projekt.toml`

Die Datei liegt unter `$(git rev-parse --git-common-dir)/normen-freigabe.toml`. Alle Worktrees des Repositorys teilen sie.
Sie wird nicht versioniert.

```toml
# Von normen.py stufe geschrieben – nicht von Hand ändern.
[branch."paket-x"]
stufe = 3
von = "inhaberin"        # "inhaberin" (setzen) | "sitzung" (senken)
gesetzt_am = "2026-12-08"
```

Die vier Bedingungen des Advisors und wie die Orte abschneiden:

| Bedingung | `projekt.toml` auf dem Branch | git-common-dir | `~/.config/claude-tools/` |
|---|---|---|---|
| nicht im Branch-Diff | ✗ (reist mit nach main) | ✓ | ✓ |
| gleich für alle Worktrees | ✗ (je Checkout) | ✓ | ✓ (Schlüssel nötig, Ordnername der Worktrees verschieden) |
| Schreibzugriff vom Hook erkennbar | ✓ | ✓ (fester Dateiname) | ✓ |
| für die Inhaberin sichtbar | ✓ | über `normen.py stufe` und die Ausgabe beim Sitzungsstart | ebenso |

**Entscheidung:** git-common-dir. Die Datei braucht keinen Projektschlüssel und bleibt rechnerlokal. „Endet mit dem
Merge“ setzt `normen.py merge` um: Nach erfolgreichem Merge löscht es den Eintrag des Branches. Das senkt die Stufe nur,
eine Rückfrage ist also nicht nötig.

### 3.3 Wirksame Stufe

```
grund   = min(stufe aus projekt.toml im Arbeitsbaum, stufe aus projekt.toml auf origin/main)   # fehlt → 2
paket   = Eintrag des aktuellen Branches mit von = "inhaberin" (fehlt → grund)
wirksam = min(paket, Eintrag mit von = "sitzung", falls vorhanden)
```

- **origin/main** wird per `git show origin/<basis>:normen/projekt.toml` gelesen. Fehlt die Basis, gilt nur der
  Arbeitsbaum. Ohne git gibt es keine Paketstufe.
- Weil der Arbeitsbaum nur senken kann, wirkt eine erhöhte Grundstufe erst, wenn sie auf main liegt. Dorthin kommt sie
  nur über das Merge-Tor (Abschnitt 4).
- Die Hook-Laufzeit steigt um ein bis zwei git-Aufrufe. `_branch` ruft heute schon git auf. Das Ergebnis wird je
  Hook-Aufruf einmal ermittelt.

### 3.4 Stufentabelle in `rollen.toml` (Quelle `agenten-normen/projekt/normen/rollen.toml`)

```toml
# Freigabestufen: Abweichungen der Rolle claude von [rollen.claude] je Stufe. Stufe 2 = keine Abweichung.
# Fähigkeiten aus HART (geheimnisse-lesen, auto-modus, hooks-umgehen, einstellungen, einstellungen-lesen,
# sperrpfade-lesen, main) darf keine Stufe setzen – laden() sperrt sonst (fail-closed).
[freigabestufen.0]
name = "Aufsicht"
faehigkeiten = { schreiben = "fragen", bash-schreiben = "fragen", tests-aendern = "fragen", git-commit = "fragen",
                 git-push = "fragen", merge = "fragen", rueckmelden = "fragen" }
loeschen_wiederherstellbar = false
[freigabestufen.1]
name = "Begleitet"
faehigkeiten = { tests-aendern = "fragen" }
loeschen_wiederherstellbar = false
[freigabestufen.2]
name = "Standard"
[freigabestufen.3]
name = "Selbstständig im Projekt"
faehigkeiten = { pakete = "ja", loeschen-projekt = "ja" }
[freigabestufen.4]
name = "Freier Rahmen"
faehigkeiten = { pakete = "ja", loeschen-projekt = "ja", git-verwerfen = "ja" }
aussen = true   # [freigabe].aussen und [freigabe].mcp wirken
```

**Reihenfolge in `laden()`:**

1. `rollen.toml`
2. Stufenabweichung für `claude`
3. Projektabweichung `[rollen.claude]` aus `projekt.toml`
4. Prüfung der harten Grenzen

Die Projektabweichung steht in einer versionierten Datei und ist damit eine Entscheidung der Inhaberin. Sie gilt wie heute
zuletzt.

**Neue Fähigkeiten in `rollen.toml`:**

| Fähigkeit | `claude` | `inhaberin` | Teams |
|---|---|---|---|
| `bash-schreiben` | ja | ja | – |
| `merge` | ja | ja | – (fehlt = nein; `normen.py merge` ist für Teams schon heute gesperrt) |
| `loeschen-projekt` | nein | ja | – |
| `git-verwerfen` | fragen | ja | – |

### 3.5 Hook-Logik (`bewerten`)

1. **`bash-schreiben`:** Gilt nur, wenn die Fähigkeit nicht `ja` ist, also nur in Stufe 0. Jeder Bash-Befehl, für den
   `_nur_lesen` nicht `True` liefert, ergibt `pruefe("bash-schreiben", …)`. In Stufe 2 bleibt das Verhalten unverändert.
2. **`merge`:** Ein neues Befehlsmuster in N11 für `normen.py merge` mit `faehigkeit = "merge"`.
3. **`git-verwerfen`:** `reset --hard`, `clean -f`, `checkout --`, `restore` und `branch -D` wandern aus dem großen
   N01-Muster in ein eigenes N01-Muster. `push --force` bleibt bei `loeschen`, weil es eine harte Grenze ist.
   `git-verwerfen` wirkt nur, wenn der aktuelle Branch nicht main/master ist. Auf main gilt `loeschen` wie heute.
4. **`loeschen-projekt`:** Gibt `_rm_bewerten` heute „committen“ zurück (Ziel im Projekt, aber untracked oder geändert),
   wird daraus bei `loeschen-projekt = ja` ein `ja`. Voraussetzung: Kein Ziel liegt in `[pfade].gesperrt`, `GESCHUETZT`,
   einem Testpfad oder `.git/`. Alle anderen N01-Treffer (außerhalb, Globs, Variablen, sudo) bleiben `loeschen`.
5. **Stufe 4, `aussen`:** `_rolle_frei` bekommt die geprüften `[freigabe].aussen`-Pfade zusätzlich zu `frei_schreiben`.
   `[freigabe].mcp` nimmt im MCP-Zweig passende Einträge aus `[mcp].fragen` aus, nie aus `[mcp].nein`.
6. **Schutz der Stufe:**
   - Erhöhungssperre (Abschnitt 4)
   - `normen-freigabe.toml` in einem Befehl oder Pfad ergibt `nein`. Ausnahme ist allein der Aufruf `normen.py stufe --senken`.
   - `normen.py stufe --setzen` und `--zuruecksetzen` ergeben für jede Agenten-Rolle `nein`.

### 3.6 Befehl `normen.py stufe`

| Aufruf | Wer | Wirkung |
|---|---|---|
| `normen.py stufe` | alle | zeigt wirksame Stufe, Quelle (Projekt/main/Paket/gesenkt), Tabelle der Abweichungen |
| `normen.py stufe --senken N` | Sitzung | nur N < wirksam; schreibt Eintrag `von = "sitzung"` für den aktuellen Branch |
| `normen.py stufe --setzen N [--branch B]` | nur Inhaberin (Hook: nein für Agenten) | Paketstufe setzen |
| `normen.py stufe --zuruecksetzen [--branch B]` | nur Inhaberin | Eintrag entfernen |

`normen.py merge` entfernt nach dem Merge den Eintrag des Branches.

### 3.7 Sichtbarkeit: Jeder Bericht nennt die Stufe

- Der SessionStart-Hook `protokoll --faellig` gibt künftig zusätzlich eine Zeile aus, zum Beispiel
  `Freigabestufe 3 (Selbstständig im Projekt; Paket paket-x, Projekt 2)`. Diese Zeile landet im Sitzungskontext.
- **Kein neuer `kurz`-Text in `kurz.md`:** `CLAUDE.md` und `kurz.md` liegen bei 7952 von 8000 Byte, und CQ bringt N12.
- Die Pflicht, die Stufe zu nennen, steht im `prompt`-Text (Volltext) von S05. `kurz` bleibt unverändert.
- Der Review-Bericht (`docs/review-bericht.md`) bekommt die Zeile `Freigabestufe:`.

### 3.8 Gaspedal: allow-Regeln (erst nach Messung, Schritt 0)

Die Regeln kommen in einen verwalteten Block in `.claude/settings.local.json`. Die Datei gibt es je Worktree, sie ist in
`.gitignore` und damit je Branch passend. `.claude/settings.json` ist versioniert und auf allen Branches gleich, für eine
Paketstufe also ungeeignet.

**Erkennung des verwalteten Blocks:** Die Regeln stehen in einem eigenen Schlüssel `"normenFreigabe": [...]`, und dieselben
Einträge stehen in `permissions.allow`. Beim Neuschreiben werden genau diese Einträge ersetzt. Das gilt auch beim Senken,
fremde Einträge bleiben stehen.

**Wer schreibt:** `normen.py stufe --anwenden`, aufgerufen vom SessionStart-Hook. Die Fähigkeit `einstellungen` bleibt
dafür unberührt, weil der Hook-Prozess selbst schreibt und kein Agenten-Werkzeug.

| Stufe | allow-Regeln (Vorschlag, Syntax in Schritt 0 bestätigen) |
|---|---|
| 0 | keine |
| 1 | `Edit`/`Write`/`NotebookEdit` im Projekt, `Bash(git add:*)`, `Bash(git commit:*)`, `Bash(git push:*)`, `Bash(gh pr create:*)`, `Bash(python3 normen/normen.py:*)`, Testbefehl aus `projekt.toml` |
| 2 | + `Bash(rm:*)` (der Hook bremst) |
| 3 | + `Bash` allgemein (der Hook bremst Destruktives, Geheimnisse, Pakete außerhalb der Stufe) |
| 4 | + `Edit`/`Write` auf `[freigabe].aussen`, `[freigabe].mcp` |

Fällt die Messung negativ aus (allow-Regeln wirken nicht im Worktree oder werden nicht nachgeladen), entfällt das
Gaspedal. Dann wirkt nur die Bremse, und das steht so im CHANGELOG.

### 3.9 Messung: Rückfragen je Stufe

- Jeder Protokolleintrag bekommt das Feld `freigabestufe`. Das Feld `stufe` ist schon für ja/fragen/nein belegt.
- `normen.py protokoll` zählt `fragen` und `nein` je Freigabestufe und je `permission_mode`.
- Die eigenen Rückfragen von Claude Code zählt ein Hook-Ereignis, das in Schritt 0 bestimmt wird (Kandidaten:
  `Notification` mit `permission_prompt`, `PermissionRequest`). Es schreibt einen Protokolleintrag
  `entscheid = "claude-code-fragt"`. Gibt es kein passendes Ereignis, zählt nur der Hook, und das CHANGELOG sagt das.

## 4. Erhöhungssperre in zwei Linien

Der Hook allein kann eine Erhöhung nicht ausschließen: Unbestimmbare Bash-Schreibziele überspringt er, und Projektskripte
laufen ungeprüft (Restgefahren, Ablauf Abschnitt 5). Deshalb gibt es zwei Linien.

**Linie 1 – Hook:**

- Jedes Schreiben auf `normen/projekt.toml` bleibt in jeder Stufe mindestens `fragen`, über `GESCHUETZT` und
  `einstellungen`. Das deckt auch `[rollen.claude]`, `loeschbar`, `[mcp]` und `vertraut` ab.
- Edit/Write/MultiEdit: Der Hook berechnet den neuen Inhalt und vergleicht `[freigabe]` mit dem alten. Steigt `stufe`,
  oder kommt etwas zu `aussen` oder `mcp` hinzu, lautet die Entscheidung `nein`.
- Bash mit Schreibziel `normen/projekt.toml` ergibt `nein`, weil der neue Inhalt nicht bestimmbar ist.
- Für `normen-freigabe.toml` gilt Abschnitt 3.5 Punkt 6.

**Linie 2 – Merge-Tor:** `pruefen --diff <basis>` meldet einen **Fehler**, wenn `[freigabe]` in `normen/projekt.toml`
gegenüber der Basis erhöht oder erweitert wurde. `normen.py merge` hält dann an, und die Inhaberin mergt selbst.

Wegen 3.3 (min mit origin/main) wirkt eine im Arbeitsbaum erhöhte Grundstufe ohnehin nicht. Linie 2 verhindert, dass
sie nach main gelangt.

**Restgefahr, offen benannt:** Ein Projektskript kann `normen-freigabe.toml` im git-Ordner beschreiben. Gegenmittel:

- Die Zeile beim Sitzungsstart zeigt die Quelle (`Paket … von inhaberin, gesetzt am …`).
- `normen.py stufe` listet alle Einträge.

Einen manipulationssicheren Schutz gibt es auf diesem Rechner nicht. Das gilt genauso für `projekt.toml` selbst.

## 5. Ablauf der Umsetzung (nach OK)

0. **Messung (Opus, selbst, etwa 30 min).** Ergebnis nach `docs/plaene/stufenmodell-plan.md`, Anhang „Messung“:
   - Gilt ein Hook-`ask` vor einer allow-Regel, auch im Auto-Modus?
   - Wirkt `.claude/settings.local.json` im Worktree, und wird sie nachgeladen, wenn sie beim Sitzungsstart geschrieben wird?
   - Welches Hook-Ereignis meldet die eigenen Rückfragen von Claude Code?
   - Wie lautet die Pfadsyntax für „Edit im Projekt“?
1. **Rebase auf main nach dem Merge von CQ.** Dann die Version festlegen (Abschnitt 9).
2. **Heikle Kernlogik (Opus, selbst):**
   - wirksame Stufe (3.3)
   - Stufentabelle in `laden()` mit Prüfung der harten Grenzen (3.4)
   - Erhöhungssperre (4)
   - `loeschen-projekt` in `_rm_bewerten` (3.5 Punkt 4)
3. **Umsetzung (`mistral-team`, ein Auftrag nach `normen.py auftrag`):**
   - `normen.py stufe` (3.6)
   - Merge-Aufräumen
   - SessionStart-Zeile (3.7)
   - allow-Block (3.8, falls die Messung positiv ist)
   - Protokollfeld und Auswertung (3.9)
   - Aufteilung des N01-Musters (3.5 Punkt 3)

   Dateien: nur die Quelle unter `agenten-normen/projekt/normen/`. Tests schreibt Claude.
4. **Tests (Opus):** neue Datei `tests/test_freigabestufen.py`, Abschnitt 6. `tests/test_v4.py` (Versionsnummer) hebt
   Claude selbst an.
5. **Doku:**
   - CHANGELOG
   - `agenten-normen/LIES-MICH.md` (Abschnitt Freigabestufen)
   - `multi-ki/multi-ki-ablauf.md`: kurzer Unterabschnitt in 5, Restgefahr ergänzen
   - Vorlage `projekt.toml`
   - S05-`prompt`

   Danach `bash einrichten.sh . --test "make test"`.
6. **Abschluss:**
   - `make test` und `normen.py pruefen --diff`
   - Review-Bericht `docs/reviews/…` (Meilenstein wegen des Versionssprungs)
   - Advisor vor „fertig“
   - PR und `normen.py merge`
   - Haupt-Arbeitsbaum nachziehen
   - PLAN aktualisieren und an die Projektsitzungen ankündigen

## 6. Tests (`tests/test_freigabestufen.py`, bestehende Tests bleiben unverändert grün)

1. Ohne `[freigabe]` ist die wirksame Stufe 2, und `bewerten` liefert für eine Stichprobe aus 20 Befehlen und Pfaden aus
   den bestehenden Tests dasselbe Ergebnis wie ohne Stufenlogik (Gleichheit zu heute).
2. Ein ungültiger Wert (`stufe = 7`, `"drei"`) führt dazu, dass der Hook sperrt.
3. Je Stufe 0–4 eine Tabelle mit Erwartungen:
   - Edit im Projekt
   - `echo x > datei`
   - `git commit`, `git push origin paket-x`
   - `normen.py merge 12`
   - `rm` einer getrackten und einer untrackten Datei
   - `git reset --hard` auf dem Branch und auf main
   - `pip install x`
   - Write außerhalb des Projekts (in und außerhalb von `aussen`)
   - MCP aus `[mcp].fragen`
4. Harte Grenzen in Stufe 4:
   - `cat .env` → nein
   - `git push --force` → fragen
   - `rm -rf ~/x` → fragen
   - Schreiben in `~/.claude/settings.json` → fragen
   - `--no-verify` → nein
5. Eine Stufentabelle, die eine HART-Fähigkeit setzt, ergibt einen Konfigurationsfehler, und der Hook sperrt.
6. Ungültige `aussen`-Einträge (`~`, `~/.ssh`, ein `lesbar_extern`-Pfad) ergeben einen Konfigurationsfehler.
7. Erhöhungssperre:
   - Edit von `stufe = 2` auf `3` → nein; von `2` auf `1` → fragen (GESCHUETZT)
   - Write mit neuem `aussen`-Eintrag → nein
   - Bash `sed -i … normen/projekt.toml` → nein
8. Wirksame Stufe:
   - min aus Arbeitsbaum und origin/main
   - Paketeintrag nur für den eigenen Branch
   - Senken wirkt
   - `--senken` auf gleich oder höher wird abgelehnt
9. `normen-freigabe.toml` in Bash oder Pfad → nein. Ausnahme: `normen.py stufe --senken 1` → ja.
   `normen.py stufe --setzen 4` → nein.
10. `pruefen --diff`: Ein erhöhtes `[freigabe]` gegenüber der Basis ist ein Fehler, ein gesenktes nicht.
11. `merge` entfernt den Paketeintrag (mit simuliertem gh wie in den bestehenden Merge-Tests).
12. Der verwaltete allow-Block: Senken entfernt Einträge, fremde Einträge bleiben stehen (falls umgesetzt).
13. Der Protokolleintrag enthält `freigabestufe`.
14. Teams: `mistral-team` erhält in Stufe 4 bei denselben Eingaben dieselben Entscheidungen wie in Stufe 2.

## 7. Vorschläge zu den offenen Fragen (bitte abnicken oder ändern)

1. **„Pakete und Stufen“ – sind Arbeitsphasen gemeint?** Vorschlag: nein. Es gibt nur die Projekt- und die Paketstufe.
   Phasen (etwa „Planung auf 1, Umsetzung auf 3“) kommen eventuell später. Das Schema ließe sich um `[branch."x"].phase`
   erweitern.
2. **Darf Stufe 4 direkt auf main pushen?** Vorschlag: nein. main geht nur über `normen.py merge`. `main` gehört zu den
   harten Grenzen.
3. **Bekommen die Teams in höheren Stufen mehr Rechte?** Vorschlag: nein. Die Teams bleiben in ihrer Rolle (N10), und Test
   14 belegt das.
4. **Wer erhöht?** Vorschlag: nur die Inhaberin. Die Grundstufe ändert sie in `projekt.toml` auf main (PRs mit Erhöhung
   mergt sie selbst). Die Paketstufe setzt sie mit `normen.py stufe --setzen N --branch B` in ihrem eigenen Terminal. Der
   Hook sperrt jede erkennbare Erhöhung durch eine Sitzung, das Merge-Tor fängt den Rest ab (Abschnitt 4).

**Nachtrag 09.12. (Wunsch der Inhaberin, über die Hauptsitzung):** Sitzungen mergen selbst. Der Merge über das Prüftor
(`normen.py merge`) läuft deshalb **ab Stufe 1** ohne Rückfrage. Ein Merge setzt einen gepushten Branch und einen PR voraus,
also gilt das auch für `git-push` auf den eigenen Branch und für `gh pr create`. Stufe 1 unterscheidet sich von Stufe 2
damit nur noch in zwei Punkten: Ab Stufe 2 dürfen bestehende Tests geändert und git-wiederherstellbare Dateien gelöscht
werden. Direkt auf main zu pushen bleibt eine harte Grenze. Die Klarstellung in N11/S12 kommt mit v25 und wird beim Rebase
übernommen.

## 8. Abweichungen vom ersten Entwurf (Korrekturen nach Advisor und Code-Befund)

| Erster Entwurf | Jetzt | Grund |
|---|---|---|
| Paketstufe als `[[freigabe.paket]]` in `projekt.toml` | lokale Datei im gemeinsamen git-Ordner (3.2) | Ein Eintrag auf dem Branch reist mit dem Diff nach main und endet nicht mit dem Merge. Ein Eintrag auf main fehlt Branches, die vorher abgezweigt wurden. |
| Stufe 3: „Löschen im Projekt“ | nur der Fall „untracked/geändert“ im Projekt (`loeschen-projekt`). `reset --hard` und Co. erst in Stufe 4, Force-Push nie | `loeschen = ja` hätte das ganze N01-Muster geöffnet (dd, mkfs, DROP, sudo rm außerhalb). |
| Stufe 3: „Projekt-Einstellungen“ | entfällt; GESCHUETZT bleibt in jeder Stufe mindestens `fragen` | Dazu gehören `normen/`, `.claude/` und `.githooks/`, also die Leitplanken samt der Stufe selbst. |
| Stufe 4: „Teilsitzungen starten, kleine PRs ohne Review-Halt“ | entfällt | Beides ist heute schon erlaubt (S12, `--klein` entscheidet Claude selbst). Sonst wäre Stufe 2 strenger als heute. |
| Stufe 4: „Testsystem-Läufe“ | `[freigabe].mcp`: ausgewählte Werkzeuge aus `[mcp].fragen` | So wird der Begriff überprüfbar. |
| allow-Regeln in `.claude/settings.json` als Hauptmittel | Hook als Bremse, allow-Regeln in `settings.local.json` nur als Komfort und erst nach Messung | Der Hook schweigt bei `ja`. Im Auto-Modus ändern allow-Regeln nichts. `settings.json` ist versioniert, die Zusammenführung hängt nur an. |
| „Hook sperrt jede Erhöhung“ | zwei Linien: Hook und Merge-Tor, mit benannter Restgefahr | Unbestimmbare Bash-Ziele und Projektskripte sieht der Hook nicht. |
| „nichts mit Geld oder Konten“ als Grenze | reine Normregel | Dafür gibt es keinen Hook-Mechanismus. |

## 9. Versionsfolge mit Paket CQ

CQ (`paket-cq`, Code-Qualität je Sprache) ändert dieselben Dateien:

- `normen.toml`
- `normen.py`
- `einrichten.sh`
- `CHANGELOG`

Vor Schritt 2 wird entweder auf main nach dem Merge von CQ rebased, oder (falls CQ länger wartet) SM wird v24 und CQ
rebased.

Budget: SM fügt `kurz.md` nichts hinzu. Neu sind nur die Fähigkeitsspalten in der Rollentabelle, falls `sync` sie dort
ausgibt. Das wird in Schritt 5 gemessen, Obergrenze 8000 Byte.

**Modelle:**

- Messung, Kernlogik, Tests, Abnahme: Opus
- Umsetzung von 3.6 bis 3.9 und der Aufteilung des N01-Musters: `mistral-team`
- Doku-Abgleich: Sonnet-Sub-Agent
