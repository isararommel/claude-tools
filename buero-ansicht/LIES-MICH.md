# Büro-Ansicht

Live-Ansicht aller Claude-Code-Sitzungen auf diesem Rechner als isometrische 3D-Agentur bei Nacht (Blick schräg von
oben). Das Gebäude hat drei Abteilungen, jede mit Fluren davor; ein Hauptflur links verbindet sie:

- **Projekte:** ein Büro je Projekt (Ordnername), ein Schreibtisch je Sitzung.
- **Teams und Zuarbeit:** ein Büro je Sub-Agent-Art (`mistral-team`, `gemini-analyst`, `Explore` …). Übergibt eine
  Sitzung Arbeit an einen Sub-Agenten, läuft ein Bote mit Papier über die Flure ins Team-Büro; dort sitzt der Helfer,
  bis er fertig ist, dann bringt ein Bote das Ergebnis zurück.
- **Qualitätssicherung:** ein Büro je QS-Rolle (`buero-<rolle>`). Reicht eine Projektsitzung mit
  `qs/beauftragen.py auftrag <rolle> …` einen Auftrag ein, läuft ein Bote ins QS-Büro; ist der Aufruf fertig, bringt
  ein Bote das Gutachten zurück.

Über jedem Platz schwebt ein Namensschild (Titel der Sitzung, „Braucht dein OK“ oder „Gestoppt“); Büros mit Arbeit
leuchten grün, Büros mit Wartenden orange. Rechts stehen „Wartet auf dich“ und die Aktivität (Übergaben, fertig,
Fehler, Rückfragen), unten je Büro die Liste mit Werkzeug und Dauer.

| Zustand | Bild | Auslöser (Hook) |
|---|---|---|
| arbeitet | sitzt am Tisch und wippt, Bildschirm grün mit Zeilen, Liste unter dem Raum zeigt das Werkzeug | `UserPromptSubmit`, `PreToolUse`, `PostToolUse` |
| wartet auf dich | steht neben dem Stuhl, Hand oben, oranges „?“, Boden und Raum orange | `PermissionRequest`, `Notification` (Freigabe, Rückfrage) |
| bereit | sitzt, dampfende Tasse auf dem Tisch | `SessionStart`, `Stop`, `Notification` `idle_prompt` |
| Fehler | roter Bildschirm, rotes „!“, Rauch | `StopFailure` |
| beendet | leerer, blasser Platz, verschwindet nach 15 Minuten | `SessionEnd` |

Der Tab-Titel zeigt die Zahl der wartenden Sitzungen („(2) wartet · Büro“).

## Wie es funktioniert

- Claude Code schickt jedes Hook-Ereignis per **HTTP-Hook** an einen kleinen lokalen Dienst
  (`buero_ansicht.py`, nur Python-Standardbibliothek, nur `127.0.0.1`).
- Die Seite bekommt Änderungen per **Server-Sent Events** geschoben, nichts fragt im Takt ab (S01).
- Der Zustand liegt nur im Speicher; Eingaben und Werkzeugaufrufe werden nicht protokolliert. Nach einem Neustart des
  Dienstes erscheinen Sitzungen wieder mit ihrem nächsten Ereignis.
- Schutz: Der Dienst nimmt nur Anfragen mit `Host` `127.0.0.1`/`localhost` an (gegen DNS-Rebinding) und `POST` nur mit
  der Kopfzeile `X-Buero-Ansicht: 1` und ohne `Origin` (eine fremde Webseite kann beides nicht senden, CSRF).
- Läuft der Dienst nicht, scheitert der Hook still als „nicht blockierender Fehler“; die Sitzungen arbeiten normal weiter.

Erfasst werden alle Sitzungen, die auf diesem Rechner laufen (Terminal, Desktop-App, Remote Control). Cloud-Sitzungen
auf claude.ai laufen nicht hier und erscheinen nicht.

## Einrichten (einmal, Inhaberin)

