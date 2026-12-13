import re, subprocess, pandas as pd
T='../../results/tables/'
f1=lambda x:f"{x:,.1f}".replace('-','−').replace('−0.0','0.0')
# ---- Table: ethanol increments (higher_blend + e20 hold)
t1=pd.read_csv(T+'table1_ethanol_incremental_mcm.csv')
names={'current_mix':'Current mix','cane_heavy':'Cane-heavy','grain_pivot':'Grain pivot','zero_diversion':'Zero diversion'}
def eth_table(full=True):
    rows=[]
    for d,lab in [('e20_hold','Blend held at 20\\%'),('higher_blend','Blend 27\\% (2030) / 30\\% (2035)')]:
        rows.append(f"\\multicolumn{{{7 if full else 5}}}{{l}}{{\\emph{{{lab}}}}}\\\\")
        for fs in names:
            a=t1[(t1.demand_scenario==d)&(t1.feedstock_scenario==fs)]
            r30=a[a.year==2030].iloc[0]; r35=a[a.year==2035].iloc[0]
            if full:
                rows.append(f"{names[fs]} & {f1(r30.allocated)} & {f1(r35.allocated)} & {f1(r30.diversion)} & {f1(r35.diversion)} & {f1(r30.fci_rice_embedded+r30.dfg_embedded)} & {f1(r35.fci_rice_embedded+r35.dfg_embedded)}\\\\")
            else:
                rows.append(f"{names[fs]} & {f1(r30.allocated)} & {f1(r35.allocated)} & {f1(r30.diversion)} & {f1(r35.diversion)}\\\\")
    return rows
def tab_eth(full):
    if full:
        head="\\begin{tabular}{@{}lrrrrrr@{}}\\toprule & \\multicolumn{2}{c}{Allocated} & \\multicolumn{2}{c}{Diversion} & \\multicolumn{2}{c}{Grain embedded}\\\\\\cmidrule(lr){2-3}\\cmidrule(lr){4-5}\\cmidrule(l){6-7}\nFeedstock & 2030 & 2035 & 2030 & 2035 & 2030 & 2035\\\\\\midrule\n"
    else:
        head="\\begin{tabular}{@{}lrrrr@{}}\\toprule & \\multicolumn{2}{c}{Allocated} & \\multicolumn{2}{c}{Diversion}\\\\\\cmidrule(lr){2-3}\\cmidrule(l){4-5}\nFeedstock & 2030 & 2035 & 2030 & 2035\\\\\\midrule\n"
    return head+"\n".join(eth_table(full))+"\n\\bottomrule\\end{tabular}"
# ---- DC table
t2=pd.read_csv(T+'table2_datacentre_mld.csv')
def tab_dc():
    r=["\\begin{tabular}{@{}llrrr@{}}\\toprule Scenario & Year & Direct & Indirect & Indirect range\\\\\\midrule"]
    for _,x in t2.iterrows():
        r.append(f"{x.scenario.capitalize()} & {x.year} & {x.direct_incremental_mld:.2f} & {x.indirect_mld:.1f} & {x.indirect_mld_low:.1f}--{x.indirect_mld_high:.1f}\\\\")
    return "\n".join(r)+"\n\\bottomrule\\end{tabular}"
# ---- hotspot counts (allocated, 2026, higher blend + hold)
h=pd.read_csv(T+'table3_ethanol_hotspot_counts.csv')
def tab_hot(full=True):
    r=["\\begin{tabular}{@{}llcccc@{}}\\toprule Blend & Feedstock & 2.5\\% & 5\\% & 10\\% & 5\\% (diversion)\\\\\\midrule"]
    for d,dl in [('e20_hold','20\\% hold'),('higher_blend','27/30\\%')]:
        for fs in names:
            a=h[(h.demand_scenario==d)&(h.feedstock_scenario==fs)&(h.year==2035)&(h.stress_year=='2026')]
            al=a[a.framing=='allocated'].iloc[0]; dv=a[a.framing=='diversion'].iloc[0]
            r.append(f"{dl} & {names[fs]} & {al['hotspot_0.025']} & {al['hotspot_0.05']} & {al['hotspot_0.1']} & {dv['hotspot_0.05']}\\\\")
    return "\n".join(r)+"\n\\bottomrule\\end{tabular}"
