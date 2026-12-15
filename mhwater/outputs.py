"""Stage S7: tables, figures and numbers.json (the paper's only source of numbers); paper number check."""
from __future__ import annotations

import json
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

SOBOL_LABELS = {
    "kc_scale": "Crop-coefficient scale", "alloc_molasses": "Molasses allocation", "yield_molasses": "Molasses yield",
    "yield_cane_juice": "Cane-juice yield", "yield_maize": "Maize yield", "yield_fci_rice": "FCI-rice yield",
    "yield_damaged_foodgrains": "Damaged-foodgrain yield", "wue_closed_loop_air_cooled": "WUE, closed-loop",
    "wue_hybrid": "WUE, hybrid", "wue_evaporative": "WUE, evaporative", "load_factor": "Load factor",
    "real_low_2030": "Low-path realisation (2030)", "real_mid_2030": "Mid-path realisation (2030)",
    "real_high_2030": "High-path realisation (2030)"}

STAMP = "NOT FOR PUBLICATION - built from SYNTHETIC test fixtures"


def _save(fig, path: Path, synthetic: bool):
    if synthetic:
        fig.text(0.5, 0.5, "SYNTHETIC TEST DATA", fontsize=28, color="red", alpha=0.25,
                 ha="center", va="center", rotation=30)
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)


def figures(stage_dir: dict[str, Path], out: Path, synthetic: bool) -> list[str]:
    out.mkdir(parents=True, exist_ok=True)
    made = []
    inc = pd.read_csv(stage_dir["S2"] / "ethanol_incremental.csv")
    sub = inc[inc["quantity"].isin(["allocated", "diversion", "net_new"])]
    tot = sub.groupby(["demand_scenario", "feedstock_scenario", "year", "quantity"])["incremental_m3_per_yr"].sum() / 1e6
    tab = tot.unstack("quantity").reset_index()
    fig, ax = plt.subplots(figsize=(11, 5))
    blend = {"e20_hold": "20% Hold", "higher_blend": "27/30% Blend"}
    feed = {"current_mix": "Current mix", "cane_heavy": "Cane-heavy", "grain_pivot": "Grain pivot",
            "zero_diversion": "Zero diversion"}
    labels = [f"{blend.get(r.demand_scenario, r.demand_scenario)} | {feed.get(r.feedstock_scenario, r.feedstock_scenario)} | {r.year}"
              for r in tab.itertuples()]
    x = np.arange(len(tab))
    # net-new is not estimated (state-level irrigation proxy), so it is not drawn as a zero bar
    for i, q in enumerate(["allocated", "diversion"]):
        if q in tab:
            ax.bar(x + (i - 0.5) * 0.38, tab[q], width=0.38,
                   label={"allocated": "Allocated", "diversion": "Diversion (maize water)"}[q])
    ax.set_xticks(x, labels, fontsize=10.5, rotation=35, ha="right")
    ax.tick_params(axis="y", labelsize=10.5)
    ax.set_ylabel("Incremental blue water vs 2025 (Mm³/yr)", fontsize=11)
    ax.set_title("Ethanol: incremental blue water by accounting framing (never summed; net-new not estimated)", fontsize=12)
    ax.axhline(0, color="k", lw=0.6)
    ax.legend(frameon=False, fontsize=11)
    _save(fig, out / "fig2_ethanol_by_framing.png", synthetic)
    made.append("fig2_ethanol_by_framing.png")

    d = pd.read_csv(stage_dir["S3"] / "dc_incremental.csv")
    piv = d.groupby(["scenario", "year"])["incremental_mld"].sum().unstack("year")
    piv = piv.reindex([c for c in ("low", "mid", "high") if c in piv.index] + [c for c in piv.index if c not in ("low", "mid", "high")])
    piv.index = [str(c).capitalize() for c in piv.index]
    fig, ax = plt.subplots(figsize=(6, 4))
    piv.plot.bar(ax=ax, rot=0)
    for cont in ax.containers:                       # value labels so the small low/mid bars stay readable
        ax.bar_label(cont, fmt="%.2f", fontsize=8, padding=2)
    ax.set_ylabel("Incremental direct water vs 2025 (MLD)")
    ax.set_xlabel("Capacity scenario")
    ax.set_title("Data centres: direct water by scenario (low = mid: no under-construction or allotted records)", fontsize=9)
    ax.legend(title="Year", frameon=False)
    _save(fig, out / "fig3_datacentre_scenarios.png", synthetic)
    made.append("fig3_datacentre_scenarios.png")

    e = pd.read_csv(stage_dir["S5"] / "ethanol_isr.csv")
    e = e[(e["framing"] == "allocated") & (e["demand_scenario"] == "higher_blend")
          & (e["feedstock_scenario"] == "current_mix") & (e["year"] == 2030)]
    if len(e):
        e = e.assign(isr=e[["isr_gw", "isr_sw"]].max(axis=1))
        top = e[e["stress_year"] == "2026"].nlargest(15, "isr")["district"]
        fig, ax = plt.subplots(figsize=(7, 5))
        for j, sy in enumerate(["2024", "2026"]):
            s = e[(e["stress_year"] == sy) & e["district"].isin(top)].set_index("district").reindex(top)
            ax.barh(np.arange(len(top)) + (j - 0.5) * 0.4, s["isr"], height=0.4, label=f"stress year {sy}")
        ax.set_yticks(np.arange(len(top)), top)
        ax.invert_yaxis()
        ax.set_xlabel("Incremental stress ratio (higher blend, current mix, allocated, 2030)")
        ax.legend(frameon=False)
        _save(fig, out / "fig4_ethanol_isr_normal_vs_drought.png", synthetic)
        made.append("fig4_ethanol_isr_normal_vs_drought.png")

    for sector in ("eth", "dc"):
        s = pd.read_csv(stage_dir["S6"] / f"{sector}_sobol.csv")
        # factors that do not enter this output (all indices exactly zero) are not drawn
        s = s[(s[["S1", "ST", "S1_lo", "S1_hi", "ST_lo", "ST_hi"]] != 0).any(axis=1)].reset_index(drop=True)
        fig, ax = plt.subplots(figsize=(6, 0.45 * len(s) + 1.5))
        y = np.arange(len(s))
        ax.barh(y - 0.2, s["S1"], height=0.4, xerr=[s["S1"] - s["S1_lo"], s["S1_hi"] - s["S1"]], label="first-order")
        ax.barh(y + 0.2, s["ST"], height=0.4, xerr=[s["ST"] - s["ST_lo"], s["ST_hi"] - s["ST"]], label="total")
        ax.set_yticks(y, [SOBOL_LABELS.get(f, f) for f in s["factor"]])
        ax.invert_yaxis()
        ax.set_xlabel("Sobol index (95% bootstrap interval)")
        ax.set_title("Ethanol" if sector == "eth" else "Data centres")
        ax.legend(frameon=False)
        _save(fig, out / f"fig6_sobol_{sector}.png", synthetic)
        made.append(f"fig6_sobol_{sector}.png")
    return made


