# Review: Branch `paket-vl-vorlage` (Normen v24 „Eine Quelle `vorlage/`“) – 2026-12-08

## Gegenstand
`git diff -M origin/main...paket-vl-vorlage` (49 Dateien): `agenten-normen/projekt/`, `multi-ki/projekt/` und
`multi-ki/multi-ki-ablauf.md` → `vorlage/` (Projektbaum), `multi-ki/benutzer/agents/` → `vorlage-benutzer/agents/`,
Symlink `agenten-normen/projekt → ../vorlage` für Projekte ≤ v23, eine gemeinsame `vorlage/.claude/settings.json`
(`agenten-normen/einrichten.sh` ohne `permissions.allow`, `multi-ki/einrichten.sh` nur `allow`/`deny`), Pfade in beiden
`einrichten.sh`, `normen.py` (`_quell_version`, `RUECKMELDE_VORLAGE`), `normen/projekt.toml` (`[review]`, `[pruefen]`),
Tests (Pfade), Doku, eingespielte Kopien. Entscheidung der Inhaberin 24.11. (Variante a).
**Umnummerierung:** Ursprünglich v23; v23 wurde am 07.12. an TS (S12, PR #55) vergeben und angekündigt. Am 08.12.
`origin/main` eingemergt (Commit 9d532a3), VL als **v24**.

## Prüfer und Ablauf

| Prüfer | Gegenstand | Ergebnis |
|---|---|---|
| Advisor (S07) | Merge-Konflikte, Umnummerierung | VL → v24; erzeugte Dateien neu einspielen statt mischen; Symlink, Altpfade, TS-Inhalt in `vorlage/`, Byte-Grenzen, Umstieg v22 **und** v23 prüfen |
| Sonnet-Sub-Agent (nur lesen) | Skripte, `normen.py`, Tests, Doku, Öffentlichkeit | keine hohen Befunde; 1 mittel (organisatorisch), mehrere niedrig |
| Claude | Diff, Umstieg, Einrichtungsreihenfolge, Größen | siehe unten |

**Abweichung vom PLAN** (dort vorgesehen: mistral-team, gemini-analyst, `/code-review`): Externe Teams nicht eingesetzt.
Anders als TS ändert VL Dateien aus `[review].kritisch` (Vorlage-Pfade) und zwei Python-Blöcke in den
`einrichten.sh`; deren Verhalten ist stattdessen durch Läufe in Temp-Projekten belegt (Messungen unten). Ob das genügt,
entscheidet die Inhaberin mit der Merge-Freigabe.

## Befunde

| Befund | Einstufung | Erledigung |
|---|---|---|
| Merge-Konflikt: VL und TS beide v23 | bestätigt | VL → v24 (Quelle, CHANGELOG, Versionsliterale in `test_v4`/`test_umstieg`), neu eingespielt |
| CLAUDE.md samt `kurz.md` nach dem Merge 8031 Byte (S11) | bestätigt | Projektbeschreibung gekürzt: 7996 Byte |
| Kopfkommentar `vorlage/normen/normen.toml` nannte alten Quellpfad | bestätigt | berichtigt, eingespielt |
| Ausweichpfad `multi-ki/multi-ki-ablauf.md` in der globalen `~/.claude/CLAUDE.md` zeigt nach dem Merge ins Leere | bestätigt (mittel, außerhalb des Repositorys) | Freigabe der Inhaberin nötig (Ersatz: `vorlage/docs/multi-ki-ablauf.md`); greift nur, wenn ein Projekt keine `docs/multi-ki-ablauf.md` hat |
| Teständerungen | geprüft | nur Pfad- und Versionsliterale, keine Grenze gelockert, kein Check entfernt; `test_einrichten_hier` kopiert zusätzlich `vorlage*` in die Testquelle |
| `permissions`-Reihenfolge `deny` vor `allow`; multi-ki allein setzt kein `enableAllProjectMcpServers` | plausibel (niedrig) | belassen: kein Verhaltensunterschied, wie vor v24 |
| Symlink nur indirekt getestet (`test_umstieg`) | plausibel (niedrig) | belassen; zusätzlich Umstieg v22/v23 gemessen (unten) |
| KONZEPT nennt den Symlink nicht; Handkopie-Anleitung nennt `multi-ki-ablauf.md` nicht einzeln | plausibel (niedrig) | belassen: CHANGELOG/PLAN nennen den Symlink (Übergang), `vorlage/` wird ganz kopiert |
| Öffentlichkeit (Namen, Server, Pfade) | verworfen | nichts gefunden |

## Messungen
- `make test`: alle Testdateien 0 Fehler (u. a. `test_umstieg` 14 ok).
- `python3 normen/normen.py pruefen --diff origin/main`: 0 Fehler; Hinweise N02 (Pfad-/Versionsliterale) und Umfang.
- Umstieg: Temp-Projekte auf v22 (Stand KS) und v23 (Stand TS) → `aktualisieren --quelle <VL>`: „v22 → v24“ bzw.
  „v23 → v24“, danach `pruefen` 0 Fehler.
- Einrichtungsreihenfolge: multi-ki → normen und normen → multi-ki ergeben gleiche `permissions` und Hooks.
- Vorhandene eigene `settings.json` (eigene `allow`, `model`, Stop-Hook), nur `multi-ki/einrichten.sh`: Ergebnis aus
  main (v23) und VL identisch – VL übernimmt dort nur `permissions`.
- `git ls-files -s agenten-normen/projekt`: Modus 120000 (Symlink); keine Dateien mehr unter den alten Pfaden.

## Grenzen
- Symlink auf anderen Plattformen als macOS/Linux nicht geprüft.
- Nach dem Merge muss der Hauptordner (Quelle der Projekte) auf `main` stehen, sonst liefern Projekte weiter v23.

Mergereif: ja