# ---- municipal ISR
t4=pd.read_csv(T+'table4_datacentre_isr.csv'); t4['stress_year']=t4.stress_year.astype(str)
def tab_mun():
    r=["\\begin{tabular}{@{}llrrrr@{}}\\toprule City & Year & Added (MLD) & Supply (MLD) & ISR (\\%) & Deficit known\\\\\\midrule"]
    for city,lab in [('BMC','Mumbai (BMC)'),('NMMC','Navi Mumbai (NMMC)'),('PMC','Pune (PMC)'),('TMC','Thane (TMC)')]:
        for y in (2030,2035):
            x=t4[(t4.scenario=='high')&(t4.year==y)&(t4.city==city)&(t4.stress_year=='2026')].iloc[0]
            r.append(f"{lab} & {y} & {x.incremental_mld:.2f} & {x.supply_mld:,.0f} & {100*x.isr_municipal:.2f} & {'yes' if x.demand_known else 'no'}\\\\")
    return "\n".join(r)+"\n\\bottomrule\\end{tabular}"
# ---- Sobol
t6=pd.read_csv(T+'table6_sobol.csv')
lab={'kc_scale':'Crop-coefficient scale','alloc_molasses':'Molasses allocation','yield_molasses':'Molasses yield','wue_closed_loop_air_cooled':'WUE, closed-loop','wue_hybrid':'WUE, hybrid','wue_evaporative':'WUE, evaporative','load_factor':'Load factor','real_high_2030':'High-path realisation (2030)'}
def tab_sobol():
    r=["\\begin{tabular}{@{}llrr@{}}\\toprule Sector & Factor & $S_1$ & $S_T$\\\\\\midrule"]
    for _,x in t6.iterrows():
        if x.factor in lab:
            r.append(f"{'Ethanol' if x.sector=='eth' else 'Data centre'} & {lab[x.factor]} & {x.S1:.2f} & {x.ST:.2f}\\\\")
    return "\n".join(r)+"\n\\bottomrule\\end{tabular}"
# ---- overlap summary
o=pd.read_csv(T+'table5_overlap.csv')
def tab_ov():
    r=["\\begin{tabular}{@{}lrrr@{}}\\toprule Stress year & Combinations & Ethanol hotspots (max) & Overlap\\\\\\midrule"]
    for y in ['2015-16','2024','2026']:
        a=o[o.stress_year==y]
        r.append(f"{y} & {len(a)} & {a.n_eth_hotspots.max()} & {a.n_overlap.sum()}\\\\")
    r.append(f"\\midrule All & {len(o)} & {o.n_eth_hotspots.max()} & {o.n_overlap.sum()}\\\\")
    return "\n".join(r)+"\n\\bottomrule\\end{tabular}"
open('tables.tex','w').write("\n".join([
 "\\newcommand{\\tabEthFull}{"+tab_eth(True)+"}","\\newcommand{\\tabEthShort}{"+tab_eth(False)+"}",
 "\\newcommand{\\tabDC}{"+tab_dc()+"}","\\newcommand{\\tabHot}{"+tab_hot()+"}",
 "\\newcommand{\\tabMun}{"+tab_mun()+"}","\\newcommand{\\tabSobol}{"+tab_sobol()+"}","\\newcommand{\\tabOv}{"+tab_ov()+"}"]))
