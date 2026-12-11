# Roadmap and checklist: from raw data to submitted paper

The pipeline (`run_pipeline.py`) automates every stage that a computer can do, in order. Each stage ends in a **review gate** with two layers:

1. **Automatic review.** The stage runs its own checks and writes `reviews/S<n>_review.md`. Any failed check stops the pipeline.
2. **Human sign-off** (marked ✋). You read the review, spot-check the outputs, and record a decision with `python run_pipeline.py signoff S<n> --name "..." --decision approve`. The sign-off stores a fingerprint of the stage's outputs. If the outputs change later, the sign-off expires and the stage must be reviewed again.

The next stage will not start until both layers pass. `STATUS.md` is regenerated after every run and shows where things stand.

Some steps can't be automated from here and stay manual: filing RTIs, downloading from government portals, the Scopus search, and writing the paper. They are listed as **You** items.

---

## Before stage 1 (manual)

- [ ] **You:** File the three RTIs (MPCB; TMC/NMMC/PMC/BMC; Sugar Commissionerate). Replies take about 30 days.
- [ ] **You:** Run the Scopus/Web of Science searches in `docs/novelty_check.md` and save the export to `docs/`.
- [ ] **You:** Download every item in `docs/data_download_checklist.md` into `data/raw/`.
- [ ] **You:** Log each file with `python run_pipeline.py log-file data/raw/<file> --dataset ... --source-org ... --url ... --licence ...`. This computes the SHA-256 hash and writes the `data_log.csv` row.
- [ ] **You:** Fill the remaining `TO_SOURCE` values in `config/parameters.yaml`, or approve a lead in `config/approvals.yaml`.

---

## Stage S0: Configuration check

**Does:** loads `parameters.yaml`, `scenarios.yaml` and `approvals.yaml`; works out which parameters each later stage needs; lists every one still blocked.

**Automatic review:**
- [ ] Both YAML files parse, and every scenario named in the design is defined.
- [ ] Shares sum to 1 in every feedstock and cooling-mix scenario.
- [ ] No parameter a stage uses has status `TO_SOURCE`, `TO_DECIDE`, `TO_CLARIFY` or `proposed_unsourced`, unless approved in `approvals.yaml`.
- [ ] The config files are committed and tagged in git (frozen).

**✋ Sign-off:** confirm the scenarios and thresholds are the ones you pre-registered.

## Stage S1: Provenance and ingestion

**Does:** checks every raw file's hash against `data_log.csv`; runs the adapters in `config/adapters.yaml` to turn raw files into standard tables in `data/interim/`; validates each table against its schema (`mhwater/schemas.py`).

**Automatic review:**
- [ ] Every file in `data/raw/` is in the data log, and its hash still matches.
- [ ] Every row of every interim table has a `source_id` that exists in the data log.
- [ ] Required columns are present, types are right, units are in range (for example, storage ≤ design capacity, stage of extraction ≥ 0).
- [ ] Every data-centre capacity is recorded as IT load, or converted with a stated basis.
- [ ] The taluka-to-CGWB-unit crosswalk covers every unit.
- [ ] Synthetic test fixtures are detected and refused outside test mode.

**✋ Sign-off:** spot-check 10 random rows per table against the source documents. The review lists the rows to check.

## Stage S2: Ethanol water demand

**Does:** computes district reference evapotranspiration (FAO-56 Hargreaves), effective rainfall (USDA-SCS), crop irrigation requirement, and blue water footprint per tonne and per litre of ethanol. Then it computes demand under the three framings (allocated, diversion, net-new) for each scenario and snapshot year. Layer A (crop) and Layer B (process water) stay separate.

**Automatic review:**
- [ ] ET0 stays within 1-10 mm/day; effective rainfall ≤ rainfall; irrigation requirement ≥ 0.
- [ ] District blue water footprints are compared with the published comparison range, and outliers are listed.
- [ ] The three framings are reported separately and never summed; Layer A and Layer B are never added.
- [ ] District totals sum to the state total (mass balance).
- [ ] Production from capacity is checked against actual OMC supply where both exist.

**✋ Sign-off:** check the outliers and the net-new attribution method.

