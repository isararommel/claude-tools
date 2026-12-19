# Sicherheitsprüfung vor dem Live-Gang (S14)

Ablauf, Prüfliste und Bericht. Der Bericht liegt unter `docs/reviews/<JJJJ-MM-TT>-<branch>-sicherheit.md` (Zeichen
außer `[A-Za-z0-9._-]` im Branch → `-`), im PR nur ein Verweis. In öffentlichen Repositories ohne private Bezüge
(Namen, Server, private Pfade).

**Wann:** in Projekten mit Nutzer:innen oder öffentlichem Zugang vor dem ersten Live-Gang und vor jedem Merge, der
Anmeldung, Rechte, Zahlungen, Preise, Freischaltungen oder Kontingente ändert.

| Prüfer A (Claude) | Prüfer B (zweites Modell) | Bei sensiblen Daten (statt B) |
|---|---|---|
| Änderung: `/security-review` (prüft nur die offenen Änderungen des Branches) oder `gutachter-architektur`; ganze Anwendung: `gutachter-architektur` oder Sub-Agent mit der Prüfliste | `mistral-team` (`--agent ask --model mistral-large-4-0-3`) oder `gemini-analyst` (Nur-Lesen) | zweiter Claude-Prüfer mit eigenem Kontext: der jeweils andere aus Spalte A oder ein Sub-Agent mit der Prüfliste |

1. **Gegenstand festlegen:** Bei einer Änderung der Diff wie im Review (`normen.py review`, Lauf-Ordner, Filter). Beim
   ersten Live-Gang die ganze Anwendung: Claude-Prüfer lesen den Code im Projekt; für externe Teams Dateien nach Thema
   (Anmeldung, API-Routen, Zahlung/Kontingente, Uploads) per `git show <commit>:<pfad>` in den Lauf-Ordner legen –
   `review --basis` braucht einen Commit und lässt den Inhalt des Wurzelcommits aus (am Quelltext gelesen, nicht
   gemessen). Gesperrte Pfade und Geheimnisse gehen nie in den Lauf-Ordner.
2. **Runde 1, unabhängig:** Beide Prüfer bekommen denselben Gegenstand und Teil A, aber nichts von der anderen Seite.
   Externe Teams wie im Review (`docs/multi-ki-ablauf.md`, Abschnitt „Review“: Pflichtsätze, Lese-Modus, `--add-dir` nur
   der Lauf-Ordner).
3. **Gegenrunde:** Jede Seite bekommt die Befundliste der anderen mit Teil B. Mistral und Gemini über `--resume` bzw.
   einen neuen Lauf mit der Befundliste als Datei im Lauf-Ordner.
4. **Prüfen und beheben (Claude):** Jeden Befund selbst nachstellen oder am Code belegen, bestätigte mit Test beheben,
   verworfene mit Grund festhalten.
5. **Runde 2:** Genau eine zweite Runde beider Prüfer auf dem korrigierten Stand (Teil A plus Liste der Korrekturen).
   Neue Befunde der Schwere „hoch“ werden behoben; alles Übrige steht unter Restrisiken.
6. **Bericht:** nach Teil C, mit Restrisiken und dem Satz „Eine saubere Prüfung ist kein Beweis.“ Im PR oder in
   PLAN.md ein Verweis.

**Datenschutz geht vor:** Hat das Projekt `[pfade].gesperrt` oder `[pfade].forschungsdaten` eingetragen (Projekte mit
sensiblen Daten, etwa Kinderdaten), geht für diese Prüfung nichts an externe Teams – auch keine Code-Ausschnitte; es
prüfen zwei Claude-Prüfer (Spalte 3). Zwei Claude-Prüfer sind schwächere Unabhängigkeit (gleiches Modell, ähnliche
blinde Flecken); der Bericht nennt das als Restrisiko. **Kosten:** nur vorhandene Kontingente, keine neuen Abos,
Dienste oder Pakete (N05).

## Teil A: Prüfliste (wörtlich in jeden Prüfauftrag)

Prüfe den Gegenstand auf die folgenden Lücken, die in KI-geschriebenem Code häufig sind. Nenne je Befund Datei und Stelle,
ein konkretes Angriffsszenario (Eingabe oder Anfrage → was passiert) und eine Schwere (hoch / mittel / niedrig). Nenne auch,
welche Punkte du nicht prüfen konntest.

1. **Durchsetzung auf dem Server:** Was Nutzer:innen nicht ändern dürfen, setzt der Server selbst durch – Limits,
   Kontingente, Rollen, Preise, Freischaltungen, Testzeiträume. Werte aus Anfrage, Formular, Cookie, lokalem Speicher oder
   Client-Code gelten nie als Beleg. Eigene Limits über eine API-Anfrage, ein verstecktes Feld oder die Datenbank-Regeln
   des Clients ändern zu können, ist ein Befund.
