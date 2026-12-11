# Decisions log

On 7 Dec 2026 the researcher delegated the remaining methodological, parameter and modelling decisions to Claude:
"whenever you hit a missing number, an ambiguous assumption, or an unverified source, choose the most scientifically
defensible option, log your choice and reasoning in `docs/decisions_log.md` so we can state it transparently in the
Methods section". Each entry below gives the decision, the reasoning, where it lives in the code or config, and what
would replace it. Values marked **verified** were checked against the primary document. **Lead** means the figure
was seen only in a secondary source. **Assumption** means it is a judgement with no published source.

Rules still in force: every number traces to a source or to an entry here. The three ethanol framings are never
summed. Process water (Layer B) and crop water (Layer A) stay separate, and so do direct and indirect water.
Agriculture's dominance of Maharashtra's water use is stated upfront.

---

## D-01 C-heavy molasses recovery: 0.040 t per t cane (range 0.038–0.045)

- **Decision.** Use 0.038 / 0.040 / 0.045 t molasses per t cane. Ethanol per tonne of cane on the molasses route
  = recovery × 225 L/t molasses (NITI Aayog & MoPNG 2021, Table 4.1, p.25, **verified**), giving
  8.55 / 9.00 / 10.125 L per t cane.
- **Basis.** The researcher gave 0.040 (range 0.038–0.045) and attributed it to Maharashtra Sugar Commissionerate
  by-product norms. **That attribution has not been verified.** I found no Commissionerate document stating it.
  Two leads bracket it:
  - 4.04% for Maharashtra C-heavy, from an external review. This is unverified; no ISMA table containing it was
    found.
  - 4.97–5.09%, the ISMA all-India molasses-to-cane ratio for 2021-22 and 2022-23. This figure is national and
    includes B-heavy molasses, so it is an upper bound for Maharashtra C-heavy.
- **Methods wording.** "Molasses recovery was set at 4.0% of cane (3.8–4.5%), following [state norm – citation
  pending]; the ISMA national ratio including B-heavy molasses (5.0–5.1%) is treated as an upper bound."
- **Where.** `config/parameters.yaml` → `ethanol.conversion_yield.c_heavy_molasses`.
- **Replace when.** A Sugar Commissionerate season report is parsed (`sugar_mills` table). S2 then computes the
  cane-weighted molasses % of cane and warns if it falls outside 0.038–0.045.

## D-02 Economic allocation factor for molasses: 0.109 (0.090–0.125)

- **Decision.** Use a = (P_mol·m) / (P_sugar·r + P_mol·m), with these inputs:
  - r = 0.0936: Maharashtra sugar recovery for 2024-25 up to 2 Mar 2025, from a Sugar Commissionerate report as
    quoted by ChiniMandi (**lead**).
  - P_sugar = ₹39,000/t: Maharashtra ex-mill price, Nov 2025, quoted by the ISMA DG (**lead**).
  - P_mol = ₹11,200/t: market ticker (**lead**).
  - m from D-01.
- **Results.** Computed on 7 Dec 2026:

  | m | a | L ethanol per t cane |
  | --- | --- | --- |
  | 0.038 | 0.1044 | 8.55 |
  | 0.040 | 0.1093 | 9.00 |
  | 0.045 | 0.1213 | 10.125 |

  Varying prices by about ±15% at m = 0.040 gives 0.0898–0.1247.
- **Chosen range.** Low 0.090, mid 0.109, high 0.125, which covers both the recovery and the price uncertainty.
- **Why economic allocation.** It is the ISO 14044 default when physical causality cannot split a multi-output
  process, and it is common in sugarcane-ethanol LCAs. Mass allocation would give molasses about 30% of the cane
  water. Mass allocation will be reported as a sensitivity in the Discussion.
- **Uncertainty.** The factor is a Sobol factor (`alloc_molasses`), so its influence is reported.
- **Where.** `config/parameters.yaml` → `ethanol.allocation_factor_molasses`.

## D-03 Evaporative-cooling WUE: 1.41 / 1.55 / 2.06 L/kWh

- **Decision.** These values were approved by the researcher in chat on 7 Dec 2026 and are kept as approved. The
  mid value is Equinix's reported evaporative figure.
- **Where.** `config/approvals.yaml` → `dc.wue.evaporative`.

