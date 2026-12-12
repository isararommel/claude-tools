# F&E-Fragen: Code-Doku-Portal und Code-Visualizer

Rahmen: Eine Einzelperson betreibt rund 10–20 eigene Repositories (Python, TypeScript/TSX, Swift, Shell, HTML/JS,
PostgreSQL), teils Web-Dienste hinter nginx mit docker compose, OpenAPI-Schnittstellen und MCP-Servern. Gewünscht:
(A) eine Dokumentation des gesamten Codes als private Website, (B) ein Code-Visualizer für Struktur, Kommunikation und
Funktion der Produkte. Auslieferung bevorzugt **statisch** (nginx, ohne Container, ohne Datenbank, hinter vorhandener
Zwei-Faktor-Anmeldung). Gebaut wird lokal auf einem Mac, ein Einspielskript bringt das Ergebnis auf den Server. Neue
Abhängigkeiten nur nach Prüfung von Lizenz, Pflege und Version. Bitte jede Aussage mit URL, Quelldatum und Vermerk
„Seite abgerufen“ / „nur Suchtreffer“ belegen; aktuelle Versionen und Lizenzen an der Quelle (Release-Seite, Repository).

## A. Code-Doku-Portal

1. Stand der Technik für ein statisches Sammel-Portal über mehrere Repositories und Sprachen: MkDocs mit Material
   (inkl. Status/Wartungsmodus von Material for MkDocs und Nachfolger „Zensical“), Docusaurus, Starlight (Astro),
   Sphinx, VitePress, Antora, Backstage TechDocs. Welche Lösung passt für ein Sammel-Portal mit Projektnavigation und
   Volltextsuche ohne Server am besten? Aktuelle Version, Lizenz, Pflegezustand je Kandidat.
2. Mehrere Repositories in einer Site: Wie wird das üblicherweise gelöst (mkdocs-monorepo-plugin, multirepo-plugin,
   Starlight/Docusaurus multi-instance, eigenes Zusammenkopieren)? Vor- und Nachteile, Pflegezustand.
3. Referenz aus dem Code je Sprache und Einbindung in das gewählte Portal: Python (mkdocstrings/griffe, pdoc, Sphinx
   autodoc), TypeScript (TypeDoc + typedoc-plugin-markdown, API Extractor), Swift (DocC statischer Export,
   swift-docc-plugin; geht das ohne Xcode-Server und als statische Seiten unterhalb eines Unterpfads?), Shell
   (shdoc o. ä.), SQL-Schemata (SchemaSpy, tbls), OpenAPI (Redoc, Scalar, Swagger UI statisch). Lizenz und Version.
4. Erklärende Seiten (Architektur, Abläufe, Einstieg) mit Hilfe von Sprachmodellen erzeugen: Gibt es etablierte
   Werkzeuge (z. B. DeepWiki-artige Generatoren, Open-Source-Varianten wie „deepwiki-open“, „RepoAgent“, „CodeWiki“)?
   Qualität, Halluzinationsgefahr, Datenschutz (laufen sie lokal?), Lizenz. Empfehlung: Werkzeug oder eigener
   schlanker Ablauf (Modell schreibt Entwurf, Mensch prüft, Ergebnis als Markdown im Repository)?
5. Wiki mit Bearbeitung im Browser (Wiki.js, BookStack, Outline, Docmost) gegen statische Site: Wann lohnt sich
   ein Wiki, welche Betriebslast (Datenbank, Container, Updates, Angriffsfläche)?
6. Ausschlüsse: Wie stellt man im Build sicher, dass gesperrte Pfade und alles aus `.gitignore` nicht in die Site
   gelangen (z. B. nur `git ls-files` / `git archive` als Quelle)? Gibt es übliche Muster oder Fallstricke
   (Quellcode-Einbettung durch mkdocstrings „show_source“, Suchindex enthält Inhalte)?

## B. Code-Visualizer

7. Stand der Technik für Visualisierung ganzer Codebasen: Emerge, CodeCharta, Structurizr (Lite/DSL, C4-Modell),
   Sourcetrail (Fork-Stand), CodeSee-Nachfolger, GitDiagram, Madge/dependency-cruiser (TS), pydeps/import-linter/
   pyan (Python), Graphviz, Mermaid, D2, Gource. Welche Sichten decken sie ab (Struktur, Abhängigkeiten, Aufrufe,
   Dienst-Kommunikation, Metriken)? Statisch exportierbar? Version, Lizenz, Pflege.
8. Mehrsprachige Analyse in ein gemeinsames Graph-Format: tree-sitter, SCIP/LSIF (Sourcegraph-Indexer scip-python,
   scip-typescript), Stack Graphs, Joern/Code Property Graph, ctags. Was ist für Module/Imports/Aufrufe bei Python,
   TS und Swift realistisch genau, was nur grob? Gibt es ein bestehendes Austauschformat (z. B. jQAssistant, CodeCharta
   cc.json, Structurizr-JSON, GraphML), das man statt eines eigenen Graph-JSON nutzen sollte?
9. Kommunikations-Sicht über Dienste hinweg: Werkzeuge, die aus docker compose, nginx-Konfiguration, OpenAPI-Dateien,
   Kubernetes o. ä. Architekturdiagramme ableiten (z. B. docker-compose-viz, Structurizr aus Code, Backstage Catalog,
   C4-PlantUML, Ilograph). Wie verlässlich ist die Ableitung von HTTP-Aufrufen aus Quellcode (statisch)?
10. Funktions-Sicht (Features ↔ Code): Gibt es Verfahren oder Werkzeuge für Feature-Location / Traceability
    (z. B. Annotationen, Konventionen, LLM-gestützte Zuordnung)? Wie wird so eine Zuordnung gepflegt, damit sie
    nicht veraltet?
11. Interaktive Darstellung im Browser für Graphen mit ein paar tausend Knoten: Cytoscape.js, Sigma.js/graphology,
    vis-network, D3-force, ELK.js (Layout), React Flow. Leistung, Lizenz, Version, Eignung für hierarchisches Zoomen
    (C4: System → Container → Komponente → Code) als statische Seite ohne Server.
12. Gesamturteil: fertige Werkzeuge gegen Eigenbau für (A) und (B). Empfohlene Kombination mit Begründung, geschätztem
    Aufwand und Risiken. Was sollte man ausdrücklich NICHT selbst bauen?
