# Crop-coefficient candidates (FAO-56)

Built by `tools/build_kc.py` from FAO-56 Table 12 stage values and Table 11 stage lengths. Months are Jan-Dec. For cane (cycle longer than a year) each value is the average Kc per calendar month per year of land occupation, so annual water per hectare-year is conserved (checked: annualised daily sum equals the monthly sum).

| Candidate | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sugarcane_adsali | 0.95 | 0.95 | 0.95 | 0.95 | 0.95 | 0.94 | 1.04 | 1.10 | 1.14 | 1.34 | 1.05 | 0.95 | FAO-56 Table 12 Kc; Table 11 'virgin, Tropics' 480 d; planting mid-July (adsali) - calendar is an assumption |
| sugarcane_suru | 1.02 | 0.97 | 0.69 | 1.05 | 1.13 | 1.13 | 1.13 | 1.13 | 1.13 | 1.12 | 1.05 | 0.94 | FAO-56 Table 12 Kc; Table 11 'virgin, Low Latitudes' 405 d; planting mid-January (suru) - assumption |
| sugarcane_ratoon | 0.49 | 0.95 | 1.25 | 1.25 | 1.25 | 1.25 | 1.25 | 1.25 | 1.12 | 0.84 | 0.00 | 0.22 | FAO-56 Table 12 Kc; Table 11 'ratoon, Tropics' 320 d; regrowth from mid-December - assumption |
| maize_kharif | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.16 | 0.61 | 1.18 | 1.11 | 0.32 | 0.00 | 0.00 | FAO-56 Table 12 Kc mid 1.20, end 0.35 (dry harvest); Kc ini 0.30 = Table 12 cereals value, VERIFY; Table 11 'Nigeria (humid)' 125 d as nearest tropical kharif row; sowing mid-June - assumption |
| rice_kharif | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.58 | 1.08 | 1.19 | 1.20 | 1.10 | 0.29 | FAO-56 Table 12 Kc ini 1.05, mid 1.20, end 0.90-0.60 (0.75 taken as midpoint - choice); Table 11 'Tropics; Mediterranean' 150 d; transplanting mid-July - assumption |

Planting calendars are assumptions until checked against Maharashtra crop calendars. The sugarcane vector the model uses should be the area-weighted mix of the planting types.
