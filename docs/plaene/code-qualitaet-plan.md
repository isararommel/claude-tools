# Plan CQ: Code-Qualität je Sprache (Normen, nächste Version nach v23)

Stand 07.12.2026, Branch `paket-cq`. Grundlage: Recherche 07.12.2026 zu Leitplanken für Code-Agenten (privat abgelegt, hier
nur neutral zusammengefasst). Kernaussage: Nicht Prosa-Regeln, sondern schnelle lokale Prüfwerkzeuge mit **einem**
Einstiegspunkt, den Hooks nach jedem Edit und am Ende des Turns aufrufen, setzen Qualität durch. AGENTS.md beschreibt nur.

**Version:** die nächste nach v23 (Paket TS ändert dieselben Dateien und belegt `S12`). Umsetzung erst nach dem Merge von
v23 und dem OK der Inhaberin; vorher keine Änderung an `normen.toml`, `multi-ki-ablauf.md`, `CHANGELOG.md`.

## 1. Normen (Quelle `agenten-normen/`, `multi-ki/`)

Grundsatz (S02, S11): **eine** neue Norm, die Sprach-Sets als Daten. Sechs Sprachregeln als Normtext würden jeden
Team-Auftrag und `kurz.md` aufblähen.

| Änderung | Inhalt |
|---|---|
| **neu N12-QUALITAETSTOR** (muss) | „Nach jeder Änderung prüft der Hook die Datei (`make fix`); vor dem Abschluss ist `make check` grün. Keine neuen Unterdrückungen (`noqa`, `type: ignore`, `biome-ignore`, `eslint-disable`, `@ts-ignore`/`@ts-expect-error`, `shellcheck disable`, `swiftlint:disable` …) ohne `normen-ausnahme: N12-QUALITAETSTOR – Begründung`. Manifeste, Lockfiles, Linter- und CI-Konfiguration nur mit Freigabe.“ Durchsetzung: hook, pruefen, review. `kurz` ≤ 200 Byte. |
| **N05 erweitert** | Dateinamen-Hinweis auch für Lockfiles (`uv.lock`, `poetry.lock`, `package-lock.json`, `pnpm-lock.yaml`, `yarn.lock`, `bun.lock`, `Package.resolved`); `pruefen --diff` **listet neu hinzugekommene Abhängigkeiten** mit Namen (siehe 5). |
| **rollen.toml** | neue Fähigkeit `konfig-aendern`: inhaberin ja, claude fragen, Teams nein. |
| **projekt.toml** | neuer Abschnitt `[qualitaet]` (`sprachen = []`, `migrationen = []`) und `[pfade].konfig` (Globs). Weil `aktualisieren` projekt.toml nicht überschreibt, stehen die Vorgaben **im Code**; fehlt der Abschnitt, gilt `sprachen = []` (Hooks sind dann ein schneller No-op). |
| **multi-ki-ablauf.md** | „Drei Ebenen der Durchsetzung“ um Qualitätstor ergänzen; Abschnitt 4 Schritt 6: `make check` gehört zur Abnahme; Restgefahr: agy ohne Hooks. |
| **AGENTS.md-Vorlage** | eine Zeile: „Vor ‚fertig‘ `make check`; Unterdrückungen nur mit Begründung; Manifeste/Lockfiles/Linter-Konfiguration nicht ändern.“ |

## 2. Norm-Sets je Sprache (Daten, `agenten-normen/projekt/normen/qualitaet/`)

`sets.toml` beschreibt je Sprache: Dateimuster, schnelle `fix`-Befehle (eine Datei), vollständige `check`-Befehle, Werkzeuge
mit gepinnter Version und Installationshinweis, Konfigurationsvorlagen. Eingespielt nach `normen/qualitaet/` (Kopie,
gehört claude-tools); Vorlagen kommen als `<datei>.vorlage` nur, wenn die Projektdatei fehlt (wie `docs/multi-ki-ablauf.md`).

