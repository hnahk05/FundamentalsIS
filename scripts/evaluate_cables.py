"""Offline evaluation on constructed 1 Hz cables. All protocol choices are explicit."""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, roc_curve
from sklearn.preprocessing import PolynomialFeatures

from trencher.model.pipeline import create_pipeline_from_config


def evaluate(config, horizon, recall, raw_columns, output):
    if horizon <= 0 or not 0 < recall <= 1 or not raw_columns:
        raise ValueError("Specify a positive horizon, recall in (0,1], and raw sensors")
    pipeline = create_pipeline_from_config(config)
    if pipeline.y_agg["varname"] in raw_columns:
        raise ValueError("A label cannot be a raw sensor")
    history = []
    predictions = []
    for cable in pipeline.cables:
        pipeline.read_cable(cable)
        raw = pipeline.current_cable_raw
        times = pd.to_datetime(raw["Timestamp"], utc=True)
        if not times.diff().iloc[1:].eq(pd.Timedelta(seconds=1)).all():
            raise ValueError(f"{cable}: verify contiguous 1 Hz samples before evaluation")
        if history and times.min() <= history[-1]["end"]:
            raise ValueError(f"{cable}: overlapping or out-of-order cable intervals")
        pipeline.aggregate_current_cable()
        features = pipeline.current_cable_aggregated.drop(columns=pipeline.y_agg["varname"])
        target = raw[pipeline.y_agg["varname"]].shift(-horizon)
        valid = features.index.intersection(raw[raw_columns].dropna().index, sort=False)
        valid = valid.intersection(target.dropna().index, sort=False)
        if not len(valid) or not raw.index.is_unique:
            raise ValueError(f"{cable}: missing aligned observations or non-unique KP")
        item = dict(end=times.max(), y=target.loc[valid], raw=raw.loc[valid, raw_columns],
                    informed=features.loc[valid])
        if len(history) >= 2:
            train = history[:-1]
            calibration = history[-1]
            y = pd.concat([h["y"] for h in train])
            if y.nunique() == 2 and calibration["y"].nunique() == 2:
                result = pd.DataFrame({"cable": cable, "timestamp": times.loc[valid], "actual": item["y"]})
                for mode in ["raw", "informed"]:
                    cfg = pipeline.model_config
                    poly = PolynomialFeatures(cfg["degree"], interaction_only=cfg["interaction_only"], include_bias=False)
                    X = poly.fit_transform(pd.concat([h[mode] for h in train]))
                    model = LogisticRegression(solver="liblinear", penalty="l1", C=cfg["C"]).fit(X, y)
                    scores = model.predict_proba(poly.transform(calibration[mode]))[:, 1]
                    _, tpr, thresholds = roc_curve(calibration["y"], scores, drop_intermediate=False)
                    threshold = thresholds[np.flatnonzero(tpr >= recall)[0]]
                    result[mode] = model.predict_proba(poly.transform(item[mode]))[:, 1]
                    result[mode + "_threshold"] = threshold
                predictions.append(result)
        history.append(item)
    if not predictions:
        raise ValueError("No held-out fold with two-class training and calibration data")
    table = pd.concat(predictions)
    metrics = {}
    for mode in ["raw", "informed"]:
        alarm = table[mode] >= table[mode + "_threshold"]
        metrics[mode] = dict(auc=roc_auc_score(table.actual, table[mode]),
                             recall=alarm[table.actual.eq(1)].mean(), fpr=alarm[table.actual.eq(0)].mean())
    output.mkdir(parents=True, exist_ok=False)
    table.to_csv(output / "predictions.csv")
    (output / "metrics.json").write_text(json.dumps(dict(metrics=metrics, horizon=horizon,
        calibration_recall=recall, raw_columns=raw_columns, config=Path(config).read_text()), indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True)
    parser.add_argument("--horizon", required=True, type=int)
    parser.add_argument("--recall", required=True, type=float)
    parser.add_argument("--raw-columns", required=True, nargs="+")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    evaluate(args.config, args.horizon, args.recall, args.raw_columns, args.output)
