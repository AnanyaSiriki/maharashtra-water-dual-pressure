"""Stage definitions, their automatic reviews, and the gated runner."""
from __future__ import annotations

import datetime as dt
import json
import random
import subprocess
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from . import datacentre, ethanol, ingest, outputs, provenance, schemas, stress, supply, uncertainty
from .config import Blocked, Config, STAGE_NEEDS
from .review import Review, fingerprint, signoff_valid, write_report

ORDER = ["S0", "S1", "S2", "S3", "S4", "S5", "S6", "S7"]
TITLES = {"S0": "Configuration check", "S1": "Provenance and ingestion", "S2": "Ethanol water demand",
          "S3": "Data-centre water demand", "S4": "Supply", "S5": "Stress and hotspots",
          "S6": "Uncertainty and sensitivity", "S7": "Outputs"}
HUMAN = {"S0", "S1", "S2", "S3", "S5", "S7"}
UPSTREAM = {"S0": [], "S1": ["S0"], "S2": ["S1"], "S3": ["S1"], "S4": ["S1"], "S5": ["S2", "S3", "S4"],
            "S6": ["S2", "S3", "S4", "S5"], "S7": ["S2", "S3", "S5", "S6"]}


@dataclass
class Workspace:
    root: Path          # where config/ lives
    work: Path          # where data and outputs live (root, or root/test_run)
    test: bool = False
    adapters_file: Path | None = None

    @property
    def raw(self): return self.work / "data/raw"
    @property
    def interim(self): return self.work / "data/interim"
    @property
    def log(self): return self.work / "data_log.csv"
    @property
    def out(self): return self.work / "outputs"
    @property
    def reviews(self): return self.work / "reviews"
    @property
    def state_file(self): return self.work / "state" / "stages.json"
    @property
    def adapters(self):
        if self.adapters_file:
            return self.adapters_file
        return self.work / "config" / "adapters.yaml" if self.test else self.root / "config" / "adapters.yaml"

    def stage_dir(self, s: str) -> Path:
        d = self.out / s
        d.mkdir(parents=True, exist_ok=True)
        return d

    def config(self) -> Config:
        appr = (self.work / "config" / "approvals.yaml") if self.test else None
        return Config.load(self.root, approvals_file=appr)

    def state(self) -> dict:
        return json.loads(self.state_file.read_text()) if self.state_file.exists() else {}

    def save_state(self, st: dict):
        self.state_file.parent.mkdir(parents=True, exist_ok=True)
        self.state_file.write_text(json.dumps(st, indent=2))

    def synthetic(self) -> bool:
        return bool(provenance.synthetic_sources(self.log))


def _write(df: pd.DataFrame, path: Path) -> Path:
    df.to_csv(path, index=False)
    return path


def _tables(ws: Workspace) -> dict[str, pd.DataFrame]:
    return ingest.load_interim(ws.interim)


# ---------------------------------------------------------------- stages
def s0(ws: Workspace, cfg: Config, rev: Review) -> list[Path]:
    rev.human_questions = ["The scenarios, thresholds and method defaults in config/ are the ones you pre-registered.",
                           "Every approval in config/approvals.yaml has a basis you would defend to a reviewer."]
    sc = cfg.scenarios
    rev.ok("scenarios define e20_hold and higher_blend", {"e20_hold", "higher_blend"} <= set(sc["ethanol"]["demand_scenarios"]))
    rev.ok("feedstock scenarios defined", {"current_mix", "cane_heavy", "grain_pivot"} <= set(sc["ethanol"]["feedstock_scenarios"]))
    rev.ok("data-centre scenarios low/mid/high defined", {"low", "mid", "high"} <= set(sc["datacentre"]["capacity_scenarios"]))
    for fs in [k for k in sc["ethanol"]["feedstock_scenarios"] if k != "current_mix"]:
        try:
            ethanol._feed_shares(cfg, fs, {f: 0.25 for f in ethanol.FEEDS})
            rev.ok(f"{fs} shares sum to 1", True)
        except Blocked as b:
            rev.fail(f"{fs} shares", str(b))
    rows = []
    for st in STAGE_NEEDS:
        req, opt = cfg.check_stage(st)
        for b in req:
            rows.append({"stage": st, "key": b.key, "required": True, "reason": b.reason})
        for b in opt:
            rows.append({"stage": st, "key": b.key, "required": False, "reason": b.reason})
    bp = pd.DataFrame(rows, columns=["stage", "key", "required", "reason"])
    out = [_write(bp, ws.stage_dir("S0") / "blocked_parameters.csv")]
    nreq = int(bp["required"].sum()) if len(bp) else 0
    rev.ok("no required parameter is blocked", nreq == 0,
           f"{nreq} required parameters blocked; see outputs/S0/blocked_parameters.csv. Fill them in parameters.yaml or approve values in approvals.yaml",
           "all required parameters usable")
    nopt = len(bp) - nreq
    if nopt:
        rev.warn("optional parameters blocked", f"{nopt} (e.g. indirect water inputs); those parts will be skipped")
    if not ws.test:
        try:
            dirty = subprocess.run(["git", "status", "--porcelain", "config/"], cwd=ws.root, capture_output=True,
                                   text=True, check=True).stdout.strip()
            rev.ok("config/ committed (frozen)", dirty == "", f"uncommitted changes:\n{dirty}")
        except Exception as e:  # noqa: BLE001
            rev.warn("config/ committed (frozen)", f"could not run git: {e}")
    rev.notes.append(f"method defaults status: {cfg.scenarios['method_defaults'].get('status')}")
    return out


