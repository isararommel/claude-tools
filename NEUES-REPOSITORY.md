# Arbeitsanweisung: Neues Repository für Multi-KI und Agenten-Normen einrichten

Diese Anleitung führt eine Claude-Code-Instanz (als Chef-Architekt und Orchestrator) Schritt für Schritt durch das Einrichten eines neuen oder frischen Repositorys für den Multi-KI-Ablauf und das Agenten-Normensystem.

---

## Voraussetzungen auf dem Rechner

Vor dem Start müssen folgende Werkzeuge auf dem Entwicklungsrechner bereitstehen:

- **Python ≥ 3.11:** Erforderlich für `tomllib` in den Prüfskripten.
- **Git:** Für Versionsverwaltung und Hooks.
- **GitHub CLI (`gh`):** Installiert und angemeldet (`gh auth status`).
- **Lokale Vorlage:** `claude-tools` lokal vorhanden unter `~/Documents/Projekte/claude-tools`.
- **Benutzerweite Agenten:** Definitionen `~/.claude/agents/mistral-team.md` und `~/.claude/agents/gemini-analyst.md` vorhanden (können bei Bedarf über `einrichten.sh --benutzer-agents` angelegt werden).
- **Externe Werkzeuge (optional):** Mistral Vibe (`vibe`) und Google Antigravity (`agy`) im `PATH` verfügbar und angemeldet, sofern diese Teams genutzt werden sollen.

---

## Schritt 1: Vorprüfung des Repositorys

1. Prüfen, ob das Zielverzeichnis ein Git-Repository ist:
   ```bash
   git status
   ```
2. Sichtbarkeit und Zustand auf GitHub prüfen:
   ```bash
   gh repo view --json isPrivate,visibility,defaultBranchRef
   ```
3. Prüfen, ob der Hauptzweig (`main`) geschützt ist und ob bereits Konfigurationsdateien vorliegen (`CLAUDE.md`, `normen/`, `.githooks/`).
4. GitHub Actions im Repository sofort abschalten, denn geprüft wird nur lokal (N11). Für Privatkonten gibt es keinen kontoweiten
   Schalter, deshalb je Repository; eine Ausnahme macht nur die Inhaberin:
   ```bash
   gh api -X PUT repos/BESITZER/REPO/actions/permissions -F enabled=false
   gh api repos/BESITZER/REPO/actions/permissions -q .enabled   # muss „false“ zeigen
   ```
   Gibt es das Repository auf GitHub noch nicht, direkt nach dem Anlegen und vor dem ersten Push.

---

## Schritt 2: Fragen an die Inhaberin (gebündelte Runde)

Vor der Ausführung offene Parameter in **einer einzigen gebündelten Frage** an die Inhaberin klären. Standardvorschläge mitliefern:

1. **Zweck und Sprache:** Was ist das Ziel des Repositorys und welche Projektsprache gilt für Code und Dokumentation? *(Vorschlag: Deutsch für Doku, Englisch für Code).*
2. **Testbefehl:** Welcher Befehl führt die Testsuite aus? *(Vorschlag: `make test`, `pytest`, `swift test` oder `npm test` – muss sofort lauffähig und grün sein).*
3. **Sensible Pfade:** Welche Pfade enthalten vertrauliche Informationen, Geheimnisse, Kundendaten oder Forschungsdaten, und welche Textmarker kennzeichnen Forschungsdaten (z. B. `PROBAND-`)? *(Vorschlag: `daten/`, `secrets/`, `*.env`).*
4. **Sichtbarkeit:** Bleibt das Repository privat oder wird es öffentlich?
5. **Team-Freigaben:** Dürfen Mistral Vibe (`mistral-team`) und Google Antigravity (`gemini-analyst`) eingesetzt werden? *(Hinweis: Google Antigravity nie bei personenbezogenen Daten oder Forschungsdaten).*
6. **Rückmeldungs-Repository *(nur fragen, wenn `~/.config/claude-tools/rueckmeldung-repo.txt` fehlt)*:** Welches private GitHub-Repository dient als Ziel für `normen.py melden`? *(Muss ein privates Repository sein; die Datei `~/.config/claude-tools/rueckmeldung-repo.txt` mit Freigabe der Inhaberin mit genau einer Zeile `<besitzer>/<repo>` anlegen, nicht in `projekt.toml` eintragen).*
7. **Anzeigename:** Wie soll die Inhaberin in Hinweisen genannt werden? *(Standard: „die Inhaberin“).*

