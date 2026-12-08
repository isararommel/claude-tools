# Plan DOK und VIS: Code-Doku-Portal und Code-Visualizer

Stand 08.12.2026, Branch `claude/paket-dok-vis-f5628f`. Nur Plan, keine Umsetzung und keine Installation. Das Paket
ändert keine Normdateien. Die parallel laufenden Pakete CQ (Code-Qualität) und SM (Stufenmodell) bleiben unberührt.

**Grundlage:** F&E-Gutachten [docs/gutachten/2026-12-08-fue-dok-vis-stand-der-technik/](../gutachten/2026-12-08-fue-dok-vis-stand-der-technik/gutachten.md)
(Sonnet, 0,59 USD). Die tragenden Befunde 1 und 2 hat Claude an der Quelle nachgeprüft (Abschnitt 1).

**Wunsch der Inhaberin, sinngemäß:**
- Eine Dokumentation des gesamten Codes auf einer Doku-Plattform auf dem eigenen Server.
- Später ein Visualizer, der die ganze Code-Basis zeigt: ihre Struktur, ihre Kommunikation und ihre Funktion.

## 1. Was das Gutachten am Entwurf ändert

| Entwurf | Befund | Folge für den Plan |
|---|---|---|
| Statische Site mit MkDocs Material | **Bestätigt an der Quelle:** Laut README von Material for MkDocs endet die Pflege am 05.05.2027; bis dahin gibt es nur kritische Korrekturen (letzte Version 9.8.2 vom 19.11.2026). MkDocs 2.0 hat kein Plugin-System und ist mit Material nicht verträglich (Gutachten, Befund 1). | Kein neuer Aufbau auf Material. **Zensical** (Nachfolger derselben Autoren, MIT, liest `mkdocs.yml`, v0.1.5 vom 02.12.2026) wird zuerst im Prototyp geprüft. Rückfall 1: MkDocs 1.6.1 mit Material, fest gepinnt, mit Umzug bis 05/2027. Rückfall 2: Starlight oder Docusaurus. |
| Mehrere Repositories in einer Site | Das multirepo-Plugin ist inaktiv; das monorepo-Plugin hängt an MkDocs 1.x (Befund 5, Antwort 2). | Ein eigenes, kurzes Sammelskript statt Plugin. Es ist vom Generator unabhängig. |
| Erklärende Seiten von `gemini-analyst` | Es gibt kein fertiges LLM-Werkzeug, das zum Rahmen passt: deepwiki-open braucht Docker und externe Schlüssel, RepoAgent kann nur Python (Befund 6). | Eigener schlanker Ablauf wie im Entwurf: Ein Modell entwirft, Claude prüft, das Ergebnis liegt als Markdown im Projekt. |
| Wiki.js/BookStack nur bei Bedarf | Ein Wiki-Server bringt Datenbank, Updates und AGPL/BSL mit (Befund 8). | Kein Wiki. Bearbeitet wird in Markdown im Repository. |
| Ein gemeinsames Graph-JSON | Es gibt kein Einheitsformat für Python, TS und Swift. SCIP hat keinen Swift-Indexer, Stack Graphs ist archiviert (Befund 4). | Ein eigenes, kleines Graph-JSON bleibt. Die Architekturebene läuft über die Structurizr-DSL. Swift wird als „grob“ gekennzeichnet (tree-sitter). |
| Cytoscape.js mit C4-Zoom | Hierarchisches Zoomen ist als fertige Funktion nicht belegt (Befund 3). | VIS in Stufen: zuerst vorgerenderte Diagramme, die interaktive Seite erst nach einem Prototyp mit echten Daten. |

**Unbelegt im Gutachten:** Antworten 9 und 10 (HTTP-Aufrufe aus Code, Feature-Zuordnung) und alle Aufwandsschätzungen
(A: 3–5, B: 8–15 Personentage) sind Eigenbewertung ohne Quelle. Der Plan nutzt sie nur als grobe Richtung.

## 2. Architektur

