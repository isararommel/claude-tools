# Sicherheitsprüfung vor dem Live-Gang (S14)

Vorlage für Prüfauftrag und Bericht. Ablauf: `docs/multi-ki-ablauf.md`, Abschnitt „Sicherheitsprüfung“. Der Bericht liegt
unter `docs/reviews/<JJJJ-MM-TT>-<branch>-sicherheit.md` (Zeichen außer `[A-Za-z0-9._-]` im Branch → `-`), im PR nur ein
Verweis. In öffentlichen Repositories ohne private Bezüge (Namen, Server, private Pfade).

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
