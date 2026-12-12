"""Synthetic digital twin of the CBT1100 trenching campaigns (Kaskasi II, South Fork).

WHY: the 1 Hz sensor streams used by Scaramuzza & Tamburri are proprietary (DEME).
The public Zenodo package only contains cable intervals, soil-layer catalogues and figures.
To run the *whole* pipeline end-to-end (labelling -> features -> L1 logistic regression
-> rolling temporal CV -> on-device scoring) we generate surrogate cables that:

* use the REAL cable names, start times and durations from the replication package;
* use the REAL soil-layer catalogue (L00..L04) of each campaign;
* encode, as a known ground truth, the qualitative mechanisms the paper reports
  (Table III / Sec. VII):  deeper ACG -> more peaks (confirmed), unstable recent load
  -> more peaks (confirmed), speed -> no consistent effect (operator compensation),
  soil layers -> cable-dependent (inconsistent), South Fork boulders only matter
  together with L01 (boulder x L01 interaction);
* encode the physical 15 m offset between the forward jetting tool and the ACG
  (Sec. V-B), so the precursor lag depends on trenching speed (paper's future work).

Output schema follows the authors' constructed files (``EXPORT <cable>.csv``) so the
ORIGINAL ``trencher.model.pipeline.Pipeline`` can read them unchanged.

Everything is seeded and deterministic.
"""
from __future__ import annotations

import io
import zipfile
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.signal import lfilter

ROOT = Path(__file__).resolve().parents[1]
ZIP = ROOT / "supplement-v2.zip"
PKG = "tinymlops-replication-package/supplementary/metadata/"

LAYERS = ["L00", "L01", "L02", "L03", "L04"]
COL = dict(
    kp="NAV_DATA_KP",
    time="Timestamp",
    depth="NAV_String_Out-Burial_Depth",
    load="Vehicle_Cable_Guide-I_Loadcell-Value",
    speed="Vehicle_control-Avg_Track_Speed",
    pfwd="Vehicle_Fwd_Jetting-Port_Water_Gallery_Pressure",
    paft="Vehicle_Jetting-Port_Water_Gallery_Pressure",
    pump="Vehicle_LP_Water_1_-Pump_Water_Pressure_1-Value",  # placebo: no causal role
    boulder="NAV_String_Out-Burial_Depth_boulder_percentage",
)
PCT = {k: f"NAV_String_Out-Burial_Depth_{k}_percentage" for k in LAYERS}
TOOL_OFFSET_M = 15.0  # forward tool -> ACG distance (paper Sec. V-B)


@dataclass
class Campaign:
    name: str
    intervals_file: str
    v_base: float            # m/h
    v_sd: float
    soil_logit_mu: list      # mean logits for L00..L04
    layer_resist: list       # mean resistance per layer
    layer_resist_cable_sd: float  # cable-to-cable heterogeneity (-> "inconsistent")
    boulder_level: float     # mean boulder probability
    lens_rate: float         # hard lenses per metre (precursor events)
    h0: float                # baseline hazard of a load event per second
    theta: dict = field(default_factory=dict)


KASKASI = Campaign(
    name="kaskasi", intervals_file="kaskasi_intervals.csv",
    v_base=250.0, v_sd=35.0,
    soil_logit_mu=[-0.6, 0.8, -0.8, -1.2, 0.6],
    layer_resist=[0.6, 0.3, 1.4, 0.9, 1.0], layer_resist_cable_sd=0.55,
    boulder_level=0.01, lens_rate=1 / 45.0, h0=1 / 30000.0,
    theta=dict(depth=4.5, unstable=3.5, resist=1.6, speed_sd=0.45, boulder=0.0),
)
SOUTHFORK = Campaign(
    name="southfork", intervals_file="southfork_intervals_inc.csv",
    v_base=120.0, v_sd=25.0,
    soil_logit_mu=[0.2, 0.3, 0.6, -0.5, -0.2],
    layer_resist=[0.7, 0.4, 1.6, 1.0, 1.2], layer_resist_cable_sd=0.45,
    boulder_level=0.18, lens_rate=1 / 35.0, h0=1 / 36000.0,
    theta=dict(depth=4.8, unstable=3.7, resist=1.7, speed_sd=0.45, boulder=1.0),
)
CAMPAIGNS = {"kaskasi": KASKASI, "southfork": SOUTHFORK}


def read_intervals(campaign: Campaign) -> pd.DataFrame:
    with zipfile.ZipFile(ZIP) as zf:
        raw = zf.read(PKG + campaign.intervals_file).decode("utf-8-sig")
    df = pd.read_csv(io.StringIO(raw))
    df.columns = [c.strip() for c in df.columns]
    start = next(c for c in df.columns if c.startswith("Start"))
    end = next(c for c in df.columns if c.startswith("End"))
    out = pd.DataFrame({
        "Cycle": df["Cable"],
        "Start UTC": pd.to_datetime(df[start], utc=True),
        "End UTC": pd.to_datetime(df[end], utc=True),
    })
    out["seconds"] = (out["End UTC"] - out["Start UTC"]).dt.total_seconds().astype(int)
    return out.sort_values("Start UTC").reset_index(drop=True)


