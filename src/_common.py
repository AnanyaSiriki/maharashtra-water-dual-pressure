"""Shared entry point for the numbered pipeline scripts (src/00_*.py ... src/07_*.py)."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from mhwater import pipeline  # noqa: E402


def workspace(argv=None) -> pipeline.Workspace:
    ap = argparse.ArgumentParser()
    ap.add_argument("--test", action="store_true", help="run on the SYNTHETIC workspace in test_run/")
    a = ap.parse_args(argv)
    if a.test:
        tw = ROOT / "test_run"
        if not tw.exists():
            sys.path.insert(0, str(ROOT / "tests"))
            from make_fixtures import build  # noqa: E402
            build(tw)
        return pipeline.Workspace(ROOT, tw, test=True)
    return pipeline.Workspace(ROOT, ROOT)


def stage(s: str, argv=None) -> None:
    ws = workspace(argv)
    ok, log = pipeline.run_one(ws, s)
    print("\n".join(log))
    sys.exit(0 if ok else 1)
