"""Stage S2: ethanol water demand (Layer A crop blue water, Layer B process water), three framings."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from . import agro
from .config import Blocked, Config

MIN_PROD_T = {"sugarcane": 3_000.0, "maize_kharif": 0.0, "rice": 0.0}   # D-33 floors (researcher-delegated)
CANE_ROUTES = ("molasses", "cane_juice")
FEEDS = ("molasses", "cane_juice", "maize", "fci_rice", "damaged_foodgrains")
YEARS = (2025, 2030, 2035)
L_PER_M3 = 1000.0


def _blend(cfg: Config, demand_scen: str, year: int) -> float:
    ds = cfg.scenarios["ethanol"]["demand_scenarios"][demand_scen]
    if "blend_by_year" in ds:
        return 0.20 if year == 2025 else float(ds["blend_by_year"][year])
    return float(ds["blend"])


def _feed_shares(cfg: Config, feed_scen: str, current: dict[str, float]) -> dict[str, float]:
    if feed_scen == "current_mix":
        return current
    s = cfg.scenarios["ethanol"]["feedstock_scenarios"][feed_scen]
    sh = dict(s["shares"])
    out = {"molasses": sh.get("molasses", 0.0), "cane_juice": sh.get("cane_juice", 0.0),
           "maize": sh.get("kharif_maize", sh.get("maize", 0.0)), "fci_rice": sh.get("fci_rice", 0.0),
           "damaged_foodgrains": sh.get("damaged_foodgrains", 0.0)}
    if "grain_total" in sh:
        split = s.get("grain_split")
        if not isinstance(split, dict):
            raise Blocked(f"scenario.{feed_scen}.grain_split", "grain split not decided")
        out["maize"] += split.get("maize", 0.0)
        out["fci_rice"] += split.get("fci_rice", 0.0)
    tot = sum(out.values())
    if abs(tot - 1) > 1e-6:
        raise Blocked(f"scenario.{feed_scen}", f"feedstock shares sum to {tot}")
    return out


@dataclass
class Prepared:
    districts: list[str]
    et0: np.ndarray            # (d, 12) mm/day
    rain: np.ndarray           # (d, 12) mm/month
    kc: dict[str, np.ndarray]  # crop -> (12,)
    irr_ratio: dict[str, np.ndarray]   # crop -> (d,) irrigated_area / production  (ha per t)
    prod: dict[str, np.ndarray]        # crop -> (d,) production t (recent mean)
    q2025: dict[str, np.ndarray]       # feed -> (d,) litres ethanol 2025
    capshare: dict[str, np.ndarray]    # feed -> (d,) spatial share for future volumes
    excess_area: dict[str, np.ndarray] # crop -> (d,) ha excess irrigated area post-2018
    process_l_per_l: np.ndarray        # (d,) fresh process water per litre (capacity-weighted); nan if unknown
    notes: list[str]


def prepare(t: dict[str, pd.DataFrame], cfg: Config) -> Prepared:
    notes: list[str] = []
    dist = t["districts"].set_index("district")
    names = sorted(dist.index)
    d_ix = {d: i for i, d in enumerate(names)}
    nd = len(names)

    clim = t["climate_monthly"].groupby(["district", "month"])[["tmax_c", "tmin_c", "rain_mm"]].mean()
    et0 = np.full((nd, 12), np.nan)
    rain = np.full((nd, 12), np.nan)
    for d in names:
        if d not in clim.index.get_level_values(0):
            notes.append(f"no climate data for {d}")
            continue
        c = clim.loc[d].reindex(range(1, 13))
        et0[d_ix[d]] = agro.et0_hargreaves(c["tmax_c"].to_numpy(), c["tmin_c"].to_numpy(),
                                           float(dist.loc[d, "lat"]), np.arange(1, 13))
        rain[d_ix[d]] = c["rain_mm"].to_numpy()

    kc = {"sugarcane": np.array(cfg.get("eth.kc.sugarcane")),
          "maize_kharif": np.array(cfg.get("eth.kc.maize_kharif")),
          "rice": np.array(cfg.get("eth.kc.rice"))}

    cp = t["crop_panel"]
    ymax = int(cp["year"].max())
    # last three panel years (2023-25 where the panel reaches them; D-30 when it ends earlier)
    recent = cp[cp["year"].between(ymax - 2, ymax)].groupby(["crop", "district"])[["irrigated_area_ha", "production_t"]].mean()
    if ymax < 2025:
        notes.append(f"crop panel ends {ymax}: irrigated-area ratio uses {ymax - 2}-{ymax}, not 2023-25")
    proxy_irr = bool(cp["source_id"].astype(str).str.contains("PROXY").any())
    irr_ratio, prod = {}, {}
    for crop in kc:
        r = np.full(nd, np.nan)
        pr = np.zeros(nd)
        if crop in recent.index.get_level_values(0):
            sub = recent.loc[crop]
            for d, row in sub.iterrows():
                if d in d_ix and row["production_t"] > 0:
                    r[d_ix[d]] = row["irrigated_area_ha"] / row["production_t"]
                    pr[d_ix[d]] = row["production_t"]
        # small-denominator guard (D-33): a district with trivial production has an unstable irrigated-area/production ratio
        # (e.g. Ratnagiri sugarcane, 19 ha); it takes the production-weighted ratio of districts above the floor instead.
        floor = MIN_PROD_T[crop]
        ok = (pr >= floor) & ~np.isnan(r)
        small = (~ok) & ~np.isnan(r)
        if small.any() and ok.any():
            state_r = float(np.sum(r[ok] * pr[ok]) / pr[ok].sum())
            notes.append(f"small-denominator guard: {crop} irrigated/production ratio replaced by the producer-weighted ratio ({state_r:.2e} ha/t) "
                         f"for {sorted([str(x) for x in np.array(names)[small]])} (production < {floor:,.0f} t)")
            r[small] = state_r
        irr_ratio[crop], prod[crop] = r, pr

    # excess irrigated area after the 2018 policy (net-new framing)
    excess = {}
    for crop in ("sugarcane", "maize_kharif"):
        e = np.zeros(nd)
        if proxy_irr:
            # irrigated area is a fixed share of crop area, so its trend is the area trend: not estimable (D-30)
            excess[crop] = np.full(nd, np.nan)
            notes.append(f"net-new: NOT ESTIMATED for {crop}; irrigated area is a state-share proxy (D-30), net_new framing shows 0")
            continue
        sub = cp[cp["crop"] == crop]
        for d, g in sub.groupby("district"):
            pre = g[g["year"].between(2010, 2017)]
            post = g[g["year"].between(2019, 2025)]
            if len(pre) >= 5 and len(post) >= 3 and d in d_ix:
                slope, icpt = np.polyfit(pre["year"].astype(float), pre["irrigated_area_ha"].astype(float), 1)
                pred = icpt + slope * post["year"].astype(float)
                e[d_ix[d]] = max(0.0, float(post["irrigated_area_ha"].mean() - pred.mean()))
            elif d in d_ix:
                notes.append(f"net-new: too few panel years for {crop} in {d}")
        excess[crop] = e

    # 2025 production by distillery
    ds = t["distilleries"].copy()
    need_cap = ds["actual_supply_kl_2025"].isna()
    if need_cap.any():
        try:
            days, util = cfg.mid("eth.operating_days"), cfg.mid("eth.utilisation")
        except Blocked as b:
            raise Blocked(b.key, f"{int(need_cap.sum())} distilleries lack actual 2025 supply, and {b.reason}")
        ds.loc[need_cap, "actual_supply_kl_2025"] = ds.loc[need_cap, "capacity_klpd"] * days * util
        notes.append(f"{int(need_cap.sum())} distilleries: 2025 output estimated from capacity x days x utilisation")
    ds = ds[ds["commissioning_year"] <= 2025]
    q2025, capshare = {}, {}
    total_cap = ds.groupby("district")["capacity_klpd"].sum()
    for f in FEEDS:
        q = np.zeros(nd)
        c = np.zeros(nd)
        sub = ds[ds["feedstock"] == f]
        for d, g in sub.groupby("district"):
            q[d_ix[d]] = g["actual_supply_kl_2025"].sum() * 1000.0
            c[d_ix[d]] = g["capacity_klpd"].sum()
        q2025[f] = q
        if q.sum() > 0:          # future volumes keep the 2025 spatial pattern of that feedstock
            capshare[f] = q / q.sum()
        elif c.sum() > 0:
            capshare[f] = c / c.sum()
        else:
            tc = np.array([total_cap.get(d, 0.0) for d in names])
            capshare[f] = tc / tc.sum()
            notes.append(f"no 2025 capacity for {f}: future {f} volume placed by total distillery capacity")

    proc = np.full(nd, np.nan)
    known = ds.dropna(subset=["process_fresh_kld"])
    for d, g in known.groupby("district"):
        proc[d_ix[d]] = g["process_fresh_kld"].sum() / g["capacity_klpd"].sum()
    if len(known) < len(ds):
        notes.append(f"process water known for {len(known)} of {len(ds)} distilleries")

    return Prepared(names, et0, rain, kc, irr_ratio, prod, q2025, capshare, excess, proc, notes)


def blue_wf(prep: Prepared, kc_scale: np.ndarray | float = 1.0) -> dict[str, np.ndarray]:
    """Return per crop: IR m3/ha (draws, d) and WF m3/t (draws, d)."""
    out = {}
    ks = np.atleast_1d(np.asarray(kc_scale, dtype=float))
    for crop, kc in prep.kc.items():
        ir_mm = agro.irrigation_requirement_mm(kc, prep.et0, prep.rain, ks[:, None]).sum(axis=-1)  # (n, d)
        ir_m3_ha = ir_mm * 10.0
        out[crop] = {"ir_m3_ha": ir_m3_ha, "wf_m3_t": ir_m3_ha * prep.irr_ratio[crop][None, :]}
    return out


def _state_wf(wf: np.ndarray, prod: np.ndarray) -> np.ndarray:
    w = np.where(np.isnan(wf), 0, prod)
    return np.nansum(np.nan_to_num(wf) * w, axis=-1) / max(w.sum(), 1e-12)


def evaluate(prep: Prepared, cfg: Config, P: dict[str, np.ndarray], demand_scen: str, feed_scen: str,
             year: int) -> dict[str, np.ndarray]:
    """Vectorised demand (m3/yr) per district for one scenario-year. P values have shape (n,)."""
    n = len(next(iter(P.values())))
    wf = blue_wf(prep, P["kc_scale"])
    q25_tot = sum(v.sum() for v in prep.q2025.values())
    cur = {f: prep.q2025[f].sum() / q25_tot for f in FEEDS}
    if year == 2025:
        qd = {f: np.broadcast_to(prep.q2025[f], (n, len(prep.districts))) for f in FEEDS}
    else:
        sh = _feed_shares(cfg, feed_scen, cur)
        qy = q25_tot * _blend(cfg, demand_scen, year) / 0.20
        qd = {f: np.broadcast_to(qy * sh[f] * prep.capshare[f], (n, len(prep.districts))) for f in FEEDS}

    cane_wf = wf["sugarcane"]["wf_m3_t"]                         # (n, d)
    maize_state = _state_wf(wf["maize_kharif"]["wf_m3_t"], prep.prod["maize_kharif"])  # (n,)
    rice_state = _state_wf(wf["rice"]["wf_m3_t"], prep.prod["rice"])
    y = {f: P[f"yield_{f}"][:, None] for f in FEEDS}
    alloc = P["alloc_molasses"][:, None]

    m3_per_l = {
        "molasses": cane_wf / y["molasses"] * alloc,
        "cane_juice": cane_wf / y["cane_juice"],
        "maize": maize_state[:, None] / y["maize"],
        "fci_rice_embedded": rice_state[:, None] / y["fci_rice"],
        "dfg_embedded": rice_state[:, None] / y["damaged_foodgrains"],
    }
    alloc_dem = (np.nan_to_num(qd["molasses"] * m3_per_l["molasses"])
                 + np.nan_to_num(qd["cane_juice"] * m3_per_l["cane_juice"])
                 + np.nan_to_num(qd["maize"] * m3_per_l["maize"]))
    maize_dem = np.nan_to_num(qd["maize"] * m3_per_l["maize"])
    diversion_opportunity = np.nan_to_num(qd["cane_juice"] * cane_wf / y["cane_juice"])

    cane_ratio = (qd["molasses"] + qd["cane_juice"]).sum(axis=1) / max(
        (prep.q2025["molasses"] + prep.q2025["cane_juice"]).sum(), 1e-12)
    maize_ratio = qd["maize"].sum(axis=1) / max(prep.q2025["maize"].sum(), 1e-12) if prep.q2025["maize"].sum() > 0 \
        else np.zeros(n)
    net_new = (cane_ratio[:, None] * prep.excess_area["sugarcane"][None, :] * wf["sugarcane"]["ir_m3_ha"]
               + maize_ratio[:, None] * prep.excess_area["maize_kharif"][None, :] * wf["maize_kharif"]["ir_m3_ha"])

    q_all = sum(qd[f] for f in FEEDS)
    process = np.nan_to_num(prep.process_l_per_l[None, :] * q_all) / L_PER_M3

    return {
        "allocated": alloc_dem,
        "diversion": maize_dem,                       # cane routes add no new water in this framing
        "diversion_opportunity": diversion_opportunity,
        "net_new": np.nan_to_num(net_new),
        "fci_rice_embedded": np.nan_to_num(qd["fci_rice"] * m3_per_l["fci_rice_embedded"]),
        "dfg_embedded": np.nan_to_num(qd["damaged_foodgrains"] * m3_per_l["dfg_embedded"]),
        "layer_b_process": process,
        "litres": q_all,
    }


def mid_params(cfg: Config) -> dict[str, np.ndarray]:
    return {
        "kc_scale": np.array([1.0]),
        "alloc_molasses": np.array([cfg.mid("eth.alloc_molasses")]),
        **{f"yield_{f}": np.array([cfg.mid(k)]) for f, k in (("molasses", "eth.yield.molasses"),
                                                              ("cane_juice", "eth.yield.cane_juice"),
                                                              ("maize", "eth.yield.maize"),
                                                              ("fci_rice", "eth.yield.fci_rice"),
                                                              ("damaged_foodgrains", "eth.yield.dfg"))},
    }


def run(t: dict[str, pd.DataFrame], cfg: Config) -> dict:
    prep = prepare(t, cfg)
    P = mid_params(cfg)
    rows = []
    demand_scens = list(cfg.scenarios["ethanol"]["demand_scenarios"])
    feed_scens = list(cfg.scenarios["ethanol"]["feedstock_scenarios"])
    for ds_ in demand_scens:
        for fs in feed_scens:
            for yr in YEARS:
                res = evaluate(prep, cfg, P, ds_, fs, yr)
                for quantity, arr in res.items():
                    for i, d in enumerate(prep.districts):
                        rows.append((ds_, fs, yr, quantity, d, float(arr[0, i])))
    demand = pd.DataFrame(rows, columns=["demand_scenario", "feedstock_scenario", "year", "quantity", "district", "m3_per_yr"])
    base = demand[demand.year == 2025].drop(columns="year").rename(columns={"m3_per_yr": "base"})
    inc = demand[demand.year > 2025].merge(base, on=["demand_scenario", "feedstock_scenario", "quantity", "district"])
    inc["incremental_m3_per_yr"] = inc["m3_per_yr"] - inc["base"]

    wf = blue_wf(prep, 1.0)
    et0_annual = np.nansum(prep.et0 * agro.DAYS_IN_MONTH, axis=1)
    wf_tab = pd.DataFrame({"district": prep.districts, "et0_mm_yr": et0_annual,
                           "et0_min_mm_day": np.nanmin(prep.et0, axis=1), "et0_max_mm_day": np.nanmax(prep.et0, axis=1)})
    for crop in prep.kc:
        wf_tab[f"ir_{crop}_m3_ha"] = wf[crop]["ir_m3_ha"][0]
        wf_tab[f"wf_{crop}_m3_t"] = wf[crop]["wf_m3_t"][0]
    wf_tab["wf_cane_juice_l_per_l"] = wf_tab["wf_sugarcane_m3_t"] / P["yield_cane_juice"][0] * L_PER_M3
    wf_tab["wf_molasses_alloc_l_per_l"] = wf_tab["wf_sugarcane_m3_t"] / P["yield_molasses"][0] * P["alloc_molasses"][0] * L_PER_M3
    wf_tab["excess_cane_area_ha"] = prep.excess_area["sugarcane"]
    wf_tab["excess_maize_area_ha"] = prep.excess_area["maize_kharif"]
    return {"prep": prep, "demand": demand, "incremental": inc, "wf": wf_tab}