```
Projekt-Repositories ──► (1) Export ──► (2) Erzeugen ──► (3) Site bauen ──► (4) Prüfen ──► (5) Einspielskript
   (lokal, Mac)          gefiltert      Referenz, Graph    Generator         Ausgabe +       (make build, die
                         je Projekt     Entwürfe           + Suche           Suchindex       Inhaberin startet es
                                                                                             auf dem Server)
```

1. **Export – die einzige Quelle für alles Weitere** (Build, Lauf-Ordner von Gemini, VIS-Extraktor):
   - Quelle sind nur getrackte Dateien (`git archive HEAD`). `.gitignore`-Inhalte fallen damit weg.
   - Danach entfernt ein **eigener Filter** alle Präfixe aus `[pfade].gesperrt` und `[pfade].forschungsdaten` der
     `normen/projekt.toml` des Projekts, dazu die Geheimnis-Muster aus `[pfade].geheimnisse`.
   - Fehlt die `projekt.toml` oder ist sie unlesbar, **bricht der Export ab** (N08); er überspringt nichts still.
     Grund: `git archive` lässt nur Ungetracktes weg, gesperrte Pfade können aber getrackt sein.
   - Das Ergebnis liegt in einem Wegwerf-Ordner unter `${TMPDIR}`.
2. **Erzeugen**, je Sprache mit fertigen Werkzeugen. Die Sprache wird über `[qualitaet].sprachen` aus Paket CQ erkannt;
   solange es das nicht gibt, über Dateiendungen.
   - Python: mkdocstrings-python mit `show_source: false`.
   - TS: TypeDoc mit typedoc-plugin-markdown.
   - Swift: DocC-Export (`--transform-for-static-hosting --hosting-base-path`) als eigener Unterordner, verlinkt und
     nicht eingebettet.
   - OpenAPI: Redoc, **nur aus eingecheckten Dateien**, nie von einem laufenden Dienst.
   - SQL-Schema: tbls, **nur gegen eine Wegwerf-Datenbank aus den Migrationen**. Geht das nicht, entfällt die Seite;
     nie gegen eine echte Datenbank, nie mit Zugangsdaten.
   - Erklärende Seiten werden nicht beim Bau erzeugt. Sie liegen als geprüftes Markdown im Projekt (Abschnitt 4).
3. **Site bauen:** Der Generator (Zensical nach Prototyp) nutzt eine aus der Projektliste erzeugte Navigation und eine
   Volltextsuche ohne Server (eingebaute Suche oder Pagefind).
4. **Prüfen der fertigen Ausgabe, Suchindex eingeschlossen:**
   - Die Ausgabe darf keinen Pfad aus einer Sperrliste, kein Geheimnis-Muster und keine bekannte Schlüsselform
     enthalten.
   - Jeder Treffer bricht den Bau ab.
   - Zusätzlich gelten die Testfälle aus der Fixture (Paket DOK-1).
5. **Ausliefern:** `make build` erzeugt ein Einspielskript mit eingebetteter Nutzlast, das die Inhaberin auf dem Server
   startet (ein bekanntes Muster). Ausgeliefert wird statisch über einen eigenen vHost hinter der vorhandenen
   Zwei-Faktor-Anmeldung, ohne Container und ohne Datenbank. Einen eingehenden Push-Weg gibt es nicht.

## 3. Repositories: was wohin gehört

| Ort | Inhalt | Warum |
|---|---|---|
| **claude-tools** (öffentlich) | Allgemeines Werkzeug `doku/` (Name offen): Export mit Sperrfilter, Sammelskript, Ausgabeprüfung, Extraktoren für das Graph-JSON, Schema des Graph-JSON, Vorlage der Visualisierungsseite, Anleitung. Dazu Tests mit einer **synthetischen Fixture** (Projekt mit gesperrtem, getracktem Ordner, Geheimnis-Datei, `.gitignore`-Inhalt). | Das ist für jedes Projekt nützlich und enthält nichts Privates. Die Tests belegen den Ausschluss. |
| **Neues privates Portal-Repository** | Projektliste mit Pfaden, Zensical-Konfiguration, Startseite, Feature-Zuordnungen, die zentral gepflegt werden, `make build` und Einspielskript. Nie die gebaute Site, nie Quellcode der Projekte. | Projektnamen und Pfade dürfen nicht in die Öffentlichkeit. |
| **Privates Server-Verwaltungs-Repository** | vHost, Anmeldung, Zielordner und Hostname. | Serverteile gehören laut Vorgabe nur dorthin. |
| **Jedes Projekt** | Erklärende Seiten unter `docs/` (z. B. `docs/architektur.md`), optional eine Feature-Zuordnung `docs/features.yml` (Abschnitt 5). | Doku liegt beim Code und wird mit ihm versioniert. |