def s1(ws: Workspace, cfg: Config, rev: Review) -> list[Path]:
    probs = provenance.check_raw_files(ws.log, ws.raw)
    rev.ok("raw files match the data log (presence and SHA-256)", not probs, "; ".join(probs[:8]))
    syn = provenance.synthetic_sources(ws.log)
    if ws.test:
        rev.ok("test mode uses only synthetic fixtures", len(syn) == len(provenance.read_log(ws.log)))
    else:
        rev.ok("no synthetic fixtures in real data", not syn, f"synthetic sources found: {sorted(syn)}")
    logged = {r["file_name"] for r in provenance.read_log(ws.log)}
    res = ingest.run_adapters(ws.root if not ws.test else ws.work, ws.adapters, ws.interim, logged)
    for p in res["problems"]:
        rev.fail("ingestion / schema", p)
    if not res["problems"]:
        rev.ok("all required tables produced and valid", True)
    rng = random.Random(1)
    for tname, df in res["tables"].items():
        idx = sorted(rng.sample(range(len(df)), min(10, len(df))))
        rev.spot_checks += [f"{tname} row {i}: " + ", ".join(f"{c}={df.iloc[i][c]}" for c in list(df.columns)[:5]) +
                            f" (source {df.iloc[i]['source_id']})" for i in idx]
    rev.human_questions = ["The spot-checked rows match their source documents.",
                           "Every data-centre capacity is IT load, or its basis is stated as 'facility'."]
    return [ws.interim / f"{t}.csv" for t in res["tables"]]