2. **Selbst Admin werden (Mass Assignment):** Felder wie `role`, `is_admin`, `credits`, `limit`, `plan` nimmt der Server
   nie aus der Anfrage an – weder bei der Registrierung noch beim Ändern des Profils; nur ausdrücklich erlaubte Felder
   werden übernommen.
3. **Fremde Datensätze (IDOR/BOLA):** ID in der URL oder im Body ändern – jede Route, die einen Datensatz über eine ID
   liest, ändert oder löscht, prüft auf dem Server, dass er der angemeldeten Person gehört oder sie ihn sehen darf.
   Fortlaufende oder geratene IDs, Listen ohne Filter auf die eigene Person.
4. **Anmeldung und Rechte je Route (N09):** Jede API-Route und Server-Aktion prüft, ob jemand angemeldet ist und das darf.
   `/admin` eintippen: Admin- und Debug-Routen prüfen Anmeldung und Rolle auf dem Server – Verstecken reicht nicht.
   OAuth: `state`, Redirect-URI fest eingetragen, Token nur serverseitig.
5. **Datenbank-Richtlinien (Supabase/Postgres, Firebase):** Row-Level-Security ist an jeder Tabelle aktiv (bzw.
   Sicherheitsregeln an jeder Sammlung); der öffentliche Schlüssel (`anon`) darf nur, was die Richtlinien erlauben.
   Eine Tabelle ohne Richtlinie ist ein Befund.
6. **Geheimnisse:** Geheime Schlüssel stehen nie im Frontend-Bundle, in Netzwerkanfragen des Browsers, im Repository
   oder in Logs; Aufrufe an Dritte (KI-Anbieter, Zahlung) laufen über den eigenen Server; Schlüssel mit vollen Rechten
   (Service-Role, Admin-API) nur auf dem Server. `.env` steht in `.gitignore`. Ein Schlüssel, der einmal offen lag
   (Commit, Bundle, Log), wird erneuert – Löschen aus dem Repository reicht nicht. Ein Geheimnis-Scanner (z. B.
   gitleaks) im Qualitätstor nur nach Freigabe des Pakets (N05).
7. **KI-Funktionen (Prompt-Injection):** Der Systemprompt ist keine Sicherheitsgrenze. Rechte, Limits und Datenzugriff
   setzt der Server durch, nicht das Modell; das Modell bekommt nur Daten und Werkzeuge, die die Person ohnehin nutzen
   darf; Ausgaben des Modells werden wie Nutzereingaben behandelt.
8. **Eingaben (N09):** Gespeichertes XSS (Skript im Benutzernamen, Profiltext, Dateinamen): jede Ausgabe wird maskiert,
   kein ungefiltertes `innerHTML`/`dangerouslySetInnerHTML`; die CSP verbietet Inline-Skripte. CSRF-Schutz bei ändernden
   Anfragen; Befehls-Injection.
9. **SQL-Injection:** SQL entsteht nie aus Eingaben per f-String, `+`, `%` oder `.format()` – nur Platzhalter,
   parametrisierte Abfragen oder ORM. Muss ein Bezeichner dynamisch sein (Spalte, Sortierung, Tabelle), kommt er aus einer
   festen Erlaubnisliste. Der Datenbanknutzer der App hat nur die nötigen Rechte (kein `DROP`, kein Superuser,
   Migrationen mit eigenem Nutzer). Es gibt eine Sicherung mit **getesteter** Wiederherstellung, damit ein `DELETE`/`DROP`
   nicht endgültig ist. Maschinell: ruff-Regel `S608` (Bandit-Regel in ruff, kein neues Paket), wo das Python-Set sie
   aktiviert hat; sonst per Suche nach `execute(f"`, `execute("…" +`, `% (`.
10. **Weiterleitungen:** keine offenen Weiterleitungen über Parameter wie `next`, `redirect`, `returnTo` auf fremde Ziele.
11. **Hochladen von Dateien** (z. B. `profilbild.jpg.php`): Typ am Inhalt geprüft, nicht an der Endung; Größe begrenzt;
    Dateinamen vergibt der Server; Ablage außerhalb des ausführbaren Bereichs, hochgeladene Dateien werden nie
    ausgeführt und kommen nur mit festem `Content-Type` und `X-Content-Type-Options: nosniff` zurück; Zugriff nur für
    Berechtigte.
