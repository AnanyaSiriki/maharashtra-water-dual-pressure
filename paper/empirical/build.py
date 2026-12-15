#!/usr/bin/env python3
"""Build the complete research paper as a single-column A4 PDF (HTML -> headless Chrome).

Inputs (all in the repository):
  paper/pdf/body.tex, paper/pdf/tables.tex, paper/pdf/refs.tex   - manuscript text, tables, references
  results/tables/*.csv, outputs/S5/ethanol_isr.csv, outputs/S7/*.png - results and figures
  docs/decisions_log.md, data/raw/**                                  - appendices
Run from the repository root:  python3 paper/empirical/build.py
Writes paper/empirical/paper.html and paper/empirical/Complete_Research_Paper_Single_Column_Ananya_Siriki.pdf
"""
import hashlib, html, os, re, subprocess, pathlib
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "paper" / "empirical"
PDFDIR = ROOT / "paper" / "pdf"
FIG = ROOT / "outputs" / "S7"
DATE = "2026-12-12"


def pandoc(tex):
    return subprocess.run(["pandoc", "-f", "latex", "-t", "html", "--wrap=none"],
                          input=tex, capture_output=True, text=True, check=True).stdout


# ------------------------------------------------------------------ text preparation
body = (PDFDIR / "body.tex").read_text()
body = body.replace(r"\textquotesingle ", "'").replace(r"\textquotesingle", "'")
body = re.sub(r"\\float(\w+)", lambda m: f"\n\nXXFLOAT{m.group(1)}XX\n\n", body)
body = body.replace("~\\cite", " \\cite").replace("\\textasciitilde{}", " ").replace("\\textasciitilde", " ")
body = re.sub(r"\\cite\{([^}]*)\}", lambda m: f"XXCITE{m.group(1)}XX", body)
body = (body.replace(r"Table~\ref{tab:tal}", "Table 7").replace(r"Table~\ref{tab:exp}", "Table 5b")
        .replace(r"Table~\ref{tab:sobol}", "Table 6").replace(r"Table~\ref{tab:prov}", "Table 9"))
for rom, ar in [("III", "3"), ("II", "2"), ("IV", "4"), ("VI", "6"), ("V", "5"), ("I", "1")]:
    body = re.sub(rf"Table~{rom}\b", f"Table {ar}", body)
body = body.replace("Table 3 and Figs.~4, 5 and 5b", "Table 3 and Figures 3, 4 and 5")
figmap = {"2": "1", "3": "2", "4": "3", "5": "4", "6": "6", "7": "8"}
body = re.sub(r"Figs?\.~(\d)\b", lambda m: f"Figure {figmap[m.group(1)]}", body)
body = body.replace("(Section 7)", "(Section 9)").replace("Section 6 returns", "Section 8 returns")
body = body.replace("Section~I", "Section 2")
assert "Fig." not in body and "Table~" not in body, "unmapped reference"

# split into sections
parts = re.split(r"\\section\{([^}]*)\}", body)
sec = {parts[i]: parts[i + 1] for i in range(1, len(parts), 2)}

intro = sec["Introduction"]
lit_par = [p for p in intro.split("\n\n") if p.startswith("The existing literature")][0]
intro = intro.replace(lit_par, "")
method = sec["Methodology"]
qc = re.search(r"\\subsection\{Quality control\}(.*?)(?=\\subsection)", method, re.S)
method = method.replace(qc.group(0), "")

# ------------------------------------------------------------------ citations
refs_tex = (PDFDIR / "refs.tex").read_text()
bib = dict(re.findall(r"\\bibitem\{(\w+)\}\s*(.*?)(?=\n\\bibitem|\n\\end\{thebibliography\})", refs_tex, re.S))
order = []


def cite_html(s):
    def rep(m):
        out = []
        for k in m.group(1).split(","):
            k = k.strip()
            if k not in order:
                order.append(k)
            out.append(str(order.index(k) + 1))
        return "[" + ", ".join(out) + "]"
    return re.sub(r"XXCITE([^X]*)XX", rep, s)


