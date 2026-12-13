# Doku-Portal: Export, Bau und Prüfung

Bausteine für das Code-Doku-Portal (Plan: [docs/plaene/dok-vis-plan.md](../docs/plaene/dok-vis-plan.md)). Das Werkzeug
nutzt nur die Python-Standardbibliothek (ab 3.11) und `git`.

```bash
python3 doku/portal.py export ~/Projekte/mein-projekt "$TMPDIR/doku/mein-projekt"
```

```bash
python3 doku/portal.py pruefen <gebaute-site> --repo ~/Projekte/mein-projekt [--repo …] [--verboten TEXT …]
```

```bash
python3 doku/sammeln.py projekte.toml <ziel> [--generator zensical] [--ausfuehrlich]
```

## `export`: gefilterter Export

**Quelle** ist der Dateibaum von HEAD. Ungetrackte und nicht committete Änderungen fehlen also immer. In den Export
kommt nicht:

| Grund | Was |
|---|---|
| `gesperrt`, `forschung` | Präfixe aus `[pfade].gesperrt` und `[pfade].forschungsdaten`. Verglichen wird wie im Normen-Hook (Präfix, ohne Groß-/Kleinschreibung) und zusätzlich NFC-normalisiert. |
| `sperrliste` | `normen/projekt.toml` selbst, weil sie die Namen gesperrter Ordner nennt |
| `symlink`, `submodul` | Links und Submodule |
| `geheimnis` | Geheimnis-Muster aus `[pfade].geheimnisse` plus eine feste Grundliste, ohne Groß-/Kleinschreibung; ein Muster mit `/` am Ende (`zugang/`) trifft Ordner |
| `ignoriert` | Dateien aus HEAD, die eine Ignorier-Regel trifft (`git check-ignore --no-index` auf die HEAD-Pfade, nicht nach dem Index). Die Regeln stammen aus der `.gitignore` des Arbeitsbaums und den globalen Excludes des Rechners; das Ergebnis hängt also davon ab, und zusätzliche Regeln schließen nur mehr aus. |

**Sperrlisten** werden aus `normen/projekt.toml` in HEAD **und** im Arbeitsbaum gelesen und vereinigt; es gilt die
strengere.

**Abbruch ohne Zielordner (Exit 2)** in diesen Fällen:
- die Datei fehlt, ist kein UTF-8 oder kein gültiges TOML;
- `[pfade]` oder `[pfade].gesperrt` fehlt;
- ein Schlüssel in `[pfade]` sieht nach Sperrliste aus, heißt aber anders (Tippfehler wie `forschungs_daten`);
- ein Eintrag ist leer, absolut, enthält `..` oder ein Glob-Zeichen;
- das Ziel existiert schon, sein Elternordner fehlt, oder es liegt in einem git-Repository;
- der Repository-Pfad ist nicht die Wurzel eines Repositorys.

**git-Umgebung:** `GIT_DIR`, `GIT_INDEX_FILE`, `GIT_WORK_TREE` usw. eines umgebenden Hooks werden nicht übernommen.

**Schreiben:** Der Export entsteht in einem Geschwister-Ordner und wird erst am Ende umbenannt, ein Abbruch hinterlässt
also nichts Halbes.

**Bericht:** Die Ausgabe nennt die HEAD-SHA und die Anzahl weggelassener Dateien je Grund, nie Inhalte. Die einzelnen
Pfade, also auch die Namen gesperrter Ordner, nennt sie nur mit `--ausfuehrlich`. Die Option gehört daher nicht in
Bau-Protokolle.

## `pruefen`: Prüfung der gebauten Site

Die Prüfung berechnet die Filter je `--repo` neu und meldet jeden dieser Funde (Exit 1):

- **Pfad:**
  - `--repo PFAD`: Ein Sperreintrag steht als zusammenhängende ganze Segmente irgendwo im Pfad einer Site-Datei. Das
    letzte Segment passt auch ohne Endung, `notizen.md` trifft also die Seite `notizen/index.html`.
  - `--projekt UNTERORDNER PFAD SHA`: Die Sperreinträge dieses Repositorys gelten nur in seinem Unterordner und
    müssen am Anfang des Pfads darin stehen, wie beim Export (`fx/intern/…` ist ein Fund, `fx/api/intern/` nicht).
    Dateien außerhalb aller Unterordner (Suchindex, Assets) prüfen so gegen alle Projekte. Weicht HEAD von der SHA
    ab, bricht die Prüfung ab (Exit 2).
  - Ebenfalls Funde sind ein Dateiname, den ein Geheimnis-Muster trifft, und Symlinks in der Site.
