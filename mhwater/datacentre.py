"""Stage S3: data-centre water demand (direct at site, indirect at power plants), by scenario and year."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from .config import Blocked, Config

YEARS = (2025, 2030, 2035)
SCENARIOS = ("low", "mid", "high")
COOL = ("closed_loop_air_cooled", "hybrid", "evaporative")
HOURS = 8760.0
STATUS_IN = {"low": {"operating", "under_construction"},
             "mid": {"operating", "under_construction", "allotted"}}


def direct_litres_per_year(it_kw, load_factor, wue_l_per_kwh):
    return np.asarray(it_kw) * load_factor * HOURS * wue_l_per_kwh


def mld(litres_per_year):
    return np.asarray(litres_per_year) / 365.0 / 1e6


def _mix(cfg: Config, year: int) -> dict[str, float]:
    m25, m35 = cfg.get("dc.cooling_mix.2025"), cfg.get("dc.cooling_mix.2035")
    for m in (m25, m35):
        if set(m) - set(COOL):
            raise Blocked("dc.cooling_mix", f"keys must be {COOL}, got {sorted(m)}")
    w = (year - 2025) / 10.0
    return {k: (1 - w) * m25.get(k, 0.0) + w * m35.get(k, 0.0) for k in COOL}


@dataclass
class Prepared:
    clusters: list[str]
    districts: list[str]
    # capacity in kW of IT load, shape (clusters,) per (scenario, year, component)
    # component: 'operating' (no realisation) or 'pipeline' (realisation applies); cooling split per type
    cap: dict  # year -> {"operating","uc","allotted","extra"}: (c,3) kW of IT load by cooling type
    cluster_district_share: np.ndarray  # (c, d) share of each cluster's capacity in each district
    totals_gw: pd.DataFrame
    notes: list[str]


def prepare(t: dict[str, pd.DataFrame], cfg: Config) -> Prepared:
    notes = []
    dc = t["datacentres"].copy()
    dc["it_mw"] = dc["it_mw"].astype(float)   # integer MW columns otherwise reject the PUE division
    if (dc["mw_basis"] == "facility").any():
        pue = cfg.mid("dc.pue")
        sel = dc["mw_basis"] == "facility"
        dc.loc[sel, "it_mw"] = dc.loc[sel, "it_mw"] / pue
        notes.append(f"{int(sel.sum())} facility-load capacities converted to IT load with PUE {pue}")
    clusters = sorted(dc["cluster"].unique())
    districts = sorted(dc["district"].unique())
    c_ix = {c: i for i, c in enumerate(clusters)}
    d_ix = {d: i for i, d in enumerate(districts)}

    def by_cluster_cooling(sub: pd.DataFrame, year: int) -> np.ndarray:
        arr = np.zeros((len(clusters), 3))
        mix = _mix(cfg, year)
        for _, r in sub.iterrows():
            kw = r["it_mw"] * 1000.0
            if r["cooling_type"] in COOL:
                arr[c_ix[r["cluster"]], COOL.index(r["cooling_type"])] += kw
            else:
                arr[c_ix[r["cluster"]]] += kw * np.array([mix[k] for k in COOL])
        return arr

    cap = {}
    rows = []
    hs = cfg.scenarios["datacentre"]["capacity_scenarios"]["high"]
    basis = cfg.get("dc.high.mw_basis")
    t2032 = float(hs["target_gw"]) * 1e6
    t2035 = float(hs["extrapolation_2032_to_2035"]["gross_2035_gw"]) * 1e6
    if basis == "facility":
        pue = cfg.mid("dc.pue")
        t2032, t2035 = t2032 / pue, t2035 / pue
    elif basis != "IT":
        raise Blocked("dc.high.mw_basis", f"must be 'IT' or 'facility', got {basis!r}")

    # Tiers, each with its own realisation rate (researcher assumption):
    #   operating (1.0, built) | uc = under construction (low_scenario rate)
    #   allotted (mid_scenario rate) | extra = capacity to reach the target path (high_scenario rate)
    base_total = None
    for year in YEARS:
        live = dc[dc["commissioning_year"] <= year]
        if year == 2025:
            op = by_cluster_cooling(live[live["status"].isin({"operating", "under_construction"})], year)
            uc = al = np.zeros_like(op)
            base_total = op.sum()
        else:
            op = by_cluster_cooling(live[live["status"] == "operating"], year)
            uc = by_cluster_cooling(live[live["status"] == "under_construction"], year)
            al = by_cluster_cooling(live[live["status"] == "allotted"], year)
        identified = op.sum() + uc.sum() + al.sum()
        if year == 2025:
            target = op.sum()
        elif year == 2030:
            target = base_total + (t2032 - base_total) * (2030 - 2025) / (2032 - 2025)
        else:
            target = t2035
        extra_total = max(0.0, target - identified)
        ann = live[live["status"] == "announced"].groupby("cluster")["it_mw"].sum()
        weights = np.array([ann.get(c, 0.0) for c in clusters])
        if weights.sum() == 0:
            weights = (op + uc + al).sum(1)
        weights = weights / weights.sum() if weights.sum() > 0 else np.full(len(clusters), 1 / len(clusters))
        mix = _mix(cfg, year)
        extra = np.outer(weights * extra_total, [mix[k] for k in COOL])
        if year > 2025 and target < identified:
            notes.append(f"{year}: identified pipeline ({identified/1e6:.2f} GW) exceeds the high target path ({target/1e6:.2f} GW); no extra capacity added")
        cap[year] = {"operating": op, "uc": uc, "allotted": al, "extra": extra}
        rows.append({"year": year, "operating_gw": op.sum() / 1e6, "under_construction_gw": uc.sum() / 1e6,
                     "allotted_gw": al.sum() / 1e6, "extra_to_target_gw": extra.sum() / 1e6,
                     "target_gw": target / 1e6})

    share_cd = np.zeros((len(clusters), len(districts)))
    for (c, d), g in dc.groupby(["cluster", "district"]):  # noqa: B007
        share_cd[c_ix[c], d_ix[d]] = g["it_mw"].sum()
    share_cd = share_cd / np.where(share_cd.sum(1, keepdims=True) > 0, share_cd.sum(1, keepdims=True), 1)
    return Prepared(clusters, districts, cap, share_cd, pd.DataFrame(rows), notes)


def realisation(cfg: Config, tier_scen: str, year: int) -> float:
    """Realisation rate of the tier that a scenario adds: low -> under construction, mid -> allotted, high -> extra."""
    if year == 2025:
        return 1.0
    return float(cfg.get(f"dc.realisation.{year}")[f"{tier_scen}_scenario"])


TIERS = {"low": ("uc",), "mid": ("uc", "allotted"), "high": ("uc", "allotted", "extra")}
TIER_RATE = {"uc": "low", "allotted": "mid", "extra": "high"}


def _kw(prep: Prepared, P: dict[str, np.ndarray], scen: str, year: int) -> np.ndarray:
    """IT kW by cluster and cooling type, shape (n, c, 3)."""
    c = prep.cap[year]
    n = len(P["load_factor"])
    kw = np.broadcast_to(c["operating"][None], (n,) + c["operating"].shape).copy()
    for tier in TIERS[scen]:
        kw += P[f"real_{TIER_RATE[tier]}_{year}"][:, None, None] * c[tier][None]
    return kw


def evaluate(prep: Prepared, P: dict[str, np.ndarray], scen: str, year: int) -> np.ndarray:
    """Direct water, litres/yr per cluster, shape (n, c). P: wue_<type>, load_factor, real_<tier>_<year>."""
    wue = np.stack([P[f"wue_{k}"] for k in COOL], axis=1)                 # (n, 3)
    return (_kw(prep, P, scen, year) * wue[:, None, :]).sum(-1) * P["load_factor"][:, None] * HOURS


def it_kw(prep: Prepared, P: dict[str, np.ndarray], scen: str, year: int) -> np.ndarray:
    return _kw(prep, P, scen, year).sum(-1)                               # (n, c)


def mid_params(cfg: Config) -> dict[str, np.ndarray]:
    P = {f"wue_{k}": np.array([cfg.mid(f"dc.wue.{k}")]) for k in COOL}
    P["load_factor"] = np.array([cfg.mid("dc.load_factor")])
    for s in SCENARIOS:
        for y in YEARS:
            P[f"real_{s}_{y}"] = np.array([realisation(cfg, s, y)])
    return P


def indirect(prep: Prepared, cfg: Config, t: dict[str, pd.DataFrame]) -> tuple[pd.DataFrame | None, list[str]]:
    notes = []
    try:
        pue, ewif = cfg.mid("dc.pue"), cfg.mid("dc.ewif")
        re_park, re_non = cfg.get("dc.re_share.park"), cfg.mid("dc.re_share.non_park")
        PU, EW, RN = cfg.get("dc.pue"), cfg.get("dc.ewif"), cfg.get("dc.re_share.non_park")
        bounds = {"low": (PU["low"], EW["low"], RN["high"]), "high": (PU["high"], EW["high"], RN["low"])}
    except Blocked as b:
        return None, [f"indirect water skipped (cut-order item 1): {b}"]
    dc = t["datacentres"]
    park_frac = dc.groupby("cluster").apply(
        lambda g: (g["it_mw"] * g["green_park"].astype(float)).sum() / max(g["it_mw"].sum(), 1e-12), include_groups=False)
    P = mid_params(cfg)
    rows = []
    plants = t.get("grid_plants")
    for scen in SCENARIOS:
        for year in YEARS:
            kw = it_kw(prep, P, scen, year)[0]
            re = np.array([park_frac.get(c, 0) * re_park + (1 - park_frac.get(c, 0)) * re_non for c in prep.clusters])
            kwh = kw * P["load_factor"][0] * HOURS * pue * (1 - re)
            litres = (kwh * ewif).sum()
            row = {"scenario": scen, "year": year, "indirect_l_per_yr": litres, "indirect_mld": float(mld(litres))}
            for b, (pu, ew, rn) in bounds.items():   # all three parameters at the low-water or high-water end
                reb = np.array([park_frac.get(c, 0) * re_park + (1 - park_frac.get(c, 0)) * rn for c in prep.clusters])
                row[f"indirect_mld_{b}"] = float(mld((kw * P["load_factor"][0] * HOURS * pu * (1 - reb) * ew).sum()))
            rows.append(row)
    df = pd.DataFrame(rows)
    if plants is not None and len(plants):
        notes.append("indirect water can be located at power plants by generation share (grid_plants table)")
    else:
        notes.append("indirect water not located: no grid_plants table")
    return df, notes


def run(t: dict[str, pd.DataFrame], cfg: Config) -> dict:
    prep = prepare(t, cfg)
    P = mid_params(cfg)
    rows = []
    for scen in SCENARIOS:
        for year in YEARS:
            lit = evaluate(prep, P, scen, year)[0]
            kw = it_kw(prep, P, scen, year)[0]
            for i, c in enumerate(prep.clusters):
                rows.append({"scenario": scen, "year": year, "cluster": c, "it_mw": kw[i] / 1000,
                             "direct_l_per_yr": lit[i], "direct_mld": float(mld(lit[i]))})
    direct = pd.DataFrame(rows)
    base = direct[direct.year == 2025][["scenario", "cluster", "direct_mld"]].rename(columns={"direct_mld": "base_mld"})
    inc = direct[direct.year > 2025].merge(base, on=["scenario", "cluster"])
    inc["incremental_mld"] = inc["direct_mld"] - inc["base_mld"]

    # calibration against declared clearance water
    dc = t["datacentres"]
    cal = dc.dropna(subset=["declared_fresh_kld"]).copy()
    cal_notes = []
    if len(cal):
        wue_type = {k: P[f"wue_{k}"][0] for k in COOL}
        mix25 = _mix(cfg, 2025)
        w = cal["cooling_type"].map(lambda ct: wue_type.get(ct, sum(mix25[k] * wue_type[k] for k in COOL)))
        # it_mw in the calibration frame must be IT load: facility-basis rows are converted with the same PUE as the capacity path
        pue = cfg.mid("dc.pue")
        it = cal["it_mw"].astype(float) / np.where(cal["mw_basis"] == "facility", pue, 1.0)
        cal["it_mw_used"] = it
        cal["modelled_kld"] = direct_litres_per_year(it * 1000, P["load_factor"][0], w) / 365 / 1000
        treated = cal.get("declared_treated_kld", pd.Series(0.0, index=cal.index)).fillna(0.0)
        cal["declared_total_kld"] = cal["declared_fresh_kld"] + treated
        # potable-only declarations are domestic supply, not cooling make-up: shown, never used as the comparator
        cal["ratio_vs_potable_only"] = cal["modelled_kld"] / cal["declared_fresh_kld"]
        cal["ratio_modelled_to_declared"] = cal["modelled_kld"] / cal["declared_total_kld"]
        if "declared_municipal_alloc_mld" in cal:
            cal["ratio_vs_municipal_alloc"] = cal["modelled_kld"] / (cal["declared_municipal_alloc_mld"] * 1000)
        cal_notes.append("calibration comparator = declared potable + treated-sewage KLD (cooling make-up is met from treated sewage); potable-only ratio and municipal-allocation ratio reported separately, not scored")
    ind, notes = indirect(prep, cfg, t)
    return {"prep": prep, "direct": direct, "incremental": inc, "calibration": cal, "indirect": ind,
            "notes": prep.notes + notes + cal_notes}