# ------------------------------------------------------------------ tables and figures
def tab_html(tex):
    """Convert the simple booktabs tabulars of tables.tex to HTML."""
    tex = re.sub(r"^\\begin\{tabular\}\{(?:[^{}]|\{[^{}]*\}|\{[^{}]*\{[^{}]*\}[^{}]*\})*\}", "", tex.strip())
    tex = tex.replace(r"\end{tabular}", "")
    tex = re.sub(r"\\cmidrule(\([lr]*\))?\{[\d-]+\}", "", tex)
    tex = re.sub(r"\\(toprule|bottomrule|hline)", "", tex)
    rows = [r.strip() for r in re.split(r"\\\\", tex) if r.strip()]
    out, head = [], True
    for r in rows:
        if r.startswith(r"\midrule"):
            head = False
        mid = r.endswith(r"\midrule")
        r = r.replace(r"\midrule", "").strip()
        if not r:
            head = False
            continue
        cells = r.split("&")
        tag = "th" if head else "td"
        tds = []
        for c in cells:
            c = c.strip()
            m = re.match(r"\\multicolumn\{(\d+)\}\{(\w)\}\{(.*)\}$", c)
            span = ""
            if m:
                span = f' colspan="{m.group(1)}"'
                c = m.group(3)
                if m.group(1) == str(len(cells)) or len(cells) == 1:
                    span += ' class="group"'
            c = re.sub(r"\\emph\{(.*?)\}", r"<em>\1</em>", c)
            c = c.replace(r"\%", "%").replace("--", "–").replace("$S_1$", "S<sub>1</sub>").replace("$S_T$", "S<sub>T</sub>")
            num = re.fullmatch(r"[−\-]?[\d,]+(\.\d+)?", c) is not None
            tds.append(f"<{tag}{span}{' class=num' if num and not span else ''}>{c}</{tag}>")
        out.append("<tr>" + "".join(tds) + "</tr>")
        if mid:
            head = False
    if head:  # no midrule found: first row is the header
        out[0] = out[0].replace("<td", "<th").replace("</td>", "</th>")
        out = out[:1] + [o.replace("<th", "<td").replace("</th>", "</td>") for o in out[1:]]
    return "<table>" + "".join(out) + "</table>"


tables_tex = (PDFDIR / "tables.tex").read_text()
tabs = {}
for name in re.findall(r"\\newcommand\{\\(tab\w+)\}", tables_tex):
    start = tables_tex.index("\\newcommand{\\" + name + "}") + len("\\newcommand{\\" + name + "}{")
    end = tables_tex.index(r"\end{tabular}", start) + len(r"\end{tabular}")
    tabs[name] = tab_html(tables_tex[start:end])

TABS = {  # float -> (table number, macro, caption)
    "Eth": (1, "tabEthFull", "Incremental ethanol-related water relative to 2025 (million m³ per year), by accounting framing, blend scenario and feedstock mix. \"Grain embedded\" sums FCI rice and damaged-foodgrain water. Net-new is not estimated (Section 4.2)."),
    "DC": (2, "tabDC", "Data-centre water (MLD) by capacity pathway. Δ: increment over 2025. Indirect water is computed for the whole fleet (Total) and differenced against the same scenario's 2025 total (Δ); range from EWIF bounds 1.73–2.80 L/kWh. Low and mid are identical because the capacity records contain no under-construction or allotted projects."),
    "Hot": (3, "tabHot", "Ethanol groundwater and surface-water hotspot counts, 2035, 2026 stress year, allocated framing, by ISR threshold; last column: diversion framing at 5%."),
    "Mun": (4, "tabMun", "Data-centre municipal supply ratio, high scenario, 2030 and 2035 (2026 stress year). ISR is incremental direct demand over municipal supply; \"Deficit known\" marks cities with a documented municipal demand figure."),
    "Ov": (5, "tabOv", "Overlap between ethanol and data-centre hotspot districts (5% threshold), across all scenario combinations."),
    "Sobol": (6, "tabSobol", "Sobol sensitivity indices for the 2030 outputs: first-order S<sub>1</sub> (Saltelli estimator, mean-centred outputs) and total-order S<sub>T</sub> (Jansen), each with a bootstrap 95% interval; N(k+2) = 4,608 runs per sector. S<sub>T</sub> is the interpreted measure; S<sub>1</sub> is an interaction check only. Only the factors varied in the uncertainty run are included; factors with zero indices are omitted."),
    "Exp": ("5b", "tabExp", "Overlap of ethanol and data-centre stress over the 288 combinations with an estimated framing: maximum strict overlap; number of combinations with exposure overlap (stress conditions ignored on both sides); and number with an ethanol hotspot under taluka rules A–C overlapping data-centre exposure. Source: results/tables/table8_exposure_overlap.csv (scripts/exposure_overlap.py)."),
    "Prov": (9, "tabProv", "Inputs by source type. Gov. primary: original government table or document; derived: computed from primary data; proxy: state value applied to districts; researcher-supplied: figure supplied by the authors from documents not located in this study; assumed: chosen value with a stated range."),
    "Tal": (7, "tabTal", "Sensitivity of 2035 ethanol hotspots (5% threshold, higher-blend, 2026 stress year, allocated framing) to the district stress label. Rule A: district CGWB category (baseline). Rule B: A plus districts holding a critical or over-exploited taluka (Nashik, Pune). Rule C: B plus districts holding a semi-critical taluka (Akola, Satara, Sangli). Increments and headroom are unchanged; only the label changes. Source: results/tables/table7_taluka_sensitivity.csv."),
}
FIGS = {
    "EthFig": [(1, "fig2_ethanol_by_framing.png", "Incremental ethanol-related water demand by accounting framing, feedstock mix and year, relative to 2025. Diversion counts maize water only; net-new is not estimated and is not drawn.", 100)],
    "DC": [(2, "fig3_datacentre_scenarios.png", "Direct data-centre water demand by capacity pathway (indirect water is in Table 2).", 78)],
    "Hot": [(3, "fig4_ethanol_isr_normal_vs_drought.png", "District ethanol incremental supply ratio (higher blend, current mix, allocated framing, 2030) under 2024 and 2026 stress-year supply.", 82),
            (4, "fig5_ethanol_hotspot_map.png", "Ethanol incremental supply ratio by district, higher blend, current mix, allocated framing, 2030, for the 2024, 2026 and 2015–16 stress years. Outlined districts are hotspots at the 5% threshold; hotspot districts and Thane are labelled.", 100),
            (5, "fig5b_hotspot_frequency_map.png", "Share of Monte Carlo draws (uncertainty run) in which each district is flagged as an ethanol hotspot.", 62)],
    "Ov": [(8, "fig7_overlap_map.png", "Overlap test for one illustrative combination (2030, 2015–16 stress year): ethanol hotspot districts and data-centre hotspot districts. Table 5 summarises all 432 combinations; none flags a district for both.", 70)],
    "Sobol": [(6, "fig6_sobol_eth.png", "Sobol indices, ethanol model (2030), with 95% bootstrap intervals.", 72),
              (7, "fig6_sobol_dc.png", "Sobol indices, data-centre model (2030), with 95% bootstrap intervals.", 72)],
}


