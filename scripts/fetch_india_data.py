#!/usr/bin/env python3
"""Download the IMD gridded climate files and the WRD Maharashtra reservoir-storage PDFs.

Run it on a machine with direct access to Indian government sites (standard library only):

    python3 scripts/fetch_india_data.py                       # saves into data/raw/imd and data/raw/wrd
    python3 scripts/fetch_india_data.py --out ~/Downloads/mh_water_data

Endpoints were checked on 9 Dec 2026 from a browser on an Indian connection:
  IMD rainfall 0.25 deg  POST https://imdpune.gov.in/cmpg/Griddata/rainfall.php   rain=<year>     (2024: 25,495,560 bytes = 129*135*366*4)
  IMD Tmax 1 deg         POST https://imdpune.gov.in/cmpg/Griddata/maxtemp.php    maxtemp=<year>
  IMD Tmin 1 deg         POST https://imdpune.gov.in/cmpg/Griddata/mintemp.php    mintemp=<year>
  WRD storage report     GET  https://wrd.maharashtra.gov.in/Upload/PDF/Today's-Storage-Report{Eng|eng}-DD-MM-YYYY.pdf

Files are saved as imd/{rain|tmax|tmin}_{YEAR}.grd and wrd/wrd_DD-MM-YYYY.pdf. Each IMD file's size is checked
against its grid (a wrong size is deleted and reported). Existing good files are skipped, so it is safe to re-run.
A manifest.csv with SHA-256 hashes is written next to the folders.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36"
IMD = "https://imdpune.gov.in/cmpg/Griddata/"
WRD = "https://wrd.maharashtra.gov.in/Upload/PDF/"
GRIDS = {"rain": ("rainfall.php", "rain", 129 * 135), "tmax": ("maxtemp.php", "maxtemp", 31 * 31),
         "tmin": ("mintemp.php", "mintemp", 31 * 31)}


def ndays(y: int) -> int:
    return 366 if (y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)) else 365


def http(url: str, data: bytes | None = None, referer: str | None = None, tries: int = 3, timeout: int = 180) -> bytes:
    last = None
    for i in range(tries):
        req = urllib.request.Request(url, data=data, headers={"User-Agent": UA, **({"Referer": referer} if referer else {})})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code in (403, 404):
                raise
            last = e
        except Exception as e:  # noqa: BLE001
            last = e
        time.sleep(2 * (i + 1))
    raise RuntimeError(f"{url}: {last}")


def fetch_imd(out: Path, years: list[int], report: list[str]) -> None:
    d = out / "imd"
    d.mkdir(parents=True, exist_ok=True)
    for var, (php, field, cells) in GRIDS.items():
        for y in years:
            dest = d / f"{var}_{y}.grd"
            want = cells * ndays(y) * 4
            if dest.exists() and dest.stat().st_size == want:
                report.append(f"ok (exists) {dest.name}")
                continue
            try:
                body = http(IMD + php, urllib.parse.urlencode({field: y}).encode(), referer=IMD)
            except Exception as e:  # noqa: BLE001
                report.append(f"MISSING {dest.name}: {e}")
                continue
            if len(body) != want:
                report.append(f"BAD SIZE {dest.name}: got {len(body)} bytes, expected {want} (not saved)")
                continue
            dest.write_bytes(body)
            report.append(f"downloaded {dest.name} ({len(body):,} bytes)")
            print(report[-1], flush=True)


def wrd_wanted() -> list[dt.date]:
    dates = {dt.date(2026, 7, 3), dt.date(2026, 10, 13), dt.date(2026, 11, 1)}
    dates |= {dt.date(y, 10, 15) for y in range(2016, 2027)}
    return sorted(dates)


def fetch_wrd(out: Path, report: list[str]) -> None:
    d = out / "wrd"
    d.mkdir(parents=True, exist_ok=True)
    for want in wrd_wanted():
        if (d / f"wrd_{want:%d-%m-%Y}.pdf").exists():
            report.append(f"ok (exists) wrd_{want:%d-%m-%Y}.pdf")
            continue
        got = None
        # exact date first, then +-1 ... +-5 days (only for the 15 October snapshots)
        offs = [0] if (want.month, want.day) != (10, 15) else [0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5]
        for off in offs:
            day = want + dt.timedelta(days=off)
            for tag in ("Eng", "eng"):
                url = WRD + urllib.parse.quote(f"Today's-Storage-Report{tag}-{day:%d-%m-%Y}.pdf", safe="-")
                try:
                    body = http(url, tries=2, timeout=60)
                except urllib.error.HTTPError:
                    continue
                except Exception as e:  # noqa: BLE001
                    report.append(f"ERROR {url}: {e}")
                    continue
                if body[:4] == b"%PDF":
                    got = (day, body, url)
                    break
            if got:
                break
        if not got:
            report.append(f"MISSING WRD report for {want:%d-%m-%Y} (tried +-{max(offs)} days)")
            continue
        day, body, url = got
        (d / f"wrd_{day:%d-%m-%Y}.pdf").write_bytes(body)
        note = "" if day == want else f" (nearest to {want:%d-%m-%Y})"
        report.append(f"downloaded wrd_{day:%d-%m-%Y}.pdf{note} from {url}")
        print(report[-1], flush=True)


def manifest(out: Path) -> None:
    rows = []
    for p in sorted(out.rglob("*")):
        if p.is_file() and p.suffix.lower() in (".grd", ".pdf"):
            h = hashlib.sha256()
            with open(p, "rb") as f:
                for chunk in iter(lambda: f.read(1 << 20), b""):
                    h.update(chunk)
            rows.append({"file": str(p.relative_to(out)), "bytes": p.stat().st_size, "sha256": h.hexdigest()})
    with open(out / "manifest.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["file", "bytes", "sha256"])
        w.writeheader()
        w.writerows(rows)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(Path(__file__).resolve().parents[1] / "data" / "raw"))
    ap.add_argument("--from-year", type=int, default=2010)
    ap.add_argument("--to-year", type=int, default=2026)
    ap.add_argument("--only", choices=["imd", "wrd"])
    a = ap.parse_args()
    out = Path(a.out).expanduser()
    out.mkdir(parents=True, exist_ok=True)
    report: list[str] = []
    years = list(range(a.from_year, a.to_year + 1))
    if a.only != "wrd":
        fetch_imd(out, years, report)
    if a.only != "imd":
        fetch_wrd(out, report)
    manifest(out)
    (out / "fetch_report.txt").write_text("\n".join(report) + "\n")
    bad = [r for r in report if r.startswith(("MISSING", "BAD", "ERROR"))]
    print(f"\n{len(report) - len(bad)} ok, {len(bad)} problems (see {out/'fetch_report.txt'})")
    for r in bad:
        print("  ", r)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
