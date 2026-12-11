"""Parser tests on small synthetic files with known answers (no real data is read except the boundary GeoJSON)."""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from mhwater import parsers, provenance  # noqa: E402

BOUND = ROOT / "data" / "raw" / "MAHARASHTRA_DISTRICTS.geojson"


def test_district_names_and_aliases():
    assert parsers.canon_district("Ahilyanagar") == "Ahmadnagar"
    assert parsers.canon_district("Chhatrapati Sambhajinagar") == "Aurangabad"
    assert parsers.canon_district("BEED District") == "Bid"
    assert parsers.canon_district("Dharashiv") == "Osmanabad"
    assert parsers.canon_district("Vijayapura") is None


def test_fuzzy_columns():
    cols = ["Sr. No.", "Name of Assessment Unit", "District", "Annual Extractable Ground Water Resource (ham)",
            "Total Ground Water Extraction (ham)", "Stage of Ground Water Extraction (%)", "Categorization"]
    assert parsers.find_col(cols, ["assessment unit"]) == "Name of Assessment Unit"
    assert parsers.find_col(cols, ["stage of extraction"]) == "Stage of Ground Water Extraction (%)"
    assert parsers.find_col(cols, ["categorisation", "category"]) == "Categorization"


def test_boundaries_all_36_with_regions():
    df = parsers.parse_boundaries(BOUND)["districts"]
    assert len(df) == 36 and df["district"].is_unique
    assert set(df["basin"]) == {"Konkan", "Pune", "Nashik", "Aurangabad", "Amravati", "Nagpur"}
    assert df["lat"].between(15.5, 22.1).all() and df["lon"].between(72.5, 81.0).all()
    pune = df.set_index("district").loc["Pune"]
    assert abs(pune["lat"] - 18.5) < 0.6 and abs(pune["lon"] - 74.0) < 0.6


def _write_grd(path, kind, year, value):
    lat0, nlat, lon0, nlon, step, miss = parsers.IMD_GRIDS[kind]
    nd = 366 if year % 4 == 0 else 365
    arr = np.full((nd, nlat, nlon), value, dtype="<f4")
    arr[:, 0, 0] = miss                       # a missing cell far outside Maharashtra
    arr.tofile(path)


def test_imd_grd_known_values(tmp_path):
    for kind, v in (("rain", 2.0), ("tmax", 31.0), ("tmin", 19.0)):
        _write_grd(tmp_path / f"{kind}_2023.grd", kind, 2023, v)
    cm = parsers.parse_imd(sorted(tmp_path.glob("*.grd")), BOUND)["climate_monthly"]
    assert set(cm["district"]) == set(parsers.parse_boundaries(BOUND)["districts"]["district"])
    jan = cm[cm.month == 1]
    assert np.allclose(jan["rain_mm"], 62.0) and np.allclose(cm["tmax_c"], 31.0) and np.allclose(cm["tmin_c"], 19.0)
    feb = cm[cm.month == 2]
    assert np.allclose(feb["rain_mm"], 56.0)


def test_imd_wrong_length_rejected(tmp_path):
    p = tmp_path / "rain_2024.grd"
    _write_grd(p, "rain", 2023, 1.0)          # 365 days written, 2024 needs 366
    with pytest.raises(ValueError):
        parsers.read_imd_grd(p, "rain", 2024)


def test_ingres_title_rows_and_ham(tmp_path):
    p = tmp_path / "ingres_2025.csv"
    p.write_text(
        "Central Ground Water Board\nDynamic Ground Water Resources 2025\n\n"
        "S.No,District,Name of Assessment Unit,Annual Extractable Ground Water Resource (ham),"
        "Total Ground Water Extraction (ham),Stage of Ground Water Extraction (%),Categorization\n"
        "1,Pune,Baramati,10000,8000,80.0,Semi-Critical\n"
        "2,Beed,Ashti,5000,5500,110.0,Over-Exploited\n"
        ",Total,,15000,13500,,\n")
    df = parsers.parse_ingres(p)["groundwater_units"]
    assert len(df) == 2
    r = df.set_index("unit_name").loc["Baramati"]
    assert r["extractable_mcm"] == pytest.approx(100.0) and r["category"] == "semi_critical"
    assert df.set_index("unit_name").loc["Ashti", "district"] == "Bid"


