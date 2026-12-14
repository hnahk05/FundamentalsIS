"""Extensions of Sections VII and IX of arXiv:2606.20952v2, on the existing twin.

Preserve the group's feature and model definitions. Reserve a common interior
of each cable so all label windows and prediction horizons have full support.
"""
import argparse
from dataclasses import replace
from pathlib import Path
import time
import warnings

import numpy as np
import pandas as pd
from sklearn.exceptions import ConvergenceWarning
from sklearn.metrics import average_precision_score, roc_auc_score, roc_curve

from run_all import E, MODELS, S, HERE
from trencher.model.peak_definer import peak_definer
from x_control import threshold
from x_alarm import match

OUT = HERE.parent / "results/ext/x_paper"
SEEDS = (10, 11, 12)
HORIZONS = (15, 30, 60, 90, 120, 150, 180, 240, 300)
EDGE = 1200
# (long windows, long threshold, short threshold, centered long windows)
RULES = {
    "L0": ((600, 1200), 2.5, 3., True),
    "L1": ((600, 1200), 2., 2.5, True),
    "L2": ((600, 1200), 3., 3.5, True),
    "L3": ((300, 600), 2.5, 3., True),
    "L4": ((900, 1800), 2.5, 3., True),
    "L5": ((600, 1200), 2.5, 3., False),
}
SPECS = {f"A{i}": MODELS[i] for i in (0, 1, 4)}
SPECS["B5"] = replace(MODELS[4], blocks={"multiscale", "precursor"})


def load(campaign, seed, count=None):
    iv, cables = S.generate_campaign(campaign, seed, Path("unused"), write_csv=False)
    assert iv.Cycle.is_unique
    assert (iv["Start UTC"].values[1:] >= iv["End UTC"].values[:-1]).all()
    result = {}
    for name in iv.Cycle.tolist()[:count]:
        df, survey = cables[name]
        assert len(df) > 2 * EDGE
        assert df[S.COL["time"]].diff().iloc[1:].eq(pd.Timedelta(seconds=1)).all()
        result[name] = (df, survey)
    return result


def labels(df, rule):
    sizes, mult, short, center = RULES[rule]
    windows = [dict(size=s, center=center, multiplier=mult) for s in sizes]
    windows.append(dict(size=30, center=False, multiplier=short))
    # The package function assigns Is_Peak in-place. Only pass a temporary frame.
    col = S.COL["load"]
    y = peak_definer(df[[col]].copy(), col, windows)[0].Is_Peak.to_numpy(np.int8)
    if rule == "L0":
        np.testing.assert_array_equal(y, df.Is_Peak.to_numpy())
    return y


def features(cable, tag, h):
    df, survey = cable
    x = E.build_X(SPECS[tag], df, survey, h).iloc[EDGE:-EDGE].to_numpy(float)
    assert len(x) == len(df) - 2 * EDGE and np.isfinite(x).all()
    return x


def target(y, h):
    assert 0 < h <= max(HORIZONS)
    return y[EDGE+h:len(y)-EDGE+h]


def fit(tag, train, seed, half_life=None):
    X, y = [np.concatenate([pair[j][::E.TRAIN_STRIDE] for pair in train]) for j in (0, 1)]
    assert len(X) == len(y) and np.unique(y).size == 2
    w = None
    if half_life is not None:
        w = np.concatenate([np.full(len(x[::E.TRAIN_STRIDE]), 2**(-(len(train)-1-i)/half_life))
                            for i, (x, _) in enumerate(train)])
        w /= w.mean()
    np.random.seed(seed)
    start = time.perf_counter()
    with warnings.catch_warnings(record=True) as alerts:
        warnings.simplefilter("always", ConvergenceWarning)
        model = E.Model(SPECS[tag]).fit(X, y, w)
    info = dict(fit_seconds=time.perf_counter()-start, train_samples=len(y),
                iterations=model.clf.n_iter_.max(), convergence_warnings=sum(
                    issubclass(a.category, ConvergenceWarning) for a in alerts))
    return model, info


def measure(y, score, cut, peak, h):
    assert len(y) == len(score) == len(peak) and np.isfinite(score).all()
    active = score >= cut
    alarms = E._runs(E.debounce(active, 6, 10), 10)[0]
    events = E._runs(peak, 30)[0]
    leads = np.asarray(match(events, alarms, h))
    result = dict(samples=len(y), positives=int(y.sum()), prevalence=y.mean(),
                  events=len(events), detected=len(leads), alarms=len(alarms),
                  early30=(leads >= 30).sum(), early60=(leads >= 60).sum(),
                  early120=(leads >= 120).sum(), early180=(leads >= 180).sum(),
                  median_lead=np.median(leads) if len(leads) else np.nan,
                  fa_h=(len(alarms)-len(leads))*3600/len(y),
                  event_recall=len(leads)/len(events) if len(events) else np.nan,
                  cut=cut, auc=np.nan, ap=np.nan, fpr80=np.nan, recall=np.nan, fpr=np.nan)
    if np.unique(y).size == 2:
        fpr, tpr, _ = roc_curve(y, score)
        result.update(auc=roc_auc_score(y, score), ap=average_precision_score(y, score),
                      fpr80=np.interp(.8, tpr, fpr), recall=active[y==1].mean(),
                      fpr=active[y==0].mean())
    return result


def calibrate(model, pair):
    cx, cy = pair
    assert np.unique(cy).size == 2
    return threshold(cy, model.score(cx), .8)


def study(campaign, seed, tag):
    cab = load(campaign, seed, 8)
    names = list(cab)
    ys = {rule: [labels(df, rule) for df, _ in cab.values()] for rule in RULES}
    rows = []
    for h in HORIZONS:
        xs = [features(pair, tag, h) for pair in cab.values()]
        for rule in (RULES if h in (60, 120) else ["L0"]):
            pairs = [(x, target(y, h)) for x, y in zip(xs, ys[rule])]
            for k in (5, 6, 7):
                model, info = fit(tag, pairs[:k-1], seed*100+k)
                cut = calibrate(model, pairs[k-1])
                x, y = pairs[k]
                peak = ys[rule][k][EDGE:-EDGE]
                ref = target(ys["L0"][k], h)
                both, either = (ref & y).sum(), (ref | y).sum()
                metrics = measure(y, model.score(x), cut, peak, h)
                rows.append(dict(campaign=campaign, seed=seed, model=tag, rule=rule,
                                 horizon=h, test=names[k], calibration=names[k-1],
                                 train="|".join(names[:k-1]), jaccard=both/either if either else np.nan,
                                 **info, **metrics))
    return pd.DataFrame(rows)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("campaign", choices=S.CAMPAIGNS)
    p.add_argument("seed", type=int, choices=SEEDS)
    p.add_argument("model", choices=SPECS)
    args = p.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    t = time.monotonic()
    frame = study(args.campaign, args.seed, args.model)
    frame.to_csv(OUT / f"paper_{args.campaign}_{args.seed}_{args.model}.csv", index=False)
    print(args, len(frame), "folds", round(time.monotonic()-t, 1), "s", flush=True)