def _ou(rng, n, corr, sd):
    """Stationary AR(1)/OU process with correlation length `corr` samples."""
    phi = np.exp(-1.0 / corr)
    e = rng.normal(0, sd * np.sqrt(1 - phi ** 2), n)
    e[0] = rng.normal(0, sd)
    return lfilter([1.0], [1.0, -phi], e)


def _markov_regime(rng, n, dwell_stable, dwell_unstable):
    out = np.zeros(n, dtype=np.int8)
    t, state = 0, 0
    while t < n:
        d = int(rng.exponential(dwell_unstable if state else dwell_stable)) + 1
        out[t:t + d] = state
        t += d
        state = 1 - state
    return out


def simulate_cable(campaign: Campaign, cable: str, start: pd.Timestamp, n: int,
                   cable_idx: int, rng: np.random.Generator) -> tuple[pd.DataFrame, dict]:
    th = campaign.theta
    # ---------------- spatial fields on a 1 m grid ----------------------------------
    length = int(campaign.v_base * 1.8 * n / 3600) + 400
    logits = np.stack([campaign.soil_logit_mu[k] + _ou(rng, length, 120, 1.3) for k in range(5)])
    comp = np.exp(logits - logits.max(0))
    comp /= comp.sum(0)                                     # sums to one (collinear!)
    r_cable = np.asarray(campaign.layer_resist) + rng.normal(0, campaign.layer_resist_cable_sd, 5)
    resist = r_cable @ comp                                 # soil resistance along route
    resist_z = (resist - resist.mean()) / (resist.std() + 1e-9)
    boulder_p = np.clip(campaign.boulder_level * np.exp(_ou(rng, length, 200, 0.9)), 0, 1)
    # hard lenses (point obstacles) seen first by the forward tool, then by the ACG
    lens_rate = campaign.lens_rate * np.exp(0.5 * resist_z)
    lens = rng.random(length) < lens_rate
    boulders = rng.random(length) < boulder_p * 0.05

    # ---------------- kinematics -------------------------------------------------------
    v_cable = max(60.0, rng.normal(campaign.v_base, campaign.v_sd))
    op = np.exp(_ou(rng, n, 150, 0.15))                    # operator fluctuation
    steps = np.cumsum(rng.random(n) < 1 / 1500.0)          # occasional set-point changes
    step_mult = np.exp(rng.normal(0, 0.12, steps.max() + 1))[steps]
    x = np.cumsum(np.full(n, v_cable / 3600.0))
    for _ in range(2):  # BAS plan: slower in harder soil (confounds speed effect)
        xi = np.clip(x.astype(int), 0, length - 1)
        v = v_cable * op * step_mult * np.exp(-0.22 * resist_z[xi])
        v = np.clip(v, 20, 600)
        x = np.cumsum(v / 3600.0)
    xi = np.clip(x.astype(int), 0, length - 1)
    x_acg = np.clip(x - TOOL_OFFSET_M, 0, None)
    ai = np.clip(x_acg.astype(int), 0, length - 1)

    # ---------------- depth of lowering ----------------------------------------------
    seg = np.cumsum(rng.random(n) < 1 / 420.0)
    target = rng.choice([1.2, 1.5, 1.5, 1.8, 2.1, 2.4], seg.max() + 1)[seg]
    alpha = 1 / 90.0
    depth = lfilter([alpha], [1, -(1 - alpha)], target, zi=[target[0] * (1 - alpha)])[0]
    depth = depth + _ou(rng, n, 20, 0.004)
    d_incr = np.clip(np.r_[np.zeros(60), depth[60:] - depth[:-60]], 0, None) / 0.25  # ~[0,1.5]

    # ---------------- load-consistency regime (latent) ---------------------------------
    unstable = _markov_regime(rng, n, 2000, 900)

    # ---------------- speed effect: cable-specific sign (not supported overall) -------
    th_speed = rng.normal(0.0, th["speed_sd"])
    v_z = (v - v.mean()) / (v.std() + 1e-9)

    # ---------------- hazard of a load event ---------------------------------------
    l01 = comp[1, ai]
    eta = (th["depth"] * d_incr + th["unstable"] * unstable + th["resist"] * resist_z[ai]
           + th_speed * v_z)
    hazard = campaign.h0 * np.exp(eta)
    starts = rng.random(n) < hazard
    # lens events: when the ACG reaches a lens the forward tool hit ~15 m earlier
    acg_cross = np.r_[False, ai[1:] != ai[:-1]]
    lens_hit = acg_cross & lens[ai] & (rng.random(n) < 0.8)
    boulder_hit = acg_cross & boulders[ai] & (rng.random(n) < (0.05 + 0.9 * l01) * th["boulder"])
    event_start = starts | lens_hit | boulder_hit

    # ---------------- ACG load --------------------------------------------------------
    sigma = 0.30 * (1 + 1.5 * unstable)
    noise = lfilter([1.0], [1.0, -0.97], rng.normal(0, 1, n)) * np.sqrt(1 - 0.97 ** 2) * sigma
    base = (3.0 + 0.02 * cable_idx + 0.55 * (resist[ai] - resist.mean()) + 1.2 * depth
            + 0.4 * d_incr + 0.08 * v_z)
    kernel_len = 240
    tk = np.arange(kernel_len)
    load = base + noise
    ev_idx = np.flatnonzero(event_start)
    for t0 in ev_idx:
        rise = rng.integers(8, 45)
        amp = rng.gamma(4.0, 0.55) * (1.0 + 0.5 * unstable[t0])
        shape = np.where(tk < rise, tk / rise, np.exp(-(tk - rise) / rng.uniform(15, 45)))
        end = min(n, t0 + kernel_len)
        load[t0:end] += amp * shape[: end - t0]

    # ---------------- forward/aft jetting pressure ------------------------------------
    lens_sig = np.convolve(lens.astype(float), np.ones(6), mode="same")
    p_fwd = 85 + 18 * resist_z[xi] + 22 * lens_sig[xi] + _ou(rng, n, 10, 2.5)
    aft_i = np.clip((x - 5).astype(int), 0, length - 1)
    p_aft = 70 + 12 * resist_z[aft_i] + 10 * lens_sig[aft_i] + _ou(rng, n, 10, 2.5)
    pump = 12 + _ou(rng, n, 600, 0.8)

    # ---------------- assemble in authors' schema ---------------------------------------
    direction = 1 if rng.random() < 0.5 else -1
    kp0 = rng.uniform(0.2, 1.5)
    df = pd.DataFrame({
        COL["time"]: pd.date_range(start, periods=n, freq="1s"),
        COL["kp"]: kp0 + direction * x / 1000.0,
        COL["depth"]: -depth,  # constructor convention: negative = below seabed
        COL["load"]: load,
        COL["speed"]: v,
        COL["pfwd"]: p_fwd,
        COL["paft"]: p_aft,
        COL["pump"]: pump,
        COL["boulder"]: boulder_p[xi],
        **{PCT[k]: comp[j, xi] for j, k in enumerate(LAYERS)},
        # survey-at-ACG-position columns (prior knowledge, used only by extensions)
        "pos_m": x,
        "_true_hazard": hazard,
        "_event_start": event_start.astype(np.int8),
        "_unstable": unstable,
    })
    truth = dict(cable=cable, th_speed=th_speed, r_cable=r_cable.tolist(),
                 v_cable=v_cable, events=int(event_start.sum()))
    # survey grid is exported separately so extension features can look ahead along KP
    survey = dict(comp=comp.astype(np.float32), boulder=boulder_p.astype(np.float32))
    return df, truth, survey


