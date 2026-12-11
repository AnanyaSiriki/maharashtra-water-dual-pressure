#!/usr/bin/env python3
"""Sensitivity of ethanol hotspots to district classification (taluka-level CGWB categories).

Source: CGWB National Compilation 2025, Maharashtra categorisation page (PDF p.380), file CGWB_NATCOMP_2025.pdf.
Critical talukas (5): Kopargaon, Sangamner (Ahmednagar); Niphad, Sinnar (Nashik); Shirur (Pune).
Over-exploited talukas (7): Rhata (Ahmednagar); Warud, Chandur Bazar (Amravati); Jalgaon, Sangrampur (Buldhana); Raver, Yawal (Jalgaon).
Rules: A = baseline (district CGWB category: Ahmadnagar, Amravati, Buldana, Jalgaon, Solapur are stressed);
       B = A plus every district holding a critical or over-exploited taluka (adds Nashik, Pune);
       C = B plus every district holding any semi-critical taluka (adds Akola, Satara, Sangli).
Uses outputs/S5/ethanol_isr.csv (allocated framing, 2026 stress year). Writes results/tables/table7_taluka_sensitivity.csv.
Run after S5.  No new demand or headroom numbers are created: only the stressed-denominator label changes.
"""
import pandas as pd
A={'Ahmadnagar','Amravati','Buldana','Jalgaon','Solapur'}
B=A|{'Nashik','Pune'}
C=B|{'Akola','Satara','Sangli'}
e=pd.read_csv('outputs/S5/ethanol_isr.csv')
e=e[(e.framing=='allocated')&(e.stress_year.astype(str)=='2026')]
print(sorted(set(e.district))[:40])
out=[]
for (d,f,y),g in e.groupby(['demand_scenario','feedstock_scenario','year']):
    row=dict(demand_scenario=d,feedstock_scenario=f,year=y)
    for name,S in (('A',A),('B',B),('C',C)):
        hot=g[g.district.isin(S)&(g.isr_gw>=0.05)]
        row['n_'+name]=len(hot); row['districts_'+name]=';'.join(sorted(hot.district))
    out.append(row)
t=pd.DataFrame(out); t.to_csv('results/tables/table7_taluka_sensitivity.csv',index=False)
print(t[t.demand_scenario=='higher_blend'].to_string())