def s2(ws: Workspace, cfg: Config, rev: Review) -> list[Path]:
    t = _tables(ws)
    r = ethanol.run(t, cfg)
    d = ws.stage_dir("S2")
    out = [_write(r["demand"], d / "ethanol_demand.csv"), _write(r["incremental"], d / "ethanol_incremental.csv"),
           _write(r["wf"], d / "ethanol_wf_by_district.csv")]
    wf = r["wf"]
    has_dist = set(t["distilleries"]["district"])
    no_clim = [x for x in wf.loc[wf["et0_mm_yr"].isna() | (wf["et0_mm_yr"] == 0), "district"] if x in has_dist]
    rev.ok("every distillery district has climate data", not no_clim, f"missing: {no_clim}")
    rng_ok = wf["et0_min_mm_day"].dropna().ge(1).all() and wf["et0_max_mm_day"].dropna().le(10).all()
    rev.ok("ET0 within 1-10 mm/day", rng_ok, f"min {wf['et0_min_mm_day'].min():.2f}, max {wf['et0_max_mm_day'].max():.2f}")
    irc = [c for c in wf.columns if c.startswith("ir_")]
    rev.ok("irrigation requirement >= 0", (wf[irc].fillna(0) >= 0).all().all())
    comp = cfg.params["ethanol"]["crop_blue_water_comparison_only"]
    lo = min(comp["isma_icar"]["cane"], comp["critics"]["cane"])
    hi = max(comp["isma_icar"]["cane"], comp["critics"]["cane"])
    jw = wf.loc[wf["district"].isin(has_dist), ["district", "wf_cane_juice_l_per_l"]].dropna()
    outl = jw[(jw["wf_cane_juice_l_per_l"] < lo / 4) | (jw["wf_cane_juice_l_per_l"] > hi * 4)]
    rev.ok("cane-juice blue WF within 1/4x-4x of the published comparison range", outl.empty,
           f"outliers: {outl.to_dict('records')[:5]}", warn_only=True)
    rev.notes.append(f"cane-juice blue WF (L/L), distillery districts: median {jw['wf_cane_juice_l_per_l'].median():.0f}; "
                     f"published comparison range {lo}-{hi} (not inputs)")
    inc = r["incremental"]
    rev.ok("framings kept separate (no summed 'total' quantity)", "total" not in set(inc["quantity"]))
    rev.ok("Layer B process water kept separate from Layer A", "layer_b_process" in set(inc["quantity"]))
    lit = r["demand"][r["demand"]["quantity"] == "litres"]
    q25 = sum(v.sum() for v in r["prep"].q2025.values())
    chk = lit[lit.year == 2025].groupby(["demand_scenario", "feedstock_scenario"])["m3_per_yr"].sum()
    rev.ok("mass balance: district litres sum to the state 2025 total", np.allclose(chk.to_numpy(), q25, rtol=1e-9),
           f"state {q25:.4g} vs {chk.to_dict()}")
    for (ds_, fs, yr), g in lit[lit.year > 2025].groupby(["demand_scenario", "feedstock_scenario", "year"]):
        exp = q25 * ethanol._blend(cfg, ds_, yr) / 0.20
        if not np.isclose(g["m3_per_yr"].sum(), exp, rtol=1e-9):
            rev.fail("mass balance future volumes", f"{ds_}/{fs}/{yr}: {g['m3_per_yr'].sum():.4g} vs {exp:.4g}")
    dsl = t["distilleries"].dropna(subset=["actual_supply_kl_2025"])
    if len(dsl):
        ratio = dsl["actual_supply_kl_2025"] / (dsl["capacity_klpd"] * 365)
        rev.notes.append(f"actual 2025 supply / (capacity x 365): median {ratio.median():.2f}, range {ratio.min():.2f}-{ratio.max():.2f}")
        rev.ok("no distillery supplies more than capacity x 365", (ratio <= 1.0001).all(),
               f"{int((ratio > 1).sum())} distilleries above capacity")
    sm = t.get("sugar_mills")
    if sm is not None and len(sm):
        w = sm["cane_crushed_t"]
        m_data = float((sm["molasses_pct_cane"] * w).sum() / w.sum()) / 100
        rec = cfg.params["ethanol"]["conversion_yield"]["c_heavy_molasses"]["recovery_used"]
        rev.ok("molasses recovery from Sugar Commissionerate data inside the decided range (D-01)",
               rec["low"] <= m_data <= rec["high"],
               f"data give {m_data:.4f} t/t cane vs decided {rec['low']}-{rec['high']}: update D-01 and the yield/allocation",
               f"data give {m_data:.4f} t/t cane (decided mid {rec['mid']})", warn_only=True)
    else:
        rev.warn("molasses recovery", "no sugar_mills table: D-01 value (0.040) not yet checked against Sugar Commissionerate data")
    rev.notes += r["prep"].notes
    rev.human_questions = ["Outlier districts in ethanol_wf_by_district.csv have a physical explanation.",
                           "The net-new attribution (all excess area since 2018 counted as ethanol, an upper bound) is acceptable.",
                           "The current feedstock mix computed from the distillery data looks right."]
    return out


