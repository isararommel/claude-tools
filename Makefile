# v18: Hook-Aufrufe der Tests schreiben ins Test-Protokoll, nie ins echte (~/.config/claude-tools/)
export NORMEN_PROTOKOLL := $(or $(TMPDIR),/tmp)/normen-test-protokoll/protokoll.jsonl

test:
	python3 tests/test_normen.py
	python3 tests/test_v4.py
	python3 tests/test_code_mode.py
	python3 tests/test_selbsttest.py
	python3 tests/test_guardrails.py
	python3 tests/test_hook_luecken.py
	python3 tests/test_werkzeuge.py
	python3 tests/test_v15b.py
	python3 tests/test_v15b2.py
	python3 tests/test_review_tor.py
	python3 tests/test_protokoll.py
	python3 tests/test_ersetzung.py
	python3 tests/test_hook_frist.py
	python3 tests/test_qs.py
	python3 tests/test_einrichten_hier.py
	python3 tests/test_qs_beauftragen.py
	python3 tests/test_umstieg.py
	python3 tests/test_selbst_mergen.py
	python3 tests/test_einspielen.py
	python3 tests/test_buero_ansicht.py
	python3 tests/test_qualitaet.py
	python3 tests/test_doku_portal.py
	python3 tests/test_doku_sammeln.py
	python3 tests/test_leitung.py
	python3 tests/test_leitung_freigabe.py
	python3 tests/test_prototyp.py

.PHONY: test

# Qualitätstor (N12): make fix FILE=…, make check
include normen/qualitaet/qualitaet.mk
