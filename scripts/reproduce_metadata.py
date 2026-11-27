"""Recalculate published interval metadata. Run from the repository root."""
from pathlib import Path
from zipfile import ZipFile
from time import perf_counter
import hashlib
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


def main():
    start = perf_counter()
    archive = Path("supplement-v2.zip")
    out = Path("results/metadata")
    out.mkdir(parents=True, exist_ok=True)
    summary = {"sha256": hashlib.sha256(archive.read_bytes()).hexdigest()}
    with ZipFile(archive) as source:
        for campaign, filename in [
            ("kaskasi", "kaskasi_intervals.csv"),
            ("southfork", "southfork_intervals_inc.csv"),
        ]:
            with source.open("tinymlops-replication-package/supplementary/metadata/" + filename) as stream:
                frame = pd.read_csv(stream)
            frame.columns = ["cable", "start_utc", "end_utc", "reported_duration"]
            for key in ["start_utc", "end_utc"]:
                frame[key] = pd.to_datetime(frame[key], utc=True)
            seconds = (frame.end_utc - frame.start_utc).dt.total_seconds()
            assert frame.cable.is_unique and (seconds > 0).all()
            frame["hours"] = seconds / 3600
            frame["difference_minutes"] = (seconds - pd.to_timedelta(frame.reported_duration).dt.total_seconds()) / 60
            frame = frame.sort_values("start_utc")
            frame.to_csv(out / f"{campaign}.csv", index=False)
            summary[campaign] = dict(cables=len(frame), mean_hours=frame.hours.mean(),
                                     duration_disagreements=int(frame.difference_minutes.ne(0).sum()))
            if campaign == "kaskasi":
                ax = frame.plot.barh(x="cable", y="hours", figsize=(8, 12), legend=False)
                ax.invert_yaxis()
                ax.set(xlabel="Duration (hours, UTC timestamps)", ylabel="Cable")
                ax.figure.tight_layout()
                ax.figure.savefig(out / "kaskasi-duration.png")
                plt.close(ax.figure)
    summary["elapsed_seconds"] = perf_counter() - start
    (out / "summary.json").write_text(json.dumps(summary, indent=2))
    print(summary)


if __name__ == "__main__":
    main()