def s3(ws: Workspace, cfg: Config, rev: Review) -> list[Path]:
    t = _tables(ws)
    kv = float(datacentre.mld(datacentre.direct_litres_per_year(100_000, 1.0, 2.0e6 / (100_000 * 24))))
    rev.ok("known-value test: 100 MW, full load, WUE 0.833 L/kWh -> 2.0 MLD", abs(kv - 2.0) < 1e-9, f"got {kv}")
    r = datacentre.run(t, cfg)
    d = ws.stage_dir("S3")
    out = [_write(r["direct"], d / "dc_direct.csv"), _write(r["incremental"], d / "dc_incremental.csv"),
           _write(r["prep"].totals_gw, d / "dc_capacity_gw.csv"), _write(r["calibration"], d / "dc_calibration.csv")]
    if r["indirect"] is not None:
        out.append(_write(r["indirect"], d / "dc_indirect.csv"))
    tot = r["direct"].groupby(["scenario", "year"])["it_mw"].sum().unstack("year")
    mono = all((tot.loc[s].diff().dropna() >= -1e-9).all() for s in tot.index)
    rev.ok("capacity never falls between snapshots within a scenario", mono, tot.round(1).to_dict())
    order = all(tot.loc["low", y] <= tot.loc["mid", y] + 1e-9 <= tot.loc["high", y] + 2e-9 for y in tot.columns)
    rev.ok("Low <= Mid <= High at every snapshot", order, tot.round(1).to_dict())
    hs = cfg.scenarios["datacentre"]["capacity_scenarios"]["high"]
    cap35 = float(hs["extrapolation_2032_to_2035"]["gross_2035_gw"]) * 1000
    if cfg.get("dc.high.mw_basis") == "facility":
        cap35 = cap35 / cfg.mid("dc.pue")
    rev.ok("High scenario within the target path (2035 IT load)", tot.loc["high"].max() <= cap35 + 1e-6,
           f"max {tot.loc['high'].max():.0f} MW vs {cap35:.0f} MW (identified pipeline exceeds the target)", warn_only=True)
    rev.ok("direct and indirect reported separately", "indirect_mld" not in r["direct"].columns)
    cal = r["calibration"]
    if len(cal):
        rr = cal["ratio_modelled_to_declared"]
        rev.notes.append(f"calibration: {len(cal)} facilities, modelled/declared median {rr.median():.2f}, range {rr.min():.2f}-{rr.max():.2f}")
        rev.warn("calibration sample", f"only {len(cal)} facility with a declared-water figure: calibration is a single-point check, not a fleet validation") if len(cal) < 3 else None
        rev.ok("calibration within 0.5x-2x for most facilities", (rr.between(0.5, 2.0).mean() >= 0.5),
               f"only {rr.between(0.5, 2.0).mean():.0%} within 0.5x-2x", warn_only=True)
    else:
        rev.warn("calibration", "no facility has declared clearance water; calibration not possible")
    rev.notes += r["notes"]
    rev.human_questions = ["The calibration ratios are acceptable, or WUE needs revisiting.",
                           "The high-scenario capacity path and its cluster allocation are sensible."]
    return out


def s4(ws: Workspace, cfg: Config, rev: Review) -> list[Path]:
    t = _tables(ws)
    r = supply.run(t, cfg)
    for p in r["problems"]:
        rev.fail("supply coverage", p)
    if not r["problems"]:
        rev.ok("every district, basin, stress year and city has a supply denominator", True)
    for n in r["notes"]:
        rev.warn("drought labels", n)
    neg = r["gw_district"][r["gw_district"]["headroom_mcm"] <= 0]
    if len(neg):
        rev.warn("districts with no groundwater headroom", ", ".join(neg["district"]))
    d = ws.stage_dir("S4")
    return [_write(r["gw_district"], d / "gw_district.csv"), _write(r["sw_basin"], d / "sw_basin.csv"),
            _write(r["municipal"], d / "municipal.csv")]


def _supply_from_files(ws: Workspace) -> dict:
    d = ws.out / "S4"
    t = _tables(ws)
    return {"gw_district": pd.read_csv(d / "gw_district.csv"), "sw_basin": pd.read_csv(d / "sw_basin.csv",
            dtype={"stress_year": str}), "municipal": pd.read_csv(d / "municipal.csv"), "drought": t["drought_status"]}


