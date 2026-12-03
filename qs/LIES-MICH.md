# Abteilung Qualitätssicherung (QS)

Die Abteilung Qualitätssicherung stellt unabhängige Gutachter **als Beratungsangebot** bereit – Projekte können und sollen sie konsultieren, Pflicht ist es nicht.

> **Stand:** Die Büros wurden am 02.12.2026 in der Claude-Desktop-App abgenommen; bekannte Grenzen und noch offene Messungen stehen unter [Grenzen und bekannte Eigenheiten](#grenzen-und-bekannte-eigenheiten).

## Welches Büro, welcher Weg?

| Rolle | prüft | Büro-Ordner | Sub-Agent |
|---|---|---|---|
| `design` | Gestaltung, visuelle Hierarchie, Typografie, Kontrast und Barrierefreiheit (z. B. Startseite oder Entwurf prüfen). | `buero-design` | `gutachter-design` |
| `ux` | Nutzungsszenarien, Bedienbarkeit und Abläufe in Konzepten oder fertigen Oberflächen (z. B. Bestellablauf im Browser testen). | `buero-ux` | `gutachter-ux` |
| `architektur` | Cybersicherheit sowie Schlankheit, Effizienz und Last im Code (z. B. API-Endpunkte vor dem Release auf Lücken und Ballast prüfen). | `buero-architektur` | `gutachter-architektur` |
| `fue` | Stand der Technik, Engines, Bibliotheken und Verfahren mit belegten Quellen (z. B. Bibliotheken vor Projektstart vergleichen). | `buero-fue` | `gutachter-fue` |

- **Büro-Weg:** Eigenständige Sitzung im jeweiligen Büro-Ordner; schreibt das Gutachten samt eventuellen Anlagen (`anlagen/`) als Datei in `ausgang/` und pflegt `ausgang/INDEX.md`.
- **Sub-Agent-Weg:** Schnelle Begutachtung direkt aus einem laufenden Gespräch heraus; gibt das Gutachten als Antwort zurück, ohne Dateien zu schreiben.

## Auftrag einreichen: Büro-Weg

1. Kopiere `buero-<rolle>/auftrag-vorlage.md` nach `buero-<rolle>/eingang/<JJJJ-MM-TT>-<titel>/auftrag.md` und fülle sie aus (Namensregel für den Ordner: Einreichungsdatum, Titel klein, Bindestriche, keine Umlaute und Leerzeichen, z. B. `2026-12-02-startseite-pruefen`). Den Gegenstand nur als Verweis (absoluter Pfad und optional Commit, oder URL) angeben – niemals eine Kopie des Projekts in `eingang/` ablegen.
2. In der Desktop-App: Öffne den Ordner `buero-<rolle>` als Projekt (nicht den übergeordneten QS-Ordner).
3. In der Desktop-App: Die Sitzung startet nicht von selbst. Gib den Startsatz aus der Büroordnung ein:
   `Bearbeite den neuesten unbearbeiteten Auftrag aus eingang/ nach der Büroordnung.`
4. In der Desktop-App: Fragt Claude beim ersten Lesen außerhalb des Büros nach, erlaube das **Lesen**; eine Rückfrage zum **Schreiben außerhalb** lehne ab.
5. Das Ergebnis liegt unter `buero-<rolle>/ausgang/<JJJJ-MM-TT>-<titel>/gutachten.md` (eventuelle Anlagen unter `anlagen/`), eine Übersicht aller Gutachten in `buero-<rolle>/ausgang/INDEX.md`.

**Im Terminal (Zusatz):** Im Ordner `buero-<rolle>` lässt sich der Lesezugriff beim Start vorab freigeben (doppelter Schrägstrich für absolute Pfade):

```bash
claude --allowedTools "Read(//<pfad>/**)" "Grep(//<pfad>/**)" "Glob(//<pfad>/**)"
```

## Auftrag einreichen: Sub-Agent-Weg

Einen Gutachter kannst du direkt aus jeder Projektsitzung heraus ansprechen, z. B.:
„Lass `gutachter-ux` die Seite `<url>` auf Frage X prüfen.“

- Alle Sub-Agenten arbeiten **nur lesend** (`Read`, `Grep`, `Glob`) und geben das Gutachten direkt als Antwort zurück (ohne `## Anlagen`).
- `gutachter-ux` nutzt zusätzlich die Chrome-Erweiterung **inklusive Klicken und Tippen im angemeldeten Browser der Inhaberin, aus jeder Sitzung** (bewusst so entschieden).
- `gutachter-fue` nutzt zusätzlich Websuche und Webseitenabruf (`WebSearch`, `WebFetch`).

## Einrichten (einmalig)

> **Pflicht vor dem ersten Auftrag:** Öffne den QS-Ordner (also die Git-Wurzel über den Büros, z. B. `~/Projekte/qs`) einmal in Claude Code und bestätige den Vertrauensdialog („Trust this folder?“). Ohne dieses Vertrauen gelten die Sicherheitseinstellungen der Büros nicht.

Im Terminal wird das QS-Projekt mit folgendem Aufruf eingerichtet:

```bash
bash qs/einrichten.sh <qs-ziel> [--benutzer-agents]
```

In der Desktop-App kannst du Claude diesen Satz geben:
„Richte das QS-Projekt unter `~/Projekte/qs` mit `qs/einrichten.sh` ein.“ (Ergänze `--benutzer-agents`, wenn die Sub-Agenten in `~/.claude/agents/` installiert werden sollen; das erfordert die Freigabe der Inhaberin.)

Das Skript legt im Zielordner je Rolle ein Büro `buero-<rolle>/` mit `eingang/`, `ausgang/`, `CLAUDE.md`, `auftrag-vorlage.md`, `.claude/settings.json` und `.claude/agents/<rolle>.md` an. Mit `--benutzer-agents` richtet es zusätzlich `~/.claude/agents/gutachter-<rolle>.md` ein.

**Hinweis:** Wird der QS-Ordner später verschoben, das Einrichten erneut ausführen – in den Büro-Einstellungen stehen feste absolute Pfade.

## Aktualisieren

Das Skript `qs/einrichten.sh` überschreibt vorhandene Dateien nie.

- Weicht eine vorhandene Datei von der neuen Fassung ab, legt das Skript `<datei>.vorlage` daneben, zeigt am Ende den Block „Entscheidung nötig“ und beendet sich mit Exit-Code `3`.
- Je gemeldeter Datei entscheidet die Inhaberin (oder Claude mit ihrer Freigabe):
  - **Übernehmen:** alte Datei nach `<datei>.bak` sichern und `<datei>.vorlage` zur aktiven Datei umbenennen.
  - **Behalten:** `<datei>.vorlage` entfernen.
- Liegt noch eine `.vorlage`-Datei aus einem früheren Lauf, bricht das Skript vor dem ersten Schreiben ab: erst diese offene Entscheidung treffen.
- **Offene Büro-Sitzungen nach dem Aktualisieren:** Geänderte Einstellungen (`settings.json`) wirken sofort, Sub-Agenten `gutachter-<rolle>` beim nächsten Aufruf. In einer laufenden Büro-Sitzung genügt `/clear`: Es lädt Büroordnung (`CLAUDE.md`) und Agent-Datei (Rollentext mit Gutachten-Format) neu (gemessen am 02.12.2026 im Büro design). Ein Neustart der Sitzung ist nicht nötig.

## Neue Rolle hinzufügen

1. Lege eine neue Rollendatei unter `qs/rollen/<name>.md` an. Der Name darf nur Kleinbuchstaben (`a-z`), Ziffern (`0-9`) und Bindestriche (`-`) enthalten.
2. Übernimm den YAML-Kopf (`name`, `titel`, `description`, `tools-buero`, `tools-gutachter`). Werkzeuge dürfen nur aus der Erlaubnisliste des Skripts stammen:
   - **Büro (`tools-buero`):** `Read`, `Grep`, `Glob`, `Write`, `Edit`, `WebSearch`, `WebFetch` sowie die neun Werkzeuge der Chrome-Erweiterung, die das Skript namentlich zulässt (`mcp__claude-in-chrome__…`).
   - **Sub-Agent (`tools-gutachter`):** dieselben Werkzeuge **ohne** `Write` und `Edit`. (`Bash` und `Agent` sind in beiden gesperrt.)
3. Verfasse den Rollentext mit Vorgehen, Prüfpunkten und Grenzen (ohne das Gutachten-Format zu wiederholen).
4. Führe `bash qs/einrichten.sh <qs-ziel>` erneut aus. Das Skript erzeugt das neue Büro (und mit `--benutzer-agents` den Sub-Agenten).

## Aufbau der Quelle

- `rollen/`: Vorlagen der Rollen (`design.md`, `ux.md`, `architektur.md`, `fue.md`) mit Metadaten im Kopf, Vorgehen, Prüfpunkten und Grenzen.
- `buero/`: Vorlagen für ein Büro – `CLAUDE.md` (Büroordnung für Eingang und Ausgang), `auftrag-vorlage.md` (kopierfertige Auftragsvorlage) und `settings.json` (wird beim Einrichten nach `.claude/settings.json` geschrieben).
- `gutachten-format.md`: Einheitlicher Gutachten-Aufbau (Kopfdaten-Tabelle, Gesamturteil, Antworten auf die Fragestellung, belegte Befundtabelle, Anlagen, „Nicht geprüft“); wird beim Einrichten automatisch an jeden Rollentext angehängt.
- `einrichten.sh`: Skript zum Erzeugen und Aktualisieren der Büros im QS-Projekt sowie zum optionalen Installieren der Sub-Agenten.

## Grenzen und bekannte Eigenheiten

- **Abnahme in der Desktop-App:** Die Schutzmaßnahmen aus der Büro-`settings.json` wurden in der Desktop-App gemessen (Schreiben außerhalb des Büros ist gesperrt, die globale `CLAUDE.md` wird nicht geladen, Auto-Memory ist deaktiviert).
- **Begrenzte Kontextfreiheit:** Hinweistexte von MCP-Servern der Benutzerebene und allgemeine Vorgaben der Desktop-App erreichen auch die Gutachter.
- **Verschachtelte `CLAUDE.md` beim Sub-Agenten:** `omitClaudeMd: true` wirkt nur beim Start der Sitzung. Liest der Sub-Agent eine Datei in einem Unterordner eines fremden Projekts, lädt Claude Code eine dort liegende `CLAUDE.md` nachträglich ein (gemessen, siehe `PLAN.md` im Projekt `claude-tools`, Abschnitt QS).
- **Keine Projektkopien in den Eingang legen:** Kopien fremder Projekte unter `eingang/` laden deren `CLAUDE.md` beim Lesen nach; die Büro-Einstellungen schließen zwar `eingang/**/CLAUDE.md` aus, andere Steuerdateien einer Kopie (`.claude/`, `AGENTS.md`) aber nicht (gemessen, siehe `PLAN.md` im Projekt `claude-tools`, Abschnitt QS). Der Gegenstand wird daher nur als Verweis übergeben.
- **Commit-Angabe ohne Shell nicht prüfbar:** Da die Gutachter über kein Bash-Werkzeug verfügen, können sie den angegebenen Commit-Stand nicht prüfen; begutachtet wird immer der aktuelle Arbeitsbaum am Datum.
- **`advisor`:** Im Sub-Agenten wird `disallowedTools: advisor` von Claude Code nicht beachtet; die Sperre steht daher als ausdrückliche Anweisung im Rollentext. In der eigenständigen Büro-Sitzung ist `advisor` erlaubt, aber für Gutachten nicht nötig.
- **Erweiterte Sperren der Büro-`settings.json`:**
  - `deny`-Regeln sperren dem Gutachter das Ändern der eigenen Steuerdateien (`CLAUDE.md`, `CLAUDE.local.md`, `auftrag-vorlage.md`, `.mcp.json`, `.claude/**`, `eingang/**`) sowie von `~/.claude/**` – gemessen am 02.12.2026 in der Desktop-App: Änderung an `CLAUDE.md` und Schreiben nach `~/.claude/` gesperrt, `ausgang/` schreibbar.
  - `permissions.disableBypassPermissionsMode: "disable"` verhindert das Umgehen der Berechtigungssperren (laut Doku, nicht gemessen).
  - `claudeMdExcludes` schließt zusätzlich `.claude/rules/**` (auf Benutzerebene und in Eltern-Ordnern) aus (laut Doku, nicht gemessen).
- **Chrome-Werkzeuge:** Die Erlaubnisliste des Skripts nennt die neun zugelassenen Werkzeuge der Chrome-Erweiterung namentlich (`javascript_tool` und `file_upload` gehören nicht dazu); welche davon eine Rolle bekommt, legt ihre Rollendatei fest (heute nur `ux`).
- **Zweite Sperre:** Die Büro-`settings.json` sperrt `Bash`, `Agent`, `NotebookEdit` und `~/.claude.json` zusätzlich per `deny` – falls die Agent-Datei einmal nicht lädt, läuft die Sitzung sonst mit allen Werkzeugen.