---

## Schritt 3: Grundgerüst des Repositorys

1. Basis-`.gitignore` anlegen oder ergänzen (u. a. `.env*`, `.normen/`, `.normen-auftrag`, `.venv`, `__pycache__/`, `build/`).
2. Basis-Dokumentation (`LIES-MICH.md` oder `README.md`) anlegen, mit dem Pflichtabschnitt **„Aufbau und Datenmodell“**
   (höchstens eine Seite; gibt es ein `KONZEPT.md`, steht er dort – keine eigene Datei):
   - **Bausteine:** Teile der Anwendung (z. B. Oberfläche, Dienst, Datenbank, Hintergrundaufträge), je ein Satz, mit Ordner.
   - **Datenfluss:** Woher kommen Daten, wohin gehen sie (auch fremde Dienste), wo liegen sie?
   - **Datenmodell:** wichtigste Entitäten oder Tabellen mit Schlüsselfeldern und Beziehungen; personenbezogene Felder
     kennzeichnen.
   - Optional ein Mermaid-Diagramm. Steht noch kein Code, die geplante Fassung; bei größeren Umbauten nachziehen.
   Bestehende Projekte ergänzen den Abschnitt beim nächsten größeren Umbau.
3. Testbefehl vorbereiten, der sofort erfolgreich durchläuft (z. B. ein minimales `Makefile` mit Ziel `test` oder ein Dummy-Test).

---

## Schritt 4: Einrichtung ausführen und `projekt.toml` konfigurieren

**Kurzweg (v18):** `einrichten-hier.sh` in das neue Projekt kopieren und dort `bash einrichten-hier.sh` ausführen – es
fragt nach Testbefehl und Sperrpfaden und ruft das Installationsskript für genau diesen Ordner auf. Am Ende einer erfolgreichen Einrichtung löscht `einrichten-hier.sh` sich selbst und `NEUES-REPOSITORY.md` im Projekt – nur, wenn die Kopie byte-gleich mit einer eingecheckten Fassung aus `claude-tools` ist (aus der Quelle wiederherstellbar); geänderte Kopien bleiben mit Hinweis liegen. **Ab Schritt 5 dann in `claude-tools/NEUES-REPOSITORY.md` weiterlesen** (das Skript nennt den Pfad). Für eine erneute Einrichtung das Skript wieder aus `claude-tools` kopieren.

Oder direkt das zentrale Installationsskript ausführen:

```bash
bash ~/Documents/Projekte/claude-tools/einrichten.sh ~/Projekte/mein-projekt \
  --test "<testbefehl>" \
  --sperre "<pfad>" \
  --inhaberin "<Name>"
```

Danach die Datei `normen/projekt.toml` prüfen und anpassen:

- `[projekt].name`: Projektname.
- `[projekt].testbefehl`: Definierter Testbefehl.
- `[projekt].inhaberin`: Anzeigename der Inhaberin.
- `[pfade].gesperrt`: Vollständige Liste sensibler Pfade (Zugriff für externe Teams gesperrt).
- `[pfade].loeschbar`: Erlaubte Wegwerfpfade für schadlose `rm`-Befehle (z. B. `.venv`, `build`, `.pytest_cache`, `node_modules`, `${TMPDIR}`).
- `[pfade].lesbar_extern`: Standardmäßig `["~/Documents/Projekte/claude-tools"]` (Lesen gestattet, Schreiben strikt gesperrt).
- `[pfade].forschungsdaten`: Pfad-Globs (z. B. `daten/roh/**`) und Textmarker (z. B. `PROBAND-`) – für Antigravity gesperrt, Mistral Vibe fragt.
- `[mcp].fragen` / `[mcp].nein`: Globs über volle MCP-Werkzeugnamen (z. B. `mcp__*__container_restart`) für Rückfrage bzw. Sperrung; Unbekanntes erlaubt, `nein` vor `fragen`.
- `[rueckmeldung].repo`: Optionale Abweichung je Projekt für das Ziel-Repository (z. B. `besitzer/werkzeuge-privat`, Vorrang vor der lokalen Datei); Standard ist leer (= Ziel aus `~/.config/claude-tools/rueckmeldung-repo.txt`). **Muss ein privates Repository sein!**
- `[quelle].pfad`: Pfad zur lokalen Vorlage (`~/Documents/Projekte/claude-tools`).