## D-04 Hybrid-cooling WUE: 0.95 / 1.04 / 1.13 L/kWh are fleet blends

- **Caveat for Methods.** The low value is Equinix's FY2024 portfolio-wide WUE. That is a blend of evaporative and
  non-evaporative sites, not a measurement of hybrid systems. The high value is a mixed-fleet figure reported in
  arXiv 2603.02705 (**lead**). The mid value is their midpoint.
- **Methods wording.** "Hybrid WUE is proxied by mixed-fleet operator averages, because no published measurement
  for hybrid systems in India was found."

## D-05 PUE: 1.40 / 1.56 / 1.61

- **Decision.** All three values come from the Uptime Institute Global Data Center Survey 2024 (UII Data Report 154,
  regional view): the average annual PUE of each respondent's largest facility.
  - Low 1.40: China (n = 49).
  - Mid 1.56: global average (n = 526).
  - High 1.61: Asia-Pacific excluding China (n = 98), the region that contains India.
- **Rejected.** The first review's 1.25 / 1.42 / 1.65 had no source. TERI–Grundfos's 1.6 is an assumption inside a
  projection.
- **Caveat.** These are self-reported survey values, not Indian measurements.
- **Use.** PUE matters only for indirect water and for the facility-to-IT conversion of the high target path.
- **Where.** `config/approvals.yaml` → `dc.pue`.

## D-06 Grid water intensity (EWIF): 1.73 / 2.30 / 2.80 L/kWh

- **Formula.** EWIF = thermal share of generation × specific water consumption (SWC) of thermal plants.
- **SWC (verified primary sources).**
  - CEA report of 28 Nov 2023: average SWC 3.02 m³/MWh for Category 1 units (norm 3.5) and 2.89 for Category 2
    units (norm 3.0).
  - Norms: MoEFCC S.O. 3305(E), 2015, as amended by G.S.R. 593(E), 2018.
  - The high case uses the 3.5 norm because CSE (2021) documents under-reporting.
- **Thermal share.**
  - Mid 0.76 = 1444.9 of 1900 BU, the 2024-25 national generation target (MoP, *Power Sector at a Glance*,
    Feb 2025). This is national and a target. It is a placeholder for Maharashtra plant data.
  - Low 0.60: **assumption** for a 2035 grid with more renewables.
  - High 0.80: **assumption**.
- **Calculation.** Low 0.60 × 2.89 = 1.73; mid 0.76 × 3.02 = 2.30; high 0.80 × 3.5 = 2.80. Units: m³/MWh = L/kWh.
- **Excluded.** Evaporation from hydro reservoirs, which is not attributable to generation alone; say so in Methods.
- **Replace when.** The `grid_plants` table (CEA plant-wise generation for plants serving Maharashtra) is ingested.
  The thermal share then comes from data.

## D-07 Renewable-energy share for data centres

- **Parks.** 0.51 for Integrated Green Data Centre Parks. Source: Maharashtra GR of 9 Jun 2026, which amends the GR
  of 9 Oct 2024 (MATANDHO-2024/C.R.138/Industry-2), as reported (**lead**). The GR itself is on the download list.
- **Other facilities.** Contracted RE beyond the grid mix: low 0, mid 0, high 0.51.
  - The grid's own RE share is already inside EWIF (D-06), so mid = 0 avoids counting it twice.
  - Mid = 0 also gives the larger indirect-water estimate, so indirect water is not understated.
- **Rejected.** The unsourced 0.20 and 0.75.

## D-08 Indirect water reported with bounds, not as a Sobol factor

- **Decision.** `dc_indirect.csv` and `results/tables/table2_datacentre_mld.csv` give indirect water at the mid
  parameters plus a low and high bound.
  - Low bound: PUE low, EWIF low, RE high.
  - High bound: PUE high, EWIF high, RE low.
- **Why.** The Sobol analysis is about direct water and incremental stress. Indirect water falls on power-plant
  catchments, not on the clusters' own supply, so it is kept separate, as the design requires.

## D-09 District boundaries and names

- **Source.** Census 2011 district (36) and sub-district (360) GeoJSON from `datta07/INDIAN-SHAPEFILES` (MIT
  licence). Downloaded 7 Dec 2026 and logged in `data_log.csv` with SHA-256.
