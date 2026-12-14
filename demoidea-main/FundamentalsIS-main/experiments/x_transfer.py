"""X5. Method transfer vs frozen parameters, paired on South Fork cables 3–11."""
import argparse
import time
import numpy as np
from x_paper import (OUT, EDGE, SEEDS, S, calibrate, features, fit, load, measure,
                     pd, target)


def prepare(cab, tag, h):
    return [(features((df, survey), tag, h), target(df.Is_Peak.to_numpy(), h))
            for df, survey in cab.values()]


def transfer(seed, h, tag):
    k = load("kaskasi", seed)
    sf = load("southfork", seed)
    assert max(x[S.COL["time"]].max() for x, _ in k.values()) < min(
        x[S.COL["time"]].min() for x, _ in sf.values())
    source = prepare(k, tag, h)
    dest = prepare(sf, tag, h)
    kn, sn = list(k), list(sf)
    frozen, first = fit(tag, source[:-1], seed)
    cut = calibrate(frozen, source[-1])
    rows = []
    for i in range(2, len(sf)):
        x, y = dest[i]
        peak = sf[sn[i]][0].Is_Peak.to_numpy()[EDGE:-EDGE]
        def add(mode, model, threshold, train, calibration, info):
            assert sn[i] not in train and calibration not in train and calibration != sn[i]
            rows.append(dict(seed=seed, horizon=h, model=tag, mode=mode, test=sn[i],
                             calibration=calibration, train="|".join(train), **info,
                             **measure(y, model.score(x), threshold, peak, h)))

        add("D1", frozen, cut, kn[:-1], kn[-1], first)
        add("D2", frozen, calibrate(frozen, dest[i-1]), kn[:-1], sn[i-1], first)
        # D1/D2 share the same predictions and a single fit, but not the threshold.
        assert rows[-1]["auc"] == rows[-2]["auc"]
        for life in ([None, 3, 5, 10, 20] if tag == "A4" else [None]):
            model, info = fit(tag, source + dest[:i-1], 100*seed+i, life)
            add(f"D3_H{life}" if life else "D3", model, calibrate(model, dest[i-1]),
                kn + sn[:i-1], sn[i-1], info)
        local, info = fit(tag, dest[:i-1], 100*seed+i)
        add("D4", local, calibrate(local, dest[i-1]), sn[:i-1], sn[i-1], info)
    return pd.DataFrame(rows)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("seed", type=int, choices=SEEDS)
    p.add_argument("h", type=int, choices=(60, 120))
    p.add_argument("tag", choices=("A1", "A4"))
    a = p.parse_args()
    start = time.monotonic()
    OUT.mkdir(parents=True, exist_ok=True)
    transfer(a.seed, a.h, a.tag).to_csv(OUT/f"transfer_{a.seed}_{a.h}_{a.tag}.csv", index=False)
    print(a, round(time.monotonic()-start, 1), "s", flush=True)
