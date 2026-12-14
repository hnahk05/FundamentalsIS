"""Measurements from the public archive only. No model or synthetic data needed."""
from pathlib import Path
from zipfile import ZipFile
import hashlib
import json
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/ext/x_paper"
BASE = "tinymlops-replication-package/"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    src = ROOT / "supplement-v2.zip"
    frames = []
    with ZipFile(src) as z:
        path = "src/trencher/model/peak_definer.py"
        original = z.read(BASE+path)
        assert original == (ROOT/path).read_bytes(), "Validate differences in the peak rule first"
        for c, f in [("kaskasi", "kaskasi_intervals.csv"),
                     ("southfork", "southfork_intervals_inc.csv")]:
            with z.open(BASE+"supplementary/metadata/"+f) as stream:
                d = pd.read_csv(stream)
            d.columns = ["cable","start","end","reported"]
            for key in ("start","end"):
                d[key] = pd.to_datetime(d[key], utc=True)
            d = d.sort_values("start").reset_index(drop=True)
            d["campaign"] = c
            d["utc_min"] = (d.end-d.start).dt.total_seconds()/60
            d["reported_min"] = pd.to_timedelta(d.reported).dt.total_seconds()/60
            assert d.cable.is_unique and (d[["utc_min","reported_min"]] > 0).all().all()
            assert not (d.start < d.end.shift()).any()
            d["delta_min"] = d.utc_min-d.reported_min
            d["fold_index"] = d.index + 1
            d["weight_utc"] = d.utc_min/d.utc_min.sum()
            d["weight_reported"] = d.reported_min/d.reported_min.sum()
            frames.append(d)
    all_data = pd.concat(frames,ignore_index=True)
    all_data.to_csv(OUT/"public_cables.csv",index=False)
    rows = []
    for c,g in all_data.groupby("campaign"):
        rows.append(dict(campaign=c, n=len(g), disagreements=g.delta_min.ne(0).sum(),
                         utc_min=g.utc_min.sum(), reported_min=g.reported_min.sum(),
                         delta_min=g.delta_min.sum(), max_abs_min=g.delta_min.abs().max(),
                         change_pct=100*(g.utc_min.sum()/g.reported_min.sum()-1),
                         weight_tv=.5*(g.weight_utc-g.weight_reported).abs().sum()))
    pd.DataFrame(rows).to_csv(OUT/"public_totals.csv",index=False)
    info = {"supplement_sha256": hashlib.sha256(src.read_bytes()).hexdigest(),
            "peak_definer_sha256": hashlib.sha256(original).hexdigest()}
    (OUT/"archive.json").write_text(json.dumps(info,indent=2)+"\n")


if __name__ == "__main__":
    main()
