# Terminology and numbers sheet (all three papers)

All three papers (11-page IEEE `paper/pdf/full.tex`, 6-page IEEE `paper/pdf/conf6.tex`, single-column
`paper/empirical/build.py`) must use these definitions and these numbers. Numbers come from
`results/numbers.json`, `results/tables/*.csv` and `outputs/S5`, `outputs/S6` of the same pipeline run
(S7 re-run 12 Dec 2026). `scripts/audit_papers.py` checks the PDFs against this sheet.

## Definitions

| Term | Definition used in every paper |
|---|---|
| Baseline | Scenario values minus the 2025 value of the same quantity. A negative increment is a reduction relative to 2025, not water returned. |
| Allocated framing | Crop blue water attributable to the ethanol feedstock volume (cane juice, molasses with economic allocation 0.109, maize). FCI-rice and damaged-foodgrain water is reported separately as embedded water. |
| Diversion framing | New crop water needed by ethanol if cane-based routes use cane already grown: only the maize water counts (code: `diversion = maize_dem`, `mhwater/ethanol.py`). The cane water that juice routes would divert from sugar is a separate quantity, the diversion opportunity. |
| Net-new framing | Water for irrigated area added after 2018 against the 2010–2017 trend. **Not estimated** (state-level irrigation proxy); shown as "not estimated", never as zero. |
| ISR_gw | Annual groundwater share of the increment (g = 0.667) divided by annual groundwater headroom (CGWB extractable resource minus extraction). Both Mm³/yr. |
| Surface storage ratio (ISR_sw) | Annual surface share of the increment (Mm³/yr) divided by the live storage of the district's WRD region on 15 October (a stock, Mm³). It is a demand-to-storage ratio, **not** a share of annual supply. It never decides a hotspot here (maximum 1.8%). The code pairs it with storage stress in the rule, but a groundwater-only rule gives identical hotspots at 2.5%, 5% and 10% (checked 14 Dec 2026 on all 5,184 rows of `outputs/S5/ethanol_isr.csv`), so the 6-page paper states the rule with groundwater alone and reports ISR_sw as a supplementary indicator. |
| ISR_mun | Incremental direct data-centre demand (MLD) divided by municipal supply (MLD). |
| Hotspot (strict) | ISR ≥ θ (0.05; checks 0.025, 0.10) **and** a stressed denominator: district stage of extraction ≥ 70%, storage below 50%/65% of design or 20% below the 10-year mean, or a documented municipal deficit. |
| Exposure | ISR ≥ θ with the stress condition ignored (used only for the overlap check). |
| Data-centre scenarios | Low = operating + under construction; mid = low + allotted; high = mid + capacity to reach 4.36 GW (2030) / 7.59 GW (2035) IT. The capacity table holds only operating (1.026 GW) and announced records, so **low = mid**: both are the operating stock, and their direct increment comes only from the cooling-mix trajectory. |
| Direct data-centre water | Incremental over 2025 (MLD). |
| Indirect data-centre water | Computed for the whole fleet; reported as **total** and as **increment over the same scenario's 2025 total**. Only the increment is added to direct water. |
| Drought GRs | 2026 drought GRs (25 Sep, 14 Oct 2026, corrigendum) were read (D-31). Data-centre GRs (2023, 2024, 2026) were not read; cited as reported. |
| Sobol | Indices refer only to the factors varied in S6 (crop-coefficient scale, molasses allocation and yield, feedstock yields; WUE by cooling type, load factor, tier realisation). |

## Key numbers