def numbers(stage_dir: dict[str, Path], synthetic: bool) -> dict:
    N: dict = {"publishable": not synthetic, "stamp": STAMP if synthetic else "", "values": {}}

    def put(key, value, source, how):
        N["values"][key] = {"value": None if pd.isna(value) else float(value), "source": source, "how": how}

    inc = pd.read_csv(stage_dir["S2"] / "ethanol_incremental.csv")
    for (ds, fs, yr, q), v in inc.groupby(["demand_scenario", "feedstock_scenario", "year", "quantity"])["incremental_m3_per_yr"].sum().items():
        put(f"eth.inc_mcm.{ds}.{fs}.{yr}.{q}", v / 1e6, "S2/ethanol_incremental.csv", "sum over districts / 1e6")
    d = pd.read_csv(stage_dir["S3"] / "dc_incremental.csv")
    for (sc, yr), v in d.groupby(["scenario", "year"])["incremental_mld"].sum().items():
        put(f"dc.inc_mld.{sc}.{yr}", v, "S3/dc_incremental.csv", "sum over clusters")
    ind = stage_dir["S3"] / "dc_indirect.csv"
    if ind.exists():
        for row in _indirect_table(pd.read_csv(ind)).itertuples():
            put(f"dc.ind_total_mld.{row.scenario}.{row.year}", row.indirect_total_mld, "S3/dc_indirect.csv", "fleet total")
            put(f"dc.ind_inc_mld.{row.scenario}.{row.year}", row.indirect_incremental_mld, "S3/dc_indirect.csv",
                "fleet total minus the same scenario's 2025 total")
    e = pd.read_csv(stage_dir["S5"] / "ethanol_isr.csv")
    hcols = [c for c in e.columns if c.startswith("hotspot_")]
    for (ds, fs, yr, fr, sy), g in e.groupby(["demand_scenario", "feedstock_scenario", "year", "framing", "stress_year"]):
        for hc in hcols:
            put(f"eth.n_hotspots.{ds}.{fs}.{yr}.{fr}.{sy}.{hc[8:]}", g[hc].sum(), "S5/ethanol_isr.csv", f"count of districts with {hc}")
    dd = pd.read_csv(stage_dir["S5"] / "dc_isr.csv")
    for (sc, yr, sy), g in dd.groupby(["scenario", "year", "stress_year"]):
        for hc in [c for c in dd.columns if c.startswith("hotspot_")]:
            put(f"dc.n_hotspots.{sc}.{yr}.{sy}.{hc[8:]}", g[hc].sum(), "S5/dc_isr.csv", f"count of clusters with {hc}")
    o = pd.read_csv(stage_dir["S5"] / "overlap.csv")
    if len(o):
        put("overlap.max_districts", o["n_overlap"].max(), "S5/overlap.csv", "max overlap count over all scenario combinations")
    s = json.loads((stage_dir["S6"] / "summary.json").read_text())
    for sec in ("ethanol_total_inc_mcm", "dc_total_inc_mld"):
        for k in ("p05", "p50", "p95", "deterministic_mode"):
            put(f"mc.{sec}.{k}", s[sec][k], "S6/summary.json", f"{s[sec]['scenario']}, year {s['output_year']}")
    return N


