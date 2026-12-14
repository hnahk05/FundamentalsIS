"""Paired inference, descriptive tables and Vietnamese figures for the controlled run."""
import json
import platform
import subprocess
import numpy as np
import pandas as pd
import scipy
import sklearn
from scipy.stats import wilcoxon
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from x_control import OUT, FILTERS


def read(prefix, expected):
    data = pd.concat([pd.read_csv(p) for p in sorted(OUT.glob(prefix+"_*.csv"))], ignore_index=True)
    assert len(data) == expected, (prefix,len(data))
    return data


def save(frame, name):
    frame.to_csv(OUT/(name+".csv"),index=False,float_format="%.8g")


replay = read("replay",8)
assert replay.delta_auc.abs().max() < .005
save(replay, "R0")
data = pd.concat([read("metrics",200),read("raw",40)],ignore_index=True)
soil = read("soil",72)
alarms = read("alarm",1728)
keys = ["campaign","horizon","seed"]
common = data.query('protocol=="common"')
assert common.groupby(keys).samples.nunique().eq(1).all()
assert common.groupby(keys).prevalence.nunique().eq(1).all()
assert not common.duplicated(keys+["model"]).any()
check = soil.query('horizon<180 and model=="ILR"').merge(common.query('model=="A4"'),on=keys)
np.testing.assert_allclose(check.auc_x,check.auc_y)
x0 = pd.concat([data,soil]).query('model=="A1" and seed<3')
save(x0.groupby(["horizon","protocol"])[["auc","ap","samples","prevalence"]].mean().reset_index(),"X0")
save(soil.query('model!="A1"').groupby(["horizon","model"])[["auc","ap","fpr_at_recall"]].mean().reset_index(),"soil_means".upper())
base = common[common.model.isin(["A0","A1","A4"])]
cols = ["auc","ap","fpr_at_recall","op_recall","op_fpr"]
save(base.groupby(["campaign","horizon","model"])[cols].mean().reset_index(),"X3_means")
rng = np.random.default_rng(2026)
rows = []
for (c,h), g in base.groupby(keys[:2]):
    for ref in ("A1","A0"):
        for metric in ("auc","fpr_at_recall","ap"):
            t = g.pivot(index="seed",columns="model",values=metric)
            diff = (t.A4-t[ref]).to_numpy()
            assert len(diff)==10 and np.isfinite(diff).all()
            lo,hi = np.quantile(rng.choice(diff,(20000,10)).mean(1),[.025,.975])
            rows.append(dict(campaign=c,horizon=h,ref=ref,metric=metric,
                             delta=diff.mean(),sd=diff.std(ddof=1),median=np.median(diff),
                             wins=(diff*(1 if metric!="fpr_at_recall" else -1)>0).sum(),
                             low=lo,high=hi,p=wilcoxon(diff,method="exact").pvalue))
stats = pd.DataFrame(rows)
# Holm across all 24 comparisons, including secondary endpoints.
order = stats.p.sort_values().index
stats.loc[order,"holm"] = np.minimum(1,np.maximum.accumulate(stats.p.loc[order].to_numpy()*np.arange(len(order),0,-1)))
save(stats,"X3")
abl = common.query('seed<3 and model not in ["A0","A1","A5"]').copy()
abl["model"] = abl.model.replace({"A4":"B7"})
save(abl.groupby(["horizon","model"])[cols].mean().reset_index(),"X4")
policy = alarms.groupby(["model","target","policy","k","n"])[["event_recall","fa_h","early_30","duty","sample_recall"]].mean().reset_index()
save(policy,"X6")
assert (alarms.detected<=alarms.events).all() and (alarms.detected<=alarms.alarms).all()
assert (alarms.early_30<=alarms.event_recall).all()
assert alarms.groupby(keys).events.nunique().eq(1).all()
fig, axes = plt.subplots(1,3,figsize=(15,5.2))
colors = ["#116466","#c45632"]
for i,h in enumerate([60,120]):
    g = stats.query('metric=="auc" and ref=="A1" and horizon==@h')
    x = np.arange(2)+i*.17
    axes[0].errorbar(x,g.delta,yerr=[g.delta-g.low,g.high-g.delta],fmt="o",capsize=5,
                     color=colors[i],label=f"{h} giây")
    b = abl[abl.horizon==h].groupby("model").auc.mean()
    axes[1].bar(np.arange(3)+i*.35,b.B7-b.loc[["B6","B5","B3"]],.34,color=colors[i])
axes[0].set(xticks=[.085,1.085],xticklabels=["Kaskasi","South Fork"],xlim=(-.4,1.6),
            title="A4 so với A1 · 10 seed",ylabel="Chênh lệch AUC và khoảng tin cậy 95%")
axes[0].legend()
axes[1].set(xticks=np.arange(3)+.175,xticklabels=["Dụng cụ\ntrước","Địa chất\nphía trước","Đa thang"],
            title="Bỏ từng khối · 3 seed",ylabel="AUC đầy đủ trừ AUC sau khi bỏ")
for ax in axes[:2]:
    ax.axhline(0,color="grey",lw=.8)
p = policy.query('target==.8 and policy=="fixed" and model=="A4"')
for r in p.itertuples():
    axes[2].scatter(r.fa_h,100*r.event_recall,color=colors[0])
    if r.k in [1,6,15]:
        axes[2].annotate(f"{r.k}/{r.n}",(r.fa_h,100*r.event_recall),xytext=(3,-13),textcoords="offset points")
axes[2].set(title="Bộ lọc A4 · 3 seed",xlabel="Đợt cảnh báo sai mỗi giờ",ylabel="Sự kiện được báo trước (%)")
axes[2].margins(.18)
for ax in axes:
    ax.grid(axis="y",alpha=.2)
fig.suptitle("Dự báo đỉnh tải trên 5 cáp đầu mỗi chiến dịch",fontsize=16)
fig.text(.5,.025,"Nguồn: nhóm tự chạy trên digital twin. Cảnh báo ghép một–một, ngưỡng hiệu chỉnh ở recall mẫu 0,8.",ha="center")
fig.tight_layout(rect=[0,.06,1,.96])
fig.savefig(OUT/"comparison.png",dpi=170)
try:
    revision = subprocess.check_output(["git","rev-parse","HEAD"], text=True, stderr=subprocess.DEVNULL).strip()
except (FileNotFoundError, subprocess.CalledProcessError):
    revision = "archive without git"
(OUT/"run_info.json").write_text(json.dumps(dict(base=revision,
    python=platform.python_version(),platform=platform.platform(),numpy=np.__version__,pandas=pd.__version__,
    scipy=scipy.__version__,sklearn=sklearn.__version__,seeds=list(range(10)),subset=[0,1,2],first_cables=5,
    horizons=[60,120],extra_soil_horizon=180,trim=200,stride=5,common_start=599,filters=FILTERS,
    targets=[.7,.8,.9],bootstrap_seed=2026,bootstrap_draws=20000),indent=2))
bridge = read("bridge",18)
save(bridge.groupby(["campaign","horizon"])[["folds","native_old","matched","a4_old","a4","delta"]].mean().reset_index(),"X0_full")
