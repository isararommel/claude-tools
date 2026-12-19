# ARCH-DOK: Übersicht über Aufbau und Datenmodell, Sichtung graphify (18.12.2026)

Auftrag der Inhaberin über die Bereichsleitung (17.12.): „Ja, prüfen lassen“. Prüfen sollte ich, ob die Vorlage für
neue Repositories eine kurze Übersicht über Aufbau und Datenmodell vorsieht. graphify sollte ich mit ansehen: „Ja“.
Anlass war ein Social-Media-Beitrag mit dem Titel „8 Docs vor dem Code“.

## 1. Befund zur Vorlage

- `NEUES-REPOSITORY.md` verlangte in Schritt 3 nur „Basis-Dokumentation (`LIES-MICH.md` oder `README.md`)“. Eine
  Übersicht über Aufbau oder Datenmodell gab es nicht.
- In `vorlage/` gibt es keine KONZEPT-Vorlage, und keine Datei nennt ein Datenmodell (`grep -ril datenmodell vorlage/`
  ohne Treffer).
- **Ergänzt:** Schritt 3 hat jetzt den Pflichtabschnitt „Aufbau und Datenmodell“. Er steht in `LIES-MICH.md`/`README.md`
  oder in `KONZEPT.md`, falls es eine gibt, ist höchstens eine Seite lang und ist keine eigene Datei. Er enthält:
  - Bausteine mit Ordner
  - Datenfluss, auch zu fremden Diensten
  - wichtigste Entitäten mit Schlüsseln und Beziehungen, personenbezogene Felder gekennzeichnet
  - optional ein Mermaid-Diagramm

  Schritt 7 hat dazu einen Abnahmepunkt. Bestehende Projekte ergänzen den Abschnitt beim nächsten größeren Umbau.
- **Keine Normänderung:** `NEUES-REPOSITORY.md` ist eine Anleitung in claude-tools und wird nicht eingespielt. Eine
  Prüfung in `pruefen`, ob der Abschnitt vorhanden ist, wäre eine Normänderung und ist nicht umgesetzt.

## 2. graphify

Quelle: github.com/Graphify-Labs/graphify. Organisation, Apache-2.0, Python, letzter Commit 18.12.2026. Nur über die
GitHub-API gelesen: `README.md`, `BENCHMARKS.md`, `graphify/install.py`, `graphify/llm.py`.

| Befund | Beleg | Zugriff |
|---|---|---|
| Code wird lokal per tree-sitter gelesen, ohne Modell. `graphify extract --code-only` läuft laut README vollständig offline | `README.md` Z. 45, 557 | Datei gelesen |
| Doku, PDFs, Bilder und Video gehen über ein Modell: das Modell des Assistenten oder einen eingestellten API-Schlüssel (Anthropic, OpenAI, Gemini, DeepSeek, Moonshot, Azure, lokal Ollama) | `README.md` Z. 45; `graphify/llm.py` (Endpunkte) | Datei gelesen |
| „No telemetry“ ist eine Angabe der Autor:innen, nicht nachgeprüft | `README.md` Z. 561 | Datei gelesen |
| `graphify install` setzt PreToolUse-Hooks für Claude mit den Matchern `Read\|Glob` und `Bash\|Grep` (`hook-guard`). Mit `--strict` sperren sie das erste Lesen bzw. die erste Suche je Sitzung | `graphify/install.py` Z. 570–604, 1151–1153 | Datei gelesen |
| Die gehostete MCP-Variante (`api.graphify.com/mcp`) lädt den Graphen hoch | `README.md` Z. 371–374 | Datei gelesen |
| `export callflow-html` erzeugt HTML mit Mermaid. Mit installiertem Hook baut es sich bei jedem Commit neu | `README.md` Z. 422 | Datei gelesen |
| Installation als neues Paket `graphifyy` über `uv tool install` oder `pipx` | `README.md` Z. 62, 229 | Datei gelesen |
| Die Zahl „71,5-mal weniger Token“ steht weder in `BENCHMARKS.md` noch im README | Suche in beiden Dateien | Datei gelesen |

**Bewertung:**
- `graphify install` kollidiert mit unseren Normen-Hooks. Es bringt zusätzliche PreToolUse-Hooks auf Lesen und Suchen,
  und `--strict` sperrt Lesezugriffe. Es ändert außerdem Einstellungen und Git-Hooks.
- Die MCP-Variante gibt Projektdaten an einen fremden Dienst. Das ist ausgeschlossen, bei Forschungsdaten ohnehin.
- Brauchbar ist nur der einmalige CLI-Lauf `graphify extract --code-only` mit `export callflow-html` als Entwurfshilfe
  für den Abschnitt „Aufbau und Datenmodell“. Ein Datenmodell erzeugt das Werkzeug nicht, es zeigt Aufrufe und Importe.

**Vorschlag: Freigabe nötig (N05, neues Paket).** Wenn die Inhaberin `uv tool install graphifyy` freigibt, gilt:
- nur der CLI-Lauf, und nur mit `--code-only`
- nie `graphify install`, nie die MCP-Variante
- das Ergebnis von Hand in den Abschnitt übernehmen

Ohne Freigabe schreibt Claude den Abschnitt aus dem Code selbst. Für kleine Projekte reicht das.
