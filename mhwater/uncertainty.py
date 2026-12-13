"""Stage S6: Latin Hypercube Monte Carlo, Sobol indices (Saltelli first-order, Jansen total), hotspot frequency."""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats
from scipy.stats import qmc

from . import datacentre, ethanol
from .config import Config


def factor_table(cfg: Config, year: int) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(ethanol factors, data-centre factors): name, low, mode, high, key."""
    eth = [("kc_scale", "eth.kc_scale"), ("alloc_molasses", "eth.alloc_molasses"),
           ("yield_molasses", "eth.yield.molasses"), ("yield_cane_juice", "eth.yield.cane_juice"),
           ("yield_maize", "eth.yield.maize"), ("yield_fci_rice", "eth.yield.fci_rice"),
           ("yield_damaged_foodgrains", "eth.yield.dfg")]
    rows = []
    for name, key in eth:
        v = cfg.get(key)
        rows.append({"factor": name, "low": v["low"], "mode": v["mid"], "high": v["high"], "key": key})
    e = pd.DataFrame(rows)
    rows = []
    for k in datacentre.COOL:
        v = cfg.get(f"dc.wue.{k}")
        rows.append({"factor": f"wue_{k}", "low": v["low"], "mode": v["mid"], "high": v["high"], "key": f"dc.wue.{k}"})
    v = cfg.get("dc.load_factor")
    rows.append({"factor": "load_factor", "low": v["low"], "mode": v["mid"], "high": v["high"], "key": "dc.load_factor"})
    lo, hi = cfg.get("dc.realisation.range")
    for s in ("low", "mid", "high"):
        m = datacentre.realisation(cfg, s, year)
        rows.append({"factor": f"real_{s}_{year}", "low": lo, "mode": min(max(m, lo), hi), "high": hi,
                     "key": "dc.realisation.range"})
    return e, pd.DataFrame(rows)


def _triang_ppf(u: np.ndarray, low, mode, high) -> np.ndarray:
    if high <= low:
        return np.full_like(u, low, dtype=float)
    c = (mode - low) / (high - low)
    return stats.triang.ppf(u, c, loc=low, scale=high - low)


def sample(ft: pd.DataFrame, u: np.ndarray) -> dict[str, np.ndarray]:
    return {r.factor: _triang_ppf(u[:, i], r.low, r.mode, r.high) for i, r in enumerate(ft.itertuples())}


def _fill_fixed(P: dict, cfg: Config, kind: str, n: int) -> dict:
    base = ethanol.mid_params(cfg) if kind == "eth" else datacentre.mid_params(cfg)
    out = {k: np.repeat(v, n) for k, v in base.items()}
    out.update(P)
    return out


def sobol(f, ft: pd.DataFrame, n_base: int, seed: int, n_boot: int = 200) -> pd.DataFrame:
    k = len(ft)
    sob = qmc.Sobol(d=2 * k, scramble=True, seed=seed).random(n_base)
    A, B = sob[:, :k], sob[:, k:]
    fA, fB = f(sample(ft, A)), f(sample(ft, B))
    fAB = []
    for i in range(k):
        ABi = A.copy()
        ABi[:, i] = B[:, i]
        fAB.append(f(sample(ft, ABi)))
    rng = np.random.default_rng(seed)

    def est(idx):
        var = np.var(np.concatenate([fA[idx], fB[idx]]))
        if var <= 0:
            return np.zeros(k), np.zeros(k)
        # Saltelli (2010) first-order estimator on centred outputs: subtracting the sample mean leaves the
        # estimand unchanged but removes the large-mean noise that otherwise makes S1 intervals extremely wide
        # (same practice as SALib). The total-order (Jansen) estimator is unaffected by centring.
        mu = np.mean(np.concatenate([fA[idx], fB[idx]]))
        s1 = np.array([np.mean((fB[idx] - mu) * (fAB[i][idx] - fA[idx])) / var for i in range(k)])
        st = np.array([0.5 * np.mean((fA[idx] - fAB[i][idx]) ** 2) / var for i in range(k)])
        return s1, st

    full = np.arange(n_base)
    s1, st = est(full)
    half1, halft = est(full[: n_base // 2])
    boots = [est(rng.integers(0, n_base, n_base)) for _ in range(n_boot)]
    b1 = np.array([b[0] for b in boots])
    bt = np.array([b[1] for b in boots])
    return pd.DataFrame({"factor": ft["factor"], "S1": s1, "S1_lo": np.percentile(b1, 2.5, 0), "S1_hi": np.percentile(b1, 97.5, 0),
                         "ST": st, "ST_lo": np.percentile(bt, 2.5, 0), "ST_hi": np.percentile(bt, 97.5, 0),
                         "S1_half": half1, "ST_half": halft})


def run(eth_prep, dc_prep, sup, t, cfg: Config) -> dict:
    year = int(cfg.method("uncertainty_output_year"))
    seed = int(cfg.method("seed"))
    n = int(cfg.method("lhs_draws"))
    nb = int(cfg.method("sobol_base_samples"))
    eth_ft, dc_ft = factor_table(cfg, year)
    thr = float(cfg.get("stress.isr_threshold"))

    # --- ethanol: statewide incremental allocated demand, and district hotspot frequency (stress year 2024) ---
    from .stress import surface_stressed
    gwd = sup["gw_district"].set_index("district")
    irr = t["irrigation_source"].set_index("district")["gw_share"]
    basin = t["districts"].set_index("district")["basin"]
    sw = sup["sw_basin"].set_index(["stress_year", "basin"])
    dists = eth_prep.districts
    gws = np.array([irr.get(d, np.nan) for d in dists])
    head = np.array([gwd["headroom_mcm"].get(d, np.nan) for d in dists])
    gw_str = np.array([bool(gwd["gw_stressed"].get(d, False)) for d in dists])
    live = np.array([sw.loc[("2024", basin[d]), "live_mcm"] if ("2024", basin[d]) in sw.index else np.nan for d in dists])
    sw_str = np.array([surface_stressed(sw.loc[("2024", basin[d])], cfg)[1] if ("2024", basin[d]) in sw.index else False
                       for d in dists])

    def eth_inc(P, ds="e20_hold", fs="current_mix"):
        Pn = _fill_fixed(P, cfg, "eth", len(next(iter(P.values()))))
        a = ethanol.evaluate(eth_prep, cfg, Pn, ds, fs, year)["allocated"]
        b = ethanol.evaluate(eth_prep, cfg, Pn, ds, fs, 2025)["allocated"]
        return (a - b) / 1e6                        # MCM, (n, d)

    def eth_total(P):
        return eth_inc(P, "higher_blend").sum(1)

    u = qmc.LatinHypercube(d=len(eth_ft), seed=seed).random(n)
    inc = eth_inc(sample(eth_ft, u), "higher_blend")
    with np.errstate(divide="ignore", invalid="ignore"):
        isr_gw = np.where(head > 0, inc * gws / head, np.nan)
        isr_sw = inc * (1 - gws) / live
    hot = (gw_str & ((isr_gw >= thr) | ((head <= 0) & (inc * gws > 0)))) | (sw_str & (isr_sw >= thr))
    eth_freq = pd.DataFrame({"district": dists, "hotspot_frequency": hot.mean(0),
                             "inc_mcm_p05": np.percentile(inc, 5, 0), "inc_mcm_p50": np.percentile(inc, 50, 0),
                             "inc_mcm_p95": np.percentile(inc, 95, 0)})
    eth_tot = inc.sum(1)
    eth_det = float(eth_inc({r.factor: np.array([r.mode]) for r in eth_ft.itertuples()}, "higher_blend").sum(1)[0])
    eth_sob = sobol(eth_total, eth_ft, nb, seed)

    # --- data centres: statewide incremental direct MLD (high scenario), cluster hotspot frequency ---
    mu = sup["municipal"].set_index("city")
    cmap = cfg.method("datacentre_cluster_city")
    sup_mld = np.array([mu["supply_mld"].get(cmap.get(c), np.nan) for c in dc_prep.clusters])
    gap = np.array([mu["gap_mld"].get(cmap.get(c), np.nan) for c in dc_prep.clusters])

    def dc_inc(P, scen="high"):
        Pn = _fill_fixed(P, cfg, "dc", len(next(iter(P.values()))))
        a = datacentre.evaluate(dc_prep, Pn, scen, year)
        b = datacentre.evaluate(dc_prep, Pn, scen, 2025)
        return datacentre.mld(a - b)                 # (n, c)

    def dc_total(P):
        return dc_inc(P).sum(1)

    u2 = qmc.LatinHypercube(d=len(dc_ft), seed=seed + 1).random(n)
    dinc = dc_inc(sample(dc_ft, u2))
    with np.errstate(divide="ignore", invalid="ignore"):
        dhot = (gap > 0) & (dinc / sup_mld >= thr)
    dc_freq = pd.DataFrame({"cluster": dc_prep.clusters, "hotspot_frequency": dhot.mean(0),
                            "inc_mld_p05": np.percentile(dinc, 5, 0), "inc_mld_p50": np.percentile(dinc, 50, 0),
                            "inc_mld_p95": np.percentile(dinc, 95, 0)})
    dc_tot = dinc.sum(1)
    dc_det = float(dc_inc({r.factor: np.array([r.mode]) for r in dc_ft.itertuples()}).sum(1)[0])
    dc_sob = sobol(dc_total, dc_ft, nb, seed + 2)

    summary = {
        "output_year": year, "lhs_draws": n, "sobol_base": nb, "threshold": thr,
        "ethanol_total_inc_mcm": {"p05": float(np.percentile(eth_tot, 5)), "p50": float(np.median(eth_tot)),
                                  "p95": float(np.percentile(eth_tot, 95)), "deterministic_mode": eth_det,
                                  "scenario": "higher_blend / current_mix / allocated"},
        "dc_total_inc_mld": {"p05": float(np.percentile(dc_tot, 5)), "p50": float(np.median(dc_tot)),
                             "p95": float(np.percentile(dc_tot, 95)), "deterministic_mode": dc_det,
                             "scenario": "high"},
    }
    return {"eth_freq": eth_freq, "dc_freq": dc_freq, "eth_sobol": eth_sob, "dc_sobol": dc_sob,
            "summary": summary, "eth_draws": eth_tot, "dc_draws": dc_tot, "factors": pd.concat([eth_ft, dc_ft])}
