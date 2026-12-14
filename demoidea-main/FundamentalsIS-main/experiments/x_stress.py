"""X7. Test-time sensor faults. Fit and calibrate once per cable on clean past data."""
import argparse
import time
import numpy as np
import pandas as pd
from x_paper import OUT, SEEDS, EDGE, S, calibrate, features, fit, load, measure, target


def faults(df, train_sd, rng):
    """Common random numbers across models, settings and horizons, no look-ahead."""
    p = df[S.COL["pfwd"]]
    normal = rng.standard_normal(len(p))
    u = rng.random(len(p))
    yield "clean", df
    for magnitude in (5, 10, 20):
        yield f"noise_{magnitude}", df.assign(**{p.name: p + normal*train_sd*magnitude/100})
    for percent in (1, 5, 10):
        mask = u < percent/100
        mask[0] = False
        yield f"drop_{percent}", df.assign(**{p.name: p.mask(mask).ffill()})
    # One repeated outage at the end of each five-minute cycle.
    for length in (5, 15, 30):
        mask = np.arange(len(p)) % 300 >= 300-length
        yield f"gap_{length}", df.assign(**{p.name: p.mask(mask).ffill()})
    for delay in (5, 10, 20):
        yield f"delay_{delay}", df.assign(**{p.name: p.shift(delay, fill_value=p.iloc[0])})
    for percent in (-10, -5, 5, 10):
        speed = S.COL["speed"]
        yield f"speed_{percent}", df.assign(**{speed: df[speed]*(1+percent/100)})
    yield "stuck", df.assign(**{p.name: p.iloc[0]})


def run(campaign, seed):
    cab = load(campaign, seed, 8)
    names = list(cab)
    rows = []
    for h in (60, 120):
        for tag in ("A4", "B5"):
            pairs = [(features((df, survey), tag, h), target(df.Is_Peak.to_numpy(), h))
                     for df, survey in cab.values()]
            for i in (5, 6, 7):
                df, survey = cab[names[i]]
                sd = np.concatenate([cab[c][0][S.COL["pfwd"]].to_numpy()
                                     for c in names[:i-1]]).std()
                model, info = fit(tag, pairs[:i-1], seed*100+i)
                cut = calibrate(model, pairs[i-1])
                rng = np.random.default_rng([seed, i, int(campaign=="southfork")])
                for scenario, damaged in faults(df, sd, rng):
                    x = features((damaged, survey), tag, h)
                    y = pairs[i][1]
                    peak = df.Is_Peak.to_numpy()[EDGE:-EDGE]
                    rows.append(dict(campaign=campaign, seed=seed, model=tag, horizon=h,
                                     test=names[i], train="|".join(names[:i-1]),
                                     calibration=names[i-1], scenario=scenario,
                                     train_sd=sd, **info, **measure(y, model.score(x), cut, peak, h)))
    return pd.DataFrame(rows)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("campaign", choices=S.CAMPAIGNS)
    p.add_argument("seed", type=int, choices=SEEDS)
    args = p.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    start = time.monotonic()
    run(args.campaign, args.seed).to_csv(OUT/f"stress_{args.campaign}_{args.seed}.csv", index=False)
    print(args, round(time.monotonic()-start, 1), "s", flush=True)
