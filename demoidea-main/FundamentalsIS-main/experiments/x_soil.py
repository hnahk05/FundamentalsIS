"""Isolate the soil representation without modifying the shared feature functions."""
from unittest.mock import patch
from x_control import OUT, E, S, MODELS, rolling, audit
import sys
import pandas as pd

campaign, seed = sys.argv[1], int(sys.argv[2])
iv, cab = S.generate_campaign(campaign, seed, OUT, write_csv=False)
cab = {c:cab[c] for c in iv.Cycle.iloc[:5]}
rows = []
for h in (60,120,180):
    if h == 180:
        for df, survey in cab.values():
            audit(df, survey, h)
    for name, transform in [("ILR", E.F.ilr), ("ratios",lambda c:c[:-1]),
                            ("none",lambda c:c[:0])]:
        with patch.object(E.F, "ilr", transform):
            folds = rolling(cab, MODELS[4], h, "common")
        tab = pd.concat([f[0] for f in folds],ignore_index=True)
        rows.append(dict(campaign=campaign, seed=seed, horizon=h, model=name,
                         protocol="common", samples=len(tab), **E.metrics(tab,h)))
    if h == 180:
        for protocol in ("common","native"):
            folds = rolling(cab, MODELS[1], h, protocol)
            tab = pd.concat([f[0] for f in folds],ignore_index=True)
            for mode in (["native","test"] if protocol=="native" else ["common"]):
                sub = tab if mode != "test" else tab[tab.t>=599].reset_index(drop=True)
                rows.append(dict(campaign=campaign, seed=seed, horizon=h, model="A1",
                                 protocol=mode, samples=len(sub), **E.metrics(sub,h)))
pd.DataFrame(rows).to_csv(OUT/f"soil_{campaign}_{seed}.csv",index=False)
