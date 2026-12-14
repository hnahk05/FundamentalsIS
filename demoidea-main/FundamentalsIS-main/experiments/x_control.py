"""Matched temporal experiment. Run from project root, one process per campaign/seed."""
import sys
import time
from dataclasses import replace
from pathlib import Path
import numpy as np
import pandas as pd
from run_all import E, S, MODELS, HERE
from sklearn.metrics import roc_curve

OUT = HERE.parent / "results/ext/x_control"
BLOCKS = ("multiscale", "lookahead", "precursor")
FILTERS = [(1,1),(2,3),(3,5),(5,10),(6,10),(8,10),(10,15),(15,20)]


def audit(df, survey, h):
    full = E.build_X(MODELS[4], df, survey, h)
    for n in (601, 2001, len(df)//2):
        short = E.build_X(MODELS[4], df.iloc[:n], survey, h)
        np.testing.assert_allclose(short, full.iloc[:n], atol=1e-8, rtol=1e-7)
        altered = df.copy()
        altered.loc[altered.index[n:], "pos_m"] += 7
        altered.loc[altered.index[n:], S.COL["pfwd"]] += 30
        changed = E.build_X(MODELS[4], altered, survey, h)
        np.testing.assert_allclose(changed.iloc[:n], short, atol=1e-8, rtol=1e-7)


def threshold(y, score, recall):
    _, tpr, cut = roc_curve(y, score, drop_intermediate=False)
    return cut[np.flatnonzero(tpr >= recall)[0]]


def rolling(cables, spec, h, protocol):
    prepared = []
    for df, survey in cables.values():
        X, y, t, _ = E.prepare_cable(spec, df, survey, h)
        # First complete 600-s window. Verify all model-specific masks explicitly.
        start = 599 if protocol == "common" else t[0]
        keep = t >= start
        t = t[keep]
        np.testing.assert_array_equal(t, np.arange(start, len(df)-200))
        prepared.append((X[keep], y[keep], t))
    folds = []
    for i, name in enumerate(cables):
        if i < 2:
            continue
        X, y = [np.concatenate([a[j][::5] for a in prepared[:i-1]]) for j in (0,1)]
        cx, cy, _ = prepared[i-1]
        tx, ty, t = prepared[i]
        assert np.unique(cy).size == np.unique(y).size == 2
        np.random.seed(i)
        weights = None
        if spec.half_life:
            weights = np.concatenate([np.full(len(p[0][::5]), 2**(-(i-2-j)/spec.half_life))
                                      for j,p in enumerate(prepared[:i-1])])
            weights /= weights.mean()
        model = E.Model(spec).fit(X, y, weights)
        cs = model.score(cx)
        table = pd.DataFrame(dict(cable=name, t=t, y=ty, score=model.score(tx),
                                  thr=threshold(cy, cs, .8),
                                  is_peak_now=cables[name][0].Is_Peak.to_numpy()[t]))
        folds.append((table, cs, cy))
    return folds


def run(campaign, seed, raw=False):
    start = time.monotonic()
    iv, cab = S.generate_campaign(campaign, seed, Path("unused"), write_csv=False)
    iv = iv.iloc[:5]
    assert (iv["Start UTC"].iloc[1:].values >= iv["End UTC"].iloc[:-1].values).all()
    cab = {c:cab[c] for c in iv.Cycle}
    for df, _ in cab.values():
        assert df[S.COL["time"]].diff().iloc[1:].eq(pd.Timedelta(seconds=1)).all()
    rows = []
    for h in (60,120):
        for df, survey in cab.values():
            audit(df, survey, h)
        specs = {"A1":MODELS[1], "A4":MODELS[4]}
        if seed < 3:
            specs["A5"] = MODELS[5]
            for b in range(7):
                blocks = {v for j,v in enumerate(BLOCKS) if b & (1 << j)}
                specs[f"B{b}"] = replace(MODELS[4], blocks=blocks)
        if raw:
            specs = {"A0": MODELS[0]}
        for name, spec in specs.items():
            protocols = ["common"]
            if seed < 3 and name == "A1":
                protocols.append("native")
            for protocol in protocols:
                folds = rolling(cab, spec, h, protocol)
                tab = pd.concat([f[0] for f in folds], ignore_index=True)
                meta = dict(campaign=campaign, seed=seed, horizon=h, model=name)
                def record(data, mode):
                    rows.append(dict(**meta, protocol=mode, samples=len(data), **E.metrics(data,h)))
                record(tab, protocol)
                if protocol == "native":
                    record(tab[tab.t >= 599].reset_index(drop=True), "test")
                if seed < 3 and protocol == "common" and name in ("A1","A4","A5"):
                    arrays = {}
                    for i, (frame, cs, cy) in enumerate(folds):
                        for key in ("score","is_peak_now","y"):
                            arrays[f"{key}{i}"] = frame[key].to_numpy()
                        arrays[f"cs{i}"], arrays[f"cy{i}"] = cs, cy
                    np.savez_compressed(OUT/f"{campaign}_{seed}_{h}_{name}.npz", **arrays)
    pd.DataFrame(rows).to_csv(OUT/f"{'raw' if raw else 'metrics'}_{campaign}_{seed}.csv",index=False)
    print(campaign, seed, round(time.monotonic()-start,1), flush=True)


if __name__ == "__main__":
    run(sys.argv[1], int(sys.argv[2]), "--raw" in sys.argv)
