#!/usr/bin/env python3
"""Overlap of ethanol and data-centre stress, three ways (answers the review point that the strict test is empty).

strict   : ethanol hotspot (ISR_gw >= t and district stressed) AND data-centre hotspot (ISR_mun >= t and documented deficit)
exposure : ethanol ISR_gw >= t (any district, stress label ignored) AND data-centre ISR_mun >= t (deficit test ignored)
mixed    : ethanol hotspot under taluka rules A/B/C (scripts/taluka_sensitivity.py) AND data-centre ISR_mun >= t
Data-centre clusters are placed in the district of their capacity rows (data/manual/datacentres.csv).
Inputs: outputs/S5/ethanol_isr.csv, outputs/S5/dc_isr.csv. Output: results/tables/table8_exposure_overlap.csv
"""
import pandas as pd
A = {'Ahmadnagar', 'Amravati', 'Buldana', 'Jalgaon', 'Solapur'}
RULES = {'A': A, 'B': A | {'Nashik', 'Pune'}, 'C': A | {'Nashik', 'Pune', 'Akola', 'Satara', 'Sangli'}}
cl = pd.read_csv('data/manual/datacentres.csv').drop_duplicates('cluster').set_index('cluster')['district'].to_dict()
e = pd.read_csv('outputs/S5/ethanol_isr.csv')
d = pd.read_csv('outputs/S5/dc_isr.csv')
d['district'] = d['cluster'].map(cl)
assert d['district'].notna().all(), d.loc[d['district'].isna(), 'cluster'].unique()
rows = []
for t in (0.025, 0.05, 0.10):
    for (yr, sy), eg in e[e.framing.isin(['allocated', 'diversion'])].groupby(['year', 'stress_year']):
        for sc, dg in d[(d.year == yr) & (d.stress_year.astype(str) == str(sy))].groupby('scenario'):
            dc_hot = set(dg.loc[(dg.isr_municipal >= t) & dg.city_stressed & dg.demand_known, 'district'])
            dc_exp = set(dg.loc[dg.isr_municipal >= t, 'district'])
            for (ds, fs, fr), g in eg.groupby(['demand_scenario', 'feedstock_scenario', 'framing']):
                eth_hot = set(g.loc[(g.isr_gw >= t) & g.gw_stressed, 'district'])
                eth_exp = set(g.loc[g.isr_gw >= t, 'district'])
                rec = dict(threshold=t, year=yr, stress_year=sy, dc_scenario=sc, eth_demand=ds, feedstock=fs, framing=fr,
                           strict=len(eth_hot & dc_hot), exposure=len(eth_exp & dc_exp),
                           eth_exposure_districts=';'.join(sorted(eth_exp)), dc_exposure_districts=';'.join(sorted(dc_exp)),
                           exposure_districts=';'.join(sorted(eth_exp & dc_exp)))
                for k, S in RULES.items():
                    rec[f'mixed_{k}'] = len(set(g.loc[(g.isr_gw >= t) & g.district.isin(S), 'district']) & dc_exp)
                rows.append(rec)
o = pd.DataFrame(rows)
o.to_csv('results/tables/table8_exposure_overlap.csv', index=False)
s = o.groupby('threshold')[['strict', 'exposure', 'mixed_A', 'mixed_B', 'mixed_C']].agg(['max', 'size'])
print(s)
for t in (0.025, 0.05, 0.10):
    x = o[o.threshold == t]
    print(t, 'dc exposure districts:', sorted(set(';'.join(x.dc_exposure_districts).split(';')) - {''}),
          '| eth exposure districts:', sorted(set(';'.join(x.eth_exposure_districts).split(';')) - {''}),
          '| exposure overlaps:', sorted(set(';'.join(x.exposure_districts).split(';')) - {''}))
