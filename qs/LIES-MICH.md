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
- **Sub-Agent-Weg:** Schnelle Begutachtung direkt aus einem laufenden Gespräch heraus; gibt das Gutachten als Antwort zurück, ohne Dateien zu schreiben. Voraussetzung: eingerichtet mit `--benutzer-agents`.
- **Startwerkzeug:** Eine Projektsitzung beauftragt ein Büro selbst, ohne Rückfragen und ohne Browser; das Gutachten landet als Datei in `docs/gutachten/` des Projekts. Voraussetzungen: `qs-ort.txt` und zwei Freigaben je Projekt (Abschnitt „Startwerkzeug“).

## Auftrag einreichen: Büro-Weg

1. Kopiere `buero-<rolle>/auftrag-vorlage.md` nach `buero-<rolle>/eingang/<JJJJ-MM-TT>-<titel>/auftrag.md` und fülle sie aus (Namensregel für den Ordner: Einreichungsdatum, Titel klein, Bindestriche, keine Umlaute und Leerzeichen, z. B. `2026-12-02-startseite-pruefen`). Den Gegenstand nur als Verweis (absoluter Pfad und optional Commit, oder URL) angeben – niemals eine Kopie des Projekts in `eingang/` ablegen.
2. In der Desktop-App: Öffne den Ordner `buero-<rolle>` als Projekt (nicht den übergeordneten QS-Ordner).
3. In der Desktop-App: Die Sitzung startet nicht von selbst. Gib den Startsatz aus der Büroordnung ein:
   `Bearbeite den neuesten unbearbeiteten Auftrag aus eingang/ nach der Büroordnung.`
   Gezielt einen bestimmten Auftrag: `Bearbeite den Auftrag eingang/<ordner>/auftrag.md nach der Büroordnung.`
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

## Auftrag einreichen: Startwerkzeug (ohne Rückfragen)

Eine Projektsitzung kann ein Büro selbst beauftragen. Das Werkzeug legt den Auftrag in `eingang/`, lässt das Büro per
`claude -p` laufen, kopiert das fertige Gutachten ins Projekt und ergänzt `ausgang/INDEX.md`. Rückfragen gibt es dabei
keine: Was eine Freigabe bräuchte, wird automatisch abgelehnt (`--permission-prompts none`), und der Lauf gilt dann als
gescheitert. Voraussetzungen: Einrichten (unten) samt `qs-ort.txt` und die zwei Freigaben je Projekt (unten).

Aufruf **im Projektordner** (das Projekt ist die git-Wurzel des Arbeitsordners). Das Werkzeug mit dem absoluten Pfad
aufrufen, genau so wie in der allow-Regel unten – sonst greift die Regel nicht:

```bash
/Users/<name>/Projekte/claude-tools/qs/beauftragen.py auftrag architektur --titel api-pruefen --fragen docs/fragen.md --gegenstand src
```

| Angabe | Pflicht | Regel |
|---|---|---|
| `<rolle>` | ja | `architektur`, `design`, `ux` oder `fue` (ein eingerichtetes Büro) |
| `--titel` | ja | Kleinbuchstaben, Ziffern, Bindestriche, höchstens 60 Zeichen; je Tag und Büro nur einmal |
| `--fragen` | ja | Textdatei **im Projekt**, höchstens 20 000 Byte, z. B. `1. Ist die Anmeldung sicher?` je Zeile; nur `fue` ruft hier genannte URLs ab, die anderen Rollen sehen sie nur als Text |
| `--gegenstand` | außer `fue` | Datei oder Ordner **im Projekt**, mehrfach möglich; bei `fue` verboten |
| `--modell` | nein | Standard `sonnet` |
| `--budget` | nein | Obergrenze in USD, Standard 2, höchstens 10 |
| `--zeitlimit` | nein | Sekunden, Standard 1800, höchstens 7200 |

- **Rechte je Lauf:** Lesen nur im Gegenstand, ohne Geheimnis-Muster (`.env*`, `*.pem`, `*.key`, `*.secret`, `*.p12`,
  `*.pfx`, `*.tfstate*`, `id_rsa*` u. ä., `.npmrc`, `.pypirc`, `.netrc`, `.git-credentials`, `credentials*.json`,
  `.git/`) und ohne Dateien mit mehreren harten Links.
  Schreiben nur nach `ausgang/<datum>-<titel>/`. Andere Aufträge, Gutachten und `INDEX.md` im Büro sind für den
  Gutachter gesperrt. F&E bekommt keinen Gegenstand, nur Websuche und Webseitenabruf. Abgelehnt werden Pfade
  außerhalb des Projekts, in gesperrten Orten (QS-Ordner, `~/.claude`, `~/.ssh`, `~/.config`, `~/.aws`, `~/.gnupg`,
  `~/.netrc`, `~/Library`) oder mit Leer- oder Glob-Zeichen. Der Vergleich läuft über die Dateiidentität, nicht über die
  Schreibweise. Die Einstellungen des Büros werden nur aus `.claude/settings.json` geladen, nicht aus
  `settings.local.json`.
- **Ohne Browser:** Das Werkzeug startet ohne MCP-Server (`--strict-mcp-config`). UX prüft auf diesem Weg nur Konzepte
  und Dateien. Eine Prüfung im Browser bleibt beim Büro-Weg, weil die Inhaberin dort die Seitenfreigaben erteilt.
