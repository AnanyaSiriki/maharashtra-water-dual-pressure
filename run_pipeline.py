#!/usr/bin/env python3
"""Run the Maharashtra water-demand pipeline with review gates. See ROADMAP.md."""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from mhwater import outputs, pipeline, provenance  # noqa: E402
from mhwater.review import record_signoff  # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status", help="regenerate and print STATUS.md")
    r = sub.add_parser("run", help="run from the first unfinished stage; stops at any gate")
    r.add_argument("--stage", choices=pipeline.ORDER, help="re-run one stage only (upstream not checked)")
    s = sub.add_parser("signoff", help="record your review decision for a stage")
    s.add_argument("stage", choices=sorted(pipeline.HUMAN))
    s.add_argument("--name", required=True)
    s.add_argument("--decision", choices=["approve", "reject"], required=True)
    s.add_argument("--note", default="")
    lf = sub.add_parser("log-file", help="hash a raw file and add it to data_log.csv")
    lf.add_argument("file")
    lf.add_argument("--dataset", required=True)
    lf.add_argument("--source-org", required=True)
    lf.add_argument("--url", required=True)
    lf.add_argument("--licence", default="")
    lf.add_argument("--notes", default="")
    lf.add_argument("--download-date")
    t = sub.add_parser("test", help="full run on SYNTHETIC fixtures in test_run/ (outputs NOT FOR PUBLICATION)")
    t.add_argument("--keep", action="store_true", help="keep an existing test_run/ instead of rebuilding")
    cp = sub.add_parser("check-paper", help="flag numbers in a draft that are not in numbers.json")
    cp.add_argument("draft")
    a = ap.parse_args(argv)

    ws = pipeline.Workspace(ROOT, ROOT)
    if a.cmd == "status":
        print(pipeline.write_status(ws).read_text())
    elif a.cmd == "run":
        for line in pipeline.run_all(ws, a.stage):
            print(line)
        print("\nSee STATUS.md and reviews/.")
    elif a.cmd == "signoff":
        st = ws.state()
        rec = st.get(a.stage)
        if not rec or not rec["auto_pass"]:
            sys.exit(f"{a.stage} has not passed its automatic review; nothing to sign off")
        fp = pipeline.stage_fp(ws, st, a.stage)
        if fp != rec["fingerprint"]:
            sys.exit(f"{a.stage} outputs changed since the stage ran; run it again first")
        p = record_signoff(ws.reviews, a.stage, a.name, a.decision, a.note, fp)
        pipeline.write_status(ws)
        print(f"Recorded {a.decision} for {a.stage} -> {p.relative_to(ROOT)}")
    elif a.cmd == "log-file":
        f = Path(a.file)
        if ws.raw.resolve() not in f.resolve().parents:
            sys.exit("put the file in data/raw/ (or a subfolder of it) first")
        row = provenance.log_file(ws.log, f, a.dataset, a.source_org, a.url, a.licence, a.notes, a.download_date)
        print(f"Logged {row['file_name']} sha256={row['sha256'][:16]}...")
    elif a.cmd == "test":
        tw = ROOT / "test_run"
        if not a.keep and tw.exists():
            shutil.rmtree(tw)
        if not tw.exists():
            sys.path.insert(0, str(ROOT / "tests"))
            from make_fixtures import build  # noqa: E402
            build(tw)
        tws = pipeline.Workspace(ROOT, tw, test=True)
        for line in pipeline.run_all(tws):
            print(line)
        print(f"\nTest workspace: {tw.relative_to(ROOT)}/ (STATUS.md, reviews/, outputs/). SYNTHETIC: not results.")
    elif a.cmd == "check-paper":
        nums = ROOT / "outputs" / "S7" / "numbers.json"
        if not nums.exists():
            sys.exit("no outputs/S7/numbers.json yet")
        flagged = outputs.check_paper(Path(a.draft), nums)
        print("All numbers match numbers.json." if not flagged else
              "Numbers not found in numbers.json (check each by hand):\n" + "\n".join(flagged))


if __name__ == "__main__":
    main()
