<!-- DRAFT v0.1, 11 Dec 2026. Every number below is taken from results/numbers.json, results/tables/table1-6.csv, outputs/S3-S6 or docs/decisions_log.md as refreshed on 11 Dec 2026. Items marked [TO VERIFY] or [PLACEHOLDER] must be resolved before submission. Target journal: Journal of Hydrology: Regional Studies. -->

# Water demand under dual pressure: matched-scale stress from ethanol blending and data-centre expansion in Maharashtra, India, 2025–2035

**[Author names and affiliations: PLACEHOLDER]**
**Corresponding author: [PLACEHOLDER]**

## Highlights

- District-scale ethanol and data-centre water demand are compared in one framework
- By 2035 ethanol blending adds far more water demand than data centres do
- Groundwater hotspots appear only in Ahmednagar, Solapur and Jalgaon
- No district shows both an ethanol and a data-centre hotspot in 432 scenarios
- Molasses allocation and the high data-centre pathway drive most uncertainty

## Abstract

Ethanol blending and data-centre growth are both expanding rapidly in Maharashtra, India, and both are being debated as new claims on scarce water. We estimate incremental water demand from each sector for 2030 and 2035 and test where it exceeds local supply, using a district-scale framework with sector-specific supply denominators. Ethanol is accounted in separate framings (allocated, diversion, net-new and zero-diversion); data-centre water is split into direct cooling and indirect power-generation water. Under a 27–30% blend scenario with a cane-heavy feedstock mix, allocated crop and process water rises by 1,667 million m³ per year in 2030 and 2,218 million m³ in 2035, whereas a grain-pivot mix lowers it. Process water alone is 2.7–3.8 million m³ per year. Direct data-centre demand reaches 21.7 MLD (2030) and 59.1 MLD (2035) in the high scenario, with indirect water of 224 and 441 MLD. Groundwater ratios flag Ahmednagar, Solapur and Jalgaon under cane-heavy and current-mix feedstocks and none under grain-pivot or zero-diversion mixes. No municipal deficit-test hotspot arises; Navi Mumbai's supply ratio reaches 8.0% in the high 2035 case, but its deficit is undocumented. Overlap between sectors is zero in all 432 combinations. Molasses allocation (total-order Sobol index 0.60) and the high 2030 data-centre pathway (0.74) dominate uncertainty. Irrigation inputs are state-level proxies, so net-new ethanol demand is not estimated.

## Keywords

ethanol blending; data centres; water stress; groundwater; spatial decoupling; Maharashtra

## Graphical abstract caption

Spatial overlap of ethanol and data-centre water-stress hotspots across Maharashtra's 36 districts (Fig. 7). Ethanol hotspots sit in the inland groundwater-stressed sugar belt (Ahmednagar, Solapur, Jalgaon); data-centre exposure sits in the Mumbai Metropolitan Region and Pune. No district appears in both sets.

---

## 1. Introduction