NUM_RE = re.compile(r"(?<![\w.])[-+]?\d{1,3}(?:,\d{2,3})*(?:\.\d+)?(?![\w])|(?<![\w.])[-+]?\d+(?:\.\d+)?(?![\w])")


def check_paper(draft: Path, numbers_json: Path) -> list[str]:
    """List numbers in the draft that match no value in numbers.json (to its shown precision)."""
    vals = [v["value"] for v in json.loads(numbers_json.read_text())["values"].values() if v["value"] is not None]
    flagged = []
    for m in NUM_RE.finditer(draft.read_text()):
        tok = m.group(0)
        x = float(tok.replace(",", ""))
        if x.is_integer() and 1900 <= x <= 2100:
            continue  # years
        dec = len(tok.split(".")[1]) if "." in tok else 0
        tol = 0.5 * 10 ** (-dec)
        if not any(abs(x - v) <= tol or abs(x - round(v, dec)) < 1e-12 for v in vals):
            line = draft.read_text()[: m.start()].count("\n") + 1
            flagged.append(f"line {line}: {tok}")
    return flagged


# ---------------------------------------------------------------- maps
def _draw(ax, polys, values: dict, cmap, norm, edge: dict | None = None):
    from matplotlib.collections import PolyCollection
    names = list(polys)
    verts, cols, edges, lws = [], [], [], []
    for n in names:
        v = values.get(n, np.nan)
        for r in polys[n]:
            verts.append(r)
            cols.append(cmap(norm(v)) if np.isfinite(v) else (0.92, 0.92, 0.92, 1))
            hot = bool(edge and edge.get(n))
            edges.append("#b2182b" if hot else "#555555")
            lws.append(1.6 if hot else 0.3)
    pc = PolyCollection(verts, facecolors=cols, edgecolors=edges, linewidths=lws)
    ax.add_collection(pc)
    ax.autoscale_view()
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)


def _label(ax, polys, names, fontsize=7):
    """Write district names at their polygon centroids, with a white halo for legibility."""
    from matplotlib import patheffects
    from . import parsers
    for n in sorted(names):
        if n in polys:
            y, x = parsers.centroid(polys[n])   # centroid returns (lat, lon)
            ha = "center"
            if n == "Thane":                    # coastal: label over the sea so it does not cover Ahmednagar
                x, ha = x - 0.25, "right"
            ax.text(x, y, n, fontsize=fontsize, ha=ha, va="center", color="black",
                    path_effects=[patheffects.withStroke(linewidth=2.2, foreground="white")])