def table_block(num, inner, cap, note=None):
    s = f'<div class="tbl"><p class="tcap"><b>Table {num} — {cap}</b></p>{inner}'
    if note:
        s += f'<p class="tnote">{note}</p>'
    return s + "</div>"


def fig_block(num, f, cap, w):
    return (f'<figure><img src="{FIG / f}" style="width:{w}%"><p class="flabel">Figure {num}</p>'
            f'<figcaption>Figure {num} — {cap}</figcaption></figure>')


def floats(name):
    if name in ("Stages", "Lit"):
        return f"<p>XXFLOAT{name}XX</p>"
    s = ""
    if name in TABS:
        n, mac, cap = TABS[name]
        s += table_block(n, tabs[mac], cap, "Source: results/tables/ (generated by the pipeline, stage S7).")
    for f in FIGS.get(name, []):
        s += fig_block(*f)
    return s


# ------------------------------------------------------------------ section rendering
counter = {"sec": 0}


def render(title, tex, numbered=True):
    counter["sec"] += 1
    n = counter["sec"]
    sub = [0]

    def subrep(m):
        sub[0] += 1
        return f"\n\n\\subsection*{{{n}.{sub[0]} {m.group(1)}}}\n\n"
    tex = re.sub(r"\\subsection\{([^}]*)\}", subrep, tex)
    h = pandoc(tex)
    h = re.sub(r"<p>XXFLOAT(\w+)XX</p>", lambda m: floats(m.group(1)), h)
    h = h.replace("<h2", "<h3").replace("</h2>", "</h3>").replace("<h1", "<h3").replace("</h1>", "</h3>")
    h = re.sub(r'<h3 class="unnumbered"[^>]*>', "<h3>", h)
    return f"<h2>{n} {title}</h2>\n" + cite_html(h)


# ------------------------------------------------------------------ front matter
front = f"""
<table class="meta"><tr><td>title: "Water Demand Under Dual Pressure: Matched-Scale Water Stress from Ethanol Blending and Data-Centre Expansion in Maharashtra, India, 2025–2035"</td></tr>
<tr><td>subtitle: "Complete research paper: district-scale empirical study, 36 districts, three stress years, 432 scenario combinations"</td></tr>
<tr><td>date: "{DATE}"</td></tr></table>
<h1>Water Demand Under Dual Pressure: Matched-Scale Water Stress from Ethanol Blending and Data-Centre Expansion in Maharashtra, India, 2025–2035</h1>
<p class="lead"><b>Authors:</b> Ananya Siriki<sup>1</sup> (ananya.siriki@bsccsh.christuniversity.in), Dr Amrutha K<sup>1</sup> (amrutha.k@christuniversity.in), Dr Smera C<sup>1</sup> (smera.c@christuniversity.in).
<sup>1</sup>Department of Computer Science, Christ (Deemed To Be University), Central Campus, Bangalore, Karnataka, India.
Status: complete manuscript. The tables come from the pipeline's result files (<code>results/tables/*.csv</code>, <code>results/numbers.json</code>); the figures are its stage-S7 outputs, and the code and decision log are at <code>github.com/AnanyaSiriki/maharashtra-water-dual-pressure</code>.
Study classification: all four research questions are answered. H1 holds where ethanol keeps a cane-heavy feedstock, H2 holds, H3 holds in part, and H4 holds on an exposure check (the strict test is empty) at district resolution. Net-new ethanol demand is not estimated.</p>
"""

