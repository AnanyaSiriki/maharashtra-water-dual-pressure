"""Tests for the safety guards. Uses SYNTHETIC fixtures only."""
import sys
from pathlib import Path

import numpy as np
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

from mhwater import agro, datacentre, pipeline, provenance  # noqa: E402
from mhwater.config import Blocked, Config  # noqa: E402
from mhwater.review import record_signoff, signoff_valid  # noqa: E402
from make_fixtures import build  # noqa: E402


def test_unsourced_parameters_are_blocked():
    cfg = Config.load(ROOT, approvals_file=ROOT / "nonexistent.yaml")
    with pytest.raises(Blocked):
        cfg.get("dc.wue.evaporative")          # TO_SOURCE in the real config
    with pytest.raises(Blocked):
        cfg.get("dc.load_factor")              # TO_SOURCE
    assert cfg.get("dc.realisation.2035")["mid_scenario"] == 0.85   # decided 7 Dec 2026
    with pytest.raises(Blocked):
        cfg.get("dc.re_share.park")            # status 'lead' needs approval
    assert cfg.get("stress.isr_threshold") == 0.05            # decided
    assert cfg.get("dc.realisation.2030")["mid_scenario"] == 0.75


def test_approval_needs_basis(tmp_path):
    a = tmp_path / "a.yaml"
    a.write_text(yaml.safe_dump({"approvals": {"dc.load_factor": {"values": {"low": 0.4, "mid": 0.6, "high": 0.8}}}}))
    with pytest.raises(Blocked):
        Config.load(ROOT, approvals_file=a).get("dc.load_factor")


def test_known_values():
    assert abs(float(datacentre.mld(datacentre.direct_litres_per_year(100_000, 1.0, 2e6 / 2.4e6))) - 2.0) < 1e-9
    assert np.isclose(agro.effective_rain_usda(np.array([100.0]))[0], 100 * (125 - 20) / 125)
    assert np.isclose(agro.effective_rain_usda(np.array([300.0]))[0], 155.0)
    ra = agro.extraterrestrial_radiation(-20.0, np.array([246]))   # FAO-56 example 8: 32.2 MJ/m2/day
    assert abs(ra[0] - 32.2) < 0.2


@pytest.fixture
def tw(tmp_path):
    w = tmp_path / "tw"
    build(w)
    return w


def test_hash_mismatch_detected(tw):
    f = tw / "data/raw" / "syn_districts.csv"
    f.write_text(f.read_text() + "\n")
    probs = provenance.check_raw_files(tw / "data_log.csv", tw / "data/raw")
    assert any("HASH MISMATCH" in p for p in probs)


def test_unlogged_file_detected(tw):
    (tw / "data/raw" / "stray.csv").write_text("x\n1\n")
    assert any("UNLOGGED" in p for p in provenance.check_raw_files(tw / "data_log.csv", tw / "data/raw"))


def test_synthetic_refused_in_real_mode(tw):
    from mhwater.review import Review
    ws = pipeline.Workspace(ROOT, tw, test=False, adapters_file=tw / "config" / "adapters.yaml")
    rev = Review("S1", "t")
    pipeline.s1(ws, ws.config(), rev)
    assert any(c.status == "FAIL" and "synthetic" in c.detail for c in rev.checks)


def test_signoff_expires_when_outputs_change(tmp_path):
    record_signoff(tmp_path, "S2", "tester", "approve", "", "abc")
    assert signoff_valid(tmp_path, "S2", "abc")[0]
    assert not signoff_valid(tmp_path, "S2", "def")[0]
    record_signoff(tmp_path, "S2", "tester", "reject", "", "def")
    assert not signoff_valid(tmp_path, "S2", "def")[0]


def test_full_synthetic_run_is_not_publishable(tw):
    ws = pipeline.Workspace(ROOT, tw, test=True)
    log = pipeline.run_all(ws)
    assert all("FAILED" not in line for line in log), log
    import json
    nums = json.loads((tw / "outputs" / "S7" / "numbers.json").read_text())
    assert nums["publishable"] is False


def test_downstream_reruns_when_upstream_changes(tw):
    ws = pipeline.Workspace(ROOT, tw, test=True)
    pipeline.run_all(ws)
    st = ws.state()
    st["S1"]["fingerprint"] = "changed"
    ws.save_state(st)
    ok, why = pipeline.is_current(ws, ws.state(), "S2")
    assert not ok and "upstream" in why
