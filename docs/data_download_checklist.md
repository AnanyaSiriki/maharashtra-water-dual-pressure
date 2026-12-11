# Data download checklist (design s.10, step 3)

Download each file yourself (Claude's workspace cannot fetch these portals), save it untouched into `data/raw/`, and add one row to `data_log.csv` per file. The SHA-256 hash comes from `sha256sum <file>` (Linux/Mac) or `Get-FileHash <file>` (Windows PowerShell).

File RTI requests in week 1, because replies take about 30 days.

## Ethanol

- [ ] Distillery list with capacity (KLPD) and feedstock: Maharashtra Sugar Commissionerate (Pune); DFPD ethanol data; OMC tender allocation lists by ethanol supply year
- [ ] PARIVESH environmental clearance files (EIA / Form-1 / EC letter) for each Maharashtra distillery: fresh water KLD, recycled water, source, ZLD status
- [ ] MPCB consent-to-operate orders for distilleries (RTI if not online)
- [ ] District crop panel 2010-2025: area, production, yield and irrigated area for sugarcane, maize, rice (DES / Maharashtra Agriculture Dept)
- [ ] District irrigation method (drip vs flood): Minor Irrigation Census / Agriculture Census
- [ ] NITI Aayog 2021 ethanol roadmap PDF (conversion yields)
- [ ] ISMA-ICAR water study (primary document, not news)
- [ ] CSTEP Dec 2024 E20 sustainability report

## Data centres

- [ ] Facility list: operator, location, IT MW, status, commissioning year (CEEW-Systemiq 2026; CBRE/JLL; MIDC allotments; MSEDCL grid allotments)
- [ ] PARIVESH / SEIAA Maharashtra clearance files for data-centre campuses: declared water KLD by use
- [ ] Maharashtra IT/ITES Policy 2023 GR; Green Integrated Data Centre Parks GR (Oct 2024) and 2026 amendment
- [ ] CEA plant-wise generation for Maharashtra; MoEFCC thermal-plant water-consumption notification
- [ ] Operator sustainability/ESG reports with WUE or PUE

## Supply

- [ ] Maharashtra WRD reservoir bulletins: live storage by project on fixed dates, 2015-2026
- [ ] India-WRIS reservoir module and basin boundaries
- [ ] CGWB 2025 assessment, Maharashtra taluka tables (INGRES: https://ingres.iith.ac.in)
- [ ] GSDA taluka data
- [ ] BMC, TMC, NMMC, PMC: bulk allocations, supply vs demand (MLD), STP installed vs actual treated MLD (Environment Status Reports; RTI)
- [ ] IMD 0.25° gridded daily rainfall 1991-2026 (for SPI); IMD end-of-season 2026 Maharashtra district rainfall
- [ ] Drought GRs: 25 Sep 2026 and any later one (the reported 305-taluka update)
- [ ] Taluka boundaries (Census / Survey of India) and a revenue-taluka to CGWB-unit crosswalk

## Reports to save into data/raw/ (links checked 6 Dec 2026)

- [ ] TERI-Grundfos white paper (Dec 2026): https://www.grundfos.com/content/dam/global/page-assets/learn/research-and-insights/documents/Grundfos_Whitepaper_A4_PRINT.pdf
- [ ] LBNL 2024 US Data Center Energy Usage Report: https://eta-publications.lbl.gov/sites/default/files/2024-12/lbnl-2024-united-states-data-center-energy-usage-report_1.pdf
- [ ] MoEFCC S.O. 3305(E) gazette: https://egazette.gov.in/WriteReadData/2015/167141.pdf (and the 28 Jun 2018 G.S.R. 593(E) amendment)
- [ ] WRD storage bulletin, 1 Nov 2026 (URL given by review, not opened): https://wrd.maharashtra.gov.in/Upload/PDF/Today's-Storage-Reporteng-01-11-2026.pdf
- [ ] PDG Turbhe EC compliance report: https://princetondg.com/wp-content/uploads/2026/07/EC-Compliance-Report-A.pdf
- [ ] Nxtra Mahape DC-02 EC: https://assets.airtel.in/nxtra/pdf/EC_Environmental_Clearance_Certificate_Nxtra%20Mahape_DC-02_25.11.25.pdf

## Cross-checks

- [ ] GRACE/GRACE-FO JPL mascons (state-level trend only)
- [ ] AWARE characterisation factors (optional; WULCA)

## RTI requests to file now

- [ ] MPCB: water quantities in consent orders for all distilleries and data centres
- [ ] TMC, NMMC, PMC, BMC: water (potable and treated) supplied or committed to data centres; STP actual output; official shortage figures
- [ ] Sugar Commissionerate: distillery-wise ethanol capacity and feedstock, last three seasons