def generate_campaign(name: str, seed: int, out_dir: Path, write_csv: bool = True):
    """Generate all cables of a campaign. Returns (cables_df, dict cable->(df, survey))."""
    from trencher.model.peak_definer import peak_definer

    campaign = CAMPAIGNS[name]
    intervals = read_intervals(campaign)
    rng = np.random.default_rng(seed * 1000 + (0 if name == "kaskasi" else 1))
    if write_csv:
        out_dir.mkdir(parents=True, exist_ok=True)
    cables, truths = {}, []
    for i, row in intervals.iterrows():
        df, truth, survey = simulate_cable(campaign, row.Cycle, row["Start UTC"], row.seconds, i, rng)
        df, *_ = peak_definer(df, COL["load"])           # authors' labelling, unchanged
        cables[row.Cycle] = (df, survey)
        truth["peak_rate"] = float(df.Is_Peak.mean())
        truths.append(truth)
        if write_csv:
            df.drop(columns=[c for c in df.columns if c.startswith("_")]).to_csv(
                out_dir / f"EXPORT {row.Cycle}.csv", index=False)
    if write_csv:
        intervals.rename(columns={"Cycle": "Cable", "Start UTC": "Start (UTC)"}).to_csv(
            out_dir / "intervals.csv", index=False)
        pd.DataFrame(truths).to_csv(out_dir / "ground_truth.csv", index=False)
    return intervals, cables


if __name__ == "__main__":
    import time
    t = time.perf_counter()
    iv, cab = generate_campaign("kaskasi", 0, ROOT / "data_synth" / "seed0" / "kaskasi", write_csv=False)
    rates = [c[0].Is_Peak.mean() for c in cab.values()]
    print(f"{len(cab)} cables, {sum(len(c[0]) for c in cab.values())} rows, peak rate {np.mean(rates):.3%}, "
          f"{time.perf_counter() - t:.1f}s")