| Set | fix (nach jedem Edit, Sekunden) | check (Ende des Turns, Commit, Merge) | Vorlagen |
|---|---|---|---|
| **python** | `ruff format`, `ruff check --fix --output-format concise` | `ruff format --check`, `ruff check`, `ty check`; optional `deptry`, `vulture` | `[tool.ruff]` mit explizitem `select` (E,W,F,I,UP,B,SIM,C4,RET,PIE,PTH,C90,PLR,BLE,S110,T20,ERA,ARG,D,ANN,RUF), `convention = "google"`, `max-complexity = 10`, Ausnahmen für `tests/**` |
| **ts** (TS/TSX) | `biome check --write` | `biome ci`, `tsc --noEmit`, `knip --include dependencies,unlisted,files` | `biome.json` (recommended, `noExplicitAny`, `noConsole`, `noExcessiveCognitiveComplexity`, `noFloatingPromises`), `tsconfig.base.json` (strict + `noUncheckedIndexedAccess` u. a.); Playwright-Regel als AGENTS-Hinweis: kein `waitForTimeout` |
| **browser** (HTML/CSS/Vanilla-JS) | `biome check --write` (JS/CSS) | `stylelint` + `stylelint-plugin-use-baseline`, `html-validate` | `.stylelintrc.json`, `.htmlvalidate.json`; Hinweis: Bibliotheken vendort und gepinnt, kein CDN, kein Build-Schritt ohne Freigabe; Pico CSS nicht mehr wählen (archiviert) |
| **shell** | `shfmt -w`, `shellcheck` | `shfmt -d`, `shellcheck` über alle `*.sh` | `.shellcheckrc` (`enable=all` + gezielte `disable=`), `.editorconfig`-Teil für shfmt; Kopf `#!/usr/bin/env bash` + `set -Eeuo pipefail` (N09 prüft weiter `-uo pipefail`) |
| **swift** | `swift format format -i`, `swiftlint lint --strict` (Datei) | `swift format lint --strict --recursive Sources Tests`, `swiftlint lint --strict` | `.swiftlint.yml` (Layout-Regeln aus – swift-format besitzt das Layout; `missing_docs`, `force_cast`, `force_try` an) |
| **sql** (PostgreSQL/Alembic) | `squawk <datei>` nur für Dateien unter `[qualitaet].migrationen` | `squawk` über die Migrationen, `alembic check` falls Alembic | `.squawk.toml` (PostgreSQL-Version) |

Übergreifend (Entscheidung 6, optional je Projekt): jscpd (Duplikate), Opengrep (eigene Regeln), prek (Läufer).

Alle Versionen und Regelnamen der Tabelle sind aus der Recherche teils **(V)** – vor dem Pinnen gegen die offizielle Doku
bzw. Release-Seite prüfen (Ruff, ty, Biome 2.6 Regelgruppen, Knip 6, shfmt, SwiftLint, swift-format, Squawk/Alembic,
Stylelint 18 + Baseline-Plugin, html-validate). Ergebnis als Prüfprotokoll im Review-Bericht.

## 3. Prüf-Einstiegspunkt `make fix` / `make check`

Eine Implementierung in `normen.py` (neuer Unterbefehl `qualitaet`), damit Hooks, Make, Pre-Commit und Merge-Tor
dasselbe ausführen:

- `normen.py qualitaet fix <datei>` – Set nach Dateimuster wählen, fix-Befehle ausführen, Restfehler kurz (≤ 25 Zeilen) ausgeben, Exit 0/1.
- `normen.py qualitaet check` – alle Sets aus `[qualitaet].sprachen`; Exit 0/1.
- `normen.py qualitaet werkzeuge` – vorhanden/fehlt/Version je aktivierter Sprache (für Einrichtung und Fehlersuche).
- Projekt-Makefile bekommt zwei Targets (Vorlage `normen/qualitaet/qualitaet.mk` zum `include`):
  `fix: ; python3 normen/normen.py qualitaet fix "$(FILE)"` und `check: ; python3 normen/normen.py qualitaet check`.
  Hooks rufen `normen.py` direkt auf, nicht `make` – so kann eine Makefile-Änderung das Tor nicht abschwächen.
- Fehlt ein Werkzeug einer aktivierten Sprache: **Fehler** mit Installationshinweis, kein stilles Überspringen (N08) – Freigabefrage 2.
- Befehle laufen als Argumentlisten ohne Shell (N09); Laufzeitgrenze je Befehl.

## 4. Hooks

