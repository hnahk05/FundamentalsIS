"""Bridge to the archived full rolling run by aligning A1 to A4's valid rows."""
from unittest.mock import patch
from x_control import OUT, E, MODELS, S
import pandas as pd
import numpy as np
import sys

seed, h = map(int, sys.argv[1:])
old = pd.read_csv(OUT.parent/"table_iv_ablation_raw.csv")
old = old[(old.seed==seed)&(old.horizon==h)]
orig = E.prepare_cable


def matched(spec, df, survey, horizon):
    X,y,t,cols = orig(spec,df,survey,horizon)
    valid = t>=599
    expected = orig(MODELS[4],df,survey,horizon)
    np.testing.assert_array_equal(t[valid],expected[2])
    np.testing.assert_array_equal(y[valid],expected[1])
    return X[valid],y[valid],t[valid],cols


rows = []
hist = None
for campaign in ("kaskasi","southfork"):
    iv,cab = S.generate_campaign(campaign,seed,OUT,write_csv=False)
    np.random.seed(seed)
    with patch.object(E,"prepare_cable",matched):
        tab,_ = E.rolling_cv(cab,list(iv.Cycle),MODELS[1],h,history_prefix=hist)
    np.random.seed(seed)
    full,_ = E.rolling_cv(cab,list(iv.Cycle),MODELS[4],h,history_prefix=hist)
    pd.testing.assert_frame_equal(tab[["cable","t","y"]],full[["cable","t","y"]])
    a4 = E.metrics(full,h)
    hist = {c:cab[c] for c in iv.Cycle}
    ref = old[old.campaign==campaign].set_index(old[old.campaign==campaign].model.str[:2])
    assert len(tab)==ref.loc["A4","test_rows"]
    np.testing.assert_allclose(tab.y.mean(),ref.loc["A4","prevalence"])
    m = E.metrics(tab,h)
    rows.append(dict(campaign=campaign,seed=seed,horizon=h,folds=tab.cable.nunique(),
                     samples=len(tab),native_old=ref.loc["A1","auc"],matched=m["auc"],
                     a4_old=ref.loc["A4","auc"],a4=a4["auc"],delta=a4["auc"]-m["auc"]))
pd.DataFrame(rows).to_csv(OUT/f"bridge_{seed}_{h}.csv",index=False)