12. **Ratenlimit und Sperre:** Anmeldung, Registrierung, Einmal-Codes und Passwort-Zurücksetzen sind begrenzt und
    sperren nach Fehlversuchen; Codes sind lang genug und laufen ab. Teure oder bezahlte Aufrufe (z. B. KI-Anfragen)
    sind ebenfalls begrenzt.
13. **Fehlermeldungen:** keine Stacktraces, SQL-Fehler, internen Pfade oder Hinweise, ob ein Konto existiert.
14. **Tracking und Fremdinhalte vor der Einwilligung:** Läuft als eigene Prüfung; hier nur vermerken, ob sie gemacht ist.

Typische Fehler aus KI-Baukästen sind die Punkte 2, 5 und 6 – sie zuerst prüfen.

**Weitere Fehlerklassen** (Auswahl nach den Fehlerklassen von Claude-BugHunter, github.com/elementalsouls/Claude-BugHunter,
Inhalte CC BY 4.0, Code MIT; eigene Formulierung). Je Punkt: *Erkennen* = woran man die Lücke im Code sieht, *Prüfen* =
wie man sie am eigenen System nachstellt.

15. **SSRF:** Der Server ruft eine URL ab, die aus der Anfrage stammt (Bild-Import, Webhook, Link-Vorschau, KI-Werkzeug
    „Seite lesen“). *Erkennen:* `fetch`/`requests.get` mit Eingabe-URL. *Prüfen:* `http://127.0.0.1`, `http://169.254.169.254`,
    interne Hostnamen und Weiterleitungen dorthin werden abgelehnt; nur erlaubte Schemata und Ziele.
16. **Wettlaufsituationen:** Guthaben, Gutscheine, Kontingente, Einladungen lassen sich durch gleichzeitige Anfragen
    mehrfach einlösen. *Erkennen:* Lesen–Prüfen–Schreiben ohne Transaktion oder Sperre. *Prüfen:* 20 parallele Anfragen
    auf dieselbe Einlösung; der Zähler darf nur einmal sinken (atomares Update, eindeutiger Schlüssel).
17. **Geschäftslogik:** negative Mengen oder Preise, übersprungene Schritte (Bezahlen, Bestätigen), Rabatt mehrfach.
    *Erkennen:* Werte und Reihenfolge nur im Client geprüft. *Prüfen:* Schritt-URLs direkt aufrufen, Grenzwerte (0, −1,
    sehr groß) senden.
18. **Sitzung und Tokens:** Sitzung wird bei Abmeldung und Passwortwechsel ungültig, neue Sitzungs-ID nach Anmeldung,
    Cookies `HttpOnly`, `Secure`, `SameSite`. JWT: Signatur immer geprüft, kein `alg: none`, starkes Geheimnis, Ablaufzeit.
    *Erkennen:* eigene JWT-Prüfung, Token im `localStorage`. *Prüfen:* altes Token nach Abmeldung weiter verwenden.
19. **Passwort zurücksetzen und MFA:** Link-Token einmalig, kurz gültig, nicht in Logs oder Referer; der Reset-Link
    entsteht nicht aus dem `Host`-Header; MFA lässt sich nicht durch Überspringen des Schritts oder Raten umgehen.
    *Prüfen:* Reset mit geändertem `Host`-Header anfordern, Token zweimal benutzen, MFA-Seite direkt überspringen.
20. **CORS:** keine Spiegelung beliebiger `Origin`-Werte mit `Access-Control-Allow-Credentials: true`, kein `null`.
    *Prüfen:* Anfrage mit `Origin: https://angreifer.example` – die Antwort darf sie nicht erlauben.
21. **Cache und Host-Header:** private Antworten mit `Cache-Control: private, no-store`; keine Seiten mit Nutzerdaten
    hinter einem geteilten Cache unter erratbaren Pfaden (`/konto/x.css`). *Prüfen:* angemeldete Seite mit angehängtem
    `.css` abmelden und erneut abrufen.
22. **Clickjacking:** `Content-Security-Policy: frame-ancestors` (oder `X-Frame-Options`) auf Seiten mit Aktionen.
23. **Serverseitige Injektion außer SQL:** Template-Injection (Eingabe als Vorlage gerendert), XXE (XML mit externen
    Entitäten), unsichere Deserialisierung (`pickle`, `yaml.load`, Java-Serialisierung), Pfad-Traversal (`../` in
    Dateinamen und Download-Parametern), NoSQL-Operatoren (`{"$ne": null}`) in Anfragen. *Erkennen:* Eingabe erreicht
    Template-Engine, XML-Parser, Deserialisierer, Dateipfad oder Abfrageobjekt ungeprüft.
