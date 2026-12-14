"""RQ2 sensitivity: per-cable signs from four Table III encodings at t, not t+h."""
import numpy as np
import pandas as pd
from x_paper import OUT, SEEDS, EDGE, RULES, labels, load
from rq2_verdicts import table3_spec, _fit_std, SPEED_LAG, F, S


def main():
    rows = []
    spec = table3_spec()[:4]
    for seed in SEEDS:
        cab = load("kaskasi", seed)
        for name, (df, _) in cab.items():
            x = F.from_spec(df.assign(**{SPEED_LAG: df[S.COL["speed"]]}), spec)
            x = x.iloc[EDGE:-EDGE].to_numpy()
            assert x.shape[1] == 4 and np.isfinite(x).all()
            for rule in RULES:
                y = labels(df, rule)[EDGE:-EDGE]
                usable = np.unique(y).size == 2
                b = _fit_std(x, y) if usable else np.full(4, np.nan)
                rows.append(dict(seed=seed, test=name, rule=rule, samples=len(y),
                                 positives=y.sum(), usable=usable, depth=b[0], variance=b[1],
                                 speed=b[2], lagged_speed=b[3]))
    data = pd.DataFrame(rows)
    data.to_csv(OUT/"signs_by_cable.csv", index=False)
    valid = data[data.usable].copy()
    valid["depth_negative"] = valid.depth < 0
    valid["variance_positive"] = valid.variance > 0
    stats = valid.groupby("rule").agg(usable=("usable","size"), depth_negative=("depth_negative","sum"),
                                      variance_positive=("variance_positive","sum"),
                                      depth_median=("depth","median"), variance_median=("variance","median"))
    print(stats)
    stats.to_csv(OUT/"X1_signs.csv")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    main()
