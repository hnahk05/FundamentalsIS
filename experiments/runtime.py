"""Runtime improvements tied to the method (T1-T3).

T1  O(1) streaming feature extraction (ring buffer + running sums) for the on-device
    loop, vs. the naive O(w) recomputation a direct port of the windowed encodings does.
    Checked numerically against the pandas implementation used for training.
T2  Rolling temporal CV cost: authors' style (re-aggregate every past cable at every fold,
    fit on every 1 Hz row) vs cached per-cable features + autocorrelation-aware thinning.
T3  Coefficient quantisation (float32 -> float16 / int8) for the MCU footprint.
"""
from __future__ import annotations

import json
import sys
import time
import tracemalloc
from collections import deque
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "src"))
import evaluation as E  # noqa: E402
import features as F  # noqa: E402
import simtwin as S  # noqa: E402


# ------------------------------------------------------------------ T1 -------------
class RingWindow:
    """Running mean/var over samples [t+end-length+1, t+end] of a stream (end<=0). O(1)."""

    __slots__ = ("buf", "size", "end", "length", "i", "n", "s1", "s2")

    def __init__(self, start: int, length: int):
        self.end = start + length
        self.length = length
        self.size = -start + 1          # need samples back to t+start+1 ... t
        self.buf = [0.0] * self.size
        self.i = 0
        self.n = 0
        self.s1 = 0.0
        self.s2 = 0.0

    def push(self, x: float):
        size = self.size
        self.buf[self.i] = x
        self.n += 1
        # element entering the window: sample t+end ; leaving: t+end-length
        if self.n > -self.end:
            xin = self.buf[(self.i + self.end) % size]
            self.s1 += xin
            self.s2 += xin * xin
        if self.n > -self.end + self.length:
            xout = self.buf[(self.i + self.end - self.length) % size]
            self.s1 -= xout
            self.s2 -= xout * xout
        self.i = (self.i + 1) % size

    def ready(self):
        return self.n >= self.size

    def mean(self):
        return self.s1 / self.length

    def var(self):
        m = self.s1 / self.length
        return max(0.0, (self.s2 - self.length * m * m) / (self.length - 1))


class StreamingPaperFeatures:
    """depth diff, boulder mean(-60,60), L01 mean(-60,60), load var(-100,30)."""

    def __init__(self):
        self.prev_depth = None
        self.boulder = RingWindow(-60, 60)
        self.l01 = RingWindow(-60, 60)
        self.load = RingWindow(-100, 30)

    def update(self, depth, boulder, l01, load):
        d = None if self.prev_depth is None else depth - self.prev_depth
        self.prev_depth = depth
        self.boulder.push(boulder)
        self.l01.push(l01)
        self.load.push(load)
        if d is None or not self.load.ready() or not self.boulder.ready():
            return None
        return (d, self.boulder.mean(), self.l01.mean(), self.load.var())

    def state_floats(self):
        return 1 + 3 * 3 + self.boulder.size + self.l01.size + self.load.size


class NaivePaperFeatures:
    """Direct port: keep history, recompute each window from scratch every second."""

    def __init__(self):
        self.h = {k: deque(maxlen=101) for k in ("depth", "boulder", "l01", "load")}

    def update(self, depth, boulder, l01, load):
        for k, v in zip(("depth", "boulder", "l01", "load"), (depth, boulder, l01, load)):
            self.h[k].append(v)
        if len(self.h["load"]) < 101:
            return None
        dl = list(self.h["depth"])
        b = list(self.h["boulder"])[-60:]
        l1 = list(self.h["l01"])[-60:]
        w = list(self.h["load"])[-100:-70]
        m = sum(w) / len(w)
        var = sum((x - m) ** 2 for x in w) / (len(w) - 1)
        return (dl[-1] - dl[-2], sum(b) / len(b), sum(l1) / len(l1), var)

    def state_floats(self):
        return 4 * 101