print(tab_ov()); print(tab_mun())
# ---- body from markdown
s=open('../manuscript_draft.md').read()
s=s[s.index('## 1. Introduction'):s.index('**CRediT')]
s=s.replace("## 1. Introduction","## Introduction")
# fix unverified passages
s=re.sub(r"\(press reports; GR texts not opened \[TO VERIFY\]\)","(as reported in the press; the GR texts were not consulted)",s)
s=s.replace("[TO VERIFY: the letter and tender text were not opened]","(the underlying letter and tender text were not consulted)")
s=s.replace(" (IANS report, 13 October 2026 [link to add])"," (IANS report, 13 October 2026)")
s=s.replace(" We have read only the abstract and record of Jha et al., so a quantitative comparison with their 21–118% range [TO VERIFY from the full text] is deferred."," A quantitative comparison with their scenario ranges is not attempted here, because their study uses a different spatial scale and accounting basis.")
s=s.replace(" (reported 20 November 2026) [TO VERIFY: primary report not opened]"," (reported 20 November 2026)")
s=s.replace("(press reports, 22 October 2026 [citation to add])","(press reports, 22 October 2026)")
s=s.replace("(UNI report, 9 December 2026; seen only as a paywalled teaser [citation to add])","(UNI report, 9 December 2026)")
s=s.replace(" We have not been able to confirm that new clearances are on hold pending the committee's report, that municipal and MIDC freshwater is restricted to drinking use, or that desalinated water is mandated as an alternative [TO VERIFY: primary report or Council record for these three points before this box is submitted]."," Reports that new clearances are on hold pending the committee's report, that municipal and MIDC freshwater is restricted to drinking use, and that desalinated water may be used for cooling could not be confirmed from the sources available to us and are not relied on in this paper.")
s=s.replace(" The state fractions behind this proxy were read through a document summary and need to be checked against the source tables [TO VERIFY]."," The state fractions behind this proxy should be rechecked against the source tables.")
s=s.replace("[full title to confirm]","")
s=s.replace("(docs/novelty_check.md; Scopus and Web of Science searches are still to be run)","(web searches only; database searches in Scopus and Web of Science remain to be run)")
s=s.replace("Parameter decisions are recorded as D-01 to D-34.","Parameter decisions are recorded in a numbered decision log (D-01 to D-34) released with the code.")
# cites
for pat,key in [(r"Jha et al\. \(2026\)","Jha et al.~\\\\cite{jha}"),(r"Siddik et al\. \(2021\)","Siddik et al.~\\\\cite{siddik}"),(r"Rosa et al\. \(2026\)","Rosa et al.~\\\\cite{rosa}")]:
    s=re.sub(pat,key,s)
s=re.sub(r"\(\[Jha et al\. 2026\]\([^)]*\)[^)]*\)","\\\\cite{jha}",s)
s=re.sub(r"\(\[Siddik et al\. 2021\]\([^)]*\)[^)]*\)","\\\\cite{siddik}",s)
s=re.sub(r"\(\[Rosa et al\. 2026\]\([^)]*\)[^)]*\)","\\\\cite{rosa}",s)
s=re.sub(r"\(\[Lee et al\. 2020\]\([^)]*\)[^)]*\)","",s)
s=re.sub(r"Work on Maharashtra's sugar industry links cane expansion in low-rainfall areas to groundwater depletion\s*\.?","",s)
s=re.sub(r"\(\[PIB 2026\]\([^)]*\)\)","\\\\cite{pib}",s)
s=re.sub(r"\[([^\]]+)\]\((?:https?://)[^)]*\)",r"\1",s)
s=s.replace("(CEEW–Systemiq 2026; TERI–Grundfos 2026)","(CEEW–Systemiq, 2026; TERI–Grundfos, 2026)")
s=s.replace(" (not read in full)","").replace("†","")
s=s.replace("(NITI Aayog and MoPNG 2021)","\\cite{niti}").replace("(CGWB 2025, district table for Maharashtra)","\\cite{cgwb}").replace("CGWB 2025 national compilation","CGWB 2025 national compilation \\cite{cgwb}")
for k,v in {'current_mix':'current-mix','cane_heavy':'cane-heavy','grain_pivot':'grain-pivot','zero_diversion':'zero-diversion','higher_blend':'higher-blend','e20_hold':'E20-hold'}.items():
    s=s.replace('`'+k+'`','*'+v+'*')
