"""Turn raw files into the standard interim tables, using config/adapters.yaml.

Adapter types
  csv / xlsx  : read a table, rename columns with column_map, add constants
  pdf_table   : extract tables from listed PDF pages with pdfplumber, then as csv
  parsed      : data/parsed/<table>.csv written by mhwater.parsers (src/01_ingest.py); if that
                file is absent, falls back to the manual file (so hand transcription still works)
  manual      : a hand-transcribed CSV in data/manual/ that already has the
                standard columns and a source_id per row (for PDFs that will not parse)
"""
from __future__ import annotations

import glob
from pathlib import Path

import pandas as pd
import yaml

from . import schemas


def _read(spec: dict, root: Path, path: Path) -> pd.DataFrame:
    kind = spec["type"]
    if kind == "csv":
        return pd.read_csv(path, skiprows=spec.get("skiprows", 0), header=spec.get("header_row", 0))
    if kind == "xlsx":
        return pd.read_excel(path, sheet_name=spec.get("sheet", 0), skiprows=spec.get("skiprows", 0),
                             header=spec.get("header_row", 0))
    if kind == "pdf_table":
        import pdfplumber
        frames = []
        with pdfplumber.open(path) as pdf:
            for pg in spec["pages"]:
                for t in pdf.pages[pg - 1].extract_tables():
                    if not t:
                        continue
                    h = spec.get("header_row", 0)
                    frames.append(pd.DataFrame(t[h + 1:], columns=[str(c).strip() for c in t[h]]))
        if not frames:
            raise ValueError(f"no tables found on pages {spec['pages']} of {path.name}")
        return pd.concat(frames, ignore_index=True)
    raise ValueError(f"unknown adapter type {kind}")


def run_adapters(root: Path, adapters_file: Path, interim_dir: Path, logged_sources: set[str]) -> dict:
    spec_all = yaml.safe_load(adapters_file.read_text()) or {}
    adapters = spec_all.get("adapters") or []
    out: dict[str, list[pd.DataFrame]] = {}
    problems: list[str] = []
    for spec in adapters:
        table = spec["table"]
        if table not in schemas.TABLES:
            problems.append(f"adapter for unknown table {table}")
            continue
        if spec["type"] == "parsed":
            ppath = root / spec.get("file", f"data/parsed/{table}.csv")
            mpath = root / spec.get("fallback", f"data/manual/{table}.csv")
            if ppath.exists():
                mpath = ppath
            elif not mpath.exists():
                if table not in schemas.OPTIONAL_TABLES:
                    problems.append(f"{table}: neither {ppath.relative_to(root)} (parser output) nor "
                                    f"{mpath.relative_to(root)} (hand transcription) exists")
                continue
            df = pd.read_csv(mpath)
        elif spec["type"] == "manual":
            mpath = root / spec.get("file", f"data/manual/{table}.csv")
            if not mpath.exists() and table in schemas.OPTIONAL_TABLES:
                continue
            if not mpath.exists():
                problems.append(f"{table}: manual file {mpath.relative_to(root)} not found")
                continue
            df = pd.read_csv(mpath)
        else:
            matches = sorted(glob.glob(str(root / spec["file"])))
            if not matches:
                problems.append(f"{table}: no raw file matches {spec['file']}")
                continue
            parts = []
            for m in matches:
                raw = _read(spec, root, Path(m))
                cmap = spec.get("column_map") or {}
                missing = [src for src in cmap.values() if src not in raw.columns]
                if missing:
                    problems.append(f"{table}: columns {missing} not in {Path(m).name}; found {list(raw.columns)[:12]}")
                    continue
                df = pd.DataFrame({tgt: raw[src] for tgt, src in cmap.items()})
                for col, val in (spec.get("constants") or {}).items():
                    df[col] = val
                for col, vmap in (spec.get("value_maps") or {}).items():
                    df[col] = df[col].map(lambda v, vm=vmap: vm.get(str(v).strip(), v))
                df["source_id"] = Path(m).name
                if spec.get("filter"):
                    df = df.query(spec["filter"])
                parts.append(df)
            if not parts:
                continue
            df = pd.concat(parts, ignore_index=True)
        out.setdefault(table, []).append(df)

    interim_dir.mkdir(parents=True, exist_ok=True)
    written = {}
    for table, frames in out.items():
        df = schemas.coerce(table, pd.concat(frames, ignore_index=True))
        df.to_csv(interim_dir / f"{table}.csv", index=False)
        written[table] = df
    missing_tables = set(schemas.TABLES) - set(written) - schemas.OPTIONAL_TABLES
    for t in sorted(missing_tables):
        problems.append(f"required table '{t}' was not produced by any adapter")
    districts = set(written["districts"]["district"].dropna()) if "districts" in written else None
    for table, df in written.items():
        problems += schemas.validate(table, df, logged_sources, districts)
    return {"tables": written, "problems": problems}


def load_interim(interim_dir: Path) -> dict[str, pd.DataFrame]:
    tables = {}
    for t in schemas.TABLES:
        f = interim_dir / f"{t}.csv"
        if f.exists():
            tables[t] = schemas.coerce(t, pd.read_csv(f))
    return tables