- **Exclusion.** The sub-district file contains one stray feature for Vijayapura (Karnataka). It is excluded.
- **Names.** The canonical names are the Census 2011 spellings. `config/districts.yaml` maps renamed and variant
  spellings to them, for example Ahilyanagar → Ahmadnagar, Chhatrapati Sambhajinagar → Aurangabad, Dharashiv →
  Osmanabad and Beed → Bid.
- **Newer districts.** The file already has all 36 current districts, including Palghar (carved from Thane in 2014).
  A source that still reports Palghar inside Thane must be split or merged by hand; the parser does not do it.
- **Centroids.** Area-weighted centroids of the outer rings.

## D-10 Surface-water supply unit: WRD administrative region

- **Decision.** Reservoir storage is aggregated by the six WRD regions: Konkan, Pune, Nashik, Aurangabad (Marathwada),
  Amravati and Nagpur. Each district is assigned to one region in `config/districts.yaml`.
- **Why.** The WRD storage reports are published by region, so no project-to-basin crosswalk is needed. The region
  membership in `districts.yaml` is a **lead** and should be checked against a WRD report header.
- **Robustness.** Tested at three snapshot years: 2024, 2026 and 2015-16.
- **Snapshot date.** 15 Oct (post-monsoon). The nearest report within ±10 days is used.

## D-11 IMD gridded data

- **Datasets.** The 0.25° daily rainfall grid and the 1° daily maximum and minimum temperature grids (IMD Pune binary
  `.grd` files, as documented by imdlib).
- **District values.** A district's daily value is the mean of the grid cells whose centres fall inside it. If no
  centre falls inside, the nearest cell is used, which matters for the small Mumbai districts on the 1° grid.
- **Monthly values.** Monthly rainfall is the sum of days; monthly temperature is the mean.
- **Checks.** Missing values (−999 for rain, 99.9 for temperature) are removed. A file with the wrong number of days
  for its year is refused.

## D-12 Groundwater (CGWB / INGRES)

- **Units.** Values are converted from ham to MCM (× 0.01) when the header says ham, and from BCM to MCM (× 1000)
  when it says BCM.
- **Stressed districts.** A district counts as groundwater-stressed when more than half of its assessment units are
  Semi-Critical or worse (`supply.gw_district`).
- **Headroom.** Headroom = extractable resource − extraction. Districts with zero or negative headroom are flagged
  and are never used as divisors.

## D-13 Irrigation efficiency not applied

- **Decision.** The crop-water layer uses the net irrigation requirement (ETc − effective rain). This is the
  consumptive blue water footprint of Hoekstra et al. (2011).
- **Why.** Application losses on drip and flood fields return partly to groundwater and are not consumption.
- **Status.** `ethanol.irrigation_efficiency` stays TO_SOURCE and is unused. A withdrawal-based sensitivity would
  need district drip shares (Minor Irrigation Census).

## D-14 Distilleries without reported production

- **Decision.** Distillery operating days and utilisation stay TO_SOURCE.
- **Effect.** S2 stops with a "Blocked" message if any distillery lacks `actual_supply_kl_2025`, rather than inventing
  a utilisation.
- **Preferred source.** OMC allocation or supply data per distillery.

## D-15 Review sign-off delegated

- **Decision.** `config/review.yaml` sets `mode: delegated`. When a stage's automatic review passes, a sign-off is
  recorded in the name "Claude (delegated by researcher, 7 Dec 2026)", with its warnings noted, in
  `reviews/signoff/<stage>.yaml` and `.history.jsonl`.
- **What still stops the run.** Automatic FAILs. A changed output also invalidates the earlier sign-off.
- **To restore human gates.** Set `mode: manual`.

## D-16 Molasses-route water and B-heavy molasses

- **Decision.** All molasses is treated as C-heavy (225 L/t).
- **Why.** B-heavy molasses (300 L/t) diverts sugar, so it belongs to the diversion framing, not the allocated
  molasses route.
- **Status.** Recorded as a limitation until distillery-level B-heavy volumes are available.

## D-17 Uncertainty settings (unchanged from pre-registration)

