"""Build a SYNTHETIC test workspace. Every number here is invented to exercise the code.

Nothing produced from these fixtures is a result. Fixture districts are named SynDistrict_*,
every file is logged with dataset 'SYNTHETIC ...', and all outputs are stamped NOT FOR PUBLICATION.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mhwater import provenance  # noqa: E402

DISTRICTS = [f"SynDistrict_{c}" for c in "ABCDEF"]
BASINS = {"SynDistrict_A": "SynBasin_1", "SynDistrict_B": "SynBasin_1", "SynDistrict_C": "SynBasin_2",
          "SynDistrict_D": "SynBasin_2", "SynDistrict_E": "SynBasin_3", "SynDistrict_F": "SynBasin_3"}
CLUSTERS = {"Mumbai": "SynDistrict_E", "Navi Mumbai / Panvel / Taloja": "SynDistrict_F", "Thane": "SynDistrict_F",
            "Pune": "SynDistrict_A", "Nagpur": "SynDistrict_C"}
CITIES = ["BMC", "NMMC", "TMC", "PMC", "NMC"]

APPROVALS = {
    "eth.yield.cane_juice": {"low": 65, "mid": 70, "high": 75},
    "eth.yield.molasses": {"low": 8, "mid": 11, "high": 12},
    "eth.yield.maize": {"low": 360, "mid": 380, "high": 400},
    "eth.yield.fci_rice": {"low": 430, "mid": 450, "high": 470},
    "eth.alloc_molasses": {"low": 0.08, "mid": 0.12, "high": 0.2},
    "eth.kc.sugarcane": [0.9, 0.95, 1.05, 1.15, 1.2, 1.2, 1.15, 1.1, 1.05, 1.0, 0.9, 0.85],
    "eth.kc.maize_kharif": [0, 0, 0, 0, 0, 0.4, 0.8, 1.15, 1.1, 0.6, 0, 0],
    "eth.kc.rice": [0, 0, 0, 0, 0, 0, 1.05, 1.15, 1.2, 1.05, 0.9, 0],
    "eth.kc_scale": {"low": 0.9, "mid": 1.0, "high": 1.1},
    "eth.operating_days": {"low": 180, "mid": 270, "high": 330},
    "eth.utilisation": {"low": 0.5, "mid": 0.7, "high": 0.9},
    "dc.wue.closed_loop_air_cooled": {"low": 0.2, "mid": 0.3, "high": 0.4},
    "dc.wue.hybrid": {"low": 0.3, "mid": 0.45, "high": 0.6},
    "dc.wue.evaporative": {"low": 1.2, "mid": 1.6, "high": 2.0},
    "dc.load_factor": {"low": 0.4, "mid": 0.6, "high": 0.8},
    "dc.realisation.2035": {"low_scenario": 1.0, "mid_scenario": 0.8, "high_scenario": 0.7},
    "dc.cooling_mix.2025": {"closed_loop_air_cooled": 0.6, "hybrid": 0.2, "evaporative": 0.2},
    "dc.cooling_mix.2035": {"closed_loop_air_cooled": 0.6, "hybrid": 0.25, "evaporative": 0.15},
    "dc.high.mw_basis": "IT",
    "dc.pue": {"low": 1.4, "mid": 1.5, "high": 1.6},
    "dc.ewif": {"low": 2.5, "mid": 3.0, "high": 3.5},
    "dc.re_share.park": 0.51,
    "dc.re_share.non_park": {"low": 0.1, "mid": 0.2, "high": 0.3},
}


def build(work: Path, seed: int = 7) -> None:
    rng = np.random.default_rng(seed)
    raw = work / "data/raw"
    (work / "config").mkdir(parents=True, exist_ok=True)
    raw.mkdir(parents=True, exist_ok=True)
    T: dict[str, pd.DataFrame] = {}

    T["districts"] = pd.DataFrame({"district": DISTRICTS, "lat": np.linspace(16.5, 21.0, 6),
                                   "lon": np.linspace(73.0, 79.0, 6), "basin": [BASINS[d] for d in DISTRICTS]})
    rows = []
    for d in DISTRICTS:
        for y in range(2015, 2026):
            for m in range(1, 13):
                monsoon = m in (6, 7, 8, 9)
                rows.append({"district": d, "year": y, "month": m,
                             "rain_mm": float(rng.uniform(120, 320) if monsoon else rng.uniform(0, 15)),
                             "tmax_c": float(32 + 5 * np.sin((m - 2) / 12 * 2 * np.pi) + rng.normal(0, 0.5)),
                             "tmin_c": float(19 + 4 * np.sin((m - 3) / 12 * 2 * np.pi) + rng.normal(0, 0.5))})
    T["climate_monthly"] = pd.DataFrame(rows)

    rows = []
    for i, d in enumerate(DISTRICTS):
        for y in range(2010, 2026):
            for crop, base, yld, irr in (("sugarcane", 40000 + 8000 * i, 80, 0.95), ("maize_kharif", 20000, 3.0, 0.2),
                                         ("rice", 10000, 4.0, 0.5)):
                growth = 1 + 0.01 * (y - 2010) + (0.04 * (y - 2018) if (y > 2018 and crop == "sugarcane" and i % 2 == 0) else 0)
                area = base * growth * rng.uniform(0.97, 1.03)
                rows.append({"district": d, "year": y, "crop": crop, "area_ha": area,
                             "irrigated_area_ha": area * irr, "production_t": area * yld * rng.uniform(0.9, 1.1)})
    T["crop_panel"] = pd.DataFrame(rows)

    T["distilleries"] = pd.DataFrame([
        {"distillery_id": "SYN-D1", "name": "Syn Distillery 1", "district": "SynDistrict_A", "feedstock": "molasses",
         "capacity_klpd": 200, "commissioning_year": 2008, "actual_supply_kl_2025": 45000, "process_fresh_kld": 1200, "zld": True},
        {"distillery_id": "SYN-D2", "name": "Syn Distillery 2", "district": "SynDistrict_B", "feedstock": "cane_juice",
         "capacity_klpd": 300, "commissioning_year": 2019, "actual_supply_kl_2025": 60000, "process_fresh_kld": None, "zld": False},
        {"distillery_id": "SYN-D3", "name": "Syn Distillery 3", "district": "SynDistrict_C", "feedstock": "molasses",
         "capacity_klpd": 150, "commissioning_year": 2012, "actual_supply_kl_2025": None, "process_fresh_kld": 800, "zld": True},
        {"distillery_id": "SYN-D4", "name": "Syn Distillery 4", "district": "SynDistrict_D", "feedstock": "maize",
         "capacity_klpd": 250, "commissioning_year": 2022, "actual_supply_kl_2025": 50000, "process_fresh_kld": 1500, "zld": True},
        {"distillery_id": "SYN-D5", "name": "Syn Distillery 5", "district": "SynDistrict_A", "feedstock": "cane_juice",
         "capacity_klpd": 120, "commissioning_year": 2020, "actual_supply_kl_2025": 25000, "process_fresh_kld": 700, "zld": False},
    ])
    T["irrigation_source"] = pd.DataFrame({"district": DISTRICTS, "gw_share": [0.6, 0.5, 0.7, 0.4, 0.3, 0.35]})

    dc_rows = []
    k = 0
    for cl, dist in CLUSTERS.items():
        for status, yr, mw, cool in (("operating", 2020, 60, "closed_loop_air_cooled"), ("under_construction", 2027, 80, "hybrid"),
                                     ("allotted", 2031, 120, "unknown"), ("announced", 2033, 200, "unknown")):
            k += 1
            dc_rows.append({"facility_id": f"SYN-DC{k}", "operator": f"SynOp{k % 3}", "cluster": cl, "district": dist,
                            "IT_MW": mw * rng.uniform(0.7, 1.3), "mw_basis": "IT", "status": status,
                            "commissioning_year": yr, "cooling_type": cool, "green_park": status == "allotted",
                            "declared_fresh_kld": (rng.uniform(80, 250) if status == "operating" else None)})
    T["datacentres"] = pd.DataFrame(dc_rows)       # raw column 'IT_MW' tests the column map

    rows = []
    for d in DISTRICTS:
        for j in range(3):
            ext = rng.uniform(80, 200)
            soe = rng.choice([55, 65, 78, 88, 95, 110])
            cat = "safe" if soe <= 70 else "semi_critical" if soe <= 90 else "critical" if soe <= 100 else "over_exploited"
            rows.append({"unit_id": f"{d}-U{j}", "unit_name": f"{d} unit {j}", "district": d, "extractable_mcm": ext,
                         "extraction_mcm": ext * soe / 100, "soe_pct": soe, "category": cat})
    T["groundwater_units"] = pd.DataFrame(rows)

    rows = []
    for b in sorted(set(BASINS.values())):
        for p in range(2):
            design = rng.uniform(300, 900)
            for y in range(2005, 2027):
                frac = rng.uniform(0.55, 0.95) if y not in (2015, 2026) else rng.uniform(0.30, 0.55)
                rows.append({"project": f"{b}-Dam{p}", "basin": b, "date": f"{y}-10-15", "live_mcm": design * frac,
                             "design_live_mcm": design})
    T["reservoir_storage"] = pd.DataFrame(rows)

    rows = []
    for c in CITIES:
        sup = rng.uniform(300, 3800)
        for y in (2015, 2024, 2026):
            rows.append({"city": c, "year": y, "supply_mld": sup * (0.85 if y in (2015, 2026) else 1),
                         "demand_mld": sup * rng.uniform(0.95, 1.2), "stp_installed_mld": sup * 0.6,
                         "stp_treated_mld": sup * 0.45})
    T["municipal"] = pd.DataFrame(rows)

    rows = []
    for d in DISTRICTS:
        for sy, p in (("2024", 0.1), ("2026", 0.6), ("2015-16", 0.7)):
            rows.append({"district": d, "stress_year": sy, "drought": bool(rng.uniform() < p), "basis": "synthetic"})
    T["drought_status"] = pd.DataFrame(rows)
    T["grid_plants"] = pd.DataFrame({"plant": ["SynPlant1", "SynPlant2"], "district": ["SynDistrict_C", "SynDistrict_D"],
                                     "generation_gwh": [12000, 8000], "water_m3_per_mwh": [3.2, 2.9]})

    log = work / "data_log.csv"
    adapters = []
    for name, df in T.items():
        f = raw / f"syn_{name}.csv"
        df.to_csv(f, index=False)
        provenance.log_file(log, f, f"SYNTHETIC test fixture: {name}", "none (generated)", "n/a",
                            notes="invented values for code testing only")
        cols = {c: c for c in df.columns}
        if name == "datacentres":
            cols = {**{c: c for c in df.columns if c != "IT_MW"}, "it_mw": "IT_MW"}
        adapters.append({"table": name, "type": "csv", "file": f"data/raw/syn_{name}.csv", "column_map": cols})
    (work / "config" / "adapters.yaml").write_text(yaml.safe_dump({"adapters": adapters}, sort_keys=False))
    appr = {k: {"values": v, "basis": "SYNTHETIC test value, not for use", "approved_by": "test-fixture", "date": "2026-12-06"}
            for k, v in APPROVALS.items()}
    (work / "config" / "approvals.yaml").write_text(yaml.safe_dump({"approvals": appr}, sort_keys=False))


if __name__ == "__main__":
    build(Path(sys.argv[1]) if len(sys.argv) > 1 else Path("test_run"))
