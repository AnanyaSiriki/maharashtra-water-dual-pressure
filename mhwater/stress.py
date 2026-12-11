"""Stage S5: incremental stress ratios, hotspots (pre-registered rule) and the sector-overlap test."""
from __future__ import annotations

import numpy as np
import pandas as pd

from .config import Config

FRAMINGS = ("allocated", "diversion", "net_new")
STRESS_YEARS = ("2024", "2026", "2015-16")
SY_YEAR = {"2024": 2024, "2026": 2026, "2015-16": 2015}


def thresholds(cfg: Config) -> list[float]:
    return sorted({float(cfg.get("stress.isr_threshold")), *map(float, cfg.get("stress.isr_robustness"))})


def surface_stressed(sw_row: pd.Series, cfg: Config) -> tuple[bool, bool]:
    severe = sw_row["frac"] < cfg.get("stress.low_storage.severe")
    moderate = sw_row["frac"] < cfg.get("stress.low_storage.moderate")
    m10 = sw_row.get("mean10_frac")
    if pd.notna(m10):
        moderate = moderate or sw_row["frac"] < (1 - cfg.get("stress.low_storage.below_mean")) * m10
    return bool(severe), bool(moderate or severe)


def ethanol_isr(eth_inc: pd.DataFrame, sup: dict, t: dict[str, pd.DataFrame], cfg: Config) -> pd.DataFrame:
    thr = thresholds(cfg)
    gwd = sup["gw_district"].set_index("district")
    irr = t["irrigation_source"].set_index("district")["gw_share"]
    basin = t["districts"].set_index("district")["basin"]
    sw = sup["sw_basin"].set_index(["stress_year", "basin"])
    dr = sup["drought"].set_index(["district", "stress_year"])["drought"]
    inc = eth_inc[eth_inc["quantity"].isin(FRAMINGS)]
    rows = []
    for _, r in inc.iterrows():
        d = r["district"]
        mcm = r["incremental_m3_per_yr"] / 1e6
        gws = float(irr.get(d, np.nan))
        head = float(gwd["headroom_mcm"].get(d, np.nan))
        gw_part, sw_part = mcm * gws, mcm * (1 - gws)
        no_head = head <= 0
        isr_gw = np.nan if no_head or np.isnan(head) else gw_part / head
        for sy in STRESS_YEARS:
            key = (sy, basin.get(d))
            if key in sw.index:
                srow = sw.loc[key]
                isr_sw = sw_part / srow["live_mcm"] if srow["live_mcm"] > 0 else np.nan
                sev, sw_str = surface_stressed(srow, cfg)
            else:
                isr_sw, sev, sw_str = np.nan, False, False
            gw_str = bool(gwd["gw_stressed"].get(d, False))
            out = {**{k: r[k] for k in ("demand_scenario", "feedstock_scenario", "year", "district")},
                   "framing": r["quantity"], "stress_year": sy, "incremental_mcm": mcm,
                   "gw_share": gws, "gw_headroom_mcm": head, "gw_no_headroom": no_head,
                   "isr_gw": isr_gw, "isr_sw": isr_sw, "gw_stressed": gw_str,
                   "sw_stressed": sw_str, "sw_severe": sev,
                   "drought": bool(dr.get((d, sy), False))}
            for th in thr:
                hot_gw = gw_str and ((not np.isnan(isr_gw) and isr_gw >= th) or (no_head and gw_part > 0))
                hot_sw = sw_str and not np.isnan(isr_sw) and isr_sw >= th
                out[f"hotspot_{th:g}"] = bool(hot_gw or hot_sw)
            rows.append(out)
    return pd.DataFrame(rows)


def dc_isr(dc_inc: pd.DataFrame, sup: dict, t: dict[str, pd.DataFrame], cfg: Config) -> pd.DataFrame:
    thr = thresholds(cfg)
    cmap = cfg.method("datacentre_cluster_city")
    mu_all = t["municipal"]
    rows = []
    for _, r in dc_inc.iterrows():
        city = cmap.get(r["cluster"])
        for sy in STRESS_YEARS:
            m = mu_all[(mu_all["city"] == city) & (mu_all["year"] == SY_YEAR[sy])]
            used_year = SY_YEAR[sy]
            if m.empty:
                m = mu_all[mu_all["city"] == city].sort_values("year").tail(1)
                used_year = int(m["year"].iloc[0]) if len(m) else None
            if m.empty:
                continue
            m = m.iloc[0]
            isr = r["incremental_mld"] / m["supply_mld"] if m["supply_mld"] > 0 else np.nan
            gap = m["demand_mld"] - m["supply_mld"]          # NaN when no municipal demand figure exists (D-34)
            demand_known = bool(not np.isnan(gap))
            out = {"scenario": r["scenario"], "year": r["year"], "cluster": r["cluster"], "city": city,
                   "stress_year": sy, "municipal_year_used": used_year, "incremental_mld": r["incremental_mld"],
                   "supply_mld": m["supply_mld"], "gap_mld": gap, "isr_municipal": isr,
                   "city_stressed": bool(gap > 0), "demand_known": demand_known}
            for th in thr:
                out[f"hotspot_{th:g}"] = bool(gap > 0 and not np.isnan(isr) and isr >= th)
                out[f"isr_only_{th:g}"] = bool(not np.isnan(isr) and isr >= th)   # ignores the deficit test; the only signal where demand is unknown
            rows.append(out)
    return pd.DataFrame(rows)


def overlap(eth: pd.DataFrame, dcs: pd.DataFrame, dc_prep, cfg: Config) -> pd.DataFrame:
    th = float(cfg.get("stress.isr_threshold"))
    col = f"hotspot_{th:g}"
    cl_d = {c: [dc_prep.districts[j] for j in np.nonzero(dc_prep.cluster_district_share[i])[0]]
            for i, c in enumerate(dc_prep.clusters)}
    rows = []
    for (yr, sy), e in eth.groupby(["year", "stress_year"]):
        for (dscen,), dsub in dcs[(dcs["year"] == yr) & (dcs["stress_year"] == sy)].groupby(["scenario"]):
            dc_districts = {d for c in dsub.loc[dsub[col], "cluster"] for d in cl_d.get(c, [])}
            for (es, fs, fr), esub in e.groupby(["demand_scenario", "feedstock_scenario", "framing"]):
                eth_d = set(esub.loc[esub[col], "district"])
                rows.append({"year": yr, "stress_year": sy, "dc_scenario": dscen, "eth_demand_scenario": es,
                             "eth_feedstock_scenario": fs, "framing": fr, "threshold": th,
                             "n_eth_hotspots": len(eth_d), "n_dc_hotspot_districts": len(dc_districts),
                             "overlap_districts": ";".join(sorted(eth_d & dc_districts)),
                             "eth_hotspot_districts": ";".join(sorted(eth_d)),
                             "dc_hotspot_districts": ";".join(sorted(dc_districts)),
                             "n_overlap": len(eth_d & dc_districts)})
    return pd.DataFrame(rows)


def run(eth_inc, dc_inc, dc_prep, sup, t, cfg) -> dict:
    e = ethanol_isr(eth_inc, sup, t, cfg)
    d = dc_isr(dc_inc, sup, t, cfg)
    o = overlap(e, d, dc_prep, cfg) if len(e) and len(d) else pd.DataFrame()
    return {"ethanol_isr": e, "dc_isr": d, "overlap": o}
