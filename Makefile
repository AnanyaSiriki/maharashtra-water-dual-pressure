# Maharashtra water-demand pipeline. `make all` runs every stage in order; any failed review stops it.
PY ?= python3

.PHONY: all check ingest ethanol datacentre supply stress uncertainty figures test synthetic status clean-test

all: check ingest ethanol datacentre supply stress uncertainty figures
	@echo "Done: results/numbers.json, results/tables/, outputs/S7/*.png. See STATUS.md"

check:       ; $(PY) src/00_check_config.py
ingest:      ; $(PY) src/01_ingest.py
ethanol:     ; $(PY) src/02_ethanol.py
datacentre:  ; $(PY) src/03_datacentre.py
supply:      ; $(PY) src/04_supply.py
stress:      ; $(PY) src/05_stress.py
uncertainty: ; $(PY) src/06_uncertainty.py
figures:     ; $(PY) src/07_figures.py

# unit tests + the whole pipeline on SYNTHETIC fixtures (outputs stamped NOT FOR PUBLICATION)
test:
	$(PY) -m pytest -q tests
	$(PY) run_pipeline.py test

synthetic: ; $(PY) run_pipeline.py test

status: ; $(PY) run_pipeline.py status

clean-test: ; rm -rf test_run