def maps(stage_dir: dict[str, Path], out: Path, synthetic: bool, geojson: Path | None,
         threshold: float = 0.05) -> tuple[list[str], list[str]]:
    """District maps: ethanol ISR with hotspots outlined, MC hotspot frequency, and the RQ3 overlap."""
    from matplotlib import colors
    from . import parsers
    notes, made = [], []
    if geojson is None or not Path(geojson).exists():
        return [], ["maps skipped: no district boundary file"]
    polys = {parsers.canon_district(k): v for k, v in parsers.polygons(geojson).items()}
    polys = {k: v for k, v in polys.items() if k}
    e = pd.read_csv(stage_dir["S5"] / "ethanol_isr.csv")
    if not set(e["district"]) & set(polys):
        return [], ["maps skipped: model districts do not match boundary names (expected for synthetic fixtures)"]
    hc = f"hotspot_{threshold:g}"
    sel = e[(e["framing"] == "allocated") & (e["demand_scenario"] == "higher_blend")
            & (e["feedstock_scenario"] == "current_mix") & (e["year"] == 2030)]
    sel = sel.assign(isr=sel[["isr_gw", "isr_sw"]].max(axis=1))
    sys_ = [y for y in ("2024", "2026", "2015-16") if y in set(sel["stress_year"].astype(str))]
    if sys_:
        vmax = max(np.nanpercentile(sel["isr"].replace([np.inf], np.nan).dropna(), 95), threshold * 2) if sel["isr"].notna().any() else 1
        norm = colors.Normalize(0, vmax)
        cmap = plt.get_cmap("YlOrBr")
        fig, axes = plt.subplots(1, len(sys_), figsize=(4.6 * len(sys_), 4.6))
        axes = np.atleast_1d(axes)
        for ax, sy in zip(axes, sys_):
            g = sel[sel["stress_year"].astype(str) == sy].set_index("district")
            _draw(ax, polys, g["isr"].to_dict(), cmap, norm, g[hc].to_dict())
            _label(ax, polys, set(g.index[g[hc].astype(bool)]) | {"Thane"})
            ax.set_title(f"Stress year {sy}", fontsize=10)
        cb = fig.colorbar(plt.cm.ScalarMappable(norm=norm, cmap=cmap), ax=list(axes), shrink=0.7,
                          ticks=np.arange(0, vmax + 1e-9, 0.05), format="%.2f")
        cb.set_label(f"ISR (outlined: hotspot, ISR ≥ {threshold:g})", fontsize=9)
        fig.suptitle("Ethanol, higher blend, current mix, allocated framing, 2030", fontsize=10)
        _save_noTight(fig, out / "fig5_ethanol_hotspot_map.png", synthetic)
        made.append("fig5_ethanol_hotspot_map.png")
    fq = stage_dir["S6"] / "eth_hotspot_frequency.csv"
    if fq.exists():
        f = pd.read_csv(fq).set_index("district")["hotspot_frequency"].to_dict()
        fig, ax = plt.subplots(figsize=(5.2, 4.8))
        norm = colors.Normalize(0, 1)
        cmap = plt.get_cmap("Purples")
        _draw(ax, polys, f, cmap, norm)
        fig.colorbar(plt.cm.ScalarMappable(norm=norm, cmap=cmap), ax=ax, shrink=0.7, label="Share of Monte Carlo draws as hotspot")
        ax.set_title("Ethanol hotspot frequency (uncertainty run)", fontsize=10)
        _save_noTight(fig, out / "fig5b_hotspot_frequency_map.png", synthetic)
        made.append("fig5b_hotspot_frequency_map.png")
    ov = pd.read_csv(stage_dir["S5"] / "overlap.csv")
    if len(ov) and "eth_hotspot_districts" in ov:
        o = ov[(ov["year"] == 2030) & (ov["dc_scenario"] == "high") & (ov["eth_demand_scenario"] == "higher_blend")
               & (ov["eth_feedstock_scenario"] == "current_mix") & (ov["framing"] == "allocated")]
        if len(o):
            r = o.sort_values("stress_year").iloc[0]
            ed = set(str(r["eth_hotspot_districts"]).split(";")) - {"nan", ""}
            dd = set(str(r["dc_hotspot_districts"]).split(";")) - {"nan", ""}
            code = {d: (3 if d in ed and d in dd else 1 if d in ed else 2 if d in dd else 0) for d in polys}
            cmap = colors.ListedColormap(["#f0f0f0", "#fdae61", "#74add1", "#b2182b"])
            _draw_cat = {k: float(v) for k, v in code.items()}
            fig, ax = plt.subplots(figsize=(5.2, 4.8))
            _draw(ax, polys, _draw_cat, cmap, colors.Normalize(0, 3))
            _label(ax, polys, (ed | dd | {"Thane"}) & set(polys))
            from matplotlib.patches import Patch
            ax.legend(handles=[Patch(color=c, label=l) for c, l in zip(cmap.colors, ["neither", "ethanol hotspot",
                                                                                     "data-centre hotspot", "both"])],
                      loc="lower right", frameon=True, framealpha=0.9, fontsize=8)
            ax.set_title(f"Overlap, 2030, stress year {r['stress_year']} (one illustrative combination)", fontsize=9)
            _save_noTight(fig, out / "fig7_overlap_map.png", synthetic)
            made.append("fig7_overlap_map.png")
    return made, notes


