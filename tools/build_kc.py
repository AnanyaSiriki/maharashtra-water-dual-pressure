"""Build a 12-month crop-coefficient vector from FAO-56 stage values and a planting date.

FAO-56 (Allen et al. 1998) Kc curve: Kc_ini through the initial stage, linear to Kc_mid over
development, Kc_mid through mid-season, linear to Kc_end over late season (Ch. 6, Fig. 25).

For cycles longer than a year (sugarcane), the vector is the average Kc per calendar month per
year of land occupation: sum of daily Kc falling in that month over the cycle, divided by
(days in month x cycle length / 365). Annual water per hectare-year is then correct.

Usage: python tools/build_kc.py   -> prints candidate vectors (see docs/kc_candidates.md)
"""
from __future__ import annotations

import datetime as dt

import numpy as np

MONTH_DAYS = np.array([31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31])


def daily_kc(kc_ini, kc_mid, kc_end, l_ini, l_dev, l_mid, l_late):
    k = [kc_ini] * l_ini
    k += list(np.linspace(kc_ini, kc_mid, l_dev + 1)[1:])
    k += [kc_mid] * l_mid
    k += list(np.linspace(kc_mid, kc_end, l_late + 1)[1:])
    return np.array(k)


def monthly_vector(kc_daily, plant_month, plant_day=15):
    start = dt.date(2001, plant_month, plant_day)
    sums = np.zeros(12)
    for i, k in enumerate(kc_daily):
        d = start + dt.timedelta(days=i)
        sums[d.month - 1] += k
    years = max(len(kc_daily) / 365.0, 1.0)
    return np.round(sums / (MONTH_DAYS * years), 3)


CANDIDATES = {
    # name: (Kc ini, mid, end | stage lengths ini, dev, mid, late | planting month), source notes
    "sugarcane_adsali": ((0.40, 1.25, 0.75), (50, 70, 220, 140), 7,
                         "FAO-56 Table 12 Kc; Table 11 'virgin, Tropics' 480 d; planting mid-July (adsali) - calendar is an assumption"),
    "sugarcane_suru": ((0.40, 1.25, 0.75), (35, 60, 190, 120), 1,
                       "FAO-56 Table 12 Kc; Table 11 'virgin, Low Latitudes' 405 d; planting mid-January (suru) - assumption"),
    "sugarcane_ratoon": ((0.40, 1.25, 0.75), (30, 50, 180, 60), 12,
                         "FAO-56 Table 12 Kc; Table 11 'ratoon, Tropics' 320 d; regrowth from mid-December - assumption"),
    "maize_kharif": ((0.30, 1.20, 0.35), (20, 35, 40, 30), 6,
                     "FAO-56 Table 12 Kc mid 1.20, end 0.35 (dry harvest); Kc ini 0.30 = Table 12 cereals value, VERIFY; "
                     "Table 11 'Nigeria (humid)' 125 d as nearest tropical kharif row; sowing mid-June - assumption"),
    "rice_kharif": ((1.05, 1.20, 0.75), (30, 30, 60, 30), 7,
                    "FAO-56 Table 12 Kc ini 1.05, mid 1.20, end 0.90-0.60 (0.75 taken as midpoint - choice); "
                    "Table 11 'Tropics; Mediterranean' 150 d; transplanting mid-July - assumption"),
}


# CACP (2013-14) Maharashtra cane types: area share and duration in months
# (Price Policy for Sugarcane: the 2013-14 Sugar Season, as reproduced by SANDRP 2013).
# Stage lengths: FAO-56 Table 11 proportions scaled to the CACP duration (virgin: 'Low Latitudes'
# 35/60/190/120; ratoon: 'Tropics' 30/50/180/60). Planting months are assumptions to confirm.
CACP_CANE = {
    # name: (area share, duration months, planting month, FAO proportions)
    "adsali": (0.10, 17.0, 7, (35, 60, 190, 120)),
    "pre_seasonal": (0.30, 14.5, 10, (35, 60, 190, 120)),
    "suru": (0.20, 12.0, 1, (35, 60, 190, 120)),
    "ratoon": (0.40, 11.0, 12, (30, 50, 180, 60)),
}


def scaled_stages(props, months):
    total = round(months * 365 / 12)
    raw = np.array(props, dtype=float) / sum(props) * total
    st = np.floor(raw).astype(int)
    st[2] += total - st.sum()
    return tuple(int(x) for x in st)


def cacp_weighted_cane():
    vec = np.zeros(12)
    parts = {}
    for name, (share, months, pm, props) in CACP_CANE.items():
        v = monthly_vector(daily_kc(0.40, 1.25, 0.75, *scaled_stages(props, months)), pm)
        parts[name] = v
        vec += share * v
    return np.round(vec, 3), parts


if __name__ == "__main__":
    for name, (kc, stages, month, note) in CANDIDATES.items():
        v = monthly_vector(daily_kc(*kc, *stages), month)
        print(f"{name}: {list(map(float, v))}   # {note}")
    w, parts = cacp_weighted_cane()
    for n, v in parts.items():
        print(f"cacp_{n}: {list(map(float, v))}")
    print(f"sugarcane_cacp_weighted: {list(map(float, w))}")