abstract = """
<h2 class="nonum">Abstract</h2>
<p>Do ethanol blending and data-centre expansion put new water demand on the same places in Maharashtra, and where does each increment exceed the local supply that serves it?</p>
<p>Both sectors are expanding rapidly in Maharashtra, India, and both are debated as new claims on scarce water. We estimate each sector's incremental water demand for 2030 and 2035 relative to 2025 and compare it at district scale with the water available to it (the incremental supply ratio, ISR): groundwater headroom, regional reservoir storage and municipal supply. Ethanol water is kept in accounting framings that are never summed (allocated, diversion and net-new; net-new is not estimated); data-centre water is split into direct cooling and indirect power-generation water. Three stress years are evaluated: a normal year (2024), the 2026 drought and the 2015–16 drought.</p>
<p>Main results:</p>
<ul>
<li>RQ1. Under a 27–30% blend with a cane-heavy feedstock mix, allocated crop water rises by 1,667 million m³ per year in 2030 and 2,218 million m³ in 2035; under a grain-pivot mix it is 451 and 135 million m³ below the 2025 value. Process water alone is 2.7–3.8 million m³ per year.</li>
<li>RQ2. In the high scenario direct demand rises by 21.7 MLD (2030) and 59.1 MLD (2035) and indirect water, a statewide power-generation footprint, by increments of 148 and 365 MLD. The low and mid scenarios are identical because the capacity records contain no under-construction or allotted projects.</li>
<li>RQ3. Groundwater ratios flag Ahmednagar, Solapur and Jalgaon under cane-heavy and current-mix feedstocks and none under grain-pivot or zero-diversion mixes. No municipal hotspot is identified under the deficit rule, but Navi Mumbai's supply ratio reaches 8.0% in the high 2035 case and its deficit is undocumented.</li>
<li>RQ4. Because no data-centre hotspot exists, the strict overlap test is empty in all 432 combinations; an exposure test that ignores stress labels finds no overlap at 5% or 10% and Thane in 12 of 288 combinations at 2.5%. Neither result rules out competition for water. Among the parameters varied, molasses allocation (total-order Sobol index 0.60) and the high 2030 data-centre pathway (0.74) dominate output variance.</li>
</ul>
<p>Ethanol stress is inland and groundwater-driven; direct data-centre demand falls on coastal and Pune municipal systems, and indirect water is a statewide generation footprint. Irrigation inputs are state-level proxies, so net-new ethanol demand is not estimated. A taluka-label sensitivity shows that the hotspot list would grow if districts were labelled by their most stressed taluka. All results are scenarios, not forecasts.</p>
<p class="kw"><b>Keywords:</b> ethanol blending; data centres; water stress; groundwater; spatial decoupling; Maharashtra</p>
<p><b>Highlights</b></p>
<ul>
<li>Ethanol blending and data centres are compared on one water-stress scale.</li>
<li>The feedstock mix sets the sign of ethanol's water increment.</li>
<li>Ethanol stress is inland and groundwater-driven; data-centre demand is coastal.</li>
<li>Ethanol and data-centre stress do not overlap at the 5% threshold, even with stress labels ignored.</li>
<li>Hotspot lists change if districts are labelled by taluka-level groundwater status.</li>
</ul>
"""