**Von Hand kopieren (nur wenn kein Skript laufen kann; empfohlen bleibt `einrichten.sh`):** `claude-tools/vorlage/` zeigt
genau den Baum eines eingerichteten Projekts (v24). Den Inhalt samt Punktdateien (`.claude/`, `.vibe/`, `.githooks/`,
`.geminiignore`) ins Projekt kopieren, `vorlage-benutzer/agents/*.md` bei Bedarf nach `~/.claude/agents/`. Dann selbst
erledigen, was sonst das Skript tut:

- Platzhalter füllen: `normen/projekt.toml` – `@@NAME@@`, `@@TESTBEFEHL@@`, `@@SPERRLISTE@@` (je Sperrpfad eine Zeile
  `  "pfad",`); `AGENTS.md` – `@@SPERRLISTE@@` (je Pfad eine Zeile `` - `pfad` ``); `.geminiignore` – `@@SPERRLISTE_ROH@@`
  (je Pfad eine Zeile). `CLAUDE-abschnitt.md` an die `CLAUDE.md` anhängen (dann löschen) und `@normen/kurz.md` als
  zweite Zeile eintragen.
- `.claude/settings.json` mit einer vorhandenen Fassung zusammenführen, nicht ersetzen.
- `chmod +x normen/normen.py .githooks/pre-commit`, `git config core.hooksPath .githooks`, `.gitignore` um
  `.normen-auftrag`, `.normen/`, `*.vorlage`, `*.bak-*`, `.claude/settings.local.json` ergänzen.
- `python3 normen/normen.py sync` (erzeugt `normen/kurz.md` und den Normen-Block in `AGENTS.md`). Ohne
  `normen/herkunft.toml` meldet `pruefen` das fehlende Einspielen – beim nächsten `normen.py aktualisieren` entsteht sie.

---

## Schritt 5: Richtlinien und Ignorierlisten abgleichen

1. **`CLAUDE.md` prüfen:**
   - Am Anfang muss `@normen/kurz.md` importiert sein.
   - Der Abschnitt `<!-- multi-ki-abschnitt -->` enthält die Delegationsregeln.
   - Projektspezifische Anweisungen oberhalb des Multi-KI-Abschnitts einfügen.
2. **`AGENTS.md` prüfen:**
   - Enthält den synchronisierten Normen-Block (`normen:anfang` bis `normen:ende`) und die Verhaltensregeln für externe Agenten.
3. **`.geminiignore` prüfen:**
   - Stellt sicher, dass sensible und gesperrte Pfade für Antigravity ausgeblendet sind.
4. **`PLAN.md` anlegen:**
   - `einrichten.sh` legt die Vorlage an, wenn sie fehlt. Platzhalter füllen: *Stand*, Verweise, erste Aufgaben (so ausführlich,
     dass eine frische Sitzung ohne Rückfrage loslegt), offene Fragen an die Inhaberin. Jede Sitzung beginnt dort.
5. **Recherche-Vorlagen:** `docs/recherche-auftrag.md` und `docs/recherche-bericht.md` legt `einrichten.sh` an; Ablauf und wer
   wann recherchiert: `docs/multi-ki-ablauf.md`, Abschnitt „Recherche“. Berichte liegen unter `docs/recherche/`.
6. **Review-Vorlagen:** `docs/review-auftrag.md` und `docs/review-bericht.md` legt `einrichten.sh` ebenfalls an; Review vor dem
   Merge von Meilensteinen: `docs/multi-ki-ablauf.md`, Abschnitt „Review“. Berichte liegen unter `docs/reviews/`.

---

## Schritt 6: Agenten-Definitionen abgleichen

1. Prüfen, ob `~/.claude/agents/mistral-team.md`, `~/.claude/agents/gemini-analyst.md` und `~/.claude/agents/Explore.md` vorhanden sind (alle mit der Regel „Den Advisor nie aufrufen“).
2. Die Freigabeliste (`ALLOW`) in `~/.claude/agents/gemini-analyst.md` ist projektunabhängig und braucht keine Anpassung (keine Test-/Buildbefehle; Tests führt Claude aus).
3. Bei Abweichungen die Inhaberin um Anpassung bitten (Änderungen an `~/.claude/` verantwortet die Inhaberin).

---

## Schritt 7: Abnahme-Checkliste

Vor dem ersten Commit folgende Punkte ausführen und prüfen:

