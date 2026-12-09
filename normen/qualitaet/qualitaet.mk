# Qualitätstor (N12) – Einstiegspunkt für Menschen, CI und prek. Im Projekt-Makefile einbinden:
#   include normen/qualitaet/qualitaet.mk
# Hooks, Stop, Pre-Commit und Merge-Tor rufen normen.py direkt auf (eine Makefile-Änderung schwächt das Tor nicht ab).
# Sets aktivieren: normen/projekt.toml [qualitaet].sprachen; Werkzeuge prüfen: python3 normen/normen.py qualitaet werkzeuge

fix:
	python3 normen/normen.py qualitaet fix "$(FILE)"

check:
	python3 normen/normen.py qualitaet check

.PHONY: fix check