Keine neue Norm und kein neuer `projekt.toml`-Abschnitt in diesem Paket. Später denkbar wäre eine Option
„nicht ins Portal“ je Projekt. Sie wird erst nach CQ und SM zusammen mit diesen Paketen entschieden.

## 4. Erklärende Seiten (LLM-Entwurf)

- **„Sensibel“ ist mechanisch festgelegt:** Hat ein Projekt ein nicht leeres `[pfade].gesperrt` oder
  `[pfade].forschungsdaten`, schreibt **kein** externes Team. Den Entwurf übernimmt dann Claude selbst oder er entfällt.
- **Sonst `gemini-analyst`:**
  - Material ist der gefilterte Export aus Schritt 1, im Lauf-Ordner.
  - Gemini liest dabei **Quellcode**, nicht nur die README.
  - Ergebnis: Architektur, Abläufe, Einstieg als Markdown mit der Kopfzeile „Entwurf (Modell), geprüft von Claude am …“.
- **Prüfung durch Claude:** Jede Aussage zu Modulen, Endpunkten und Abläufen wird gegen den Code gehalten. Was sich
  nicht belegen lässt, wird gestrichen. Danach Commit im Projekt.
- **Pflege:** Läuft der Bau, meldet er erklärende Seiten, die älter als die letzte größere Strukturänderung sind (Hinweis,
  kein Abbruch).

## 5. VIS in drei Stufen

| Stufe | Sicht | Quelle | Darstellung |
|---|---|---|---|
| **VIS-1 Struktur und Dienste (deklarativ)** | Systeme, Projekte, Dienste, Module, Importe | compose, nginx-Konfiguration (Upstreams, Pfade) und OpenAPI aus dem Export; Importe für Python (eigener `ast`-Extraktor, ohne neues Paket), TS (dependency-cruiser), Swift (grob) | Erzeugte Structurizr-DSL (C4: System → Container), vorgerendert als SVG je Ebene (Mermaid oder D2) im Portal |
| **VIS-2 interaktiv** | wie VIS-1, dazu Aufrufe innerhalb eines Projekts, wo belastbar | gemeinsames Graph-JSON (Schema in claude-tools) | Statische Seite mit Cytoscape.js (MIT), Compound-Knoten für C4-Ebenen, Layout vorab im Build. Erst nach einem Prototyp mit echten Daten. |
| **VIS-3 Funktion** | Feature ↔ Code | `docs/features.yml` je Projekt: Feature, Kurzbeschreibung, Pfade/Symbole. Ein Sonnet-Sub-Agent schlägt die Zuordnung vor, Claude prüft. | Filter in der VIS-2-Seite. Der Build bricht ab, wenn ein Pfad nicht mehr existiert (gegen Veralten). |

**Graph-JSON:**
- Knoten: `system`, `projekt`, `dienst`, `modul`, `funktion`.
- Kanten: `importiert`, `ruft_auf`, `sendet_an`, `liest_schreibt`, `gehoert_zu_feature`.
- Jede Kante hat das Feld `quelle` (Extraktor) und `genauigkeit` (`sicher` | `grob`).

HTTP-Aufrufe aus Code nimmt der Extraktor nur bei konstanten URLs auf, alles andere ist `grob` (unbelegt, Befund 9).
Emerge, CodeCharta und GitDiagram werden nicht eingesetzt: Sie decken nur Metriken bzw. Dateiebene ab oder brauchen
LLM-Dienste und Cloud-Speicher.

## 6. Pilot

- **Pilot 1, claude-tools:**
  - Belegt Export, Python-Referenz, Shell, Sammelskript, Suche und Einspielskript.
  - Belegt **nicht** den Sperrfilter (`gesperrt = []`) und nicht die Dienst-Sicht (keine Dienste). Dafür gibt es die
    synthetische Fixture.
