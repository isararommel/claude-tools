# Rückmeldungen bis 27.12.2026

Übertragen aus dem privaten Rückmelde-Repository, neutral gefasst. Einplanung in RE, wenn nichts anderes dasteht. Vorschläge
sind die der Projekte und noch nicht geprüft.

**Hooks zu streng**
- N02 sperrt Korrekturen an einer Testdatei, die im selben Auftrag neu angelegt wurde (#321, #327, wie #245). In #325 zusätzlich
  die Frage, ob das für Teams erlaubt sein soll.
- N01 sperrt `git rm -r` auf sauber eingecheckte Ordner; N02 verlangt beim Löschen ganzer Testordner je Assert eine Ausnahme (#320).
- N08 meldet Review-Notizen, deren Branch auf eine Version endet (#326), und Bilddateinamen mit `_v2` (#343).
- S06 löst relative Schreibziele nach `cd` in eine Kopie nicht auf, Mutationsproben laufen nicht (#347).
- N06 sperrt reine Lesebefehle auf `lesbar_extern`, vor allem mit Variablen; die Meldung nennt die auslösende Stelle nicht (#351).

**Worktrees** (mit #302)
- `einrichten.sh` hält einen Worktree für „kein Git-Repository“ und überspringt `core.hooksPath` (#355; Messaufgabe B in KT).
- Pfade unter `.claude/worktrees/<name>/` gelten als Agenten-Einstellung: N10 sperrt `mv` der `.vorlage`-Dateien (#348).
- S06 sperrt `normen.py` in weiteren Arbeitsbäumen desselben Repositories nach dem Einspielen (#350).
- `multi-ki/einrichten.sh`: `.gitignore` um `!normen/qualitaet/vorlagen/*.vorlage` ergänzen (#346, wie #296).

**Zusammenarbeit mit Teams**
- Startbefehl für Vibe: Der Hook sperrt `$RUN` in der Prompt-Datei, der Auto-Modus-Prüfer den ausgeschriebenen Pfad und zum Teil
  `--trust` (#333, #335). Eine Aufrufform festlegen, die beide durchlassen; eine Freigaberegel entscheidet die Inhaberin.
- Nach einer Hook-Sperre startete `mistral-team` in anderer Schreibweise neu (#330). Pflichtsatz: anhalten und melden.
- Vibe schrieb Messcode in eine Produktivdatei, weil Mess-Skripte gesperrt waren (#325). Aufträge mit Messwerten nennen den Messweg.
- Zwei Läufe im selben Lauf-Ordner, `rm` trotz Verbot (#324). Vor einem Neustart belegen, dass der erste Lauf beendet ist.
- Modell `mistral-large-4-0` in Vibe nicht verfügbar (#322, #330; mit #250, #268, #313).

**Qualitätsvorlagen**
- Biome 2.6.10 meldet `linter.rules.recommended` aus der Vorlage als veraltet, Wegfall mit der nächsten Hauptversion (#358, am 28.12.
  nachgetragen; bisher nur ein Hinweis). Vor dem Versionssprung durch den Nachfolger aus der Biome-Doku ersetzen.

**Nachgetragen 31.12.**
- S06: Dieselbe Dateiänderung wird als Inline-Python gesperrt, als erst nach `$TMPDIR` geschriebenes Skript nicht (#360).
- Recherche-Läufe unbeaufsichtigt: agy endet mit Exit 0 ohne Ausgabe, weil eine Freigabe fehlt, ohne den Befehl zu nennen; Vibe
  lehnt Seitenabrufe ab (#361). Recherche-Vorlage der Team-Schnittstellen prüfen.
- **Hoch:** Startargumente der Agenten-Oberfläche an N07 anpassen und prüfen, ob die Hooks greifen (#363).

**Texte und Abläufe**
- S07: „Sub-Agenten rufen den Advisor nie auf“ fehlt in der Kurzfassung (bis 05.01.); die Modellregel für Teilsitzungen
  widerspricht sich zwischen Ablauf und S10 (#345).
- `NEUES-REPOSITORY.md`, Schritt 7: Das `rm`-Beispiel wird nicht gesperrt und taugt nicht als Hook-Probe (#342, wie #156).
- Normvorschläge aus der Sichtung eines freien Pakets (#319): Urteil „nicht geprüft“ als eigenes Ergebnis, null Tests sind nie
  grün; Gegenprüfung vor „fertig“; eigene Entscheidungen im Bericht bündeln; Beleg je Art der Änderung; Lesebremse für große
  Dateien; Quellenregel. Normänderung, braucht die Zustimmung der Inhaberin.
