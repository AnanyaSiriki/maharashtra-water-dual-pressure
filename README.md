# Water demand under dual pressure

**Matched-scale stress from ethanol blending and data-centre expansion in Maharashtra, India, 2025–2035**

A fully scripted, hash-logged pipeline that estimates incremental water demand from (i) ethanol blending (E20 and a higher-blend scenario) and (ii) data-centre expansion, and tests where each increment exceeds a stated share of the local supply that serves it. Ethanol is evaluated against district groundwater headroom and regional reservoir storage; data centres against municipal supply. The two sets of hotspots are then compared.

> Agriculture dwarfs both sectors. In the CGWB 2025 compilation, irrigation is about 91% of Maharashtra's 16,570 Mm³ groundwater extraction. The results describe where the *marginal* pressure falls, not a change in agriculture's dominance.

## Key findings

| Result | Value |
|---|---|
| Ethanol, allocated crop water vs 2025, 30% blend (2035), cane-heavy feedstock | +2,218 Mm³/yr (2030: +1,667) |
| Same, current feedstock mix | +1,647 Mm³/yr (2030: +1,153) |
| Same, grain-pivot / zero-diversion feedstock | −135 / −547 Mm³/yr in 2035 |
| Distillery process water (kept separate from crop water) | 2.7 (2030) to 3.8 (2035) Mm³/yr |
| Data-centre direct water, high scenario | 21.7 MLD (2030), 59.1 MLD (2035) |
| Data-centre indirect water, high scenario (state total, not basin-located) | 224 MLD (2030), 441 MLD (2035) |
| Ethanol groundwater hotspots at 5% (higher blend, 2035) | Solapur, Ahmednagar, Jalgaon (cane-heavy); Solapur, Ahmednagar (current mix); none under grain-pivot or zero-diversion |
| Municipal data-centre hotspots under the deficit rule | none (Navi Mumbai's supply ratio reaches 7.96% in the high 2035 case, but its demand and deficit are undocumented) |
| Overlap between ethanol and data-centre hotspot districts | **0 in all 432 scenario combinations** |
| Largest Sobol total-order indices (2030) | molasses allocation 0.60 (ethanol); high-pathway realisation 0.74 (data centres) |

**Spatial decoupling.** Ethanol stress sits in the inland, groundwater-stressed sugar belt (Ahmednagar, Solapur, Jalgaon). Data-centre exposure sits in coastal and Pune municipal systems, and indirect water falls at power plants. The sectors stress different places, sources and regulators.

All numbers above are read from `results/numbers.json` and `results/tables/`.

### Known limitations (full list in the paper and `docs/decisions_log.md`)

- The distillery table is a top-down allocation of state capacity, marked `[ALLOCATED]` (D-23).
- Irrigated area and groundwater share are state-level proxies (D-29, D-30), so the *net-new* ethanol framing is **not estimated** and is reported as 0.
- Groundwater is district-aggregated and hides the 5 critical and 7 over-exploited talukas (D-28).
- The molasses recovery of 4.0% could not be verified against Sugar Commissionerate statistics (D-33).
- Navi Mumbai and Pune supply figures are researcher-supplied (D-34); neither has a demand figure, so neither can be flagged under the deficit rule.
- No October 2015 storage report was found, so 2015–16 has no surface-water ISR (D-32).
- Data-centre calibration rests on one facility; indirect water is not mapped to power plants.
- Stage sign-offs were delegated to an AI assistant (D-15) and have not been independently reviewed.

## Repository structure

```
config/        frozen parameters, scenarios, districts, parser and review settings (YAML)
src/           stage scripts 00_check_config.py ... 07_figures.py (S0-S7)
mhwater/       library code: schemas, parsers, ethanol, datacentre, supply, stress, uncertainty, outputs
scripts/       fetch_india_data.py (downloads IMD grids and WRD storage PDFs)
tools/         helper tools (crop-coefficient table builder)
data/
  manual/      hand-compiled input tables (each row carries a source_id)
  parsed/      parsed climate and supply caches produced by S1
  raw/         raw source files and source notes (large and non-redistributable files are not tracked)
results/       numbers.json and Tables 1-6 (CSV)
outputs/S7/    figures fig2-fig7, fig5b, both fig6 panels
reviews/       automatic stage reviews and sign-offs
docs/          decisions_log.md (D-01 to D-34), verification_log.md, novelty_check.md
paper/         manuscript_draft.md; paper/pdf/ holds the IEEE-style LaTeX sources and PDFs
tests/         unit tests and synthetic fixtures
data_log.csv   provenance manifest for every raw file
Makefile       make all / make test / make status
run_pipeline.py  stage runner with input fingerprints
```

## Reproduction

Requires Python 3.10 or later.

```bash
git clone https://github.com/AnanyaSiriki/maharashtra-water-dual-pressure.git
cd maharashtra-water-dual-pressure
pip install -r requirements.txt

# 1. Verify the code on synthetic data (no real data needed; outputs stamped NOT FOR PUBLICATION)
make test            # unit tests, then the full S0-S7 run on synthetic fixtures (run_pipeline.py test)

# 2. Fetch the raw data that is not tracked (see "Data provenance")
python3 scripts/fetch_india_data.py      # IMD grids and WRD storage PDFs; needs access to Indian government sites

# 3. Real run, stages S0-S7; any failed review stops the run
make all
make status          # writes STATUS.md
```

| Stage | Script | Output |
|---|---|---|
| S0 | `src/00_check_config.py` | configuration frozen, parameters usable (`outputs/S0/`) |
| S1 | `src/01_ingest.py` | parse raw files, build and validate tables (`data/parsed/`) |
| S2 | `src/02_ethanol.py` | ethanol water, framings Allocated / Diversion / Net-New |
| S3 | `src/03_datacentre.py` | data-centre direct and indirect water, calibration |
| S4 | `src/04_supply.py` | groundwater, reservoirs, municipal supply |
| S5 | `src/05_stress.py` | ISR, hotspots, overlap |
| S6 | `src/06_uncertainty.py` | Monte Carlo and Sobol analysis |
| S7 | `src/07_figures.py` | `results/numbers.json`, Tables 1-6, figures |

**Re-running without re-parsing IMD.** S1 caches parsed climate grids in `data/parsed/`. To refresh later stages after editing code or manual tables, force them one at a time with `python3 run_pipeline.py run --stage S2` ... `S7`. Stages skip when input fingerprints are unchanged, so code edits are not detected automatically.

## Data provenance

- `data_log.csv` lists every raw file with its source organisation, official URL, download date, **SHA-256 hash**, licence and status (`raw`, `primary`, `secondary`, `derived`). The pipeline refuses to run if a table row's `source_id` does not match a logged file, or if a logged file is missing from `data/raw/`.
- Every hand-compiled row in `data/manual/` carries a `source_id`. Source notes for press and report items are in `data/raw/notes/`.
- `docs/decisions_log.md` records every modelling decision, **D-01 to D-34**, with the evidence and alternatives considered.
- `docs/verification_log.md` records which policy and literature claims were verified, and which were not.
- **Untracked raw files.** The IMD gridded climate files (about 430 MB) are not committed; download them with `scripts/fetch_india_data.py` and check hashes against `data_log.csv`. A commercial broker report (licence "proprietary report") is represented only by a short source note and the derived rows in `data/manual/`; the report itself is not included. Check each source's terms before redistributing any raw file.

## Paper

`paper/manuscript_draft.md` is the full manuscript draft. `paper/pdf/` contains the IEEE-style LaTeX sources and PDFs (a complete paper and a 6-page conference version). Items still marked as placeholders in the paper are listed there.

## Citation

See `CITATION.cff`. A Zenodo DOI will be added after the first archived release.

## Licence

Code and scripts: MIT (see `LICENSE`). Generated figures, tables, the paper and documentation: CC BY 4.0. Third-party raw data keep their original licences, listed in `data_log.csv`.
