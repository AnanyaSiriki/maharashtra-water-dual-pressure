"""Crop water requirement (FAO-56): Hargreaves ET0, extraterrestrial radiation, USDA-SCS effective rainfall."""
from __future__ import annotations

import numpy as np

MID_MONTH_DOY = np.array([15, 46, 74, 105, 135, 166, 196, 227, 258, 288, 319, 349])
DAYS_IN_MONTH = np.array([31, 28.25, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31])
GSC = 0.0820  # solar constant, MJ m-2 min-1


def extraterrestrial_radiation(lat_deg: float, doy: np.ndarray) -> np.ndarray:
    """FAO-56 eq. 21, MJ m-2 day-1."""
    phi = np.deg2rad(lat_deg)
    dr = 1 + 0.033 * np.cos(2 * np.pi * doy / 365)
    delta = 0.409 * np.sin(2 * np.pi * doy / 365 - 1.39)
    ws = np.arccos(np.clip(-np.tan(phi) * np.tan(delta), -1, 1))
    return (24 * 60 / np.pi) * GSC * dr * (ws * np.sin(phi) * np.sin(delta) + np.cos(phi) * np.cos(delta) * np.sin(ws))


def et0_hargreaves(tmax: np.ndarray, tmin: np.ndarray, lat_deg: float, month: np.ndarray) -> np.ndarray:
    """FAO-56 eq. 52, mm/day. month is 1..12."""
    ra = extraterrestrial_radiation(lat_deg, MID_MONTH_DOY[np.asarray(month) - 1])
    tmean = (tmax + tmin) / 2
    return 0.0023 * (tmean + 17.8) * np.sqrt(np.clip(tmax - tmin, 0, None)) * 0.408 * ra


def effective_rain_usda(p_mm_month: np.ndarray) -> np.ndarray:
    """USDA Soil Conservation Service method, monthly (as in CROPWAT)."""
    p = np.asarray(p_mm_month, dtype=float)
    return np.where(p <= 250, p * (125 - 0.2 * p) / 125, 125 + 0.1 * p)


def irrigation_requirement_mm(kc12: np.ndarray, et0_mm_day12: np.ndarray, rain_mm12: np.ndarray,
                              ir_scale: float | np.ndarray = 1.0) -> np.ndarray:
    """Net (consumptive) irrigation requirement per month, mm: ir_scale x max(0, ETc - Peff).

    ir_scale is the crop-water uncertainty multiplier (researcher choice: triangular 0.90/1.00/1.10),
    applied to the net requirement, not to Kc. Broadcasts over a leading draws axis.
    """
    etc = np.asarray(kc12) * np.asarray(et0_mm_day12) * DAYS_IN_MONTH
    return np.asarray(ir_scale)[..., None] * np.clip(etc - effective_rain_usda(rain_mm12), 0, None)
