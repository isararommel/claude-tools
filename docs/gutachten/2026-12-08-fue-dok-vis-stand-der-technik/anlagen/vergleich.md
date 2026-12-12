# Anlage: Optionen-Vergleich (Abruf aller Seiten am 2026-12-08)

Legende Beleg: „A“ = Seite abgerufen (WebFetch), „S“ = nur Suchtreffer. Jahreszahlen, die die Seite nicht nannte, sind als „(Jahr nicht genannt)“ vermerkt. „Lizenz offen“ = auf der abgerufenen Seite nicht ablesbar; vor Einsatz an LICENSE-Datei prüfen.

## A. Doku-Portal (Generator)

| Kandidat | Version / Datum | Lizenz | Pflege | Beleg |
|---|---|---|---|---|
| Material for MkDocs | Wartungsmodus, nur kritische Fehler bis 2027-05-05; 9.7.5 (2026-03-10) begrenzt MkDocs auf <2.0 | offen | endet 2027-05 | https://squidfunk.github.io/mkdocs-material/blog/2025/11/05/zensical/ (Artikel 2025-11-05, Update 2026-10), https://squidfunk.github.io/mkdocs-material/blog/2026/02/18/mkdocs-2.0 (2026-02-18, aktualisiert 2026-10-02), A |
| Zensical | 0.1.5 (02. Dez, Jahr nicht genannt; 0.1.0 soll laut Ankündigung am 2026-11-05 stabile Linie starten) | MIT (laut Ankündigung); auf Release-Seite nicht genannt | aktiv, jung; nur Teilmenge der MkDocs-Plugins | https://github.com/zensical/zensical/releases, A |
| MkDocs (Kern) | stabil 1.6.1 (2024-08-30); 2.0.dev6 (2026-09-15) | BSD-2 | 1.x-Repo seit 2026-10-02 für externe Issues/PRs geschlossen; 2.0 ohne Plugin-System, TOML statt YAML | https://pypi.org/project/mkdocs/, A; Blog s. o. |
| Starlight (Astro) | @astrojs/starlight 0.43.2 (26. Nov, Jahr nicht genannt), also vor 1.0 | offen | aktiv | https://github.com/withastro/starlight/releases, A |
| Docusaurus | 3.10.2 (2026-07-10) | MIT (Code), CC-BY-4.0 (Doku) | aktiv | https://github.com/facebook/docusaurus/releases, https://github.com/facebook/docusaurus, A |
| VitePress | nur 2.0.0-alpha.21 (25. Okt) auf Release-Seite als „Latest“ gesehen; stabile Version nicht ermittelt | offen | aktiv | https://github.com/vuejs/vitepress/releases, A |
| Sphinx | 9.2.0 (2026-10-21) | BSD-2-Clause | aktiv | https://pypi.org/project/Sphinx/, A |
| Antora | nicht ermittelt (GitLab-Seite 404) | nicht ermittelt | nicht ermittelt | Versuch gescheitert |
| Backstage TechDocs | Teil von Backstage; Generierung per @techdocs/cli oder Docker-Image; Betrieb eines Backstage nötig, Standalone-Statik auf der Seite nicht belegt | Apache-2.0 vermutet, nicht belegt | – | https://backstage.io/docs/features/techdocs/, A |

## A2. Mehrere Repositories

| Ansatz | Stand | Beleg |
|---|---|---|
| mkdocs-monorepo-plugin (Backstage) | Apache-2.0; MkDocs>=1.0.4, Python 3.9–3.12; Releasedatum auf Seite nicht ablesbar; bindet mehrere docs/-Ordner und Submodule ein | https://github.com/backstage/mkdocs-monorepo-plugin, A |
| mkdocs-multirepo-plugin | MIT; Badge „Project Status: Inactive“, nur noch Pflege „as time allows“; Import per git, Teile alpha/beta | https://github.com/jdoiro3/mkdocs-multirepo-plugin, A |
| Eigenes Zusammenkopieren (git archive je Repo nach build/<repo>/docs, generierte nav) | keine Abhängigkeit; Aufwand und Verantwortung beim Betreiber | Eigenbewertung |

## A3. Referenz aus dem Code

| Sprache | Werkzeug | Version / Datum | Lizenz | Beleg |
|---|---|---|---|---|
| Python | mkdocstrings-python | 2.0.11 (2026-11-12) | ISC | https://pypi.org/project/mkdocstrings-python/, A |
| Python | mkdocstrings (Kern) | 1.0.8 (2026-10-19), Zensical-Unterstützung in 1.0.0/1.0.1/1.0.3 vermerkt | offen | https://github.com/mkdocstrings/mkdocstrings/releases, A |
| Python | pdoc | 16.0.0 (2025-10-27) | MIT-0 | https://pypi.org/project/pdoc/, A |
| TypeScript | TypeDoc | 0.28.20 (05. Juli, Jahr nicht genannt); TS 6.0 seit 0.28.18 | offen | https://github.com/TypeStrong/typedoc/releases, A |
| TypeScript | typedoc-plugin-markdown | Version nicht ermittelt; Themes für Docusaurus und VitePress | MIT | https://github.com/typedoc2md/typedoc-plugin-markdown, A |
| Swift | swift-docc-plugin | Release-Seite leer; setzt Swift 5.6+ voraus; Flags --transform-for-static-hosting und --hosting-base-path dokumentiert | Apache-2.0 | https://github.com/swiftlang/swift-docc-plugin, A |
| Shell | shdoc | keine Releases sichtbar; Aktivität nicht ablesbar | MIT | https://github.com/reconquest/shdoc, A |
| SQL | tbls | 1.97.0 (19. Nov 2026); PostgreSQL; Markdown, JSON, xlsx | offen | https://github.com/k1LoW/tbls/releases, A |
| SQL | SchemaSpy | 6.2.4 (aus Beispiel, Datum offen); statisches HTML; PostgreSQL 11+ | LGPL-3.0 und GPL-3.0 | https://github.com/schemaspy/schemaspy, A |
| OpenAPI | Redoc | 3.3.0 (02. Dez, Jahr nicht genannt); ESM-Bundle, UMD entfernt | offen | https://github.com/Redocly/redoc/releases, A |
| OpenAPI | Scalar | keine Releases sichtbar; Beispiel lädt Bibliothek per CDN | MIT | https://github.com/scalar/scalar, A |