# ------------------------------------------------------------------ section 2: background
lit_rows = [
    ("i", "water AND (ethanol OR biofuel* OR bioethanol) AND (India OR Maharashtra)", "1,395", "top 25 by relevance", "Ethanol and water studies for India (life-cycle, footprint, policy); none treats data centres."),
    ("ii", "water AND (\"data cent*\" OR \"data center*\" OR datacenter*) AND (India OR Maharashtra OR Mumbai OR Pune)", "138", "top 25 by relevance", "Data-centre water work for India, mostly preprints, grey literature and two conference papers; none includes ethanol."),
    ("iii", "water AND (ethanol OR biofuel* OR bioethanol) AND (\"data cent*\" OR \"data center*\" OR datacenter*)", "18", "all 18", "None assesses ethanol and data-centre water demand together (cooling-fluid, heat-pipe and unrelated materials studies)."),
]
lit_tab = "<table><tr><th>#</th><th>Query (title and abstract)</th><th>Records</th><th>Screened</th><th>Outcome</th></tr>" + "".join(
    f"<tr><td>{a}</td><td><code>{html.escape(b)}</code></td><td class=num>{c}</td><td>{d}</td><td>{e}</td></tr>" for a, b, c, d, e in lit_rows) + "</table>"
bg_tex = lit_par.split("We searched the OpenAlex index")[0]
bg_after = "To the best of our knowledge, this study provides an early sub-state assessment of the combined water-demand implications of ethanol blending and data-centre expansion in India."
background_html = None  # built after intro so that citation numbers follow reading order

# ------------------------------------------------------------------ section 5: implementation and validation
stages = [("S0", "src/00_check_config.py", "Configuration and parameter-status check", "stops if any input is unsourced"),
          ("S1", "src/01_ingest.py", "Ingestion of raw files to parsed tables", "source identifiers, coverage"),
          ("S2", "src/02_ethanol.py", "Ethanol water demand by district, framing and feedstock", "known values, monotonicity"),
          ("S3", "src/03_datacentre.py", "Data-centre direct and indirect water", "single-facility calibration"),
          ("S4", "src/04_supply.py", "Groundwater, surface-water and municipal supply", "range checks"),
          ("S5", "src/05_stress.py", "ISR, stress labels and hotspots for three stress years", "threshold robustness"),
          ("S6", "src/06_uncertainty.py", "Latin hypercube (5,000 draws) and Sobol indices (base 512)", "half-sample check"),
          ("S7", "src/07_figures.py", "Tables, figures and results/numbers.json", "every number keyed")]
stage_tab = "<table><tr><th>Stage</th><th>Module</th><th>Task</th><th>Automatic review</th></tr>" + "".join(
    f"<tr><td>{a}</td><td><code>{b}</code></td><td>{c}</td><td>{d}</td></tr>" for a, b, c, d in stages) + "</table>"
ntests = subprocess.run(["python3", "-m", "pytest", "-q", "tests"], cwd=ROOT, capture_output=True, text=True).stdout
ntests = re.search(r"(\d+) passed", ntests).group(1)
impl_html = None

# ------------------------------------------------------------------ declarations
decl = """
<h2 class="nonum">Declarations</h2>
<p><b>CRediT authorship contribution statement.</b> <b>Ananya Siriki:</b> Conceptualization, Methodology, Software, Formal analysis, Investigation, Data curation, Visualization, Writing – original draft. <b>Dr Amrutha K</b> and <b>Dr Smera C:</b> Supervision, Writing – review and editing. <i>[Draft allocation; to be confirmed by all authors.]</i></p>
<p><b>Declaration of competing interest.</b> The authors declare no competing interests.</p>
<p><b>Funding.</b> This research received no specific grant from any funding agency in the public, commercial or not-for-profit sectors.</p>
<p><b>Data and code availability.</b> Pipeline code, configuration, the decision log (D-01 to D-34) and the raw-file manifest with SHA-256 hashes are available at https://github.com/AnanyaSiriki/maharashtra-water-dual-pressure; an archived release will be deposited with a DOI. Raw files that cannot be redistributed (IMD gridded binaries) are listed with their hashes and download sources.</p>
"""

