#!/usr/bin/env python3
"""Cross-paper audit (paper/CONSISTENCY.md): headline numbers are recomputed from the pipeline outputs and must
appear in every paper; superseded wording and numbers must appear in none.

Run from the repository root after building the three PDFs. Exit code 1 if any check fails.
"""
import json, re, subprocess, sys
import pandas as pd

PAPERS = {"IEEE 6-page": "paper/pdf/IEEE_Conference_Paper_6pages_Ananya_Siriki.pdf",
          "IEEE complete": "paper/pdf/Complete_Research_Paper_Ananya_Siriki.pdf",
          "single-column": "paper/empirical/Complete_Research_Paper_Single_Column_Ananya_Siriki.pdf"}


def text(pdf):
    t = subprocess.run(["pdftotext", pdf, "-"], capture_output=True, text=True, check=True).stdout
    t = re.sub(r"-\n(?=[a-z])", "", t)          # rejoin hyphenated line breaks
    return re.sub(r"\s+", " ", t.replace("−", "-").replace("–", "-").replace(" ", " "))


# ---- recompute headline numbers from outputs
t1 = pd.read_csv("results/tables/table1_ethanol_incremental_mcm.csv")
def eth(ds, fs, yr): return t1[(t1.demand_scenario == ds) & (t1.feedstock_scenario == fs) & (t1.year == yr)].allocated.item()
t2 = pd.read_csv("results/tables/table2_datacentre_mld.csv").set_index(["scenario", "year"])
dc = pd.read_csv("outputs/S5/dc_isr.csv")
nm = dc[(dc.cluster.str.startswith("Navi")) & (dc.scenario == "high") & (dc.year == 2035)].isr_municipal.iloc[0] * 100
es = pd.read_csv("outputs/S6/eth_sobol.csv").set_index("factor")
ds_ = pd.read_csv("outputs/S6/dc_sobol.csv").set_index("factor")
ov = pd.read_csv("outputs/S5/overlap.csv")
ex = pd.read_csv("results/tables/table8_exposure_overlap.csv")
inc35 = t2.loc[("high", 2035)].direct_incremental_mld + t2.loc[("high", 2035)].indirect_incremental_mld
assert ov.n_overlap.max() == 0 and len(ov) == 432
assert ex[ex.threshold >= 0.05].exposure.max() == 0 and (ex[ex.threshold == 0.025].exposure > 0).sum() == 12

H = {  # label: string that must appear (as printed, rounded)
    "eth cane-heavy 2030": f"{eth('higher_blend', 'cane_heavy', 2030):,.0f}",
    "eth cane-heavy 2035": f"{eth('higher_blend', 'cane_heavy', 2035):,.0f}",
    "eth current-mix 2035": f"{eth('higher_blend', 'current_mix', 2035):,.0f}",
    "eth grain-pivot 2035 (abs)": f"{abs(eth('higher_blend', 'grain_pivot', 2035)):,.0f}",
    "eth zero-diversion 2035 (abs)": f"{abs(eth('higher_blend', 'zero_diversion', 2035)):,.0f}",
    "dc direct high 2030": f"{t2.loc[('high', 2030)].direct_incremental_mld:.1f}",
    "dc direct high 2035": f"{t2.loc[('high', 2035)].direct_incremental_mld:.1f}",
    "dc indirect inc high 2030": f"{t2.loc[('high', 2030)].indirect_incremental_mld:.0f}",
    "dc indirect inc high 2035": f"{t2.loc[('high', 2035)].indirect_incremental_mld:.0f}",
    "dc high 2035 total inc (Mm3)": f"{inc35 * 0.365:.0f} Mm",
    "Navi Mumbai ISR 2035": f"{nm:.2f}%",
    "Sobol ST molasses allocation": f"{es.loc['alloc_molasses'].ST:.2f}",
    "Sobol ST high-path realisation": f"{ds_.loc['real_high_2030'].ST:.2f}",
    "combinations": "432",
    "exposure 2.5% Thane": "Thane",
}
REQUIRED = {  # qualifications every paper must carry (review of 12 Dec 2026)
    "S1 > ST explained as estimator noise": r"estimator noise",
    "Thane exposure is not a strict hotspot": r"threshold-?sensitive exposure signal",
    "14x is a scenario-pair comparison": r"not (\S+ ){0,3}total sectoral (water )?use",  # allows a running header between words
}
FORBIDDEN = {  # superseded statements
    "old diversion definition": r"caused only by shifting cane",
    "storage called share of supply": r"(storage|surface)[^.]{0,60}(?<!not a )share of (local|annual) supply",
    "indirect totals as increment": r"(500 MLD|182 Mm|order of magnitude in the high|441 against 59|indirect water of 224 and 441)",
    "old share of extraction": r"about 1\.1% of extraction",
    "unhedged overlap": r"overlap (is|between sectors is) zero in all 432",
    "negative as removal": r"(removes 135|subtracts 1,188)",
    "funding placeholder": r"to be confirmed by the authors before submission; list any funder|Funding and competing-interest statements are to be confirmed",
    "drought GRs not read": r"Cited as reported in press coverage; the GR texts were not consulted",
    "net-new shown as zero": r"(net-new (column|framing)[^.]{0,40}reported as zero|is reported as zero)",
    "old low/mid explanation": r"whose water adds nothing",
    "literal tilde": r"et al\.~",
    "old uncentred S1 interval": r"1\.92",
    "broken apostrophe": r"\w+ (s dominance|s data-centre water problem)",
}

fail = 0
for name, pdf in PAPERS.items():
    t = text(pdf)
    miss = [k for k, v in H.items() if v not in t]
    bad = [k for k, rx in FORBIDDEN.items() if re.search(rx, t)]
    bad += [f"missing qualification: {k}" for k, rx in REQUIRED.items() if not re.search(rx, t)]
    print(f"{name}: {len(H) - len(miss)}/{len(H)} headline values found; superseded wording: {bad or 'none'}")
    for k in miss:
        print(f"   MISSING {k}: '{H[k]}'")
    fail += bool(miss or bad)
print("PASS" if not fail else "FAIL")
sys.exit(1 if fail else 0)
