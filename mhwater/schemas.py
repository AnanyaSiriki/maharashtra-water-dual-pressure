"""Standard ('interim') tables every adapter must produce, with validation rules.

Every table carries a source_id column that must match a file_name in data_log.csv.
"""
from __future__ import annotations

import pandas as pd

FEEDSTOCKS = {"molasses", "cane_juice", "maize", "fci_rice", "damaged_foodgrains"}
CROPS = {"sugarcane", "maize_kharif", "rice"}
DC_STATUS = {"operating", "under_construction", "allotted", "announced"}
COOLING = {"closed_loop_air_cooled", "hybrid", "evaporative", "unknown"}
GW_CATEGORIES = {"safe", "semi_critical", "critical", "over_exploited", "saline"}
STRESS_YEARS = {"2024", "2026", "2015-16"}

# name -> {column: (dtype, required)}
TABLES: dict[str, dict[str, tuple[str, bool]]] = {
    "districts": {"district": ("str", True), "lat": ("float", True), "lon": ("float", True),
                  "basin": ("str", True), "source_id": ("str", True)},
    "distilleries": {"distillery_id": ("str", True), "name": ("str", True), "district": ("str", True),
                     "feedstock": ("str", True), "capacity_klpd": ("float", True),
                     "commissioning_year": ("int", True), "actual_supply_kl_2025": ("float", False),
                     "process_fresh_kld": ("float", False), "zld": ("bool", False), "source_id": ("str", True)},
    "crop_panel": {"district": ("str", True), "year": ("int", True), "crop": ("str", True),
                   "area_ha": ("float", True), "irrigated_area_ha": ("float", True),
                   "production_t": ("float", True), "source_id": ("str", True)},
    "climate_monthly": {"district": ("str", True), "year": ("int", True), "month": ("int", True),
                        "rain_mm": ("float", True), "tmax_c": ("float", True), "tmin_c": ("float", True),
                        "source_id": ("str", True)},
    "irrigation_source": {"district": ("str", True), "gw_share": ("float", True), "source_id": ("str", True)},
    "datacentres": {"facility_id": ("str", True), "operator": ("str", True), "cluster": ("str", True),
                    "district": ("str", True), "it_mw": ("float", True), "mw_basis": ("str", True),
                    "status": ("str", True), "commissioning_year": ("int", True),
                    "cooling_type": ("str", True), "green_park": ("bool", True),
                    "declared_fresh_kld": ("float", False), "declared_treated_kld": ("float", False), "declared_municipal_alloc_mld": ("float", False), "source_id": ("str", True)},
    "groundwater_units": {"unit_id": ("str", True), "unit_name": ("str", True), "district": ("str", True),
                          "extractable_mcm": ("float", True), "extraction_mcm": ("float", True),
                          "soe_pct": ("float", True), "category": ("str", True), "source_id": ("str", True)},
    "reservoir_storage": {"project": ("str", True), "basin": ("str", True), "date": ("date", True),
                          "live_mcm": ("float", True), "design_live_mcm": ("float", True),
                          "source_id": ("str", True)},
    "municipal": {"city": ("str", True), "year": ("int", True), "supply_mld": ("float", True),
                  "demand_mld": ("float", False), "stp_installed_mld": ("float", False),
                  "stp_treated_mld": ("float", False), "source_id": ("str", True)},
    "drought_status": {"district": ("str", True), "stress_year": ("str", True), "drought": ("bool", True),
                       "basis": ("str", True), "source_id": ("str", True)},
    "grid_plants": {"plant": ("str", True), "district": ("str", True), "generation_gwh": ("float", True),
                    "water_m3_per_mwh": ("float", True), "source_id": ("str", True)},
    "sugar_mills": {"factory": ("str", True), "district": ("str", False), "season": ("str", False),
                    "cane_crushed_t": ("float", True), "sugar_recovery_pct": ("float", False),
                    "molasses_pct_cane": ("float", True), "source_id": ("str", True)},
}
OPTIONAL_TABLES = {"grid_plants", "sugar_mills"}