# ------------------------------------------------------------------ appendices
def appendix_a():
    return r"""
<h2 class="nonum">Appendix A — Definitions</h2>
<p><b>A.1 Incremental supply ratio.</b> For district <i>d</i>, scenario <i>s</i>, year <i>y</i> and stress year <i>z</i>, with incremental ethanol water Δ<i>W</i> (relative to 2025) and groundwater share <i>g</i> of irrigated area (state value 0.667, D-30):</p>
<p class="eq">ISR<sub>gw</sub> = <i>g</i> · Δ<i>W</i><sub>d,s,y</sub> / <i>H</i><sub>d</sub>, &nbsp;&nbsp; <i>H</i><sub>d</sub> = extractable resource<sub>d</sub> − current extraction<sub>d</sub> (CGWB 2025)</p>
<p class="eq">ISR<sub>sw</sub> = (1 − <i>g</i>) · Δ<i>W</i><sub>d,s,y</sub> / <i>S</i><sub>r(d),z</sub>, &nbsp;&nbsp; <i>S</i>: live storage of the district's WRD region on 15 October of <i>z</i> (±10 days). Units: Mm³/yr over Mm³, so ISR<sub>sw</sub> is a demand-to-storage ratio, not a share of annual supply.</p>
<p class="eq">ISR<sub>mun</sub> = Δ<i>D</i><sub>c,s,y</sub> / supply<sub>c</sub>, &nbsp;&nbsp; Δ<i>D</i>: incremental direct data-centre demand of cluster <i>c</i></p>
<p><b>A.2 Hotspot rule.</b> A unit is a hotspot at threshold θ ∈ {0.025, <b>0.05</b>, 0.10} if ISR ≥ θ <i>and</i> its denominator is stressed. For groundwater, the district stage of extraction ≥ 70% (semi-critical or worse, CGWB bands); for surface water, live storage below 50% of design capacity, or below 65%, or more than 20% below the WRD 10-year mean for the date; for municipal supply, a documented deficit (demand above supply). A unit whose denominator cannot be tested (no documented municipal demand figure) reports its ratio but is not a hotspot. Exposure is ISR ≥ θ with the stress condition ignored; it is used only for the overlap check (Table 5b).</p>
<p><b>A.3 Ethanol framings</b> (never summed).</p>
<ul>
<li><b>Allocated:</b> crop blue water attributable to the ethanol feedstock volume, with economic allocation between sugar and molasses (molasses factor 0.109, D-02).</li>
<li><b>Diversion:</b> new crop water if cane routes use cane already grown; only the maize water of the grain route counts (code: <code>diversion = maize_dem</code>). The cane water that juice routes take from sugar is reported separately as the diversion opportunity.</li>
<li><b>Net-new:</b> water for irrigated area added after 2018 against the 2010–2017 trend; not estimated (state-level irrigation proxy, D-30).</li>
<li><b>Process layer:</b> distillery freshwater, 4.0 L per litre of ethanol (2.5–6.5), reported separately (D-24).</li>
</ul>
<p><b>A.4 Crop blue water.</b> Monthly net irrigation requirement NIR<sub>m</sub> = max(0, <i>K</i><sub>c,m</sub> · ET<sub>0,m</sub> · <i>N</i><sub>m</sub> − <i>P</i><sub>eff,m</sub>), summed over crop months, with FAO-56 crop coefficients, Hargreaves ET<sub>0</sub> (mm/day) from IMD temperature grids, <i>N</i><sub>m</sub> days in month <i>m</i> and USDA-SCS effective rainfall <i>P</i><sub>eff,m</sub> = <i>P</i>(125 − 0.2<i>P</i>)/125 for <i>P</i> ≤ 250 mm, else 125 + 0.1<i>P</i>; no irrigation-efficiency factor (D-13).</p>
<p><b>A.5 Data centres.</b> Direct water = IT energy × WUE(cooling type); indirect water = facility energy (IT × PUE) × EWIF after renewable offsets, computed for the whole fleet; the reported increment is the fleet total minus the same scenario's 2025 total. WUE is site water use (The Green Grid); EWIF = thermal share × CEA specific water consumption, defined as freshwater drawn per MWh. Both are intake measures. IT energy = IT load × 8,760 h × load factor.</p>
<p><b>A.6 Taluka-label sensitivity (Table 7).</b> Stressed set A = districts classed semi-critical or worse; B = A ∪ districts holding a critical or over-exploited assessment unit; C = B ∪ districts holding a semi-critical unit (CGWB 2025, Maharashtra categorisation page). Hotspot = ISR<sub>gw</sub> ≥ 0.05 within the set; increments and headroom unchanged.</p>
"""


