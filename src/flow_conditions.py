"""Flow conditions on the survey days, from public USGS and NOAA records.

No discharge was measured during the surveys. This script describes the flow on
each survey day from

  * daily mean discharge at USGS 01372500 (Wappinger Creek near Wappingers
    Falls, 181 mi2, downstream of all three sites; the only gauge on the creek
    active in 2018 and 2020), and at four neighbouring gauges;
  * hydrograph separation with the 12 methods of the `baseflow` package
    (Xie et al. 2020, 2024), giving a baseflow fraction BFI = baseflow / flow;
  * daily precipitation at the NOAA Climate Reference Network station
    Millbrook 3 W (USW00064756).

Downloads are cached in data/flow/ (delete a file to fetch it again).
Outputs: figures/table_flow.tex, docs/logs/flow_conditions.{txt,csv}.

    .venv/bin/python src/flow_conditions.py
"""
import io
import sys
import urllib.request
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "flow"
LOG = ROOT / "docs" / "logs"

MAIN = "01372500"
# site number -> (name, drainage area in mi2 from the USGS site file)
GAUGES = {
    "01372500": ("Wappinger Creek near Wappingers Falls NY", 181.0),
    "01200000": ("Tenmile River near Gaylordsville CT", 203.0),
    "01199050": ("Salmon Creek at Lime Rock CT", 29.4),
    "01198000": ("Green River near Great Barrington MA", 51.0),
    "0137449480": ("East Branch Croton River near Putnam Lake NY", 62.1),
}
EAST_BRANCH = "01372100"  # closed gauge on the East Branch (Site 3), 1956-63 overlap
RAIN_STATION = "USW00064756"  # Millbrook 3 W, NY (US Climate Reference Network)
SURVEYS = [
    ("Site 1", "2018-09-28"),
    ("Site 2", "2018-10-05"),
    ("Site 3", "2018-10-19"),
    ("Site 3", "2018-10-26"),
    ("Chloride", "2020-07-20"),
]
SEP_WINDOW = ("2008", "2023")  # years of record given to the separation methods
CFS_TO_M3S = 0.0283168


def fetch(url, path):
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(url, headers={"User-Agent": "flow-conditions-script"})
        with urllib.request.urlopen(req, timeout=120) as r:
            path.write_bytes(r.read())
    return path


def discharge(site):
    """Daily mean discharge (cfs) as a date-indexed Series."""
    url = ("https://waterservices.usgs.gov/nwis/dv/?format=rdb&sites=%s"
           "&startDT=1928-01-01&endDT=2025-12-31&parameterCd=00060&statCd=00003" % site)
    rows = [l.split("\t") for l in fetch(url, DATA / f"usgs_{site}_dv.rdb").read_text().splitlines()
            if l.startswith("USGS")]
    q = pd.Series({pd.Timestamp(f[2]): pd.to_numeric(f[3], errors="coerce") for f in rows}).dropna()
    return q[q >= 0]


def rainfall():
    """Daily precipitation (mm) at Millbrook, Jul-Oct of 2018 and 2020."""
    parts = []
    for y in (2018, 2020):
        url = ("https://www.ncei.noaa.gov/access/services/data/v1?dataset=daily-summaries"
               f"&stations={RAIN_STATION}&startDate={y}-07-01&endDate={y}-10-31"
               "&dataTypes=PRCP&units=metric&format=csv&includeStationName=true")
        parts.append(pd.read_csv(fetch(url, DATA / f"noaa_{RAIN_STATION}_{y}.csv"), parse_dates=["DATE"]))
    return pd.concat(parts).set_index("DATE")["PRCP"]


def bfi_all_methods(q, area_mi2):
    """Baseflow / flow for every method in the baseflow package (columns = methods)."""
    from baseflow.separation import single
    w = q[SEP_WINDOW[0]:SEP_WINDOW[1]].asfreq("D").interpolate(limit=5).dropna()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        b, _ = single(w, area=area_mi2 * 2.58999, method="all")
    return b.div(w, axis=0).clip(upper=1)


def percentiles(q, day):
    """Percent of days with lower flow: same season in other years, and all days."""
    doy = q.index.day_of_year
    season = q[(abs(doy - day.day_of_year) <= 7) & (q.index.year != day.year)]
    return season.median(), 100 * (season < q[day]).mean(), 100 * (q < q[day]).mean()


