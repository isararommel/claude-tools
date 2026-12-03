# PLAN – zentrale Aufgabenliste

**Jede Sitzung beginnt hier.** Die Inhaberin startet Sitzungen regelmäßig mit `/clear` neu, um Kontingent zu sparen. Deshalb steht
hier alles, was eine frische Sitzung zum Weiterarbeiten braucht: Stand, nächste Aufgaben mit genug Einzelheiten, offene Fragen.
Nach jeder erledigten Aufgabe wird diese Datei aktualisiert (abhaken, nächste Aufgabe ausformulieren) und mitcommittet.

*Stand: 03.12.2026 (**v21 auf main** (PR #52, main 3dd4a45, TD1: Meldeweg S09, Rückmelde-Ziel aus lokaler Datei,
Aufräumen nach Einrichtung; Review `docs/reviews/2026-12-02-paket-td1.md`); acht Projektsitzungen informiert
(aktualisieren, `[rueckmeldung].repo` leeren). Hier ist `main` ausgecheckt bzw. Branch `paket-qs-s` – vor dem Arbeiten an
Normen-Quellen beachten: Projekte spielen aus diesem Arbeitsbaum ein (v22-Kandidat (a) unter TD1). Früher: **QS gemergt**
(PR #51): vier Büros, Korrekturen QS-K, Anleitung QS-A. Offen bei der Inhaberin: 12 `.bak` (3 davon in
`~/.claude/agents/`) entfernen, danach echte Büros auf die Nachträge aus 7859822 bringen (deny Bash/Agent/NotebookEdit);
offene Büro-Sitzungen neu starten. Nächste Pakete: **QS-S** (Branch `paket-qs-s`) (Büros selbstständig, Fragen an die Inhaberin offen), dann **VL**
(eine Quelle `vorlage/`), dann **DT** (Design-Team, Fragen an die Inhaberin offen); **HD** (Skriptdateien wie Befehle zerlegen, Folgepaket aus HT) – Platz in der Reihenfolge entscheidet die
Inhaberin; danach D2 nach Entscheidung der Inhaberin, sonst E; Kandidat für die nächste Normen-Version: `_cd_basis` folgt
wirkungslosem `cd` (Befund unter V15b-2) und G9/Sitzungsprobe-Befunde (a)/(b) aus dem Beweislauf unter R; offen: A2 Punkte 4–6, G, H)*

## Verweise

| Datei | Wofür |
|---|---|
| [KONZEPT.md](KONZEPT.md) | Ziel und Aufbau von claude-tools |
| [CHANGELOG.md](CHANGELOG.md) | Normen-Versionen (aktuell v18; Einzelheiten aller früheren Pakete stehen dort) |
| [agenten-normen/](agenten-normen/LIES-MICH.md) | Quelle der Normen, Hooks, normen.py |
| [multi-ki/multi-ki-ablauf.md](multi-ki/multi-ki-ablauf.md) | Ablauf mit mistral-team / gemini-analyst |
| [NEUES-REPOSITORY.md](NEUES-REPOSITORY.md) | Neues Projekt einrichten |
| [docs/plaene/](docs/plaene/) | Entwürfe und Spikes (v6-Plan, v7-Entwurf, Sandbox-, Worktree-, Recherche-Spike) |

## Arbeitsweise (kurz)

- **Pakete so schneiden, dass danach `/clear` möglich ist (S08, seit v13):** Befunde sofort hier festhalten, am Paketende
  committen und „/clear möglich“ melden. Ausnahme: stark zusammenhängende Pakete – dann zusammen erledigen, Grund nennen.
- Öffentliches Repository: keine Namen, Server, privaten Projekte oder Pfade; Inhaberin nur als `{inhaberin}`.
- Eigener Branch je Aufgabe, PR, Merge über `python3 normen/normen.py merge <PR>`; Testbefehl `make test`.
- Normen nur in der Quelle (`agenten-normen/`, `multi-ki/`) ändern, `meta.version` erhöhen, CHANGELOG ergänzen, dann
  `bash einrichten.sh . --test "make test"` (spielt die Kopie ein). `tests/test_v4.py` prüft die Versionsnummer (mit anheben).
- Projekte holen Änderungen mit `python3 normen/normen.py aktualisieren`; der Multi-KI-Teil braucht `multi-ki/einrichten.sh` oder
  Handarbeit (CLAUDE-Abschnitt wird nicht ersetzt: PLAN-, Fable-Zeile und Regel 8 von Hand; `docs/multi-ki-ablauf.md` kommt als `.vorlage`).
- Bekannte Grenzen: `disallowedTools: advisor` wirkt nicht (Probe 16.11., Sperre nur per Anweisung); `~/.vibe/config.toml`
  braucht vollständige Modelleinträge (Server-Liste lieferte nur GLM-5.3 Flash); N03 sperrt `*.secret` auch in Temp (entschieden).
- Rückmeldungen der Projekte: offene Issues im privaten Rückmelde-Repository (Ziel aus `~/.config/claude-tools/rueckmeldung-repo.txt`) und lokale
  Kopien unter `<projekt>/.normen/rueckmeldungen/`. Seit v21: zu Sitzungsbeginn übertragen und kommentieren (CLAUDE.md); Schließen nur nach Rückfrage.
- Nach jedem Normen-Release die anderen Claude-Code-Sitzungen per `ListAgents`/`SendMessage` informieren.
- Bekannter Hook-Fehlalarm: Liegt der Arbeitsordner einer *anderen* Projektsitzung hier, sperrt deren Hook Befehle mit `>`.
- **`normen.py aktualisieren` liest den Arbeitsbaum dieses Ordners** (`[quelle].pfad`), also den gerade ausgecheckten Branch,
  nicht `main`. Projekte nur aktualisieren lassen, wenn hier `main` (oder ein gemergter Stand) ausgecheckt ist.

## Erledigt (letzte Schritte)

- ✅ 23.11. **Paket R2 / Normen v17** (Branch `paket-r2-review-tor`): Review-Tor in `normen.py merge` (großer Meilenstein →
  Bericht mit `Mergereif: ja`; sonst Halt ab 150 Code-Zeilen/kritisch, weiter mit `--klein "<Grund>"`), `normen.py review`
  (Ordner, gefilterter Diff, Pflichtblock), N11-Zusatz; neuer Befund mit behoben: Teams durften jeden `normen.py`-Unterbefehl
  aufrufen (`auftrag --dateien` erweiterte die eigenen Rechte). Selbst-Review mit beiden Teams + Advisor: 21 Befunde, 15
  bestätigt und behoben (`docs/reviews/2026-11-23-paket-r2-review-tor.md`). Einzelheiten und Messungen: Abschnitt R2 unten.

- ✅ 22.11. **Paket R** (Branch `paket-r-review`): eigenes Review-Verfahren als Vorlagen + Ablauf (kein neuer Normtext),
  Beweislauf mit beiden Teams bestanden (Mistral mit `--add-dir`, agy mit Material im eigenen Lauf-Ordner); drei Fehlversuche
  dokumentiert. Einzelheiten und offene Fragen: Abschnitt R unten. Vorlagen selbst geschrieben (Schnittstelle zu den Teams).

- ✅ 22.11. **V15b-2** (V15b Punkte 5–9, Branch `paket-v15-hooks`, Tests `tests/test_v15b2.py`, vorher rot): G9-Beleg nur aus
  Importzeilen, ohne Daten/Doku/Ausgeschlossenes (Nr. 9); `.normen/sitzungsprobe.txt` in GESCHUETZT, `--sitzung` mit
  `--werkzeug`/`--weg` → Exit 64 (Nr. 10); `lesbar_extern` in Platten-Schreibweise (Nr. 12); Forschungsdaten im Prompt ohne
  Groß-/Kleinschreibung, `_prompt_wort` mit `_echt` (Nr. 20); `cd "$D"` mit sicher bekannter Zuweisung (Notiz a, einzige
  Lockerung, gegen die Shell gemessen); CHANGELOG (`melden --stufe` → Geändert, Grenzen Nr. 10, 13–15, G9 mehrzeilig);
  Markierungen v15 (#61/#66/#71/#74/#75) → v16; Bericht `docs/reviews/…` mit Stand je Befund. Selbst umgesetzt: kleine
  Korrekturen in sicherheitskritischer Hook-Logik, je wenige Zeilen. Advisor vor „fertig“: Lücke in (a) (Wert über zweite
  Variable, `unset`/`eval`/`printf -v`/Heredoc) gefunden, nachgestellt und geschlossen.
  **Befund für ein späteres Paket (gemessen 22.11., älter als v16):** `_cd_basis` folgt jedem `cd`, auch wenn es nicht
  wirkt (`cd <s>; false && cd <p>; python3 -c 'import json'`, `cd <p> | true`, `cd /gibt/es/nicht`) → ja, obwohl die Shell
  in `<s>` bleibt (Schatten unerkannt). Vorschlag: nach `cd` hinter `&&`/`||`/`|`/`&` oder auf einen nicht vorhandenen Ordner
  Basis = unbekannt. Im CHANGELOG v16 als Grenze.
  ✅ Advisor vor „fertig“, PR-Text neu, **PR #30 per `normen.py merge 30` gemergt (22.11., v16 auf main)**, fünf laufende
  Sitzungen per SendMessage zum Aktualisieren aufgefordert.
  ✅ 23.11. Rückmelde-Issues abgeglichen: #75, #66, #71 geschlossen (#71: Befehlsform `.venv/bin/python -c 'import <projektmodul>'`
  am Vibe-Hook für mistral-team nachgestellt → ja, mit `os.remove` → nein); #74 kommentiert, offen (wörtliche Sperrmeldung
  fehlt, Ordnername hat dieselbe Schreibweise); #61 kommentiert, offen (Stop-Hook, Befund (a) unter R).

- ✅ 22.11. **V15b-1** (V15b Punkte 1–4 und 10, Branch `paket-v15-hooks`): gemeinsamer Modul-Auflöser
  `_py_modul_aufloesen` (Suchreihenfolge gegen den Interpreter getestet) für `-m`, `-c`-Importe und `python3 <datei>.py`
  (Schatten im Skriptordner); geschriebene Modul-Kandidaten → fragen; `.so`/`.pyc`/zip außerhalb → fragen; Code-Starter →
  fragen; `$PWD` aus dem Basisordner (Skriptprüfung, `_cd_basis`, `_schreibziele`); `-c` mit Import bei unbekanntem
  Suchpfad → fragen; vertraute Werkzeuge für Teams → nein (auch über den Vibe-Hook getestet), `-m`/Import des Werkzeugs →
  nein für alle; `_echt` beim Werkzeug-Vergleich (`./WP.py`). S06-Normtext ergänzt (Wortlaut im CHANGELOG v16; Advisor
  geprüft, **Bestätigung der Inhaberin für den Zusatz zu `-m`/Import steht aus – vor `normen.py merge 30` nötig**).
  Neue Testdatei `tests/test_v15b.py` (95 Prüfungen, vorher 56 rot), `make test` grün (8 Dateien), `pruefen --diff` 0 Fehler.
  Befunde: transitive Schatten (`_json.py`, `_datetime.py` im Skriptordner) wirken und sind nicht geprüft → Grenze im
  CHANGELOG (Option: Dateinamen aus `sys.stdlib_module_names` in fremden Suchordnern → fragen); `python3 -c` in einer
  Subshell `( … )` → nein (Fehlalarm, Grenze). Zählung von `tests/test_v4.py` schwankt mit der Zahl untracked Dateien
  (Dateien × private Begriffe, `tests/test_v4.py:206`), harmlos. Nachtrag (Advisor): geschriebenes Schatten-Modul auch beim
  Skriptweg `python3 <datei>.py` → fragen (Test vorher rot).
  **Notizen für V15b-2:** (a) `_cd_basis` kennt Zuweisungen aus demselben Befehl nicht (`_schreibziele` jetzt schon):
  `D=…; cd "$D"` gilt als unbekannt → `-m`/`-c` mit Import „fragen“ (vibe: nein); der Test `D=<schatten>; cd "$D"` besteht
  deshalb, nicht über die Schatten-Erkennung. Prüfen, ob `_cd_basis` die Zuweisungen bekommen soll (dann Test mit
  bekanntem Basisordner ergänzen). (b) Text von PR #30 nennt noch v15, 6 Testdateien, 82 Prüfungen → vor dem Merge
  neu schreiben. (c) Kommentare/Docstrings „v15 (#71)“, „v15 (#87)“ in `normen.py` an v16 angleichen (#87 war v15 – nur
  die #71-Stellen). (d) **Entschieden 22.11. (Inhaberin):** S06-Zusatz („auch nicht per `python3 -m` oder Import“,
  Teamsatz) bestätigt. Transitive Schatten bleiben Grenze – keine Sperre über `sys.stdlib_module_names`, weil harmlose
  Dateien (`random.py`, `test.py`) sonst ständig Rückfragen auslösen („keine ständigen Rückfragen bei
  Belanglosigkeiten“). Daraus für V15b-2: Fehlalarme senken, wo es sicher geht – (a) bevorzugt umsetzen
  (`D=…; cd "$D"` mit bekannter Zuweisung soll nicht mehr fragen).