## A4. LLM-Dokumentgeneratoren

| Werkzeug | Befund | Beleg |
|---|---|---|
| deepwiki-open | MIT; Docker/Kubernetes, API-Schlüssel externer Anbieter, Ollama-Dockerfile vorhanden; Datenschutz auf Seite nicht beschrieben; 215 offene Issues | https://github.com/AsyncFuncAI/deepwiki-open, A |
| RepoAgent | Apache-2.0; nur Python; Standard OpenAI gpt-3.5-turbo; lokale Modelle nur „Future Work“ | https://github.com/OpenBMB/RepoAgent, A |
| CodeWiki | URL https://github.com/microsoft/CodeWiki lieferte 404, Projekt nicht bewertet | Versuch gescheitert |
| Wiki-Server | Outline BSL 1.1; Docmost Kern AGPL-3.0 plus Enterprise-Lizenz für Teile; Wiki.js AGPL-3.0; BookStack v26.12 (08. Dez 2026), PHP >= 8.3 | https://github.com/outline/outline, https://github.com/docmost/docmost, https://github.com/requarks/wiki, https://github.com/BookStackApp/BookStack/releases, A |

## B. Visualisierung

| Werkzeug | Befund | Beleg |
|---|---|---|
| Structurizr (DSL) | Apache-2.0; Export-Formate plantuml, c4plantuml, mermaid, json, static (statische HTML-Seite), png/svg; nicht alles aus Local/Server exportierbar | https://github.com/structurizr/structurizr, https://docs.structurizr.com/export, A |
| CodeCharta | BSD-3-Clause; Analysis 2.4.0, Visualization 2.11.0; Import u. a. SonarQube, Tokei; Shell braucht Node >= 22.19 und Java >= 22; Metriken (Größe, Komplexität), keine Aufrufgraphen | https://github.com/MaibornWolff/codecharta, A |
| Emerge | MIT; Swift mit Entitäten, Python und TS nur Dateiebene (Tabelle der Seite uneinheitlich); D3-HTML-Export; Releases leer | https://github.com/glato/emerge, A |
| dependency-cruiser | MIT; dot, html, mermaid, json, csv; TS und TSX | https://github.com/sverweij/dependency-cruiser, A |
| madge | MIT; dot, svg (via Graphviz), json, Zirkularitäten | https://github.com/pahen/madge, A |
| docker-compose-viz | MIT; dot, image; Releases leer, Aktivität nicht ablesbar | https://github.com/pmsipilot/docker-compose-viz, A |
| GitDiagram | MIT; LLM-generiert, Selbstbetrieb braucht Cloudflare R2, Upstash Redis und LLM-Schlüssel | https://github.com/ahmedkhaleel2004/gitdiagram, A |
| CodeSee | von GitKraken übernommen (Pressemitteilung 2024-05-14), als eigenständiges Produkt nicht mehr relevant | https://gitkraken.com/press/gitkraken-acquires-codesee-launches-devex-platform, S |
| Stack Graphs | archiviert am 2025-09-09; Apache-2.0 oder MIT | https://github.com/github/stack-graphs, A |
| SCIP | Apache-2.0; Indexer scip-python, scip-typescript, kein Swift in der Liste | https://github.com/sourcegraph/scip, A |
| Joern | Apache-2.0; Seite nennt C/C++/Java/Binary/JS/Python/Kotlin, kein Swift, kein TS | https://github.com/joernio/joern, A |
| tree-sitter | 0.27.2 (07. Nov 2026); Lizenz offen | https://github.com/tree-sitter/tree-sitter/releases, A |
| Sourcetrail-Forks | Repo-URL 404, nicht bewertet | Versuch gescheitert |
| Mermaid | 12.4.1 (01. Dez, Jahr nicht genannt); bündelt elkjs (EPL-2.0 OR GPL-3.0-or-later) | https://github.com/mermaid-js/mermaid/releases, A |
| D2 | 0.10.1 (30. Nov, Jahr nicht genannt); ELK-Layout nativ in Go; SVG-Ausgabe; Lizenz offen | https://github.com/terrastruct/d2/releases, A |

## B2. Browser-Bibliotheken

| Bibliothek | Version | Lizenz | Hinweis | Beleg |
|---|---|---|---|---|
| Cytoscape.js | 3.35.0 (10. Nov, Jahr nicht genannt) | offen | Compound-Knoten laut Eigenwissen vorhanden, nicht belegt | https://github.com/cytoscape/cytoscape.js/releases, A |
| Sigma.js | 4.0.6 (10. Nov, Jahr nicht genannt) | MIT | WebGL; nur Rendering, Layout über graphology | https://github.com/jacomyal/sigma.js, A |
| elkjs | Version offen | offen (LICENSE.md, Typ nicht genannt) | reiner Layout-Kern, Web Worker empfohlen | https://github.com/kieler/elkjs, A |
| React Flow (@xyflow/react) | 13.0.3 (23. Nov, Jahr nicht genannt) | offen | keine Benchmarks auf der Seite | https://github.com/xyflow/xyflow/releases, A |
| vis-network, D3-force | nicht abgerufen | – | – | – |