| Werkzeug | Nach jedem Edit | Ende des Turns | Beleg |
|---|---|---|---|
| **Claude Code** | eigener `PostToolUse`-Eintrag, Matcher `Edit\|Write\|MultiEdit\|NotebookEdit` → `normen.py qualitaet fix --werkzeug claude` (liest `tool_input.file_path`; Restfehler als `{"decision":"block","reason":…}` an das Modell). `hook-nach` bleibt unverändert (fester Vertrag: Exit 0, keine Ausgabe). Per Bash geschriebene Dateien: `FileChanged` **(V)** prüfen, sonst fängt sie der Stop-Hook. | `stop` ruft zusätzlich `qualitaet check` auf, wenn Sprachen aktiv sind (Testbefehl bleibt getrennt: Tests ≠ Linter, nichts läuft doppelt). | Hook-Formate gegen Claude-Code-Doku prüfen **(V)** |
| **Mistral Vibe** | `post_tool` für `write_file`, `edit`, `search_replace` → `qualitaet fix --werkzeug vibe` (`strict` erlaubt) | `post_agent` → `qualitaet check --werkzeug vibe` (nicht `strict`-fähig, nur Rückmeldung) | Hook-Typen in Vibe 3.1.2 belegt (`HookType`: `post_tool`, `post_agent`; `STRICT_HOOK_TYPES` ohne `post_agent`); Ausgabeformat für Rückmeldung an das Modell im Vibe-Quelltext prüfen **(V)** |
| **Gemini CLI** | `AfterTool` → `qualitaet fix --werkzeug gemini` | `AfterAgent` → `qualitaet check --werkzeug gemini`; dazu `context.fileName = ["AGENTS.md", "GEMINI.md"]` | Gemini CLI ist auf dem Rechner **nicht installiert**, also nicht testbar; Format nur aus Doku **(V)** – Freigabefrage 4 |
| **agy** (Antigravity, genutzt von `gemini-analyst`) | keine Hooks (Ablauf, Restgefahren); `agy --help` zeigt keine | – | Durchsetzung über Claudes Abnahme: `stop` nach `auftrag --ende` führt `qualitaet check` aus |

Die eigentliche Sperre bleibt nachgelagert: `stop` (Claude), `.githooks/pre-commit` (zusätzlich `qualitaet check`, wenn
Sprachen aktiv) und das Merge-Tor `normen.py merge` (ruft `qualitaet check` neben Testbefehl und `pruefen --diff`).

## 5. Schreibschutz und Diff-Prüfung

**Schreibschutz** – dieselbe Mechanik wie `tests-aendern` (`cmd_hook`, Schreibziele aus Datei-Werkzeugen **und** Bash):
Ziel passt auf `[pfade].konfig` → `pruefe("konfig-aendern", "N12-QUALITAETSTOR: …")`. Vorgabe im Code:
Manifeste (`pyproject.toml`, `requirements*.txt`, `package.json`, `Package.swift`), Lockfiles (siehe N05), Linter-Konfiguration
(`ruff.toml`, `.ruff.toml`, `biome.json*`, `tsconfig*.json`, `knip.json*`, `.shellcheckrc`, `.editorconfig`, `.swiftlint.yml`,
`.swift-format`, `.stylelintrc*`, `.htmlvalidate.json`, `.squawk.toml`, `setup.cfg`, `mypy.ini`, `.pre-commit-config.yaml`),
CI (`.github/workflows/**`). `normen/qualitaet/` ist über `GESCHUETZT` (`normen/`) schon geschützt. Projekte können die
Liste in projekt.toml ersetzen.

**Diff-Prüfung** (`pruefen --diff`, nur neue Zeilen – vorhandene Mechanik):
- N12-Muster auf Unterdrückungen in Code-Dateien (`*.py`, `*.ts`, `*.tsx`, `*.js`, `*.mjs`, `*.css`, `*.html`, `*.sh`, `*.swift`, `*.sql`) → **Fehler**, außer mit `normen-ausnahme: N12-QUALITAETSTOR – Begründung` in derselben oder der vorigen Zeile.
- N05: neue Abhängigkeiten mit Namen auflisten – Vergleich alt/neu je Datei (`package.json`: neue Schlüssel in `*dependencies`; `pyproject.toml`: neue Einträge in `project.dependencies`, `optional-dependencies`, `dependency-groups`; `requirements*.txt`: neue Zeilen; `Package.swift`: neue `.package(`). Schwere: Freigabefrage 3.
- Diff-Größe: vorhandene Grenzen (`diff_max_dateien`, `diff_max_zeilen`) bleiben.

## 6. Umsetzung und Reihenfolge (nach OK und nach v23-Merge)