def s5(ws: Workspace, cfg: Config, rev: Review) -> list[Path]:
    t = _tables(ws)
    sup = _supply_from_files(ws)
    eth_inc = pd.read_csv(ws.out / "S2" / "ethanol_incremental.csv")
    dc_inc = pd.read_csv(ws.out / "S3" / "dc_incremental.csv")
    dc_prep = datacentre.prepare(t, cfg)
    r = stress.run(eth_inc, dc_inc, dc_prep, sup, t, cfg)
    d = ws.stage_dir("S5")
    out = [_write(r["ethanol_isr"], d / "ethanol_isr.csv"), _write(r["dc_isr"], d / "dc_isr.csv"),
           _write(r["overlap"], d / "overlap.csv")]
    thr = stress.thresholds(cfg)
    rev.ok("thresholds read from config", thr == sorted({cfg.get("stress.isr_threshold"), *cfg.get("stress.isr_robustness")}))
    e = r["ethanol_isr"]
    nohead = e[e["gw_no_headroom"]]
    rev.ok("zero/negative headroom flagged, never divided", nohead["isr_gw"].isna().all())
    for th in thr:
        col = f"hotspot_{th:g}"
        hot = e[e[col]]
        cond = ((hot["gw_stressed"] & ((hot["isr_gw"] >= th) | hot["gw_no_headroom"])) |
                (hot["sw_stressed"] & (hot["isr_sw"] >= th)))
        rev.ok(f"every ethanol hotspot meets both conditions at {th:g}", cond.all())
        dh = r["dc_isr"][r["dc_isr"][col]]
        rev.ok(f"every data-centre hotspot meets both conditions at {th:g}",
               ((dh["gap_mld"] > 0) & (dh["isr_municipal"] >= th)).all())
    rev.ok("results at all three thresholds", len(thr) == 3, f"thresholds {thr}")
    fallback = r["dc_isr"][r["dc_isr"]["municipal_year_used"] != r["dc_isr"]["stress_year"].map(stress.SY_YEAR)]
    if len(fallback):
        rev.warn("municipal supply year", f"{fallback['city'].nunique()} cities have no data for some stress years; latest year used")
    rev.human_questions = ["The hotspot districts and clusters make sense on the ground.",
                           "The overlap result (RQ3) is what the data show, whichever way it falls."]
    return out


def s6(ws: Workspace, cfg: Config, rev: Review) -> list[Path]:
    t = _tables(ws)
    sup = _supply_from_files(ws)
    eth_prep = ethanol.prepare(t, cfg)
    dc_prep = datacentre.prepare(t, cfg)
    r = uncertainty.run(eth_prep, dc_prep, sup, t, cfg)
    d = ws.stage_dir("S6")
    out = [_write(r["eth_freq"], d / "eth_hotspot_frequency.csv"), _write(r["dc_freq"], d / "dc_hotspot_frequency.csv"),
           _write(r["eth_sobol"], d / "eth_sobol.csv"), _write(r["dc_sobol"], d / "dc_sobol.csv"),
           _write(r["factors"], d / "factors.csv")]
    (d / "summary.json").write_text(json.dumps(r["summary"], indent=2))
    out.append(d / "summary.json")
    f = r["factors"]
    rev.ok("factor ranges are ordered low <= mode <= high", ((f["low"] <= f["mode"]) & (f["mode"] <= f["high"])).all())
    for sec in ("eth", "dc"):
        s = r[f"{sec}_sobol"]
        tol = 0.05 + (s["S1_hi"] - s["S1_lo"]).max()
        rev.ok(f"{sec}: first-order <= total index (within sampling error)", (s["S1"] <= s["ST"] + tol).all(),
               s[["factor", "S1", "ST"]].round(3).to_dict("records"))
        diff = max((s["S1"] - s["S1_half"]).abs().max(), (s["ST"] - s["ST_half"]).abs().max())
        rev.ok(f"{sec}: indices converged (full vs half sample, max diff <= 0.1)", diff <= 0.1, f"max diff {diff:.3f}",
               f"max diff {diff:.3f}", warn_only=True)
    sm = r["summary"]
    for sec, draws in (("ethanol_total_inc_mcm", r["eth_draws"]), ("dc_total_inc_mld", r["dc_draws"])):
        det = sm[sec]["deterministic_mode"]
        lo, hi = np.percentile(draws, [1, 99])
        rev.ok(f"{sec}: deterministic run inside the 1-99% MC range", lo <= det <= hi, f"{det:.4g} vs [{lo:.4g}, {hi:.4g}]")
    rev.notes.append(f"{sm['lhs_draws']} LHS draws; Sobol base {sm['sobol_base']}; output year {sm['output_year']}")
    return out


