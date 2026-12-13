#!/usr/bin/env python3
"""Regenerate the tabDC and tabSobol macros and add tabExp and tabProv in paper/pdf/tables.tex,
from results/tables/table2_datacentre_mld.csv, outputs/S6/*_sobol.csv and results/tables/table8_exposure_overlap.csv.
Run from the repository root after S7 and scripts/exposure_overlap.py."""
import re, pathlib
import pandas as pd
T = pathlib.Path('paper/pdf/tables.tex')
tex = T.read_text()

def put(name, body):
    global tex
    new = "\\newcommand{\\%s}{%s}" % (name, body)
    m = re.search(r"\\newcommand\{\\%s\}\{" % name, tex)
    if m:
        end = tex.index(r"\end{tabular}}", m.start()) + len(r"\end{tabular}}")
        tex = tex[:m.start()] + new + tex[end:]
    else:
        tex = tex.rstrip() + "\n" + new + "\n"

t2 = pd.read_csv('results/tables/table2_datacentre_mld.csv')
rows = "".join(f"{r.scenario.capitalize()} & {r.year} & {r.direct_incremental_mld:.2f} & {r.indirect_total_mld:.1f} & "
               f"{r.indirect_incremental_mld:.1f} & " + ("--" if abs(r.indirect_incremental_mld_high) < 0.05 else f"{r.indirect_incremental_mld_low:.1f}--{r.indirect_incremental_mld_high:.1f}") + "\\\\\n"
               for r in t2.sort_values(['scenario', 'year'], key=lambda c: c.map({'low': 0, 'mid': 1, 'high': 2}) if c.name == 'scenario' else c).itertuples())
put('tabDC', "\\begin{tabular}{@{}llrrrr@{}}\\toprule & & Direct & \\multicolumn{3}{c}{Indirect}\\\\\\cmidrule(l){4-6}\n"
    "Scenario & Year & $\\Delta$ & Total & $\\Delta$ & $\\Delta$ range\\\\\\midrule\n" + rows + "\\bottomrule\\end{tabular}")

lab = {'kc_scale': 'Crop-coefficient scale', 'alloc_molasses': 'Molasses allocation', 'yield_molasses': 'Molasses yield',
       'wue_closed_loop_air_cooled': 'WUE, closed-loop', 'wue_hybrid': 'WUE, hybrid', 'wue_evaporative': 'WUE, evaporative',
       'load_factor': 'Load factor', 'real_high_2030': 'High-path realisation (2030)'}
rows = ""
for sec, f in (('Ethanol', 'eth'), ('Data centre', 'dc')):
    for x in pd.read_csv(f'outputs/S6/{f}_sobol.csv').itertuples():
        if x.factor in lab:
            n3 = lambda v: f"{v:.3f}".replace("-", "$-$")
            rows += (f"{sec} & {lab[x.factor]} & {n3(x.S1)} & {n3(x.S1_lo)}--{n3(x.S1_hi)} & "
                     f"{n3(x.ST)} & {n3(x.ST_lo)}--{n3(x.ST_hi)}\\\\\n")
put('tabSobol', "\\begin{tabular}{@{}llrcrc@{}}\\toprule Sector & Factor & $S_1$ & 95\\% CI & $S_T$ & 95\\% CI\\\\\\midrule\n" + rows + "\\bottomrule\\end{tabular}")

o = pd.read_csv('results/tables/table8_exposure_overlap.csv')
rows = ""
for t, g in o.groupby('threshold'):
    hit = sorted(set(';'.join(g.exposure_districts.fillna('')).split(';')) - {''})
    n = int((g.exposure > 0).sum())
    rows += (f"{t*100:g}\\% & {g.strict.max()} & {n} & {int((g.mixed_A>0).sum())} & {int((g.mixed_B>0).sum())} & "
             f"{int((g.mixed_C>0).sum())} & {', '.join(hit) if hit else '--'}\\\\\n")
put('tabExp', "\\begin{tabular}{@{}lccccc>{\\raggedright\\arraybackslash}p{0.62in}@{}}\\toprule $\\theta$ & Strict & Exposure & A & B & C & District\\\\\\midrule\n"
    + rows + "\\bottomrule\\end{tabular}")

prov = [("Climate (2010--2025)", "IMD gridded rainfall and temperature", "Gov. primary"),
        ("Crop area, production", "DES district series, 2010--11 to 2022--23", "Gov. primary"),
        ("Groundwater", "CGWB 2025 district table; categories from stage of extraction", "Gov. primary, derived class"),
        ("Irrigated area, GW share", "State fractions with district net-irrigated share", "Proxy (state level)"),
        ("Reservoir storage", "WRD regional bulletins, 15 October", "Gov. primary, regional"),
        ("Drought 2026", "Relief and Rehabilitation GRs and annexures", "Gov. primary (read)"),
        ("Drought 2024, 2015--16", "IMD rainfall departure $\\le -20\\%$", "Derived"),
        ("Sugar statistics", "Sugar Commissionerate, 2020--21 to 2024--25", "Gov. primary, transcribed"),
        ("Distillery capacity", "State capacity, allocated top-down", "Gov. secondary + allocation"),
        ("Molasses recovery, allocation", "Secondary price and recovery leads", "Assumed / derived"),
        ("Data-centre capacity", "Broker city shares; facility disclosures", "Broker / operator"),
        ("PUE, WUE", "Industry survey; operator and literature ranges", "Secondary"),
        ("Grid water intensity", "CEA specific water use $\\times$ national thermal share", "Gov. primary + placeholder share"),
        ("Municipal supply", "BMC, TMC: secondary reports; PMC, NMMC: researcher-supplied", "Secondary / researcher")]
put('tabProv', "\\begin{tabular}{@{}>{\\raggedright\\arraybackslash}p{0.95in}>{\\raggedright\\arraybackslash}p{1.35in}>{\\raggedright\\arraybackslash}p{0.8in}@{}}\\toprule Input & Source & Type\\\\\\midrule\n"
    + "".join(f"{a} & {b} & {c}\\\\\n" for a, b, c in prov) + "\\bottomrule\\end{tabular}")
T.write_text(tex)
print("ok")