- 5,000 LHS draws; Sobol base 512 (Saltelli first-order and Jansen total indices).
- Bootstrap confidence intervals and a half-sample convergence check.
- Seed 20261206; output year 2030; stress year 2024.
- SALib is not installed, so the estimators are implemented with `scipy.stats.qmc` and checked by the S6 gate.

## D-18 (2026-12-09) Real IMD and WRD data ingested
- IMD rain 0.25deg, Tmax/Tmin 1deg, 2010-2025 (48 files), downloaded from imdpune.gov.in/cmpg/Griddata by scripts/fetch_india_data.py on the researcher's Indian connection; SHA-256 verified against the fetch manifest and logged in data_log.csv. 2026 files were empty (not yet published); not used.
- WRD Today's Storage Report PDFs for 7 dates (15 Oct 2023-2026, 3 Jul, 13 Oct, 1 Nov 2026). 15 Oct 2016-2022 reports do not exist at the expected URLs (+-5 days tried); gap, not imputed. Parsed as region totals (D-10).
- Parsed: climate_monthly 6912 rows (36 districts x 16 yr x 12 mo); reservoir_storage 42 rows. Fetch manifest/report in data/fetch_meta/.
- Still unsourced: INGRES, sugar, crop panel, irrigation source, distilleries, data centres, municipal, drought status.

## D-19 (2026-12-10) Sugar Commissionerate state statistics
- Source: https://mahasugar.in/images/documents/Sugar_Stat_06012026.pdf (Statistics, 2020-21..2024-25). Transcribed to data/raw/sugar/*.csv (original PDF not in the workspace; transcription via pdf.js text, to be spot-checked against the PDF).
- Source inconsistency kept as published: distilleries coop+private = 129 vs total 132 (2023-24, 2024-25).
- State totals only: no district split or molasses/ethanol output. The FRP page lists price-arrears reports, not crushing/recovery.

## D-20 (2026-12-10) Distillery / ethanol capacity (state aggregate)
- mahasugar.in/by-product-en.php: distillery capacity 136 units, 315.27 crore L/yr; ethanol capacity 153 units, 261.49 crore L/yr (as-of date not published). The two tables are not reconcilable with each other (unit counts differ, and the Sugar Statistics PDF says 132 distilleries). Use as a bound, not a plant-level input.
- data/manual/distilleries.csv needs plant-level rows (location, capacity, feedstock, EC water): still TO_SOURCE (PARIVESH).

## D-21 (2026-12-10) District crop area/production (DES)
- Source: DES data.desagri.gov.in APY report, Maharashtra, 35 districts, 2010-11 to 2022-23, rice (kharif, summer), maize (kharif, rabi, summer), sugarcane (whole year). Raw file logged; tidy copy data/raw/crops/des_apy_long.csv (1,817 rows; derived, not logged as a source).
- Cross-check: DES district sums of sugarcane area match the Sugar Commissionerate state figures to <=0.01 Mha for 2020-21 (11.43 vs 11.42 lakh ha), 2021-22 (14.89 vs 14.88) and 2022-23 (14.88 vs 14.87).
- Gaps: (1) DES ends 2022-23; 2023-24 and 2024-25 district data exist only in dataful (CSV needs login). (2) crop_panel requires irrigated_area_ha, which DES APY does not give; crop_panel.csv is NOT written until an irrigated-area source is found. Not estimated.

## D-22 (2026-12-10) DFPD ethanol approval lists are NOT used as the distillery inventory
- Parsed 3 DFPD/SDF lists. Annexure (2018-2022): 1,212 proposals, 380 Maharashtra rows, 353 distillery (non-boiler) rows summing to 28,957.5 KLPD (molasses 17,258.5; grain 6,212; dual 5,487). List I (2020, molasses standalone): 54 MH rows, 3,300 KLPD. List III (2021, grain/dual): 37 MH rows, 4,137 KLPD. I/III appear to be subsets of the annexure (not summed).
- 28,957.5 KLPD x 300-330 days = 869-956 crore L/yr, versus the official Maharashtra installed capacity of 396 crore L (30 Jun 2025, chinimandi.com citing govt data) or 389 crore L / 145 distilleries (Aug 2026 govt statement). Approvals exceed installed capacity 2.2-2.5x: they are loan approvals, include expansions listed beside final capacities, and many were never built.
- Missing for the model's distilleries table: commissioning_year (not in any list), district (only in 117 of 380 annexure names; absent from Lists I/III). Using approval year as commissioning year, or guessing districts, is rejected.
- Staging table (flagged, not model input): data/interim/dfpd_MH_ethanol_approvals.csv. distilleries.csv NOT written.
- Open choice for the researcher: (a) allocate the official state total across districts with a documented proxy, or (b) source plant lists (Sugar Commissionerate factory list + EC filings) for operating units.