- **Inhalt:** Eine Zeile aus einer ausgeschlossenen, getrackten Datei steht in der Site.
  - Beide Seiten werden vorher normalisiert: JSON-Escapes, HTML-Tags und Entities fallen weg, übrig bleiben nur
    Buchstaben und Ziffern, ohne Groß-/Kleinschreibung.
  - Verglichen werden mehrere Formen: mit und ohne Tag-Entfernung und mit Tags vor oder nach dem JSON-Dekodieren.
    So fallen auch Zeilen wie `a < b > c` auf, die als `&lt;`/`&gt;` gerendert werden.
  - Nur Zeilen ab 16 solchen Zeichen zählen.
  - Aus Geheimnis-Dateien zählen zusätzlich Werte nach `=` oder `:` ab 8 Zeichen, wenn sie Buchstaben und Ziffern
    mischen. Reine Wörter wie `production` aus einer `.env.example` zählen nicht.
  - Zeilen, die auch in exportierten Dateien stehen (Lizenzkopf, Importe), sind kein Fund, gleich aus welchem der
    geprüften Repositorys.
  - `.gz` und `objects.inv` werden vorher entpackt.
- **Schlüsselformen:** privater PEM-Schlüssel, Token oder Schlüssel von GitHub, AWS, Anthropic, Slack, OpenAI
  (`sk-proj-`), Google-API, Stripe (live), GitLab sowie JWT.
- **`--verboten`:** Ein Kanarien-Text kommt vor, z. B. die Quelltext-Marke der Fixture.
- **Nicht prüfbar:** Eine Datei ist weder UTF-8 noch Bild oder Font.

Ausgegeben werden nur Fundstellen (Site-Datei, Grund, Quellpfad), nie der gefundene Text. Exit 0 heißt sauber,
2 heißt Konfigurationsfehler; eine leere Site ist ebenfalls ein Konfigurationsfehler.

## Grenzen

- **Geheimnisse ohne erkennbares Muster:** Ein versehentlich committetes Geheimnis in einer erlaubten Datei findet nur
  die Prüfung der Schlüsselformen.
- **Binäre ausgeschlossene Dateien:** Sie werden nur über den Pfad geprüft, nicht über ihren Inhalt (Hinweis in der
  Ausgabe).
- **Sperrliste:** Ihr Inhalt wird nicht abgeglichen, weil sie Konfiguration ist und ihre Zeilen oft auch in der Doku
  stehen. Die Datei selbst wird nie exportiert.
- **Quelltext in der Referenz:** Bei echten Projekten belegt die Prüfung nicht, dass `show_source` aus ist. Das
  garantiert `sammeln.py` über die feste Konfiguration und das Entschärfen von Direktiven.
- **Unterschiedliche Schreibweise:** Text, der in der Site anders geschrieben ist als in der Quelle (z. B. als
  Markdown-Tabelle umgebrochen), kann der Zeilenvergleich übersehen. Dasselbe gilt für Teilzitate unter 16 Zeichen.
- **Pfadnennungen im Fließtext:** Namen gesperrter Ordner in Links oder Text werden nicht gesucht, nur Site-Pfade und
  Inhalte.
- **Base64 und `data:`-URIs** werden nicht dekodiert.
- **Gemeinsame Assets:** Sperrt ein Projekt einen Namen, den der Generator für eigene Dateien nutzt (`assets/`,
  `search/`), ist jeder Bau ein Fund. Dann den Sperreintrag genauer fassen.
- **Doppelte Arbeit:** `pruefen` liest Filter und Blobs je Projekt noch einmal, statt sie vom Export zu übernehmen.
- **Speicher:** Alle Blobs eines Commits werden auf einmal gelesen. Für einige Dutzend Projekte üblicher Größe reicht
  das. Bei großen getrackten Forschungsdaten (GB-Bereich) müsste das Lesen als Strom mit Größengrenze erfolgen
  (Folgeaufgabe).