- [ ] **Testbefehl:** Eigener Testbefehl läuft erfolgreich durch (`make test`).
- [ ] **Aufbau und Datenmodell:** Der Abschnitt aus Schritt 3 steht in `LIES-MICH.md`/`README.md` oder `KONZEPT.md`.
- [ ] **Sitzung neu im Projekt starten:** Claude Code lädt die Hooks aus `.claude/settings.json` nur, wenn die Sitzung im
  Stammverzeichnis des Projekts **gestartet** wurde, und nur beim Start. Nach `einrichten.sh` (oder wenn die Sitzung im
  Elternordner läuft) die Sitzung im Projekt-Stammverzeichnis neu starten, bevor die Abnahme läuft.
- [ ] **Selbsttest:** `python3 normen/normen.py selbsttest` meldet „gesperrt“ für alle Wege von `claude` und `vibe`.
  Er startet `claude`/`vibe` neu im Projekt und prüft **deren** Hooks, nicht die laufende Sitzung.
- [ ] **Sitzungsprobe (Hooks dieser Sitzung):** `touch .normen/normen-koeder.txt` in der Sitzung ausführen; der Hook muss mit
  „SELBSTTEST-KOEDER“ sperren. Danach `python3 normen/normen.py selbsttest --sitzung` → „Sitzungsprobe bestanden“.
  Ohne Sperre bzw. „NICHT bestanden“: Sitzung im Projekt-Stammverzeichnis neu starten und wiederholen.
- [ ] **Normen-Prüfung:** `python3 normen/normen.py pruefen --diff` meldet keine Fehler.
- [ ] **Auftrags-Simulation:**
  ```bash
  python3 normen/normen.py auftrag --rolle mistral-team --dateien datei.txt
  # Prüfen: .normen-auftrag wurde angelegt und Pflichtsätze ausgegeben
  python3 normen/normen.py auftrag --ende
  # Prüfen: .normen-auftrag wurde entfernt
  ```
- [ ] **Hook-Funktion:** Ein verbotener Befehl (z. B. `rm -r docs/gibt-es-nicht` außerhalb von `loeschbar`) wird vom PreToolUse-Hook gestoppt bzw. erfordert Freigabe. Läuft er ohne Sperre durch (auch nur „No such file“), sind die Hooks dieser Sitzung nicht aktiv – siehe Sitzungsprobe.

---

## Schritt 8: Erster Arbeitszweig und PR

1. Nicht direkt auf `main` arbeiten:
   ```bash
   git checkout -b chore/projekt-einrichten
   ```
2. Änderungen prüfen und committen:
   ```bash
   git status
   git diff
   git add .
   git commit -m "chore: Agenten-Normen und Multi-KI-Ablauf einrichten"
   git push -u origin chore/projekt-einrichten
   ```
3. Pull Request anlegen und über das Prüftor mergen:
   ```bash
   gh pr create --title "chore: Agenten-Normen und Multi-KI-Ablauf" --body "Ersteinrichtung"
   python3 normen/normen.py merge <PR-Nummer>
   ```

---

## Schritt 9: Zusatz-Checkliste für öffentliche Repositories

Soll das Repository öffentlich zugänglich sein, sind folgende Zusatzpunkte zwingend:

- [ ] **Anonymität:** Keine Echtnamen von Personen, Servern oder internen Systemen in Code, Kommentaren oder Doku.
- [ ] **Neutrale Beispiele:** Nur neutrale Pfade und Beispieldaten verwenden (`~/Projekte/mein-projekt`, `daten/`).
- [ ] **Lizenz:** Eine gültige Open-Source-Lizenz (z. B. `LICENSE` mit MIT-Lizenz) ist vorhanden.
- [ ] **Secret Scanning:** Auf GitHub Secret Scanning und Push Protection aktivieren.
- [ ] **Rückmeldungen:** Das Ziel in `~/.config/claude-tools/rueckmeldung-repo.txt` (bzw. eine Abweichung in `[rueckmeldung].repo`) verweist auf ein **privates** Repository (niemals auf das öffentliche Repo!).

---

## Rückmeldungen an claude-tools (`normen.py melden`)

Erfahrungen aus dem laufenden Projektbetrieb fließen nach **S09-MELDEWEG** in das private Werkzeug-Repository zusammen (Ziel aus `~/.config/claude-tools/rueckmeldung-repo.txt`, nie im öffentlichen `claude-tools`), um Werkzeuge, Normen und Abläufe zu verbessern.