Water-demand projections for new industries are usually made one sector at a time. Two sectors are now expanding in Maharashtra at the same time and are both accused, in public debate, of competing with farmers and households for water: the ethanol programme that lifted national blending to 20% in the 2025–26 supply year, years ahead of its 2030 target ([PIB 2026](https://static.pib.gov.in/WriteReadData/specificdocs/documents/2026/jul/doc202675912001.pdf)), and the data-centre build-out that the state is courting as the core of its digital economy. A third user must be stated first. Irrigated agriculture dwarfs both. In the 2025 national groundwater compilation, Maharashtra's annual extraction is 16,570 million m³ (Mm³), of which 15,127 Mm³ (91%) is for irrigation, 1,399 Mm³ for domestic use and 45 Mm³ for industry (CGWB 2025, district table for Maharashtra). Any assessment of ethanol or data-centre water has to be read against that background, and our results are framed that way throughout.

Even so, the question that matters for policy is not the statewide total but where and when a new demand falls on a supply that is already under strain. Ethanol is a land-based demand. Its water is mostly the irrigation of sugarcane, maize and rice, and it lands on the districts that grow and distil them. Data-centre water is an urban industrial demand. Direct cooling water is drawn from municipal or industrial supply in a few city clusters, and indirect water is consumed upstream at power plants. The two geographies are different, and the two stress measures that apply to them, groundwater headroom for crops and municipal supply for cooling, are different too. Comparing them requires a matched-scale framework in which each sector's increment is divided by the supply that actually serves it.

The existing literature covers the pieces separately. India-wide land-use modelling of the E20 policy finds large resource trade-offs, with molasses-based ethanol pressing hard on water through the demands of sugarcane ([Jha et al. 2026](https://doi.org/10.1371/journal.pone.0351419); not read in full). Work on Maharashtra's sugar industry links cane expansion in low-rainfall areas to groundwater depletion ([Lee et al. 2020](https://doi.org/10.1088/1748-9326/ab9925); not read in full). For data centres, the spatially explicit direct-plus-indirect water footprint of US facilities is the methodological anchor ([Siddik et al. 2021](https://doi.org/10.1088/1748-9326/abfba1); not read in full), and a 2026 global map locates about a quarter of 9,347 facilities in basins with at least one month of water gap and identifies whether cities or agriculture are the main competing user ([Rosa et al. 2026](https://doi.org/10.1021/acs.est.6c08088); not read in full). For India, data-centre water figures come from white papers (CEEW–Systemiq 2026; TERI–Grundfos 2026) rather than peer-reviewed studies. In a search on 6 December 2026 we found no peer-reviewed study that assesses ethanol and data-centre water demand together, for India or for any Indian state (docs/novelty_check.md; Scopus and Web of Science searches are still to be run). To our knowledge this is the first sub-state joint assessment of the two sectors in India.

We ask four research questions.

- **RQ1.** How much incremental water demand does ethanol blending create in Maharashtra in 2030 and 2035, by district, under alternative accounting framings and feedstock mixes?
- **RQ2.** How much direct (cooling) and indirect (power-generation) water do data centres add over the same period under low, mid and high capacity pathways?
- **RQ3.** Where does each increment exceed a stated share of the local supply that serves it, in a normal year (2024), the 2026 drought and the 2015–16 drought?
- **RQ4.** Do the ethanol and data-centre hotspots coincide, and which assumptions control the answer?

We state four hypotheses before presenting results.

- **H1.** By 2035, ethanol's incremental water demand exceeds that of data centres by at least one order of magnitude.
- **H2.** Ethanol hotspots are confined to groundwater-stressed inland districts and are sensitive to the feedstock mix.
- **H3.** Data-centre stress is concentrated in the coastal and Pune clusters and is a municipal-supply problem, not a groundwater one.
- **H4.** The two sets of hotspots do not overlap spatially.

## 2. Study area and policy context

### 2.1 Hydrological setting

Maharashtra has 36 districts and 358 talukas. Its water geography is split. The Konkan coast (Thane, Raigad, Palghar and the Mumbai districts) is high-rainfall and drains westward in short rivers; its municipal supply depends on a handful of impounding reservoirs, such as Morbe Dam for Navi Mumbai. The interior is rain-shadowed and drains east through the Krishna, Bhima and Godavari basins. This inland belt contains the state's irrigated sugarcane and its sugar-mill distilleries, and several of its districts are groundwater-stressed. In the district-aggregated CGWB 2025 assessment, 31 districts are classed safe and five (Ahmednagar, Amravati, Buldhana, Jalgaon and Solapur) semi-critical; statewide, extraction is 51.8% of the 31,994 Mm³ annually extractable resource. Aggregation hides local stress: the taluka-level assessment lists five critical and seven over-exploited units (Section 7).

Surface storage is tracked by six Water Resources Department (WRD) regions. On 15 October 2024, live storage as a fraction of design live capacity ranged from 0.78 (Aurangabad region) to 0.94 (Konkan). On 15 October 2026 it ranged from 0.42 in the Aurangabad (Marathwada) region and 0.60 in Amravati to 0.89 in Konkan and 0.82 in Pune.

### 2.2 Stress years

We evaluate three stress years. 2024 is the normal reference. 2026 is the current drought: the Relief and Rehabilitation Department declared drought in 265 talukas on 25 September 2026 and widened the list on 14 October 2026 to 305, corrected by a corrigendum to 304 (Khanapur-Vita counted once). Under our district rule, a district is drought-flagged if at least one taluka is declared, which flags 33 of the 36 districts (Mumbai, Mumbai Suburban and Thane are not on the list). 2015–16 is the historical robustness case, defined from IMD rainfall: a district is flagged when June–September rainfall is at least 20% below its 2010–2025 mean, which flags 24 districts (largest departures: Kolhapur −56%, Beed and Dharashiv −51%, Latur −49%). The 2024 and 2015–16 flags are derived, not declared (D-31).

### 2.2a Data sources

Climate inputs are IMD gridded temperature and rainfall (2010–2025). Crop area and production are the Directorate of Economics and Statistics district series for 2010–11 to 2022–23. Groundwater is the CGWB 2025 national compilation. Reservoir storage comes from WRD regional bulletins for 15 October of 2023–2026. Sugar-sector statistics are from the Sugar Commissionerate (2020–21 to 2024–25), and net-irrigated shares by district are from the state's Districtwise Selected Indicators 2022–23. Data-centre capacity is from broker market reports and facility disclosures. Each file is listed with its source, date and hash in `data_log.csv`.

### 2.3 Ethanol policy

India's ethanol programme has moved from low single-digit blending in the early 2010s to 20% blending in 2025–26 ([PIB 2026](https://static.pib.gov.in/WriteReadData/specificdocs/documents/2026/jul/doc202675912001.pdf)). Feedstock has shifted from cane juice and B-heavy molasses toward C-heavy molasses and grains. For the 2026–27 supply year (November 2026–October 2027), a DFPD letter and oil-marketing-company tender of 16 October 2026 reportedly set sugar diversion to zero [TO VERIFY: the letter and tender text were not opened]. We encode this as the `zero_diversion` feedstock scenario. Maharashtra holds a large share of national distillery capacity; a state-allocated figure of 396 crore litres per year (PIB, 30 June 2025) is the capacity base used here (D-23).

### 2.4 Data-centre policy

The state's data-centre framework sits inside the Maharashtra IT/ITES Policy 2023 (GR of 27 June 2023). A GR of 9 October 2024 (No. MATANDHO-2024/C.R.138/Industry-2) added incentives for Integrated Green Data Centre Parks, initially three; a GR of 9 June 2026 raised the number to 20 and extended the scheme statewide (press reports; GR texts not opened [TO VERIFY]). The state has stated an aim of 5.7 GW by 2032 (a statement attributed to Kaustubh Dhavse, reported by Swarajya on 3 September 2026; not a gazetted target, and the IT versus facility basis is not stated). A 17-member committee chaired by Dr Anil Kakodkar was constituted by a GR issued on 12 October 2026 and has three months to report; it follows calling-attention motions in the Legislative Council (IANS report, 13 October 2026 [link to add]). Section 6 returns to these measures.

## 3. Methodology

### 3.1 Matched-scale framework

The pipeline has eight stages (S0 configuration check, S1 ingestion, S2 ethanol demand, S3 data-centre demand, S4 supply, S5 stress and hotspots, S6 uncertainty, S7 outputs), each with automatic checks and a recorded sign-off. All raw files are logged with SHA-256 hashes, and every table row carries a source identifier that must match a logged file. Parameter decisions are recorded as D-01 to D-34. The unifying quantity is the incremental supply ratio (ISR):

ISR = incremental water demand / water supply available to the sector that creates it.

For ethanol the incremental demand is split between groundwater and surface water by an irrigation-source share, and each part is divided by its own supply (groundwater headroom, i.e. extractable resource minus current extraction; or live reservoir storage in the district's WRD region). For data centres, direct demand is divided by the supply of the municipality that serves the cluster. A hotspot requires both an ISR at or above a threshold and a stressed denominator: for groundwater, a district classed semi-critical or worse; for surface water, a storage criterion; for municipal supply, a documented deficit (demand above supply). The primary threshold is 5%, with 2.5% and 10% as robustness checks (pre-registered).

### 3.2 Ethanol water demand

Ethanol output in 2025 is allocated to districts using distillery capacity. Because a plant-level inventory was not obtainable, the distillery table is a top-down allocation of state capacity (marked `[ALLOCATED]`; D-23). Operating days are 330 (300–330) and utilisation 0.73 (0.66–0.85) (D-24). Future volume scales with the blend: 27% in 2030 and 30% in 2035 in the `higher_blend` scenario, against a 20% hold in `e20_hold`. Four feedstock mixes are tested: `current_mix`, `cane_heavy` (40% molasses, 45% cane juice, 15% grain), `grain_pivot` (40% molasses, 10% juice, 45% kharif maize, 5% FCI rice) and `zero_diversion` (45% molasses, no juice, 40% maize, 10% damaged foodgrains, 5% FCI rice).

Water is accounted in framings that are never added together.

- **Allocated:** the crop blue water attributable to the ethanol feedstock volume, by economic allocation between sugar and molasses (molasses factor 0.109; D-02).
- **Diversion:** the change in crop water caused only by shifting cane from sugar to ethanol.
- **Net-new:** water for irrigated area added after the 2018 policy, estimated against the 2010–2017 trend. This framing is not estimated here, because irrigated area is a fixed state-level share of crop area (Section 7); the tables report it as zero and the text calls it not estimated.
- **Zero-diversion** is a feedstock scenario evaluated under the first three framings.

Crop blue water is the net irrigation requirement from FAO-56 crop coefficients, Hargreaves reference evapotranspiration from IMD temperature grids, and effective rainfall, without an irrigation-efficiency adjustment so that it measures consumptive use (D-13). Molasses ethanol is 0.040 t molasses per tonne of cane (0.038–0.045) times 225 L per tonne of C-heavy molasses (NITI Aayog and MoPNG 2021). A small-denominator guard assigns the producer-weighted irrigated-area-to-production ratio to districts with under 3,000 t of cane (Thane, Chandrapur and Ratnagiri) so that trivial cane areas cannot produce implausible water footprints (D-33). Process water, the distillery's own freshwater at 4.0 L per litre of ethanol (2.5–6.5), is a separate layer and never summed into crop water (D-24).

### 3.3 Data-centre water demand

Capacity is expressed as IT load. Facility-basis figures are converted with a power usage effectiveness (PUE) of 1.56 (1.40–1.61; Uptime Institute 2024). The operating stock of about 1.03 GW is extended along three pathways: low adds capacity under construction; mid adds allotted capacity; high adds capacity needed to reach a target path of 4.36 GW (2030) and 7.59 GW (2035) of IT load, each tier scaled by a realisation rate. Direct water is IT energy times water-usage effectiveness (WUE) by cooling type: closed-loop air-cooled, hybrid (0.95–1.13 L/kWh, a fleet-blend proxy) and evaporative (1.41–2.06 L/kWh), with a cooling mix that evolves from 2025 to 2035. Load factor is a Sobol factor. Indirect water is facility energy times the electricity water-intensity factor (EWIF, 1.73–2.80 L/kWh) after renewable offsets, reported with low and high bounds and not as a Sobol factor (D-08). Indirect water is estimated at state level; it is not located at generation basins because no power-plant table was available (S3 note), so it enters no district ISR.

A calibration check compares modelled with declared water at facilities that disclose it. Only one facility does (Amazon, Thane): modelled 112 KLD (at 270.5 MW IT, converted from 422 MW facility load) against 125 KLD declared (10 KLD potable plus 115 KLD treated sewage), a ratio of 0.89. The check is a single-point comparison and not a validation (D-34).

### 3.4 Supply matching

Groundwater supply is district headroom from the CGWB 2025 compilation, derived from the published district table. Surface water is live storage on 15 October of each stress year (nearest report within ±10 days) by WRD region. No 15 October 2015 regional report was found, so surface-water ISR is not computed for 2015–16; the groundwater, drought and municipal layers still run (D-32). Municipal supply is entered for four cities: BMC (2024: supply 3,975, demand 4,664 MLD), TMC (2026: 590 and 630 MLD), PMC (net supply 1,110.18 MLD; no demand figure) and NMMC (402 MLD; no demand figure). The latest year available is used where a stress year has no entry. The irrigation-source share is the state value (groundwater 66.7% of irrigated area, from the Land Use Statistics source table) applied to every district (D-30).

### 3.5 Quality control

Each stage writes an automatic review (known-value tests, range checks, monotonicity checks and coverage checks) and the pipeline stops when a review fails. Stage sign-offs were recorded by the analysis assistant under a delegation from the researcher on 7 December 2026 (D-15) and have not been independently reviewed; the human review questions in each stage report remain open for the authors to answer before submission. Unit tests and a synthetic-fixture run of the full pipeline were passed before the real data were loaded. Two warnings remain open in the final run: the unverified molasses recovery, and the single-facility calibration.

### 3.6 Stress-year handling and what a hotspot means

A stress year changes three things: the storage snapshot used for surface water, the drought flag attached to each district, and the municipal row used for data centres when one is available for that year. It does not change the climate inputs, which are 2010–2025 monthly means, nor the groundwater table, which is a single 2025 assessment. A hotspot is therefore a statement about the ratio of a scenario increment to a baseline supply, in a district whose baseline is already classified stressed. It is not a prediction that the district will run short, and it is not a forecast of impacts on farmers or households. The measure answers a narrower question: which districts would carry the largest additional claim, relative to what is left, under each scenario.

### 3.7 Uncertainty and sensitivity

A Latin hypercube sample of 5,000 draws propagates parameter ranges to the 2030 outputs. Sobol first-order and total-order indices use a base sample of 512, with a half-sample check. The ethanol factors are the crop-coefficient scale, molasses allocation, molasses yield and the yields of the other feedstocks; the data-centre factors are WUE by cooling type, load factor and the realisation rates of each tier.

## 4. Results

### 4.1 Ethanol water demand (RQ1)

Table 1 and Fig. 2 give incremental demand relative to 2025 by framing. The 2025 allocated baseline under the `higher_blend` and `current_mix` combination is 3,294 Mm³ per year, so increments are on a base already in use.

Under holding the blend at 20%, incremental demand depends only on feedstock. A `current_mix` hold adds nothing by construction. A cane-heavy hold adds 381 Mm³ per year in the allocated framing, while a `grain_pivot` hold subtracts 1,188 Mm³ and a `zero_diversion` hold subtracts 1,462 Mm³, because moving molasses and juice volume to grain and surplus rice removes allocated cane water.

Raising the blend to 27% in 2030 and 30% in 2035 changes the picture. Allocated demand rises by 1,667 Mm³ per year in 2030 and 2,218 Mm³ in 2035 under `cane_heavy`, and by 1,153 and 1,647 Mm³ under `current_mix`. Under `grain_pivot` the allocated change is −451 and −135 Mm³, and under `zero_diversion` −822 and −547 Mm³. The sign reverses because the feedstock shift removes more cane water than the added blend requires.

The other framings tell a different story. The diversion framing, which counts only water caused by moving cane from sugar to ethanol, is near zero under `cane_heavy` (−1.0 Mm³ in 2030, 1.8 in 2035) and small under `current_mix` (9.3 and 13.2), `grain_pivot` (68.8 and 79.4) and `zero_diversion` (58.2 and 67.6). The diversion-opportunity quantity, the cane water that a juice-heavy mix would divert, is 2,813 and 3,126 Mm³ under `cane_heavy`. Rice and damaged-foodgrain embedded water is reported separately: FCI rice adds 88.0 and 97.8 Mm³ under `cane_heavy` and 146.7 and 163.0 Mm³ under `grain_pivot` and `zero_diversion`; damaged foodgrains add 330.1 and 366.8 Mm³ under `zero_diversion`. Process water, kept apart from crop water, is 2.7 Mm³ in 2030 and 3.8 Mm³ in 2035 under the higher blend, for incremental ethanol output of 915 and 1,307 million litres.

These numbers do not include net-new demand. Because irrigated area is a fixed share of crop area, the post-2018 irrigation expansion that the net-new framing is designed to isolate cannot be estimated, and the net-new column is reported as zero.

Table 1 values are deterministic mid-parameter results. The Monte Carlo distribution for the `higher_blend`, `current_mix`, allocated case in 2030 has a median of 1,106 Mm³ and a 5th–95th percentile range of 950–1,269 Mm³, against a deterministic value of 1,153 Mm³.

### 4.2 Data-centre water demand (RQ2)

Fig. 3 and Table 2 show the pathways. Direct incremental demand is 1.35 MLD in 2030 and 2.70 MLD in 2035 under both the low and mid scenarios, which differ only by capacity tiers whose water adds nothing at these realisation rates. The high scenario reaches 21.7 MLD in 2030 and 59.1 MLD in 2035. Over the same years, indirect water is 76 MLD (bounds 25–95) under low and mid, and 224 MLD (74–282) in 2030 and 441 MLD (146–554) in 2035 under high. Thus the high scenario in 2035 requires about 500 MLD of direct plus indirect water (182 Mm³ per year), of which 59 MLD (21.6 Mm³ per year) is drawn at the site. The Monte Carlo range for high-scenario direct demand in 2030 is 18.7–32.4 MLD (median 24.3, deterministic 21.7).

### 4.3 Ethanol stress and hotspots (RQ3)

Table 3 and Figs 4, 5 and 5b give hotspot counts. Under the 5% threshold and the `higher_blend` scenario in 2035 (allocated framing), `cane_heavy` produces three ethanol hotspots, `current_mix` two, and `grain_pivot` and `zero_diversion` none. The districts are Ahmednagar (Ahilyanagar), Solapur and Jalgaon under `cane_heavy`, and Ahmednagar and Solapur under `current_mix`. Under the 20% hold, only `cane_heavy` creates a hotspot (one district at the 5% threshold). The diversion framing creates none: the largest groundwater ISR in that framing is 1.7%.

Groundwater ISRs in the hotspot districts are large. Under `higher_blend` and `cane_heavy` in 2035, incremental allocated water is 307 Mm³ in Solapur (ISR 0.52 of its 394 Mm³ groundwater headroom), 252 Mm³ in Ahmednagar (0.47 of 356 Mm³) and 79 Mm³ in Jalgaon (0.18 of 299 Mm³). Under `current_mix` the ratios are 0.47, 0.42 and 0.04, which is why Jalgaon drops out at the 5% threshold but stays in at 2.5%. Surface-water ISRs in these districts are below 2%. All three hotspots are semi-critical districts, which is the stressed-denominator condition. Only five districts can be flagged at all under district aggregation, and of those only these three have material ethanol increments.

The result is robust to the threshold in sign but not in count. At the 2.5% threshold, `higher_blend` in 2035 gives three hotspots under `cane_heavy`, three under `current_mix` and one under `grain_pivot`, with none under `zero_diversion`; at 10% it gives three, two, zero and zero. Under the 20% hold the counts are three, zero, zero and zero at 2.5% and one, zero, zero and zero at 5%, with none at 10%.

Hotspot sets are the same in 2024, 2026 and 2015–16. The drought status enters the hotspot calculation only through the surface-water criterion, and groundwater drives these hotspots. Fig. 4 therefore shows the same flagged districts in the normal and drought years. Surface storage is poorer in 2026 than 2024 (Aurangabad region 0.42 against 0.78), but that does not push any district over the threshold given the surface share of the increment. In the `higher_blend`, `cane_heavy`, 2035, allocated case, 19 districts are surface-water stressed in 2026 (for example Akola, Amravati, Aurangabad, Bhandara, Beed, Buldhana and Chandrapur) against none in 2024, but the largest surface-water ISR is 1.8% (Ahmednagar), so none crosses 5%. The drought flag is true for 33 districts in 2026 and 24 in 2015–16. In this framework drought therefore changes the stress label of districts and the denominator for surface water, but not the hotspot list, because the surface share of each increment is only a third of a number that is already small against reservoir storage. A reader should not take this as evidence that drought is unimportant for ethanol: the drought year affects the crop water requirement itself (through lower effective rainfall), and the climate inputs in this run are multi-year means and not year-specific weather.

### 4.4 Data-centre stress (RQ3)

Table 4 gives municipal ISRs for the four cities. In the high scenario in 2035 (2026 stress year), incremental direct demand is 32.0 MLD for the Navi Mumbai–Panvel–Taloja cluster (NMMC supply 402 MLD, ISR 7.96%), 10.2 MLD for Mumbai (BMC, 0.26%), 8.8 MLD for Pune (PMC, 0.79%) and 8.2 MLD for Thane (TMC, 1.39%). In 2030 the high-scenario ratios are 2.92% (NMMC), 0.09% (BMC), 0.29% (PMC) and 0.50% (TMC). Under low and mid scenarios no city exceeds 0.5%.

No city is a hotspot under the deficit rule. BMC and TMC have documented deficits (689 and 40 MLD) but ISRs well below 5%. NMMC and PMC have no demand figure, so the deficit test cannot be run; the supply ratio alone, which we report in a separate column that ignores the deficit test, exceeds 2.5% for NMMC in 2030 and 5% in 2035 in the high scenario. We therefore cannot say that the Navi Mumbai cluster is a hotspot. We can say that its direct demand is a larger fraction of its supply than any other cluster's, and that the missing piece is a documented demand figure. The 2015–16 results reuse the latest municipal year because municipal data are not year-specific.

An earlier version of this analysis placed all Thane–Belapur aggregate capacity on Thane's municipal supply and found Thane a sole hotspot at 6.8%. Assigning the belt to Navi Mumbai instead removes that result (D-34). The belt's facilities sit largely in Navi Mumbai and the adjoining industrial estates, which may be served by NMMC or by MIDC, so the mapping to NMMC is a modelling choice and not an established fact. We report both because the sensitivity of the municipal result to cluster-to-city mapping is itself a finding: the mapping, not the physical increment, determined which city appeared stressed. The 6.8% figure comes from the earlier mapping and has not been re-run under the current inputs.

### 4.5 Overlap (RQ4)

Table 5 and Fig. 7 test whether any district appears in both hotspot sets. Across all 432 combinations of stress year, data-centre scenario, ethanol demand and feedstock scenario, and framing, the overlap is zero. This is partly structural. Ethanol hotspots are in Ahmednagar, Solapur and Jalgaon. The data-centre clusters are in Mumbai Suburban, Thane, Pune and the Navi Mumbai belt, and no data-centre cluster is flagged under the deficit rule. Even the supply-ratio-only exposure of the Navi Mumbai cluster is in a different part of the state. Pune hosts a data-centre cluster and receives 188 Mm³ of incremental ethanol-allocated water under the cane-heavy 2035 case, but neither exceeds its threshold there: Pune is not groundwater-stressed at district resolution and its municipal ratio is 0.79%.

### 4.6 Sources of uncertainty (RQ4)

Fig. 6 gives Sobol indices for 2030. For ethanol (higher blend, current mix, allocated), molasses allocation has first-order and total-order indices of 0.60, followed by the crop-coefficient scale (0.23) and molasses yield (0.18). Yields of cane juice, maize, FCI rice and damaged foodgrains have zero indices because they are not active in this feedstock mix. For data centres, the realisation rate of the high-scenario extra capacity in 2030 has a total-order index of 0.74, load factor 0.20, evaporative WUE 0.04 and the other WUE factors under 0.02. The data-centre result is therefore governed by how much capacity is built, not by how it is cooled.

## 5. Discussion

### 5.1 Magnitudes against the background of agriculture

Ethanol's allocated increment in 2035 under the cane-heavy mix (2,218 Mm³) is 12 times the total direct plus indirect data-centre water in the high scenario (182 Mm³), and about 100 times the direct data-centre water (21.6 Mm³). H1 is supported at the level of crop-water totals in the unfavourable ethanol mixes. It is not supported where feedstock changes reduce allocated demand. The comparison is also across incommensurable measures: ethanol's figure is crop blue water, a consumptive use of irrigation spread over a whole crop cycle, whereas data-centre water is withdrawn from municipal supply. For scale, statewide groundwater extraction is 16,570 Mm³ and irrigation takes 91% of it. Ethanol's 2035 increment equals 13% of total extraction if it were all groundwater, which at the assumed 66.7% groundwater share it is not. By the same arithmetic the high-scenario data-centre water in 2035 is about 1.1% of extraction. Neither sector changes the agricultural dominance of water use; what changes is where the marginal pressure falls.

### 5.2 Comparison with earlier work

Jha et al. (2026) find, for India as a whole, that molasses-derived ethanol is resource-intensive while juice-derived ethanol requires less water and fertiliser, and they report a large rise in agricultural water use by 2030 across scenarios. Our allocated framing shows the same pattern in the sign and size of the cane-heavy and current-mix increments, and our diversion framing shows why the conclusion depends on accounting: when only the water caused by diverting cane is counted, the increment is small. We have read only the abstract and record of Jha et al., so a quantitative comparison with their 21–118% range [TO VERIFY from the full text] is deferred.

Siddik et al. (2021) show for the United States that indirect water at power plants is the larger share of data centres' footprint (about 75% in their study, as summarised in press coverage; not read in full). Our result has the same structure, with indirect demand exceeding direct demand by an order of magnitude in the high scenario (441 MLD against 59 MLD in 2035), but our indirect estimate is a state aggregate and is not located in generation basins. Rosa et al. (2026) report that municipal use is the largest competing user near 41% of data centres and irrigation near 28%. Maharashtra's clusters are of the first type, and our results are consistent with that profile in that data-centre exposure is municipal, while ethanol's is agricultural.

CEEW–Systemiq (2026) give national capacity (about 1.5 GW in mid-2025 rising to 4.5–6.5 GW by 2030) but no figures for Maharashtra, so they could not supply the state pipeline; we use broker city shares instead (D-25). TERI–Grundfos (December 2026) report WUE ranges by cooling type, with evaporative cooling at 1.2–2.0 L/kWh; our evaporative range of 1.41–2.06 is similar in its mid-point but is approved by the researcher from an operator figure and is not drawn from that paper. The white paper's own provenance for these ranges is unclear (a commercial source, with the per-type ranges unsourced), and we treat it as context and not as a parameter source.

### 5.3 Spatial decoupling

The three demands we study fall in three different places. Ethanol stress is inland and groundwater-driven; it sits in the sugar belt of the Krishna–Bhima basin (Ahmednagar, Solapur) and in the Tapi basin (Jalgaon). Data-centre direct demand falls on coastal municipal systems and on Pune. Indirect data-centre water falls at power plants, whose location we cannot map but which are generally not in the coastal clusters. This is a decoupling in three senses: of geography, of water source and of governing institution (groundwater regulation and canal command, municipal corporations, and the power utilities). H3 is partly supported: data-centre exposure is municipal and urban, but we find no deficit-test hotspot, only a supply-ratio exposure in Navi Mumbai. H4 is supported in that no district appears in both sets, but the result depends on a definition of the hotspot that excludes cities whose deficit is undocumented, and on groundwater resolution that hides taluka-level stress. Decoupling in geography does not mean decoupling in politics: the same drought season in which 304 talukas were declared drought-affected saw a state-level debate over the water claimed by data centres, and a state proposal for a dedicated water subsidiary to supply treated wastewater to industries and data centres (reported 20 November 2026) [TO VERIFY: primary report not opened].

### 5.4 What would change the conclusions

Four inputs could change the hotspot list. First, taluka-level groundwater: if the five critical and seven over-exploited units sit in districts we classify as safe, such as Satara, Pune or Sangli, where cane-heavy increments of 148, 188 and 177 Mm³ are not flagged here, they could become hotspots. Second, district-specific groundwater shares: a district with a canal-fed cane crop and a lower groundwater share would have a smaller groundwater ISR than we compute. Third, a documented demand for Navi Mumbai and Pune would decide whether the supply ratios become hotspots. Fourth, a measured molasses recovery near 5% would raise the ethanol increment beyond our sampled range. None of these affects the sign of the feedstock result, which depends on how the framings are defined and not on the district inputs.

### 5.5 Research agenda

The immediate gaps are all data gaps: district-by-crop irrigated area and irrigation source (so the net-new framing can be estimated), taluka-level groundwater (to remove the aggregation), power-plant locations (to place indirect water), documented municipal demand for the four cities, an October 2015 regional storage report, and cooling-water declarations from more than one data centre. A Scopus and Web of Science search for prior joint studies should be run before submission, as the novelty claim rests on web searches alone.

## 6. Policy implications and case box

### 6.1 Implications

First, the policy lever that matters most for ethanol is feedstock, not blend. Holding the blend at 20% while shifting feedstock to grain or surplus rice lowers allocated crop water, while raising it to 27–30% on a cane-heavy base increases it by 1,667–2,218 Mm³. The 2026–27 zero-diversion rule, if it persists, is the better water outcome in our scenarios; it also moves demand to maize and rice whose water cost must be tracked (the embedded water of FCI rice and damaged foodgrains is reported separately here for that reason). Second, ethanol approvals in Ahmednagar, Solapur and Jalgaon should be conditioned on groundwater headroom, since those districts alone cross the 5% threshold. Third, for data centres the central need is disclosure. At present, one facility in our database declares water use. Cooling-water source, volume and cooling type should be a condition of environmental clearance and should be published. Fourth, municipal denominators for Navi Mumbai and Pune need to be documented: the two cities where the data-centre ratio is highest have no published demand figure in our data.

### 6.2 Case box: Thane's disclosure gap

**Box 1. Amazon, Balkum (Thane): three numbers that cannot be reconciled.**
Amazon's published description of its planned Balkum campus gives a water requirement of 125 KLD, made up of 10 KLD potable and 115 KLD treated sewage, with closed-loop cooling. Civic reports of the same project cite a 12 MLD treated-sewage allocation, which is 96 times larger. The city's supply deficit is reported at 40 MLD (30 MLD in an earlier account; 53 MLD in a CEEW/TMC reuse plan of January 2025). Our model puts cooling and associated water for a 270.5 MW IT load (422 MW at facility level, 2030 horizon, announced) at about 112 KLD, 0.89 of the declared total and 0.9% of the 12 MLD allocation. Three readings are possible: the allocation is a design ceiling, not an expected draw; the declaration describes first-phase use; or the allocation includes uses that the declaration omits. The record cannot distinguish them. Treated sewage is a resource that other users can also claim, and the 12 MLD allocation and the 30–40 MLD deficit are in the same units, which is why disclosure of actual draw by source matters more here than a modelled average.
Policy track. The Kakodkar committee was constituted by GR of 12 October 2026 with three months to report; on 22 October the opposition legislator Aaditya Thackeray asked the Chief Minister to stay the Balkum project until it does (press reports, 22 October 2026 [citation to add]). On 9 December 2026, the Industries Minister told the Legislative Council during the winter session that treated water would be made mandatory for data centres and that projects would be approved only after meeting water, electricity and environmental norms (UNI report, 9 December 2026; seen only as a paywalled teaser [citation to add]). We have not been able to confirm that new clearances are on hold pending the committee's report, that municipal and MIDC freshwater is restricted to drinking use, or that desalinated water is mandated as an alternative [TO VERIFY: primary report or Council record for these three points before this box is submitted].

### 6.3 Reading the results for decision makers

The results support three cautious statements and no more. First, feedstock decisions made in the ethanol programme matter more for regional water than the blend ratio does, and the same blend can raise or lower allocated crop water by more than 1,000 Mm³ per year depending on the mix. Second, the data-centre water problem in Maharashtra, as far as these data can show, is a problem of cities and of disclosure, not of aggregate volume: the high pathway adds at most about 500 MLD of direct plus indirect water in 2035, and only about 59 MLD of it is drawn at the site. Third, nothing here supports treating the two sectors as a single hotspot problem. They stress different places, different sources and different regulators, and a joint approach is warranted for monitoring and data, not for allocation rules.

What the results cannot support is a ranking of districts for regulation. District-resolution groundwater, a state-level groundwater share and an allocated distillery table are too coarse for that. The district names that cross the threshold should be read as the places where a taluka-level and plant-level assessment should start.

## 7. Limitations

The following limits are logged in the decisions log (D-23 to D-34), and all of them condition the results.

1. **Distillery inventory is top-down.** The distillery table allocates the state's 396 crore litre capacity to districts and is marked `[ALLOCATED]` (D-23). District ethanol increments are therefore proportional to allocated capacity and not to plant data. Plant-level PARIVESH records were not used.
2. **Irrigation inputs are state-level proxies.** District-by-crop irrigated area was not accessible (a paid dataset), so irrigated area is crop area times a state fraction scaled by each district's net-irrigated share, and groundwater share is the state value of 66.7% for every district (D-29, D-30). The net-new framing cannot be estimated and is reported as zero. Hotspot ISRs depend directly on the groundwater share, and the 66.7% applied to every district may overstate it in canal-irrigated districts such as Kolhapur and understate it in Solapur. The state fractions behind this proxy were read through a document summary and need to be checked against the source tables [TO VERIFY].
3. **Groundwater is aggregated to district.** Taluka-level data were not available. The aggregation hides the five critical and seven over-exploited assessment units listed in CGWB 2025 and limits the possible ethanol and data-centre hotspots to the five semi-critical districts (D-28). A taluka-level analysis could flag districts that we classify as safe.
4. **No October 2015 storage report.** The 2015–16 case has no surface-water ISR (D-32).
5. **Drought flags are rules, not declarations, in two of three years.** 2026 uses the GR with an any-taluka rule that flags 33 districts, including some with one to three declared talukas; 2024 and 2015–16 use an IMD departure threshold of −20% (D-31). A share-of-talukas sensitivity has not yet been run.
6. **Municipal data are thin and mixed in vintage.** BMC is 2024; TMC, PMC and NMMC are 2026. PMC and NMMC figures were supplied by the researcher from documents we could not locate (a PMC Environmental Status Report; an NMMC/Morbe supply figure), and NMMC press reports give 450 and 480 MLD against the 402 MLD used. No demand figure exists for either, so the deficit test cannot run for them (D-34).
7. **Data-centre inputs are coarse.** City-level capacity rows are broker aggregates split by shares (D-25). WUE for hybrid cooling is a fleet blend. Indirect water is a state total and is not located at power plants. The calibration rests on one facility. Corporate water disclosure is opaque, so the model cannot be validated against operating data.
8. **Molasses recovery is unverified.** The 4.0% value (3.8–4.5%) could not be checked against the Sugar Commissionerate statistics, which report sugar recovery of 11.1–11.3% but no molasses output (D-33). The only bracket found is an all-India upper bound of about 5.0%, outside our sampled range. Because molasses allocation and yield drive most ethanol uncertainty, this matters.
9. **Hotspot definitions are conventions.** The 5% threshold was pre-registered, not derived; the groundwater classes follow CGWB stage-of-extraction thresholds that were not rechecked against the methodology document.
10. **Scenarios are not forecasts.** The 27–30% blend, the feedstock mixes and the high data-centre path are scenario choices.

## 8. Conclusion and back matter

**RQ1.** Ethanol's incremental allocated water by 2035 is +2,218 Mm³ per year under a 30% blend with a cane-heavy mix and +1,647 Mm³ under the current mix, but −135 Mm³ under a grain pivot and −547 Mm³ under zero diversion. Process water is only 2.7–3.8 Mm³ per year. Net-new demand is not estimated.

**RQ2.** Direct data-centre water reaches 21.7 MLD in 2030 and 59.1 MLD in 2035 in the high scenario (1.35–2.7 MLD in low and mid); indirect water reaches 224 and 441 MLD (76 MLD in low and mid).

**RQ3.** At the 5% threshold, Ahmednagar, Solapur and Jalgaon are groundwater hotspots under cane-heavy feedstock (Ahmednagar and Solapur under the current mix) and none under grain-pivot or zero-diversion mixes, and the hotspot sets do not change between a normal year and drought years. No municipal hotspot arises under the deficit rule. Navi Mumbai's supply ratio reaches 8.0% in the high 2035 case but its deficit is undocumented.

**RQ4.** Overlap is zero in all 432 combinations. Molasses allocation (total-order index 0.60) and the high-scenario data-centre capacity path (0.74) dominate uncertainty.

H1 is supported where ethanol keeps cane-heavy feedstock; H2 is supported; H3 is partly supported; H4 is supported, conditional on the limitations above.

**CRediT author contributions:** [PLACEHOLDER: conceptualisation, methodology, software, formal analysis, investigation, data curation, writing].
**Funding:** [PLACEHOLDER].
**Data and code availability:** Pipeline code, configuration, decision log and the logged raw-file manifest (with SHA-256 hashes) are at https://github.com/AnanyaSiriki/maharashtra-water-dual-pressure; an archived release will be deposited at [Zenodo DOI: PLACEHOLDER]. Files whose licence does not permit redistribution are listed with source URLs instead.
**Competing interests:** [PLACEHOLDER: declare none or list].
**Use of AI tools:** [PLACEHOLDER: declare drafting and analysis assistance as required by the journal].

## Figures and tables

- **Fig. 2** Ethanol incremental water by framing (outputs/S7/fig2_ethanol_by_framing.png)
- **Fig. 3** Data-centre direct and indirect demand by scenario (fig3_datacentre_scenarios.png)
- **Fig. 4** Ethanol supply ratio, normal versus drought (fig4_ethanol_isr_normal_vs_drought.png)
- **Fig. 5 / 5b** Ethanol hotspot map and hotspot frequency map (fig5_ethanol_hotspot_map.png; fig5b_hotspot_frequency_map.png)
- **Fig. 6** Sobol indices, ethanol and data centres (fig6_sobol_eth.png; fig6_sobol_dc.png)
- **Fig. 7** Overlap map, also the graphical abstract (fig7_overlap_map.png)
- **Tables 1–6** results/tables/table1_ethanol_incremental_mcm.csv to table6_sobol.csv

## References

References marked † have been opened only at the abstract or record level and must be read in full before their findings are relied on.

- Boulay A-M, et al. (2018). The WULCA consensus characterization model for water scarcity footprints: AWARE. Int. J. Life Cycle Assess. https://doi.org/10.1007/s11367-017-1333-8 †
- CEEW–Systemiq (2026). White paper on data-centre growth in India, February 2026. https://www.ceew.in/node/4851 [full title to confirm]
- CGWB (2025). National Compilation on Dynamic Ground Water Resources of India, 2025. Central Ground Water Board, Ministry of Jal Shakti. Maharashtra district table, p. 161 (PDF p. 187).
- Hiloidhari M, Vijay V, Banerjee R, et al. (2021). Renewable and Sustainable Energy Reviews 151: 111583. https://doi.org/10.1016/j.rser.2021.111583 †
- Jha CK, Stevanović M, Das P, Dietrich JP, Mosnier A, Popp A, Ghosh RK, Lotze-Campen H (2026). India's biofuel blending policy presents serious trade-offs with land use, nitrogen emissions and food security. PLoS ONE 21(7): e0351419. https://doi.org/10.1371/journal.pone.0351419 †
- Lee et al. (2020). Environmental Research Letters. https://doi.org/10.1088/1748-9326/ab9925 † [complete author list to confirm]
- Mekonnen MM, Hoekstra AY (2011). The green, blue and grey water footprint of crops and derived crop products. Hydrol. Earth Syst. Sci. 15: 1577–1600. https://doi.org/10.5194/hess-15-1577-2011
- NITI Aayog and MoPNG (2021). Roadmap for Ethanol Blending in India 2020–25. Table 4.1, p. 25.
- PIB (2026). Ethanol Blending in India: Policy Evolution, Key Milestones and Frequently Raised Concerns, 5 July 2026. https://static.pib.gov.in/WriteReadData/specificdocs/documents/2026/jul/doc202675912001.pdf
- Rosa L, Sangiorgio M, Scanlon BR, et al. (2026). Environ. Sci. Technol. 60(39): 27780–27791. https://doi.org/10.1021/acs.est.6c08088 †
- Siddik MAB, Shehabi A, Marston L (2021). The environmental footprint of data centers in the United States. Environ. Res. Lett. 16: 064017. https://doi.org/10.1088/1748-9326/abfba1 †
- TERI and Grundfos (2026). Managing the Water-Energy Nexus in India's Rapidly Digitalizing Economy (white paper, December 2026). † [link to confirm; see https://www.teriin.org/press-release/indias-ai-driven-data-centre-growth-requires-integrated-water-and-energy-planning]
- Tsiropoulos I, Faaij APC, Seabra JEA, et al. (2014). Int. J. Life Cycle Assess. 19(5): 1049–1067. https://doi.org/10.1007/s11367-014-0714-5 †
- Government of Maharashtra. IT and ITES Policy 2023 (GR of 27 June 2023); GR No. MATANDHO-2024/C.R.138/Industry-2 (9 October 2024); amending GR of 9 June 2026 [texts not opened].
- Government of Maharashtra, Relief and Rehabilitation Department. GRs of 25 September 2026, 14 October 2026 and corrigendum (logged in data_log.csv).
- Sugar Commissionerate, Maharashtra. Sugar statistics 2020-21 to 2024-25 (Sugar_Stat_06012026.pdf).
- Press and secondary sources [full citations to add before submission]: IANS (13 Oct 2026); UNI (9 Dec 2026, teaser only); Free Press Journal (Thane 40 MLD deficit); Swarajya (3 Sep 2026, 5.7 GW statement); Down To Earth and News on AIR (265-taluka drought declaration).