- **Pilot 2, ein Projekt mit Diensten** (compose/nginx/OpenAPI, möglichst TS und ein gesperrter Pfad):
  - Belegt den Sperrfilter an echten Daten und VIS-1.
  - Welches Projekt das ist, entscheidet die Inhaberin (Frage 3).

## 7. Pakete und Modelle

| Paket | Inhalt | Modell |
|---|---|---|
| **DOK-0 Prototyp Generator** | Wegwerf-Prototyp mit claude-tools und der Fixture: Zensical gegen MkDocs 1.6.1 + Material. Geprüft werden mkdocstrings, Suche, erzeugte Navigation, Unterpfad. Ergebnis: Entscheidung mit Messprotokoll. | Sonnet (Messlauf), Abnahme Opus |
| **DOK-1 Export und Ausgabeprüfung** | Export mit Sperrfilter, Ausgabeprüfung, Tests mit Fixture (Fail-closed-Fälle) in claude-tools. Heikle Kernlogik. | Opus schreibt die Kernlogik, Advisor davor |
| **DOK-2 Sammelskript und Referenz** | Navigation aus der Projektliste, Python/TS/Shell/OpenAPI, DocC als Unterordner | `mistral-team` setzt um, Opus prüft |
| **DOK-3 Portal-Repository und Lieferweg** | privates Repository, `make build`, Einspielskript, Pilot 1; Server-Teil (vHost) als Auftrag ins Server-Verwaltungs-Repository | Sonnet (Mechanik), Opus für das Einspielskript; Server-Teil bei der dortigen Sitzung |
| **DOK-4 Erklärende Seiten** | Ablauf aus Abschnitt 4, zuerst für claude-tools | `gemini-analyst` entwirft, Opus prüft |
| **VIS-1** | Extraktoren (compose, nginx, OpenAPI, Python-Importe, dependency-cruiser), Structurizr-DSL, SVG im Portal, Pilot 2 | Opus für das Schema, `mistral-team` für die Extraktoren |
| **VIS-2** | interaktive Seite mit Cytoscape.js, nach Prototyp | `mistral-team` setzt um, `gutachter-ux` prüft, Opus nimmt ab |
| **VIS-3** | `features.yml`, Vorschlag per Sonnet-Sub-Agent, Prüfung auf tote Pfade | Sonnet (Vorschlag), Opus (Prüfregel) |

Reihenfolge: DOK-0 → DOK-1 → DOK-2/DOK-3 (Pilot 1) → DOK-4 → VIS-1 (Pilot 2) → VIS-2 → VIS-3. DOK-1 und das Graph-Schema
haben Review-Pflicht vor dem Merge (N11).

## 8. Neue Pakete (N05) – Freigabeliste, Lizenz an der Quelle geprüft am 08.12.2026

Die Lizenzen stammen aus der GitHub-API (`repos/<repo>/license`), die Versionen aus dem Gutachten bzw. der Release-API.
Eingesetzt wird nur lokal im Build. Auf dem Server liegen nur statische Dateien.

| Paket | Version | Lizenz | Zweck | Stufe |
|---|---|---|---|---|
| zensical | 0.1.5 | MIT | Generator (Kandidat) | DOK-0 |
| mkdocs + mkdocs-material | 1.6.1 / 9.8.2 | BSD-2 / MIT | Rückfall-Generator, Pflege bis 05/2027 | DOK-0 |
| mkdocstrings + mkdocstrings-python | 1.0.8 / 2.0.11 | ISC | Python-Referenz | DOK-2 |
| typedoc + typedoc-plugin-markdown | 0.28.20 / (V) | Apache-2.0 / MIT | TS-Referenz | DOK-2 |
| swift-docc-plugin | (V) | Apache-2.0 | Swift-Referenz | DOK-2 |
| redoc | 3.3.0 | MIT | OpenAPI-Seiten | DOK-2 |
| tbls | 1.97.0 | MIT | SQL-Schema (nur Wegwerf-DB) | DOK-2, optional |
| pagefind | (V) | MIT | Suche, falls die eingebaute nicht reicht | DOK-0 |
| structurizr (CLI) | (V) | Apache-2.0 | C4-Modell und Export | VIS-1 |
| dependency-cruiser | (V) | MIT | TS-Importe | VIS-1 |
| mermaid **oder** d2 | 12.4.1 / 0.10.1 | MIT / MPL-2.0 | SVG vorrendern | VIS-1 |
| tree-sitter (+ Swift-Grammatik) | 0.27.2 | MIT (Grammatik (V)) | Swift grob | VIS-1, optional |
| cytoscape.js | 3.35.0 | MIT | interaktive Seite | VIS-2 |
| elkjs | (V) | EPL-2.0 | Layout im Build (Einbetten unverändert ist zulässig) | VIS-2, optional |