## Stage S3: Data-centre water demand

**Does:** builds IT capacity by cluster, scenario and year (with realisation rates); computes direct water from load factor, hours and WUE by cooling mix; computes indirect water from PUE, renewable share and grid water intensity, located at the power plants.

**Automatic review:**
- [ ] Known-value test: 100 MW at full load and WUE 0.833 L/kWh gives 2.0 MLD.
- [ ] Capacity never falls between snapshots within a scenario, and the High scenario never exceeds the target path.
- [ ] Low ≤ Mid ≤ High at every snapshot.
- [ ] Direct and indirect water are reported separately.
- [ ] Calibration: modelled direct water against water declared in clearance filings, facility by facility, with the ratio reported.

**✋ Sign-off:** judge the calibration result; decide whether WUE needs adjusting.

## Stage S4: Supply

**Does:** builds available supply per unit: groundwater headroom by CGWB unit (aggregated to district), reservoir live storage by system on 15 October for each stress year, and municipal supply and treated-wastewater availability per city.

**Automatic review:**
- [ ] Every stress year (2024, 2026, 2015-16) has storage data for every system used.
- [ ] Groundwater stage-of-extraction values match extraction ÷ extractable (to within 1 percentage point).
- [ ] Every district and cluster has a supply denominator; any gap is listed.
- [ ] Drought status is assigned per district, not as a statewide label.

## Stage S5: Stress and hotspots

**Does:** computes the incremental stress ratio (ISR) for each sector against its own denominator; applies the pre-registered hotspot rule; runs the overlap test (RQ3); repeats at the 2.5% and 10% thresholds.

**Automatic review:**
- [ ] Thresholds come from config, not from the code.
- [ ] Units with zero or negative headroom are flagged, not divided by.
- [ ] Hotspots satisfy both conditions (high baseline stress AND ISR at or above the threshold).
- [ ] Results are reported for all three thresholds.

**✋ Sign-off:** read the hotspot list and check that it makes sense on the ground.

## Stage S6: Uncertainty and sensitivity

**Does:** Latin Hypercube Monte Carlo (5,000 draws) over the contested factors; Sobol first-order and total indices (Saltelli/Jansen estimators); hotspot frequency across draws.

**Automatic review:**
- [ ] Only usable parameters are varied, each within its documented low-high range.
- [ ] Convergence: indices from half the draws agree with the full run (largest difference reported).
- [ ] First-order ≤ total index for every factor (within sampling error).
- [ ] The deterministic run sits inside the Monte Carlo distribution.

## Stage S7: Outputs

**Does:** writes tables (CSV), figures (PNG) and `outputs/numbers.json`, the only place the paper takes numbers from.

**Automatic review:**
- [ ] Every number in `numbers.json` points to the stage file it came from.
- [ ] If any input is a synthetic fixture, every output is stamped NOT FOR PUBLICATION.
- [ ] Every figure file exists and is not empty.

**✋ Sign-off:** approve the figures before writing.

## Stage S8: Paper (manual, with checks)

- [ ] **You:** Write Methods first, then Results from `numbers.json` only, then Discussion; write the Introduction and abstract last.
- [ ] Run `python run_pipeline.py check-paper paper/draft.md`. It flags any number in the draft that is not in `numbers.json`.
- [ ] Independent read by your guide before submission.
- [ ] Re-check every item in `docs/verification_log.md`, then release the code and data log on Zenodo.

---

## Commands

`make all` runs `src/00_check_config.py` to `src/07_figures.py` in order (same stages and gates as below). `make test` runs the unit tests and the synthetic run. Sign-offs are delegated (`config/review.yaml`, decision D-15).

```
python run_pipeline.py status                 # show the checklist state
python run_pipeline.py run                    # run from the first unfinished stage; stops at a gate
python run_pipeline.py run --stage S3         # run one stage
python run_pipeline.py signoff S2 --name "Chethan R" --decision approve --note "..."
python run_pipeline.py log-file data/raw/x.pdf --dataset ... --source-org ... --url ...
python run_pipeline.py test                   # full run on SYNTHETIC fixtures (outputs marked NOT FOR PUBLICATION)
```
