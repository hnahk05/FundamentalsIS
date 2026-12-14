"""Validate paired predictions, summarize at the cable level and export audit data."""
import hashlib
import json
from importlib.metadata import version
import platform
import numpy as np
import pandas as pd
from x_paper import OUT, EDGE, SEEDS, HORIZONS, RULES, HERE, SPECS
from dataclasses import asdict

KEY = ["campaign", "seed", "horizon", "test"]
METRICS = ["prevalence", "auc", "ap", "fpr80", "recall", "fpr", "fa_h",
           "event_recall", "warn30", "warn60", "warn120", "warn180", "events"]


def read(prefix, n, keys):
    df = pd.concat([pd.read_csv(p) for p in sorted(OUT.glob(prefix+"_*.csv"))], ignore_index=True)
    assert len(df) == n and not df.duplicated(keys).any(), prefix
    assert set(df.seed) == set(SEEDS)
    assert (df.convergence_warnings == 0).all(), "Review convergence warnings"
    assert df[["auc","ap","fpr80","event_recall","recall","fpr"]].notna().all().all()
    assert (df.detected <= df.alarms).all() and (df.detected <= df.events).all()
    for seconds in [30, 60, 120, 180]:
        df[f"warn{seconds}"] = (df[f"early{seconds}"]/df.events).where(df.horizon >= seconds)
    for row in df.itertuples():
        assert row.test != row.calibration
        assert {row.test, row.calibration}.isdisjoint(row.train.split("|"))
    return df


def averages(df, keys, file, extra=None):
    # All tests per design are balanced. First measure per cable, then weight them equally.
    result = df.groupby(keys)[METRICS + (extra or [])].mean()
    result.insert(0, "folds", df.groupby(keys).size())
    result.to_csv(OUT/file, float_format="%.10g")


def main():
    p = read("paper", 2*3*4*19*3, KEY+["model","rule"])
    assert (p.groupby(KEY+["rule"])[["positives","samples","events"]].nunique()==1).all().all()
    assert (p.groupby(KEY+["rule"]).size()==4).all()
    assert (p.groupby(["campaign","test"]).samples.nunique()==1).all()
    assert (p.loc[p.rule=="L0","jaccard"]==1).all()
    x = p[p.horizon.isin([60,120])]
    averages(x,["rule","horizon","model"],"X1.csv",["jaccard"])
    averages(x,["campaign","rule","horizon","model"],"X1_by_campaign.csv",["jaccard"])
    averages(p[p.rule=="L0"],["horizon","model"],"X2.csv")
    averages(p[p.rule=="L0"],["campaign","horizon","model"],"X2_by_campaign.csv")
    w = p.pivot(index=KEY+["rule"],columns="model",values="auc")
    delta = pd.DataFrame({"A1_minus_A0":w.A1-w.A0,"A4_minus_A1":w.A4-w.A1,"B5_minus_A4":w.B5-w.A4})
    delta.to_csv(OUT/"paired_auc.csv")
    delta.groupby(["rule","horizon"]).mean().to_csv(OUT/"paired_means.csv")
    s = read("stress", 2*3*2*2*3*18, KEY+["model","scenario"])
    assert (s.groupby(KEY+["model"])[["positives","samples","events","cut"]].nunique()==1).all().all()
    clean = p[p.rule=="L0"][KEY+["model","auc","ap","cut"]]
    s = s.merge(clean,on=KEY+["model"],suffixes=("","_clean"),validate="many_to_one")
    assert len(s)==1296
    for m in ["auc","ap","cut"]:
        a = s[s.scenario=="clean"]
        np.testing.assert_allclose(a[m], a[m+"_clean"], atol=1e-10)
    s["delta_auc"] = s.auc-s.auc_clean
    averages(s,["model","scenario","horizon"],"X7.csv",["delta_auc"])
    averages(s,["campaign","model","scenario","horizon"],"X7_by_campaign.csv",["delta_auc"])
    t = read("transfer", 3*2*9*12, KEY[1:]+["mode","model"])
    assert (t.groupby(KEY[1:])[["positives","samples","events"]].nunique()==1).all().all()
    assert (t.groupby(KEY[1:]).size()==12).all()
    averages(t,["model","mode","horizon"],"X5.csv")
    versions = {name:version(name) for name in ["numpy","pandas","scikit-learn","scipy","matplotlib","joblib"]}
    specs = {name:{**asdict(v),"blocks":sorted(v.blocks)} for name,v in SPECS.items()}
    info = dict(python=platform.python_version(),versions=versions,edge=EDGE,seed=SEEDS,
                horizons=HORIZONS,rules=RULES,specs=specs,train_stride=5,recall_calibration=.8,
                debounce=[6,10],event_merge=30,alarm_merge=10,main_test=[6,7,8],
                transfer_test_southfork=list(range(3,12)),folds={"X1_X2":len(p),"X5":len(t),"X7":len(s)},
                convergence_warnings=int(p.convergence_warnings.sum()+s.convergence_warnings.sum()
                                         +t.convergence_warnings.sum()),
                source_sha256={f.name:hashlib.sha256(f.read_bytes()).hexdigest()
                               for f in sorted(HERE.glob("*.py"))})
    (OUT/"run_info.json").write_text(json.dumps(info, indent=2)+"\n")
    print(info["folds"])


if __name__ == "__main__":
    main()