## D-23 (2026-12-10) Distillery table = allocated state capacity (option a), NOT a plant inventory
- Total: Maharashtra 396 crore L/yr (30 Jun 2025) -> 3.96e6 KL/yr -> KLPD by /365 (pure unit conversion; no utilisation applied).
- Feed split: sugar-factory-linked vs stand-alone from mahasugar ethanol table (217.39 : 44.10 crore L). Cane-linked rows labelled `molasses` (no source splits molasses vs cane juice; stated assumption). Stand-alone rows labelled `maize` (no source splits maize/rice/damaged grain; assumption).
- District proxy: DES 2022-23 production (sugarcane for cane-linked; maize+rice for stand-alone). Proxy, not plant location. DFPD approval lists unused (D-22).
- commissioning_year set to 2025 only to pass the <=2025 filter; true years unknown. Rows named [ALLOCATED].
- `actual_supply_kl_2025` and `process_fresh_kld` left blank: no sourced 2025 supply by plant, and w_proc not applied here. `eth.operating_days`/`eth.utilisation` remain TO_SOURCE, so the model stays Blocked until the researcher approves values or supplies a sourced state production figure.
- Consequence: district results rest on proxy allocation; report as such.

## D-24 (2026-12-10) Ethanol operating days, utilisation, process water (researcher instruction 00:28 IST)
- `eth.operating_days` = 330 (low 300, mid 330, high 330). Basis: 330 days is the design convention in MPCB EIA executive summaries and company filings; I did NOT find it written as an OMC/DFPD norm, so it is logged as a design convention.
- `eth.utilisation` = 0.73 (low 0.66, high 0.85). 0.73 = 261.49 / (396 x 330/365 = 358.0). Reading: 396 crore L is nameplate at 365 days, so KLPD stays as /365 (10,849 KLPD); 330 days is operating time. 261.49 crore L has no as-of date, so the ratio is approximate. High 0.85 is researcher-set; the OMC ~83-85% realisation is not verified here.
- Process water: the instruction said 2.5/4.0/6.5 L/L is "locked in parameters.yaml". It is not: `process_freshwater` there is low 3 / mid TO_SOURCE / high 5 (PIB, status `lead`). 2.5/4.0/6.5 is therefore logged as a researcher-specified assumption with no source. `distilleries.csv` carries the mid (4.0) as process_fresh_kld = capacity x 0.73 x 4.0; low/high are not in the CSV. Layer B only; never added to Layer A.

## D-25 (2026-12-10) datacentres.csv: what could and could not be sourced
- CEEW-Systemiq (Feb 2026) white paper checked: it gives NO MW for Maharashtra, Mumbai, Pune, Thane or Nagpur (only all-India: ~1.5 GW mid-2025, 4.5-6.5 GW 2030; Mumbai ~25% of facilities). So it cannot supply a state pipeline; I did not invent one.
- Pipeline used instead: Cushman & Wakefield H1 2026 city shares (Mumbai 50% of ~1.8 GW operational; Pune 7%; Mumbai 45% of 3,860 MW upcoming) and C&W 2025 Thane-Belapur shares (~70% operational, ~82% pipeline). [Superseded in part by D-34: the Thane-Belapur aggregate rows are now mapped to the Navi Mumbai / Panvel / Taloja cluster and NMMC, not TMC.] Rows are marked [AGGREGATE]; district split between Thane and Mumbai Suburban is by those shares and is approximate. No Nagpur or Nashik rows: no MW found.
- Nxtra Mahape DC-02 (SIA/MH/INFRA2/490756/2025): the EC letter states no MW, water or cooling (only built-up area 76,930 m2). Not entered; needs the EIA/Form-1 on PARIVESH. The 2023 compliance report mentions an 18 KLD STP at Mahape.
- Amazon Thane: 125 KLD total (10 potable + 115 treated sewage) per Amazon; 12 MLD treated sewage per civic reports. 12 MLD vs 125 KLD is a 96x gap; kept separate, fresh = 10 KLD.
- Terravista/AdaniConneX Pune: 436 MW connected load from a news summary; EC id EC23B038MH110896 unverified.
- Green Integrated Data Centre Park and MIDC allotment: not entered; no MW found. 
- Commissioning years for pipeline rows are assumptions (2030 = the C&W horizon).

