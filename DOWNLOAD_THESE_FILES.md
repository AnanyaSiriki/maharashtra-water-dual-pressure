# Files to download

The government portals below would not load from the machine I work on, so these downloads need you. For each
file:

1. Download it.
2. Save it under the name shown, in the folder shown (everything goes under `data/raw/`).
3. Log it with this command, which records the file's SHA-256 fingerprint:

```
python run_pipeline.py log-file data/raw/<folder>/<file> --dataset "<what it is>" --source-org "<who published it>" --url "<where you got it>"
```

When everything is in, run `make all`. The pipeline skips any file you have not logged and says so in
`data/parsed/parse_report.md`. Anything a parser cannot read is reported there; type those few rows into
`data/manual/<table>.csv`, using the templates in `data/manual/templates/`.

Some portals keep files behind search pages, so a few links below go to the page you start from, not to the file
itself. Those are marked **(portal)**.

Already downloaded and logged: `MAHARASHTRA_DISTRICTS.geojson` and `MAHARASHTRA_SUBDISTRICTS.geojson`.

---

## 1. Climate: IMD gridded daily data (needed for crop water)

Download years **2010–2025**: three files per year. Save all of them in `data/raw/imd/` and keep IMD's file names.

- **Rainfall, 0.25° (binary).** One file per year, for example `RF25_ind2024_rfp25.grd`.
  https://www.imdpune.gov.in/cmpg/Griddata/Rainfall_25_Bin.html
- **Maximum temperature, 1° (binary).** For example `Maxtemp_MaxT_2024.GRD`.
  https://www.imdpune.gov.in/cmpg/Griddata/Max_1_Bin.html
- **Minimum temperature, 1° (binary).** For example `Mintemp_MinT_2024.GRD`.
  https://www.imdpune.gov.in/cmpg/Griddata/Min_1_Bin.html

The file names must contain the year, plus `RF` or `rain`, `Max`, or `Min`. IMD's own names already do.

## 2. Groundwater: CGWB / INGRES assessment units

- **What.** Maharashtra, assessment-unit-wise (taluka/block) report for the latest assessment year (2024 or 2025),
  as Excel.
- **Where.** https://ingres.iith.ac.in/home **(portal)** → Reports → Maharashtra → Assessment unit wise → Export
  Excel.
- **Save as.** `data/raw/ingres/INGRES_Maharashtra_<year>.xlsx`.
- **Columns needed.** Assessment unit, district, annual extractable resource, total extraction, stage of
  extraction (%), and categorisation. The parser finds them under the usual names.

## 3. Surface water: Water Resources Department reservoir storage reports

- **What.** The WRD Maharashtra daily dam-storage report (PDF) for the dates below. If a date is missing, use the
  nearest date within 10 days.

  | Date | Why |
  | --- | --- |
  | 15 Oct 2024 | normal year |
  | 15 Oct 2026 | stress year |
  | 15 Oct 2015 | drought year 2015-16 |
  | 15 Oct of each year 2016–2023 | 10-year mean |

- **Where.** https://wrd.maharashtra.gov.in **(portal)** → Dam storage / Reservoir level reports.
- **Save as.** `data/raw/wrd/wrd_DD-MM-YYYY.pdf`, for example `wrd_15-10-2024.pdf`. The date in the name is what the
  pipeline uses.

## 4. Sugar: Sugar Commissionerate season reports

- **What.** The factory-wise crushing report for seasons 2023-24, 2024-25 and 2025-26. It should give cane crushed,
  sugar recovery % and final molasses % cane per factory. This is the check on decision D-01 (molasses 4.0%).
- **Where.** https://sugar.maharashtra.gov.in **(portal)** → Reports / Crushing season reports.
- **Save as.** `data/raw/sugar/sugar_2024-25.pdf`, or `.xlsx` / `.csv` if offered. Keep the season in the name.

## 5. Distilleries and data centres: environmental clearances (PARIVESH)

**Distilleries.** For each distillery in Maharashtra:
- **Where.** https://parivesh.nic.in **(portal)** → Search → Environmental Clearance → Maharashtra → sector
  "Distilleries" (category 5(g)).
- **Download.** The EC letter PDF.
- **Save as.** `data/raw/parivesh/EC_<proposal no>.pdf`.

**Data centres.** Do the same for building/construction ECs (category 8(a)/8(b)) for the data-centre campuses in
Mumbai, Navi Mumbai, Thane and Pune.

