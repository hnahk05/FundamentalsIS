"""Main driver: reproduction (Table IV protocol) + method-extension ablation.

Usage (from repository root):
    .venv/Scripts/python.exe experiments/run_all.py --seeds 0 1 2 --horizons 60 120 180 --jobs 6

Each (campaign, seed, horizon) job generates the twin, runs rolling temporal CV for
every model in MODELS and stores one metrics row per model. Results are written to
results/ext/table_iv_ablation.csv and summarised (mean +- sd over seeds).
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from joblib import Parallel, delayed

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "src"))
import evaluation as E  # noqa: E402
import simtwin as S  # noqa: E402

ALL = {"multiscale", "lookahead", "precursor"}
MODELS = [
    E.ModelSpec("A0 knowledge-free raw (baseline)", kind="raw", standardize=True),
    E.ModelSpec("A1 paper: knowledge-informed (reproduction)", kind="paper"),
    E.ModelSpec("A2 +E2c multi-scale DoL/load encodings", kind="ext", blocks={"multiscale"},
                standardize=True, C=0.1, interactions=False),
    E.ModelSpec("A3 +E2a/E3 look-ahead soil (ILR, distance domain)", kind="ext",
                blocks={"multiscale", "lookahead"}, standardize=True, C=0.1, interactions=False),
    E.ModelSpec("A4 +E2b speed-adaptive fwd-tool precursor", kind="ext", blocks=ALL,
                standardize=True, C=0.1, interactions=False),
    E.ModelSpec("A5 +E5 recency weighting (drift)", kind="ext", blocks=ALL, standardize=True,
                C=0.1, half_life=10, interactions=False),
    E.ModelSpec("A6 +E6 GAM-lite splines", kind="ext", blocks=ALL, standardize=True, C=0.1,
                half_life=10, spline=True, interactions=False),
]
FINAL = MODELS[5]


def job(campaign: str, seed: int, horizon: int, models=None):
    models = models or MODELS
    t0 = time.perf_counter()
    if campaign == "southfork":   # RQ3: Kaskasi history, test South Fork cables in time order
        ivk, cabk = S.generate_campaign("kaskasi", seed, Path("unused"), write_csv=False)
        iv, cab = S.generate_campaign("southfork", seed, Path("unused"), write_csv=False)
        prefix = {c: cabk[c] for c in ivk.Cycle}
    else:
        iv, cab = S.generate_campaign(campaign, seed, Path("unused"), write_csv=False)
        prefix = None
    rows = []
    for spec in models:
        tab, info = E.rolling_cv(cab, list(iv.Cycle), spec, horizon, history_prefix=prefix)
        m = E.metrics(tab, horizon)
        m.update(model=spec.name, campaign=campaign, seed=seed, horizon=horizon,
                 fit_seconds=info["fit_seconds"], n_inputs=info["n_features"],
                 n_terms=info["n_terms"], nonzero_terms=info["nonzero"],
                 footprint_bytes=info["footprint"], test_rows=len(tab))
        rows.append(m)
    print(f"done {campaign} seed={seed} h={horizon} in {time.perf_counter() - t0:.0f}s", flush=True)
    return rows


def summarise(df: pd.DataFrame) -> pd.DataFrame:
    keys = ["auc", "ap", "fpr_at_recall", "op_recall", "op_fpr", "ev_event_recall", "ev_lead_median_s",
            "ev_false_alarms_per_h", "deb_event_recall", "deb_lead_median_s", "deb_false_alarms_per_h", "deb_alarm_duty", "ev_alarm_duty",
            "footprint_bytes", "nonzero_terms", "fit_seconds"]
    g = df.groupby(["campaign", "horizon", "model"], sort=False)[keys]
    mean, sd = g.mean(), g.std()
    out = mean.copy()
    for k in keys:
        out[k + "_sd"] = sd[k]
    return out.reset_index()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--campaigns", nargs="+", default=["kaskasi", "southfork"])
    ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2])
    ap.add_argument("--horizons", type=int, nargs="+", default=[60, 120, 180])
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--out", type=Path, default=HERE.parent / "results" / "ext")
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()
    tasks = [(c, s, h) for c in a.campaigns for s in a.seeds for h in a.horizons]
    res = Parallel(n_jobs=a.jobs, verbose=0)(delayed(job)(*t) for t in tasks)
    df = pd.DataFrame([r for rr in res for r in rr])
    df.to_csv(a.out / "table_iv_ablation_raw.csv", index=False)
    summ = summarise(df)
    summ.to_csv(a.out / "table_iv_ablation_summary.csv", index=False)
    (a.out / "run_info.json").write_text(json.dumps(dict(
        seeds=a.seeds, horizons=a.horizons, campaigns=a.campaigns, wall_seconds=time.perf_counter() - t0,
        train_stride=E.TRAIN_STRIDE, trim=E.TRIM, models=[m.name for m in MODELS]), indent=2))
    pd.set_option("display.width", 250)
    print(summ[["campaign", "horizon", "model", "auc", "auc_sd", "ap", "fpr_at_recall",
                "deb_false_alarms_per_h", "deb_lead_median_s", "footprint_bytes"]].round(3).to_string(index=False))