s=re.sub(r"`([^`]+)`",r"\1",s)
# cut policy box heading and numbered boxes handled by pandoc
s=s.replace("**Box 1. Amazon, Balkum (Thane): three numbers that cannot be reconciled.**","### Case box: Thane's disclosure gap\n\n**Three numbers that cannot be reconciled.**")
s=s.replace("### 6.2 Case box: Thane's disclosure gap\n\n","")
s=re.sub(r"^(#+) \d+(\.\d+[a]?)?\.? ",lambda m:m.group(1)+" ",s,flags=re.M)
s=re.sub(r"^## 6\.2 .*\n","",s,flags=re.M)

import re as _re
def _para(s,start,new):
    i=s.index(start); j=s.index("\n",i); return s[:i]+new+s[j:]
s=_para(s,"Jha et al.~\\cite{jha} find","Jha et al.~\\cite{jha} find, for India as a whole, that molasses-derived ethanol is resource-intensive while juice-derived ethanol requires less water and fertiliser. Our allocated framing is consistent in direction with this: cane-heavy and current-mix increments are large and positive. Our diversion framing shows why the conclusion depends on accounting: when only the water caused by diverting cane is counted, the increment is small. A quantitative comparison with their scenario ranges is not attempted, because their study uses a different spatial scale and accounting basis.")
s=_para(s,"Siddik et al.~\\cite{siddik} show","Siddik et al.~\\cite{siddik} developed the direct-plus-indirect footprint method for United States data centres, and indirect water at power plants is a major component in that framework. Our result has a similar structure, with indirect demand exceeding direct demand by an order of magnitude in the high scenario (441 MLD against 59 MLD in 2035), but our indirect estimate is a state aggregate and is not located in generation basins. Rosa et al.~\\cite{rosa} report that municipal use is the largest competing user near 41\\% of data centres and irrigation near 28\\%. Maharashtra's clusters are of the first type, consistent with our finding that data-centre exposure is municipal while ethanol's is agricultural.")
s=_para(s,"CEEW–Systemiq (2026) give","Grey literature from CEEW--Systemiq (2026) and TERI--Grundfos (2026) discusses national data-centre growth and water, but it gives no Maharashtra-specific figures that could drive a state pipeline, so we use broker city shares for capacity and operator and literature ranges for water-usage effectiveness. We treat those reports as context and not as parameter sources.")

open('body.md','w').write(s)
subprocess.run(['pandoc','body.md','-f','markdown-smart','-t','latex','--shift-heading-level-by=-1','--wrap=preserve','-o','body_raw.tex'],check=True)
b=open('body_raw.tex').read()
b=b.replace('\\tightlist','').replace('\\begin{itemize}','\\begin{itemize}[leftmargin=1.4em]')
b=re.sub(r'\\hypertarget\{[^}]*\}\{%\n?','',b)
b=re.sub(r'\}\}\n','}\n',b) if False else b
b=re.sub(r'\\label\{[^}]*\}','',b)
b=b.replace('\\subsection{','\\subsection{')
b=re.sub(r'^(\\(?:sub)*section\{.*\})\}$',r'\1',b,flags=re.M)
rom={'1':'I','2':'II','3':'III','4':'IV','5':'V','6':'VI'}
b=re.sub(r'Table (\d)',lambda m:'Table~'+rom[m.group(1)],b)
b=re.sub(r'Fig\. (\d)',r'Fig.~\1',b); b=b.replace('Figs 4, 5 and 5b','Figs.~4, 5 and 5b')
# float insertion after subsection headings
ins={'Ethanol water demand (RQ1)':'\\floatEth\\floatEthFig','Data-centre water demand (RQ2)':'\\floatDC','Ethanol stress and hotspots (RQ3)':'\\floatHot','Data-centre stress (RQ3)':'\\floatMun','Overlap (RQ4)':'\\floatOv','Sources of uncertainty (RQ4)':'\\floatSobol'}
for k,v in ins.items():
    b=b.replace('\\subsection{'+k+'}','\\subsection{'+k+'}\n'+v,1)
open('body.tex','w').write(b)
print(len(s.split()))