def _save_noTight(fig, path: Path, synthetic: bool):
    if synthetic:
        fig.text(0.5, 0.5, "SYNTHETIC TEST DATA", fontsize=28, color="red", alpha=0.25, ha="center", va="center", rotation=30)
    fig.savefig(path, dpi=200, bbox_inches="tight")
    plt.close(fig)


# ---------------------------------------------------------------- results export
def _indirect_table(ic: pd.DataFrame) -> pd.DataFrame:
    """Indirect water is computed for the whole fleet (a total). Report the total and the increment over the
    same scenario's 2025 value, so that it can sit beside the incremental direct water."""
    ic = ic.copy()
    base = ic[ic["year"] == 2025].set_index("scenario")
    out = ic[ic["year"] != 2025][["scenario", "year"]].copy()
    for src, tot in (("indirect_mld", "indirect_total_mld"), ("indirect_mld_low", "indirect_total_mld_low"),
                     ("indirect_mld_high", "indirect_total_mld_high")):
        if src in ic:
            vals = ic.loc[ic["year"] != 2025, src].to_numpy()
            out[tot] = vals
            out[tot.replace("total", "incremental")] = vals - base.loc[out["scenario"], src].to_numpy()
    return out


def export_results(stage_dir: dict[str, Path], nums: dict, results: Path) -> list[Path]:
    """results/numbers.json plus the summary tables the paper cites."""
    tabs = results / "tables"
    tabs.mkdir(parents=True, exist_ok=True)
    made = []
    (results / "numbers.json").write_text(json.dumps(nums, indent=2))
    made.append(results / "numbers.json")
    inc = pd.read_csv(stage_dir["S2"] / "ethanol_incremental.csv")
    t1 = (inc.groupby(["demand_scenario", "feedstock_scenario", "year", "quantity"])["incremental_m3_per_yr"].sum() / 1e6
          ).unstack("quantity").reset_index()
    t1.columns.name = None
    made.append(_w(t1.round(3), tabs / "table1_ethanol_incremental_mcm.csv"))
    d = pd.read_csv(stage_dir["S3"] / "dc_incremental.csv")
    t2 = d.groupby(["scenario", "year"])["incremental_mld"].sum().rename("direct_incremental_mld").reset_index()
    ind = stage_dir["S3"] / "dc_indirect.csv"
    if ind.exists():
        ic = pd.read_csv(ind)
        t2 = t2.merge(_indirect_table(ic), on=["scenario", "year"], how="left")
    made.append(_w(t2.round(3), tabs / "table2_datacentre_mld.csv"))
    e = pd.read_csv(stage_dir["S5"] / "ethanol_isr.csv")
    hcols = [c for c in e.columns if c.startswith("hotspot_")]
    t3 = e.groupby(["demand_scenario", "feedstock_scenario", "year", "framing", "stress_year"])[hcols].sum().reset_index()
    made.append(_w(t3, tabs / "table3_ethanol_hotspot_counts.csv"))
    dd = pd.read_csv(stage_dir["S5"] / "dc_isr.csv")
    made.append(_w(dd, tabs / "table4_datacentre_isr.csv"))
    made.append(_w(pd.read_csv(stage_dir["S5"] / "overlap.csv"), tabs / "table5_overlap.csv"))
    sob = pd.concat([pd.read_csv(stage_dir["S6"] / f"{s}_sobol.csv").assign(sector=s) for s in ("eth", "dc")])
    made.append(_w(sob.round(4), tabs / "table6_sobol.csv"))
    return made


def _w(df: pd.DataFrame, p: Path) -> Path:
    df.to_csv(p, index=False)
    return p