## D-26 (2026-12-10) Remaining tables: what is sourced, what is not
- municipal.csv: BMC only (supply 3,975 / demand 4,664 MLD, via Praja citing ESR 2023-24; secondary). TMC, NMMC, PMC not found with supply/demand; Thane's 30 vs 40 MLD gap is a shortfall figure, not supply/demand. STP columns blank (sources disagree).
- drought_status.csv: NOT populated. Only division totals and a few district counts are public in what I read (Yavatmal 16, Jalgaon 15, Nanded/Amravati/Nagpur 14 talukas; 265 on 25 Sep, 305 on 14 Oct). The GR's district list is needed. IMD 2026 grids are empty so SPI cannot be computed.
- groundwater_units.csv: NOT populated. CGWB 2025 state summary (359 units: 306 safe, 40 semi-critical, 5 critical, 7 over-exploited, 1 saline; PIB 29 Jan 2026) has no per-unit extractable/extraction, which the schema requires. Needs the INGRES taluka export.
- irrigation_source.csv and crop_panel irrigated_area_ha: NOT populated; no district-level source obtained (Economic Survey 2025-26 gives only state totals, e.g. 50.55 lakh ha irrigation potential utilised in 2024-25). DES area/production are in data/raw/crops.

## D-27 (2026-12-10) Municipal rows for Thane, Navi Mumbai, Pune; new files not received
- Thane (TMC): supply 590 / demand 630 MLD (40 MLD gap, FPJ, June 2026). The 30 MLD version (demand 621, FPJ 30 Apr 2026) and CEEW/TMC's 53 MLD (Jan 2025) are alternatives; the 40 MLD case is the baseline, 30 MLD the low gap. STP columns blank.
- Navi Mumbai (NMMC): NOT entered. Supply ~450-480 MLD from Morbe, but no current demand figure; ~20 MLD tertiary-treated (Koparkhairane, Airoli). Needs the NMMC ESR.
- Pune (PMC): NOT entered. Sewage 980 MLD, STP capacity 477 MLD (Rajya Sabha answer, 27 Nov 2024; treated figure disputed ~600 MLD in press). No usable supply/demand figure found; needs the PMC ESR 2024-25.
- The INGRES export, two drought GRs and irrigated-area tables were NOT found on the linked computer (Ananya Research and Downloads hold nothing newer than 9 Dec). Groundwater, drought, crop_panel (irrigated area) and irrigation_source remain unpopulated; `make all` cannot pass S1.

## D-28 (10 Dec 2026): groundwater_units at district resolution
- Source: CGWB National Compilation 2025 (`CGWB_NATCOMP_2025.pdf`, PDF p.187 = printed p.161), district table for Maharashtra, 36 districts. SHA-256 logged.
- The INGRES taluka export was not available. The compilation gives per-district extractable resource and total extraction (ham), not per-taluka. `groundwater_units.csv` therefore holds 36 district-aggregate units (ham ÷ 100 = mcm; soe_pct as published).
- `category` is derived by this project from the published stage of extraction (CGWB bands: <70 safe, 70-90 semi-critical, 90-100 critical, >100 over-exploited). At district level 31 are safe and 5 semi-critical. This hides the 5 critical and 7 over-exploited talukas (state total 359 units, PIB 29 Jan 2026), which sit inside districts averaging below 100%. District-level stress is therefore understated and must be stated as a limitation. Taluka names by category are on PDF p.380 and can be used for a sensitivity check.
- Check: |extraction/extractable − soe| ≤ 0.005 pp for all rows. State totals 31,994 mcm extractable, 16,570 mcm extracted (51.79%).

