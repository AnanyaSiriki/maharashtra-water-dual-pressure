"""Stage S4: available supply by groundwater unit (to district), reservoir basin per stress year, and city."""
from __future__ import annotations

import pandas as pd

from .config import Config

STRESS_YEAR_DATE = {"2024": 2024, "2026": 2026, "2015-16": 2015}
STRESSED_GW = {"semi_critical", "critical", "over_exploited"}


def run(t: dict[str, pd.DataFrame], cfg: Config) -> dict:
    problems, notes = [], []
    mmdd = cfg.method("stress_reference_date")
    month, day = (int(x) for x in mmdd.split("-"))

    gw = t["groundwater_units"].copy()
    gw["headroom_mcm"] = gw["extractable_mcm"] - gw["extraction_mcm"]
    gw["stressed"] = gw["category"].isin(STRESSED_GW)
    g = gw.groupby("district").agg(extractable_mcm=("extractable_mcm", "sum"),
                                    extraction_mcm=("extraction_mcm", "sum"),
                                    headroom_mcm=("headroom_mcm", "sum"),
                                    n_units=("unit_id", "count"),
                                    share_units_stressed=("stressed", "mean")).reset_index()
    g["gw_stressed"] = g["share_units_stressed"] > 0.5
    missing_gw = set(t["districts"]["district"]) - set(g["district"])
    if missing_gw:
        problems.append(f"no groundwater units mapped to districts: {sorted(missing_gw)}")

    rs = t["reservoir_storage"].copy()
    rows = []
    for sy, yr in STRESS_YEAR_DATE.items():
        target = pd.Timestamp(year=yr, month=month, day=day)
        win = rs[(rs["date"] - target).abs() <= pd.Timedelta(days=10)].copy()
        if win.empty:
            if sy == "2015-16":
                notes.append(f"2015-16 robustness case: NO reservoir storage within 10 days of {target.date()}; surface-water ISR not computed for this stress year (D-32)")
                continue
            problems.append(f"no reservoir storage within 10 days of {target.date()} (stress year {sy})")
            continue
        win["gap"] = (win["date"] - target).abs()
        near = win.sort_values("gap").groupby(["project","basin"]).head(1)
        b = near.groupby("basin")[["live_mcm", "design_live_mcm"]].sum().reset_index()
        b["stress_year"], b["date"] = sy, target.date().isoformat()
        b["frac"] = b["live_mcm"] / b["design_live_mcm"]
        # 10-year mean of the same date, from earlier years in the table
        hist = []
        for y in range(yr - 10, yr):
            tg = pd.Timestamp(year=y, month=month, day=day)
            w = rs[(rs["date"] - tg).abs() <= pd.Timedelta(days=10)]
            if len(w):
                w = w.assign(gap=(w["date"] - tg).abs()).sort_values("gap").groupby(["project","basin"]).head(1)
                hb = w.groupby("basin")[["live_mcm", "design_live_mcm"]].sum()
                hist.append((hb["live_mcm"] / hb["design_live_mcm"]).rename(y))
        if hist:
            m = pd.concat(hist, axis=1).mean(axis=1)
            b["mean10_frac"] = b["basin"].map(m)
            b["mean10_years"] = len(hist)
        else:
            b["mean10_frac"], b["mean10_years"] = float("nan"), 0
        rows.append(b)
    sw = pd.concat(rows, ignore_index=True) if rows else pd.DataFrame()
    basins_needed = set(t["districts"]["basin"])
    for sy in STRESS_YEAR_DATE:
        have = set(sw.loc[sw["stress_year"] == sy, "basin"]) if len(sw) else set()
        if sy == "2015-16" and not have:
            continue
        if basins_needed - have:
            problems.append(f"stress year {sy}: no storage for basins {sorted(basins_needed - have)}")

    mu = t["municipal"].sort_values("year").groupby("city").tail(1).copy()
    mu["gap_mld"] = mu["demand_mld"] - mu["supply_mld"]
    mu["stp_available_mld"] = mu["stp_treated_mld"]
    cities_needed = set(cfg.method("datacentre_cluster_city").values())
    clusters = set(t["datacentres"]["cluster"])
    unmapped = clusters - set(cfg.method("datacentre_cluster_city"))
    if unmapped:
        problems.append(f"data-centre clusters with no city mapping: {sorted(unmapped)}")
    used_cities = {cfg.method("datacentre_cluster_city")[c] for c in clusters if c in cfg.method("datacentre_cluster_city")}
    if used_cities - set(mu["city"]):
        problems.append(f"no municipal supply data for {sorted(used_cities - set(mu['city']))}")
    _ = cities_needed

    dr = t["drought_status"]
    for sy in STRESS_YEAR_DATE:
        have = set(dr.loc[dr["stress_year"] == sy, "district"])
        miss = set(t["districts"]["district"]) - have
        if miss:
            problems.append(f"drought status missing for stress year {sy}: {sorted(miss)[:6]}")
    if not dr.empty and dr.groupby("stress_year")["drought"].nunique().eq(1).all() and dr["district"].nunique() > 3:
        notes.append("drought status is uniform across districts in every stress year: check it is district-level, not a statewide label")

    irr = t["irrigation_source"]
    miss_irr = set(t["districts"]["district"]) - set(irr["district"])
    if miss_irr:
        problems.append(f"irrigation source share missing for {sorted(miss_irr)}")
    return {"gw_district": g, "sw_basin": sw, "municipal": mu, "drought": dr, "problems": problems, "notes": notes}