(V) = Version vor dem Pinnen an der Release-Seite prüfen. Nicht eingesetzt: Wiki-Server, deepwiki-open, RepoAgent,
GitDiagram, CodeCharta, SchemaSpy (Java, LGPL/GPL), scip-python (Lizenz nicht eindeutig: NOASSERTION).

## 9. Risiken

- **Generator:** Zensical ist jung. Gegenmaßnahme: Prototyp DOK-0 und ein Sammelskript, das vom Generator unabhängig
  ist.
- **Datenabfluss:**
  - Sperrfilter mit Fail-closed und Ausgabeprüfung mit Fixture (DOK-1).
  - Geheimnisse, die versehentlich committet wurden, kann `git archive` nicht erkennen; die Musterprüfung der Ausgabe
    mildert das nur.
  - Gemini liest Quellcode nicht sensibler Projekte (Frage 4).
- **Veralten:** Erklärende Seiten und `features.yml` veralten. Gegenmaßnahme: Hinweis bzw. Abbruch im Build.
- **Genauigkeit:** Aufrufe und HTTP-Kanten sind nur teilweise belastbar. Gegenmaßnahme: Feld `genauigkeit` und die
  Kennzeichnung in der Darstellung.

## 10. Fragen an die Inhaberin (mit Empfehlung)

1. **Plattform:** Statische Site, Generator erst nach Prototyp DOK-0. Empfehlung: **ja**, zuerst Zensical, Rückfall
   MkDocs 1.6.1 + Material (gepinnt, Umzug bis 05/2027). MkDocs Material als Dauerlösung ist nicht mehr zu empfehlen.
2. **Lieferweg:** Ein Einspielskript mit eingebetteter Nutzlast, das du auf dem Server startest. Empfehlung: **ja**.
   Es gibt keinen eingehenden Push-Weg, das Muster ist schon bekannt. Einen automatischen Weg kann man später getrennt
   entscheiden.
3. **Projekte:** Welche gehören ins Portal, und welches ist Pilot 2? Empfehlung: Pilot 1 ist claude-tools. Pilot 2 ist
   ein Projekt mit compose, nginx und OpenAPI, möglichst mit TS und einem gesperrten Pfad. Danach alle übrigen eigenen
   Projekte; Projekte mit Forschungsdaten nur mit Referenz, ohne erklärende Seiten von externen Teams.
4. **Gemini für erklärende Seiten:** Gemini liest dabei Quellcode des Projekts, nicht nur die README. Empfehlung:
   **ja** für Projekte ohne `gesperrt`/`forschungsdaten`, sonst Claude selbst oder keine Seite.
5. **Zugang:** Empfehlung: nur du, über die vorhandene Zwei-Faktor-Anmeldung. Weitere Personen erst, wenn klar ist,
   dass sie den Code aller Projekte sehen dürfen.
6. **Neues privates Portal-Repository:** Empfehlung: **ja**. Allgemeine Werkzeuge kommen nach claude-tools,
   Projektliste und Konfiguration in das private Repository, Serverteile ins Server-Verwaltungs-Repository.
7. **Gutachten-Empfehlung und neue Pakete:** Abschnitt 1 übernehmen und die Pakete aus Abschnitt 8 stufenweise
   freigeben. Empfehlung: **ja**, Freigabe zunächst für DOK-0 (zensical, mkdocs, mkdocs-material, mkdocstrings,
   pagefind), den Rest beim jeweiligen Paket.