WRD_TEXT = """Status as on Date : 13/10/2026 Major, Medium and Minor Projects Live Storage Comparison
Maharashtra State (All dams) Projects
1 Nagpur 387 936.42 4719.1 5655.52 3237.51 4175.74 68.60 % 89.81 %
2 Amravati 150 1000.00 3000.00 4000.00 1800.00 2700.00 60.00 % 85.00 %
3 Chhatrapati 700 2000.00 6000.00 8000.00 2400.00 4000.00 40.00 % 80.00 %
Sambhajinagar
4 Nashik 300 900.00 5000.00 5900.00 4000.00 4900.00 80.00 % 90.00 %
5 Pune 500 3300.00 14000.00 17300.00 12600.00 15900.00 90.00 % 98.00 %
6 Kokan 100 200.00 3000.00 3200.00 2700.00 2900.00 90.00 % 98.00 %
"""


def test_wrd_region_rows():
    rows = parsers.wrd_rows_from_text(WRD_TEXT)
    assert [r["region"] for r in rows] == ["Nagpur", "Amravati", "Aurangabad", "Nashik", "Pune", "Konkan"]
    assert rows[0]["design_live_mcm"] == 4719.1 and rows[0]["live_mcm"] == 3237.51 and rows[0]["n_dams"] == 387
    assert rows[2]["live_mcm"] == 2400.0


def test_wrd_rejects_inconsistent_row():
    bad = WRD_TEXT.replace("68.60 %", "99.90 %")
    assert "Nagpur" not in [r["region"] for r in parsers.wrd_rows_from_text(bad)]


def test_wrd_pdf(tmp_path):
    from reportlab.pdfgen import canvas
    p = tmp_path / "wrd_13-10-2026.pdf"
    c = canvas.Canvas(str(p))
    y = 800
    for line in WRD_TEXT.splitlines():
        c.drawString(30, y, line[:150])
        y -= 16
    c.save()
    df = parsers.parse_wrd(p)["reservoir_storage"]
    assert len(df) == 6 and (df["date"] == "2026-10-13").all() and set(df["basin"]) == {"Nagpur", "Amravati", "Aurangabad", "Nashik", "Pune", "Konkan"}


def test_sugar_table(tmp_path):
    p = tmp_path / "sugar_2024-25.csv"
    p.write_text("Sugar Commissionerate season report\n"
                 "Sr,Name of Factory,District,Cane Crushed (MT),Sugar Recovery %,Final Molasses % Cane\n"
                 "1,A SSK,Pune,1000000,10.0,4.0\n2,B SSK,Satara,3000000,11.0,4.4\nTotal,,,4000000,,\n")
    r = parsers.parse_sugar(p)
    df = r["sugar_mills"]
    assert len(df) == 2 and df["season"].iloc[0] == "2024-25"
    assert "4.300" in r["_notes"][0]          # (1*4.0 + 3*4.4)/4


def test_parivesh_candidates(tmp_path):
    from reportlab.pdfgen import canvas
    p = tmp_path / "ec.pdf"
    c = canvas.Canvas(str(p))
    c.drawString(50, 800, "EC Identification No. EC24B038MH123456")
    c.drawString(50, 780, "Total fresh water requirement will be 150 KLD")
    c.drawString(50, 760, "The proposed data centre has an IT load of 24 MW")
    c.save()
    df = parsers.parse_parivesh(p)["_parivesh_candidates"]
    assert set(df["unit"]) == {"KLD", "MW"}
    assert df.loc[df.unit == "KLD", "value"].iloc[0] == 150 and df["ec"].iloc[0] == "EC24B038MH123456"


def test_run_parsers_skips_unlogged(tmp_path):
    raw = tmp_path / "data" / "raw"
    (raw / "ingres").mkdir(parents=True)
    shutil.copy(BOUND, raw / BOUND.name)
    (raw / "ingres" / "x.csv").write_text("District,Assessment Unit,Extractable (MCM),Total Extraction (MCM),Stage (%),Category\n"
                                          "Pune,Haveli,10,5,50,Safe\n")
    (tmp_path / "config").mkdir()
    (tmp_path / "config" / "parsers.yaml").write_text(
        "parsers:\n  - {parser: boundaries, files: 'MAHARASHTRA_DISTRICTS.geojson'}\n  - {parser: ingres, files: 'ingres/*.csv'}\n")
    log = tmp_path / "data_log.csv"
    provenance.log_file(log, raw / BOUND.name, dataset="b", source_org="t", url="u", licence="MIT", notes="")
    r = parsers.run_parsers(tmp_path, raw=raw, log=log)
    assert r["written"] == {"districts": 36}
    assert any("SKIPPED unlogged" in line for line in r["report"])