1. Rebase auf main mit v23, Versionsnummer festlegen; Advisor vor der Kernlogik (S07).
2. **Claude selbst** (heikle Logik): `qualitaet`-Unterbefehl, Hook-Ausgaben je Werkzeug, `konfig-aendern` im Hook, Liste neuer Abhängigkeiten, Erweiterung von `stop`/`merge`/pre-commit.
3. **Web-Prüfung (V)** der Versionen und Regelnamen (Sonnet-Sub-Agent mit WebFetch oder `gutachter-fue`), dann pinnen.
4. **`mistral-team`**: `sets.toml`, Konfigurationsvorlagen, `qualitaet.mk`, neue Tests nach Claudes Schnittstelle (mit Stellvertreter-Werkzeugen in einem Temp-`PATH`, damit die Tests ohne installierte Linter laufen).
5. Norm N12, N05-Erweiterung, `rollen.toml`, `multi-ki-ablauf.md`, AGENTS-Vorlage, LIES-MICH; `meta.version` erhöhen (auch `tests/test_v4.py`), CHANGELOG; `bash einrichten.sh . --test "make test"`.
6. `make test`, `pruefen --diff`, Review-Bericht (`Mergereif: ja`), PR, `normen.py merge`, PLAN, Ankündigung an die anderen Sitzungen.

Modelle: Opus für 1–2 und Abnahme; Sonnet für die Web-Prüfung; `mistral-team` für 4; Doku-Texte selbst (kurz).

## 7. Kontextbudget (S11)

Gemessen auf main: `CLAUDE.md` 2954 + `normen/kurz.md` 4901 = **7855 von 8000 Byte**. v23 bringt `S12`, dieses Paket N12
(≈ 200 Byte) – zusammen über der Grenze. Entscheidung 7: Grenze auf 8500 Byte anheben; S11 ändert sich mit.

## 8. Entscheidungen der Inhaberin (07.12.2026)

1. **Werkzeuge:** Claude schlägt vor (Tabelle unten); dieses Paket installiert nichts, Tests laufen mit Stellvertretern.
2. Fehlendes Werkzeug bei aktivierter Sprache = **Fehler** mit Installationshinweis.
3. Neue Abhängigkeiten im Diff = **Hinweis** mit Namensliste.
4. Gemini CLI: **nur in LIES-MICH beschreiben**, keine `.gemini/settings.json` einspielen.
5. Aktivierung in claude-tools selbst: **Folgepaket**.
6. prek, jscpd und Opengrep **kommen mit** (Set `uebergreifend`, optional je Projekt).
7. S11-Grenze **um 500 Byte auf 8500 Byte erweitern** (`KONTEXT_MAX_BYTES`, S11-Text, Ablauf Abschnitt 10). Die globale
   `~/.claude/CLAUDE.md` nennt ebenfalls 8000 – die ändert nur die Inhaberin.
8. Makefile bleibt ungeschützt.

### Vorschlag zu 1: Werkzeuge je Set und Bezugsweg

| Set | Pflicht | Optional (`[qualitaet].zusatz`) | Bezugsweg (je Projekt mit Freigabe, N05) |
|---|---|---|---|
| python | ruff, ty | deptry, vulture, mypy (Rückfall bei Plugin-Lücken, z. B. SQLAlchemy) | mit `pyproject.toml`: Dev-Gruppe (`uv.lock`), Aufruf `uv run …`; sonst `uv tool install <werkzeug>==<version>` |
| ts | biome, typescript (`tsc`), knip | oxlint (typbewusst) | devDependencies (Lockfile), Aufruf `pnpm exec …` |
| browser | stylelint + stylelint-plugin-use-baseline, html-validate | biome (JS/CSS-Format) | devDependencies (Lockfile) |
| shell | shellcheck, shfmt | bats-core | Homebrew |
| swift | swift-format (Toolchain), swiftlint | – | Toolchain bzw. Homebrew |
| sql | squawk | sqlfluff; `alembic check`, wenn Alembic im Projekt | Homebrew oder `uv tool install` |
| uebergreifend | – | jscpd (`--threshold 3`), opengrep (Regeln in `.opengrep/`), prek (`.pre-commit-config.yaml` ruft nur `make fix`/`make check`) | jscpd per npm, opengrep als Release-Binary, prek per `uv tool install` |

Gepinnte Versionen stehen in `sets.toml` (nach Web-Prüfung); `normen.py qualitaet werkzeuge` meldet fehlende Werkzeuge
als Fehler und abweichende Versionen als Hinweis. `.githooks/pre-commit` der Normen bleibt der Pflichtweg; prek ist ein
zusätzlicher Läufer für Projekte, die pre-commit-Konfigurationen nutzen.
