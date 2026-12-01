PY ?= .venv/bin/python

.PHONY: check test reproduce flash-campaign flash-verify bench bench-score

check:
	$(PY) scripts/check.py

test:
	$(PY) -m pytest -q tests

# Regenerate every results table offline from logged runs.
reproduce:
	$(PY) -m flash_demo.analysis

flash-campaign:
	$(PY) -m flash_demo.campaign

flash-verify:
	$(PY) -m flash_demo.verify

bench:
	$(PY) -m bench.harness
	$(PY) -m bench.score

bench-score:
	$(PY) -m bench.score