1. Hooks in die **Benutzer-Einstellungen** `~/.claude/settings.json` eintragen (zu bestehenden `hooks` ergänzen,
   nicht ersetzen). Jedes Ereignis bekommt denselben Eintrag:

   ```json
   {
     "hooks": {
       "SessionStart":       [{ "hooks": [{ "type": "command", "command": "curl -s -m 1 -o /dev/null -H 'Content-Type: application/json' -H 'X-Buero-Ansicht: 1' --data-binary @- http://127.0.0.1:4747/ereignis", "timeout": 2 }] }],
       "UserPromptSubmit":   [{ "hooks": [{ "type": "http", "url": "http://127.0.0.1:4747/ereignis", "headers": { "X-Buero-Ansicht": "1" }, "timeout": 2 }] }],
       "PreToolUse":         [{ "hooks": [{ "type": "http", "url": "http://127.0.0.1:4747/ereignis", "headers": { "X-Buero-Ansicht": "1" }, "timeout": 2 }] }],
       "PostToolUse":        [{ "hooks": [{ "type": "http", "url": "http://127.0.0.1:4747/ereignis", "headers": { "X-Buero-Ansicht": "1" }, "timeout": 2 }] }],
       "PostToolUseFailure": [{ "hooks": [{ "type": "http", "url": "http://127.0.0.1:4747/ereignis", "headers": { "X-Buero-Ansicht": "1" }, "timeout": 2 }] }],
       "PermissionRequest":  [{ "hooks": [{ "type": "http", "url": "http://127.0.0.1:4747/ereignis", "headers": { "X-Buero-Ansicht": "1" }, "timeout": 2 }] }],
       "Notification":       [{ "hooks": [{ "type": "http", "url": "http://127.0.0.1:4747/ereignis", "headers": { "X-Buero-Ansicht": "1" }, "timeout": 2 }] }],
       "Stop":               [{ "hooks": [{ "type": "http", "url": "http://127.0.0.1:4747/ereignis", "headers": { "X-Buero-Ansicht": "1" }, "timeout": 2 }] }],
       "StopFailure":        [{ "hooks": [{ "type": "http", "url": "http://127.0.0.1:4747/ereignis", "headers": { "X-Buero-Ansicht": "1" }, "timeout": 2 }] }],
       "SubagentStart":      [{ "hooks": [{ "type": "http", "url": "http://127.0.0.1:4747/ereignis", "headers": { "X-Buero-Ansicht": "1" }, "timeout": 2 }] }],
       "SubagentStop":       [{ "hooks": [{ "type": "http", "url": "http://127.0.0.1:4747/ereignis", "headers": { "X-Buero-Ansicht": "1" }, "timeout": 2 }] }],
       "SessionEnd":         [{ "hooks": [{ "type": "http", "url": "http://127.0.0.1:4747/ereignis", "headers": { "X-Buero-Ansicht": "1" }, "timeout": 2 }] }]
     }
   }
   ```

   `SessionStart` erlaubt keine HTTP-Hooks, deshalb dort `curl` (liefert den Sitzungsnamen aus `/rename`). Die
   übrigen Ereignisse laufen als HTTP-Hook synchron und damit in der richtigen Reihenfolge; Hintergrund-Hooks
   (`async`) könnten sich überholen und falsche Zustände zeigen.
   Gibt es `allowedHttpHookUrls` in den Einstellungen, dort `http://127.0.0.1:4747/*` ergänzen.
2. Dienst starten: `python3 ~/Projekte/claude-tools/buero-ansicht/buero_ansicht.py` (anderer Port: `--port 4800`,
   dann auch die URL in den Hooks anpassen).
3. Im Browser `http://127.0.0.1:4747/` öffnen.

Laufende Sitzungen übernehmen geänderte Hooks erst nach einem Neustart der Sitzung.

## Tests

`python3 tests/test_buero_ansicht.py` (Teil von `make test`).