def main():
    import importlib.metadata as md
    out = [f"baseflow package {md.version('baseflow')}; separation window {SEP_WINDOW[0]}-{SEP_WINDOW[1]}"]
    rain = rainfall()
    flows = {s: discharge(s) for s in GAUGES}
    bfi = {s: bfi_all_methods(flows[s], GAUGES[s][1]) for s in GAUGES}
    main_q = flows[MAIN]
    out.append(f"{MAIN} record {main_q.index[0].date()} to {main_q.index[-1].date()}, n={len(main_q)}, "
               f"median of all days {main_q.median():.0f} cfs")
    out.append(f"October 2018 days at or below the all-days median: {(main_q['2018-10'] <= main_q.median()).sum()}")
    out.append(f"methods: {', '.join(bfi[MAIN].columns)}")

    rows = []
    for label, d in SURVEYS:
        day = pd.Timestamp(d)
        smed, pseason, pall = percentiles(main_q, day)
        r = bfi[MAIN].loc[day]
        nb_bfi = [bfi[s].loc[day].median() for s in GAUGES if s != MAIN]
        nb_pct = [percentiles(flows[s], day)[2] for s in GAUGES if s != MAIN]
        one = pd.Timedelta(days=1)
        r3 = rain[day - 3 * one:day - one].sum()
        r7 = rain[day - 7 * one:day - one].sum()
        rows.append(dict(survey=label, date=d, q_cfs=main_q[day], q_m3s=main_q[day] * CFS_TO_M3S,
                         season_median_cfs=smed, pct_season=pseason, pct_all=pall,
                         bfi_median=r.median(), bfi_min=r.min(), bfi_max=r.max(), n_methods=r.notna().sum(),
                         nb_bfi_min=min(nb_bfi), nb_bfi_max=max(nb_bfi),
                         nb_pct_all_min=min(nb_pct), nb_pct_all_max=max(nb_pct),
                         rain_day=rain[day], rain_prev3=r3, rain_prev7=r7))
        out.append(f"\n{label} {d}: Q={main_q[day]:.4g} cfs ({main_q[day] * CFS_TO_M3S:.2f} m3/s); "
                   f"season median {smed:.0f} cfs; percentile season {pseason:.0f}, all days {pall:.0f}")
        out.append(f"  BFI {MAIN}: median {r.median():.2f}, range {r.min():.2f}-{r.max():.2f} ({r.notna().sum()} methods)")
        out.append("    " + " ".join(f"{m}={v:.2f}" for m, v in r.items()))
        for s in GAUGES:
            if s == MAIN:
                continue
            x = bfi[s].loc[day]
            _, ps, pa = percentiles(flows[s], day)
            out.append(f"  {s} {GAUGES[s][0]}: Q={flows[s][day]:.4g} cfs, pct season {ps:.0f}, all {pa:.0f}; "
                       f"BFI median {x.median():.2f} ({x.min():.2f}-{x.max():.2f})")
        out.append(f"  rain Millbrook: day {rain[day]:.1f} mm, previous 3 d {r3:.1f}, previous 7 d {r7:.1f}")
    df = pd.DataFrame(rows)

    q19, q26 = main_q["2018-10-19"], main_q["2018-10-26"]
    out.append(f"\nFlow change 19 -> 26 Oct 2018 at {MAIN}: {q19:.0f} -> {q26:.0f} cfs ({100 * (q26 / q19 - 1):.0f}%)")

    eb = discharge(EAST_BRANCH)
    j = pd.concat([main_q[main_q > 0], eb[eb > 0]], axis=1, keys=["main", "eb"]).dropna()
    so = j[j.index.month.isin([9, 10])]
    out.append(f"East Branch gauge {EAST_BRANCH} vs {MAIN}: overlap {j.index[0].date()} to {j.index[-1].date()} "
               f"(n={len(j)}); Spearman {j.corr('spearman').iloc[0, 1]:.2f}, Sep-Oct {so.corr('spearman').iloc[0, 1]:.2f}")

    LOG.mkdir(parents=True, exist_ok=True)
    (LOG / "flow_conditions.txt").write_text("\n".join(out) + "\n")
    df.to_csv(LOG / "flow_conditions.csv", index=False, float_format="%.4g")
    print("\n".join(out))

    tex = [r"\begin{tabular}{llrrrll}", r"\toprule",
           r"Survey & Date & $Q$ (m$^3$/s) & \multicolumn{2}{c}{Flow percentile} & Baseflow fraction & Rain (mm) \\",
           r" & & & season & all days & median (range) & 3 d / 7 d \\", r"\midrule"]
    for r in rows:
        date = pd.Timestamp(r["date"])
        tex.append(f"{r['survey']} & {date.day} {date:%b %Y} & {r['q_m3s']:.{2 if r['q_m3s'] < 1 else 1}f} & {r['pct_season']:.0f} & "
                   f"{r['pct_all']:.0f} & {r['bfi_median']:.2f} ({r['bfi_min']:.2f}--{r['bfi_max']:.2f}) & "
                   f"{r['rain_prev3']:.1f} / {r['rain_prev7']:.1f} \\\\")
    tex += [r"\bottomrule", r"\end{tabular}"]
    (ROOT / "figures" / "table_flow.tex").write_text("\n".join(tex) + "\n")


if __name__ == "__main__":
    sys.exit(main())
