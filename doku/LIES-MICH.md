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
| `geheimnis` | Geheimnis-Muster aus `[pfade].geheimnisse` plus eine feste Grundliste, ohne Groß-/Kleinschreibung |
| `ignoriert` | getrackte Dateien, die `.gitignore` trifft |

**Sperrlisten** werden aus `normen/projekt.toml` in HEAD **und** im Arbeitsbaum gelesen und vereinigt; es gilt die
strengere.

**Abbruch ohne Zielordner (Exit 2)** in diesen Fällen:
- die Datei fehlt oder ist kein gültiges TOML;
- `[pfade]` oder `[pfade].gesperrt` fehlt;
- ein Eintrag ist leer, absolut, enthält `..` oder ein Glob-Zeichen;
- das Ziel existiert schon oder liegt in einem git-Repository;
- der Repository-Pfad ist nicht die Wurzel eines Repositorys.

**Schreiben:** Der Export entsteht in einem Geschwister-Ordner und wird erst am Ende umbenannt, ein Abbruch hinterlässt
also nichts Halbes.

**Bericht:** Die Ausgabe nennt die HEAD-SHA und jeden weggelassenen Pfad mit Grund, nie Inhalte.

## `pruefen`: Prüfung der gebauten Site

Die Prüfung berechnet die Filter je `--repo` neu und meldet jeden dieser Funde (Exit 1):

- **Pfad:** Eine Datei der Site liegt unter einer gesperrten Präfix-Folge oder trägt einen Geheimnis-Namen. Symlinks
  in der Site zählen ebenfalls als Fund.
- **Inhalt:** Eine Zeile aus einer ausgeschlossenen, getrackten Datei steht in der Site.
  - Beide Seiten werden vorher normalisiert: JSON-Escapes, HTML-Tags und Entities fallen weg, übrig bleiben nur
    Buchstaben und Ziffern, ohne Groß-/Kleinschreibung.
  - Nur Zeilen ab 16 solchen Zeichen zählen.
  - Zeilen, die auch in exportierten Dateien stehen (Lizenzkopf, Importe), sind kein Fund.
  - `.gz` und `objects.inv` werden vorher entpackt.
- **Schlüsselformen:** privater PEM-Schlüssel, GitHub-, AWS-, Anthropic- oder Slack-Token.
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
  Markdown-Tabelle umgebrochen), kann der Zeilenvergleich übersehen.

## Fixture

`bash doku/fixture.sh <ordner>` legt ein Test-Repository mit allen Ausschluss-Fällen und Marken an; es wird in
`tests/test_doku_portal.py` genutzt.