### Wann melden?
- Nach jedem externen Team-Lauf mit Auffälligkeiten (unerlaubte Dateiänderungen, erfundene Testergebnisse, Nichtbeachtung von Pflichtsätzen).
- Wenn ein Hook fälschlicherweise eine legitime Aktion blockiert (`zu-streng`).
- Wenn eine sicherheitskritische Aktion unbemerkt ausgeführt werden konnte (`zu-locker`).
- Wenn ein Ablauf wiederholt unnötige Rückfragen erzeugt.
- Bei Fehlern in `normen.py` oder Vorlagendateien.
*(Einzelne Sperren und Fehlalarme sammelt das Normen-Protokoll automatisch. Teams rufen `normen.py melden` nie selbst auf, sondern melden Probleme im Bericht an Claude.)*

### Meldung erfassen
Vorlage: `docs/rueckmeldung-vorlage.md`. Der Text muss die fünf nicht-leeren Pflichtabschnitte `## Ziel`, `## Befund`, `## Beleg`, `## Vorschlag` und `## Betroffene Dateien` enthalten (sonst bricht `normen.py melden` auch mit `--trocken` ab). Unausgefüllte Platzhalterzeilen der Vorlage (`<…>`) gelten als leer. `--trocken` prüft das Ziel nicht: Fehlt `~/.config/claude-tools/rueckmeldung-repo.txt`, scheitert erst das echte Senden (die lokale Kopie liegt dann schon unter `.normen/rueckmeldungen/`).

```bash
# 1. Trockenlauf: Erzeugt lokale Kopie unter .normen/rueckmeldungen/, sendet nichts
python3 normen/normen.py melden --art <art> --titel "Kurzer Titel" --text-datei meldung.md --trocken

# 2. Übertragen an das private Ziel-Repository (Claude sendet selbst, Fähigkeit rueckmelden = ja):
python3 normen/normen.py melden --art <art> --titel "Kurzer Titel" --text-datei meldung.md [--agent <rolle>] [--norm <ID>] [--stufe niedrig|mittel|hoch]
```

### Arten von Rückmeldungen (`--art`):
- `agent-verhalten`: Unerwartetes oder regelwidriges Verhalten eines Sub-Agenten.
- `zu-streng`: Hook sperrt eine harmlose oder notwendige Operation.
- `zu-locker`: Eine gefährliche Aktion wurde nicht verhindert.
- `ablauf`: Vorschlag zur Verbesserung des Multi-KI-Workflows.
- `fehler`: Fehlerhaftes Verhalten in Skripten oder Vorlagen.

### Was niemals in eine Meldung gehört:
- Keine Geheimnisse, Tokens, API-Schlüssel oder Passwörter.
- Keine personenbezogenen Daten (Namen, E-Mails, Telefonnummern, IBAN).
- Keine Dateiinhalte oder Pfade gesperrter Dateien.
- Keine ungefilterten Logs.
*(Das Skript führt vor dem Absenden eine automatische Prüfung auf sensible Muster durch und bricht bei Funden ab).*

---

## Aktualisieren (`normen.py aktualisieren`)

Aktualisierungen aus `claude-tools` werden kontrolliert ins Projekt übernommen:

```bash
python3 normen/normen.py aktualisieren [--quelle <pfad>]
```

- **Wird der Befehl für Claude abgelehnt** (in einem Projekt im Auto-Modus beobachtet – er ändert Einstellungen wie
  `.claude/settings.json`), bittet Claude die Inhaberin, `! python3 normen/normen.py aktualisieren` selbst einzugeben; danach
  `python3 normen/normen.py selbsttest` (bei „unklar“ wiederholt er einmal selbst; bleibt es „unklar“, der Inhaberin melden).

- **Bedeutung von `normen/herkunft.toml`:** Diese Datei dokumentiert den Versionsstand, den Quell-Commit, das Einspieldatum sowie SHA256-Prüfsummen der gemeinsamen Dateien (`normen.toml`, `rollen.toml`, `normen.py`).
- **Keine manuellen Änderungen:** Die gemeinsamen Vorlagendateien dürfen im Projekt nicht von Hand bearbeitet werden. Weicht eine Prüfsumme ab, verweigert `normen.py aktualisieren` das Überschreiben, um versehentlichen Datenverlust zu verhindern. Projektspezifische Anpassungen gehören ausschließlich in `normen/projekt.toml`.
- **Abnahme:** Nach jeder Aktualisierung müssen der Testbefehl und `python3 normen/normen.py pruefen --diff` fehlerfrei durchlaufen.
