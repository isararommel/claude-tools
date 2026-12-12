# DOK-0: Messprotokoll Generator-Prototyp (09.12.2026)

**Entscheidung: Zensical.** Der Rückfall auf MkDocs 1.6.1 mit Material ist nicht nötig.

**Aufbau des Prototyps:**
- Gemessen hat ein Sonnet-Sub-Agent. Claude hat die Ausschlussprüfung, den Suchindex und Größe und Dateizahl selbst
  nachgezählt.
- Material:
  - die Fixture ([doku/fixture.sh](../../../doku/fixture.sh), seit DOK-1 dort und erweitert);
  - aus claude-tools `agenten-normen/projekt/normen/normen.py` (4340 Zeilen) sowie `LIES-MICH.md` und `KONZEPT.md`.
- Umgebung: Wegwerf-venvs mit Python 3.13.
- Gebaut wurde aus derselben, per Skript erzeugten `mkdocs.yml` mit `site_url …/doku/`, `font: false`, `show_source: false`
  und `docstring_style: google`.

**Installiert:**
- A: zensical 0.1.5 (mit zensical-ui 0.0.44, zieht mkdocs 1.6.1 mit).
- B: mkdocs 1.6.1 mit mkdocs-material 9.8.2.
- Beide: mkdocstrings 1.0.8 und mkdocstrings-python 2.0.11.
- pagefind[bin] 1.6.0 in einem eigenen venv.

## Ergebnisse

| Kriterium | A Zensical 0.1.5 | B MkDocs 1.6.1 + Material 9.8.2 |
|---|---|---|
| Bauzeit (3 Läufe, kalt) | 0,46–0,47 s | 0,37–0,45 s |
| Warnungen | 7, bei beiden gleich: 3 Links auf nicht exportierte Seiten, 4 nicht auflösbare Verweise in Docstrings | 7, gleich; dazu ein Banner zum Ende von Material |
| Sperr-Marken (gesperrt, Forschung, Geheimnis, ignoriert, Quelltext), `grep -r` über die ganze Ausgabe samt Suchindex | keine (von Claude nachgeprüft) | keine (von Claude nachgeprüft) |
| Erlaubte Marke (Beleg, dass die Referenz gerendert wurde) | in Referenzseite und `search.json` | in Referenzseite und `search/search_index.json` |
| Gegenversuch `show_source: true` | Quelltext-Marke erscheint in HTML **und Suchindex** | ebenso |
| Python-Referenz (Args/Returns, Klasse, Methode) | vollständig | vollständig (Beschriftung englisch trotz `language: de`) |
| Große Datei `normen.py` | fehlerfrei, 32 KB | fehlerfrei, 31 KB |
| Suchindex enthält Referenztext | ja | ja |
| Suche im Browser über HTTP unter `/doku/` | geprüft, liefert Treffer | Test nicht bestätigt (Ergebnisse veraltet oder leer, Ursache offen); Index per curl in Ordnung |
| Suche ohne Server (`file://`) | vermutlich nein (`search.js` fehlt); nur am Code belegt | über das Plugin `offline` möglich, im Browser nicht geprüft |
| Unterpfad `/doku/` (`http.server`, curl) | alle Seiten, CSS/JS und der Index mit Status 200 | ebenso |
| Interne Links (Prüfskript) | 116 geprüft, 3 tot (dieselben wie die Warnungen) | 127 geprüft, 3 tot |
| Externe Ressourcen | keine auf den Seiten; CDN-Ladevorgänge nur bei Funktionen, die abgeschaltet sind | ebenso |
| Größe / Dateien | **744 KB / 21** | 2,7 MB / 56 |
| pagefind über die Ausgabe | 974 Wörter, 0,01 s, +700 KB, keine Marke | 960 Wörter, ebenso |

## Folgen für die nächsten Pakete

1. **Generator Zensical:**
   - Es reicht die unveränderte `mkdocs.yml` mit mkdocstrings.
   - Die Ausgabe ist kleiner als bei Material, und die Suche im Browser funktioniert.
   - Ausgeliefert wird über nginx (HTTP). Dass die Suche über `file://` fehlt, ist deshalb ohne Belang.
   - pagefind wird nicht gebraucht.
2. **`show_source: false` ist Pflicht** und wird im Sammelskript fest gesetzt. Grund: Mit `show_source: true` landet
   Quelltext auch im Suchindex. Die Ausgabeprüfung aus DOK-1 muss das zusätzlich abfangen, etwa über die Marke der
   Fixture.
3. **Eigenheiten von Zensical, die das Sammelskript (DOK-2) beachten muss:**
   - Es gibt keinen Schalter `-d`. `site_dir` muss innerhalb des Projektordners liegen.
   - Zensical legt `.cache/` an. Daher wird in einem Wegwerf-Ordner gebaut und danach kopiert.
   - Die Warnungen enthalten ANSI-Farbcodes. `--strict` ist vorhanden, wurde aber nicht getestet.
4. **Nicht exportierte Ziele:** Links in Projektseiten auf Dateien, die nicht exportiert werden, ergeben tote Links. Das
   Sammelskript meldet sie, wie es bei Zensical schon als Warnung geschieht.
5. **Docstrings:** Funktionen ohne Docstring erscheinen nicht. Bei `normen.py` sind es 13 Objekte von 27 öffentlichen
   Funktionen. Die Docstring-Regeln aus Paket CQ verbessern die Referenz unmittelbar.
6. **Nicht geprüft:**
   - `zensical.toml` statt `mkdocs.yml`;
   - `--strict`;
   - die Suche in Material im echten Browser;
   - TS- und Swift-Referenz (DOK-2).
