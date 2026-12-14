"""Evaluate predeclared k-of-n policies on cached scores without refitting."""
import numpy as np
import pandas as pd
from x_control import OUT, FILTERS, E
from scipy.ndimage import rank_filter
import sys


def filtered(x, k, n):
    # kth largest of n past/current scores, with missing history below every score.
    return rank_filter(x, n-k, size=n, origin=(n-1)//2, mode="constant", cval=-np.inf)


def match(events, starts, h):
    # Greedy one-to-one, earliest available alarm strictly before the event.
    j = 0
    leads = []
    for event in events:
        while j < len(starts) and starts[j] < event-h:
            j += 1
        if j < len(starts) and starts[j] < event:
            leads.append(event-starts[j])
            j += 1
    return leads


def evaluate(path):
    campaign, seed, horizon, model = path.stem.split("_")
    h = int(horizon)
    rows = []
    with np.load(path) as z:
        folds = [tuple(z[f"{key}{i}"] for key in ("cs","cy","score","is_peak_now","y"))
                 for i in range(3)]
    for k,n in FILTERS:
        data = []
        for cs,cy,s,p,y in folds:
            fs = filtered(s,k,n)
            np.testing.assert_array_equal(fs >= 0, E.debounce(s >= 0,k,n))
            fc = filtered(cs,k,n)
            data.append((cs[cy==1],fc[cy==1],fs,E._runs(p,30)[0],y))
        for target in (.7,.8,.9):
            for policy in ("fixed","refit"):
                leads = []
                alarms = events = seconds = duty = hits = positives = 0
                for raw, smooth, fs, ev, y in data:
                    pos = raw if policy == "fixed" else smooth
                    rank = int(np.ceil(target*len(pos)))
                    cut = np.partition(pos,-rank)[-rank]
                    assert np.isfinite(cut)
                    active = fs >= cut
                    starts = E._runs(active,10)[0]
                    leads.extend(match(ev, starts,h))
                    alarms += len(starts)
                    events += len(ev)
                    seconds += len(y)
                    duty += active.sum()
                    positives += y.sum()
                    hits += y[active].sum()
                rows.append(dict(campaign=campaign,seed=int(seed),horizon=h,model=model,
                                 k=k,n=n,target=target,policy=policy,events=events,alarms=alarms,
                                 detected=len(leads),event_recall=len(leads)/events,
                                 fa_h=(alarms-len(leads))*3600/seconds,duty=duty/seconds,
                                 sample_recall=hits/positives,median_lead=np.median(leads) if leads else np.nan,
                                 **{f"early_{t}":sum(v>=t for v in leads)/events for t in (15,30,60,120)}))
    return rows


if __name__ == "__main__":
    paths = sorted(OUT.glob(sys.argv[1]+"_*_A*.npz"))
    assert len(paths)==18
    pd.DataFrame([r for p in paths for r in evaluate(p)]).to_csv(OUT/f"alarm_{sys.argv[1]}.csv",index=False)