24. **Quelltext und Konfiguration offen:** `/.git/`, Source-Maps, Backup-Dateien, Debug- und Statusseiten, ausführliche
    API-Dokumentation in Produktion. *Prüfen:* diese Pfade auf der Testinstanz abrufen.
25. **Weitere Schnittstellen:** GraphQL (Introspection in Produktion, Tiefe und Batching begrenzt, Rechte je Feld),
    WebSockets (Anmeldung und Rechte je Nachricht, `Origin` geprüft), alte API-Versionen und vergessene Routen mit
    schwächeren Prüfungen.
26. **Vertiefung nach den OWASP Cheat Sheets** (cheatsheetseries.owasp.org, CC BY-SA 4.0): Je nach Projekt die passenden
    Blätter als zusätzliche Prüfliste heranziehen, typisch Authentication, Session Management, Authorization, Input
    Validation, Cross-Site Request Forgery Prevention, Docker Security, Secrets Management, Logging, File Upload und REST
    Security. Jedes herangezogene Blatt mit Abrufdatum im Bericht nennen. Prüfer ohne Webzugriff (Teams im Lese-Modus)
    nennen den Punkt unter „nicht geprüft“; die Hauptsitzung deckt ihn dann mit einem Prüfer mit Webzugriff ab.
27. **Lieferkette:** Abhängigkeiten mit bekannten Schwachstellen (Lockfiles gegen eine Schwachstellen-Datenbank) und
    GitHub-Actions-Workflows (zu weite `permissions`, Ausdrücke wie `${{ github.event… }}` direkt in `run:`, Actions ohne
    feste Commit-Kennung). *Prüfen:* von Hand oder maschinell – OSV-Scanner (google/osv-scanner, Apache-2.0; sendet nur
    Paketnamen und Versionen) bei Änderungen an Manifest oder Lockfile, zizmor (zizmorcore/zizmor, MIT, lokal) in
    Projekten mit `.github/workflows/`. Beide sind neue Pakete: nur nach Freigabe (N05), feste Version mit Prüfsumme,
    denn auch Scanner gehören zur Lieferkette.

**Nur eigene Systeme:** Angriffe und Proben laufen nur gegen eigene Systeme und Testinstanzen des Projekts – keine
Bug-Bounty-Jagd und keine Proben auf fremden Seiten oder Diensten. Werkzeuge und Skills aus Sammlungen wie Claude-BugHunter
werden nicht installiert (N05); übernommen sind nur die Fehlerklassen als Prüfpunkte.

## Teil B: Gegenrunde (Auftrag an jede Seite)

Du bekommst die Befunde der anderen Prüfung. Bewerte jeden: **bestätigt** (mit eigenem Beleg), **widerlegt** (mit Grund
und Stelle im Code) oder **unklar** (was fehlt). Nenne zusätzlich, was beide Prüfungen übersehen haben könnten.

## Teil C: Bericht

```markdown
# Sicherheitsprüfung: <Projekt-Teil oder Branch> (<Anlass: erster Live-Gang | Änderung an …>) – <JJJJ-MM-TT>

## Gegenstand
<Commit; ganze Anwendung oder Diff (`git diff <basis>...<commit>`); welche Teile; was nicht geprüft wurde>

## Prüfer
| Runde | Prüfer | Modell | Ergebnis |
|---|---|---|---|
| 1 | <Claude: `/security-review` oder `gutachter-architektur`> | <Modell> | <n> Befunde |
| 1 | <mistral-team / gemini-analyst / zweiter Claude-Prüfer> | <Modell> | <n> Befunde |
| Gegenrunde | beide | – | <bestätigt / widerlegt / unklar> |
| 2 | beide, auf <Commit nach den Korrekturen> | – | <n> neue Befunde |

Unabhängigkeit: <zwei Modelle | zwei getrennte Claude-Prüfer (Datenschutz) – schwächer, siehe Restrisiken>
OWASP Cheat Sheets (Punkt 26): <Blatt – abgerufen JJJJ-MM-TT, …>.

## Befunde
| Nr. | Ort | Befund | Angriffsszenario | Schwere | Quelle | Status |
|---|---|---|---|---|---|---|
| 1 | <datei `funktion`> | <was fehlt> | <Anfrage → Wirkung> | <hoch/mittel/niedrig> | <Prüfer> | <behoben (Commit, Test) / verworfen (Grund) / Restrisiko> |

## Restrisiken
<was bleibt, warum, wer es tragen muss; nicht geprüfte Punkte der Prüfliste>

Eine saubere Prüfung ist kein Beweis.

## Ergebnis
Live-Gang: <ja|nein> – <Begründung>
```