def coerce(table: str, df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    for col, (dtype, _req) in TABLES[table].items():
        if col not in df.columns:
            df[col] = pd.NA
        if dtype == "float":
            df[col] = pd.to_numeric(df[col], errors="coerce")
        elif dtype == "int":
            df[col] = pd.to_numeric(df[col], errors="coerce").astype("Int64")
        elif dtype == "bool":
            df[col] = df[col].map(lambda v: v if isinstance(v, bool) or pd.isna(v)
                                  else str(v).strip().lower() in {"true", "1", "yes", "y"})
        elif dtype == "date":
            df[col] = pd.to_datetime(df[col], errors="coerce")
        else:
            df[col] = df[col].astype("string").str.strip()
    return df[list(TABLES[table])]


def validate(table: str, df: pd.DataFrame, logged_sources: set[str], districts: set[str] | None = None) -> list[str]:
    """Return a list of problems (empty = pass)."""
    p: list[str] = []
    for col, (_dtype, req) in TABLES[table].items():
        if req and df[col].isna().any():
            n = int(df[col].isna().sum())
            p.append(f"{table}.{col}: {n} missing or unparseable values")
    bad_src = set(df["source_id"].dropna()) - logged_sources
    if bad_src:
        p.append(f"{table}.source_id not in data log: {sorted(bad_src)[:5]}")
    if districts is not None and "district" in df.columns and table != "districts":
        unknown = set(df["district"].dropna()) - districts
        if unknown:
            p.append(f"{table}.district not in districts table: {sorted(unknown)[:5]}")

    def nonneg(cols):
        for c in cols:
            if (df[c].dropna() < 0).any():
                p.append(f"{table}.{c}: negative values")

    if table == "distilleries":
        bad = set(df["feedstock"].dropna()) - FEEDSTOCKS
        if bad:
            p.append(f"distilleries.feedstock unknown values {bad}")
        nonneg(["capacity_klpd", "actual_supply_kl_2025", "process_fresh_kld"])
    elif table == "crop_panel":
        if set(df["crop"].dropna()) - CROPS:
            p.append(f"crop_panel.crop unknown values {set(df['crop'].dropna()) - CROPS}")
        nonneg(["area_ha", "irrigated_area_ha", "production_t"])
        if (df["irrigated_area_ha"] > df["area_ha"] + 1e-9).any():
            p.append("crop_panel: irrigated area exceeds total area in some rows")
    elif table == "climate_monthly":
        if not df["month"].dropna().between(1, 12).all():
            p.append("climate_monthly.month outside 1-12")
        nonneg(["rain_mm"])
        if (df["tmin_c"] > df["tmax_c"]).any():
            p.append("climate_monthly: tmin > tmax in some rows")
        if not df["tmax_c"].dropna().between(-5, 50).all():
            p.append("climate_monthly.tmax_c outside -5..50 C")
    elif table == "irrigation_source":
        if not df["gw_share"].dropna().between(0, 1).all():
            p.append("irrigation_source.gw_share outside 0-1")
    elif table == "datacentres":
        for col, allowed in (("status", DC_STATUS), ("cooling_type", COOLING), ("mw_basis", {"IT", "facility"})):
            bad = set(df[col].dropna()) - allowed
            if bad:
                p.append(f"datacentres.{col} unknown values {bad}")
        nonneg(["it_mw", "declared_fresh_kld", "declared_treated_kld", "declared_municipal_alloc_mld"])
        if df["facility_id"].duplicated().any():
            p.append("datacentres.facility_id has duplicates")
    elif table == "groundwater_units":
        bad = set(df["category"].dropna()) - GW_CATEGORIES
        if bad:
            p.append(f"groundwater_units.category unknown values {bad}")
        nonneg(["extractable_mcm", "extraction_mcm", "soe_pct"])
        ok = df["extractable_mcm"] > 0
        calc = 100 * df.loc[ok, "extraction_mcm"] / df.loc[ok, "extractable_mcm"]
        off = (calc - df.loc[ok, "soe_pct"]).abs() > 1.0
        if off.any():
            p.append(f"groundwater_units: stage of extraction disagrees with extraction/extractable by >1 pp in {int(off.sum())} units")
        if df["unit_id"].duplicated().any():
            p.append("groundwater_units.unit_id has duplicates")
    elif table == "reservoir_storage":
        nonneg(["live_mcm", "design_live_mcm"])
        if (df["live_mcm"] > df["design_live_mcm"] * 1.02).any():
            p.append("reservoir_storage: live storage above design live capacity (>2%) in some rows")
    elif table == "municipal":
        nonneg(["supply_mld", "demand_mld", "stp_installed_mld", "stp_treated_mld"])
        both = df[["stp_installed_mld", "stp_treated_mld"]].dropna()
        if (both["stp_treated_mld"] > both["stp_installed_mld"] * 1.05).any():
            p.append("municipal: STP treated volume above installed capacity in some rows")
    elif table == "drought_status":
        bad = set(df["stress_year"].dropna()) - STRESS_YEARS
        if bad:
            p.append(f"drought_status.stress_year unknown values {bad}")
    elif table == "grid_plants":
        nonneg(["generation_gwh", "water_m3_per_mwh"])
    elif table == "sugar_mills":
        nonneg(["cane_crushed_t"])
        m = df["molasses_pct_cane"].dropna()
        if ((m < 2) | (m > 7)).any():
            p.append("sugar_mills: molasses % cane outside 2-7 in some rows (check units: % of cane, not t)")
    return p
