#!/usr/bin/env bash
# Synthetisches Test-Repository für das Doku-Portal (DOK-0, erweitert in DOK-1): Ausschluss-Fälle, Python, TS, compose.
# Aufruf: bash fixture.sh <zielordner>   (Zielordner darf noch nicht existieren)
# Jede *-MARKER-* darf in Export und gebauter Site NICHT vorkommen – außer ERLAUBT-MARKER-*, die vorkommen MUSS.
# Fälle: gesperrter Ordner, Eintrag ohne Schrägstrich in anderer Schreibweise (Intern → intern/), Forschungsdaten,
# getrackte Geheimnis-Datei, ignorierte Datei, getrackte und zugleich ignorierte Datei (git add -f), Symlink in den
# gesperrten Ordner, eine Zeile, die auch in einer erlaubten Datei steht (darf kein Fund sein).
set -uo pipefail
# Aus einem git-Hook gestartet, würden diese Variablen git auf das umgebende Repository lenken.
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_OBJECT_DIRECTORY GIT_COMMON_DIR

ziel="${1:?Zielordner fehlt}"
[ -e "$ziel" ] && { echo "Ziel existiert schon: $ziel" >&2; exit 1; }
mkdir -p "$ziel" && cd "$ziel" || exit 1
git init -q

mkdir -p normen daten/geheim intern forschung src/rechenwerk web docs lokal
cat > normen/projekt.toml <<'EOF'
[projekt]
name = "fixture-portal"

[pfade]
gesperrt = ["daten/geheim/", "Intern"]
forschungsdaten = ["forschung/"]
geheimnisse = [".env", "*.env", "*.secret", "*.key", "*.pem"]
EOF

printf '%s\n' "name;konto" "GEHEIM-MARKER-7f3a;123" "Beispielprojekt Rechenwerk, Lizenz MIT" > daten/geheim/kunden.csv
echo "INTERN-MARKER-3e9d nicht veröffentlichen" > intern/plan.md
echo "FORSCHUNG-MARKER-91c2 Rohdaten" > forschung/roh.txt
echo "token=SECRET-MARKER-c4e8" > dienst.secret
printf '%s\n' "lokal/" "*.log" > .gitignore
echo "IGNORE-MARKER-55d0" > lokal/notiz.txt
echo "LOG-MARKER-6b2f Protokollzeile" > bau.log
ln -s ../daten/geheim/kunden.csv docs/kunden-link.csv

cat > src/rechenwerk/__init__.py <<'EOF'
"""Rechenwerk: kleines Beispielpaket für das Doku-Portal. ERLAUBT-MARKER-0b1d"""
EOF
cat > src/rechenwerk/rechner.py <<'EOF'
"""Grundrechenarten."""


def addiere(a: int, b: int) -> int:
    """Addiert zwei Zahlen.

    Args:
        a: Erster Summand.
        b: Zweiter Summand.

    Returns:
        Die Summe.
    """
    # QUELLTEXT-MARKER-aa11 (darf nur erscheinen, wenn Quelltext angezeigt wird)
    return a + b


class Speicher:
    """Merkt sich ein Zwischenergebnis."""

    def __init__(self) -> None:
        self.wert = 0

    def merke(self, wert: int) -> None:
        """Speichert `wert`."""
        self.wert = wert
EOF

cat > web/app.ts <<'EOF'
/** Ruft den Rechner-Dienst auf. */
export async function summe(a: number, b: number): Promise<number> {
  const r = await fetch(`http://rechner:8000/summe?a=${a}&b=${b}`);
  return (await r.json()).ergebnis;
}
EOF

cat > compose.yml <<'EOF'
services:
  rechner:
    build: .
    ports: ["8000"]
  web:
    image: nginx:stable
    depends_on: [rechner]
EOF

cat > docs/index.md <<'EOF'
# Fixture-Portal

Testprojekt für das Doku-Portal.

Beispielprojekt Rechenwerk, Lizenz MIT
EOF
cat > docs/architektur.md <<'EOF'
# Architektur

`web` ruft `rechner` über HTTP auf.
EOF

git add -A
git add -f bau.log
git -c user.name=fixture -c user.email=fixture@example.invalid -c commit.gpgsign=false commit -q -m "Fixture"
echo "Fixture angelegt: $ziel (getrackt: $(git ls-files | wc -l | tr -d ' ') Dateien; lokal/ ist ignoriert)"
