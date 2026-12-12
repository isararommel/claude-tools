# Doku-Portal: Export und Prüfung

Bausteine für das Code-Doku-Portal (Plan: [docs/plaene/dok-vis-plan.md](../docs/plaene/dok-vis-plan.md)). Das Werkzeug
nutzt nur die Python-Standardbibliothek (ab 3.11) und `git`.

```bash
python3 doku/portal.py export ~/Projekte/mein-projekt "$TMPDIR/doku/mein-projekt"
```

```bash
python3 doku/portal.py pruefen <gebaute-site> --repo ~/Projekte/mein-projekt [--repo …] [--verboten TEXT …]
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

- **Pfad:** Ein Sperreintrag steht als zusammenhängende ganze Segmente irgendwo im Pfad einer Site-Datei. Das letzte
  Segment passt auch ohne Endung, `notizen.md` trifft also die Seite `notizen/index.html`. Ebenfalls Funde sind ein
  Dateiname, den ein Geheimnis-Muster trifft, und Symlinks in der Site.
- **Inhalt:** Eine Zeile aus einer ausgeschlossenen, getrackten Datei steht in der Site.
  - Beide Seiten werden vorher normalisiert: JSON-Escapes, HTML-Tags und Entities fallen weg, übrig bleiben nur
    Buchstaben und Ziffern, ohne Groß-/Kleinschreibung.
  - Verglichen werden mehrere Formen: mit und ohne Tag-Entfernung und mit Tags vor oder nach dem JSON-Dekodieren.
    So fallen auch Zeilen wie `a < b > c` auf, die als `&lt;`/`&gt;` gerendert werden.
  - Nur Zeilen ab 16 solchen Zeichen zählen.
  - Aus Geheimnis-Dateien zählen zusätzlich Werte nach `=` oder `:` ab 8 Zeichen, wenn sie Buchstaben und Ziffern
    mischen. Reine Wörter wie `production` aus einer `.env.example` zählen nicht.
  - Zeilen, die auch in exportierten Dateien stehen (Lizenzkopf, Importe), sind kein Fund.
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
  garantiert das Sammelskript (DOK-2) über die Konfiguration; die Fixture-Marke prüft es nur im Test.
- **Unterschiedliche Schreibweise:** Text, der in der Site anders geschrieben ist als in der Quelle (z. B. als
  Markdown-Tabelle umgebrochen), kann der Zeilenvergleich übersehen. Dasselbe gilt für Teilzitate unter 16 Zeichen.
- **Pfadnennungen im Fließtext:** Namen gesperrter Ordner in Links oder Text werden nicht gesucht, nur Site-Pfade und
  Inhalte.
- **Base64 und `data:`-URIs** werden nicht dekodiert.
- **Mehrere Projekte in einer Site:** Sperrlisten und erlaubte Zeilen aller `--repo` gelten für die ganze Site. Sperrt
  Projekt A `daten/`, ist eine erlaubte Seite `daten/` von Projekt B ein Fund. DOK-2 ordnet dafür jedem Repository
  seinen Site-Unterordner zu.
- **Commit:** `pruefen` rechnet mit dem aktuellen HEAD jedes Repositorys. DOK-2 führt die SHA aus dem Export mit und
  bricht ab, wenn sie abweicht.
- **Speicher:** Alle Blobs eines Commits werden auf einmal gelesen. Für einige Dutzend Projekte üblicher Größe reicht
  das. Bei großen getrackten Forschungsdaten (GB-Bereich) müsste das Lesen als Strom mit Größengrenze erfolgen
  (Folgeaufgabe).

## Fixture

`bash doku/fixture.sh <ordner>` legt ein Test-Repository mit allen Ausschluss-Fällen und Marken an; es wird in
`tests/test_doku_portal.py` genutzt.