def t1_streaming(df: pd.DataFrame, n: int = 30000):
    cols = [S.COL["depth"], S.COL["boulder"], S.PCT["L01"], S.COL["load"]]
    rows = df[cols].to_numpy()[:n].tolist()
    ref = F.from_spec(df.iloc[:n], F.PAPER_SPEC).to_numpy()
    res = {}
    for name, cls in [("naive_O(w)", NaivePaperFeatures), ("streaming_O(1)", StreamingPaperFeatures)]:
        reps = []
        for _ in range(3):
            f = cls()
            t0 = time.perf_counter()
            out = [f.update(*r) for r in rows]
            reps.append((time.perf_counter() - t0) / n * 1e6)
        got = np.array([o if o is not None else (np.nan,) * 4 for o in out], float)
        ok = ~np.isnan(got).any(1) & ~np.isnan(ref).any(1)
        err = float(np.max(np.abs(got[ok] - ref[ok])))
        tracemalloc.start()
        f = cls()
        for r in rows[:2000]:
            f.update(*r)
        cur, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        res[name] = dict(us_per_sample=float(np.median(reps)), max_abs_err_vs_pandas=err,
                         state_bytes_float32=f.state_floats() * 4, python_heap_peak_bytes=peak)
    t0 = time.perf_counter()
    F.from_spec(df.iloc[:n], F.PAPER_SPEC)
    res["pandas_offline_batch"] = dict(us_per_sample=(time.perf_counter() - t0) / n * 1e6)
    return res


# ------------------------------------------------------------------ T2 -------------
def t2_rolling_cv(cab, order, horizon=120):
    spec = E.ModelSpec("paper")
    # authors' style: every fold re-aggregates all past cables and fits on all rows
    t0 = time.perf_counter()
    scores_naive = []
    for k in range(2, len(order)):
        prepared = [E.prepare_cable(spec, *cab[c], horizon) for c in order[: k + 1]]
        X = np.concatenate([p[0] for p in prepared[: k - 1]])
        y = np.concatenate([p[1] for p in prepared[: k - 1]])
        m = E.Model(spec).fit(X, y)
        scores_naive.append((prepared[k][1], m.score(prepared[k][0])))
    t_naive = time.perf_counter() - t0
    y_all = np.concatenate([s[0] for s in scores_naive])
    auc_naive = roc_auc_score(y_all, np.concatenate([s[1] for s in scores_naive]))
    # ours: cache features once, thin training rows (stride 5)
    t0 = time.perf_counter()
    tab, info = E.rolling_cv(cab, order, spec, horizon)
    t_fast = time.perf_counter() - t0
    auc_fast = roc_auc_score(tab.y, tab.score)
    return dict(naive_seconds=t_naive, naive_auc=auc_naive, cached_thinned_seconds=t_fast,
                cached_thinned_auc=auc_fast, speedup=t_naive / t_fast)


# ------------------------------------------------------------------ T3 -------------
def t3_quantise(cab, order, spec, horizon=120, n_test=10):
    train, test = order[: len(order) - n_test], order[len(order) - n_test:]
    P = {c: E.prepare_cable(spec, *cab[c], horizon) for c in order}
    X = np.concatenate([P[c][0][:: E.TRAIN_STRIDE] for c in train])
    y = np.concatenate([P[c][1][:: E.TRAIN_STRIDE] for c in train])
    m = E.Model(spec).fit(X, y)
    Zt = m._transform(np.concatenate([P[c][0] for c in test]))
    yt = np.concatenate([P[c][1] for c in test])
    w, b = m.clf.coef_.ravel(), m.clf.intercept_[0]
    nz = np.count_nonzero(w)
    out = {}
    for name, wq, bytes_per in [
        ("float32", w.astype(np.float32), 4),
        ("float16", w.astype(np.float16).astype(np.float64), 2),
        ("int8", np.round(w / (np.abs(w).max() / 127)).astype(np.int8) * (np.abs(w).max() / 127), 1),
    ]:
        s = Zt @ wq + b
        out[name] = dict(auc=roc_auc_score(yt, s), coef_bytes=int(nz * bytes_per + nz * 2 + 4))
    return out


if __name__ == "__main__":
    out_dir = HERE.parent / "results" / "ext" / "runtime"
    out_dir.mkdir(parents=True, exist_ok=True)
    iv, cab = S.generate_campaign("kaskasi", 0, Path("unused"), write_csv=False)
    order = list(iv.Cycle)
    res = {"T1_streaming_features": t1_streaming(cab[order[5]][0])}
    print(json.dumps(res, indent=1))
    res["T2_rolling_cv"] = t2_rolling_cv(cab, order)
    print(json.dumps(res["T2_rolling_cv"], indent=1))
    from run_all import FINAL
    res["T3_quantisation_final_model"] = t3_quantise(cab, order, FINAL)
    res["T3_quantisation_paper_model"] = t3_quantise(cab, order, E.ModelSpec("paper"))
    print(json.dumps({k: v for k, v in res.items() if k.startswith("T3")}, indent=1))
    (out_dir / "runtime.json").write_text(json.dumps(res, indent=2))