## D-29 (10 Dec 2026): irrigation inputs still incomplete
- dataful 4163 and 5185 (district source-wise and crop-wise irrigated area) are behind a paid login; institutional sign-in did not work. Not downloaded.
- Ingested instead: Maharashtra DES "Districtwise Selected Indicators 2022-23" (`MAHACES_SELECTED_INDICATORS_2022_23.pdf`, p.17): net irrigated % of net sown by district. Mumbai, Mumbai Suburban and Gondiya are blank. It has no canal/well split and no crop-wise irrigated area.
- State-level source split (MoA&FW Land Use Statistics 2023-24, Table 7, read through a fetch summary, to be checked against the PDF p.112): 2022-23 government canals 1,030, wells 2,065, total 3,095 thousand ha. Not entered in any table yet.
- `crop_panel.csv` and `irrigation_source.csv` are NOT populated. A constant state share applied to district crop area would make the irrigated-area series proportional to crop area, so `ethanol.py`'s net-new test (post-2018 irrigated area against its 2010-2017 trend) would measure crop-area change and call it irrigation. The DES APY panel also ends in 2022-23, while `ethanol.py` averages 2023-25. Neither table is filled until a district crop-wise irrigated series is available or the researcher accepts the stated limits.

## D-30 (10 Dec 2026): state-level irrigation fallback, authorised by the researcher on 10 Dec 2026
Dataful 4163/5185 are not reachable (paid; institutional sign-in failed). The researcher said to continue.
- `crop_panel.csv` (1,020 rows, 2010-2022 by fiscal-year start; sugarcane whole year, maize kharif, rice kharif+summer): area and production from DES APY; `irrigated_area_ha` = area x min(1, state irrigated share of the crop x district net irrigated % of net sown / 18.3). State shares from 2022-23: sugarcane 0.913, maize 0.130 (all-season maize irrigation applied to kharif, likely an overstatement), rice 0.265. Districts blank in the DES table (Mumbai, Mumbai Suburban, Palghar, Gondiya) take the state share. Shares are fixed over time, so this is a proxy, not a measured series.
- `irrigation_source.csv`: gw_share = 2065/3095 = 0.667 (wells / total net irrigated, Maharashtra 2022-23) for all 36 districts. District differences in groundwater stress therefore come from `groundwater_units.csv`, not from this table.
- State figures (LUS 2023-24 Tables 7-8) were read through a fetch summary and must be checked against the PDF (pp.112, 118, 124) before submission.
- `mhwater/ethanol.py` changed: (1) irrigated-area ratio uses the last three panel years (2020-22) because the DES panel ends 2022-23 (was fixed 2023-25); (2) when the panel carries a PROXY source id, the net-new excess area is NaN and not estimated, because with a fixed share it would only reproduce the crop-area trend. The net_new framing therefore reads 0 in outputs and must be reported as "not estimated". The allocated and diversion framings are unaffected.
- Provenance notes: `CROP_PANEL_PROXY_D30`, `IRR_SOURCE_PROXY_D30` (logged, status derived).

## D-31 (10 Dec 2026): drought_status from the 2026 GRs and IMD rainfall
- 2026: Annexure-1 of the GR of 14 Oct 2026 (`GR_202610141255534341.pdf`) lists 305 talukas by district; the corrigendum (`GR_202610141941482941.pdf`) makes Khanapur(Vita) one taluka, so Sangli 10 and the state 304. The 25 Sep GR (265 talukas, `GR_202609261117494941.pdf`) is superseded and logged only. District counts were read from the annexure page images. A district is `drought = True` if at least one of its talukas is declared (34 districts have a row; Thane 0; Mumbai and Mumbai Suburban are not listed). The declared-taluka count is in `basis`. This rule flags districts with one to three declared talukas (Raigarh 1, Gadchiroli 2, Palghar 3) as drought; a stricter share-of-talukas rule is a sensitivity to run.
- 2024 and 2015-16: no district-wise official list was found for 2015-16 and none was needed for the 2024 "normal" scenario year. Both are derived from the IMD grids already in the project: Jun-Sep rainfall departure from the 2010-2025 district mean, drought = departure <= -20% (IMD "deficient"). Result: 2015-16 flags 24 districts (largest deficits Kolhapur -56%, Bid and Osmanabad -51%, Latur -49%); 2024 flags none (consistent with its "normal" role). The baseline is 16 years, not the 30 of a standard SPI, and gridded values are not official declarations, so these two years are a derived proxy.
- Method checks: 2026 cannot be checked against rainfall because the IMD 2026 grids are empty.

