"""Load configuration and enforce the parameter-status rule.

A parameter may be used by the model only if
  * its status in parameters.yaml / scenarios.yaml is 'verified' or starts with 'decided', or
  * the researcher has approved a value for it in approvals.yaml.
Anything else (TO_SOURCE, TO_DECIDE, TO_CLARIFY, lead, proposed_unsourced, ...) raises Blocked.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

USABLE_STATUSES = ("verified", "decided")
PLACEHOLDERS = {"TO_SOURCE", "TO_DECIDE", "TO_CLARIFY", "COMPUTE_FROM_DATA", "PENDING"}


class Blocked(Exception):
    """A parameter the model needs is not usable yet."""

    def __init__(self, key: str, reason: str):
        super().__init__(f"{key}: {reason}")
        self.key = key
        self.reason = reason


# Canonical parameter keys -> (document, dotted path, kind, status path or None)
# kind: range (low/mid/high), scalar (value), vector12, shares (dict summing to 1), dict, list
REGISTRY: dict[str, tuple[str, str, str, str | None]] = {
    "eth.yield.cane_juice": ("P", "ethanol.conversion_yield.cane_juice_or_b_heavy", "range", None),
    "eth.yield.molasses": ("P", "ethanol.conversion_yield.c_heavy_molasses", "range", None),
    "eth.yield.maize": ("P", "ethanol.conversion_yield.maize", "range", None),
    "eth.yield.fci_rice": ("P", "ethanol.conversion_yield.fci_rice", "range", None),
    "eth.yield.dfg": ("P", "ethanol.conversion_yield.damaged_foodgrains", "range", None),
    "eth.alloc_molasses": ("P", "ethanol.allocation_factor_molasses", "range", None),
    "eth.kc.sugarcane": ("P", "ethanol.crop_kc.sugarcane", "vector12", "ethanol.crop_kc.status"),
    "eth.kc.maize_kharif": ("P", "ethanol.crop_kc.maize_kharif", "vector12", "ethanol.crop_kc.status"),
    "eth.kc.rice": ("P", "ethanol.crop_kc.rice", "vector12", "ethanol.crop_kc.status"),
    "eth.kc_scale": ("P", "ethanol.kc_scale", "range", None),
    "eth.operating_days": ("P", "ethanol.distillery_operating_days", "range", None),
    "eth.utilisation": ("P", "ethanol.distillery_utilisation", "range", None),
    "eth.irr_eff.drip": ("P", "ethanol.irrigation_efficiency.drip", "range", "ethanol.irrigation_efficiency.status"),
    "eth.irr_eff.flood": ("P", "ethanol.irrigation_efficiency.flood", "range", "ethanol.irrigation_efficiency.status"),
    "dc.wue.closed_loop_air_cooled": ("P", "datacentre.wue_by_cooling.closed_loop_air_cooled", "range", "datacentre.wue_by_cooling.status"),
    "dc.wue.hybrid": ("P", "datacentre.wue_by_cooling.hybrid", "range", "datacentre.wue_by_cooling.status"),
    "dc.wue.evaporative": ("P", "datacentre.wue_by_cooling.evaporative", "range", "datacentre.wue_by_cooling.status"),
    "dc.load_factor": ("P", "datacentre.load_factor", "range", None),
    "dc.pue": ("P", "datacentre.pue", "range", None),
    "dc.realisation.2030": ("P", "datacentre.realisation_rate.researcher_assumption.2030", "dict", "datacentre.realisation_rate.researcher_assumption.status"),
    "dc.realisation.2035": ("P", "datacentre.realisation_rate.researcher_assumption.2035", "dict", "datacentre.realisation_rate.researcher_assumption.status"),
    "dc.realisation.range": ("P", "datacentre.realisation_rate.researcher_assumption.sensitivity_range", "list", "datacentre.realisation_rate.researcher_assumption.status"),
    "dc.cooling_mix.2025": ("P", "datacentre.cooling_mix.2025", "shares", "datacentre.cooling_mix.status"),
    "dc.cooling_mix.2035": ("P", "datacentre.cooling_mix.2035", "shares", "datacentre.cooling_mix.status"),
    "dc.ewif": ("P", "datacentre.ewif_grid", "range", None),
    "dc.re_share.park": ("P", "datacentre.re_share.green_park_floor", "scalar", None),
    "dc.re_share.non_park": ("P", "datacentre.re_share.non_park_facilities", "range", "datacentre.re_share.status"),
    "dc.high.mw_basis": ("S", "datacentre.capacity_scenarios.high.mw_basis", "scalar", "datacentre.capacity_scenarios.high.mw_basis_status"),
    "stress.isr_threshold": ("P", "stress.isr_threshold.primary", "scalar", "stress.isr_threshold.status"),
    "stress.isr_robustness": ("P", "stress.isr_threshold.robustness", "list", "stress.isr_threshold.status"),
    "stress.low_storage.severe": ("P", "stress.surface_low_storage.severe_frac", "scalar", "stress.surface_low_storage.status"),
    "stress.low_storage.moderate": ("P", "stress.surface_low_storage.moderate_frac", "scalar", "stress.surface_low_storage.status"),
    "stress.low_storage.below_mean": ("P", "stress.surface_low_storage.moderate_below_10yr_mean_frac", "scalar", "stress.surface_low_storage.status"),
}

# Which canonical keys each stage needs. 'optional' ones only produce a warning when blocked.
STAGE_NEEDS: dict[str, dict[str, list[str]]] = {
    "S2": {
        "required": ["eth.yield.cane_juice", "eth.yield.molasses", "eth.yield.maize", "eth.yield.fci_rice", "eth.yield.dfg",
                     "eth.alloc_molasses", "eth.kc.sugarcane", "eth.kc.maize_kharif", "eth.kc.rice"],
        "optional": ["eth.operating_days", "eth.utilisation", "eth.irr_eff.drip", "eth.irr_eff.flood"],
    },
    "S3": {
        "required": ["dc.wue.closed_loop_air_cooled", "dc.wue.hybrid", "dc.wue.evaporative", "dc.load_factor",
                     "dc.realisation.2030", "dc.realisation.2035", "dc.cooling_mix.2025", "dc.cooling_mix.2035",
                     "dc.high.mw_basis"],
        "optional": ["dc.pue", "dc.ewif", "dc.re_share.park", "dc.re_share.non_park"],  # indirect water: cut first
    },
    "S5": {
        "required": ["stress.isr_threshold", "stress.isr_robustness", "stress.low_storage.severe",
                     "stress.low_storage.moderate", "stress.low_storage.below_mean"],
        "optional": [],
    },
    "S6": {
        "required": ["eth.kc_scale", "dc.realisation.range"],
        "optional": [],
    },
}


def _get(doc: dict, dotted: str) -> Any:
    node: Any = doc
    for part in dotted.split("."):
        if isinstance(node, dict) and part in node:
            node = node[part]
        elif isinstance(node, dict) and part.isdigit() and int(part) in node:
            node = node[int(part)]
        else:
            raise KeyError(dotted)
    return node


def _usable_status(status: Any) -> bool:
    return isinstance(status, str) and status.strip().lower().startswith(USABLE_STATUSES)


def _is_number(x: Any) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool)


@dataclass
class Config:
    root: Path
    params: dict
    scenarios: dict
    approvals: dict = field(default_factory=dict)

    @classmethod
    def load(cls, root: Path, approvals_file: Path | None = None) -> "Config":
        root = Path(root)
        params = yaml.safe_load((root / "config" / "parameters.yaml").read_text())
        scen = yaml.safe_load((root / "config" / "scenarios.yaml").read_text())
        appr_path = approvals_file or (root / "config" / "approvals.yaml")
        approvals = {}
        if appr_path.exists():
            approvals = (yaml.safe_load(appr_path.read_text()) or {}).get("approvals") or {}
        return cls(root, params, scen, approvals)

    # ------------------------------------------------------------------
    def method(self, key: str) -> Any:
        return self.scenarios["method_defaults"][key]

    def get(self, key: str) -> Any:
        """Return a usable value for a canonical key, or raise Blocked."""
        if key in self.approvals:
            a = self.approvals[key]
            for f in ("values", "basis", "approved_by", "date"):
                if f not in a:
                    raise Blocked(key, f"approval entry lacks '{f}'")
            return self._check_kind(key, a["values"], REGISTRY[key][2])
        if key not in REGISTRY:
            raise KeyError(f"unknown parameter key {key}")
        doc_id, path, kind, status_path = REGISTRY[key]
        doc = self.params if doc_id == "P" else self.scenarios
        try:
            node = _get(doc, path)
        except KeyError:
            raise Blocked(key, f"missing at {path}")
        if isinstance(node, str) and node.strip() in PLACEHOLDERS:
            raise Blocked(key, f"value is {node.strip()}")
        # status: explicit status path, else node's own status, else parent's status
        status = None
        if status_path:
            try:
                status = _get(doc, status_path)
            except KeyError:
                status = None
        if status is None and isinstance(node, dict):
            status = node.get("status")
        if status is None:
            parent = path.rsplit(".", 1)[0]
            try:
                p = _get(doc, parent)
                status = p.get("status") if isinstance(p, dict) else None
            except KeyError:
                status = None
        if not _usable_status(status):
            raise Blocked(key, f"status is '{status}'")
        return self._check_kind(key, node, kind)

    @staticmethod
    def _check_kind(key: str, node: Any, kind: str) -> Any:
        if kind == "range":
            if not isinstance(node, dict):
                raise Blocked(key, "expected low/mid/high")
            vals = {k: node.get(k) for k in ("low", "mid", "high")}
            bad = [k for k, v in vals.items() if not _is_number(v)]
            if bad:
                raise Blocked(key, f"non-numeric {bad}: {[vals[b] for b in bad]}")
            if not vals["low"] <= vals["mid"] <= vals["high"]:
                raise Blocked(key, f"need low <= mid <= high, got {vals}")
            return vals
        if kind == "scalar":
            v = node.get("value") if isinstance(node, dict) else node
            if not (_is_number(v) or isinstance(v, str)) or (isinstance(v, str) and v in PLACEHOLDERS):
                raise Blocked(key, f"bad scalar {v!r}")
            return v
        if kind == "vector12":
            if not (isinstance(node, list) and len(node) == 12 and all(_is_number(x) for x in node)):
                raise Blocked(key, "expected a list of 12 numbers")
            return list(node)
        if kind == "shares":
            if not (isinstance(node, dict) and all(_is_number(v) for v in node.values())):
                raise Blocked(key, "expected numeric shares")
            if abs(sum(node.values()) - 1) > 1e-6:
                raise Blocked(key, f"shares sum to {sum(node.values())}, not 1")
            return dict(node)
        if kind == "dict":
            if not isinstance(node, dict):
                raise Blocked(key, f"expected a mapping, got {node!r}")
            if any(isinstance(v, str) and v in PLACEHOLDERS for v in node.values()):
                raise Blocked(key, "contains placeholders")
            return dict(node)
        if kind == "list":
            if not (isinstance(node, list) and all(_is_number(x) for x in node)):
                raise Blocked(key, "expected a numeric list")
            return list(node)
        raise ValueError(kind)

    def check_stage(self, stage: str) -> tuple[list[Blocked], list[Blocked]]:
        """Return (blocked_required, blocked_optional) for a stage."""
        req, opt = [], []
        needs = STAGE_NEEDS.get(stage, {"required": [], "optional": []})
        for k in needs["required"]:
            try:
                self.get(k)
            except Blocked as b:
                req.append(b)
        for k in needs["optional"]:
            try:
                self.get(k)
            except Blocked as b:
                opt.append(b)
        return req, opt

    def mid(self, key: str) -> Any:
        v = self.get(key)
        return v["mid"] if isinstance(v, dict) and "mid" in v else v