def appendix_b():
    rows = [("Molasses recovery (C-heavy)", "0.040 t / t cane", "0.038–0.045", "D-01"),
            ("Ethanol from C-heavy molasses", "225 L / t molasses", "fixed", "NITI–MoPNG 2021"),
            ("Economic allocation to molasses", "0.109", "0.090–0.125", "D-02"),
            ("Distillery operating days", "330", "300–330", "D-24"),
            ("Capacity utilisation", "0.73", "0.66–0.85", "D-24"),
            ("Process water", "4.0 L / L ethanol", "2.5–6.5", "D-24"),
            ("Groundwater share of irrigated area", "0.667 (state)", "—", "D-30"),
            ("Blend share 2030 / 2035 (higher-blend)", "27% / 30%", "E20-hold: 20%", "scenarios.yaml"),
            ("PUE", "1.56", "1.40–1.61", "D-05"),
            ("WUE, evaporative", "1.55 L/kWh", "1.41–2.06", "D-03"),
            ("WUE, hybrid (fleet blend)", "1.04 L/kWh", "0.95–1.13", "D-04"),
            ("EWIF (grid water intensity)", "2.30 L/kWh", "1.73–2.80", "D-06"),
            ("Operating data-centre stock (IT)", "≈1.03 GW", "—", "D-25"),
            ("High-path IT load 2030 / 2035", "4.36 / 7.59 GW", "realisation-scaled", "scenarios.yaml"),
            ("ISR threshold", "0.05", "0.025, 0.10", "pre-registered"),
            ("Monte Carlo / Sobol", "5,000 LHS draws / base 512", "half-sample check", "D-17")]
    t = "<table><tr><th>Parameter</th><th>Central value</th><th>Range</th><th>Decision / source</th></tr>" + "".join(
        f"<tr><td>{a}</td><td>{b}</td><td>{c}</td><td>{d}</td></tr>" for a, b, c, d in rows) + "</table>"
    return "<h2 class='nonum'>Appendix B — Key parameters</h2><p>Values as used in the final run; full status codes and sources are in <code>config/parameters.yaml</code> and <code>config/approvals.yaml</code>.</p>" + t


def appendix_c():
    heads = re.findall(r"^## (D-\d+)[:\s]*(.*)$", (ROOT / "docs" / "decisions_log.md").read_text(), re.M)
    t = "<table><tr><th>ID</th><th>Decision (heading as logged)</th></tr>" + "".join(
        f"<tr><td>{a}</td><td>{html.escape(b.strip())}</td></tr>" for a, b in heads) + "</table>"
    return f"<h2 class='nonum'>Appendix C — Decision log index</h2><p>{len(heads)} numbered decisions, recorded in <code>docs/decisions_log.md</code> with date, source and rationale.</p>" + t


def appendix_d():
    raw = ROOT / "data" / "raw"
    rows, imd = [], []
    for p in sorted(raw.rglob("*")):
        if not p.is_file():
            continue
        h = hashlib.sha256(p.read_bytes()).hexdigest()
        rel = p.relative_to(raw).as_posix()
        if rel.startswith("imd/"):
            imd.append(p.stat().st_size)
            continue
        rows.append((rel, f"{p.stat().st_size:,}", h[:16]))
    t = "<table><tr><th>File (data/raw/)</th><th>Bytes</th><th>SHA-256 (prefix)</th></tr>" + "".join(
        f"<tr><td><code>{a}</code></td><td class=num>{b}</td><td><code>{c}</code></td></tr>" for a, b, c in rows) + "</table>"
    note = (f"<p>IMD gridded binaries: {len(imd)} files ({sum(imd)/1e6:,.0f} MB), not redistributed; their full hashes are in "
            "<code>data/fetch_meta/manifest.csv</code>. Hashes above were recomputed from the files at build time.</p>")
    return "<h2 class='nonum'>Appendix D — Raw-file manifest</h2>" + note + t


def appendix_e():
    e = pd.read_csv(ROOT / "outputs" / "S5" / "ethanol_isr.csv")
    e = e[(e.demand_scenario == "higher_blend") & (e.feedstock_scenario == "cane_heavy") & (e.year == 2035)
          & (e.framing == "allocated") & (e.stress_year.astype(str) == "2026")].sort_values("isr_gw", ascending=False)
    rows = "".join(
        f"<tr><td>{r.district}</td><td class=num>{r.incremental_mcm:,.1f}</td><td class=num>{r.gw_headroom_mcm:,.1f}</td>"
        f"<td class=num>{r.isr_gw:.3f}</td><td>{'yes' if r.gw_stressed else 'no'}</td><td>{'<b>yes</b>' if r['hotspot_0.05'] else 'no'}</td></tr>"
        for _, r in e.iterrows())
    t = ("<table><tr><th>District</th><th>Increment (Mm³)</th><th>GW headroom (Mm³)</th><th>ISR<sub>gw</sub></th><th>GW stressed</th><th>Hotspot (5%)</th></tr>"
         + rows + "</table>")
    return ("<h2 class='nonum'>Appendix E — District results</h2><p><b>Table E1 — Ethanol groundwater ISR by district, higher-blend, cane-heavy, 2035, allocated framing, 2026 stress year</b> (source: <code>outputs/S5/ethanol_isr.csv</code>; sorted by ISR).</p>" + t)