The parser lists every KLD and MW figure it finds in `data/manual/drafts/parivesh_candidates.csv`. Copy the right
ones into `data/manual/distilleries.csv` and `data/manual/datacentres.csv`. Image-only PDFs give nothing and must be
read by eye.

**Supply data for distilleries.** The OMC ethanol allocation list (distillery-wise quantities) is needed for
`actual_supply_kl_2025`:
- **Where.** https://mopng.gov.in **(portal)**, or the OMC tender result documents.
- **Save as.** `data/raw/omc/OMC_allocation_ESY2024-25.pdf`.

## 6. Crops: district area, irrigated area and production (2010–2024)

| Dataset | Where | Save as |
| --- | --- | --- |
| District-wise area and production for sugarcane, maize and rice | https://upag.gov.in **(portal)**, or https://desagri.gov.in **(portal)** → Crop Production Statistics | `data/raw/crops/crop_production_<from>-<to>.csv` |
| District irrigated area by crop | ICRISAT District Level Database, Maharashtra (to 2017): http://data.icrisat.org/dld/ **(portal)** | `data/raw/crops/icrisat_dld_maharashtra.xlsx` |
| District irrigated area by crop, later years | Maharashtra Agriculture Dept. season and crop reports | `data/raw/crops/` |
| Groundwater share of irrigation by district | 7th Minor Irrigation Census (2023): https://jalshakti-dowr.gov.in **(portal)** → Minor Irrigation Census | `data/raw/crops/MI_census_7.xlsx` |

These feed `crop_panel.csv` and `irrigation_source.csv` in `data/manual/`, which you fill in by hand.

## 7. Cities: municipal water supply

For BMC (Mumbai), NMMC (Navi Mumbai), TMC (Thane), PMC (Pune) and NMC (Nagpur), download the latest two
Environment Status Reports (ESR) or water-supply budget documents. Each corporation's website has them.

- **Save in.** `data/raw/municipal/`.
- **Needed.** Supply (MLD), demand (MLD), STP installed and treated (MLD), by year. Type these into
  `data/manual/municipal.csv`.

## 8. Drought declarations

Government of Maharashtra GRs declaring drought for the 2015-16 and 2023-24 seasons.

- **Where.** https://gr.maharashtra.gov.in **(portal)**, searching for "दुष्काळ" (drought) under the Relief &
  Rehabilitation department.
- **Save in.** `data/raw/drought/`.
- **Then.** Fill in `data/manual/drought_status.csv`.

## 9. Electricity: plant-wise generation (replaces the national share in D-06)

- **What.** CEA monthly or annual generation by station, for stations in Maharashtra.
- **Where.** https://cea.nic.in **(portal)** → Reports → Generation; or the daily reports on https://npp.gov.in.
- **Save as.** `data/raw/cea/cea_generation_2024-25.xlsx`.
- **Then.** Fill in `data/manual/grid_plants.csv`.

## 10. Reference documents (cited in the parameters; keep copies)

| Save as (`data/raw/refs/`) | URL |
| --- | --- |
| `NITI_2021_ethanol_roadmap.pdf` | https://www.niti.gov.in/sites/default/files/2021-06/EthanolBlendingInIndia_compressed.pdf |
| `MoEFCC_SO3305E_2015.pdf` | https://egazette.gov.in/WriteReadData/2015/167141.pdf |
| `CEA_SWC_2023-11-28.pdf` | https://cea.nic.in/wp-content/uploads/tpe___cc/2023/11/281123.pdf |
| `Uptime_2024_regional.pdf` | https://intelligence.uptimeinstitute.com/sites/default/files/2024-09/UI%20Field%20report%20154_Annual%20survey%20-%20regional%20view.pdf |
| `MoP_power_sector_glance_Feb2025.pdf` | https://powermin.gov.in/sites/default/files/uploads/power_sector_at_a_glance_Feb_2025.pdf |
| `LBNL_2024_datacenter_energy.pdf` | https://eta-publications.lbl.gov/sites/default/files/2024-12/lbnl-2024-united-states-data-center-energy-usage-report.pdf |
| `Equinix_sustainability_FY2024.pdf` | https://sustainability.equinix.com **(portal)** → Reports |
| `GR_datacentre_2026-06-09.pdf` | the Maharashtra GR of 9 Jun 2026 amending MATANDHO-2024/C.R.138/Industry-2, on https://gr.maharashtra.gov.in **(portal)** |

---

## After downloading

```
make all        # parses, ingests, runs every stage; stops at the first failed check
make status     # what is done and what is waiting
```

The results are written to `results/numbers.json`, `results/tables/` and `outputs/S7/` (the figures and maps).
