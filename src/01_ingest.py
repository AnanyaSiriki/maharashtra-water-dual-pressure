#!/usr/bin/env python3
"""Stage S1: parse the logged raw files in data/raw/ (config/parsers.yaml) into data/parsed/, then build and
validate the standard tables (config/adapters.yaml) in data/interim/. Unlogged raw files are skipped and reported."""
import sys

from _common import ROOT, workspace

from mhwater import parsers, pipeline

if __name__ == "__main__":
    ws = workspace()
    if not ws.test:
        r = parsers.run_parsers(ROOT)
        print("\n".join(r["report"]))
        print("-> data/parsed/parse_report.md")
    ok, log = pipeline.run_one(ws, "S1")
    print("\n".join(log))
    sys.exit(0 if ok else 1)
