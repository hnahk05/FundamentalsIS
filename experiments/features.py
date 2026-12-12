"""Feature builders: the authors' encodings (faithful) and our method extensions.

Window convention (Table II of the paper, and the corrected repository code):
    (start, length) = (-a, b)  ->  samples t-a+1-?  ... precisely: value at t aggregates
    series[t+end-length+1 .. t+end] with end = start + length  (end <= 0, causal).
    E.g. (-100, 30) at 1 Hz uses t-99 .. t-70.   This equals
    ``series.shift(-end).rolling(length)`` as in ``trencher.model.pipeline``.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from simtwin import COL, LAYERS, PCT, TOOL_OFFSET_M


# ----------------------------------------------------------------------------------
# authors' aggregation (identical semantics to Pipeline.aggregate_current_cable)
# ----------------------------------------------------------------------------------
def agg(series: pd.Series, aggregation: str, window=None) -> pd.Series:
    if aggregation == "diff":
        return series.diff()
    start, length = window
    end = start + length
    if end > 0 or length < 1:
        raise ValueError("window must end at or before t")
    s = series.diff() if aggregation == "avgdiff" else series
    w = s.shift(-end).rolling(length)
    if aggregation in ("mean", "avgdiff"):
        return w.mean()
    if aggregation == "var":
        return w.var()
    raise ValueError(aggregation)


def from_spec(df: pd.DataFrame, spec: list[dict]) -> pd.DataFrame:
    out = {}
    for d in spec:
        name = f"{d['varname']}_{d['aggregation']}" if d.get("aggregation") else d["varname"]
        if d.get("window"):
            name += f"({d['window'][0]},{d['window'][1]})"
        out[name] = agg(df[d["varname"]], d["aggregation"], d.get("window"))
    return pd.DataFrame(out, index=df.index)


# Final validated model of the authors (config.yaml of the replication package)
PAPER_SPEC = [
    dict(varname=COL["depth"], aggregation="diff"),
    dict(varname=COL["boulder"], aggregation="mean", window=[-60, 60]),
    dict(varname=PCT["L01"], aggregation="mean", window=[-60, 60]),
    dict(varname=COL["load"], aggregation="var", window=[-100, 30]),
]

# Speculation encodings of Table III (RQ2) + a placebo sensor
TABLE3_SPEC = [
    dict(varname=COL["depth"], aggregation="diff", label="H2 DoL (diff)"),
    dict(varname=COL["load"], aggregation="var", window=[-100, 30], label="H4 load consistency var(-100,30)"),
    dict(varname=COL["speed"], aggregation="avgdiff", window=[-3, 3], label="H3 speed direct avgdiff(-3,3)"),
    dict(varname=COL["speed"], aggregation="avgdiff", window=[-60, 24], label="H3 speed lagged avgdiff(-60,24)"),
    *[dict(varname=PCT[k], aggregation="mean", window=[-60, 60], label=f"H5 soil {k} mean(-60,60)") for k in LAYERS],
    dict(varname=COL["pump"], aggregation="mean", window=[-60, 60], label="placebo LP pump pressure"),
]

RAW_COLS = [COL["depth"], COL["load"], COL["speed"], COL["pfwd"], COL["paft"], COL["pump"],
            COL["boulder"], *[PCT[k] for k in LAYERS]]


def raw_features(df: pd.DataFrame) -> pd.DataFrame:
    """Knowledge-free baseline: instantaneous raw sensor values at forecast time t."""
    return df[RAW_COLS].copy()


# ----------------------------------------------------------------------------------
# Extensions
# ----------------------------------------------------------------------------------
def ilr(comp: np.ndarray) -> np.ndarray:
    """Isometric log-ratio (pivot coordinates) of a D-part composition, shape (D, n)->(D-1, n).

    Removes the sum-to-one collinearity of the soil-layer proportions (paper threat to
    validity, Sec. IX) while keeping a bijective, interpretable map (Egozcue et al. 2003).
    """
    c = np.clip(comp, 1e-4, None)
    c = c / c.sum(0)
    D = c.shape[0]
    logc = np.log(c)
    out = []
    for i in range(D - 1):
        rest = logc[i + 1:].mean(0)
        k = D - i - 1
        out.append(np.sqrt(k / (k + 1)) * (logc[i] - rest))
    return np.stack(out)


def _prefix(a):
    return np.r_[0.0, np.cumsum(a)]


def _range_mean(prefix, lo, hi):
    hi = np.maximum(hi, lo + 1)
    return (prefix[hi] - prefix[lo]) / (hi - lo)


def _sparse_table_max(a):
    tbl = [a]
    j = 1
    while (1 << j) <= len(a):
        prev = tbl[-1]
        half = 1 << (j - 1)
        tbl.append(np.maximum(prev[:-half], prev[half:]))
        j += 1
    return tbl


def _range_max(tbl, lo, hi):
    hi = np.maximum(hi, lo + 1)
    length = hi - lo
    k = np.floor(np.log2(length)).astype(int)
    out = np.empty(len(lo))
    for kk in np.unique(k):
        m = k == kk
        t = tbl[kk]
        out[m] = np.maximum(t[lo[m]], t[hi[m] - (1 << kk)])
    return out


def extension_features(df: pd.DataFrame, survey: dict, horizon: int, blocks: set[str]) -> pd.DataFrame:
    """Our knowledge encodings. `blocks` selects which extensions are active.

    'multiscale' : DoL increase over 30 s and 120 s (physical ACG settling time) and
                   label-consistent load statistics (local z-score vs trailing 600 s / 30 s).
    'lookahead'  : soil composition (ILR) and boulder probability on the ACG path that
                   will be ploughed during the next `horizon` seconds, in the DISTANCE
                   domain: [x-15, x-15+v*h]. The survey is prior knowledge (BAS), not a
                   future sensor reading, so this is causal.
    'precursor'  : forward-jetting-pressure anomaly recorded by the forward tool at the
                   positions the ACG will reach within `horizon` s; speed-adaptive lag
                   (15 m / v) instead of a fixed time window (authors' future work).
    """
    out = {}
    load = df[COL["load"]]
    depth = -df[COL["depth"]]  # positive metres below seabed
    v = df[COL["speed"]].to_numpy()
    if "multiscale" in blocks:
        out["dol_incr_30"] = (depth - depth.shift(30)).clip(lower=0)
        out["dol_incr_120"] = (depth - depth.shift(120)).clip(lower=0)
        m600 = load.rolling(600).mean()
        s600 = load.rolling(600).std()
        out["load_z600"] = (load - m600) / (s600 + 1e-6)
        out["load_var30"] = load.rolling(30).var()
        out["load_var(-100,30)"] = agg(load, "var", [-100, 30])
        out["load_slope30"] = load - load.shift(30)
        out["load_now"] = load                    # instantaneous context (also in raw baseline)
        out["depth_now"] = depth
    if "lookahead" in blocks or "precursor" in blocks:
        x = df["pos_m"].to_numpy()
        reach = v / 3600.0 * horizon           # metres the ACG covers within the horizon
        lo = np.clip(np.floor(x - TOOL_OFFSET_M).astype(int), 0, None)
        hi = np.floor(x - TOOL_OFFSET_M + reach + 3).astype(int)
    if "lookahead" in blocks:
        comp = survey["comp"]
        n_grid = comp.shape[1]
        hi_s = np.clip(hi, 1, n_grid - 1)
        lo_s = np.clip(lo, 0, n_grid - 2)
        z = ilr(comp)
        for j in range(z.shape[0]):
            out[f"soil_ilr{j + 1}_ahead"] = _range_mean(_prefix(z[j]), lo_s, hi_s)
        b = survey["boulder"].astype(float)
        out["boulder_ahead_mean"] = _range_mean(_prefix(b), lo_s, hi_s)
        l01 = comp[1].astype(float)
        out["boulder_x_L01_ahead"] = _range_mean(_prefix(b * l01), lo_s, hi_s)
    if "precursor" in blocks:
        p = df[COL["pfwd"]]
        anomaly = (p - p.rolling(300, min_periods=30).median()).fillna(0).to_numpy()
        n_grid = int(x.max()) + 2
        bins = np.clip(x.astype(int), 0, n_grid - 1)
        sums = np.bincount(bins, weights=anomaly, minlength=n_grid)
        cnt = np.bincount(bins, minlength=n_grid)
        grid = np.divide(sums, cnt, out=np.zeros(n_grid), where=cnt > 0)
        # causality: only metres the forward tool has fully passed before t
        passed = np.floor(x).astype(int) - 1
        lo_p = np.clip(lo, 0, n_grid - 2)
        hi_p = np.clip(np.minimum(hi, passed), lo_p + 1, n_grid - 1)
        tbl = _sparse_table_max(grid)
        out["fwd_anom_max_ahead"] = _range_max(tbl, lo_p, hi_p)
        out["fwd_anom_mean_ahead"] = _range_mean(_prefix(grid), lo_p, hi_p)
        # soil resistance "probed" by the forward tool on the ACG path ahead, z-scored with
        # the cable's own past (expanding statistics -> causal)
        mu = p.expanding(min_periods=60).mean()
        sd = p.expanding(min_periods=60).std()
        lvl = ((p - mu) / (sd + 1e-6)).fillna(0).to_numpy()
        g2 = np.divide(np.bincount(bins, weights=lvl, minlength=n_grid), cnt,
                       out=np.zeros(n_grid), where=cnt > 0)
        out["fwd_level_ahead"] = _range_mean(_prefix(g2), lo_p, hi_p)
        # point estimate where the ACG will be at t+h (speed-adaptive lag 15 m / v)
        tgt = np.floor(x - TOOL_OFFSET_M + reach).astype(int)
        lo_t = np.clip(np.minimum(tgt - 2, passed - 1), 0, n_grid - 2)
        hi_t = np.clip(np.minimum(tgt + 3, passed), lo_t + 1, n_grid - 1)
        out["fwd_level_at_target"] = _range_mean(_prefix(g2), lo_t, hi_t)
        out["fwd_anom_max_at_target"] = _range_max(tbl, lo_t, hi_t)
        # how much of the horizon is actually covered by already-recorded positions
        out["precursor_coverage"] = np.clip((hi_p - lo_p) / np.maximum(hi - lo, 1), 0, 1)
    return pd.DataFrame(out, index=df.index)
