"""Data log, file hashes and the synthetic-data guard."""
from __future__ import annotations

import csv
import datetime as dt
import hashlib
from pathlib import Path

LOG_COLUMNS = ["dataset", "source_org", "url", "download_date", "file_name", "sha256", "licence", "status", "notes"]
SYNTHETIC_TAG = "SYNTHETIC"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_log(log_path: Path) -> list[dict]:
    if not log_path.exists():
        return []
    with open(log_path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def log_file(log_path: Path, file_path: Path, dataset: str, source_org: str, url: str,
             licence: str = "", notes: str = "", download_date: str | None = None) -> dict:
    """Append one row for a raw file. Refuses duplicates by file name."""
    rows = read_log(log_path)
    name = Path(file_path).name
    if any(r["file_name"] == name for r in rows):
        raise ValueError(f"{name} is already in the data log; rename the file or edit the log by hand")
    row = {
        "dataset": dataset, "source_org": source_org, "url": url,
        "download_date": download_date or dt.date.today().isoformat(),
        "file_name": name, "sha256": sha256(Path(file_path)), "licence": licence,
        "status": "raw", "notes": notes,
    }
    new = not log_path.exists() or log_path.stat().st_size == 0
    with open(log_path, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=LOG_COLUMNS)
        if new:
            w.writeheader()
        w.writerow(row)
    return row


def check_raw_files(log_path: Path, raw_dir: Path) -> list[str]:
    """Return a list of problems: unlogged files, missing files, hash mismatches."""
    problems = []
    rows = {r["file_name"]: r for r in read_log(log_path)}
    present: dict[str, Path] = {}
    if raw_dir.exists():
        for p in sorted(raw_dir.rglob("*")):
            if p.is_file() and not any(part.startswith(".") for part in p.relative_to(raw_dir).parts):
                if p.name in present:
                    problems.append(f"DUPLICATE NAME: {p.relative_to(raw_dir)} and {present[p.name].relative_to(raw_dir)}")
                present[p.name] = p
    for name in sorted(present):
        if name not in rows:
            problems.append(f"UNLOGGED: {name} is in {raw_dir.name}/ but not in the data log")
    for name, r in rows.items():
        if name not in present:
            problems.append(f"MISSING: {name} is in the data log but not in {raw_dir.name}/")
        elif sha256(present[name]) != r["sha256"]:
            problems.append(f"HASH MISMATCH: {name} changed since it was logged")
    return problems


def synthetic_sources(log_path: Path) -> set[str]:
    return {r["file_name"] for r in read_log(log_path) if SYNTHETIC_TAG in (r.get("dataset", "") + r.get("status", ""))}