def s7(ws: Workspace, cfg: Config, rev: Review) -> list[Path]:
    syn = ws.synthetic()
    dirs = {s: ws.out / s for s in ORDER}
    figs = outputs.figures(dirs, ws.stage_dir("S7"), syn)
    nums = outputs.numbers(dirs, syn)
    p = ws.stage_dir("S7") / "numbers.json"
    p.write_text(json.dumps(nums, indent=2))
    geo = ws.raw / "MAHARASHTRA_DISTRICTS.geojson"
    mfigs, mnotes = outputs.maps(dirs, ws.stage_dir("S7"), syn, geo if geo.exists() else ws.root / "data/raw/MAHARASHTRA_DISTRICTS.geojson",
                                 float(cfg.get("stress.isr_threshold")))
    figs = figs + mfigs
    rev.notes += mnotes
    res = outputs.export_results(dirs, nums, ws.work / "results")
    files = [ws.stage_dir("S7") / f for f in figs] + [p] + res
    rev.ok("every figure exists and is not empty", all((ws.stage_dir("S7") / f).stat().st_size > 1000 for f in figs))
    rev.ok("results tables exist and have rows", all(f.exists() and (f.suffix != ".csv" or len(pd.read_csv(f))) for f in res))
    rev.ok("every number points to its source file", all(v.get("source") for v in nums["values"].values()))
    rev.ok("synthetic inputs -> outputs stamped NOT FOR PUBLICATION", (not syn) or (not nums["publishable"]))
    rev.notes.append(f"{len(nums['values'])} numbers written; publishable = {nums['publishable']}")
    rev.ok("results/numbers.json identical to outputs/S7/numbers.json",
           (ws.work / "results" / "numbers.json").read_text() == p.read_text())
    rev.human_questions = ["Each figure shows what its caption will claim.",
                           "numbers.json holds every number the Results section needs."]
    return files


STAGES = {"S0": s0, "S1": s1, "S2": s2, "S3": s3, "S4": s4, "S5": s5, "S6": s6, "S7": s7}


# ---------------------------------------------------------------- runner
def stage_fp(ws: Workspace, st: dict, s: str) -> str | None:
    rec = st.get(s)
    if not rec:
        return None
    files = [ws.work / f for f in rec["outputs"]]
    if not all(f.exists() for f in files):
        return None
    return fingerprint(files)


def is_current(ws: Workspace, st: dict, s: str) -> tuple[bool, str]:
    rec = st.get(s)
    if not rec:
        return False, "not run"
    fp = stage_fp(ws, st, s)
    if fp != rec["fingerprint"]:
        return False, "outputs missing or changed"
    for u in UPSTREAM[s]:
        if st.get(u, {}).get("fingerprint") != rec["upstream"].get(u):
            return False, f"upstream {u} changed"
    if not rec["auto_pass"]:
        return False, "automatic review failed"
    if s in HUMAN:
        if ws.test:
            return True, "test mode (sign-off not required)"
        ok, why = signoff_valid(ws.reviews, s, fp)
        if not ok:
            return False, f"awaiting sign-off: {why}"
    return True, "complete"


def run_stage(ws: Workspace, s: str) -> tuple[bool, str]:
    cfg = ws.config()
    rev = Review(s, TITLES[s])
    st = ws.state()
    try:
        outs = STAGES[s](ws, cfg, rev)
    except Blocked as b:
        rev.fail("parameters usable", str(b))
        outs = []
    except Exception as e:  # noqa: BLE001
        rev.fail("stage ran without error", f"{type(e).__name__}: {e}")
        outs = []
    rel = [o.relative_to(ws.work).as_posix() for o in outs if o.exists()]
    fp = fingerprint([ws.work / r for r in rel]) if rel else "none"
    ws.reviews.mkdir(parents=True, exist_ok=True)
    write_report(rev, ws.reviews / f"{s}_review.md", [Path(r) for r in rel], fp, s in HUMAN and not ws.test, ws.synthetic())
    st[s] = {"ran_at": dt.datetime.now().isoformat(timespec="seconds"), "auto_pass": rev.passed, "fingerprint": fp,
             "outputs": rel, "upstream": {u: st.get(u, {}).get("fingerprint") for u in UPSTREAM[s]},
             "n_fail": sum(c.status == "FAIL" for c in rev.checks), "n_warn": sum(c.status == "WARN" for c in rev.checks)}
    ws.save_state(st)
    return rev.passed, f"{s}: automatic review {'passed' if rev.passed else 'FAILED'} -> {ws.reviews.name}/{s}_review.md"