- **Ergebnis:** Das Gutachten landet unter `<projekt>/docs/gutachten/<datum>-<rolle>-<titel>/gutachten.md` (mit
  `anlagen/`, nur einfache Dateien, keine Steuerdateien wie `CLAUDE.md`), es wird nie überschrieben. Ein Büro
  bearbeitet immer nur einen Lauf zur selben Zeit. Die Rohausgabe des Laufs liegt im Büro unter `eingang/<datum>-<titel>/lauf.json`.
- **Exit-Codes und nächster Schritt:**
  - `0`: Gutachten kopiert, Pfad und Gesamturteil stehen in der Ausgabe.
  - `2`: Mindestens eine Ablehnung, die Ausgabe nennt sie (`abgelehnt: <Werkzeug> <Pfad>`). Nicht mit mehr Rechten
    wiederholen, sondern der Inhaberin melden. Nach der Klärung mit neuem Titel starten.
  - `3`: Lauf gescheitert (Budget, Zeitlimit, kein Gutachten). Die Ursache steht in `eingang/<datum>-<titel>/lauf.json`
    des Büros.
  - `1`: Umgebung (QS-Ort, Büro veraltet, mit offener `.vorlage` oder gerade belegt, `claude` fehlt). Die Meldung
    nennt den Grund; Einrichten oder Aktualisieren (unten) oder später erneut starten. Der Titel bleibt frei.
  - `64`: Aufruf oder abgelehnter Pfad. Angabe korrigieren und mit demselben Titel erneut starten.
- **Zwei Freigaben je Projekt (gibt die Inhaberin):** Erstens gibt der Normen-Hook den Aufruf frei, wenn die
  `normen/projekt.toml` des Projekts das Werkzeug als vertraut führt:

  ```toml
  [werkzeuge]
  vertraut = [{pfad = "~/Projekte/claude-tools/qs/beauftragen.py", unterbefehle = ["auftrag"]}]
  ```

  Zweitens entscheidet danach die eigene Berechtigungsprüfung von Claude Code. Ohne Rückfrage geht es nur mit einer
  allow-Regel in `.claude/settings.json` des Projekts (absoluter Pfad). Sie wirkt nur in einem Ordner, dem Claude Code
  vertraut (Vertrauensdialog einmal bestätigt); gemessen: Die Regel selbst lässt den Aufruf durch, in einem nie
  bestätigten Ordner griffen allow-Regeln aus der Projektdatei dagegen gar nicht. Ein `cd` in ein anderes
  Repository vor dem Aufruf bleibt eine Rückfrage, also abgelehnt – die Sitzung erreicht nur ihr eigenes Projekt.

  ```json
  { "permissions": { "allow": ["Bash(/Users/<name>/Projekte/claude-tools/qs/beauftragen.py auftrag:*)"] } }
  ```

  Das Werkzeug wird direkt aufgerufen, nicht über `python3`. Der Lauf dauert Minuten, deshalb im Hintergrund starten.
- **Symlinks im Gegenstand:** Ein Link, der aus dem Gegenstand hinauszeigt, wird nicht gelesen (gemessen: Read
  abgelehnt, Grep folgt ihm nicht). Versucht der Gutachter es trotzdem, endet der Lauf mit Exit 2.
- **Nach Exit 2 oder 3:** Auftrag und Lauf bleiben im Büro liegen, die Meldung nennt den Ordner. Der Titel ist damit
  für diesen Tag vergeben. Liegt dort ein brauchbares Gutachten, entscheidet die Inhaberin, ob es verwendet wird; die
  Regeln werden dafür nicht geweitet.
- **Kosten:** gemessen je Lauf mit sonnet etwa 0,10–0,75 USD (F&E am teuersten).

## Einrichten (einmalig)

> **Pflicht vor dem ersten Auftrag:** Öffne den QS-Ordner (also die Git-Wurzel über den Büros, z. B. `~/Projekte/qs`) einmal in Claude Code und bestätige den Vertrauensdialog („Trust this folder?“). Ohne dieses Vertrauen gelten die Sicherheitseinstellungen der Büros nicht.

Im Terminal wird das QS-Projekt mit folgendem Aufruf eingerichtet:

```bash
bash qs/einrichten.sh <qs-ziel> [--benutzer-agents]
```

In der Desktop-App kannst du Claude diesen Satz geben:
„Richte das QS-Projekt unter `~/Projekte/qs` mit `qs/einrichten.sh` ein.“ (Ergänze `--benutzer-agents`, wenn die Sub-Agenten in `~/.claude/agents/` installiert werden sollen; das erfordert die Freigabe der Inhaberin.)

Das Skript legt im Zielordner je Rolle ein Büro `buero-<rolle>/` mit `eingang/`, `ausgang/`, `CLAUDE.md`, `auftrag-vorlage.md`, `.claude/settings.json` und `.claude/agents/<rolle>.md` an. Mit `--benutzer-agents` richtet es zusätzlich `~/.claude/agents/gutachter-<rolle>.md` ein.

**Für das Startwerkzeug** legt die Inhaberin einmal `~/.config/claude-tools/qs-ort.txt` an: eine Zeile mit dem
absoluten Pfad des QS-Ordners. Die Datei liegt nicht im Repository, `einrichten.sh` schreibt sie nicht.

```bash
echo "$HOME/Projekte/qs" > ~/.config/claude-tools/qs-ort.txt
```

**Hinweis:** Wird der QS-Ordner später verschoben, das Einrichten erneut ausführen und `qs-ort.txt` anpassen – in den Büro-Einstellungen stehen feste absolute Pfade.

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
