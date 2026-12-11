"""Flexible parsers for the raw files the researcher downloads into data/raw/.

Each parser reads one kind of source and writes a standard table (mhwater/schemas.py) into data/parsed/,
with a source_id per row equal to the raw file's name in data_log.csv. Column names are matched loosely
(synonyms + fuzzy matching), because government spreadsheets and PDFs change their headers between years.

Parsers
  boundaries   GeoJSON districts            -> districts (centroid lat/lon, WRD region as supply unit)
  imd_grd      IMD binary gridded daily     -> climate_monthly (rain, tmax, tmin; district means)
  ingres       CGWB/INGRES unit table       -> groundwater_units
  wrd          WRD daily storage report PDF -> reservoir_storage
  sugar        Sugar Commissionerate table  -> sugar_mills (cane crushed, recovery, molasses % cane)
  parivesh     EC / consent PDF text        -> data/manual/drafts/parivesh_candidates.csv (for checking)
"""
from __future__ import annotations

import datetime as dt
import difflib
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from matplotlib.path import Path as MPath

ROOT = Path(__file__).resolve().parents[1]


# ---------------------------------------------------------------- helpers
def norm(s) -> str:
    return re.sub(r"[^a-z0-9%]+", " ", str(s).lower()).strip()


def find_col(columns, synonyms: list[str], cutoff: float = 0.75, exclude=()) -> str | None:
    """Best column whose normalised name contains, or fuzzily matches, one of the synonyms."""
    cols = [c for c in columns if c not in exclude]
    ncols = {c: norm(c) for c in cols}
    for syn in synonyms:                      # 1) every synonym word present
        words = norm(syn).split()
        hits = [c for c, n in ncols.items() if all(w in n.split() or w in n for w in words)]
        if hits:
            return min(hits, key=lambda c: len(ncols[c]))
    best, score = None, 0.0                   # 2) fuzzy
    for c, n in ncols.items():
        for syn in synonyms:
            r = difflib.SequenceMatcher(None, n, norm(syn)).ratio()
            if r > score:
                best, score = c, r
    return best if score >= cutoff else None


