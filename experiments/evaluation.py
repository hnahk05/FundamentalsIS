"""Rolling temporal cross-validation, models and metrics (shared by all experiments)."""
from __future__ import annotations

import time
import warnings
from dataclasses import dataclass, field

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score, roc_curve
from sklearn.preprocessing import PolynomialFeatures, SplineTransformer, StandardScaler

import features as F

warnings.filterwarnings("ignore", category=UserWarning)
warnings.filterwarnings("ignore", category=FutureWarning)

TRIM = 200          # authors drop 200 observations at each cable end (Sec. VI-A)
TRAIN_STRIDE = 5    # thinning of strongly autocorrelated 1 Hz training rows (all models)


@dataclass
class ModelSpec:
    name: str
    kind: str = "paper"              # 'raw' | 'paper' | 'ext'
    blocks: set = field(default_factory=set)
    interactions: bool = True        # degree-2 interaction_only like config.yaml
    standardize: bool = False        # z-score with PAST cables only
    spline: bool = False             # GAM-lite: additive spline basis
    half_life: float | None = None   # recency weighting in cables
    C: float = 1.0
    keep_paper: bool = True          # ext models keep the authors' features too


def build_X(spec: ModelSpec, df: pd.DataFrame, survey: dict, horizon: int) -> pd.DataFrame:
    if spec.kind == "raw":
        return F.raw_features(df)
    parts = []
    if spec.kind == "paper" or spec.keep_paper:
        parts.append(F.from_spec(df, F.PAPER_SPEC))
    if spec.kind == "ext":
        parts.append(F.extension_features(df, survey, horizon, spec.blocks))
    X = pd.concat(parts, axis=1)
    return X.loc[:, ~X.columns.duplicated()]


def prepare_cable(spec: ModelSpec, df: pd.DataFrame, survey: dict, horizon: int):
    X = build_X(spec, df, survey, horizon)
    y = df["Is_Peak"].shift(-horizon)
    keep = X.notna().all(1) & y.notna()
    idx = np.flatnonzero(keep.to_numpy())
    idx = idx[(idx >= TRIM) & (idx < len(df) - TRIM)]
    return X.iloc[idx].to_numpy(np.float64), y.iloc[idx].to_numpy(np.int8), idx, list(X.columns)


class Model:
    def __init__(self, spec: ModelSpec):
        self.spec = spec

    def _transform(self, X, fit=False):
        s = self.spec
        if fit:
            self.scaler = StandardScaler().fit(X) if (s.standardize or s.spline) else None
        Z = self.scaler.transform(X) if self.scaler is not None else X
        if s.spline:
            if fit:
                self.spl = SplineTransformer(n_knots=5, degree=2, knots="quantile",
                                             extrapolation="constant", include_bias=False).fit(Z)
            B = self.spl.transform(Z)
            Z = np.hstack([Z, B])
        if s.interactions:
            if fit:
                self.poly = PolynomialFeatures(2, interaction_only=True, include_bias=False).fit(
                    Z[:, : X.shape[1]])
            inter = self.poly.transform(Z[:, : X.shape[1]])
            Z = np.hstack([inter, Z[:, X.shape[1]:]])
        return Z

    def fit(self, X, y, w=None):
        Z = self._transform(X, fit=True)
        self.clf = LogisticRegression(C=self.spec.C, l1_ratio=1.0, solver="liblinear", max_iter=300, tol=1e-2)
        self.clf.fit(Z, y, sample_weight=w)
        self.n_terms = Z.shape[1]
        return self

    def score(self, X):
        return self.clf.decision_function(self._transform(X))

    def footprint_bytes(self, n_inputs, max_window=100, dtype_bytes=4):
        """Parameters + scaler + ring-buffer state, in bytes (float32 by default)."""
        n_coef = int(np.count_nonzero(self.clf.coef_)) + 1
        params = n_coef * dtype_bytes + n_coef * 2  # value + uint16 term index
        scaler = (2 * n_inputs * dtype_bytes) if self.scaler is not None else 0
        spl = 0
        if self.spec.spline:
            spl = n_inputs * (5 + 4) * dtype_bytes
        state = max_window * dtype_bytes * 2  # load ring buffer + one other signal
        return params + scaler + spl + state