def review_mode(ws: Workspace) -> dict:
    f = ws.root / "config" / "review.yaml"
    return (yaml.safe_load(f.read_text()) or {}) if f.exists() else {"mode": "manual"}


def _delegated_signoff(ws: Workspace, s: str) -> None:
    """Record a sign-off automatically when the researcher has delegated review and the automatic gate passed."""
    rm = review_mode(ws)
    if rm.get("mode") != "delegated":
        return
    rec = ws.state().get(s, {})
    if not rec.get("auto_pass"):
        return
    from .review import record_signoff
    note = (f"delegated sign-off: automatic review passed ({rec.get('n_warn', 0)} warnings; see {s}_review.md). "
            "Researcher delegated approvals in chat on 7 Dec 2026; decisions in docs/decisions_log.md")
    record_signoff(ws.reviews, s, rm.get("signer", "Claude (delegated)"), "approve", note, rec["fingerprint"])


def run_all(ws: Workspace, only: str | None = None) -> list[str]:
    log = []
    stages = [only] if only else ORDER
    for s in stages:
        st = ws.state()
        if not only:
            cur, why = is_current(ws, st, s)
            if cur:
                log.append(f"{s}: up to date ({why})")
                continue
            for u in UPSTREAM[s]:
                ok, why_u = is_current(ws, st, u)
                if not ok:
                    log.append(f"STOP before {s}: {u} not complete ({why_u})")
                    write_status(ws)
                    return log
        passed, msg = run_stage(ws, s)
        log.append(msg)
        if not passed:
            log.append(f"STOP: fix the failures in {s}_review.md and run again")
            break
        if s in HUMAN and not ws.test:
            _delegated_signoff(ws, s)
        if s in HUMAN and not ws.test and not only:
            ok, why = is_current(ws, ws.state(), s)
            if not ok:
                log.append(f"STOP: {s} needs your review and sign-off ({why})")
                break
    write_status(ws)
    return log


def write_status(ws: Workspace) -> Path:
    st = ws.state()
    lines = ["# Pipeline status", "", f"Updated {dt.datetime.now().isoformat(timespec='seconds')}"
             + (" (TEST RUN on synthetic fixtures)" if ws.test else ""), "",
             "| Stage | | State | Automatic review | Human sign-off |", "| --- | --- | --- | --- | --- |"]
    for s in ORDER:
        cur, why = is_current(ws, st, s)
        rec = st.get(s)
        auto = "-" if not rec else ("pass" if rec["auto_pass"] else f"FAIL ({rec['n_fail']})") + (f", {rec['n_warn']} warn" if rec and rec["n_warn"] else "")
        if s not in HUMAN:
            so = "not needed"
        elif ws.test:
            so = "skipped in test"
        else:
            fp = stage_fp(ws, st, s) or ""
            so = signoff_valid(ws.reviews, s, fp)[1]
        lines.append(f"| {s} | {TITLES[s]} | {'[x] ' if cur else '[ ] '}{why} | {auto} | {so} |")
    p = ws.work / "STATUS.md"
    p.write_text("\n".join(lines) + "\n")
    return p


def run_one(ws: Workspace, s: str) -> tuple[bool, list[str]]:
    """Run one stage as a script step: refuse if upstream is incomplete, run, apply delegated sign-off."""
    log = []
    st = ws.state()
    for u in UPSTREAM[s]:
        ok, why = is_current(ws, st, u)
        if not ok:
            log.append(f"STOP before {s}: {u} not complete ({why})")
            write_status(ws)
            return False, log
    cur, why = is_current(ws, st, s)
    if cur:
        log.append(f"{s}: up to date ({why})")
        write_status(ws)
        return True, log
    passed, msg = run_stage(ws, s)
    log.append(msg)
    if passed and s in HUMAN and not ws.test:
        _delegated_signoff(ws, s)
    ok, why = is_current(ws, ws.state(), s)
    if not passed:
        log.append(f"STOP: fix the failures in reviews/{s}_review.md")
    elif not ok:
        log.append(f"STOP: {s} {why}")
    write_status(ws)
    return passed and ok, log