def header_row(raw: pd.DataFrame, keywords: list[str], max_rows: int = 40) -> int:
    """Index of the first row that contains at least half of the keywords."""
    need = max(1, len(keywords) // 2)
    for i in range(min(max_rows, len(raw))):
        row = " ".join(norm(v) for v in raw.iloc[i].tolist())
        if sum(norm(k) in row for k in keywords) >= need:
            return i
    raise ValueError(f"no header row with keywords {keywords}")


def read_table(path: Path, keywords: list[str], sheet=None) -> pd.DataFrame:
    """Read csv/xlsx with an unknown number of title rows above the header."""
    if path.suffix.lower() in (".xlsx", ".xls"):
        raw = pd.read_excel(path, sheet_name=sheet or 0, header=None, dtype=str)
    else:
        import csv
        with open(path, newline="", encoding="utf-8", errors="replace") as fh:
            rows = list(csv.reader(fh))
        width = max((len(r) for r in rows), default=0)
        raw = pd.DataFrame([r + [""] * (width - len(r)) for r in rows]).replace("", np.nan)
    h = header_row(raw, keywords)
    head = raw.iloc[h].fillna("").astype(str)
    # merge a second header line when the next row is mostly text (two-line headers)
    nxt = raw.iloc[h + 1].fillna("").astype(str) if h + 1 < len(raw) else None
    if nxt is not None and sum(bool(re.search(r"[a-zA-Z]", v)) for v in nxt) > len(nxt) / 2:
        head = (head + " " + nxt).str.strip()
        h += 1
    df = raw.iloc[h + 1:].copy()
    df.columns = [c if c else f"col{i}" for i, c in enumerate(head)]
    return df.dropna(how="all")


def to_num(s: pd.Series) -> pd.Series:
    return pd.to_numeric(s.astype(str).str.replace(",", "").str.extract(r"(-?\d+\.?\d*)")[0], errors="coerce")


def district_cfg() -> dict:
    return yaml.safe_load((ROOT / "config" / "districts.yaml").read_text())


def canon_district(name, cfg=None) -> str | None:
    if name is None or (isinstance(name, float) and np.isnan(name)):
        return None
    cfg = cfg or district_cfg()
    s = re.sub(r"\s+", " ", str(name)).strip()
    s = re.sub(r"(?i)\bdistrict\b|\bdist\.?\b", "", s).strip()
    for k, v in cfg["aliases"].items():
        if norm(k) == norm(s):
            return v
    canon = [d for ds in cfg["region"].values() for d in ds]
    for d in canon:
        if norm(d) == norm(s):
            return d
    m = difflib.get_close_matches(s.title(), canon, n=1, cutoff=0.8)
    return m[0] if m else None


# ---------------------------------------------------------------- boundaries
def _rings(geom) -> list[np.ndarray]:
    polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
    return [np.asarray(p[0]) for p in polys]          # outer rings only


def polygons(geojson: Path, name_field="dtname") -> dict[str, list[np.ndarray]]:
    g = json.loads(Path(geojson).read_text())
    out: dict[str, list[np.ndarray]] = {}
    for f in g["features"]:
        out.setdefault(f["properties"][name_field], []).extend(_rings(f["geometry"]))
    return out


def centroid(rings: list[np.ndarray]) -> tuple[float, float]:
    A = cx = cy = 0.0
    for r in rings:
        x, y = r[:, 0], r[:, 1]
        cross = x[:-1] * y[1:] - x[1:] * y[:-1]
        a = cross.sum() / 2
        A += a
        cx += ((x[:-1] + x[1:]) * cross).sum() / 6
        cy += ((y[:-1] + y[1:]) * cross).sum() / 6
    return cy / A, cx / A                                  # lat, lon


def parse_boundaries(path: Path) -> dict[str, pd.DataFrame]:
    cfg = district_cfg()
    reg = {d: r for r, ds in cfg["region"].items() for d in ds}
    rows, dropped = [], []
    for name, rings in polygons(path).items():
        c = canon_district(name, cfg)
        if c is None or c not in reg:
            dropped.append(name)
            continue
        lat, lon = centroid(rings)
        rows.append({"district": c, "lat": lat, "lon": lon, "basin": reg[c], "source_id": path.name})
    df = pd.DataFrame(rows)
    missing = sorted(set(reg) - set(df["district"]))
    notes = [f"dropped (not a Maharashtra district): {dropped}"] if dropped else []
    if missing:
        notes.append(f"districts in config but not in boundaries: {missing}")
    return {"districts": df, "_notes": notes}


# ---------------------------------------------------------------- IMD gridded binary
IMD_GRIDS = {   # IMD Pune binary .grd layouts (as used by imdlib): (lat0, nlat, lon0, nlon, step, missing)
    "rain": (6.5, 129, 66.5, 135, 0.25, -999.0),
    "tmax": (7.5, 31, 67.5, 31, 1.0, 99.9),
    "tmin": (7.5, 31, 67.5, 31, 1.0, 99.9),
}


def read_imd_grd(path: Path, kind: str, year: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    lat0, nlat, lon0, nlon, step, miss = IMD_GRIDS[kind]
    data = np.fromfile(path, dtype="<f4")
    ndays = data.size / (nlat * nlon)
    expect = 366 if (year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)) else 365
    if ndays != expect:
        raise ValueError(f"{path.name}: {ndays} days of {kind} grid, expected {expect}; check kind/year/grid")
    arr = data.reshape(expect, nlat, nlon).astype(float)
    arr[np.isclose(arr, miss) | (arr < -90) | (arr > 1000)] = np.nan
    return arr, lat0 + step * np.arange(nlat), lon0 + step * np.arange(nlon)


def grid_to_districts(arr, lats, lons, polys: dict[str, list[np.ndarray]]) -> dict[str, np.ndarray]:
    """Daily district means over grid cells whose centres fall inside the district (nearest cell if none)."""
    LON, LAT = np.meshgrid(lons, lats)
    pts = np.column_stack([LON.ravel(), LAT.ravel()])
    out = {}
    for d, rings in polys.items():
        inside = np.zeros(len(pts), bool)
        for r in rings:
            inside |= MPath(r).contains_points(pts)
        if not inside.any():
            lat_c, lon_c = centroid(rings)
            inside[np.argmin((pts[:, 0] - lon_c) ** 2 + (pts[:, 1] - lat_c) ** 2)] = True
        flat = arr.reshape(arr.shape[0], -1)[:, inside]
        out[d] = np.nanmean(flat, axis=1) if np.isfinite(flat).any() else np.full(arr.shape[0], np.nan)
    return out


def parse_imd(files: list[Path], boundaries: Path) -> dict[str, pd.DataFrame]:
    """Files named like ..._<kind>_<year>.grd or containing 'rain'/'max'/'min' and a 4-digit year."""
    cfg = district_cfg()
    polys = {canon_district(k, cfg): v for k, v in polygons(boundaries).items()}
    polys = {k: v for k, v in polys.items() if k}
    series: dict[tuple, dict] = {}
    srcs: dict[tuple, str] = {}
    for f in files:
        n = f.name.lower()
        kind = ("rain" if ("rain" in n or n.startswith("rf")) else "tmax" if "max" in n else
                "tmin" if "min" in n else None)
        ym = re.search(r"(19|20)\d{2}", n)
        if not kind or not ym:
            continue
        year = int(ym.group(0))
        arr, la, lo = read_imd_grd(f, kind, year)
        series[(kind, year)] = grid_to_districts(arr, la, lo, polys)
        srcs[(kind, year)] = f.name
    rows = []
    years = sorted({y for (_, y) in series})
    for y in years:
        if not all((k, y) in series for k in ("rain", "tmax", "tmin")):
            continue
        dates = pd.date_range(f"{y}-01-01", f"{y}-12-31")
        for d in polys:
            df = pd.DataFrame({"rain": series[("rain", y)][d], "tmax": series[("tmax", y)][d],
                               "tmin": series[("tmin", y)][d]}, index=dates)
            m = df.groupby(df.index.month).agg(rain=("rain", "sum"), tmax=("tmax", "mean"), tmin=("tmin", "mean"))
            for mo, r in m.iterrows():
                rows.append({"district": d, "year": y, "month": mo, "rain_mm": r["rain"], "tmax_c": r["tmax"],
                             "tmin_c": r["tmin"], "source_id": srcs[("rain", y)]})
    notes = [f"years with incomplete rain/tmax/tmin sets skipped: {sorted(set(years) - {r['year'] for r in rows})}"]
    return {"climate_monthly": pd.DataFrame(rows), "_notes": notes}


# ---------------------------------------------------------------- CGWB / INGRES
def parse_ingres(path: Path) -> dict[str, pd.DataFrame]:
    df = read_table(path, ["assessment unit", "district", "extractable", "extraction", "stage", "categor"])
    c_unit = find_col(df.columns, ["assessment unit name", "assessment unit", "block", "taluka", "mandal"])
    c_dist = find_col(df.columns, ["district"], exclude=[c_unit])
    c_extr = find_col(df.columns, ["annual extractable ground water resource", "extractable ground water", "extractable"])
    c_use = find_col(df.columns, ["total ground water extraction", "total extraction", "gross ground water draft", "extraction"],
                     exclude=[c_extr])
    c_soe = find_col(df.columns, ["stage of ground water extraction", "stage of extraction", "stage"])
    c_cat = find_col(df.columns, ["categorization", "category", "categorisation"])
    need = {"unit": c_unit, "district": c_dist, "extractable": c_extr, "extraction": c_use, "stage": c_soe, "category": c_cat}
    if None in need.values():
        raise ValueError(f"{path.name}: could not find columns {[k for k, v in need.items() if v is None]} in {list(df.columns)[:15]}")
    units_hdr = " ".join(norm(c) for c in (c_extr, c_use))
    factor = 0.01 if "ham" in units_hdr else 1000.0 if "bcm" in units_hdr else 1.0   # ham -> MCM; BCM -> MCM
    cfg = district_cfg()
    catmap = {"safe": "safe", "semi critical": "semi_critical", "critical": "critical",
              "over exploited": "over_exploited", "saline": "saline"}
    out = pd.DataFrame({
        "unit_name": df[c_unit].astype(str).str.strip(),
        "district": df[c_dist].map(lambda v: canon_district(v, cfg)),
        "extractable_mcm": to_num(df[c_extr]) * factor,
        "extraction_mcm": to_num(df[c_use]) * factor,
        "soe_pct": to_num(df[c_soe]),
        "category": df[c_cat].map(lambda v: catmap.get(norm(v).replace("-", " "), None)),
    })
    out = out.dropna(subset=["district", "extractable_mcm"])
    out = out[~out["unit_name"].str.lower().str.contains("total")]
    out["unit_id"] = (out["district"] + "-" + out["unit_name"]).str.replace(r"\s+", "_", regex=True)
    out["source_id"] = path.name
    notes = [f"units converted with factor {factor} to MCM (header units: {'ham' if factor == 0.01 else 'BCM' if factor == 1000 else 'assumed MCM'})"]
    return {"groundwater_units": out, "_notes": notes}


# ---------------------------------------------------------------- WRD storage report
WRD_REGIONS = ["Amravati", "Aurangabad", "Konkan", "Nagpur", "Nashik", "Pune"]


WRD_NAME = {"nagpur": "Nagpur", "amravati": "Amravati", "chhatrapati": "Aurangabad", "aurangabad": "Aurangabad",
            "nashik": "Nashik", "pune": "Pune", "kokan": "Konkan", "konkan": "Konkan"}
_NUM = r"(\d[\d,]*\.?\d*)"
_ROW = re.compile(r"(?i)\b(Nagpur|Amravati|Chhatrapati|Aurangabad|Nashik|Pune|Kokan|Konkan)\s+" + r"\s+".join([_NUM] * 6)
                  + r"\s+" + _NUM + r"\s*%\s+" + _NUM + r"\s*%")


def wrd_rows_from_text(text: str) -> list[dict]:
    """Region rows of the WRD 'Maharashtra State (All dams) Projects' table (the format used by the 2026
    'Today's Storage Report'): region, no. of dams, dead, designed live, designed gross, today's live,
    today's gross, % of live, % same date last year. Wrapped names ('Chhatrapati / Sambhajinagar') are handled."""
    t = re.sub(r"(?i)Sambhajinagar", " ", text)
    m = re.search(r"(?i)\(?All dams\)?\s*Projects?", t)
    if not m:
        return []
    rows, seen = [], set()
    for r in _ROW.finditer(t[m.end():]):
        region = WRD_NAME[r.group(1).lower()]
        if region in seen:
            continue
        v = [float(x.replace(",", "")) for x in r.groups()[1:]]
        n, dead, live_d, gross_d, live_t, gross_t, pct_t, pct_ly = v
        if abs(100 * live_t / live_d - pct_t) > 1.0 or abs(dead + live_d - gross_d) > 0.02 * gross_d:
            continue                                  # internal consistency: live/designed = %, dead+live = gross
        seen.add(region)
        rows.append({"project": "All dams (region total)", "region": region, "n_dams": int(n),
                     "design_live_mcm": live_d, "live_mcm": live_t, "pct_last_year_same_date": pct_ly})
    return rows


def parse_wrd(path: Path) -> dict[str, pd.DataFrame]:
    import pdfplumber
    with pdfplumber.open(path) as pdf:
        text = "\n".join(p.extract_text() or "" for p in pdf.pages)
    dm = re.search(r"(\d{2})[-./](\d{2})[-./](\d{4})", path.name) or re.search(r"(\d{2})[-./](\d{2})[-./](\d{4})", text)
    if not dm:
        raise ValueError(f"{path.name}: no report date found")
    date = dt.date(int(dm.group(3)), int(dm.group(2)), int(dm.group(1)))
    rows = wrd_rows_from_text(text)
    if not rows:
        raise ValueError(f"{path.name}: no project rows recognised; transcribe by hand into data/manual/reservoir_storage.csv")
    df = pd.DataFrame(rows)
    df["basin"] = df.pop("region")        # surface unit = WRD region (decision D12)
    df["date"], df["source_id"] = date.isoformat(), path.name
    if len(df) != 6:
        return {"reservoir_storage": df.drop(columns=["n_dams", "pct_last_year_same_date"], errors="ignore"),
                "_notes": [f"WARNING {path.name}: found {len(df)} of 6 revenue regions ({sorted(df['basin'])})"]}
    return {"reservoir_storage": df.drop(columns=["n_dams", "pct_last_year_same_date"]),
            "_notes": [f"{len(df)} regions on {date}; region totals of all dams (D-10)"]}


# ---------------------------------------------------------------- Sugar Commissionerate
def parse_sugar(path: Path) -> dict[str, pd.DataFrame]:
    if path.suffix.lower() == ".pdf":
        import pdfplumber
        frames = []
        with pdfplumber.open(path) as pdf:
            for p in pdf.pages:
                for t in p.extract_tables():
                    if t and len(t) > 2:
                        frames.append(pd.DataFrame(t))
        if not frames:
            raise ValueError(f"{path.name}: no tables found")
        raw = pd.concat(frames, ignore_index=True).astype(str)
        h = header_row(raw, ["factory", "crush", "recovery", "molasses"])
        df = raw.iloc[h + 1:].copy()
        df.columns = [str(c) for c in raw.iloc[h]]
    else:
        df = read_table(path, ["factory", "crush", "recovery", "molasses"])
    c_name = find_col(df.columns, ["name of factory", "factory name", "sugar factory", "factory", "mill"])
    c_dist = find_col(df.columns, ["district"])
    c_cane = find_col(df.columns, ["cane crushed", "crushing", "crushed"])
    c_rec = find_col(df.columns, ["sugar recovery", "recovery %", "recovery"], exclude=[c_cane])
    c_mol = find_col(df.columns, ["final molasses % cane", "molasses % cane", "molasses %", "molasses"], exclude=[c_cane, c_rec])
    if None in (c_name, c_cane, c_rec, c_mol):
        raise ValueError(f"{path.name}: missing columns (factory/crushed/recovery/molasses) in {list(df.columns)[:15]}")
    cfg = district_cfg()
    unit_hdr = norm(c_cane)
    cane_factor = 1e5 if "lakh" in unit_hdr else 0.1 if "qtl" in unit_hdr or "quintal" in unit_hdr else 1.0
    out = pd.DataFrame({
        "factory": df[c_name].astype(str).str.strip(),
        "district": df[c_dist].map(lambda v: canon_district(v, cfg)) if c_dist else None,
        "cane_crushed_t": to_num(df[c_cane]) * cane_factor,
        "sugar_recovery_pct": to_num(df[c_rec]),
        "molasses_pct_cane": to_num(df[c_mol]),
    }).dropna(subset=["cane_crushed_t", "molasses_pct_cane"])
    out = out[~out["factory"].str.lower().str.contains("total")]
    season = re.search(r"(20\d{2})[-_ ]?(\d{2,4})", path.name)
    out["season"] = season.group(0) if season else ""
    out["source_id"] = path.name
    w = out["cane_crushed_t"]
    notes = [f"{len(out)} factories; cane-weighted molasses % cane = {(out['molasses_pct_cane'] * w).sum() / w.sum():.3f}"]
    return {"sugar_mills": out, "_notes": notes}


# ---------------------------------------------------------------- PARIVESH / MPCB
KLD_RE = re.compile(r"(?i)(total|fresh|domestic|recycled|treated|cooling|make[- ]?up)[^\n]{0,60}?([\d,]+\.?\d*)\s*(KLD|CMD|m3/d|m³/day|cum/day)")
MW_RE = re.compile(r"(?i)(IT load|IT capacity|critical (?:IT )?load|data cent(?:er|re) capacity)[^\n]{0,40}?([\d,]+\.?\d*)\s*MW")
EC_RE = re.compile(r"\b(EC\d{2}[A-Z]\d{3,4}[A-Z]{2}\d{5,7}[A-Z]?)\b")


def parse_parivesh(path: Path) -> dict[str, pd.DataFrame]:
    import pdfplumber
    with pdfplumber.open(path) as pdf:
        pages = [(i + 1, p.extract_text() or "") for i, p in enumerate(pdf.pages)]
    rows = []
    ec = next((m.group(1) for _, t in pages for m in EC_RE.finditer(t)), "")
    for pg, t in pages:
        for m in KLD_RE.finditer(t):
            rows.append({"file": path.name, "ec": ec, "page": pg, "kind": m.group(1).lower(),
                         "value": float(m.group(2).replace(",", "")), "unit": "KLD", "context": m.group(0)[:120]})
        for m in MW_RE.finditer(t):
            rows.append({"file": path.name, "ec": ec, "page": pg, "kind": m.group(1).lower(),
                         "value": float(m.group(2).replace(",", "")), "unit": "MW", "context": m.group(0)[:120]})
    notes = [f"{len(rows)} candidate values; image-only pages give none (check by eye)"]
    return {"_parivesh_candidates": pd.DataFrame(rows), "_notes": notes}


PARSERS = {"boundaries": parse_boundaries, "ingres": parse_ingres, "wrd": parse_wrd,
           "sugar": parse_sugar, "parivesh": parse_parivesh}


# ---------------------------------------------------------------- runner
def run_parsers(root: Path, raw: Path | None = None, parsed: Path | None = None,
                log: Path | None = None, spec_file: Path | None = None) -> dict:
    """Parse every logged raw file that config/parsers.yaml points at; write data/parsed/*.csv and a report."""
    from . import provenance
    raw = raw or root / "data" / "raw"
    parsed = parsed or root / "data" / "parsed"
    log = log or root / "data_log.csv"
    spec = yaml.safe_load((spec_file or root / "config" / "parsers.yaml").read_text())["parsers"]
    logged = {r["file_name"] for r in provenance.read_log(log)}
    tables: dict[str, list[pd.DataFrame]] = {}
    report = ["# Parse report", "", f"Run {dt.datetime.now().isoformat(timespec='seconds')}", ""]
    drafts = []
    for sp in spec:
        files = sorted(raw.glob(sp["files"]))
        if not files:
            report.append(f"- {sp['parser']}: no files match `data/raw/{sp['files']}`")
            continue
        unlogged = [f.name for f in files if f.name not in logged]
        if unlogged:
            report.append(f"- {sp['parser']}: SKIPPED unlogged files {unlogged} (log them first)")
        files = [f for f in files if f.name in logged]
        if not files:
            continue
        try:
            if sp["parser"] == "imd_grd":
                res = [parse_imd(files, raw / sp["boundaries"])]
            else:
                res = [PARSERS[sp["parser"]](f) for f in files]
        except Exception as e:  # noqa: BLE001
            report.append(f"- {sp['parser']}: ERROR {type(e).__name__}: {e}")
            continue
        for f, r in zip(files if sp["parser"] != "imd_grd" else [files[0]], res):
            for name, df in r.items():
                if name == "_notes":
                    continue
                if name == "_parivesh_candidates":
                    drafts.append(df)
                    continue
                tables.setdefault(name, []).append(df)
                report.append(f"- {sp['parser']}: {f.name if sp['parser'] != 'imd_grd' else f'{len(files)} files'} -> "
                              f"{name} ({len(df)} rows)")
            report += [f"    - note: {n}" for n in r.get("_notes", [])]
    parsed.mkdir(parents=True, exist_ok=True)
    written = {}
    for name, frames in tables.items():
        df = pd.concat(frames, ignore_index=True)
        df.to_csv(parsed / f"{name}.csv", index=False)
        written[name] = len(df)
    if drafts:
        d = root / "data" / "manual" / "drafts"
        d.mkdir(parents=True, exist_ok=True)
        pd.concat(drafts, ignore_index=True).to_csv(d / "parivesh_candidates.csv", index=False)
        report.append(f"- parivesh candidates for checking: data/manual/drafts/parivesh_candidates.csv")
    (parsed / "parse_report.md").write_text("\n".join(report) + "\n")
    return {"written": written, "report": report}