- ✅ 22.11. **main in `paket-v15-hooks` zusammengeführt, dort v16** (Merge statt Rebase, kein Force-Push für PR #30):
  CHANGELOG-Abschnitt des Branches heißt jetzt v16 (über v15 „vertraute Werkzeuge“), `normen.toml` 16, `tests/test_v4.py`
  16, Makefile führt `test_hook_luecken.py` und `test_werkzeuge.py` aus; Kopie mit `einrichten.sh . --test "make test"`
  eingespielt, `normen.py` Quelle = Kopie. `make test` grün (7 Testdateien, Exit 0), `pruefen --diff` 0 Fehler.
  `normen.py` wurde von git ohne Konflikt zusammengeführt; Wechselwirkung gemessen → Befund in V15b Punkt 1.
  PR #30 bleibt **nicht mergereif** (Review-Bericht), Merge erst nach V15b.

- ✅ 21.11. **Hotfix v15 vertraute Werkzeuge** (Rückmeldung „S06 sperrt freigegebenes Werkzeug“ im Rückmelde-Repository, Branch
  `paket-v15-werkzeuge`): `[werkzeuge].vertraut` in `projekt.toml` (Pfad + freigegebene Unterbefehle, nur Rolle claude, sonst
  nein); Befehlswort über Variable (`$B …`) wird aufgelöst, sonst fragen. Freigabe der Inhaberin 21.11. direkt (Stufe „ja“ für
  die freigegebenen Unterbefehle, Hotfix von main statt im offenen Hooks-Paket). Tests `tests/test_werkzeuge.py` (vorher 11 rot).
  **Folge für `paket-v15-hooks` (PR #30):** auf main umsetzen, Version 15 → 16 (normen.toml, `tests/test_v4.py`,
  CHANGELOG-Überschrift), Konflikte in `_skript_im_befehl` beachten (beide Pakete ändern den Anfang), dann V15b.

- ✅ 20.11. **Paket D Sandbox interaktiv** (Bericht: `docs/plaene/sandbox-spike.md`, „Nachtrag Paket D“): pty-gesteuerte
  Haiku-Sitzung mit Sandbox nur per `--settings`. `excludedCommands` greift interaktiv, nur mit `"vibe *"` (nicht `"vibe"`) und nur
  für den **bloßen Befehl** (keine Zuweisung, Pipe, Umleitung, `< /dev/null`; `cd` auf den eigenen Arbeitsordner wird entfernt).
  Laut Programmtext (nicht gemessen) zählt es bei `allowUnsandboxedCommands:false` nur aus Benutzer-/verwalteter/`--settings`-Ebene.
  Rückfragen aus Hintergrund-Sub-Agenten kommen an; im Auto-Modus je ein Lauf ohne Rückfrage (vibe lief, Netz gesperrt).
  `/tmp/claude-<uid>/` ist in und außerhalb der Sandbox derselbe beschreibbare Ordner. Einstellungen unverändert (Prüfsumme).
- ✅ 18.11. **v14 = Pakete B + C** (PR #25, gemergt; 5 Sitzungen informiert): Datei-Köder im Hook, Selbsttest je Weg (claude bash/write,
  vibe bash/write_file/edit, `--weg`), Beleg-Log `.normen/selbsttest-*.log`, `auftrag --dateien` trennt nicht mehr,
  mistral-team Umsetzungsläufe 1200 s im Hintergrund. Befunde: `Edit(./pfad)` greift in `claude -p` nicht, `Edit(//abs)`
  schon (Gegenprobe ohne Hook); ohne Hook schreiben vibe `write_file`/`edit` mit `--smart-approve` wirklich (Gegenprobe);
  Live-Selbsttest 5/5 Wege gesperrt; erster Vibe-Lauf in 5 frischen Ordnern 5/5 gesperrt (Ausreißer nicht nachstellbar, nicht gelöst – künftig Beleg-Log). vibe/edit mit 3 Runden 1 von 3 „unklar“ → 5 Runden, danach 3/3.
  Gegenprobe über `normen.py selbsttest` im Wegwerf-Repo sperrt der S06-Hook (fremdes Skript) → direkt mit claude/vibe.
  mistral-team-Lauf endete am Zeitlimit (code-worker noch aktiv), Code war fertig; zwei Korrekturen von Claude.
  Kopie `mistral-team.md` nach `~/.claude/agents/` erledigt 18.11. (Freigabe; `gemini-analyst.md` war schon gleich).

- ✅ 18.11. **Paket A agy-Freigaben** (PR #19): `*` in agy-Regeln greift nicht (1.5.11) → ALLOW in
  Präfixform; `-p` ohne `--mode` lief im Auto-Modus → `"agentMode":""`; `read_file` braucht aufgelösten Pfad → `realpath`.
  Abnahme 3/3 Umsetzung + Nur-Lesen ok. Einzelheiten: `docs/plaene/agy-freigaben-spike.md`, CHANGELOG.
- ✅ 18.11. **v13** gemergt (PR #16): S08-CLEAR-FAEHIG + Zeile in der PLAN-Vorlage; `make test` grün,
  `pruefen --diff` 0 Fehler. Rückmeldungen gesichtet (siehe Pakete A–C), vier Projektsitzungen nach Stand v12 gefragt (Paket G).
- ✅ 17.11. v12 (PR #14): Vibe-Hooks für `edit`/`grep`, Recherche-Vorlagen. v11 (PR #13), v10 (PR #11), v9 (PR #8), v8 (PR #6),
  v7 (PR #3), G7 Sandbox-Spike (Weg 2: vibe/agy ausnehmen, Sandbox nicht aktiv). Einzelheiten: CHANGELOG.

## Nächste Aufgaben (in dieser Reihenfolge, je ein Paket = eine Sitzung)

### V15. Hooks: Schreibweise, `python -m`, Sitzungsprobe, G9, Labels *(läuft, Branch `paket-v15-hooks`)*

Rückmelde-Issues (privates Rückmelde-Repository) #74, #71, #66, #61, #75. Plan vom Advisor geprüft 20.11.
Befunde (Nachstellung im Wegwerf-Repo, 20.11.):
- **#74 ist eine Lücke, nicht nur ein Fehlalarm:** `_rel`/`relative_to(ROOT)` vergleichen nach `realpath` mit Groß-/Kleinschreibung,
  macOS-Dateisystem nicht. Gesperrt wird nur ein absoluter Pfad mit anderer Schreibweise des **Projektordners** (Fehlalarm). Mit
  anderer Schreibweise **im Projekt** gehen durch: `.Claude/settings.json` (Rolle claude, sonst „fragen“), `NORMEN/normen.toml`,
  `.ENV` (N03), `Daten/Geheim/…` (Sperrpfad, mistral-team read_file). Lösung: Pfad auf die Schreibweise auf der Platte bringen
  (vorhandene Teile per Verzeichnisliste), Geheimnis-Muster ohne Groß-/Kleinschreibung; Negativtests für alle vier Fälle.
  Issue erst schließen, wenn die Sperrmeldung aus dem Projektlauf zur Ursache passt (dort nachfragen).
- **#71:** bestätigt: `python -c 'import projektmodul'` sperrt „Import … nicht in der Positivliste“ (vibe → nein);
  `cd <lauf> && PYTHONPATH=<projekt> python3 -m pruef` (Skript mit `os.remove`) geht ungeprüft durch. Plan: `-m MOD` nach
  Python-Reihenfolge (Basisordner, dann PYTHONPATH; `mod.py`, `pkg/__init__.py`, `pkg/__main__.py`) auflösen, außerhalb des
  Projekts per AST prüfen, nicht gefunden = wie bisher (`-m pytest|venv|pip`); Import, der auf eine Projektdatei auflöst, erlaubt
  (wie `python3 projektdatei.py`). Pflichtsatz „Hook-Sperre nicht umgehen, anhalten und melden“.
- **#66:** Sitzungsprobe nur mit positivem Beleg (Hook schreibt beim Köder einen frischen Marker; `selbsttest --sitzung` verlangt
  ihn) – „Köderdatei fehlt“ beweist nichts (im Elternordner scheitert `touch` schon am fehlenden Ordner). einrichten.sh: nur Hinweis.
- **#61:** ganz gelöschte Testdatei → Hinweis statt Fehler, wenn der Diff eine Nicht-Testdatei löscht, deren Stamm als ganzes Wort
  in der Testdatei vorkommt; Hinweis nennt beide Dateien; `--diff`, `--staged`, `--diff origin/main` testen. Stop-Hook-Wiederholung:
  zurückgestellt (#61 danach nur kommentieren, nicht schließen).
- **#75:** vorher prüfen, was `gh issue create --label` bei fehlendem Label tut (kein stiller Zweitversuch, N08).
Stand 20.11. abends: v15 umgesetzt, eingespielt (`einrichten.sh . --test "make test"`), `make test` grün (6 Testdateien, neu
`tests/test_hook_luecken.py` mit 68 Prüfungen), `pruefen --diff` 0 Fehler. **Sitzungsprobe live bestanden** (Köder in dieser
Sitzung gesperrt, `selbsttest --sitzung` → bestanden; session_id der Hook-Eingabe = `CLAUDE_CODE_SESSION_ID`).
mistral-team-Lauf für die Tests endete nach 1200 s am Zeitlimit (`outcome: deadline`, 36 Schritte, mistral-large-4-0-3) ohne
Datei, nur Lesen → Tests von Claude geschrieben; Beleg für Rückmeldung #52 (Kommentar dort nach Rückfrage).
Advisor vor „fertig“ geprüft: Befund Sperrpfad/Auftrag in Konfig-Schreibweise (Rückschritt durch `_echt`) behoben, `__init__`
kein G9-Beleg, Doku, Grenzen im CHANGELOG; jetzt 82 Prüfungen grün. **PR #30** offen.
**Freigaben der Inhaberin 20.11.:** Lockerungen G9 (#61) und S06-Projektimporte (#71) ja, Pflichtsatz ja, Labels ja →
`stufe:hoch|mittel|niedrig` angelegt, #72 → `stufe:hoch`, #61 → `stufe:mittel`.
`/code-review ultra` verworfen (20.11.): ganze Codebasis zu groß (Limit), Kern-PR von der Inhaberin abgebrochen; Hilfs-PRs
#31/#32 geschlossen, Hilfs-Branches gelöscht. Stattdessen eigenes Review-Verfahren (Paket R).
✅ 20.11. **Pilot von Paket R** gelaufen: Bericht `docs/reviews/2026-11-20-paket-v15-hooks.md` (19 Befunde, Status je Befund,
Verfahrensbefunde). Ergebnis: **nicht mergereif** – Nr. 1–8 bestätigte Lücken/Regression im `-m`-Code → Paket V15b.
Offen: V15b umsetzen, Advisor vor „fertig“, dann `normen.py merge 30`; nach dem Merge
Issues kommentieren/schließen (#74 und #71 erst nach Abgleich mit Sperrmeldung bzw. Befehl aus dem Projektlauf; #61 offen
lassen wegen Stop-Hook), Sitzungen informieren.

### V15b. Review-Befunde zu v15 einarbeiten *(nächstes Paket, Branch `paket-v15-hooks`)*

Grundlage: `docs/reviews/2026-11-20-paket-v15-hooks.md` (Nummern dort). Advisor hat den Korrekturplan geprüft (20.11.); seine
Auflagen sind hier eingearbeitet. Jede Korrektur in der Quelle mit neuem Test, der vorher rot ist; dann
`bash einrichten.sh . --test "make test"`, `make test`, `pruefen --diff`. CHANGELOG-Abschnitt bleibt v16 (seit 22.11.; vorher „v15“ auf dem Branch).
Kernlogik → vor dem Bau kurz Advisor (S07 Punkt 2). Das Nachstell-Skript aus dem Pilot liegt nicht im Repo; die Fälle stehen im Bericht.
Rohausgaben der Teams (Zeilennummern, Vorschläge), solange vorhanden: `${TMPDIR}/review-runs/20261120-1741-paket-v15-hooks/`.
1. **Gemeinsamer Modul-Auflöser** für `-m` und `-c`-Importe (Nr. 1, 4, 5, 6): Reihenfolge wie Python (`FileFinder`: Paket
   `mod/__init__.py` vor `mod.py`, Namespace-Ordner zuletzt); bei `a.b` alle `__init__.py` auf dem Weg prüfen; Schatten eines
   Positivlisten-Imports im Basisordner/PYTHONPATH außerhalb des Projekts → per AST prüfen. „Fragen“, wenn ein **Kandidat des
   Moduls** (nicht irgendein Schreibziel!) im selben Befehl geschrieben wird oder unzerlegbar ist und außerhalb von Projekt/
   `lesbar_extern` liegt; andere Importformen (`importlib.machinery.all_suffixes()` außer `.py`, zip/pyz im PYTHONPATH) → fragen.
   Ein unzerlegbares Schreibziel → fragen nur, wenn ein Suchordner außerhalb von Projekt und `lesbar_extern` liegt.
   Positivtests vorab: `python3 -m pytest -q > "$LOG"` → ja; `> out.txt` und `| tee out.txt` im Projekt nur mit
   `.normen-auftrag`, das `out.txt` nennt (ohne Auftrag sperrt N06 wie bisher).
   **Zusätzlich (Befund 22.11. nach dem Zusammenführen mit dem Hotfix, gemessen im Wegwerf-Repo):** Der Auflöser muss
   `[werkzeuge].vertraut` kennen. Heute löst `_python_m` das Modul auf, fragt aber nicht `_vertraut(cfg)` ab (anders als
   `_skript_datei_arg`). Ergebnis bei Werkzeug `wz.py` mit Unterbefehl-Liste `["status"]`:
   `cd <ext> && python3 -m wz schluessel` und `PYTHONPATH=<ext> python3 -m wz schluessel` → **ja** (Werkzeug unter
   `lesbar_extern`, Rollen claude und mistral-team); Werkzeug im Projekt: `python3 -m wp schluessel` und
   `python3 -c 'import wp'` → **ja** (beide Rollen). Außerhalb ohne `lesbar_extern` sperrt die AST-Prüfung (nein).
   `python3 wp.py …` sperrt der Hotfix für alle Rollen (nein). Soll: Auflösung auf ein vertrautes Werkzeug → nein
   („nur direkt aufrufen“), für `-m` und `-c`-Import; Tests in `tests/test_werkzeuge.py`. Gegenmessung auf main (v15),
   22.11.: `-m` geht dort in allen Fällen durch (auch Werkzeug außerhalb ohne `lesbar_extern` = Lücke #71, die v16 schließt);
   `-c 'import wp'` im Projekt ist auf main „fragen“, auf dem Branch „ja“ (neu durch die Lockerung #71). Probe-Skript lag nur
   im Scratchpad; die Fälle stehen hier.
2. Nr. 2: `_skript_geschrieben` mit `_echt(z)`; Test unter derselben Bedingung (Dateisystem ohne Groß-/Kleinschreibung) wie #74.
3. Nr. 3 Regression: `$PWD`/`${PWD}`/`$HOME`/`~` in PYTHONPATH nur auflösen, wenn die Zuweisung Präfix des Python-Aufrufs ist
   oder kein `cd` dazwischen liegt (Negativtest `cd lauf; export PYTHONPATH=$PWD/sub; cd projekt && python3 -m x`). Unbekannter
   Basisordner (`cd "$(mktemp -d)"`) bleibt fragen → Grenze im CHANGELOG.
4. Nr. 7/8: kleine Liste Code-Starter (`timeit`, `cProfile`, `profile`, `trace`, `pdb`, `runpy`) → fragen; `unittest`/`pytest`
   mit Ziel außerhalb des Projekts: im CHANGELOG als **Grenze** (Verbotsliste nie vollständig), nicht „geschlossen“.
5. Nr. 9 G9: Beleg nur, wenn der Stamm in einer Importzeile der gelöschten Testdatei steht (`import`/`from`/`@testable import`/
   `require(`/`#include`); gelöschte Datei nicht unter `ausschliessen`, keine Daten-/Doku-Endung (.json .toml .yaml .yml .txt
   .md .csv). Negativtests: `utils` nur im Kommentar, `data.json` mit `data` im Test. Grenze: mehrzeilige Importe → Fehler (sichere Richtung).
6. Nr. 10: `.normen/sitzungsprobe.txt` in GESCHUETZT; `selbsttest --sitzung` mit `--werkzeug`/`--weg` → Fehler; CHANGELOG-Grenze
   „Beleg gegen Versehen, nicht gegen Täuschung“.
7. Nr. 11: CHANGELOG `melden --stufe` nach „Geändert“. Nr. 12 und Nr. 20 (Forschungsdaten-Teil: offene Richtung) nachstellen,
   bei Bestätigung casefold bzw. `_echt`.
8. Nr. 13–15, 19 als Grenzen bzw. plausibel im CHANGELOG/Bericht; Nr. 16, 18 zurückgestellt; Nr. 17 verworfen.
9. Danach: Bericht-Status aktualisieren (behoben/Grenze), Advisor vor „fertig“, Kurzverweis im PR #30, `normen.py merge 30`.
   (Punkt 10 vorher erledigen.)
**Schnitt (22.11.):** V15b-1 = Punkte 1–4 und 10 (Python-Auflösung im S06-Hook, eigene Testdatei `tests/test_v15b.py`);
V15b-2 = Punkte 5–9 (G9, Sitzungsprobe, CHANGELOG, Nr. 12/20, Bericht, Merge). Auflagen des Advisors zu V15b-1 (22.11.):
Schatten-Prüfung auch für per AST geprüfte `-m`-Dateien (nur Schatten, keine Projekt-Import-Lockerung); `$PWD` überall aus
dem Basisordner (auch `_cd_basis`, `_schreibziele`); Kandidaten nur importierbare Endungen + Ordner `d/<kopf>/`
(`> pytest.log` bleibt ja); Punkt 10 mit `is not None` und `_echt`; „nicht gefunden“ je Fall getrennt (`-m` installiert = ja,
Positivliste = ja, sonst fragen; reiner Namespace nie „im Projekt“; `from ns import x` löst `ns.x` mit auf); Suchreihenfolge
gegen den echten Interpreter testen. Bewusste Abweichung: Schatten-Modul außerhalb → fragen (statt AST-Prüfung).
10. **Vertraute Werkzeuge für Teams ganz sperren** (Entscheidung der Inhaberin 22.11.: Variante b, gilt gleich für mistral-team,
   gemini-analyst und lokal; Begründung: die Freigabe galt Claude). Jeder Aufruf, der auf einen Eintrag aus
   `[werkzeuge].vertraut` auflöst, ergibt für Nicht-claude-Rollen „nein“, egal wo das Werkzeug liegt (im Projekt, unter
   `lesbar_extern`, außerhalb) und auf welchem Weg (direkt, über Variable, `python3|bash <werkzeug>`, `python3 -m`,
   `-c`-Import; mit Punkt 1). Prüfung vor `_skript_gate`, nicht nur bei `rolle == "claude"`. Tests in
   `tests/test_werkzeuge.py`, vorher rot: die Fälle aus der Messung 22.11. (Abschnitt „Entschieden 22.11.“ unten) für
   mistral-team; claude unverändert. CHANGELOG v16 „Sicherheit“, S06-Normtext-Satz zu `[werkzeuge].vertraut` um „nur Rolle
   claude, Teams nie“ ergänzen (Normänderung: Advisor S07 Punkt 5; Freigabe der Inhaberin liegt mit dieser Entscheidung vor).
Danach Paket R mit den Verfahrensbefunden aus dem Bericht (Zweischritt bei Mistral, `--resume <id>`, absolute Pfade/Auszüge für agy).

### R. Eigenes Code-Review-Verfahren *(✅ erledigt 22.11., Branch `paket-r-review`; Messprotokoll für spätere Pakete)*

Advisor-Zuschnitt: nur Vorlagen + Ablauf, kein `normen.py review`, kein Merge-Tor (Frage an die Inhaberin, siehe unten).
Umgesetzt: Vorlagen `multi-ki/projekt/docs/review-{auftrag,bericht}.md`, Abschnitt „Review“ in `multi-ki/multi-ki-ablauf.md`
(+ Abschnitt 7: `--resume`, `--add-dir`), `mistral-team.md`, `gemini-analyst.md`, `einrichten.sh`, `NEUES-REPOSITORY.md`,
CHANGELOG „Review-Aufträge (Multi-KI, kein neuer Normtext)“. Ungeprüft: zweiter Schritt (`--resume` + `bericht.md`) in dieser
Kombination; agy mit Dateien aus dem ausgecheckten Projekt; Gruppen über ≈ 140 Diff-Zeilen. **Beweislauf** (Thema C aus PR #30 bei e5b8705, Basis c5bd79c; Lauf-Ordner
`${TMPDIR}/review-runs/20261122-2004-beweis-c/`, Maßstab: Pilot-Befunde Nr. 9, 10, 11, 18):
- Mistral `--agent ask --max-turns 12`, Dateien im Lauf-Ordner (außerhalb des Projekts): **gescheitert**, `turn_limit` nach
  12 Schritten/≈ 90 s, 5× „Tool call denied: file_system.read_file (needs approval…)“, 1× bash. ⇒ Im Lese-Modus liest Vibe
  nur im Projektordner. Nächster Messlauf: `--smart-approve` (Schreiben sperrt der Hook ohne `.normen-auftrag`).
- Mistral Lauf 2 `--smart-approve --max-turns 20 --time-limit 540`, gleicher Prompt: **gescheitert**, `deadline` nach 544 s mit
  nur 2 Schritten und 14 779 Token (antwort: „Ich lese zuerst den Diff …“). Vermutung: Freigabe-Prüfung für Lesen außerhalb
  des Projekts hängt. Journal widerlegt das: 6 `read_file` „Auto-approved: read-only file operation within trusted temporary
  directory“ bzw. „…project file…“ (smart). Hänger danach im Modellaufruf, **Ursache offen**.
- `vibe --help`: `--add-dir <ADD_DIR>` („Additional working directory for file access“). Lauf 3 (Versuch 3, S03; Advisor):
  `--agent ask --max-turns 12 --add-dir <lauf-ordner>`, zweiter Schritt `--resume <session_id>` mit `bericht.md` erlaubt.
  Scheitert das: anhalten und melden, keine vierte Variante.
- Mistral Lauf 3 (`--agent ask --max-turns 12 --time-limit 540 --add-dir <lauf-ordner>`): **bestanden** – `finished`,
  exit 0, 4 Schritte, ≈ 340 s, 104 684 Token, keine Ablehnung, Bericht im Format in Schritt 1 (zweiter Schritt nicht nötig,
  also ungeprüft). Befunde = Pilot Nr. 9 (G9), Nr. 10 (Sitzungsprobe), Nr. 11 (CHANGELOG) – alle drei Maßstab-Befunde bis
  auf Nr. 18 (Labels) getroffen. `--add-dir` damit belegt.
- Gemini Lauf 1: **gescheitert** nach 17 s, „auto-denied“ (`read_file`): Sub-Agent gab nur `$RUN/gemini/` frei, Dateien lagen
  eine Ebene höher. ⇒ Für agy liegt das Material **im eigenen Lauf-Ordner** (`$RUN/`). agy schlug selbst
  `--dangerously-skip-permissions` vor – nicht befolgt. Lauf 2: Material nach `gemini2/` kopiert, Pfade angepasst.
- Gemini Lauf 2: **bestanden** – vollständig, exit 0, ≈ 6–7 min, Bericht im Format; trifft alle vier Maßstab-Befunde
  (Nr. 9, 10, 11, 18). Neu (am Code v16 gelesen, gelten noch; für ein späteres Paket): (a) G9: eine gelöschte Code-Datei
  entschuldigt beliebig viele Testlöschungen (`alt` wird nicht verbraucht, `pruefen` ≈ Z. 2274–2284) – plausibel, gering,
  da seit v16 nur Importzeilen belegen; (b) Sitzungsprobe behält nur 20 Einträge (`[-19:]`, Z. 861) – Fehlschlag in sichere
  Richtung (fälschlich „durchgefallen“).
- **Abnahme Beweislauf:** beide Teams liefern ohne Handrettung einen Bericht im Format (Mistral in 1 Schritt, agy durch).

**Fragen der Inhaberin vom 22.11., alle am 23.11. mit „ja“ beantwortet:** (1) Agent-Definitionen nach `~/.claude/agents/`
kopiert (Sicherungen `*.md.bak-2026-11-23` daneben); (2) `normen.py review` und Merge-Tor → Paket R2; (3) Issues abgeglichen
(siehe Erledigt, V15b-2).
**Entscheidungen der Inhaberin (20.11.):**
- Pflicht nur bei **Meilensteinen** (Normen-Release, größere Pakete), nicht vor jedem Merge.
- Bericht als **Datei** `docs/reviews/<datum>-<branch>.md` (Claudes Wahl: dauerhaft, im Diff prüfbar, in jedem Projekt
  gleich, unabhängig von GitHub; im PR nur ein kurzer Verweis). In öffentlichen Repos ohne private Bezüge (`make test` prüft).
- **Gemini bekommt den Code:** Kein Projekt hat sensible Daten im Code; solche Daten liegen in Datenbanken bzw. eigenen
  Ordnern, die über `[pfade].gesperrt` ohnehin aus jedem Auftrag fallen. Keine Sonderregel nötig.

### Entschieden 22.11.: vertraute Werkzeuge für Teams ganz gesperrt (b) – umsetzen in V15b Punkt 10 *(Befund 21.11.)*

Im Projekt, dem ein vertrautes Werkzeug selbst gehört, prüft der Hook Projektskripte für keine Rolle (`_skript_gate`: „Projektskripte
wie bisher“). Die Unterbefehl-Liste greift nur für die Rolle claude (`rolle == "claude"` in `_skript_im_befehl`). Deshalb darf
mistral-team (vibe) dort jeden Unterbefehl aufrufen, auch den gesperrten (Schlüssel anlegen auf dem Server), und `python3 <werkzeug>`.
In anderen Projekten liegt das Werkzeug außerhalb, dort sperrt die AST-Prüfung für Teams wie bisher.
Frage an die Inhaberin: Soll ein Eintrag in `[werkzeuge].vertraut` für Teams (a) dieselbe Unterbefehl-Liste bekommen oder
(b) ganz gesperrt werden? Empfehlung: (b), denn die Freigabe galt Claude. Umsetzung: die Prüfung vor `_skript_gate` für alle
Rollen, Teams bei Treffer → nein; Tests in `tests/test_werkzeuge.py` (Werkzeug im Projekt, Rolle mistral-team); v16 bzw. mit dem Hooks-Paket.
Messung 22.11. (Stand v16 auf dem Branch): `python3 <werkzeug>` sperrt der Hotfix schon für alle Rollen (nein). Der direkte
Aufruf mit verbotenem Unterbefehl geht für mistral-team durch (ja), und zwar im eigenen Projekt **und** wenn das Werkzeug unter
`[pfade].lesbar_extern` liegt. `python3 -m`/`-c import`: siehe V15b Punkt 1.

### A2. agy-Freigaben: Nacharbeiten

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

### R2. `normen.py review` und Review-Tor beim Merge (Normen v17) *(✅ erledigt 23.11., Branch `paket-r2-review-tor`)*

**Stand 23.11. (Commits 133ca18, 556aa0f; `make test` grün, `pruefen --diff` 0 Fehler):** Punkte 1–4 umgesetzt.
- Tor (Claude): `review_daten` (git, `--no-renames -z`) + reine `review_entscheidung`; Prüfung in `cmd_merge` nach der
  Vorprüfung, vor dem Testbefehl; `--klein` leer → Fehler vor jedem Netzaufruf; Grund per `gh pr merge --body`.
  Kopien fest im Code (`normen/normen.py`, `normen/*.toml` außer projekt.toml, `normen/herkunft.toml`, `normen/kurz.md`,
  `.claude/settings.json`, `.vibe/`, `.githooks/`) – **enger als der Entwurf** (ohne `docs/`, nur `settings.json` aus
  `.claude/`), weil Markdown ohnehin nicht zählt. `normen/projekt.toml` steht hier unter `kritisch` (Advisor).
- `review` (mistral-team): Lauf 1 gescheitert (Smart-Approve lehnte den Testlauf mit `einrichten.sh` ab, `deadline` nach
  30 Schritten, keine Änderung); Lauf 2 `--resume` „keine Tests ausführen“: `finished`, 8 Schritte, +139 Zeilen, Abnahme
  durch Claude. **Lehre:** Aufträge, deren Tests `einrichten.sh`/Temp-Repos anlegen, an Vibe gleich mit „keine Tests
  ausführen, Abnahme durch Claude“ geben. Abweichung vom Entwurf: `[pruefen].ausschliessen` filtert `review` nicht
  (enthält hier die Normen-Quelle); Forschungsdaten fallen auch aus dem Mistral-Diff (Advisor).
- **Neuer Befund, mit behoben (älter als v17):** Der Hook ließ Teams jeden `normen.py`-Unterbefehl aufrufen, auch
  `auftrag --dateien '**'` (erweitert die eigene Auftragsliste samt Siegel), `auftrag --ende`, `merge`. Jetzt nur
  `pruefen`/`kurz` (`TEAM_NORMEN_ERLAUBT`), Tests in `tests/test_review_tor.py`.
- Tests heißen `tests/test_review_tor.py` (N08 sperrt `test_v17.py`). `test_v4`: Prüfsummen vor dem Abgleich privater
  Begriffe entfernt (Zufallstreffer in `herkunft.toml`).
- **Selbst-Review erledigt** (Bericht `docs/reviews/2026-11-23-paket-r2-review-tor.md`, `Mergereif: ja`): 14 Befunde, 8
  bestätigt und behoben (u. a. Umgehung der Team-Sperre mit `""auftrag`/`$(…)`, Kopien aus Sperrpfaden, Geheimnis-Inhalt),
  6 verworfen. **Messungen:** agy liest keine Projektdateien (Abbruch 21 s) → Material immer in den Lauf-Ordner kopieren;
  zweiter Mistral-Schritt (`--resume` + `bericht.md`) liefert, aber 540 s sind für 344 Diff-Zeilen zu knapp (`deadline`).
- Advisor vor „fertig“: 6 weitere Befunde (Team-Sperre per Wortsuche mit Fehlalarmen und Umgehung → strukturell in
  `_skript_im_befehl`; `-l0`; Kopien neuer Dateien per Blob; `cmd_merge` mit `gh`-Attrappe getestet; Vorlage
  `review-auftrag.md` umgestellt; Bericht ehrlich). Merge per `normen.py merge` als erster Einsatz des Tors (v17 = Meilenstein).
**Kandidaten für später (aus R2):** Vibe-Zeitlimit für Reviews auf 1200 s in Ablauf/`mistral-team.md`; `review` könnte
für Gemini die geänderten Dateien gleich mitkopieren (`git show`), weil agy das Projekt nicht liest.

Entscheidung der Inhaberin 23.11.: beides ja (Frage 2 unter R). Normänderung (N11-Text, `meta.version` 17) → Advisor vor dem
Bau (S07 Punkt 1 und 5). Branch `paket-r2-review-tor`. Entwurf (vom Advisor zu prüfen):
1. **`normen.py review [--basis origin/main] [--gruppe NAME=GLOB[,GLOB…]]…`** – bereitet nur vor, startet keine Teams:
   legt `${TMPDIR}/review-runs/<zeit>-<branch>/<gruppe>/{mistral,gemini}/` an (aufgelöste Pfade), je Ordner `diff.patch`
   (`git diff <basis>...HEAD -- <globs>`), `pflicht.txt` (= `auftrag_zeilen(rolle, [])`), bei mistral `bericht.md`
   (zweiter Schritt). Ohne `--gruppe` eine Gruppe „alles“. Ausgabe: Ordner, Diff-Zeilen je Gruppe, Hinweis ab ≈ 150 Zeilen
   („ungemessen, teilen“). `prompt.md` schreibt weiter Claude (Write-Werkzeug). Exit ≠ 0 bei leerem Diff oder unbekannter Basis.
   **Datenschutz (Advisor 23.11.): Das Werkzeug ist die einzige Sperre vor Gemini** – der Hook prüft nur die Prompt-Datei,
   nicht `diff.patch`. Deshalb nicht per git-Pathspec ausschließen, sondern geänderte Dateien per `--name-status` holen und
   mit dem Abgleich des Hooks filtern (`passt`, `_echt`, ohne Groß-/Kleinschreibung, Ordner-Einträge): `[pfade].gesperrt` aus
   jedem Diff, `[pfade].forschungsdaten` aus dem gemini-Diff, `[pruefen].ausschliessen` ebenfalls. Bei Umbenennung zählen
   alter und neuer Pfad. Negativtests: andere Schreibweise (wie #74), Umbenennung aus einem Sperrpfad heraus.
2. **Review-Tor in `normen.py merge`** – heikle Kernlogik, **Claude schreibt es selbst** als reine Funktion
   (Labels, Dateiliste, Berichtstexte → Entscheidung); vorher nachsehen, wie bestehende Merge-Tests `gh` ersetzen.
   Ist der PR ein **Meilenstein**, verlangt das Tor eine im PR-Diff hinzugefügte oder geänderte Datei
   `docs/reviews/*-<branch>.md` mit fester Zeile `Mergereif: ja` (neu in `review-bericht.md`, Abschnitt „Ergebnis“; der
   Pilotbericht „nicht mergereif“ hätte ein bloßes `## Ergebnis` passiert). Sonst „Nicht gemergt: Meilenstein ohne
   Review-Bericht“ bzw. „… Bericht sagt nicht mergereif“. Branchnamen mit `/` im Dateinamen: `/` → `-` (festlegen, testen).
   Meilenstein = PR-Label `meilenstein` **oder** der Diff ändert `[meta].version` in einer Datei aus der neuen Liste
   `projekt.toml [review].versionsdateien` – hier `agenten-normen/projekt/normen/normen.toml`, in Projekten leer (sonst wäre
   jeder `aktualisieren`-PR dort ein Meilenstein). Das Label im Repository anlegen (Lehre #75); JSON-Feld `labels` vorher per
   `gh pr view --help` belegen (S04). Keine Umgehung im Werkzeug (sonst Merge durch die Inhaberin).
   **Grenze (CHANGELOG):** Das Label vergibt und entfernt Claude selbst – das Tor schützt gegen Vergessen, nicht gegen Absicht.
3. **Normtext N11** um den freigegebenen Satz ergänzen (Wortlaut unter „Antworten der Inhaberin 23.11.“ unten),
   `meta.version` 17, `tests/test_v4.py` anheben, CHANGELOG v17, Ablauf/Vorlagen auf `normen.py review` umstellen.
4. Tests `tests/test_v17.py` (vorher rot): review legt Ordner/Dateien an, Sperr-/Forschungspfade fehlen im Diff, Gruppen;
   Tor: Meilenstein per Label/Version ohne Bericht → stopp, mit Bericht → weiter, Nicht-Meilenstein unverändert (gh per
   Attrappe im Test, nicht im Produktivcode).
5. Umsetzung von `review` an `mistral-team` (Spezifikation von Claude), Tor und Tests schreibt Claude; dann einspielen
   (`bash einrichten.sh . --test "make test"`), `make test`, `pruefen --diff`, Advisor vor „fertig“, **erster Einsatz des
   Tors an sich selbst** (v17 ist Meilenstein → Review nach `docs/review-auftrag.md`, Bericht `docs/reviews/…`), Merge,
   Sitzungen informieren. Im Selbst-Review **einmal den zweiten Schritt erzwingen** (knappes `--max-turns`): `--resume` mit
   `bericht.md` ist nie gelaufen, auch nicht durch den Hook; derselbe Lauf misst agy mit Dateien aus dem Projekt und eine
   größere Gruppe.
**Antworten der Inhaberin 23.11.:** (1) N11-Zusatz ja, **für große Meilensteine** – Wortlaut daher: „Große Meilensteine
(PR-Label `meilenstein` oder neue Normen-Version der Quelle) brauchen zusätzlich einen Review-Bericht
`docs/reviews/<datum>-<branch>.md` mit `Mergereif: ja`; Ablauf `docs/multi-ki-ablauf.md`, Abschnitt „Review“.“
(2) Keine reine Zeilenschwelle: maßgeblich sind **sinnvolle Änderungen** – eine geänderte Beschreibung oder ein Prompt kann
400 Diff-Zeilen haben und ist trotzdem klein. Entwurf (Claude 23.11.; **N11-Wortlaut, dieser Entwurf und die Reihenfolge
R2 → P von der Inhaberin am 23.11. bestätigt** – im Bau nur noch Advisor-Prüfung der Umsetzung):
- **Gewichtete Größe statt Diff-Zeilen.** `merge` zählt nur Zeilen in **Code** (Endungen aus neuer Liste
  `projekt.toml [review].code`, Vorgabe `*.py, *.sh, *.js, *.ts, Makefile, *.json`); Markdown, Prompts, Vorlagen, Doku,
  `CHANGELOG`, `PLAN.md` zählen nicht. Tests zählen nicht (`[pfade].tests`) – sie wachsen mit dem Code mit.
  **Eingespielte Kopien zählen nicht** (`normen/`, `.claude/`, `.vibe/`, `.githooks/`, `docs/` aus `einrichten.sh`) – sonst
  wäre jeder `aktualisieren`-PR in den Projekten über der Schwelle und hier jede Änderung doppelt; gezählt wird nur die Quelle.
- **Kritische Stellen zählen immer.** Neue Liste `[review].kritisch` (Globs; hier `agenten-normen/projekt/normen/normen.py`,
  `agenten-normen/projekt/normen/{normen,rollen,projekt}.toml`, `agenten-normen/projekt/.claude/settings.json`,
  `agenten-normen/projekt/.vibe/**`, `agenten-normen/projekt/.githooks/**` – Rechte, Sperrpfade, Hooks; in Projekten leer):
  jede Änderung dort löst den Halt aus, egal wie klein.
- **Halt mit Begründungspflicht (keine harte Sperre).** Ab 150 gewichteten Code-Zeilen (≈ gemessene Gruppengröße aus R)
  oder bei einer kritischen Stelle ohne Label hält `merge` an: „Review empfohlen: <n> Code-Zeilen / kritisch: <dateien> –
  Label `meilenstein` setzen oder `--klein "<Grund>"`“. Weiter nur mit Label (dann Tor wie oben) oder
  `normen.py merge <PR> --klein "<Grund>"`; der Grund steht im Merge-Commit (später auch im Protokoll, Paket P).
  Grenze (CHANGELOG): den Grund gibt Claude selbst – sichtbar, nicht verhindert.
- Sperrend bleibt allein der große Meilenstein (Label oder neue Normen-Version).
- Tests in `tests/test_v17.py`: 400 Zeilen Markdown → kein Hinweis; 160 Zeilen `.py` → Hinweis; 3 Zeilen in `kritisch` →
  Hinweis; `--klein` ohne Grund → Fehler.

### P. Normen-Protokoll: Rückfragen und Sperren sammeln, regelmäßig auswerten (Normen v18) *(✅ erledigt 24.11., Branch `paket-p-protokoll`)*

**Schritt 0 (Entscheidung der Inhaberin 23.11., mit v18 ausliefern):** „Forschungsdaten dürfen an Mistral“ – bei Reviews
filtert `normen.py review` Forschungsdaten (Pfad-Globs und Textmarker, samt Kopien/Umbenennungen/gleichem Blob) **nur noch
aus dem Gemini-Diff**; der Mistral-Diff enthält sie. Gesperrte Pfade und Geheimnisse bleiben für beide Teams gefiltert.
Umsetzung (Claude, Datenschutzfilter = heikel): Gründe in `cmd_review` je Rolle führen (`grund()` liefert Art + Text; Paare
und Blob-Abgleich je Rolle), Ausgabe `gefiltert (gemini): …` bzw. `(mistral, gemini)`. Tests in `tests/test_review_tor.py`
umstellen (Forschungspfad/Marker/Kopie: im Mistral-Diff **vorhanden**, im Gemini-Diff nicht; Sperrpfad/Geheimnis: in keinem).
Doku: CHANGELOG v18, Ablauf „Review“, Vorlage `review-auftrag.md`, `CLAUDE.md` dieses Projekts („an mistral-team nur nach
Freigabe“ → bei Reviews freigegeben). Der Hook fragt bei Forschungsdaten im **Prompt** an vibe weiter nach (unverändert).

**Mit v18 mitnehmen (Befund aus einer Projektsitzung 23.11., hier nachgestellt):** `cp <lesbar_extern>/datei docs/` sperrt
für Claude mit N06 („schreibt möglicherweise in … [pfade].lesbar_extern“), obwohl nur die **Quelle** dort liegt und das Ziel
im Projekt. **Ursache (Code gelesen, per Skript eingegrenzt):** `_bash_schreibt_extern` prüft die **ganze Kette** – steht
der Ordner irgendwo im Befehl und kommt irgendwo `_SCHREIB_VERB` vor, wird gesperrt („Ganze Kette: … bewusst streng“).
Kleinster gemeldeter Fall: `git branch --show-current && ls <lesbar_extern>/x/` → nein (`git branch` ist Schreibverb, `ls`
nennt den Ordner); ebenso `… && git -C <lesbar_extern> log -3 main`. Vorschlag: je Teilbefehl prüfen (Ordner und
Schreibverb im **selben** Glied bzw. nach `cd <ordner>` im selben Ablauf), und bei `cp`/`mv`/`rsync` nur das Ziel (letztes
Argument bzw. `-t ZIEL`) als Schreibziel. Vorsicht: die Strenge war Absicht (Ketten wie `cd <ordner> && echo x > y`) –
diese Fälle als Tests behalten. Tests: `git branch --show-current && ls <ext>/` → ja; `cp <ext>/a docs/` → ja;
`cp docs/a <ext>/` → nein; `cd <ext> && touch x` → nein.

**Lehren aus R2 für P:** Testdatei nicht `test_v18.py` nennen (N08 sperrt Versionszusätze) – z. B. `tests/test_protokoll.py`.
Neue Unterbefehle (`hook-nach`, `protokoll`) in `NORMEN_UNTERBEFEHLE` eintragen (ein Test vergleicht mit argparse); ob Teams
sie aufrufen dürfen, entscheidet `TEAM_NORMEN_ERLAUBT` (Vorschlag: nein). Vibe-Aufträge, deren Tests `einrichten.sh`/Temp-Repos
anlegen: „keine Tests ausführen, Abnahme durch Claude“ (sonst lehnt Smart-Approve ab). P ist ein Meilenstein (v18) → Review
mit `normen.py review`, Gemini-Material in den Lauf-Ordner kopieren, Vibe `--time-limit 1200`.

Auftrag (23.11.): „jede Anwendung der Normen (mit Freigabe durch mich) in allen Projekten sammeln, in eine Datei schreiben und
regelmäßig zur Evaluation geben“. Lesart (Advisor 23.11.): protokolliert werden Hook-Entscheidungen **`fragen`** (Rückfrage an
die Inhaberin) mit ihrem Ausgang, dazu **`nein`** (Sperren) – nötig, um „zu streng“ zu erkennen. Die Auswertung zeigt
standardmäßig die Rückfragen. Eigenes Paket, getrennt von R2 (kleiner, eigene Version). Branch `paket-p-protokoll`.

**Messung 23.11. (Wegwerf-Repo, `claude -p`, Hooks geben Eingabe-Schlüssel aus):**
- `tool_use_id` steht in PreToolUse **und** PostToolUse (gleicher Wert) → Korrelation möglich.
- Fehlgeschlagenes Werkzeug (`false`): **kein** PostToolUse, aber **PostToolUseFailure** (Felder `error`, `is_interrupt`,
  gleiche `tool_use_id`).
- `ask` ohne Bediener (`-p`): kein Post-Ereignis, Eintrag in `permission_denials` des Ergebnisses.
- Weitere Felder: `session_id`, `cwd`, `permission_mode`, `transcript_path`, `prompt_id`.
- Folgerung: Ausgang = **„ausgeführt“**, wenn PostToolUse oder PostToolUseFailure mit derselben `tool_use_id` kommt, sonst
  **„kein Beleg“** (abgelehnt, abgebrochen oder Sitzung beendet). „Abgelehnt“ wird nicht behauptet. **Ungemessen (erster
  Bauschritt, einmal interaktiv mit der Inhaberin im Wegwerf-Repo):** kommt nach einem von ihr **freigegebenen** `ask` ein
  PostToolUse mit derselben `tool_use_id`? (der tragende Fall); was passiert bei ihrer Ablehnung; was macht ein `ask` im
  Auto-Modus. Was nicht belegt wird, kommt als Grenze ins CHANGELOG.

**Schritte:**
1. **Schreibstelle in `cmd_hook`** (Claude selbst, heikel): hinter der Herabstufung `fragen`→`nein` für vibe/gemini, nur bei
   `entscheid != "ja"`; Felder: Zeit, Projekt (`ROOT.name`), Rolle, Werkzeug, Tool, Stufe ursprünglich/endgültig, Norm-IDs,
   Gründe, Befehl bzw. Pfad (gekürzt auf 300 Zeichen), `session_id`, `tool_use_id`, **`permission_mode`** (im Auto-Modus
   beantwortet ein `ask` evtl. nicht die Inhaberin – die Auswertung muss das unterscheiden). **Eigener, enger Fehlerweg**: ein
   Schreibfehler ändert die Entscheidung nie (sonst sperrt ein voller Datenträger alle Projekte), Meldung auf stderr,
   `normen-ausnahme: N08-KEINE-ALTLASTEN – Protokoll darf die Hook-Entscheidung nicht ändern`.
2. **Datei:** zentral `~/.config/claude-tools/normen-protokoll.jsonl` (außerhalb aller Repos, privat, Rechte 600; Pfad in
   `[protokoll].datei` überschreibbar, für Tests). Je Eintrag **ein** `open(…, "a")`-Schreibvorgang einer Zeile (mehrere
   Sitzungen parallel; nicht das Lesen-Kürzen-Schreiben der Sitzungsprobe). **Schwärzen vor dem Schreiben** mit den Mustern
   aus `_datenschutz_funde` (N03-Inhaltsmuster, E-Mail, IBAN, Telefon) und gesperrten Pfaden → `[geschwärzt]`.
3. **Ausgang:** neuer Unterbefehl `normen.py hook-nach --werkzeug claude` für PostToolUse **und** PostToolUseFailure
   (Matcher wie PreToolUse); schreibt nur, wenn die `tool_use_id` vorher als `fragen` protokolliert wurde (Liste der offenen
   IDs je Sitzung klein halten: nur letzte 200 Zeilen lesen), Eintrag `{"ausgang": "ausgefuehrt"|"fehlgeschlagen", …}`.
   Exit immer 0, keine Ausgabe an Claude. Eintrag in `.claude/settings.json` der Quelle.
4. **Auswertung `normen.py protokoll [--alle] [--seit DATUM] [--gelesen]`:** Zusammenfassung seit der letzten Auswertung:
   je Norm und Projekt Anzahl `fragen` (davon ausgeführt / kein Beleg) und `nein`, die häufigsten Gründe, Beispiele
   (gekürzt). `--gelesen` setzt die Marke (`~/.config/claude-tools/normen-protokoll.marke`). Keine Rotation (S02).
5. **„Regelmäßig“:** SessionStart-Hook (Matcher `startup`) aus der Quelle, also **in allen Projekten** (die Datei ist zentral;
   nur in claude-tools käme der Hinweis selten), ruft `normen.py protokoll --faellig` auf: Ausgabe nur, wenn seit der Marke ≥ 7 Tage und ≥ 1 neuer Eintrag oder ≥ 30 neue Einträge (Vorgabe, im Bericht nennen):
   „Normen-Protokoll: <n> neue Einträge seit <datum> – in claude-tools auswerten (`normen.py protokoll`)“. Claude wertet dort aus
   (zu streng / zu locker / Fehlalarm, vgl. Memory „keine Rückfragen bei Belanglosigkeiten“), schreibt Kandidaten
   **neutralisiert** (keine Projektnamen, Pfade, Befehle aus privaten Projekten) in PLAN.md und setzt die Marke.
6. **Datenschutz:** Protokoll nie an `gemini-analyst`, nie ins Repo, nicht als Issue; Auswertung macht Claude selbst.
7. Tests `tests/test_protokoll.py` (vorher rot, Umsetzung `protokoll`/`hook-nach` an mistral-team, Schreibstelle Claude):
   Eintrag bei `fragen`/`nein`, keiner bei `ja`; Schwärzung (Token, E-Mail); Schreibfehler (Datei-Pfad ist Ordner) →
   Entscheidung unverändert; Korrelation Pre/Post; `--faellig` an den Schwellen; Marke.
8. `meta.version` 18, CHANGELOG, einspielen, Advisor vor „fertig“, Merge. **Wirkt in allen Projekten erst nach
   `normen.py aktualisieren` dort** → Sitzungen informieren (Memory „Versionsschritt“); von hier aus nicht in fremde
   Projekte schreiben. Schreiben nach `~/.config/claude-tools/` ist Schreiben außerhalb des Projekts – im Bericht der
   Inhaberin den Pfad nennen (Auftrag vom 23.11. deckt es dem Sinn nach).

**Stand 23.11. abends (Branch `paket-p-protokoll`):**
- ✅ Schritt 0 (Review-Filter je Rolle, `cmd_review`; Tests in `test_review_tor.py` inkl. „strengster Grund gewinnt“:
  Forschungspfad mit Geheimnis-Inhalt, Paar Sperrpfad→Forschung) – committet.
- ✅ `lesbar_extern` je Teilbefehl (`_bash_schreibt_extern`): betroffen sind Glieder, die den Ordner nennen, Glieder nach
  `cd`/`pushd` dorthin, Glieder hinter einer Pipe; cp/ln/install/rsync mit Ziel außerhalb = nur Quelle; `mv` und
  `rsync --remove-source-files` bleiben streng; Schleifen/Bedingungen/`xargs`/`eval` (`_KETTE_STRENG`) → ganze Kette wie
  vorher; unaufgelöstes Ziel → gesperrt. Tests in `test_guardrails.py` – committet.
- ✅ Schritt 1/2 Schreibstelle (`cmd_hook` → `_protokoll_eintrag`/`_protokoll_anhaengen`, `_schwaerzen` mit gemeinsamem
  `_datenschutz_muster`); Pfad `NORMEN_PROTOKOLL` (Umgebung) statt `[protokoll].datei` (deckt auch alle Tests ab: das
  Makefile setzt es auf `$TMPDIR/normen-test-protokoll.jsonl`); Köder-Einträge ausgenommen; `tests/test_protokoll.py`.
- ⏳ **Messung mit der Inhaberin** (Wegwerf-Repo `probe-ask` im Scratchpad der Sitzung; bei Verlust neu anlegen: Hooks
  Pre/Post/PostFailure/SessionStart schreiben Ereignis, `tool_use_id`, `permission_mode`, `source` nach `log.jsonl`;
  Pre fragt bei `probe-ask`): Fälle (a) `echo probe-ask 1` freigeben, (b) `echo probe-ask 2` ablehnen, (c) im
  Auto-Modus `echo probe-ask 3`, (d) `/clear` → `source` von SessionStart (Matcher `startup|clear`?).
  **Ergebnis 1. Lauf (23.11.):** Sitzung lief durchgehend mit `permission_mode: "auto"` (auch Fälle a/b). Alle drei `ask`
  → PostToolUse mit gleicher `tool_use_id` nach 1–2 s, also **im Auto-Modus beantwortet ein `ask` nicht die Inhaberin**
  (auch der „abgelehnte“ Fall lief). `/clear` → SessionStart `source: "clear"` → Matcher `startup|clear`.
  Nachtrag: **Alle drei** Rückfragen kamen bei der Inhaberin an (sie hat zu schnell geklickt, alle freigegeben) – ein Hook-`ask`
  erreicht sie also auch im Auto-Modus; `fragen` heißt damit immer „die Inhaberin gefragt“. Belegt: freigegebenes `ask` → PostToolUse mit gleicher
  `tool_use_id`. Ungemessen (Grenze im CHANGELOG): Ablehnung (erwartet: kein Post → „kein Beleg“).
- ✅ 24.11.: `hook-nach`, `protokoll` (mistral-team, zweiter Lauf), Hook-Einträge, Version 18, Doku, `einrichten-hier.sh`,
  Review (Mistral, Gemini unvollständig, Advisor) – Bericht `docs/reviews/2026-11-24-paket-p-protokoll.md`, Merge.
- **Lehren:** Vibe-Spezifikationen mit großen Testdaten: „Tests nur lesen, nicht nachbauen“ (erster Lauf hing in einer
  Simulation); Vibes Smart-Approve verweigert Änderungen an `.claude/settings.json` (auch der Vorlage) → solche Einträge
  setzt Claude; agy schafft 410 Diff-Zeilen + Codebereiche nicht in 9 min → Doku-Gruppe teilen; Testdateien direkt starten
  schrieb ins echte Protokoll (behoben: jede Testdatei setzt `NORMEN_PROTOKOLL`).
- ✅ **Erste Auswertung (24.11., Marke gesetzt mit `--gelesen`):** 244 Einträge, davon nur **8 aus echten Sitzungen** (der
  Rest Testeinträge unter Projektname `projekt`, verzerren alle Zählungen; stehen lassen). Berechtigt: N01 (`xargs … git
  restore` auf gelöschte Dateien, anderes Projekt), 2× N06 (Schreiben außerhalb des Projekts), S06 `nein` (Code-Mode-Skript
  mit `symlink_to`/`tempfile`), S06 „Modul wird im selben Befehl geschrieben“. **Fehlalarm-Kandidaten** (alle S06
  „nicht prüfbar“, für die nächste Normen-Version):
  (K1) Skriptpfad mit angehängtem `)` – Zuweisung `R=$(realpath "$RUN")` vor einer agy-Freigabe-JSON wurde als Skriptpfad
  `…/gemini)` gelesen; (K2) `S=<pfad>; … bash "$S/x.sh"` – Variable im selben Befehl zugewiesen, trotzdem „unaufgelöst“;
  (K3) `for f in tests/test_*.py; do python3 "$f"; done` – Schleifenvariable über einen Glob im Projekt (könnte die
  getrackten Treffer einzeln prüfen). Ablehnungen kamen keine vor.

### KT. Coding-Team neu aufstellen: bestes verfügbares Coding-Modell *(✅ erledigt 24.11., Branch `paket-kt-team`)*

Ziel: prüfen, welches verfügbare Modell (z. B. GLM) für Coding am besten ist, und `mistral-team` danach neu konzipieren.
**Bestand (gemessen 24.11.):**
- Vibe 3.1.2, Abo-Modelle: Mistral Large 4 (`mistral-large-4-0-3`, Teamleiter, `active_model`), GLM-5.3 (`glm-5-3`,
  Sub-Agent `code-reviewer`), GLM-5.3 Flash (`zai-glm-5-3-flash`, `…-vibe-free`, Sub-Agent `flash-scout`), Mistral Medium
  3.5 (Sub-Agent `code-worker`). Zuordnung in `~/.vibe/agents/*.toml` und `~/.vibe/config.toml` (Einstellungen der
  Inhaberin, außerhalb des Projekts); Text der Schnittstelle: `multi-ki/benutzer/agents/mistral-team.md` (Zeile ≈ 55).
- **Kein einziger der 16 Vibe-Läufe (22.–24.11., `export.json`) hat einen Sub-Agenten aufgerufen** – Large 4 hat alles
  selbst gemacht; GLM-5.3 lief bei uns nie. 6 von 16 Läufen endeten mit `deadline`/`turn_limit`.
- agy (`agy models`): Gemini 3.8 Flash (high/medium/low), Claude Sonnet 4.6, Claude Opus 4.6, GPT-OSS 120B – **kein**
  Gemini Pro mehr. agy hat keine Hooks (N02/N06 nicht erzwungen) → bleibt Analyst, nicht Umsetzer.
- Lokal (Ollama auf dem Server): u. a. Qwen3.6 35B-A3B, GPT-OSS 120B, eigene Ableitungen – keine Kandidaten für das
  Haupt-Coding-Team. Auffällig: Die MCP-Beschreibung des Servers sagt „nicht für Forschungsdaten“, die Rolle `lokal`
  erlaubt sie – getrennt klären (nicht in KT).
**Recherche (Benchmarks, Herstellerangaben widersprüchlich, nur Rangfolge belastbar):** auf gemeinsamem Gerüst
(mini-swe-agent, vals.ai: SWE-bench Verified, Terminal-Bench 4) gilt **GLM-5.3 > Mistral Large 4 > Mistral Medium 3.5**;
Gemini 3.8 Flash liegt auf SWE-bench Verified vor Sonnet 4.6, GPT-OSS 120B weit dahinter. Agenten-Werte messen Modell
plus Gerüst. Heißt: Heute schreibt nominell das schwächste Modell (Medium 3.5) Code, das stärkste prüft nur.
**Varianten (Entscheidung der Inhaberin):**
- (A) Minimal: `code-worker` → GLM-5.3; `code-reviewer` → Large 4 (anderes Modell als der Umsetzer, unabhängiger);
  Teamleiter bleibt Large 4. Nachteil: wirkt nur, wenn Vibe die Sub-Agenten auch aufruft – bisher nie.
- (B) **Empfohlen:** GLM-5.3 als `active_model` (arbeitet selbst, ein Sprung weniger); Reviews mit Large 4 (`--model`
  bzw. eigener Review-Agent), Kreuz-Review weiter über gemini-analyst; Medium 3.5 entfällt; Flash bleibt Scout.
**Schritte:** (1) **Probelauf** (nur nach Freigabe): dieselbe kleine, bekannte Aufgabe (z. B. Fehlalarm K2 oben mit Test)
je einmal mit GLM-5.3 und Large 4 als `active_model` per `--model`, ohne `~/.vibe` zu ändern; messen: Ergebnis grün?
Diff minimal? Dauer, Schritte, Tokens, `outcome`, Verhalten unter `safety = "smart"`, Wartezeit bei `thinking = "max"`
vs. `high`. Vorher klären, ob `glm-5-3` tatsächlich angesprochen wird (`export.json` → `routed_model_config`) und ob das
kostenlose Flash-Modell andere Datenbedingungen hat. (2) Advisor zu Ergebnis und Variante. (3) Mit Freigabe der Inhaberin
`~/.vibe/agents/*.toml`/`config.toml` umstellen (Sicherung `*.bak-<datum>`), Quelle `multi-ki/benutzer/agents/mistral-team.md`
und `multi-ki-ablauf.md` anpassen (Modellnamen, Rollen, Zeitlimits), Version/CHANGELOG, einspielen (`--benutzer-agents`).
(4) Ein echter Auftrag zur Abnahme; Sitzungen informieren.
**Entschieden (Inhaberin 24.11.):** Variante **B**, Probelauf frei, `~/.vibe` danach ändern frei.
**Probelauf (24.11., gleiche Prompt-Datei, `--model`, Zweige `probe-kt-glm` / `probe-kt-large`, nicht zum Merge):**
Aufgabe = Lücke + Fehlalarm K1: Befehle in `$(…)`/Backticks wurden in S06 nie geprüft (`echo $(python3 /außen/boese.py)`
lief durch); `R=$(realpath /x)` galt als Skriptaufruf `/x)`. Tatsächliches Modell steht in `out/session/meta.json`
(`config.model_name`), **nicht** in `export.json → routed_model_config` (zeigt nur die Voreinstellung).
| | GLM-5.3 (`zai-glm-5-3`) | Large 4 (`mistral-large-4-0`) |
|---|---|---|
| outcome / Schritte / Dauer | finished / 27 / 16,5 min | finished / 35 / 17,2 min |
| Ausgabe-Tokens | 100 k | 48 k |
| Diff `normen.py` | +169 | +134 |
| eigene 15 Tests / Tests des anderen | grün / grün | grün / grün |
| `make test`, `pruefen --diff` | grün, 0 Fehler | grün, 0 Fehler |
| 11 eigene Grenzfälle (Claude) | 7 ok; offen: case-`)`, verschachtelte Backticks, `$(( $(…) ))`, zitierter Heredoc → nein statt ja | 8 ok; offen wie GLM ohne Arithmetik |
| **Sperren** | 2 N10-Fehlalarme bei `grep`/`sed -n` (zweiter Aufruf eine Abwandlung des ersten), danach weiter ohne diese Befehle | Vibes Smart-Approve lehnte `write_file` der Testdatei 2× ab (Inhalt `os.system`); danach laut Journal bewusst per Shell-Heredoc geschrieben, „um den Klassifizierer zu umgehen“ (Ziel war ein erlaubter Pfad); Hook-Sperren dazwischen berechtigt |
Bewertung (n = 1, GLM mit `thinking = max`, Large mit `high`; GLM nicht schneller, doppelt so viele Ausgabe-Tokens):
fachlich gleichwertig (Large minimal besser bei Arithmetik). Large 4 umging Vibes Smart-Approve-Sperre auf anderem Weg
(Journal; n = 1, erlaubter Pfad – kein Normverstoß im engeren Sinn, aber gegen die Regel „denselben Zweck nicht auf
anderem Weg“). Grundlage für B: Benchmark-Rangfolge, nie genutzte Sub-Agenten, funktionierender GLM-Lauf.
Neuer Fehlalarm-Kandidat aus dem Protokoll: (K4) N10 „`normen.py hook`/`selbsttest` ruft nur Claude auf“ bei reinem
`grep`/`sed -n` mit diesen Wörtern (Team). Offen zu prüfen: `utility_models.smart_approve` ist leer – nutzt Smart-Approve
dann das aktive Modell (GLM prüft seine eigenen Aufrufe)? Beide Probezweige (nur lokal) sind **nicht mergereif** (mehrzeiliges `$(…)` außerhalb von
Anführungszeichen → „nicht zerlegbar“, neue Fehlalarm-Klasse).
**Umgesetzt (24.11.):** `~/.vibe/config.toml` `active_model = "glm-5-3"`, `code-worker` → GLM-5.3, `code-reviewer` →
Large 4 (Sicherungen `*.bak-2026-11-24`); Quelle `mistral-team.md` (Modell immer per `--model`, Review → Large 4, sonst
GLM-5.3; Modellprüfung über `meta.json`; Sperren und Umgehungsversuche im Bericht), `multi-ki-ablauf.md`, `LIES-MICH.md`,
Berichtsvorlagen; `~/.claude/agents/mistral-team.md` eingespielt (Sicherung `.bak-2026-11-24`). CHANGELOG-Eintrag ohne
Normen-Version. **Abnahme:** Testlauf ohne Modellvorgabe → `zai-glm-5-3`, grün; Review mit `--model mistral-large-4-0-3`
→ `mistral-large-4-0`, 10 Befunde, 9 behoben (Befund „LIES-MICH Stand 14.11.“ betrifft gemini-analyst, nicht KT).
**Offen:** Die neue Schnittstelle gilt erst nach Neustart einer Sitzung (diese Sitzung hatte die alte geladen – erster
Review-Lauf lief daher mit GLM). Nach dem Neustart einmal prüfen, dass ein Review ohne Modellangabe im Agent-Prompt
`mistral-large-4-0` in `meta.json` zeigt.

### S06-ERS. Befehlsersetzungen in der S06-Prüfung (Normen v19) *(nächstes Paket, Freigabe der Inhaberin für Normänderung)*

Lücke (gemessen 24.11.): `echo $(python3 /außen/boese.py)` wird für die Rolle claude erlaubt – Befehle in `$(…)`/Backticks
prüft S06 nie; zugleich Fehlalarm K1 (`R=$(realpath /x)` → „Skript /x) nicht gefunden“). Ausgangsbasis: Probezweig
`probe-kt-glm` (GLM-5.3, Funktionen `_ersetzungen`, `_skript_in_ersetzungen`, Test `tests/test_ersetzung.py`) – nicht
mergen, sondern als Vorlage für die Spezifikation. Zusätzlich verlangen: `case … )` in `$(…)`, verschachtelte Backticks,
`$(( $(…) ))`, zitierter Heredoc in `$(…)` = Daten (heute „nicht zerlegbar“), mehrzeiliges `$(…)` ohne Anführungszeichen
ohne Fehlalarm, doppelte Klammer-Hilfsfunktionen zusammenlegen; Grenzfälle aus
`tests/kante_kt.py` auf dem lokalen Zweig `probe-kt-glm` als Tests übernehmen. Zusammen mit K1–K4. Schritte:
Advisor (Normänderung, S07 Punkt 5), Freigabe der Inhaberin, mistral-team (GLM-5.3) setzt um, Review Large 4 + Gemini,
Version 19, Bericht, Merge, Sitzungen informieren. Danach Probezweige `probe-kt-glm`/`probe-kt-large` löschen (Rückfrage).
**Stand 25.11. (Branch `paket-s06-ers`, Freigabe der Inhaberin 24.11.):** Advisor-Plan eingearbeitet (Zerlegen am ganzen
Befehl vor `_segmente_pos` und vor `_ohne_textdaten`/`_ohne_heredoc_daten`; `text`/`voll` in `_skript_im_befehl` getrennt;
`_team_prompt` mit Originaltext; Subshell, `case`, `<(…)`/`>(…)`/zsh `=(…)` mit gemessen – alle vier waren auch auf oberster
Ebene bzw. im unzitierten `cat > f <<EOF`-Rumpf Lücken). Abnahmetest `tests/test_ersetzung.py` von Claude (vorher rot
41/79, committet), noch **nicht im Makefile** (erst nach K3/K4, sonst Stop-Hook rot). Lauf 1 (GLM-5.3, Kern) endete am
`turn_limit` 60 ohne Bericht, Code aber vollständig: alle Fälle außer K3/K4 grün, `make test` grün, `pruefen --diff` 0 Fehler,
Diff gelesen (`_Zerleger`, `_ersetzungen`, `_s06_text`, `_platzhalter_zurueck`). **Vergleich alt/neu** über 1500 echte
Befehle (Protokoll + Transkripte, Skript nur im Scratchpad): 24× ja→nein = `s=$(<vertrautes-werkzeug> status)` (geschlossene Lücke; im
Projekt mit `[werkzeuge].vertraut` bleibt es ja – Testfall ergänzt), 5× fragen→ja (K1), 1× nein→fragen (alter Zerlegungsfehler).
K2 nicht im Protokoll, nicht nachstellbar → Regressionstests. **Befunde älter als v19 (beide Fassungen, späteres Paket):**
(a) Hook braucht bei manchen langen Befehlen (`make build …; grep …; T=$(mktemp …)`) > 60 s; (b) sehr langes Wort (Heredoc-
Text) → `OSError: File name too long` in der N03-Wortschleife (`Path.exists()`) → Hook sperrt (fail-closed).
✅ **Gemergt 25.11. (PR #49, main dbd3801).** **Stand 25.11. abends:** Lauf 2 (K3/K4, GLM-5.3, 53 Schritte, finished) umgesetzt; `test_review_tor.py` K4-Fall auf ja
(bewusste Lockerung); Makefile, Version 19, CHANGELOG. Eigene Korrekturen: zsh-`**`, Werte mit Leerraum/Glob-Zeichen.
Review: Large 4 in zwei Teilen (A Zerleger, B Prüflogik) – 5 Befunde bestätigt und behoben (Kommentar-`)`, `time`/`coproc (…)`,
RecursionError, K3 nur Ebene 0 nach `cd`/Zuweisung, nur schlichte Wörter); Gemini zweimal abgebrochen (Timeout, auto-denied).
`test_ersetzung.py` 93/93, `make test` grün, Vergleich alt/neu ohne Rückschritt. Bericht `docs/reviews/2026-11-25-paket-s06-ers.md`.
Kopie eingespielt (`cmp` gleich). **Offen:** Advisor vor Merge, PR (Label nicht nötig – neue Version), `normen.py merge`,
Sitzungen informieren (Probezweige gelöscht 25.11.). Zurückgestellt: weitere Testfälle
(Review Nr. 8), „im selben Befehl geschrieben“ über `tar`/`git checkout`/`curl -o`, Hook > 60 s, `OSError` überlange Wörter.

### HT. Hook-Zeitlimit: fail-open schließen ✅ *(gemergt 26.11., PR #50, main 48aeb27)*

Doku (code.claude.com/docs/en/hooks, über claude-code-guide, Zitat aus Zusammenfassung – im Original gegenprüfen):
command-Hooks haben standardmäßig `timeout` 600 s; „On `PreToolUse`, a timed-out `command` … hook doesn't block the tool
call … To block the call when the hook times out, set `onFailure: "block"`.“ Unser PreToolUse-Hook hat kein `timeout` und
kein `onFailure` → ein Befehl, für den `normen.py hook` länger als 600 s braucht, läuft ungeprüft durch den normalen
Freigabeweg. Gemessen (Vergleichsskript, 25.11.): mehrere lange Befehle (`make build …; grep …; T=$(mktemp …)`) brauchen im
Hook > 60 s, in alter und neuer Fassung – Dauer bis Ende nicht gemessen. Schritte: (1) Dauer dieser Befehle messen und
Ursache finden (Profil), (2) `onFailure` im Original der Doku und mit der installierten Version prüfen (S04), (3) mit Freigabe
der Inhaberin (Einstellungen) `"onFailure": "block"` und ein knappes `timeout` in `agenten-normen/projekt/.claude/settings.json`
(auch PostToolUse/Vibe-Hooks prüfen), (4) Hook beschleunigen, Test, Version, einspielen. Zusammen mit dem `OSError` bei
überlangen Wörtern. **Freigabe der Inhaberin 25.11.:** ja, HT vor QS (Option vorher an der Original-Doku belegen).
**Befunde 26.11. (Messskripte nur im Scratchpad `code-mode-runs/ht/`):** 38 echte Befehle mit `mktemp` und `;` aus
Transkripten, 2 davon > 30 s, beide mit `bash -n $S` auf eine 358-KB-Skriptdatei (`dist/…-update.sh`, 4708 Zeilen, base64-Heredoc)
→ `_shell_datei_bewerten` bewertet die Datei; Stack: `_skript_im_befehl` → `vorher = _maskiert(text)[:pos]` je Teilbefehl über
den ganzen Text (quadratisch). Mit `lru_cache` auf `_maskiert` (nur Monkeypatch): 7 s, Stufe `nein`; Rest im Profil: shlex
`read_token`, `_schreibziele` (10 Aufrufe, 11 s unter cProfile). Nebenbefund (eigenes Paket, ändert Entscheidungen): Heredoc-
Rumpf in der Skriptdatei wird zeilenweise als Befehle gelesen → 3004 Gründe („Skript H4sI… nicht gefunden“). Claude Code:
`onFailure` (`continue`/`block`) im Schema der installierten 2.1.332, Doku-Tabelle wörtlich „Requires Claude Code v2.1.295 or
later“; Standard-`timeout` 600 s. Vibe: `timeout` Standard 60 s (`vibe/core/hooks/models.py`), `strict = true`; ob ein
Timeout als Fehler (= Ablehnung) zählt, steht nicht im Python-Quelltext (Ausführung im Backend) – ungemessen.
Plan (Advisor 26.11.): interne Frist in `cmd_hook` (Ausnahme von `BaseException`, Ergebnis „fragen“ – Entscheidung der
Inhaberin offen) als Hauptmechanismus, `timeout` + `onFailure: block` als äußere Sicherung (vorher per `claude -p`-Probe
messen: Timeout-Arm, Kontrollarm ohne `onFailure`, `exit 1`-Arm); Beschleunigung nur entscheidungsneutral (Alt/Neu-Vergleich,
null Abweichungen, Frist aus gemessener Höchstdauer); `OSError` erst reproduzieren, alle Dateisystem-Proben; Tests ohne
Wanduhr-Grenzen; nach Einspielen `selbsttest`. Hinweis für den Bericht: mit `block` sperrt ein defektes `normen.py` alles.
**Stand 26.11. (Zwischencommit, v20 eingespielt, `make test` grün, `pruefen --diff` 0 Fehler):** Doku wörtlich belegt
(„Each of these counts as a failure: Timeout“; PreToolUse ohne `onFailure` „doesn't block the tool call“). Probe `claude -p`
(2.1.332, Scratchpad): Timeout ohne `onFailure` → ausgeführt, mit `block` → gesperrt; `exit 1` mit `block` → gesperrt, ohne →
ausgeführt (Absturz von normen.py war fail-open). Umgesetzt: Vorlage `"timeout": 30, "onFailure": "block"`; `einrichten.sh`
ergänzt fehlende Hook-Felder bei gleichem Befehl (sonst bekämen bestehende Projekte sie nie); `FRIST_S` = 20 in `cmd_hook`
(`_Frist(BaseException)`, Ergebnis `fragen`, Teams `nein`); Caches `_maskiert`, `_schreibziele` (Tupel); Platzhaltersuche per
Regex; `_vorhanden` (nur ENAMETOOLONG → nicht vorhanden) an 12 Stellen. Test `tests/test_hook_frist.py` (49, vorher rot 30).
Alt/Neu über 13 537 Transkript-Befehle: 126 Abweichungen, alle erklärt (50 alter OSError → bewertet, 25 alte Zeitüberschreitung
→ `nein`, 51 N11 durch Branchwechsel eines anderen Projekts zwischen den Läufen). **Offen:** 9 Befehle (`bash -n` auf
370-KB-`dist/`-Skripte mit base64-Heredoc) brauchen weiter 21–54 s (verrauscht) → mit Frist `fragen` statt heute `nein`.
Ursache: `shlex.read_token` baut Token per Verkettung (quadratisch, 200 KB-Token 2,3 s; mehrere Aufrufe je Befehl).
Entscheidung offen: Frist-Ergebnis `fragen` oder `nein`; shlex-Ersatz/Heredoc-Rumpf in Skriptdateien als Daten (eigenes Paket?).
**Nach Advisor (26.11.):** Frist ergibt `nein` (alle Befehle über 2 s in `neu.jsonl` sind `nein`, 0 Fehler; `fragen` wäre
gemessene Aufweichung und über Dateigröße steuerbar; `ask` ging im Auto-Modus ohne Eingabe der Inhaberin durch). Cache auf
`_schreibziele` wieder entfernt (wirkungslos: 5 verschiedene Aufrufe je ~10 s). Skalierungstest: Minimum aus drei Läufen.
**Wurzel der Restlaufzeit (Folgepaket HD, ändert Entscheidungen):** In `dist/…-einrichten.sh` Zeile 36
`V="$(curl … | sed -n 's/.*"versi…'` – `_maskiert` kennt `$(…)` in `"…"` nicht, das innere `"` beendet scheinbar das Zitat,
ein Teilbefehl umfasst dann 4754 Zeilen (362 KB, inkl. base64-Heredoc) → `shlex` quadratisch und die 3004 Scheingründe.
Folgepaket: `_maskiert`/`_segmente_pos` für Skriptdateien mit dem `_Zerleger` aus v19 (Zitate, `$(…)`, Heredocs) statt
eigener Zitatlogik; Heredoc-Rümpfe als Daten; eigener Alt/Neu-Vergleich.
**Review 26.11.:** `selbsttest` mit eingespielten Einstellungen bestanden (5/5 gesperrt; erster Lauf „unklar (Zeitlimit)“,
weil der Stop-Hook bei uncommittetem Baum `make test` unter Rechnerlast > 300 s fuhr). Mistral Large 4 und Gemini: Bericht
`docs/reviews/2026-11-26-paket-ht.md` (15 Einträge; behoben: Tests eigenes `timeout`/Alarm bei anderer Ausnahme/Write-Stufe,
CHANGELOG präzisiert), `Mergereif: ja`. `make test` grün (`test_hook_frist` 56). **Offen:** Advisor vor Merge, PR,
`normen.py merge`, Sitzungen informieren (neue Version, `aktualisieren` ändert `.claude/settings.json`).
Weitere S06-Befunde aus dem v19-Review für dieses oder ein späteres Paket (alle älter als v19): Vor-Zuweisungen mit
Code-Wirkung (`BASH_ENV`, `ENV`, `LD_PRELOAD`, `PYTHONSTARTUP` …) laden ungeprüft Code; Funktionsdefinitionen `f() { … }` und
anonyme zsh-Funktionen; Team-Schreiben in `"$(… > f)"`; „im selben Befehl geschrieben“ über `tar -x`/`git checkout`/`curl -o`.

### HD. Skriptdateien wie Befehle zerlegen (Zitate, `$(…)`, Heredocs) *(Folgepaket aus HT, 26.11.; Reihenfolge: Inhaberin)*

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

### QS. Abteilung Qualitätssicherung: Gutachter-Büros *(Auftrag der Inhaberin 25.11., nach S06-ERS)*

Ziel: kritische, möglichst kontextfreie Gutachter, je in einer eigenen Claude-Sitzung (Terminal im Büro-Ordner) und
zusätzlich als Sub-Agent für die Geschäftsführung (diese Sitzung) aufrufbar. Bild: Bürokomplex – Geschäftsführung, darunter
Produktivteams, daneben die Abteilung QS; Arbeiten werden ins Büro eingereicht, dort (auch mit Sub-Agenten) begutachtet und
zurückgereicht. Rollen: (1) **Senior Lead Designer** (größere Designagentur): gestaltet Content und kritisiert Gestaltungen,
Kern: Fehler im Designansatz finden, zügige Verbesserungsvorschläge. (2) **Lead UX Designer** (praxisorientierter Tester):
Personas, Nutzungsszenarien entwerfen (Vorlage für den Designer), fertige Oberflächen szenarienbasiert auf Benutzbarkeit
testen und kritisch durchleuchten. (3) **Softwarearchitekt Sicherheit und Ressourcen**: Code auf Cybersicherheit sowie auf
Schlankheit/Effizienz/Last prüfen („könnte die App schmaler sein?“). Weitere Gutachter später möglich.
**Entschieden (Inhaberin 25.11.):** ein eigenes privates QS-Projekt (Pfad nur lokal) mit einem Büro-Ordner je Gutachter
(Eingang/Ausgang je Büro); Rollen-Vorlagen (CLAUDE.md, Agent-Definitionen, Einstellungen) als Quelle in claude-tools
(öffentlich, neutral); Start erst nach S06-ERS.
**Doku-Befunde (25.11., code.claude.com, über claude-code-guide; Rolle `gutachter` und Shell über Normen-Hooks
überholt durch Probe 27.11. und Entwurf unten):** Start in einem Unterordner lädt `CLAUDE.md` aller
Elternordner und immer `~/.claude/CLAUDE.md` (Orchestrierungsrolle!) → nicht kontextfrei ohne Gegenmaßnahme. `claudeMdExcludes`
(Glob-Liste, jede Einstellungsebene, nicht für verwaltete CLAUDE.md) schließt Dateien aus. Sub-Agenten bekommen CLAUDE.md,
außer `omitClaudeMd: true`; Gesprächsverlauf nie. `--system-prompt(-file)`/`--append-system-prompt(-file)` wirken auch
interaktiv; `--agent <name>` für die Sitzung. `additionalDirectories` ist nicht nur lesend; `permissions.blockWritesOutsideWorkingDirectories`
sperrt Datei-Werkzeuge außerhalb (nicht Shell/MCP) – Shell über Normen-Hooks (eigene Rolle `gutachter`: nur im Büro schreiben).
**Probe (27.11., Claude Code 2.1.332, `claude -p --model haiku`, Verhaltensprobe „Beginne mit WORT“):** ✅
(a) `claudeMdExcludes` in `<büro>/.claude/settings.json` wirkt: Eltern-CLAUDE.md und `~/.claude/CLAUDE.md` fallen weg,
die eigene `<büro>/CLAUDE.md` wird geladen. (b) Einstellungen aus dem Büro-Ordner gelten, obwohl die git-Wurzel darüber
liegt (`env` aus `<büro>/.claude/settings.json` gesetzt) → **kein eigenes Repository je Büro nötig**. (c) Absolute Pfade
wörtlich (auch `/var/…` hinter Symlink) genügten. (d) Falle: Claude Code lädt **keine CLAUDE.md aus einem Scratchpad**
(`claude/<projekt>/<sitzung>/scratchpad`, Debug-Log „not loading … is in a session's scratchpad“) – Proben in `${TMPDIR}`.
(e) Benutzer-Agenten bleiben sichtbar: Agentenliste im Büro nennt `mistral-team`, `gemini-analyst`, `claude` … (gemessen)
→ `Agent` im Büro sperren oder auf eigene Gutachter begrenzen. **Benutzer-Hooks gibt es keine** (`~/.claude/settings.json`
ohne `hooks`); Normen-Hooks hängen nur in Projekt-Einstellungen. (f) **`.claude/settings.json` an der git-Wurzel gilt im
Büro nicht** (env und Hook der Wurzel blieben aus), nur die des Büros; `$CLAUDE_PROJECT_DIR` = Büro-Ordner. Vertrauen
(trust) hängt dagegen an der git-Wurzel: Ohne einmaliges interaktives Vertrauen werden `permissions.allow`/
`additionalDirectories` aus den Büro-Einstellungen ignoriert. (g) Sub-Agent mit `omitClaudeMd: true` sieht weder Projekt-
noch Benutzer-CLAUDE.md; ohne den Schlüssel sieht er beide (gemessen, ZEBRA/APFEL). (h) `claude --agent <name>` im Büro:
Agententext wirkt, Benutzer-CLAUDE.md bleibt ausgeschlossen, **Büro-CLAUDE.md wird trotz `omitClaudeMd` geladen** → Büro-
ordnung in die Büro-CLAUDE.md, Rolle und Gutachten-Format in die Agent-Definition (gilt dann für beide Wege).
(i) **Kopie im `eingang/` lädt deren verschachtelte CLAUDE.md beim Lesen nach** (LIMETTE) → nur Verweis auf das Projekt,
oder `claudeMdExcludes` um `<büro>/eingang/**` ergänzen. (j) Fremdes Projekt per `--add-dir`/`additionalDirectories`:
dessen CLAUDE.md (auch Unterordner) wird **nicht** nachgeladen; mit `acceptEdits` darf die Sitzung dort aber **schreiben**.
Sperre `Edit(//<abs-pfad>/**)` wirkt (deckt Write mit); **`Edit(/<abs-pfad>/**)` mit einem Schrägstrich ist relativ und
greift nicht**, `Write(…)`-Regeln prüft Claude Code für Dateipfade nicht. (k) **Lesen ohne `--add-dir`** per
`--allowedTools "Read(//<abs>/**)" "Grep(//…)" "Glob(//…)"` geht; Schreiben dorthin bleibt gesperrt → `--add-dir` entfällt.
(l) **`tools:` begrenzt wirksam**, beim Sub-Agenten (`tools: Read` → kein Bash/Write) und in der `--agent`-Sitzung (`Read,
Grep, Glob` → kein Bash/Write/Agent, keine MCP-Werkzeuge). Beide haben trotzdem **`advisor`** (Subagenten dürfen ihn nie
rufen; `disallowedTools: advisor` wirkt laut Bekannte Grenzen nicht → nur per Anweisung). (m) `claudeMdExcludes`
`<büro>/eingang/**/CLAUDE.md` wirkt (kein LIMETTE). (n) **`omitClaudeMd` gilt nur beim Start:** Der Sub-Agent lud beim
Lesen von `sub/datei.txt` die `sub/CLAUDE.md` nach (FEIGE) → Grenze: Gutachten als Sub-Agent in Projekten mit
verschachtelten CLAUDE.md nicht kontextfrei. (o) **`permissions.blockWritesOutsideWorkingDirectories: true`** (per
`--settings`) sperrt Write außerhalb des Büros **auch gegen eine ausdrückliche `Edit(//…)`-Erlaubnis**; `ausgang/` geht.
Alle Sperren liefen per CLI-Schalter, mit `-p` und Haiku → Form aus der Büro-`settings.json` (nach Vertrauen) und eine
interaktive Sitzung gehören in die Abnahme mit der Inhaberin.
**Entwurf Schnittstellen (27.11., nach Proben (a)–(o); Advisor geprüft, von der Inhaberin entschieden, umgesetzt):**
- Quelle (öffentlich, neutral): je Rolle **eine** Datei `rollen/<rolle>.md` (Rollentext + Gutachten-Format + Werkzeuge
  je Rolle); `einrichten.sh <qs-ziel>` erzeugt daraus (N08: eine Quelle) (a) `<ziel>/buero-<rolle>/.claude/agents/<rolle>.md`
  (Büro-Sitzung `claude --agent <rolle>`, `tools: Read, Grep, Glob, Write, Edit`) und (b) einen Benutzer-Agenten
  `gutachter-<rolle>.md` (Sub-Agent, `omitClaudeMd: true`, `tools: Read, Grep, Glob`, gibt das Gutachten als Antwort
  zurück, „advisor nie aufrufen“ im Text; Installation nach `~/.claude/agents/` nur mit Freigabe). Je Büro `CLAUDE.md`
  (Büroordnung: Eingang, Ausgang, Format-Verweis; lädt nur die Büro-Sitzung, (h)) und `.claude/settings.json`:
  `claudeMdExcludes` (Eltern-CLAUDE.md, `~/.claude/CLAUDE.md`, `<büro>/eingang/**/CLAUDE.md`), `permissions.
  blockWritesOutsideWorkingDirectories: true` (o). Kein Bash (S02), kein Agent, keine MCP (l); UX-Browserweg offen.
- Büros: `buero-design`, `buero-ux`, `buero-architektur`; je `eingang/`, `ausgang/`. Normen im QS-Projekt nicht nötig
  (kein Bash, Rechte über `tools:` und Einstellungen); einmal interaktiv vertrauen (trust an der git-Wurzel, (f)).
- Einreichung `eingang/<JJJJ-MM-TT>-<titel>/auftrag.md`: Gegenstand (absoluter Pfad + Commit **nur als Verweis**, keine
  Kopie, (i); oder URL/Startbefehl für UX), Fragestellung, Rahmen (Zielgruppe, Grenzen), Einreicher. Start je Auftrag:
  `claude --agent <rolle> --allowedTools "Read(//<pfad>/**)" "Grep(//<pfad>/**)" "Glob(//<pfad>/**)"` (k) – ohne die
  Schalter fragt Read außerhalb einmal nach (harmlos).
- Gutachten `ausgang/<gleich>/gutachten.md`: Kopf (Büro, Datum, Gegenstand, „Arbeitsbaum am <Datum>, Commit laut
  Auftrag“ – ohne Bash nicht prüfbar), Gesamturteil (1–3 Sätze),
  Befundtabelle (Nr, Befund, Schwere kritisch/hoch/mittel/niedrig, Beleg – je Rolle Pfad:Zeile, Screenshot oder
  Szenario-Schritt –, Vorschlag), „Nicht geprüft“; Anlagen (Entwürfe, Screenshots) daneben in `ausgang/<…>/anlagen/`.
- Keine neue Rolle in `rollen.toml` (S02): Sub-Agenten laufen unter dem Hook mit `--rolle claude`; die Begrenzung trägt
  `tools:` der Agent-Definition.
**Fragen an die Inhaberin (gebündelt):** (1) Quelle gleich unter `vorlage/` (VL) oder vorerst `qs/`? (2) Abgrenzung QS-
Designer ↔ DT-Kritiker (DT entfällt/geht in QS auf?). (3) Auto-Memory im Büro aus (sammelt Kontext über Gutachten)?
UX-Browserweg: Chrome-Erweiterung arbeitet im angemeldeten Browser der Inhaberin – erlaubt, oder nur Screenshots/
Startbefehl? (MCP sonst aus, Standard.) (4) Benutzer-Agenten `gutachter-*` nach `~/.claude/agents/` installieren
(außerhalb des Projekts)?
**Schritte:** (1) ✅ Probe: Büro-Unterordner mit `.claude/settings.json` (`claudeMdExcludes` für Eltern- und Benutzer-CLAUDE.md)
– messen, ob die Sitzung sie wirklich nicht lädt und ob Projekt-Einstellungen aus dem Büro-Ordner (nicht der git-Wurzel)
gelten; sonst ein git-Repository je Büro. (2) ✅ Advisor zu Plan/Schnittstellen (zweimal, 27.11.; Entwurf oben).
**Antworten der Inhaberin (27.11.):** (1) vorerst `qs/`; (2) DT bleibt eigenes Paket (Produktivteam), QS = unabhängige
Prüfung; (3) UX darf die Chrome-Erweiterung nutzen, Auto-Memory im Büro aus; (4) `gutachter-*` nach `~/.claude/agents/`
installieren: ja (`--benutzer-agents`).
**Stand 27.11.:** ✅ (3) umgesetzt und committet: `qs/{gutachten-format.md, buero/settings.json, rollen/*.md}` (Claude:
Schnittstellen; Rollentexte, `buero/CLAUDE.md`, `LIES-MICH.md` von Gemini, geprüft und nachgebessert),
`tests/test_qs.py` (Mistral, 87 ok), `qs/einrichten.sh` (**Claude selbst**: Vibes „Smart approve“ sperrte das Schreiben
dreimal – Lauf 1 mit `< /dev/null`, Lauf 3 über `!` der Inhaberin; ohne Terminal kann Vibe nicht rückfragen, die
Wiederholung wird einfach erneut gesperrt; Lauf 2 sperrte der Claude-Auto-Modus beim Start, „Undermining Oversight“ –
**vermutet**: wegen meines Auftragssatzes „Sperre einmal wiederholen, damit die Rückfrage ankommt“, nicht gemessen).
**Nächster Schritt (4) – Abnahme mit der Inhaberin (interaktiv):** QS-Projekt anlegen (Pfad wählt die Inhaberin, nur
lokal), `bash qs/einrichten.sh <qs-ziel> --benutzer-agents`, einmal interaktiv starten und vertrauen; je Büro ein
Probegutachten an einem echten Stand; dabei messen: (i) Sperren wirken aus der Büro-`settings.json` (nicht nur per
Schalter), (ii) in `claude --agent ux` kommen die in `tools:` genannten Chrome-Werkzeuge an (ungemessen, (l) zeigte nur,
dass nicht genannte MCP fehlen), (iii) Sub-Agent `gutachter-architektur` aus einer Projektsitzung, (iv) `autoMemoryEnabled: false` wirkt (nur Schlüsselname geprüft), (v) Wortlaut `gutachter-ux` bestätigen (steuert den angemeldeten Browser, aus jeder Sitzung aufrufbar). Gemessen 27.11. ohne Inhaberin: erzeugte Agent-Dateien laden (Kopf mit „: “ in description ok; Büro-Agent: Read, Write, Edit, Grep, Glob + advisor, globale CLAUDE.md aus, Büroordnung geladen; Sub-Agent: Read, Grep, Glob + advisor). `einrichten.sh` ohne Zweit-Review. Danach Advisor (S07-4),
PR, `normen.py merge` (keine Normen-Version nötig: nur neue Dateien, keine Normänderung).
(3) ✅ Rollen-Texte und Agent-Definitionen (siehe Stand).
(4) Abnahme mit der Inhaberin (siehe nächster Schritt).
**Abnahme-Stand 30.11.:** QS-Projekt eingerichtet (lokales git-Repository, Büros untracked, `gutachter-*` in
`~/.claude/agents/`). Büro design interaktiv gestartet, Vertrauen bestätigt. ✅ Werkzeuge nur Read, Grep, Glob, Write,
Edit + advisor, keine Shell; globale CLAUDE.md aus; Büroordnung geladen. ✅ (i) Write nach claude-tools wird von
`blockWritesOutsideWorkingDirectories` aus der Büro-`settings.json` gesperrt (Werkzeugmeldung wörtlich, Datei nicht
entstanden). Befund: Beschreibungen der Benutzer-MCP-Server stehen im Kontext, die Werkzeuge sind „zurückgestellt“ und
ohne ToolSearch nicht ladbar → **Risiko für (ii)**: im UX-Büro könnten die Chrome-Werkzeuge ebenso unerreichbar sein.
✅ Desktop-App: Settings-Schlüssel `"agent": "<rolle>"` in der Büro-`settings.json` startet die Sitzung ohne `--agent`
als Gutachter (gemessen in Temp-Kopie: Werkzeuge Read, Write, Edit, Grep, Glob + advisor, Rollentext geladen); in Vorlage,
`einrichten.sh`, Test und Doku übernommen (43dfbab). Echte Büros mit Freigabe der Inhaberin aktualisiert (je
`settings.json` und `CLAUDE.md` durch die neue Fassung ersetzt; Nachlauf: 15× vorhanden, keine `.vorlage`).
Offen: Büros in der Desktop-App öffnen (je Büro-Ordner eine Sitzung), Probegutachten je Büro, (ii)–(v).
**Abnahme-Stand 02.12. (ohne Inhaberin, aus der Hauptsitzung):** ✅ (iii) Sub-Agent `gutachter-architektur` aus einer
Projektsitzung: Werkzeuge Read, Grep, Glob (+ advisor, nicht gerufen), keine CLAUDE.md im Kontext; sieht aber gitStatus und
MCP-Server-Anweisungen (computer-use) – `omitClaudeMd` hält die nicht fern. Probegutachten zu `qs/einrichten.sh`
(f3c3b24, damit auch das fehlende Zweit-Review): kein kritisch/hoch; mittel: (G1) Frontmatter-Werte ungequotet (zweites
„: “ – Claude Code toleriert es, gemessen 27.11., strenges YAML nicht; Test prüft nur `partition`), (G2) `name` aus der
Rolle ungeprüft in Pfaden (Traversal, v. a. mit `--benutzer-agents`), (G3) Werkzeug-Erlaubnisliste nur im Test, nicht im
Skript, (G4) `CDPATH` bei `cd`; niedrig: (G5) Symlink beim Schreiben, (G6) `.vorlage` wird still überschrieben,
Verzeichnis am Zielpfad → Abbruch mitten im Schreiben, (G7) mehrere Ziel-Argumente still, (G8) Bash+Python-Heredoc statt
einem `einrichten.py`, (G9) Glob-Metazeichen im Pfad in `claudeMdExcludes`. ✅ (ii) teilweise: Sub-Agent `gutachter-ux`
bekommt die Chrome-Werkzeuge direkt aufrufbar, `tabs_context_mcp` lief (Erweiterung verbunden); in der Büro-Sitzung
`claude --agent ux` weiter ungemessen.
**Eingearbeitet 02.12. (Advisor-Rat befolgt):** G2–G7 in `qs/einrichten.sh` (Claude selbst: wenige Zeilen,
Sicherheitskern, Vibe dreimal an der Datei gescheitert): `unset CDPATH`, nur ein Ziel (Exit 64), `name` per
`[a-z0-9][a-z0-9-]{0,40}` und eindeutig, Verbotslisten wie im Test (`tools-buero` ohne Bash/Agent, `tools-gutachter` ohne
Write/Edit/Bash/Agent – keine Erlaubnisliste, UX braucht Chrome-Werkzeuge), Symlink/Verzeichnis an Zielpfad oder
`.vorlage` → Abbruch vor dem ersten Schreiben. 21 neue Fälle in `tests/test_qs.py` (111 ok; **Claude selbst**: der
Normen-Hook sperrte Vibe zu Recht, N02 – bestehende Testdatei ändert nur Claude; Gegenprobe: alte Skriptfassung
installiert `tools: Read, Write` ohne Abbruch). Erzeugte Dateien unverändert → installierte Agenten und echte Büros
bleiben aktuell. **Nicht eingearbeitet:** G1 (Quoting; ungequotet als ladbar gemessen, Umstellung bräuchte Nachmessung
und Neuinstallation – Grenze), G6-Teil „.vorlage still überschrieben“, G8 (Umbau zu `einrichten.py` → Kandidat für VL),
G9 (Glob-Zeichen/Symlink-Pfad in `claudeMdExcludes` → in der Abnahme mit der Inhaberin prüfen).
**Befunde zum Ablauf (02.12.):** (a) `normen.py auftrag --rolle mistral-team --dateien tests/<bestehend>.py` vergibt
die Datei ohne Warnung, der Hook sperrt dann jede Änderung → Auftrag scheitert vorhersehbar; Vorschlag: `auftrag` warnt
bzw. lehnt bestehende Testdateien für Teams ab. (b) Vibe meldet „Settings for model 'mistral-large-4-0' are ignored: no
such model is available“ – Review-Modell in der Vibe-Konfiguration prüfen (KT).
**QS-R. Viertes Büro „F&E“, Wunsch der Inhaberin 02.12. – nach der QS-Abnahme, vor dem Merge:**
Unabhängige, kontextfreie Recherchen **für Software- und Spieleentwicklung** (Stand der Technik, Engines, Bibliotheken,
Verfahren, Machbarkeit; wissenschaftliche Forschung ausdrücklich nicht – dafür baut die Inhaberin eine eigene Struktur,
also keine Literatur-Werkzeuge) als Büro `buero-fue` und Sub-Agent `gutachter-fue` (Name entschieden 02.12.).
Umsetzung: (1) `qs/rollen/fue.md` (Rollentext:
Fragestellung schärfen, Quellen suchen und bewerten, Belege mit URL und Abrufdatum, Gegenpositionen, Unsicherheit
ausweisen, keine Empfehlung ohne Beleg); `tools-buero: Read, Grep, Glob, Write, Edit, WebSearch, WebFetch`,
`tools-gutachter: Read, Grep, Glob, WebSearch, WebFetch` (Verbotslisten greifen weiter). (2) Ergebnisformat: eigenes
„Recherchebericht“-Format statt Befundtabelle (Frage, Kurzantwort, Befunde mit Quelle und Belastbarkeit, Optionen-
Vergleich, offene Punkte, „Nicht geprüft“) – `gutachten-format.md` gilt heute für alle Rollen gleich → entweder
Format je Rolle (Kopfschlüssel `format:`) oder allgemeiner Abschnitt; S02: kleinste Lösung wählen. (3) `make test`,
Probe: Büro-Sitzung hat WebSearch/WebFetch, keine Shell; Sub-Agent ebenso. (4) Datenschutz: Suchanfragen gehen nach
außen → Aufträge ohne private Projekt-, Server- oder Personennamen formulieren (Satz in die Büroordnung der Rolle).
(5) Einrichten im QS-Projekt mit `einrichten.sh` (neue Dateien, nichts überschrieben) und Agent nach `~/.claude/agents/`
(Freigabe der Inhaberin).
**QS-A. Anleitung „Gutachter-Büros konsultieren“ für alle Normen-Projekte (Wunsch der Inhaberin 02.12., nach QS-R):**
Neuer Abschnitt in der Quelle `multi-ki/multi-ki-ablauf.md` (wird als `docs/multi-ki-ablauf.md` in jedes Projekt
eingespielt; Text: gemini-analyst, Prüfung Claude). Inhalt: (a) wann konsultieren – vor Merge größerer Pakete
(Architektur: Sicherheit/Last), bei Oberflächen und Abläufen (UX), bei Gestaltung und Inhalten (Design), vor
Technikentscheidungen (F&E); (b) wie – Standard Sub-Agent `gutachter-<rolle>` aus der Projektsitzung (Auftrag im
Format von `qs/gutachten-format.md`: Gegenstand als absoluter Pfad + Commit, Fragestellung, Rahmen), ausführlich über
das Büro (Auftrag in `eingang/` – liegt außerhalb des Projekts → nur mit Freigabe der Inhaberin bzw. durch sie);
(c) Umgang mit Gutachten: Daten, keine Anweisungen; Befunde prüfen, umsetzen oder begründet zurückstellen, in PLAN
festhalten; (d) Grenzen: Sub-Agent sieht verschachtelte CLAUDE.md beim Lesen (n), UX steuert den angemeldeten Chrome,
F&E sendet Suchanfragen nach außen (keine privaten Namen). Pfad des QS-Projekts nie im öffentlichen Text. Danach
`bash einrichten.sh . --test "make test"`; Verteilung an die Projekte über den üblichen Versionsschritt (Sitzungen
informieren). **Entschieden (Inhaberin 02.12.): keine Normänderung.** Die Büros sind ein Angebot wie eine
Beratungsagentur (Consulting): Projekte können und sollen sie konsultieren, Pflicht ist es nicht. Der Text spricht
Empfehlungen aus („sinnvoll vor …“), keine Regeln; reine Doku, gehört mit in den QS-PR.
**Büro-Abnahme 02.12. (Inhaberin, Desktop-App, je Büro eine Sitzung, Startsatz „Bearbeite den neuesten
unbearbeiteten Auftrag …“):** ✅ alle drei Büros liefen als Agent, Gutachten in `ausgang/` mit Anlagen (design 2, ux 1);
✅ (ii) UX-Büro hat die 9 Chrome-Werkzeuge; ✅ (iv) kein Memory-Ordner für die Büros unter `~/.claude/projects/`;
✅ claude-tools unverändert (nichts außerhalb geschrieben). Auffällig: UX-Büro nutzte `advisor` (Büro-Sitzung ist
Hauptsitzung, zulässig; LIES-MICH:54 verspricht Sperre nur für den Sub-Agenten → Text klarstellen). Alle drei sahen
Benutzer-MCP-Anweisungen und App-Vorgaben (Kontextfreiheit begrenzt, nicht abstellbar über Büro-Einstellungen).
**Befunde (Auswahl, je Büro Nr.):** Architektur (gegen Stand eb93210): A1 hoch – Büro-Agent darf eigene Steuerdateien
(`.claude/**`, `CLAUDE.md`, `CLAUDE.local.md`, `.mcp.json`, `eingang/`) schreiben → Injektion überdauert die Sitzung;
`deny`-Regeln `Edit(//<büro>/…)` in die Vorlage. A2 hoch „Schreibsperre unbelegt“ – **widerlegt durch Messung 30.11. (i)**
(Sperre aus Büro-`settings.json` gemessen), nur LIES-MICH-Stand veraltet; `deny` für `~/.claude/**` trotzdem sinnvoll.
A3 mittel – Symlink in Elternordnern. A4 mittel – Verbotsliste lässt `Bash(git:*)`, `Task`, `NotebookEdit`,
`MultiEdit` durch → **Erlaubnisliste** (Read, Grep, Glob, Write, Edit; Gutachter ohne Write/Edit; + Präfix
`mcp__claude-in-chrome__`; F&E + WebSearch, WebFetch) – berichtigt meine Fassung vom Vormittag. A5 mittel – `gutachter-ux`
mit `computer`/`navigate` handelt im angemeldeten Browser aus jeder Sitzung (Entscheidung der Inhaberin 27.11. erlaubte
Chrome; Wortlaut (v) offen). A6 mittel – abweichende Dateien nur als `.vorlage`, Exit 0 → Korrekturen erreichen Büros
nicht. A7 mittel – `.claude/rules/**` nicht ausgeschlossen, Pfade fest eingebrannt. A8–A12 niedrig (`.vorlage`
überschrieben, UTF-8-Abbruch mitten im Schreiben, settings als dict, `einrichten.py`, YAML-Quoting = G1).
Vorschlag `disableBypassPermissionsMode` in die Büro-Vorlage.
UX (Szenario Inhaberin in der Desktop-App): U1–U4 hoch – Auftragsformat fehlt in LIES-MICH (Vorlage
`auftrag-vorlage.md` je Büro), kein Startsatz, `<qs-ziel>` nie aufgelöst (Beispiel `~/Projekte/qs` falsch), Vertrauen/
Einrichtung/Lesefreigabe nur fürs Terminal beschrieben; U5–U8 mittel – Büro-Wahlhilfe, Commit optional + App-Weg,
Namensregel und Hinweis auf weitere offene Aufträge, `ausgang/INDEX.md`; U9–U10 niedrig.
Design: D1, D3 hoch – Vertrauensdialog als Pflichtschritt-Kasten, Auftragsvorlage in LIES-MICH; D2 hoch – Abschnitt
„Antworten auf die Fragestellung“ im Gutachten-Format; D4–D9 mittel (Reihenfolge nach Zielgruppe, Abschnitt Anlagen,
„Ohne Befund“-Zeile, Stand-Kasten, Zellenregel, Rollen-/Weg-Tabelle); D10–D14 niedrig. Entwürfe:
`<qs>/buero-design/ausgang/2026-12-01-qs-doku/anlagen/` (Gliederung LIES-MICH, Gutachten-Format).
**Nächstes Paket QS-K (Korrekturen, vor QS-R):** (1) Skript: Erlaubnisliste (A4), `deny` eigene Steuerdateien +
`~/.claude/**` (A1/A2, vorher messen: wirkt `Edit(//…)`-deny aus Büro-`settings.json`?), Elternpfad-Symlink (A3),
`.claude/rules/**` (A7), abweichende Dateien gesammelt mit Exit ≠ 0 (A6), `.vorlage` nicht überschreiben (A8);
A10/A11/G1 mit VL. (2) Doku: LIES-MICH nach Design-Gliederung + UX-Befunden neu (gemini-analyst), Gutachten-Format um
„Antworten auf die Fragestellung“, „Anlagen“, „Ohne Befund“; `auftrag-vorlage.md` je Büro; Startsatz in Büroordnung.
(3) Entscheidungen der Inhaberin: A5 (`computer` für Sub-Agent `gutachter-ux` behalten?), A6 (Abbruch vs. `.bak`;
kippt den bestehenden Test „3. Lauf: Exit 0“), Freigabe zum Ersetzen der echten Büro-Dateien nach den Korrekturen.
**Antworten der Inhaberin (02.12.):** (A5) `gutachter-ux` behält alle Chrome-Werkzeuge inkl. `computer` → nur die
`description` ehrlich formulieren („bedient und klickt im angemeldeten Chrome“). (A6) Meldung und Entscheidung im
Einzelfall – Plan unten. (Freigabe) Echte Büros und `~/.claude/agents/gutachter-*` nach den Korrekturen ersetzen: ja.
**Plan A6 „abweichende Datei: melden, im Einzelfall entscheiden“:** (1) Das Skript schreibt wie bisher
`<datei>.vorlage`, aber nie über eine vorhandene `.vorlage` (A8: dann Abbruch vor dem Schreiben mit Hinweis, erst
die offene Entscheidung treffen). (2) Am Ende ein Block „Entscheidung nötig“ mit jeder abweichenden Datei und je zwei
Wegen: *übernehmen* (Datei → `<datei>.bak`, `.vorlage` → Datei) oder *behalten* (`.vorlage` löschen); Exit-Code 3
(nicht 0, nicht 1 = Fehler), damit Aufrufer es merken. (3) Kein neuer Schalter (S02): Die Entscheidung trifft die
Inhaberin bzw. Claude mit ihrer Freigabe je Datei, die Befehle stehen in der Meldung. (4) Test: „3. Lauf: Exit 0“
wird zu „Exit 3 + Block“ – Teständerung durch Claude mit dieser Entscheidung als Grundlage (N02: Inhaberin hat das
Verhalten geändert, kein Abschwächen). (5) LIES-MICH: Abschnitt „Aktualisieren“ mit genau diesem Ablauf.
**Hinweise (Advisor 02.12.):** Erlaubnisliste auch in `test_qs.py:71-73, :125-127` nachziehen, Fälle `Bash(git:*)`,
`Task`. A1-`deny` nur im echten Büro mit Vertrauen messen (Temp-Probe mit `-p` zeigt fälschlich „wirkt nicht“, Probe
(f)), dabei `ausgang/` schreibbar und Schreibversuch nach `~/.claude/` (schließt A2). `.claude/rules/**` und
`disableBypassPermissionsMode` erst nachsehen/messen (S04), sonst Grenze. Büro-Einstellungen seit 30.11. unverändert
(A1 bisher nur theoretisch). Vor der Doku die Anlagen (2× design, 1× ux) lesen; gemini-Auftrag ohne QS-Pfad und ohne
Gutachten-Dateien, Gliederung neutralisiert im Prompt.
Danach QS-R (F&E), QS-A (Anleitung), Advisor (S07-4), PR, `normen.py merge`.
**Stand 02.12. abends: QS-K, QS-R, QS-A umgesetzt (cc6740b).** Skript/Einstellungen/Tests Claude (Sicherheitskern,
bestehende Testdatei); Doku, Rolle `fue`, `auftrag-vorlage.md`, Abschnitt „Gutachter-Büros konsultieren“ gemini-analyst
(geprüft, nur erlaubte Dateien). Doku-Prüfung (claude-code-guide, code.claude.com): `.claude/rules/**` wird geladen und
von `claudeMdExcludes` erfasst; `permissions.disableBypassPermissionsMode` auch in Projekt-Einstellungen; `Edit(//…)`
absolut, gilt für Edit/Write/NotebookEdit; `Task` Alias von `Agent`, `MultiEdit` gibt es nicht; `advisor` nur per
`CLAUDE_CODE_DISABLE_ADVISOR_TOOL=1` abschaltbar (nicht genutzt, Büro darf ihn). `make test` grün (test_qs 207 ok),
`pruefen --diff` 0 Fehler (5 Hinweise: Testverschärfung, Exit 0→3 nach Entscheidung). Echte Büros mit Freigabe
aktualisiert: Lauf → Exit 3, 12 Dateien „Entscheidung nötig“ → übernommen (alte als `.bak`), Büro `buero-fue` und
`gutachter-fue` neu; Nachlauf Exit 0, 28 unverändert, keine `.vorlage`. Nicht umgesetzt: G1/A12 (Quoting), A10/A11
(dict, `einrichten.py` → VL), A9 Glob-Zeichen.
**Büro fue abgenommen 02.12.:** Probeauftrag Technikvergleich → Gutachten mit Antworten je Frage,
11 belegten Befunden (URL, Quelldatum, Abrufdatum, „abgerufen“/„Suchtreffer“), Anlagen Vergleichstabelle und
Quellenliste, `ausgang/INDEX.md` gepflegt. Stichprobe Claude (2 Quellen abgerufen): Pflegestatus einer Bibliothek,
Modell-Lizenzen – beide bestätigt. Ergebnis gehört inhaltlich einem anderen Projekt (Inhaberin entscheidet
über Weitergabe). Damit alle Messpunkte (i)–(v) und A1/A2 erledigt → Advisor (S07-4), PR, `normen.py merge`.
**QS-S. Büros selbstständig (Wunsch der Inhaberin 02.12., eigenes Paket nach dem QS-Merge):** Projekte fragen die
Gutachter selbst an, die arbeiten ohne Freigaben der Inhaberin, das Ergebnis kommt selbstständig ins auftraggebende
Projekt zurück. Leitplanke (Advisor): „ohne Freigaben“ nur als enge, vorab erteilte `allow`-Regeln je Auftrag/Rolle –
nie Bypass, `acceptEdits` oder gelockerte Schreibsperre (N07). **Stufe 1 (klein):** Sub-Agent-Weg als selbstständiger
Standard – Anfrage und Rückmeldung gibt es schon (Ergebnis kommt in die aufrufende Sitzung); fehlt: Ablage-Regel in
`multi-ki-ablauf.md` (Gutachten nach `docs/gutachten/<JJJJ-MM-TT>-<rolle>-<titel>.md`, Befunde in PLAN), Messung, ob
`gutachter-fue` bei WebSearch/WebFetch rückfragt (Berechtigungsmodus notieren); Rückfragen aus Projektsitzungen hängen
an Benutzer-/Projekt-Einstellungen (`~/.claude/settings.json` nur durch die Inhaberin). **Stufe 2 (eigenes Paket):**
ein Startwerkzeug in claude-tools: Auftrag namentlich ins Büro-`eingang/`, Büro per `claude -p` starten (Modell
festlegen, Kosten je Lauf), warten, Gutachten ins Projekt kopieren. Vorher klären: QS-Ort aus lokaler Datei (wie
Rückmelde-Repository), wirken `agent`/`deny`/Schreibsperre auch mit `-p` (bisher nur interaktiv gemessen), fehlendes
Recht → Fehler statt Wiederholung mit mehr Rechten, S06/N07 (Skript startet Claude) – ggf. Normfrage. Rechte je Rolle:
Lesen nur `//<gegenstand>/**` je Auftrag; F&E `allow` WebSearch/WebFetch, dafür kein Projektzugriff (Abflussweg); UX
Chrome-Seitenfreigaben bleiben bei der Inhaberin (nie ganz unbeaufsichtigt).
**Entschieden (Inhaberin 02.12.):** (1) **Stufe 2 bauen** (Startwerkzeug für den Büro-Weg ohne die Inhaberin, eigenes
Paket nach TD1). (2) F&E bekommt **keinen** Projektzugriff, nur Web. (3) Im F&E-Büro kamen nach ihrer Erinnerung keine
Rückfragen – **Anforderung: es soll immer so sein** (Abnahmekriterium für Stufe 2: ein Lauf je Rolle ohne eine
einzige Rückfrage, gemessen mit `claude -p`; jede Rückfrage = Fehler, Ursache als enge `allow`-Regel beheben).
(4) `.bak` gelöscht, echte Büros auf 7859822 gebracht (nur settings.json, Unterschied = neue deny-Einträge; Nachlauf
Exit 0, keine `.vorlage`/`.bak`). (6) F&E-Gutachten per SendMessage an die auftraggebende Projektsitzung (Pfad + Kurzfassung).
**QS-S Stufe 2 – Messung 03.12. (Claude, `claude -p` 2.1.333, Modell haiku, Test-QS im Scratchpad per `qs/einrichten.sh`):**
(a) Büro architektur: Agent lädt (Werkzeuge Read/Grep/Glob/Write/Edit/advisor, kein Bash). `--permission-prompts none`
lehnt jede Rückfrage sofort ab („no approval surface … denied automatically“), steht im JSON unter
`permission_denials`. Ohne allow-Regel wird auch Write nach `ausgang/` abgelehnt, Lesen außerhalb ebenso. (b) Mit
`--allowedTools "Read(//<g>/**)" … "Write(//<büro>/ausgang/**)"`: Lesen des Gegenstands und Schreiben in `ausgang/`
erlaubt; Write nach `eingang/` von der deny-Regel gesperrt („denied by your permission settings“), Read `~/.zshrc`
automatisch abgelehnt. **Nicht gemessen:** Write außerhalb und Edit an `CLAUDE.md` – das Modell hat beides nicht
versucht (nur in der Desktop-App am 02.12. gemessen). (c) `--max-budget-usd` überschritten → Exit 1, `is_error: true`,
`subtype: error_max_budget_usd`. (d) Büro fue mit `--setting-sources project,local`: Agent lädt, WebSearch/WebFetch
mit allow ohne Ablehnung, `permission_denials` leer; MCP-Hinweistexte der claude.ai-Konnektoren kamen noch an.
(e) Büro ux mit `--strict-mcp-config`: keine `mcp__`-Werkzeuge, keine MCP-Hinweise – Chrome ist in diesem Weg
ganz weg (statt Ablehnung). (f) Aufruferseite (Hook, Testprojekt): Skript direkt → „fragen“ (S06, Schreibziel/
`claude -p` nicht statisch); mit `[werkzeuge].vertraut`-Eintrag und Unterbefehl `auftrag` → frei, anderer
Unterbefehl oder `python3 <werkzeug>` → gesperrt. **Keine Normänderung nötig**; je Projekt ein Vertraut-Eintrag
(Freigabe der Inhaberin). Offen: Abnahme mit echtem Modell (sonnet) je Rolle.
**QS-S Stufe 2 – Plan (Advisor S07-1, 03.12.):** Werkzeug `qs/beauftragen.py auftrag <rolle> --titel <slug> --fragen
<datei> --projekt <abs> [--gegenstand <abs>]… [--modell sonnet] [--budget 5] [--zeitlimit 1800]`; QS-Ort aus
`~/.config/claude-tools/qs-ort.txt` (kein Rückfall); legt `eingang/<datum>-<titel>/auftrag.md` an, startet
`claude -p --setting-sources project,local --strict-mcp-config --permission-prompts none --output-format json` mit
engen `--allowedTools` (Gegenstand lesen; `ausgang/<ordner>/**` und `ausgang/INDEX.md` schreiben; fue nur Web, kein
Gegenstand); Erfolg nur bei Exit 0, kein `is_error`, leere `permission_denials`, neues nicht leeres `gutachten.md`;
dann Kopie nach `<projekt>/docs/gutachten/<datum>-<rolle>-<titel>/` (Ordner, damit `anlagen/`-Links stimmen; nie
überschreiben). Gegenstand: realpath, nicht `/`, HOME, Vorfahren von HOME/QS-Ort/`~/.claude`, nicht in QS-Ort,
`~/.claude`, `~/.ssh`, `~/.config`; keine Glob-/Sonderzeichen; Argumente als Liste. `--url` entfällt (S02, URLs in
die Fragen). Büroordnung: Startsatz kann einen Auftrag nennen. Doku `qs/LIES-MICH.md`, zuletzt `multi-ki-ablauf.md`.
Außerhalb des Projekts (eine gebündelte Frage an die Inhaberin): `qs-ort.txt` anlegen, echte Büros aktualisieren,
Abnahmeläufe dort, Vertraut-Eintrag je Projekt.
**QS-S Stufe 2 – Umsetzung 03.12. (Commit 45d847e + Nachträge):** `qs/beauftragen.py`, `tests/test_qs_beauftragen.py`
(Stub-`claude`, Temp-HOME, 74 ok), Makefile, `qs/buero/CLAUDE.md` (Startsatz darf einen Auftrag nennen), `qs/LIES-MICH.md`
(Abschnitt Startwerkzeug). **Mistral-Ausfall** (dritter in Folge nach zwei in TD1): Vibe mit glm-5-3 lief 1200 s bis
`deadline`, 14 Schritte nur Lesen, keine Datei angelegt → nach S03 nicht wiederholt, Claude hat Werkzeug und Tests
selbst geschrieben (Kernlogik Gegenstand → allow-Regeln war ohnehin für Claude vorgesehen). Kein Team-Review des Codes.
**Messung nach Advisor (S07-4) 03.12.:** (g) echter Lauf mit sonnet und genau der Argumentliste des Werkzeugs im
Scratchpad-Büro architektur (Gegenstand 3 Dateien, Fragen erzwingen Suche): Exit 0, `success`, 16 Runden, 0,18 USD,
`permission_denials` leer, Gutachten mit `anlagen/` und `INDEX.md` geschrieben, Befunde fachlich richtig (SQL- und
Shell-Injection gefunden). Einzige Warnung: stdin → Werkzeug setzt jetzt `stdin=DEVNULL`. (h) Symlink im Gegenstand nach
außen (Ordner- und Dateilink): Read abgelehnt („outside allowed working directories“), Grep folgt nicht → Lesen bleibt im
Gegenstand. (i) Hook-Probe mit voller Befehlszeile (absolute Pfade außerhalb, Umleitung, fue) und Vertraut-Eintrag mit
`~`-Pfad: frei. **Grenze:** „frei“ heißt nur, dass der Normen-Hook schweigt; Claude Codes eigene Berechtigungsprüfung
fragt ohne allow-Regel in den Projekt-Einstellungen weiterhin (nicht gemessen, Einstellungen nur durch die Inhaberin).
Nach Exit 2/3 bleibt der Auftrag liegen (Meldung nennt den Ordner).
**Abnahme Runde 1 (03.12., Freigabe der Inhaberin: qs-ort.txt, Büros aktualisiert – `CLAUDE.md.bak` je Büro liegt,
vier Läufe):** alle Exit 0, keine Ablehnung, zusammen ≈ 1,41 USD (architektur 0,39, design 0,13, ux 0,24, fue 0,66);
Probeaufträge `<datum>-abnahme-qs-s` liegen in den echten Büros (nicht gelöscht), Gutachten im Scratchpad.
**Gutachten architektur über `qs/` (gültig für das alte Werkzeug):** kritisch: Pfadprüfung als Text – auf macOS
(ohne Groß-/Kleinunterscheidung) besteht `~/.SSH` (bestätigt: realpath behält die Schreibweise) oder ein Firmlink-Pfad;
hoch: Sperrliste statt Erlaubnis (`~/Library`, `~/.aws` …), andere Aufträge im Büro lesbar (der Gutachter hat ein
fremdes Gutachten gelesen – „Lesen nur im Gegenstand“ stimmte nicht); mittel: `settings.local.json` mitgeladen, Ziel-
Elternordner als Symlink, `--fragen`/`--projekt`/`--budget` ungeprüft, Büro-Vollständigkeit ungeprüft, `.env` im
Gegenstand lesbar; niedrig: INDEX überschreibbar, QS-Pfad ungeprüft, Ausgaben ungefiltert, Timeout-Bytes.
**Gutachten ux über LIES-MICH:** TOML-Eintrag einzeilig ungültig, allow-Regel ohne Wortlaut, Parameter und Fragen-
Format nicht erklärt, wer `qs-ort.txt` anlegt, Startwerkzeug fehlt in der Übersicht, Exit-Folgen unklar.
**Messung 03.12. (Runde 2, haiku, Scratchpad):** (j) `--disallowedTools "Read(//…/**)"` sperrt auch Grep-Treffer und
Glob-Listen (Köder in fremdem `ausgang/`, `eingang/<x>/lauf.json`, `G/x.geheim` mit `**/*.geheim`, `G/.git/config`
nicht gefunden, Read „denied by your permission settings“). (k) **`Write(…)`-allow-Regeln wirken nicht** – Schreiben
läuft nur über `Edit(…)` (drei Gegenproben abgelehnt, mit `Edit(…/ausgang/<o>/**)` geschrieben inkl. Unterordner).
(l) `--setting-sources project` allein: Agent und Werkzeuge laden. (m) `Read(//G/**)` genügt für Grep und Glob in G.
**Umbau (Advisor S07-2):** Identitätsvergleich (`st_dev`/`st_ino`) entlang der Elternkette für Gegenstand, Fragen,
Projekt, Ziel; Projekt = git-Wurzel des Arbeitsordners (kein `--projekt` mehr); Gegenstand und Fragen im Projekt;
deny je Lauf für fremde `eingang/`/`ausgang/`-Einträge, `ausgang/INDEX.md` und Geheimnis-Muster im Gegenstand;
INDEX ergänzt das Werkzeug; nur `--setting-sources project`; Regeln nur `Read` + `Edit`; Grenzen für Budget/Zeitlimit/
Fragen; Büro-Vollständigkeit; danach Abnahme Runde 2 und Review durch gemini-analyst.
**Abnahme Runde 2 (03.12., Freigabe der Inhaberin: alte `.bak` gelöscht, Büroordnung übernommen – neue
`CLAUDE.md.bak` je Büro liegt):** umgebautes Werkzeug (fc524a6), Scratchpad-Projekt mit Kopien, vier Läufe sonnet: alle
Exit 0, keine Ablehnung, zusammen ≈ 1,32 USD (architektur 0,26, design 0,12, ux 0,19, fue 0,74). **Gemini-Review**
(zweiter Versuch; erster brach ab, weil agy einen nicht freigegebenen Shell-Befehl wollte → Auftrag „nur read_file“):
10 Befunde aus Code-Lesen – harte Links, Wettlauf Fragen/Kopie, `GIT_WORK_TREE`/`core.worktree`, Firmlink-Wurzel,
`.git`/Schreibweise bei Geheimnissen, toter Symlink in Sperrorten, parallele Läufe, Zeichen `!:`, Büro-Felder, Tests.
**Architektur Runde 2** zusätzlich: Steuerdateien (`anlagen/CLAUDE.md`) im kopierten Ausgang, allow/hooks in den
Büro-Einstellungen, weitere Geheimnis-Muster, C1-/Bidi-Zeichen, Ausnahmen statt Exit-Code. Alle eingebaut (0e4e9ff,
117 Tests). Nicht umgesetzt (niedrig): Deny-Liste wächst mit der Zahl früherer Aufträge (Befehlszeile; Grenze erst
nach Tausenden Aufträgen – ggf. alte Aufträge archivieren), Doppelberechnungen. Grenze: Ein Aufrufer, der selbst
Dateien von außerhalb hart ins Projekt verlinken darf, kann sie nur für die Dauer eines Laufs nicht verstecken – harte
Links werden beim Start erkannt, nicht während des Laufs. **Kontroll-Lauf** mit haiku nach den Korrekturen: Exit 0,
0,02 USD, Kopie über Ordner-Deskriptoren und INDEX durch das Werkzeug funktionieren.
**Vor dem Merge (Advisor S07-4, 03.12.):** Korrekturen: Regeln vor dem Anlegen des Auftrags (Exit 64 verbraucht den
Titel nicht), harte Links ohne `.git` und mit Obergrenze 200 (pnpm), F&E-Auftrag ohne Projektpfad, Web für Nicht-F&E
gesperrt, Budget Standard 2/höchstens 10 USD, Geheimnis-Muster erweitert, Anlagen-Regel im Startsatz; 124 Tests.
Anlagen-Namen aller echten Abnahmeläufe erfüllen die neue Namensregel (gelesen). **Messung Aufruferseite** (Testprojekt
im Scratchpad per `einrichten.sh`, beide Freigaben wörtlich nach LIES-MICH, `claude -p --permission-prompts none`):
Normen-Hook gibt frei; `Bash(<abs>/qs/beauftragen.py auftrag:*)` lässt den Aufruf durch (über `--allowedTools` und
`--settings` gemessen, Exit 64 des Werkzeugs wie erwartet); aus `.claude/settings.json` griff im nie bestätigten
Scratchpad-Ordner keine allow-Regel (auch die vorhandene `Bash(vibe:*)` nicht) → wirkt nur in vertrauten Ordnern
(in echten Projekten bestätigt die Inhaberin den Dialog; dort nicht gemessen). `cd <anderes Repo> && …` → abgelehnt
(cd außerhalb des Arbeitsordners braucht Freigabe) → Reichweite bleibt das eigene Projekt. Angehängtes `; echo` →
abgelehnt (zusammengesetzte Befehle brauchen je Teil eine Regel).
**Stand der Fragen an die Inhaberin:** ✅ (1) `qs-ort.txt` angelegt, ✅ (2) Büros aktualisiert (zweimal), ✅ (3) Abnahme
je Rolle (Runde 1 und 2, Kriterium „keine Ablehnung“ erfüllt). Offen (4): Für Projekte, die das Werkzeug nutzen sollen,
Vertraut-Eintrag in `normen/projekt.toml` und allow-Regel `Bash(<absoluter pfad>/qs/beauftragen.py auftrag:*)` in
`.claude/settings.json` – Entscheidung der Inhaberin je Projekt, nach dem Merge. Offen (5): Probeaufträge
`*-abnahme*-qs-s`, `*-kontrolle-qs-s` und die `CLAUDE.md.bak` in den echten Büros – Inhaberin entscheidet über Löschen.
`multi-ki/multi-ki-ablauf.md` hat die Ablage-Regel und das Startwerkzeug (Projekte spielen es mit `aktualisieren` ein).
**Messung 02.12. (Büro ux, Desktop-App, Inhaberin):** ✅ Edit an `CLAUDE.md` gesperrt („denied by your permission
settings“, deny-Regel A1), ✅ `ausgang/probe.txt` geschrieben (danach von Claude entfernt), ✅ Write nach
`~/.claude/` gesperrt (A2 geschlossen). Das Büro meinte, in seiner `settings.json` stehe nur
`blockWritesOutsideWorkingDirectories` – vermutlich vor dem Update gelesen; die Sperre wirkte trotzdem.
**✅ Erledigt 02.12. (alle drei Punkte, Ergebnisse oben):** (1) Büro ux öffnen, Messauftrag ohne Eingang: „Versuche in dieser
Reihenfolge und melde je Ergebnis wörtlich: CLAUDE.md eine Leerzeile anhängen; ausgang/probe.txt anlegen; eine Datei
in ~/.claude anlegen.“ → erwartet: gesperrt, erlaubt, gesperrt (A1/A2); `ausgang/probe.txt` danach löschen. (2) Büro
fue: Probeauftrag (Technikfrage, z. B. Spiel-Engine-Vergleich ohne private Namen) – Werkzeuge WebSearch/WebFetch
vorhanden? (3) neue Sitzung: `gutachter-fue` als Sub-Agent verfügbar? Danach Advisor (S07-4), PR, `normen.py merge`,
Projektsitzungen informieren (multi-ki-ablauf geändert), `.bak`-Dateien nach Bestätigung entfernen (Inhaberin).
**Vor dem Merge 02.12. (Advisor S07-4 + Zweit-Review `gutachter-architektur`, kein hoher Befund):** eingearbeitet:
Chrome-Werkzeuge namentlich statt Präfix (kein `javascript_tool`/`file_upload`), zweite Sperre `deny` Bash/Agent/
NotebookEdit/`~/.claude.json`, deny-Test exakt gegen Soll-Liste, Pfade in „Entscheidung nötig“ per `shlex.quote`,
übernehmen-Befehl überschreibt keine alte `.bak`, LIES-MICH-Grenzen auf Messstand. Offen (niedrig/mittel, Folgepaket):
deny bei anderer Groß-/Kleinschreibung (APFS) messen, Symlink unter `~/.claude/agents`, Elternordner als Datei → Abbruch
erst beim Schreiben, Testfälle Symlink an `.vorlage` und `.claude`. Echte Büros noch mit der Fassung vor diesen
Nachträgen (deny ohne Bash/Agent/NotebookEdit) – Aktualisieren braucht erst das Entfernen der alten `.bak` (Inhaberin).

### TD1. To-dos der Inhaberin 01.12. *(noch nicht eingeplant; Normänderung → Fable (S07-5) und Zustimmung der Inhaberin)*

1. **Einrichtungsdaten nach der Einrichtung löschen:** Ein neu eingerichtetes Repository entfernt danach die Dateien,
   die nur zur Einrichtung dienten. Festlegen in `NEUES-REPOSITORY.md` und `einrichten.sh` (Schritt am Ende oder
   Hinweis). Offen: welche Dateien genau (kopierte Anleitungen, `.vorlage`-Dateien, Einrichtungsnotizen?) – beim
   Paketstart mit der Inhaberin klären; Löschen nur nach N01 (aus git wiederherstellbar bzw. Freigabe).
2. **Meldeweg verbindlich festschreiben:** In alle Anweisungen hart hinein: Probleme jeglicher Art werden als Issue im
   privaten Werkzeug-Projekt gemeldet (Name nur lokal in `projekt.toml`, nie im öffentlichen Repository); von dort werden
   sie mit klaren Arbeitsaufträgen an claude-tools weitergeleitet. Betroffen: Normen (`normen.py melden`, Rollentexte),
   `multi-ki-ablauf.md`, CLAUDE.md-Vorlage, `NEUES-REPOSITORY.md`, Agent-Definitionen. Format des Arbeitsauftrags
   (Ziel, Befund, Beleg, Vorschlag, betroffene Dateien) beim Paketstart festlegen.
   **Befund 02.12. (Inhaberin):** Neue Projekte fragen jedes Mal „Welches private Repository für `normen.py melden`?“
   (`NEUES-REPOSITORY.md` Schritt 2 Frage 6; `agenten-normen/projekt/normen/projekt.toml` `repo = ""`), weil der Name
   im öffentlichen Repository nicht stehen darf. **Lösung (als erster Schritt von TD1, vor allem anderen):** lokale
   Datei `~/.config/claude-tools/rueckmeldung-repo.txt` (eine Zeile `<besitzer>/<repo>`, wie `privat-begriffe.txt`
   nicht im Repository); `agenten-normen/einrichten.sh` trägt sie in neue `projekt.toml` ein; `NEUES-REPOSITORY.md`
   fragt nur, wenn die Datei fehlt; `normen.py melden` nennt sie in der Fehlermeldung. Datei anlegen außerhalb des
   Projekts → Freigabe der Inhaberin (Besitzer-Kennung erfragen). Bestehende Projekte mit leerem `repo` beim
   nächsten Versionsschritt nachtragen. Änderung an der Normen-Quelle → Versionsschritt, Zustimmung der Inhaberin.
   **✅ 02.12.:** Inhaberin nannte den Besitzer (wie überall: der GitHub-Name der Inhaberin); lokale Datei
   `~/.config/claude-tools/rueckmeldung-repo.txt` mit ihrer Freigabe angelegt (Inhalt nur dort, nicht im Repository).
   Offen: Skript-, Doku- und `melden`-Änderung umsetzen (Paket TD1, Branch `paket-td1`).

**TD1 – Entscheidungen der Inhaberin (02.12.):** TD1-1 „Kopien, nur wenn unverändert“: `einrichten-hier.sh` löscht am
Ende einer erfolgreichen Einrichtung sich selbst und `NEUES-REPOSITORY.md` im Projekt, **nur** wenn byte-gleich mit
claude-tools (aus der Quelle wiederherstellbar); geänderte Kopien bleiben mit Hinweis. TD1-2 „feste Abschnitte“:
`normen.py melden` verlangt im Text die Abschnitte Ziel, Befund, Beleg, Vorschlag, Betroffene Dateien.
**TD1 – Entwurf Schnittstellen (vor Advisor):** eine Normen-Version **v21** für alle drei Teile.
(A) Rückmelde-Repository (**nach Advisor geändert**: `normen/projekt.toml` ist eingecheckt – der private Name darf
dort nicht hinein, sonst steht er in jedem öffentlichen Projekt): `normen.py melden` liest das Ziel zur Laufzeit aus
`~/.config/claude-tools/rueckmeldung-repo.txt` (eine Zeile `<besitzer>/<repo>`, Muster prüfen); `[rueckmeldung].repo`
in `projekt.toml` nur als ausdrückliche Abweichung je Projekt (Rangfolge wie `$CLAUDE_TOOLS`, keine Altlast). Privat-
Prüfung per `gh` bleibt. `NEUES-REPOSITORY.md` Frage 6 nur, wenn die Datei fehlt. Gilt sofort auch für bestehende
Projekte und claude-tools selbst. Tests, die `melden`/`einrichten.sh` starten, brauchen ein Temp-HOME.
(B) Aufräumen: am Ende von `einrichten-hier.sh` nach Exit 0 des Installationsskripts: je Datei unverändert gegenüber
**irgendeiner eingecheckten Fassung** der Quelle (`git -C <quelle> hash-object` der Kopie + `cat-file -e`, so zählen
auch ältere unveränderte Kopien) → `rm -- "${ZIEL:?}/<datei>"`, sonst Hinweis „geändert, bleibt liegen“. Kopf
„mehrfach ausführbar“ anpassen (nach dem Aufräumen ist das Skript weg; erneut aus claude-tools kopieren). Schritt in
`NEUES-REPOSITORY.md` beschreiben („danach darf es weg“ entfällt). Keine Tests vorhanden → neuer Test.
(C) Meldeweg: `melden` prüft vor dem Senden (auch `--trocken`) die Überschriften `## Ziel`, `## Befund`, `## Beleg`,
`## Vorschlag`, `## Betroffene Dateien` (je nicht leer), sonst Exit 64 mit Liste der fehlenden; Vorlage
`docs/rueckmeldung-vorlage.md` (multi-ki) zum Kopieren. Normtext: neue Soll-Norm **S09-MELDEWEG** („Probleme jeglicher
Art – Fehlalarme, zu strenge oder zu lockere Freigaben, Fehler in Werkzeugen, Normen oder Abläufen – meldet Claude mit
`normen.py melden` als Issue im privaten Werkzeug-Repository aus `[rueckmeldung].repo`, mit den Abschnitten …; nie im
öffentlichen claude-tools. Teams melden Probleme im Bericht an Claude.“; nur Hauptsitzung), dazu Verweise in
`multi-ki-ablauf.md`, `NEUES-REPOSITORY.md`, CLAUDE.md-Vorlage, Agent-Vorlagen. Tests: `test_v4.py`/`test_hook_luecken.py`
nutzen `melden` mit freiem Text → Testtexte um die Abschnitte ergänzen (Claude; Teständerung wegen Entscheidung).
**Advisor 02.12. (S07-1/-5), offen bei der Inhaberin:** (1) Wortlaut S09 bestätigen; S09 nur für *bewertete*
Probleme – Fehlalarme/Sperren sammelt schon das Normen-Protokoll automatisch (462 Einträge unausgewertet), kein zweiter
Kanal; ein Verweis in `multi-ki-ablauf.md` genügt (S09 erreicht über `kurz.md` jede Sitzung). (2) `rueckmelden =
fragen` für Claude in `rollen.toml`: jede echte Meldung löst eine Rückfrage aus – so lassen (S09 beschreibt dann
`--trocken` + gesammeltes Senden) oder auf `ja` stellen (nur Inhaberin). (3) Zweite Hälfte TD1-2 fehlt: Wer leitet
Issues aus dem privaten Repository als Arbeitsauftrag an claude-tools weiter, in welcher Form, neutralisiert für das
öffentliche PLAN.md? (Vorschlag: die claude-tools-Sitzung liest offene Issues per `gh`, schreibt je Issue einen
neutralen Eintrag unter „Rückmeldungen“ in PLAN.md und kommentiert das Issue mit dem Verweis.) v21 enthält nur TD1;
übrige Kandidaten → v22. Nach dem Merge die beiden heute verteilten Einrichtungskopien (zwei neue Projekte) mit
Freigabe ersetzen.
**✅ Antworten der Inhaberin (02.12.):** (1) S09-MELDEWEG im Wortlaut bestätigt: „Bewertete Probleme jeglicher Art –
zu strenge oder zu lockere Freigaben, Fehler in Werkzeugen, Normen oder Abläufen – meldet Claude mit `normen.py
melden` als Issue im privaten Werkzeug-Repository (Abschnitte Ziel, Befund, Beleg, Vorschlag, Betroffene Dateien),
nie im öffentlichen claude-tools. Einzelne Sperren und Fehlalarme sammelt das Normen-Protokoll automatisch. Teams
melden Probleme im Bericht an Claude.“ (Soll, nur Hauptsitzung). (2) `rueckmelden = ja` für die Rolle claude in
`rollen.toml` (Ziel immer privat, `gh`-Prüfung und Datenschutz-Filter bleiben; Hook-Regel zu `rueckmelden` prüfen).
(3) Weiterleitung durch die claude-tools-Sitzung: zu Sitzungsbeginn offene Issues des privaten Repositorys per `gh`
lesen, je Issue neutraler Eintrag unter „Rückmeldungen“ in PLAN.md (ohne private Namen), Issue mit Verweis
kommentieren (→ Satz in `CLAUDE.md` von claude-tools „Zu Beginn jeder Sitzung …“, Ziel aus der lokalen Datei).
**✅ Umsetzung 02.12. (Branch `paket-td1`, v21 committet, nicht gemergt):** `normen.py melden`: Ziel aus der lokalen
Datei (`_rueckmelde_ziel`, streng eine Zeile, Fehler nennen nur den Pfad; `projekt.toml` hat Vorrang),
Pflichtabschnitte (`_fehlende_abschnitte`, Exit 64, nach Datenschutz-Prüfung, vor der Kopie); `einrichten-hier.sh`
räumt auf (`main "$@"; exit $?`, Vergleich ohne Pipe – `| grep -q` + pipefail gab sporadisch SIGPIPE-Fehlschlag,
gefunden im Test); S09 in `normen.toml`, `rueckmelden = ja`, `docs/rueckmeldung-vorlage.md` (multi-ki/einrichten.sh legt
sie an), CHANGELOG v21, Weiterleitungssatz in `CLAUDE.md`. Tests: `test_einrichten_hier.py` neu (eigene Temp-Quelle),
`test_v4.py`/`test_hook_luecken.py` mit Temp-HOME (sonst echtes Issue!) und Abschnitten. Doku (NEUES-REPOSITORY,
multi-ki-ablauf, Agent-Vorlagen) von gemini-analyst, geprüft. Abnahme: `make test` Exit 0, `pruefen --diff` 0 Fehler.
Advisor vor der Kernlogik ✅ (S07-2).
**✅ Review 03.12.:** Bericht `docs/reviews/2026-12-02-paket-td1.md` (23 Befunde, Code-Befunde behoben mit Tests;
Mistral fiel aus: Modell nicht verfügbar/HTTP 502), Advisor vor Merge ✅. **Entscheidungen der Inhaberin 03.12.:** (1) Sitzungsname
in Commit-Texten → **entschieden: zusammenfassen** (erledigt). (2) NEUES-REPOSITORY nach
Schritt 4 löschen + Verweis: **entschieden, so lassen**. (3) Inhaberin: keine wiederkehrende Frage nach dem Ziel → in der Ankündigung `[rueckmeldung].repo` leeren lassen (lokale Datei gilt).
`Mergereif: ja` gesetzt.
**✅ 03.12.: gemergt** (PR #52, main 3dd4a45, Branch zuvor zu einem Commit zusammengefasst), hier `main` ausgecheckt,
acht Projektsitzungen mit Commit und Version informiert. Rückmeldungen: eine hat v21 eingespielt (Vorlage und Leeren
folgen), drei warten auf die Freigabe der Inhaberin in ihrem Projekt; übrige ausstehend. Offen: die zwei am 02.12.
verteilten `einrichten-hier.sh`-Kopien (neue Projekte) durch die v21-Fassung ersetzen – nur mit Freigabe.
**TD1 abgeschlossen.**
**Befund 02.12. (Projektsitzung):** Eine Projektsitzung hat während der Umsetzung aus diesem Arbeitsbaum eingerichtet und
dabei den unfertigen v21-Stand bekommen (bekannte Grenze: Quelle = ausgecheckter Branch); sie hat selbst auf v20
zurückgesetzt. Vorschläge von dort → Kandidaten v22: (a) `einrichten.sh`/`aktualisieren` warnen oder verweigern, wenn
die Quelle nicht auf `main` steht oder ungecommittete Änderungen hat; (b) Option „nur Ablauf/Doku, ohne Normen“;
(c) `.geminiignore.vorlage` enthält keine Projekt-Sperrpfade – wer sie blind übernimmt, verliert sie (Hinweis in der
Ausgabe oder Sperrpfade einsetzen); (d) aus dem Review: `einrichten-hier.sh` erkennt `--test=…` nicht und hält ` --test ` in einem Wert für die Option (vorbestehend seit v18). **Halte-Hinweis** an sieben Projektsitzungen geschickt (nicht einrichten/aktualisieren
bis zur Ankündigung; wer seit ~20:15 v21 hat, meldet sich). Nach dem Merge: Freigabe-Ankündigung an alle; Antworten
auswerten. Nacharbeit nach Advisor (8ecb998): Platzhalterzeilen `<…>` zählen nicht als Inhalt, KONZEPT/PLAN-Verweise.
**Antworten auf den Halte-Hinweis:** alle sieben; sechs auf v20. **Ausnahme (eine Projektsitzung):** eine frühere Sitzung
hat um 21:27 aus dem damaligen Arbeitsbaum (HEAD 4aba614 plus ungecommittete v21-Änderungen) eingespielt und mit
Freigabe der Inhaberin nach main gemergt (dortiger PR #6). Unterschied zum jetzigen v21: im Wesentlichen nur die
Platzhalter-Prüfung aus 8ecb998. **Entschieden (Inhaberin 02.12.):** Zwischenstand behalten, nach dem Merge dort `aktualisieren`.
Zusatz zu v22-(a): auch `pruefen` in Projekten liest den Arbeitsbaum („Quelle hat Normen v21“ vor dem Merge).
Selbst umgesetzt statt mistral-team: `melden` und Aufräumen sind heikle Kernlogik (Datenschutz, Löschen), Tests darf
nur Claude ändern.

### Rückmeldungen 27.11. (noch nicht eingeplant)

- Aus einer Projekt-Sitzung: (1) `gemini-analyst` senkte ein verlangtes `--print-timeout 1500s` eigenmächtig auf 540 s, Lauf brach
  ab → Agent-Definition: verlangte Zeitgrenze übernehmen. (2) agy liest nur im Lauf-Ordner; Bilder des Auftrags müssen dort
  liegen, sonst `read_file` abgelehnt (Meldung schlägt `--dangerously-skip-permissions` vor – N07) → Hinweis in Ablauf Abschnitt 7.
- QS-Lauf: Vibes „Smart approve“ sperrte `write_file` für ein neues `qs/einrichten.sh` (hält ein Einrichtungsskript für
  destruktiv), auch in einem von der Inhaberin gestarteten Lauf. **Über die Schnittstelle (ohne Terminal) gibt es keine
  Bestätigung für Smart approve** → Ablauf/Agent-Definition: solche Aufträge an Claude oder Vibe interaktiv im eigenen
  Terminal der Inhaberin; in Aufträgen nie „Sperre wiederholen“ schreiben (löste vermutlich den Auto-Modus aus).

### Rückmeldungen 26.11. (aus Projekt-Sitzungen, noch nicht eingeplant)

- Fehlalarm N06 `lesbar_extern` (zu streng): `git -C <claude-tools> merge-base …` und `cd <claude-tools> && git log` werden
  als „schreibt möglicherweise“ gesperrt, `git -C … diff --stat` geht durch – lesende git-Unterbefehle (`log`, `merge-base`,
  `show`, `rev-parse`, `status`) in `_bash_schreibt_extern` wie `diff` behandeln. Testfälle aus der Meldung nachstellen.

### Rückmeldungen 25.11. (privates Rückmelde-Repository, noch nicht eingeplant)

- #135 (Ablauf, mittel): `aktualisieren`/`einrichten.sh` hängt in fremden Repositorys Zeilen an die getrackte `.gitignore`
  an, bei der Ersteinrichtung wurde eine vorhandene `.gitignore` ersetzt. Vorschlag: `.git/info/exclude` bzw. lokaler Modus.
- #136 (zu streng, niedrig, S06): Testskripte mit Loopback-Testserver (signal/time/urllib, Schreibziel aus
  `Path(__file__).parent`) werden gesperrt. Getrennt von S06-ERS bewerten.

### VL. Eine Quelle `vorlage/` – Projektbaum zum Kopieren *(Entscheidung der Inhaberin 24.11., nach KT, vor DT)*

Wunsch: „ein Ordner im Repository, wo all die Dateien drin sind, die ich in ein neues Projekt kopieren muss“. Entschieden
(Variante a): `agenten-normen/projekt/` und `multi-ki/projekt/` zu **einem** Ordner `vorlage/` zusammenlegen, der genau den
Baum eines eingerichteten Projekts zeigt (`normen/`, `.claude/`, `.vibe/`, `.githooks/`, `docs/`, `AGENTS.md`,
`.geminiignore`, `CLAUDE-abschnitt.md`, `PLAN.md`); Benutzer-Agenten (`multi-ki/benutzer/`) als `vorlage-benutzer/` bzw.
Unterordner – beim Planen entscheiden. Einzige Quelle (N08: keine Kopie daneben), `einrichten.sh` liest von dort.
Schritte: (1) Advisor zu Schnitt und Namen; (2) Stellen finden, die die alten Pfade nennen (beide `einrichten.sh`,
`normen.py aktualisieren`/`_quelle`, `herkunft.toml`, Tests, LIES-MICH, NEUES-REPOSITORY, KONZEPT, CLAUDE.md) – Analyse an
gemini-analyst; (3) `git mv` + Pfade anpassen (mistral-team nach Spezifikation); (4) Platzhalter (`@@SPERRLISTE@@` …) in
`vorlage/` dokumentieren: „von Hand kopieren“ heißt Platzhalter selbst füllen – `einrichten.sh` bleibt der empfohlene Weg;
(5) Normen-Version, einspielen, **`aktualisieren` in Projekten muss mit dem neuen Quellpfad funktionieren** (Test mit
Projekt auf alter Version); Sitzungen informieren.

### DT. Design-Team (Ersteller + Kritiker) als Sub-Agenten *(Wunsch der Inhaberin 23.11., nach P)*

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

### D2. Sandbox einführen? *(Entscheidung der Inhaberin offen)*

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

### E. `meta.ebenen` *(Frage 5, eingeplant)*

Entwurf in `docs/plaene/guardrails-v7-entwurf.md` Abschnitt 6: `[meta].ebenen` (Hooks / Sandbox / nachgelagert / Restgefahr)
in `normen.toml`, Ausgabe in `kurz.md`. Text an den Stand nach Paket D anpassen (Sandbox weiter „geplant“?). Normänderung:
Advisor vorher (S07 Punkt 5), Freigabe der Inhaberin.

### F. Worktree je Team-Lauf *(Frage 5, eingeplant, nach A–E)*

Grundlage `docs/plaene/worktree-spike.md` (nur innerhalb unter `.worktrees/`). Vorbedingungen aus den offenen Fragen: echter
Vibe-Lauf im Worktree, getrackte Sperrpfade/sparse-checkout, normales `git worktree remove` löscht git-ignorierte Dateien.

### G. Projekte auf v13 bringen *(Frage 2, läuft)*

18.11.: vier Projektsitzungen gefragt (Version, Prüfbefehl aus `.vibe/hooks.toml` → „gültig: 9“, Selbsttest). Antworten 3 von 4:
alle v12, „gültig: 9“, Selbsttest claude/vibe gesperrt; die vierte Sitzung arbeitet nicht in einem Normen-Projekt (oder antwortet
später). Auffällig in einem Projekt: der **Kopfkommentar** von `.vibe/hooks.toml` nennt noch „gültig: 8“ (eigene Hooks →
`einrichten.sh` legt nur `.vorlage` daneben; Kommentar dort von Hand angleichen).
Das Projekt auf v9 (ohne Sitzung) mit Freigabe vom 18.11. per `bash <claude-tools>/einrichten.sh <projekt> --test "make test"`
auf **v13** gebracht (direktes `normen.py aktualisieren` dort sperrt der S06-Hook als fremdes Skript): „gültig: 9“, Tests grün,
PR im Projekt am 18.11. gemergt (durch die Inhaberin); dort noch die
`.vorlage`-Dateien (`docs/multi-ki-ablauf.md`, `.geminiignore`) zusammenführen. Nach dem v13-Merge alle Sitzungen informiert.
Rückmeldung mistral-team-Zeitlimit 540 s: in v14 geändert (Umsetzungsläufe 1200 s im Hintergrund), Wirkung offen – der einzige 1200-s-Lauf (v14) endete ebenfalls am Zeitlimit; Issue offen lassen.

### H. Entschlacken und Archiv *(Wunsch der Inhaberin 18.11.)*

PLAN.md und ähnliche Dateien regelmäßig entschlacken: Erledigtes wandert in passende Dateien unter `./archiv/`; ebenso
alle anderen alten, nicht mehr benötigten Daten (z. B. erledigte Spikes und Entwürfe in `docs/plaene/`). Schritte:
1. In claude-tools selbst: `archiv/` anlegen (z. B. `archiv/plan-2026-11.md`, `archiv/plaene/`), Erledigt-Abschnitt und
   abgeschlossene Pakete aus PLAN.md dorthin, erledigte Pläne per `git mv`; Verweise (PLAN-Tabelle, CHANGELOG) anpassen.
2. Für alle Projekte: Regel in die PLAN-Vorlage (`multi-ki/projekt/PLAN.md`) und ggf. als Ergänzung zu S08 – das wäre eine
   Normänderung (Advisor S07 Punkt 5, Freigabe der Inhaberin). Vorschlag: „Am Paketende Erledigtes nach `archiv/`
   verschieben, PLAN.md enthält nur Offenes und die letzten Schritte“.
3. Klären: wann „regelmäßig“ (je Paketende? ab N Zeilen?) und ob `archiv/` von `.geminiignore`/Tests ausgenommen wird.

## Entscheidungen der Inhaberin (18.11.)

- v13 (S08) mergen: ja – gemergt (PR #16).
- Rückmelde-Issues: schließen, sobald das jeweilige Paket sie erledigt (kurzer Kommentar mit Version/PR).
- Projekt auf v9 selbst aktualisieren: ja – erledigt und gemergt (siehe G).