## `sammeln.py`: Bau der Site

Baut aus einer Projektliste eine Site mit einem Unterordner je Projekt. Gelesen wird nur der Export.

```toml
[portal]
titel = "Code-Doku"

[[projekt]]
name = "mein-projekt"              # Site-Unterordner: ein Ordnername ohne / und ohne führenden Punkt
repo = "~/Projekte/mein-projekt"
python = ["src/paket", "werkzeug/skript.py"]   # optional: Pakete oder Module für die Referenz
```

**Ablauf:**
1. Projektliste und Ziel prüfen. Unbekannte Schlüssel, doppelte Namen oder Modulnamen und Module, die nicht im
   Export liegen, führen zu Exit 2, bevor etwas angelegt wird.
2. Jedes Projekt mit `portal.export` in einen Arbeitsordner im System-Temp exportieren.
3. `docs/<name>/` aufbauen:
   - Alle `*.md` des Exports kommen hinein, darin jedes `:::` entschärft: Nach jedem Doppelpunkt, dem zwei weitere
     folgen, steht ein Leerzeichen ohne Breite. Sonst könnten mkdocstrings-Direktiven mit lokalem `options:`
     `show_source` oder den Import von Projektcode einschalten. Markdown erkennt Direktiven auch in
     Definitionslisten, Fußnoten und `<div markdown>`, daher gilt die Regel überall. Die Anzeige bleibt gleich.
   - Dazu je gelistetem Modul eine Seite `api/<modul>.md`.
   - Die Übersicht `index.md` nennt Projekte und SHA.
4. Die Konfiguration erzeugt das Skript selbst (JSON als YAML).
   - Erweiterungen stehen auf einer festen Liste ohne snippets, include und macros.
   - mkdocstrings läuft mit `show_source`, `allow_inspection` und `force_inspection` aus.
   - Einziger Suchpfad ist eine Kopie der gelisteten Module.
   - Eine `mkdocs.yml` des Projekts wird nie verwendet.
5. Generator aufrufen: `<generator> build --config-file …`, ohne Shell, ohne `GIT_*`, Zeitgrenze 30 min.
   - Ohne `--strict`, denn tote Links (etwa in Vorlagen) sollen den Bau nicht verhindern.
   - Er führt keinen Projektcode aus. Nachgestellt mit Zensical 0.1.5 und mkdocstrings-python 2.0.11: Ein Modul, das
     beim Import eine Datei schreibt, wird nicht importiert, auch nicht über Direktiven in Projekt-Markdown.
6. `portal.pruefen` mit Unterordner und SHA je Projekt. Erst bei 0 Funden wird die Site über einen
   Geschwister-Ordner ans Ziel verschoben.

**Exit-Codes:** 0 gebaut, 1 Funde, 2 Konfigurationsfehler, 3 Generator fehlgeschlagen oder nicht startbar. Der
Arbeitsordner wird immer weggeräumt, auch bei SIGTERM.

**Bau-Protokoll:** Es nennt Anzahlen und Fundstellen in der Site, aber keine Sperreinträge, keine Quellpfade und keine
Ausgabe des Generators, denn Warnungen zu toten Links nennen Linkziele. Das alles zeigt nur `--ausfuehrlich`; die
Option gehört nicht in Bau-Protokolle.

**Grenzen:**
- **Sprachen:** Swift und andere Sprachen erscheinen nur über ihr Markdown. TypeScript (typedoc) und OpenAPI (redoc)
  kommen mit dem Portal-Repository (DOK-3).
  - Für Swift bräuchte `docc` einen `swift build`, der Build-Plugins und Makros ausführt.
- **Rohes HTML:** Inline-HTML aus Projekt-Markdown geht unverändert in die Site. Das Portal braucht daher einen eigenen
  Origin und eine strikte CSP (DOK-3).

## Fixture

`bash doku/fixture.sh <ordner>` legt ein Test-Repository mit allen Ausschluss-Fällen und Marken an; es wird in
`tests/test_doku_portal.py` genutzt.