def rolling_cv(cables: dict, order: list, spec: ModelSpec, horizon: int,
               test_from: int = 2, history_prefix: dict | None = None,
               recall_target: float = 0.8):
    """Train on cables[0..k-2], calibrate threshold on cable k-1, test on cable k.

    `history_prefix` (optional) = cables of another campaign prepended as history
    (South Fork transfer, RQ3). Returns per-row prediction table and timing.
    """
    prepared = []
    names = []
    if history_prefix:
        for name, (df, survey) in history_prefix.items():
            prepared.append(prepare_cable(spec, df, survey, horizon))
            names.append(("hist", name))
    n_hist = len(prepared)
    for name in order:
        df, survey = cables[name]
        prepared.append(prepare_cable(spec, df, survey, horizon))
        names.append(("test", name))
    cols = prepared[0][3]

    rows = []
    t_fit = 0.0
    last_model = None
    for k in range(max(test_from, n_hist + 1), len(prepared)):
        if names[k][0] != "test":
            continue
        train = prepared[: k - 1]
        cal = prepared[k - 1]
        Xs = [p[0][::TRAIN_STRIDE] for p in train]
        ys = [p[1][::TRAIN_STRIDE] for p in train]
        y = np.concatenate(ys)
        if y.min() == y.max() or cal[1].min() == cal[1].max():
            continue
        w = None
        if spec.half_life:
            ages = np.concatenate([np.full(len(a), len(train) - j) for j, a in enumerate(ys)])
            w = 0.5 ** ((ages - 1) / spec.half_life)
            w = w * len(w) / w.sum()
        t0 = time.perf_counter()
        model = Model(spec).fit(np.concatenate(Xs), y, w)
        t_fit += time.perf_counter() - t0
        s_cal = model.score(cal[0])
        fpr, tpr, thr = roc_curve(cal[1], s_cal, drop_intermediate=False)
        threshold = thr[np.flatnonzero(tpr >= recall_target)[0]]
        X_te, y_te, idx, _ = prepared[k]
        df_te = cables[names[k][1]][0]
        rows.append(pd.DataFrame({
            "cable": names[k][1], "t": idx, "y": y_te, "score": model.score(X_te),
            "thr": threshold, "is_peak_now": df_te["Is_Peak"].to_numpy()[idx],
        }))
        last_model = model
    table = pd.concat(rows, ignore_index=True)
    return table, dict(fit_seconds=t_fit, n_features=len(cols), columns=cols,
                       n_terms=last_model.n_terms,
                       nonzero=int(np.count_nonzero(last_model.clf.coef_)),
                       footprint=last_model.footprint_bytes(len(cols)), model=last_model)


# ----------------------------------------------------------------------------------
# metrics
# ----------------------------------------------------------------------------------
def _runs(mask: np.ndarray, merge_gap: int):
    """Start/end indices of runs of True, merging gaps shorter than merge_gap."""
    idx = np.flatnonzero(mask)
    if not len(idx):
        return np.empty(0, int), np.empty(0, int)
    breaks = np.flatnonzero(np.diff(idx) > merge_gap)
    starts = idx[np.r_[0, breaks + 1]]
    ends = idx[np.r_[breaks, len(idx) - 1]]
    return starts, ends


def debounce(alarm: np.ndarray, k: int = 6, n: int = 10, refractory: int = 0) -> np.ndarray:
    """k-of-n persistence filter (+ optional hold) applied causally to a boolean alarm stream."""
    c = np.convolve(alarm.astype(int), np.ones(n, int), mode="full")[: len(alarm)]
    out = c >= k
    if refractory:
        out = np.convolve(out.astype(int), np.ones(refractory, int), mode="full")[: len(out)] > 0
    return out


def event_metrics(table: pd.DataFrame, horizon: int, alarm_col: str = "alarm",
                  lookback: int | None = None, fa_slack: int = 120):
    """Event-level metrics. A peak event (run of Is_Peak, gaps < 30 s merged) is warned if an
    alarm occurs in [onset - (h + 60), onset]; lead = onset - earliest such alarm (capped).
    False alarm = alarm episode with no peak within [start, start + h + fa_slack]."""
    lookback = lookback or horizon + 60
    leads, detected, n_events, fa, hours, on = [], 0, 0, 0, 0.0, 0
    for _, g in table.groupby("cable", sort=False):
        t = g["t"].to_numpy()
        alarm = g[alarm_col].to_numpy()
        peak_now = g["is_peak_now"].to_numpy().astype(bool)
        hours += len(g) / 3600.0
        on += int(alarm.sum())
        ev_s, _ = _runs(peak_now, 30)
        n_events += len(ev_s)
        alarm_t = t[alarm]
        for s in ev_s:
            onset = t[s]
            w = alarm_t[(alarm_t >= onset - lookback) & (alarm_t <= onset)]
            if len(w):
                detected += 1
                leads.append(onset - w.min())
        a_s, _ = _runs(alarm, 10)
        peak_t = t[peak_now]
        for s in a_s:
            st = t[s]
            if not np.any((peak_t >= st) & (peak_t <= st + horizon + fa_slack)):
                fa += 1
    leads = np.asarray(leads)
    return dict(event_recall=detected / max(n_events, 1),
                lead_median_s=float(np.median(leads)) if len(leads) else np.nan,
                lead_p90_s=float(np.percentile(leads, 90)) if len(leads) else np.nan,
                false_alarms_per_h=fa / max(hours, 1e-9), alarm_duty=on / max(hours * 3600, 1),
                n_events=n_events)


def metrics(table: pd.DataFrame, horizon: int, matched_recall: float = 0.8):
    y, s = table["y"].to_numpy(), table["score"].to_numpy()
    fpr, tpr, _ = roc_curve(y, s)
    fpr_at = float(np.interp(matched_recall, tpr, fpr))
    alarm = (table["score"] >= table["thr"]).to_numpy()
    t2 = table.assign(alarm=alarm)
    out = dict(auc=roc_auc_score(y, s), ap=average_precision_score(y, s),
               fpr_at_recall=fpr_at,
               op_recall=float(alarm[y == 1].mean()), op_fpr=float(alarm[y == 0].mean()),
               prevalence=float(y.mean()))
    out.update({f"ev_{k}": v for k, v in event_metrics(t2, horizon).items()})
    t3 = t2.copy()
    t3["alarm"] = np.concatenate([debounce(g["alarm"].to_numpy()) for _, g in t2.groupby("cable", sort=False)])
    out.update({f"deb_{k}": v for k, v in event_metrics(t3, horizon).items()})
    return out
