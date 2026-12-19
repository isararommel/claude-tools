# Sichtung ER: vier Erweiterungen für Claude Code (16.12.2026)

Auftrag der Inhaberin über die Bereichsleitung (16.12.): „Ja prüfen und brauchbares übernehmen“. Anlass war ein
Social-Media-Beitrag mit unbelegten Angaben. Gelesen wurde nur über die GitHub-API (`gh api …/contents`). Nichts wurde
geklont, installiert oder ausgeführt. Die Sichtung machten zwei Claude-Sub-Agenten (Sonnet). Eigentümer, Lizenz und
Daten hat Claude danach selbst mit `gh api repos/…` nachgeprüft (16.12.).

| Repository | Eigentümer, Lizenz, letzter Push | Ergebnis |
|---|---|---|
| github.com/DietrichGebert/ponytail | Privatperson, MIT, 14.12.2026 | verworfen; eine Idee mit Freigabe |
| github.com/heydamir/unslop | Privatperson, CC BY 4.0, 11.12.2026 | übernommen (eigene Formulierung) |
| github.com/google/elephant-goldfish-model | Organisation google, Apache 2.0, 16.12.2026; README: „not an officially supported Google product“ | teilweise übernommen |
| github.com/anthropics/claude-plugins-official, `plugins/claude-code-setup` | Organisation anthropics | verworfen (nichts Neues), Plugin nicht installieren |

## 1. Ponytail – verworfen

Ponytail ist ein Regelsatz im Stil eines „faulen Senior-Entwicklers“ als Plugin. Er bringt Hooks für SessionStart,
SubagentStart und UserPromptSubmit mit, die als `node -e` laufen (`hooks/claude-codex-hooks.json`, `AGENTS.md`, Datei
gelesen). Gründe für „verworfen“:

- Der Regelsatz verlangt „one small test“ für neue Logik und das Nachziehen gebrochener Tests. Das widerspricht N02.
- Er verlangt eine eigene Schlusszeile („what you skipped“) und kollidiert damit mit S08 und den Berichtsformaten.
- Der Regelsatz kommt in jede Sitzung und in jeden Sub-Agenten dazu, vermutlich auch bei jedem Prompt (Datei nur zum
  Teil gelesen). Das kostet Kontext,
  statt welchen zu sparen (S11).
- Ein Hook-Text drängt dazu, die `statusLine` in `~/.claude/settings.json` zu setzen. Das ist eine Einstellung unter ~/.
- Ein optionaler Webhook schickt Daten nach jedem Zug an eine fremde URL.

Die inhaltlich passenden Regeln (kleinste vollständige Änderung) decken S02 und N08 schon ab.

**Freigabe nötig:** Die Idee „Codebase-Karte“ (`hooks/ponytail-map.js`): Beim Sitzungsstart gibt sie ohne Modell eine
Zeile mit vorhandenen Funktionen und Klassen aus, höchstens 2000 Zeichen. Das spart Suchschritte. Bei uns wäre das ein
eigener SessionStart-Hook in Python. Der Nutzen ist vermutlich gering, weil unsere Repositories klein sind. Es wäre
eine Normänderung.

## 2. Unslop – übernommen in S15 und `qs/rollen/design.md`

Unslop ist ein Skill, der KI-typische Oberflächen umbaut (`skills/unslop/SKILL.md`, `references/signs.md`, Datei
gelesen). Übernommen wurden nur Prüfpunkte in eigener Formulierung, kein Wortlaut, Quelle genannt:

- Template-Probe und typische KI-Merkmale (Verläufe, Leuchten, Emoji-Icons, gleiche Karten, Werbesprache).
- Zahlenformat und Tabellenziffern, verschachtelte Radien.
- Technische Bewegungsregeln (nur `transform`/`opacity`, kein `transition: all`, keine Endlosschleifen) in S15.

Nicht übernommen: der Arbeitsablauf (Audit, Richtung, neun Durchgänge), das Video-Werkzeug und feste Maße wie die
Breite der Seitenleiste. Den Skill installieren wir nicht (N05).

Zur Gegenüberstellung mit dem Skill `frontend-design`: Unslop will für Arbeitsoberflächen Grau als Basis und einen
einzigen Akzent. `frontend-design` will mutige Paletten und ungewöhnliche Schrift. `design.md` löst das so:
„Charakter begründet, Arbeitsoberflächen ruhig“.

## 3. Elephant Goldfish – teilweise übernommen

Elephant Goldfish ist ein Prüfmodell für Entwürfe vor der Umsetzung: eine Sitzung mit Kontext entwirft, frische Prüfer
ohne Verlauf prüfen (`README.md`, `agents/*.md`, zehn Dateien gelesen). Es ist ausdrücklich kein Code-Review und
ergänzt unser Qualitätstor (N12), den Advisor (S07) und das Review.

**Übernommen** in `docs/review-auftrag.md` und den Abschnitt Review in `docs/multi-ki-ablauf.md`:

- Prüffrage 0: zuerst in eigenen Worten zusammenfassen.
- Prüffrage 3: Verweise auf nicht Vorhandenes und Behauptungen gegen den Code, soweit aus Diff und genannten Dateien
  ersichtlich.
- Ein Team ohne Bericht gilt als „nicht gelaufen“.

**Freigabe nötig:** ein eigener Review-Schritt für Entwürfe vor der Umsetzung (Stufen mit Haltepunkt) und ein
„Drift-Bericht“ (Dokument gegen Code). Beides ändert den Ablauf nach S07 und N11.

**Verworfen:** das Plugin selbst (N05) und der TRIZ-Prüfer (Nutzen gering).

## 4. Claude Code Setup – verworfen

Das Plugin ist ein nur lesender Skill (`skills/claude-automation-recommender/SKILL.md`). Er empfiehlt je Kategorie ein
bis zwei Automatisierungen. Seine Kriterien im Abgleich mit unseren Normen:

| Kriterium | Abgleich |
|---|---|
| `.env` sperren | deckt N03 ab |
| Lockfiles sperren | deckt N12 ab |
| Formatieren nach dem Edit | deckt N12 ab (`make fix`) |
| Sicherheits- und Code-Prüfer als Sub-Agenten | decken die Gutachter und das Review ab |
| Sub-Agent `test-writer` | widerspricht N02 |
| Allow-Regel `Bash(git commit:*)` | widerspricht N10/N11 |
| Memory-MCP, weitere Plugins | widersprechen N05 und S11 |
| Tests nach jedem Edit automatisch (PostToolUse) | fehlt bei uns; kostet bei jedem Edit Zeit, nicht vorgeschlagen |
| MCP context7 (Live-Doku) | fehlt bei uns; passt zu S04, wäre ein neuer Dienst (N05, Freigabe) |
| Skills mit Nebenwirkungen nur durch Nutzer:innen (`disable-model-invocation`) | fehlt bei uns; Merkposten für das Paket SK |

Es gibt nichts Neues, das ohne Freigabe sofort brauchbar wäre. Das Plugin installieren wir nicht.