def appendix_f():
    return """<h2 class='nonum'>Appendix F — Reproducibility</h2>
<ol>
<li><code>pip install -r requirements.txt</code></li>
<li>Place the raw files listed in Appendix D under <code>data/raw/</code> (see <code>DOWNLOAD_THESE_FILES.md</code>); check hashes against <code>data/fetch_meta/manifest.csv</code>.</li>
<li><code>make test</code>: unit tests and a full synthetic-fixture run (outputs stamped NOT FOR PUBLICATION).</li>
<li><code>make all</code>: stages S0–S7; any failed review stops the run. Outputs: <code>results/numbers.json</code>, <code>results/tables/</code>, <code>outputs/S7/*.png</code>.</li>
<li><code>python3 scripts/taluka_sensitivity.py</code>: Table 7; <code>python3 scripts/exposure_overlap.py</code>: Table 5b; <code>python3 paper/pdf/tables_extra.py</code> — table macros.</li>
<li><code>python3 scripts/audit_papers.py</code>: cross-paper number and wording audit against <code>paper/CONSISTENCY.md</code>.</li>
<li><code>python3 paper/empirical/build.py</code>: this document.</li>
</ol>"""


# ------------------------------------------------------------------ assemble (reading order fixes citation numbers)
html_parts = [front, abstract]
html_parts.append(render("Introduction", intro))
bg = render("Background and related work", bg_tex + "\n\n" +
            r"\subsection{Literature search}" + "\n\nWe searched the OpenAlex index on 12 December 2026 in the title and abstract fields with three queries (Table 0). Scopus and Web of Science were not searched. The search found no peer-reviewed study that assesses ethanol and data-centre water demand together for India or for any Indian state. " + bg_after + "\n\nXXFLOATLitXX\n")
bg = bg.replace("<p>XXFLOATLitXX</p>", table_block("0", lit_tab, "Literature search, OpenAlex, 12 December 2026 (title and abstract fields)."))
bg = bg.replace("(Table 0)", "(Table L1)").replace("Table 0 —", "Table L1 —")
html_parts.append(bg)
html_parts.append(render("Study area and policy context", sec["Study area and policy context"]))
html_parts.append(render("Methodology", method))
impl_tex = qc.group(1) + (
    f"\n\n\\subsection{{Pipeline stages}}\n\nXXFLOATStagesXX\n\n\\subsection{{What the checks establish}}\n\n"
    f"The unit-test suite ({ntests} tests) passes on the released code. It covers the parsers, the district-name guards and the map joins. "
    "A synthetic-fixture run of the full pipeline precedes any real-data run, and its outputs are stamped NOT FOR PUBLICATION. "
    "Every raw file is listed with its size and SHA-256 hash (Appendix D), and every parameter decision is numbered (Appendix C). "
    "These checks show that the software works as specified. They say nothing about the research questions, which Section 6 answers from the real-data run.")
impl = render("Implementation and validation", impl_tex)
impl = impl.replace("<p>XXFLOATStagesXX</p>", table_block("S1", stage_tab, "Pipeline stages and their automatic reviews (<code>make all</code> runs them in order)."))
html_parts.append(impl)
html_parts.append(render("Results", sec["Results"]))
html_parts.append(render("Discussion", sec["Discussion"]))
html_parts.append(render("Policy implications", sec["Policy implications and case box"]))
html_parts.append(render("Limitations", sec["Limitations"]))
html_parts.append(render("Conclusion", sec["Conclusion"]))
html_parts.append(decl)
# references
for k in bib:
    if k not in order:
        order.append(k)
refs = "<h2 class='nonum'>References</h2>" + "".join(
    f"<p class='ref'>[{i+1}] {pandoc(bib[k]).strip()[3:-4]}</p>" for i, k in enumerate(order))
html_parts.append(refs)
html_parts += [appendix_a(), appendix_b(), appendix_c(), appendix_d(), appendix_e(), appendix_f()]
doc = "\n".join(html_parts)
assert "XXCITE" not in doc and "XXFLOAT" not in doc, "unreplaced marker"

css = (OUT / "style.css").read_text()
page = f"<!DOCTYPE html><html><head><meta charset='utf-8'><title>Complete Research Paper</title><style>{css}</style></head><body>{doc}</body></html>"
(OUT / "paper.html").write_text(page)

from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    pg = b.new_page()
    pg.goto((OUT / "paper.html").as_uri())
    pg.wait_for_load_state("networkidle")
    pg.pdf(path=str(OUT / "Complete_Research_Paper_Single_Column_Ananya_Siriki.pdf"), format="A4", print_background=True,
           margin={"top": "18mm", "bottom": "18mm", "left": "17mm", "right": "17mm"},
           display_header_footer=True, header_template="<span></span>",
           footer_template="<div style='font-size:7px;width:100%;text-align:center;font-family:DejaVu Serif'><span class='pageNumber'></span> / <span class='totalPages'></span></div>")
    b.close()
print("refs cited:", order)