## D-32: S4 data-centre/municipal mapping and 2015-16 storage gap
- Thane-Belapur aggregates and Amazon Balkum are mapped to cluster "Thane" (TMC): no NMMC supply/demand series was found, so the Navi Mumbai share is evaluated against TMC supply. Limitation: understates/misstates local balance for the Navi Mumbai portion.
- Municipal city keys renamed to config codes (BMC, TMC); PMC row added from secondary press sources (PMC_PUNE_2026, logged).
- supply.py bug fixed: storage rows were de-duplicated per project only, collapsing all regions that share the project name "All dams (region total)"; now per project and basin.
- 2015-16: no WRD region-wise storage for 15 Oct 2015 was found. Not invented. The surface-water ISR is not computed for the 2015-16 case (groundwater, drought and municipal parts still run); reported as a data gap.

## D-33 (2026-12-11) S2 Ratnagiri outlier and molasses check
- Ratnagiri cane-juice WF was 341.6 L/L (district range 341.6-3,409.6; next lowest 671.5). Cause: a small-denominator artefact, not an FAO-56 error. The district has 19 ha of sugarcane in 2022 (1,524 t); under the D-30 state-share proxy its irrigated/production ratio is ~0.0026 ha/t versus ~0.01+ elsewhere, so the m3/t figure is meaningless. Fix: a production floor (sugarcane 3,000 t, which separates Thane 882 t, Chandrapur 1,080 t and Ratnagiri 1,524 t from the next district, Washim 5,850 t; maize and rice: no floor, since state-weighted); a first draft with 50,000 t and 5,000 t floors replaced too many districts and was dropped below which the district takes the producer-weighted ratio of districts above the floor. The floors are in ethanol.py (MIN_PROD_T) and each substitution is written to the S2 notes.
- Molasses 4.0% check: the ingested Sugar Commissionerate file (sugar_stat_state_2020-21_to_2024-25.csv; source PDF Sugar_Stat_06012026.pdf, checked 2026-12-11) reports cane crushed (855-1,322 LMT) and sugar produced (81-137 LMT) and average SUGAR recovery of 11.07-11.30% for 2020-21 to 2024-25. It has NO molasses production or molasses-recovery row. The 4.0% (range 3.8-4.5%) therefore remains UNVERIFIED against the Commissionerate dataset. Only bracket available: ISMA all-India molasses/cane 4.97-5.09% (2021-22, 2022-23), including B-heavy, a national upper bound. The S2 warning is kept open; the sensitivity range covers 3.8-4.5% only, so an actual recovery near 5% lies outside it.

## D-34 (2026-12-11) S3 calibration, and NMMC/PMC rows
- S3 calibration: the old comparison set modelled cooling water (174 KLD) against Amazon Thane's 10 KLD POTABLE declaration (ratio 17.4). That compares a cooling quantity with a domestic supply. Also the facility-basis 422 MW was not converted to IT load in the calibration step (it was in the capacity path); both fixed. Comparator is now declared potable + treated sewage (10 + 115 = 125 KLD, Amazon statement); potable-only and the 12 MLD TMC treated-sewage allocation are reported as separate ratios, not scored. The review now also warns that calibration rests on ONE facility, so passing it is a single-point check, not validation.
- NMMC: the Navi Mumbai aggregate rows (AGG-OP-NAVIMUMBAI-THANE, AGG-PIPE-THANE) now sit in cluster "Navi Mumbai / Panvel / Taloja" (config maps it to NMMC); Amazon Balkum stays with TMC. NMMC row: supply 402 MLD, researcher-supplied (capacity 450 MLD). Primary document not located; press gives 450 and ~480 MLD. Demand left blank.
- PMC: press row replaced by researcher-supplied ESR figures: net supply 1,110.18 MLD (used as supply), gross lifted 1,631.84 MLD (not a demand figure), STP capacity 477 MLD at 9 plants. ESR edition not identified. Demand blank.
- With demand blank the deficit test cannot run, so these two cities cannot be hotspots under the deficit rule. dc_isr now also writes isr_only_<threshold> columns (ISR above threshold regardless of deficit) so the exposure is still visible. demand_mld is optional in the municipal schema.
