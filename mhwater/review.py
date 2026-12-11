"""Review gates: automatic checks, review reports, and human sign-off records."""
from __future__ import annotations

import datetime as dt
import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path

import yaml


@dataclass
class Check:
    name: str
    status: str          # PASS, FAIL, WARN
    detail: str = ""


@dataclass
class Review:
    stage: str
    title: str
    checks: list[Check] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    human_questions: list[str] = field(default_factory=list)
    spot_checks: list[str] = field(default_factory=list)

    def ok(self, name, cond: bool, detail_fail: str = "", detail_pass: str = "", warn_only=False):
        status = "PASS" if cond else ("WARN" if warn_only else "FAIL")
        self.checks.append(Check(name, status, str(detail_pass if cond else detail_fail)))
        return cond

    def fail(self, name, detail):
        self.checks.append(Check(name, "FAIL", str(detail)))

    def warn(self, name, detail):
        self.checks.append(Check(name, "WARN", str(detail)))

    @property
    def passed(self) -> bool:
        return all(c.status != "FAIL" for c in self.checks)


def fingerprint(files: list[Path]) -> str:
    h = hashlib.sha256()
    for f in sorted(files):
        h.update(f.name.encode())
        h.update(f.read_bytes())
    return h.hexdigest()[:16]


def write_report(rev: Review, path: Path, outputs: list[Path], fp: str, needs_signoff: bool, synthetic: bool) -> None:
    lines = [f"# {rev.stage} review: {rev.title}", "",
             f"Generated {dt.datetime.now().isoformat(timespec='seconds')}. Output fingerprint `{fp}`.", ""]
    if synthetic:
        lines += ["> **SYNTHETIC TEST RUN.** Inputs are made-up fixtures for testing the code. Nothing here is a result.", ""]
    verdict = "PASSED" if rev.passed else "FAILED"
    lines += [f"**Automatic review: {verdict}** "
              f"({sum(c.status == 'PASS' for c in rev.checks)} pass, {sum(c.status == 'WARN' for c in rev.checks)} warn, "
              f"{sum(c.status == 'FAIL' for c in rev.checks)} fail)", "", "| Check | Result | Detail |", "| --- | --- | --- |"]
    for c in rev.checks:
        lines.append(f"| {c.name} | {c.status} | {c.detail.replace('|', '/')} |")
    if rev.notes:
        lines += ["", "## Notes from the stage", ""] + [f"- {n}" for n in rev.notes]
    lines += ["", "## Outputs", ""] + [f"- `{o.as_posix()}`" for o in outputs]
    if needs_signoff:
        lines += ["", "## Human review (required before the next stage)", ""]
        lines += [f"- [ ] {q}" for q in rev.human_questions]
        if rev.spot_checks:
            lines += ["", "Spot-check these rows against their source documents:", ""] + [f"- [ ] {s}" for s in rev.spot_checks]
        lines += ["", "Record your decision:", "", "```",
                  f'python run_pipeline.py signoff {rev.stage} --name "YOUR NAME" --decision approve --note "what you checked"',
                  "```", "Use `--decision reject` to block the stage; the note is kept in the record."]
    path.write_text("\n".join(lines) + "\n")


def signoff_path(reviews_dir: Path, stage: str) -> Path:
    return reviews_dir / "signoff" / f"{stage}.yaml"


def record_signoff(reviews_dir: Path, stage: str, name: str, decision: str, note: str, fp: str) -> Path:
    p = signoff_path(reviews_dir, stage)
    p.parent.mkdir(parents=True, exist_ok=True)
    rec = {"stage": stage, "name": name, "decision": decision, "note": note,
           "date": dt.datetime.now().isoformat(timespec="seconds"), "fingerprint": fp}
    hist = p.with_suffix(".history.jsonl")
    with open(hist, "a") as f:
        f.write(json.dumps(rec) + "\n")
    p.write_text(yaml.safe_dump(rec, sort_keys=False))
    return p


def signoff_valid(reviews_dir: Path, stage: str, fp: str) -> tuple[bool, str]:
    p = signoff_path(reviews_dir, stage)
    if not p.exists():
        return False, "no sign-off yet"
    rec = yaml.safe_load(p.read_text())
    if rec.get("decision") != "approve":
        return False, f"sign-off decision is '{rec.get('decision')}'"
    if rec.get("fingerprint") != fp:
        return False, "outputs changed since sign-off; review again"
    return True, f"approved by {rec.get('name')} on {rec.get('date')}"
