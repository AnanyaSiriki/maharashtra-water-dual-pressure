# S1 review: Provenance and ingestion

Generated 2026-12-11T17:04:44. Output fingerprint `8abb4204ff40739f`.

**Automatic review: PASSED** (3 pass, 0 warn, 0 fail)

| Check | Result | Detail |
| --- | --- | --- |
| raw files match the data log (presence and SHA-256) | PASS |  |
| no synthetic fixtures in real data | PASS |  |
| all required tables produced and valid | PASS |  |

## Outputs

- `data/interim/districts.csv`
- `data/interim/climate_monthly.csv`
- `data/interim/groundwater_units.csv`
- `data/interim/reservoir_storage.csv`
- `data/interim/distilleries.csv`
- `data/interim/crop_panel.csv`
- `data/interim/irrigation_source.csv`
- `data/interim/datacentres.csv`
- `data/interim/municipal.csv`
- `data/interim/drought_status.csv`

## Human review (required before the next stage)

- [ ] The spot-checked rows match their source documents.
- [ ] Every data-centre capacity is IT load, or its basis is stated as 'facility'.

Spot-check these rows against their source documents:

- [ ] districts row 4: district=Buldana, lat=20.510897022149575, lon=76.40728168817026, basin=Amravati, source_id=MAHARASHTRA_DISTRICTS.geojson (source MAHARASHTRA_DISTRICTS.geojson)
- [ ] districts row 7: district=Gadchiroli, lat=19.78803190800436, lon=80.24058954256239, basin=Nagpur, source_id=MAHARASHTRA_DISTRICTS.geojson (source MAHARASHTRA_DISTRICTS.geojson)
- [ ] districts row 8: district=Washim, lat=20.23440836855196, lon=77.21672438204371, basin=Amravati, source_id=MAHARASHTRA_DISTRICTS.geojson (source MAHARASHTRA_DISTRICTS.geojson)
- [ ] districts row 12: district=Ahmadnagar, lat=19.20525577303825, lon=74.67528917495216, basin=Nashik, source_id=MAHARASHTRA_DISTRICTS.geojson (source MAHARASHTRA_DISTRICTS.geojson)
- [ ] districts row 14: district=Nanded, lat=19.11197654082028, lon=77.61756567916838, basin=Aurangabad, source_id=MAHARASHTRA_DISTRICTS.geojson (source MAHARASHTRA_DISTRICTS.geojson)
- [ ] districts row 15: district=Parbhani, lat=19.270989557890417, lon=76.67813689371981, basin=Aurangabad, source_id=MAHARASHTRA_DISTRICTS.geojson (source MAHARASHTRA_DISTRICTS.geojson)
- [ ] districts row 16: district=Pune, lat=18.570952997975574, lon=74.06801864709763, basin=Pune, source_id=MAHARASHTRA_DISTRICTS.geojson (source MAHARASHTRA_DISTRICTS.geojson)
- [ ] districts row 20: district=Osmanabad, lat=18.18835840144169, lon=76.03757186818774, basin=Aurangabad, source_id=MAHARASHTRA_DISTRICTS.geojson (source MAHARASHTRA_DISTRICTS.geojson)
- [ ] districts row 24: district=Sangli, lat=17.11353343079654, lon=74.76793035049147, basin=Pune, source_id=MAHARASHTRA_DISTRICTS.geojson (source MAHARASHTRA_DISTRICTS.geojson)
- [ ] districts row 31: district=Dhule, lat=21.11029761572071, lon=74.60030695748742, basin=Nashik, source_id=MAHARASHTRA_DISTRICTS.geojson (source MAHARASHTRA_DISTRICTS.geojson)
- [ ] climate_monthly row 232: district=Latur, year=2010, month=5, rain_mm=6.288250499301487, tmax_c=42.01709710398028 (source rain_2010.grd)
- [ ] climate_monthly row 768: district=Palghar, year=2011, month=1, rain_mm=0.0, tmax_c=30.034838830271077 (source rain_2011.grd)
- [ ] climate_monthly row 1719: district=Mumbai Suburban, year=2013, month=4, rain_mm=0.0, tmax_c=35.51833356221517 (source rain_2013.grd)
- [ ] climate_monthly row 3193: district=Nanded, year=2017, month=2, rain_mm=0.0, tmax_c=34.40736559459141 (source rain_2017.grd)
- [ ] climate_monthly row 3545: district=Gadchiroli, year=2018, month=6, rain_mm=248.82588907473144, tmax_c=35.80706783930461 (source rain_2018.grd)
- [ ] climate_monthly row 3996: district=Chandrapur, year=2019, month=1, rain_mm=19.443841952830557, tmax_c=27.911438972719253 (source rain_2019.grd)
- [ ] climate_monthly row 4976: district=Mumbai, year=2021, month=9, rain_mm=601.6830196976662, tmax_c=28.860079447428387 (source rain_2021.grd)
- [ ] climate_monthly row 6244: district=Pune, year=2024, month=5, rain_mm=56.71348647773266, tmax_c=36.380136982087166 (source rain_2024.grd)
- [ ] climate_monthly row 6461: district=Raigarh, year=2024, month=6, rain_mm=529.6326533936792, tmax_c=31.702450370788576 (source rain_2024.grd)
- [ ] climate_monthly row 6846: district=Amravati, year=2025, month=7, rain_mm=251.1936995624565, tmax_c=29.532798520980343 (source rain_2025.grd)
- [ ] groundwater_units row 0: unit_id=MH_Ahmadnagar, unit_name=Ahmadnagar (district aggregate), district=Ahmadnagar, extractable_mcm=1526.71, extraction_mcm=1170.24 (source CGWB_NATCOMP_2025.pdf)
- [ ] groundwater_units row 6: unit_id=MH_Buldana, unit_name=Buldana (district aggregate), district=Buldana, extractable_mcm=879.19, extraction_mcm=636.31 (source CGWB_NATCOMP_2025.pdf)
- [ ] groundwater_units row 10: unit_id=MH_Gondiya, unit_name=Gondiya (district aggregate), district=Gondiya, extractable_mcm=621.23, extraction_mcm=165.3 (source CGWB_NATCOMP_2025.pdf)
- [ ] groundwater_units row 14: unit_id=MH_Kolhapur, unit_name=Kolhapur (district aggregate), district=Kolhapur, extractable_mcm=1277.45, extraction_mcm=543.37 (source CGWB_NATCOMP_2025.pdf)
- [ ] groundwater_units row 17: unit_id=MH_Mumbai_Suburban, unit_name=Mumbai Suburban (district aggregate), district=Mumbai Suburban, extractable_mcm=72.64, extraction_mcm=18.7 (source CGWB_NATCOMP_2025.pdf)
- [ ] groundwater_units row 27: unit_id=MH_Ratnagiri, unit_name=Ratnagiri (district aggregate), district=Ratnagiri, extractable_mcm=390.46, extraction_mcm=69.38 (source CGWB_NATCOMP_2025.pdf)
- [ ] groundwater_units row 28: unit_id=MH_Sangli, unit_name=Sangli (district aggregate), district=Sangli, extractable_mcm=1327.51, extraction_mcm=700.34 (source CGWB_NATCOMP_2025.pdf)
- [ ] groundwater_units row 30: unit_id=MH_Sindhudurg, unit_name=Sindhudurg (district aggregate), district=Sindhudurg, extractable_mcm=222.92, extraction_mcm=99.15 (source CGWB_NATCOMP_2025.pdf)
- [ ] groundwater_units row 34: unit_id=MH_Washim, unit_name=Washim (district aggregate), district=Washim, extractable_mcm=601.05, extraction_mcm=342.98 (source CGWB_NATCOMP_2025.pdf)
- [ ] groundwater_units row 35: unit_id=MH_Yavatmal, unit_name=Yavatmal (district aggregate), district=Yavatmal, extractable_mcm=1194.03, extraction_mcm=451.03 (source CGWB_NATCOMP_2025.pdf)
- [ ] reservoir_storage row 0: project=All dams (region total), basin=Nagpur, date=2026-11-01 00:00:00, live_mcm=2809.86, design_live_mcm=4719.1 (source wrd_01-11-2026.pdf)
- [ ] reservoir_storage row 1: project=All dams (region total), basin=Amravati, date=2026-11-01 00:00:00, live_mcm=2212.88, design_live_mcm=3983.74 (source wrd_01-11-2026.pdf)
- [ ] reservoir_storage row 13: project=All dams (region total), basin=Amravati, date=2026-10-13 00:00:00, live_mcm=2395.64, design_live_mcm=3934.46 (source wrd_13-10-2026.pdf)
- [ ] reservoir_storage row 14: project=All dams (region total), basin=Aurangabad, date=2026-10-13 00:00:00, live_mcm=3122.79, design_live_mcm=7311.54 (source wrd_13-10-2026.pdf)
- [ ] reservoir_storage row 24: project=All dams (region total), basin=Nagpur, date=2024-10-15 00:00:00, live_mcm=4014.09, design_live_mcm=4606.39 (source wrd_15-10-2024.pdf)
- [ ] reservoir_storage row 27: project=All dams (region total), basin=Nashik, date=2024-10-15 00:00:00, live_mcm=5029.94, design_live_mcm=5936.1 (source wrd_15-10-2024.pdf)
- [ ] reservoir_storage row 28: project=All dams (region total), basin=Pune, date=2024-10-15 00:00:00, live_mcm=13957.1, design_live_mcm=15208.74 (source wrd_15-10-2024.pdf)
- [ ] reservoir_storage row 33: project=All dams (region total), basin=Nashik, date=2025-10-15 00:00:00, live_mcm=5280.46, design_live_mcm=5936.1 (source wrd_15-10-2025.pdf)
- [ ] reservoir_storage row 34: project=All dams (region total), basin=Pune, date=2025-10-15 00:00:00, live_mcm=14242.9, design_live_mcm=15208.74 (source wrd_15-10-2025.pdf)
- [ ] reservoir_storage row 41: project=All dams (region total), basin=Konkan, date=2026-10-15 00:00:00, live_mcm=3240.85, design_live_mcm=3663.39 (source wrd_15-10-2026.pdf)
- [ ] distilleries row 1: distillery_id=ALLOC-MOL-AKOL-1, name=[ALLOCATED] molasses units, Akola, district=Akola, feedstock=molasses, capacity_klpd=0.55 (source ALLOC_D23)
- [ ] distilleries row 14: distillery_id=ALLOC-MOL-KOLH-14, name=[ALLOCATED] molasses units, Kolhapur, district=Kolhapur, feedstock=molasses, capacity_klpd=1050.95 (source ALLOC_D23)
- [ ] distilleries row 18: distillery_id=ALLOC-MOL-NAND-18, name=[ALLOCATED] molasses units, Nandurbar, district=Nandurbar, feedstock=molasses, capacity_klpd=136.61 (source ALLOC_D23)
- [ ] distilleries row 22: distillery_id=ALLOC-MOL-RATN-22, name=[ALLOCATED] molasses units, Ratnagiri, district=Ratnagiri, feedstock=molasses, capacity_klpd=0.1 (source ALLOC_D23)
- [ ] distilleries row 29: distillery_id=ALLOC-MOL-WASH-29, name=[ALLOCATED] molasses units, Washim, district=Washim, feedstock=molasses, capacity_klpd=0.39 (source ALLOC_D23)
- [ ] distilleries row 43: distillery_id=ALLOC-MAI-HING-43, name=[ALLOCATED] maize units, Hingoli, district=Hingoli, feedstock=maize, capacity_klpd=0.6 (source ALLOC_D23)
- [ ] distilleries row 48: distillery_id=ALLOC-MAI-NAGP-48, name=[ALLOCATED] maize units, Nagpur, district=Nagpur, feedstock=maize, capacity_klpd=47.06 (source ALLOC_D23)
- [ ] distilleries row 61: distillery_id=ALLOC-MAI-THAN-61, name=[ALLOCATED] maize units, Thane, district=Thane, feedstock=maize, capacity_klpd=34.36 (source ALLOC_D23)
- [ ] distilleries row 63: distillery_id=ALLOC-MAI-WASH-63, name=[ALLOCATED] maize units, Washim, district=Washim, feedstock=maize, capacity_klpd=0.46 (source ALLOC_D23)
- [ ] distilleries row 64: distillery_id=ALLOC-MAI-YAVA-64, name=[ALLOCATED] maize units, Yavatmal, district=Yavatmal, feedstock=maize, capacity_klpd=0.6 (source ALLOC_D23)
- [ ] crop_panel row 102: district=Aurangabad, year=2012, crop=maize_kharif, area_ha=144200.0, irrigated_area_ha=15999.0 (source CROP_PANEL_PROXY_D30)
- [ ] crop_panel row 190: district=Bid, year=2022, crop=sugarcane, area_ha=84208.0, irrigated_area_ha=84208.0 (source CROP_PANEL_PROXY_D30)
- [ ] crop_panel row 426: district=Kolhapur, year=2011, crop=rice, area_ha=104900.0, irrigated_area_ha=51743.1 (source CROP_PANEL_PROXY_D30)
- [ ] crop_panel row 569: district=Nanded, year=2020, crop=sugarcane, area_ha=21900.0, irrigated_area_ha=11477.5 (source CROP_PANEL_PROXY_D30)
- [ ] crop_panel row 644: district=Nashik, year=2019, crop=sugarcane, area_ha=13644.0, irrigated_area_ha=13644.0 (source CROP_PANEL_PROXY_D30)
- [ ] crop_panel row 657: district=Osmanabad, year=2011, crop=maize_kharif, area_ha=16200.0, irrigated_area_ha=2338.9 (source CROP_PANEL_PROXY_D30)
- [ ] crop_panel row 857: district=Satara, year=2014, crop=sugarcane, area_ha=70000.0, irrigated_area_ha=70000.0 (source CROP_PANEL_PROXY_D30)
- [ ] crop_panel row 938: district=Solapur, year=2022, crop=sugarcane, area_ha=230050.0, irrigated_area_ha=230050.0 (source CROP_PANEL_PROXY_D30)
- [ ] crop_panel row 944: district=Thane, year=2015, crop=rice, area_ha=55400.0, irrigated_area_ha=6510.2 (source CROP_PANEL_PROXY_D30)
- [ ] crop_panel row 1016: district=Yavatmal, year=2021, crop=maize_kharif, area_ha=644.0, irrigated_area_ha=26.6 (source CROP_PANEL_PROXY_D30)
- [ ] irrigation_source row 6: district=Buldana, gw_share=0.6672, source_id=IRR_SOURCE_PROXY_D30 (source IRR_SOURCE_PROXY_D30)
- [ ] irrigation_source row 7: district=Chandrapur, gw_share=0.6672, source_id=IRR_SOURCE_PROXY_D30 (source IRR_SOURCE_PROXY_D30)
- [ ] irrigation_source row 9: district=Gadchiroli, gw_share=0.6672, source_id=IRR_SOURCE_PROXY_D30 (source IRR_SOURCE_PROXY_D30)
- [ ] irrigation_source row 16: district=Mumbai, gw_share=0.6672, source_id=IRR_SOURCE_PROXY_D30 (source IRR_SOURCE_PROXY_D30)
- [ ] irrigation_source row 18: district=Nagpur, gw_share=0.6672, source_id=IRR_SOURCE_PROXY_D30 (source IRR_SOURCE_PROXY_D30)
- [ ] irrigation_source row 21: district=Nashik, gw_share=0.6672, source_id=IRR_SOURCE_PROXY_D30 (source IRR_SOURCE_PROXY_D30)
- [ ] irrigation_source row 26: district=Raigarh, gw_share=0.6672, source_id=IRR_SOURCE_PROXY_D30 (source IRR_SOURCE_PROXY_D30)
- [ ] irrigation_source row 27: district=Ratnagiri, gw_share=0.6672, source_id=IRR_SOURCE_PROXY_D30 (source IRR_SOURCE_PROXY_D30)
- [ ] irrigation_source row 32: district=Thane, gw_share=0.6672, source_id=IRR_SOURCE_PROXY_D30 (source IRR_SOURCE_PROXY_D30)
- [ ] irrigation_source row 33: district=Wardha, gw_share=0.6672, source_id=IRR_SOURCE_PROXY_D30 (source IRR_SOURCE_PROXY_D30)
- [ ] datacentres row 0: facility_id=AGG-OP-NAVIMUMBAI-THANE, operator=[AGGREGATE] operating stock, Thane-Belapur belt, cluster=Navi Mumbai / Panvel / Taloja, district=Thane, it_mw=630 (source CW_DC_2026)
- [ ] datacentres row 1: facility_id=AGG-OP-MUMBAI-SUB, operator=[AGGREGATE] operating stock, rest of Mumbai, cluster=Mumbai, district=Mumbai Suburban, it_mw=270 (source CW_DC_2026)
- [ ] datacentres row 2: facility_id=AGG-OP-PUNE, operator=[AGGREGATE] operating stock, Pune, cluster=Pune, district=Pune, it_mw=126 (source CW_DC_2026)
- [ ] datacentres row 3: facility_id=AGG-PIPE-THANE, operator=[AGGREGATE] upcoming supply to 2030, Thane-Belapur belt (excl. Amazon Balkum), cluster=Navi Mumbai / Panvel / Taloja, district=Thane, it_mw=1002 (source CW_DC_2026)
- [ ] datacentres row 4: facility_id=AGG-PIPE-MUMBAI-SUB, operator=[AGGREGATE] upcoming supply to 2030, rest of Mumbai, cluster=Mumbai, district=Mumbai Suburban, it_mw=313 (source CW_DC_2026)
- [ ] datacentres row 5: facility_id=ANCHOR-AMAZON-THANE, operator=Amazon Data Services India, Balkum Thane, cluster=Thane, district=Thane, it_mw=422 (source AMAZON_THANE_2026)
- [ ] datacentres row 6: facility_id=ANCHOR-TERRAVISTA-PUNE, operator=Terravista Developers (Adani-linked), Pimpri-Chinchwad, cluster=Pune, district=Pune, it_mw=436 (source TERRAVISTA_PUNE_2026)
- [ ] municipal row 0: city=BMC, year=2024, supply_mld=3975.0, demand_mld=4664.0, stp_installed_mld=nan (source PRAJA_BMC_2025)
- [ ] municipal row 1: city=TMC, year=2026, supply_mld=590.0, demand_mld=630.0, stp_installed_mld=nan (source FPJ_THANE_2026)
- [ ] municipal row 2: city=PMC, year=2026, supply_mld=1110.18, demand_mld=nan, stp_installed_mld=477.0 (source PMC_ESR_2026)
- [ ] municipal row 3: city=NMMC, year=2026, supply_mld=402.0, demand_mld=nan, stp_installed_mld=nan (source NMMC_MORBE_2026)
- [ ] drought_status row 11: district=Aurangabad, stress_year=2024, drought=False, basis=IMD gridded Jun-Sep rainfall +10% vs 2010-2025 district mean; drought = departure <= -20% (IMD 'deficient'); derived by this project, source_id=rain_2024.grd (source rain_2024.grd)
- [ ] drought_status row 22: district=Chandrapur, stress_year=2015-16, drought=False, basis=IMD gridded Jun-Sep rainfall -18% vs 2010-2025 district mean; drought = departure <= -20% (IMD 'deficient'); derived by this project, source_id=rain_2015.grd (source rain_2015.grd)
- [ ] drought_status row 46: district=Latur, stress_year=2015-16, drought=True, basis=IMD gridded Jun-Sep rainfall -49% vs 2010-2025 district mean; drought = departure <= -20% (IMD 'deficient'); derived by this project, source_id=rain_2015.grd (source rain_2015.grd)
- [ ] drought_status row 47: district=Latur, stress_year=2024, drought=False, basis=IMD gridded Jun-Sep rainfall +14% vs 2010-2025 district mean; drought = departure <= -20% (IMD 'deficient'); derived by this project, source_id=rain_2024.grd (source rain_2024.grd)
- [ ] drought_status row 70: district=Palghar, stress_year=2015-16, drought=True, basis=IMD gridded Jun-Sep rainfall -38% vs 2010-2025 district mean; drought = departure <= -20% (IMD 'deficient'); derived by this project, source_id=rain_2015.grd (source rain_2015.grd)
- [ ] drought_status row 85: district=Sangli, stress_year=2015-16, drought=True, basis=IMD gridded Jun-Sep rainfall -39% vs 2010-2025 district mean; drought = departure <= -20% (IMD 'deficient'); derived by this project, source_id=rain_2015.grd (source rain_2015.grd)
- [ ] drought_status row 86: district=Sangli, stress_year=2024, drought=False, basis=IMD gridded Jun-Sep rainfall +32% vs 2010-2025 district mean; drought = departure <= -20% (IMD 'deficient'); derived by this project, source_id=rain_2024.grd (source rain_2024.grd)
- [ ] drought_status row 89: district=Satara, stress_year=2024, drought=False, basis=IMD gridded Jun-Sep rainfall +16% vs 2010-2025 district mean; drought = departure <= -20% (IMD 'deficient'); derived by this project, source_id=rain_2024.grd (source rain_2024.grd)
- [ ] drought_status row 94: district=Solapur, stress_year=2015-16, drought=True, basis=IMD gridded Jun-Sep rainfall -47% vs 2010-2025 district mean; drought = departure <= -20% (IMD 'deficient'); derived by this project, source_id=rain_2015.grd (source rain_2015.grd)
- [ ] drought_status row 99: district=Wardha, stress_year=2026, drought=True, basis=GoM GR 14 Oct 2026 Annexure-1 (corrected by corrigendum of same date): 8 talukas with Trigger-1/2 declared; drought = at least one declared taluka, source_id=GR_202610141255534341.pdf (source GR_202610141255534341.pdf)

Record your decision:

```
python run_pipeline.py signoff S1 --name "YOUR NAME" --decision approve --note "what you checked"
```
Use `--decision reject` to block the stage; the note is kept in the record.
