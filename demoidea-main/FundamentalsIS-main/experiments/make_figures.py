"""Figures with Vietnamese labels for the report/slides (results/ext/figures/)."""
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
EXT = ROOT / "results" / "ext"
FIG = EXT / "figures"
FIG.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(ROOT / "experiments"))

SHORT = {
    "A0": "A0 Thô (không tri thức)", "A1": "A1 Bài báo (tái hiện)", "A2": "A2 +Đa thang đo",
    "A3": "A3 +Địa chất phía trước (ILR)", "A4": "A4 +Tín hiệu báo trước (lag theo tốc độ)",
    "A5": "A5 +Trọng số gần đây", "A6": "A6 +Spline (GAM)",
}
CAMP = {"kaskasi": "Kaskasi II", "southfork": "South Fork (chuyển giao)"}
COLORS = ["#8c8c8c", "#1f77b4", "#9ecae1", "#6baed6", "#e6550d", "#fd8d3c", "#31a354"]


def tag(m):
    return m.split()[0]


def fig_auc_by_horizon(s):
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
    for ax, (camp, g) in zip(axes, s.groupby("campaign", sort=False)):
        for i, (m, gm) in enumerate(g.groupby("model", sort=False)):
            ax.errorbar(gm.horizon, gm.auc, yerr=gm.auc_sd, marker="o", capsize=3,
                        label=SHORT[tag(m)], color=COLORS[i], lw=2 if tag(m) in ("A0", "A1", "A5") else 1)
        ax.set_title(CAMP[camp])
        ax.set_xlabel("Tầm dự báo h (giây)")
        ax.grid(alpha=.3)
    axes[0].set_ylabel("ROC-AUC (trung bình ± độ lệch chuẩn, 3 seed)")
    axes[1].legend(fontsize=8, loc="lower left")
    fig.suptitle("Hình: ROC-AUC theo tầm dự báo, rolling temporal CV")
    fig.tight_layout()
    fig.savefig(FIG / "auc_theo_horizon.png", dpi=160)


def fig_bars(s, h=60, camp="kaskasi"):
    g = s[(s.horizon == h) & (s.campaign == camp)]
    labels = [SHORT[tag(m)] for m in g.model]
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.2))
    for ax, (col, title) in zip(axes, [("auc", "ROC-AUC"), ("fpr_at_recall", "Tỷ lệ báo sai @ recall 0,8"),
                                         ("deb_false_alarms_per_h", "Cảnh báo sai / giờ (k-of-n)")]):
        ax.barh(labels, g[col], xerr=g[col + "_sd"], color=COLORS[: len(g)])
        ax.set_title(title)
        ax.invert_yaxis()
        ax.grid(axis="x", alpha=.3)
        for y, v in enumerate(g[col]):
            ax.text(v, y, f" {v:.3f}" if col != "deb_false_alarms_per_h" else f" {v:.1f}", va="center", fontsize=8)
        if ax is not axes[0]:
            ax.set_yticklabels([])
    fig.suptitle(f"Hình: Ablation các mở rộng, {CAMP[camp]}, h = {h} s")
    fig.tight_layout()
    fig.savefig(FIG / f"ablation_{camp}_h{h}.png", dpi=160)


def fig_rq2():
    p = EXT / "rq2" / "seed0" / "original_pipeline_coefficients.csv"
    if not p.exists():
        return
    import rq2_verdicts as R
    coef = pd.read_csv(p).set_index("name")
    names = [("H2 DoL diff", "H2: Δ độ sâu chôn"), ("H4 load var(-100,30)", "H4: phương sai tải (−100,30)"),
             ("H3 speed direct avgdiff(-3,3)", "H3: tăng tốc trực tiếp (−3,3)"),
             ("placebo noise slow", "Đối chứng: nhiễu ngẫu nhiên")]
    fig, axes = plt.subplots(2, 2, figsize=(12, 7))
    for ax, (h, vn) in zip(axes.ravel(), names):
        col = R.HYP[h]["col"]
        r = coef.loc[[col]]
        per = r[r.train_data == "Cable-specific"]
        ov = r[r.train_data == "Overall"]
        ax.plot(range(len(per)), per.coef.to_numpy(), "o-", color="lightslategray", label="Hệ số từng cáp")
        ax.plot(range(len(ov)), ov.coef.to_numpy(), "o-", color="darkblue", label="Hệ số tích lũy")
        ax.axhline(0, color="k", lw=.8)
        ax.set_title(vn)
        ax.set_xlabel("Thứ tự cáp (theo thời gian)")
        ax.grid(alpha=.3)
    axes[0, 0].legend(fontsize=8)
    fig.suptitle("Hình: Hệ số từ code gốc của tác giả (Pipeline.loop_cables) trên twin Kaskasi, seed 0")
    fig.tight_layout()
    fig.savefig(FIG / "rq2_he_so_tung_cap.png", dpi=160)


def fig_runtime():
    p = EXT / "runtime" / "runtime.json"
    if not p.exists():
        return
    r = json.loads(p.read_text())
    t1, t2 = r["T1_streaming_features"], r["T2_rolling_cv"]
    fig, axes = plt.subplots(1, 3, figsize=(13, 3.8))
    axes[0].bar(["Tính lại O(w)", "Vòng đệm O(1)"], [t1["naive_O(w)"]["us_per_sample"],
                                                      t1["streaming_O(1)"]["us_per_sample"]], color=["#8c8c8c", "#31a354"])
    axes[0].set_title("T1: µs / mẫu trên thiết bị (Python)")
    axes[1].bar(["Tính lại O(w)", "Vòng đệm O(1)"], [t1["naive_O(w)"]["state_bytes_float32"],
                                                      t1["streaming_O(1)"]["state_bytes_float32"]], color=["#8c8c8c", "#31a354"])
    axes[1].set_title("T1: bộ nhớ trạng thái (byte, float32)")
    axes[2].bar(["Kiểu tác giả", "Cache + thinning"], [t2["naive_seconds"], t2["cached_thinned_seconds"]],
                color=["#8c8c8c", "#31a354"])
    axes[2].set_title(f"T2: thời gian rolling CV (s), ×{t2['speedup']:.1f}")
    for ax in axes:
        ax.grid(axis="y", alpha=.3)
    fig.tight_layout()
    fig.savefig(FIG / "runtime.png", dpi=160)


if __name__ == "__main__":
    s = pd.read_csv(EXT / "table_iv_ablation_summary.csv")
    fig_auc_by_horizon(s)
    for camp in s.campaign.unique():
        for h in s.horizon.unique():
            fig_bars(s, h, camp)
    fig_rq2()
    fig_runtime()
    print(sorted(p.name for p in FIG.iterdir()))