| Quantity | Value | Source |
|---|---|---|
| Ethanol allocated, higher blend, cane-heavy, 2030 / 2035 | +1,667.0 / +2,218.1 Mm³/yr | table1 |
| Ethanol allocated, current mix, 2030 / 2035 | +1,152.8 / +1,646.8 | table1 |
| Ethanol allocated, grain pivot, 2030 / 2035 | −451.1 / −135.3 | table1 |
| Ethanol allocated, zero diversion, 2030 / 2035 | −821.5 / −546.8 | table1 |
| Direct DC increment, high 2030 / 2035 | 21.68 / 59.15 MLD | table2 |
| Direct DC increment, low = mid 2030 / 2035 | 1.35 / 2.70 MLD | table2 |
| Indirect DC total, high 2030 / 2035 | 224.3 / 440.6 MLD | table2 |
| Indirect DC total, low = mid (= 2025) | 76.0 MLD | table2 |
| Indirect DC increment, high 2030 / 2035 | 148.3 (49.1–186.4) / 364.6 (120.6–458.1) MLD | table2 |
| Indirect DC increment, low = mid | 0 | table2 |
| Direct + indirect increment, high 2035 | 423.7 MLD = 154.7 Mm³/yr | derived |
| Ethanol cane-heavy 2035 / DC high 2035 increment | ≈14× (direct alone ≈100×); a comparison of two specified scenario increments over 2025, not of total sectoral use | derived |
| Indirect / direct increment, high 2035 | ≈6× | derived |
| DC high 2035 increment as share of state extraction (16,570 Mm³) | 0.9% | derived |
| Navi Mumbai ISR_mun, high 2030 / 2035 | 2.92% / 7.96% | table4 |
| Strict overlap, 432 combinations (incl. net-new) | 0 | S5/overlap.csv |
| Exposure overlap at 5% and 10%, 288 combinations (allocated, diversion) | 0 | table8_exposure_overlap |
| Exposure overlap at 2.5% | Thane, 12 of 288 (cane-heavy, allocated, high DC; ethanol ISR_gw 2.7–4.1%). Not a strict hotspot on either side (groundwater safe; NMMC deficit undocumented): a threshold-sensitive exposure signal, not an established conflict | table8_exposure_overlap |
| Sobol S_T (95% bootstrap CI), molasses allocation | 0.60 (0.545–0.675) | S6/eth_sobol.csv |
| Sobol S_T, high-path realisation | 0.74 (0.67–0.82) | S6/dc_sobol.csv |
| Sobol S_1 | Saltelli (2010) on mean-centred outputs (fix of 13 Dec 2026; before centring the intervals were −0.58 to 1.92). Molasses allocation S_1 0.598 (0.525–0.671). S_1 ≈ S_T for all factors; S_1 > S_T by 0.001 for closed-loop and evaporative WUE is estimator noise (S_1 CI contains S_T). N(k+2) = 4,608 runs per sector | S6 |

## Additions, 15 Dec 2026 (review of the 6-page paper)

| Item | Definition or value |
|---|---|
| Accounting boundary, data centres | Direct = WUE (The Green Grid: site water use per kWh IT, includes recycled water). Indirect = thermal share (0.60–0.80) × specific water consumption (CEA 2022-23 emission report: 3.02 / 2.89 m³/MWh; norm 3.5). CEA's water-audit SoP (Nov 2026) defines SWC as **freshwater drawn** per MWh. Both components are intake measures, not evaporation. Ethanol allocated water is crop **consumptive** blue water. The 14× ratio therefore compares consumption with intake: a scale comparison only. |
| Municipal sourcing | ISR_mun counts all direct demand as potable supply, an upper bound. Amazon Thane declares 115 of 125 KLD as treated sewage; at that split Navi Mumbai high-2035 ISR = 0.0796 × 10/125 = 0.64% ("about 0.6%"). |
| Sobol reading | S_T ranks factors; S_1 used only as an interaction check. Max \|S_1 − S_T\| = 0.0087 (data centres), 0.0035 (ethanol), stated as "within 0.01". |
| Indirect water location | Statewide generation footprint; not assigned to plants. Do not say it "falls at power plants". |
| Surface ratio | Regional storage-stress proxy shared by districts of a WRD region; not a district's available water. |
