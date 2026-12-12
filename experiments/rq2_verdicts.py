"""RQ2: validating expert speculations (Table III).

(a) FAITHFUL: run the authors' ORIGINAL ``trencher.model.pipeline.Pipeline.loop_cables``
    on the synthetic Kaskasi cables with the Table III encodings, and apply the paper's
    sign-stability reading (per-cable vs cumulative coefficient).
(b) EXTENSION E4: cable-level random-effects meta-analysis (DerSimonian & Laird, 1986)
    of per-cable standardised coefficients, block-bootstrap standard errors (autocorrelated
    1 Hz data), Benjamini-Hochberg control and heterogeneity I^2.
Because the twin has a KNOWN ground truth we can score both verdict procedures.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats
from sklearn.linear_model import LogisticRegression

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "src"))

import features as F  # noqa: E402
import simtwin as S  # noqa: E402
from trencher.model.pipeline import Pipeline  # noqa: E402

SPEED_LAG = S.COL["speed"] + "_lagcopy"  # alias: original code cannot hold 2 windows of 1 column
NOISE = ["placebo_noise_fast", "placebo_noise_slow"]

# expected sign of the coefficient under the expert speculation, and ground truth (twin)
HYP = {
    "H2 DoL diff": dict(col=f"{S.COL['depth']}_diff", sign=-1, truth=True),  # deeper -> more negative depth
    "H4 load var(-100,30)": dict(col=f"{S.COL['load']}_var", sign=+1, truth=True),
    "H3 speed direct avgdiff(-3,3)": dict(col=f"{S.COL['speed']}_avgdiff", sign=+1, truth=False),
    "H3 speed lagged avgdiff(-60,24)": dict(col=f"{SPEED_LAG}_avgdiff", sign=+1, truth=False),
    "placebo LP pump pressure": dict(col=f"{S.COL['pump']}_mean", sign=+1, truth=False),
    "placebo noise fast": dict(col=f"{NOISE[0]}_mean", sign=+1, truth=False),
    "placebo noise slow": dict(col=f"{NOISE[1]}_mean", sign=+1, truth=False),
}
SOIL = {f"H5 soil {k}": f"{S.PCT[k]}_mean" for k in S.LAYERS}


def table3_spec():
    spec = [dict(varname=S.COL["depth"], aggregation="diff", standardize=False),
            dict(varname=S.COL["load"], aggregation="var", window=[-100, 30], standardize=False),
            dict(varname=S.COL["speed"], aggregation="avgdiff", window=[-3, 3], standardize=False),
            dict(varname=SPEED_LAG, aggregation="avgdiff", window=[-60, 24], standardize=False),
            dict(varname=S.COL["pump"], aggregation="mean", window=[-60, 60], standardize=False)]
    spec += [dict(varname=n, aggregation="mean", window=[-60, 60], standardize=False) for n in NOISE]
    spec += [dict(varname=S.PCT[k], aggregation="mean", window=[-60, 60], standardize=False) for k in S.LAYERS]
    return spec


def write_cables(campaign: str, seed: int, out: Path):
    iv, cab = S.generate_campaign(campaign, seed, out, write_csv=False)
    rng = np.random.default_rng(seed + 77)
    for name, (df, _) in cab.items():
        d = df.drop(columns=[c for c in df.columns if c.startswith("_")]).copy()
        d[SPEED_LAG] = d[S.COL["speed"]]
        d[NOISE[0]] = S._ou(rng, len(d), 30, 1.0)
        d[NOISE[1]] = S._ou(rng, len(d), 900, 1.0)
        d.to_csv(out / f"EXPORT {name}.csv", index=False)
        cab[name] = (d, cab[name][1])
    return iv, cab


def paper_reading(coef: pd.DataFrame, col: str, sign: int, share_min: float = 0.7):
    rows = coef.loc[[col]]
    per = rows[rows.train_data == "Cable-specific"]["coef"].to_numpy()
    overall = rows[rows.train_data == "Overall"]["coef"].to_numpy()
    nz = per[per != 0]
    share = float(np.mean(np.sign(nz) == sign)) if len(nz) else 0.0
    final = overall[-1] if len(overall) else 0.0
    confirmed = bool(final * sign > 0 and share >= share_min)
    return dict(final_cumulative=float(final), share_expected_sign=share, confirmed=confirmed)


def _fit_std(X, y):
    mu, sd = X.mean(0), X.std(0) + 1e-12
    clf = LogisticRegression(C=1e2, solver="lbfgs", max_iter=500).fit((X - mu) / sd, y)
    return clf.coef_.ravel()


def meta_analysis(cab: dict, cols: list[str], spec, n_boot: int, block: int, rng):
    betas, ses = [], []
    for name, (df, _) in cab.items():
        X = F.from_spec(df, spec)
        X.columns = [f"{d['varname']}_{d['aggregation']}" for d in spec]
        X = X[cols]
        y = df["Is_Peak"]
        keep = X.notna().all(1).to_numpy().copy()
        keep[:200] = keep[-200:] = False
        Xn, yn = X.to_numpy()[keep][::2], y.to_numpy()[keep][::2]
        if yn.min() == yn.max():
            continue
        b = _fit_std(Xn, yn)
        nb = len(yn) // (block // 2)
        boots = []
        for _ in range(n_boot):  # moving-block bootstrap
            starts = rng.integers(0, len(yn) - block // 2, nb)
            idx = (starts[:, None] + np.arange(block // 2)).ravel()
            if yn[idx].min() == yn[idx].max():
                continue
            boots.append(_fit_std(Xn[idx], yn[idx]))
        betas.append(b)
        ses.append(np.std(boots, axis=0, ddof=1))
    B, SE = np.array(betas), np.array(ses)
    out = {}
    for j, c in enumerate(cols):
        b, v = B[:, j], SE[:, j] ** 2 + 1e-12
        w = 1 / v
        mu_f = np.sum(w * b) / w.sum()
        Q = np.sum(w * (b - mu_f) ** 2)
        k = len(b)
        tau2 = max(0.0, (Q - (k - 1)) / (w.sum() - np.sum(w ** 2) / w.sum()))
        wr = 1 / (v + tau2)
        mu = np.sum(wr * b) / wr.sum()
        se = np.sqrt(1 / wr.sum())
        I2 = max(0.0, (Q - (k - 1)) / Q) if Q > 0 else 0.0
        out[c] = dict(mu=mu, se=se, p=2 * stats.norm.sf(abs(mu / se)), I2=I2, tau=np.sqrt(tau2),
                      share_pos=float(np.mean(b > 0)), k=k)
    # Benjamini-Hochberg
    ps = np.array([out[c]["p"] for c in cols])
    order = np.argsort(ps)
    q = np.empty_like(ps)
    q[order] = np.minimum.accumulate((ps[order] * len(ps) / np.arange(1, len(ps) + 1))[::-1])[::-1]
    for c, qq in zip(cols, q):
        out[c]["q"] = float(min(qq, 1.0))
    return out


def meta_verdict(r, sign, share_min=2 / 3):
    share = r["share_pos"] if sign > 0 else 1 - r["share_pos"]
    if r["q"] < 0.05 and np.sign(r["mu"]) == sign and share >= share_min:
        return "Confirmed"
    if r["q"] < 0.05 and np.sign(r["mu"]) == -sign and share >= share_min:
        return "Refuted"
    return "Inconsistent" if r["I2"] > 0.5 else "Not supported"


def fast_paper_coefficients(cab: dict, spec) -> pd.DataFrame:
    """Same estimator and semantics as Pipeline.loop_cables (per-cable L1-LR on all 4 folds,
    unscaled, C=1, liblinear) but only the FINAL cumulative fit, which is all the paper reading
    needs. Avoids 41 intermediate cumulative refits (hours on 1 Hz data)."""
    names = [f"{d['varname']}_{d['aggregation']}" for d in spec]
    rows, Xs, ys = [], [], []
    for cable, (df, _) in cab.items():
        d = df.iloc[200:-200]
        X = F.from_spec(d, spec)
        X.columns = names
        X["y"] = d["Is_Peak"].to_numpy()
        X = X.dropna()
        Xs.append(X[names].to_numpy())
        ys.append(X["y"].to_numpy())
        if X["y"].nunique() == 2:
            m = LogisticRegression(l1_ratio=1.0, C=1, solver="liblinear").fit(Xs[-1], ys[-1])
            rows += [dict(name=n, train_data="Cable-specific", cable=cable, coef=c)
                     for n, c in zip(names, m.coef_.ravel())]
    m = LogisticRegression(l1_ratio=1.0, C=1, solver="liblinear").fit(np.concatenate(Xs), np.concatenate(ys))
    rows += [dict(name=n, train_data="Overall", cable=cable, coef=c) for n, c in zip(names, m.coef_.ravel())]
    return pd.DataFrame(rows).set_index("name")


def run(seed: int, out_root: Path, n_boot: int, fast: bool = False):
    out = out_root / f"seed{seed}"
    data = HERE.parent / "data_synth" / (f"rq2fast_seed{seed}" if fast else f"rq2_seed{seed}")
    data.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()
    iv, cab = write_cables("kaskasi", seed, data)
    spec = table3_spec()
    # ---------- (a) original authors' code, unchanged -------------------------------
    if fast:
        coef = fast_paper_coefficients(cab, spec)
        t_orig = time.perf_counter() - t0
        out.mkdir(parents=True, exist_ok=True)
        coef.to_csv(out / "fast_paper_coefficients.csv")
    else:
        coef, t_orig = _original(iv, spec, data, out, t0)
    return _finish(seed, out, cab, spec, coef, t_orig, n_boot)


def _original(iv, spec, data, out, t0):
    pipe = Pipeline(X_agg=spec, y_agg=dict(varname="Is_Peak", aggregation="", standardize=False),
                    model_config=dict(degree=1, interaction_only=True, regularization="l1", folds=4, C=1),
                    cables=iv.rename(columns={})[["Cycle"]], kp_name=S.COL["kp"], data_path=data)
    import contextlib, io
    with contextlib.redirect_stdout(io.StringIO()):
        pipe.loop_cables(logistic=True, cablecount=len(iv))
    t_orig = time.perf_counter() - t0
    coef = pipe.coef_df
    out.mkdir(parents=True, exist_ok=True)
    coef.to_csv(out / "original_pipeline_coefficients.csv")
    return coef, t_orig


def _finish(seed, out, cab, spec, coef, t_orig, n_boot):
    # ---------- (b) E4 meta-analysis -----------------------------------------------------
    rng = np.random.default_rng(seed)
    cols = [h["col"] for h in HYP.values()] + list(SOIL.values())
    t1 = time.perf_counter()
    meta = meta_analysis(cab, cols, spec, n_boot=n_boot, block=600, rng=rng)
    t_meta = time.perf_counter() - t1
    rows = []
    for name, h in HYP.items():
        p = paper_reading(coef, h["col"], h["sign"])
        m = meta[h["col"]]
        rows.append(dict(hypothesis=name, truth=h["truth"], paper_confirmed=p["confirmed"],
                         paper_share=p["share_expected_sign"], paper_final=p["final_cumulative"],
                         meta_verdict=meta_verdict(m, h["sign"]), meta_mu=m["mu"], meta_q=m["q"],
                         meta_I2=m["I2"], meta_share_pos=m["share_pos"]))
    for name, col in SOIL.items():
        p = paper_reading(coef, col, +1)
        m = meta[col]
        rows.append(dict(hypothesis=name, truth=None, paper_confirmed=p["confirmed"],
                         paper_share=p["share_expected_sign"], paper_final=p["final_cumulative"],
                         meta_verdict=meta_verdict(m, np.sign(m["mu"]) or 1), meta_mu=m["mu"],
                         meta_q=m["q"], meta_I2=m["I2"], meta_share_pos=m["share_pos"]))
    res = pd.DataFrame(rows)
    res.to_csv(out / "verdicts.csv", index=False)
    (out / "timing.json").write_text(json.dumps(dict(original_loop_s=t_orig, meta_s=t_meta)))
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, nargs="+", default=[0])
    ap.add_argument("--n-boot", type=int, default=30)
    ap.add_argument("--out", type=Path, default=HERE.parent / "results" / "ext" / "rq2")
    ap.add_argument("--fast", action="store_true", help="final cumulative fit only (same estimator)")
    a = ap.parse_args()
    for s in a.seeds:
        r = run(s, a.out, a.n_boot, a.fast)
        print(f"seed {s}\n", r.to_string(index=False))
