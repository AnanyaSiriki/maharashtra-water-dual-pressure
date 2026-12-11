"""Map figures draw on real district boundaries when the model's district names match them."""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from mhwater import outputs  # noqa: E402

GEO = ROOT / "data" / "raw" / "MAHARASHTRA_DISTRICTS.geojson"


def test_maps_drawn(tmp_path):
    s5, s6, out = tmp_path / "S5", tmp_path / "S6", tmp_path / "S7"
    s5.mkdir(), s6.mkdir()
    rows = []
    for sy in ("2024", "2026"):
        for d, isr in (("Pune", 0.08), ("Solapur", 0.02), ("Bid", 0.2)):
            rows.append({"demand_scenario": "higher_blend", "feedstock_scenario": "current_mix", "year": 2030,
                         "district": d, "framing": "allocated", "stress_year": sy, "isr_gw": isr, "isr_sw": 0.0,
                         "hotspot_0.05": isr >= 0.05})
    pd.DataFrame(rows).to_csv(s5 / "ethanol_isr.csv", index=False)
    pd.DataFrame([{"year": 2030, "stress_year": "2024", "dc_scenario": "high", "eth_demand_scenario": "higher_blend",
                   "eth_feedstock_scenario": "current_mix", "framing": "allocated", "threshold": 0.05,
                   "eth_hotspot_districts": "Bid;Pune", "dc_hotspot_districts": "Pune;Thane", "n_overlap": 1}]
                 ).to_csv(s5 / "overlap.csv", index=False)
    pd.DataFrame({"district": ["Pune", "Bid"], "hotspot_frequency": [0.6, 0.95]}).to_csv(s6 / "eth_hotspot_frequency.csv", index=False)
    out.mkdir()
    made, notes = outputs.maps({"S5": s5, "S6": s6}, out, False, GEO)
    assert made == ["fig5_ethanol_hotspot_map.png", "fig5b_hotspot_frequency_map.png", "fig7_overlap_map.png"], notes
    assert all((out / m).stat().st_size > 20_000 for m in made)
