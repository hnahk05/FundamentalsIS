"""Replay the primary pair on all Kaskasi folds, using the group's original protocol."""
from run_all import MODELS, job, HERE
import numpy as np
import pandas as pd
import sys

if __name__ == "__main__":
    h, m = map(int, sys.argv[1:])
    np.random.seed(0)
    root = HERE.parent / "results/ext"
    new = pd.DataFrame(job("kaskasi", 0, h, [MODELS[m]]))
    old = pd.read_csv(root / "table_iv_ablation_raw.csv")
    row = new.merge(old, on=["model", "campaign", "seed", "horizon"],
                    suffixes=("", "_old"), validate="one_to_one")
    assert len(row) == 1 and row.test_rows.item() == row.test_rows_old.item()
    row["delta_auc"] = row.auc - row.auc_old
    row.to_csv(root / "x_control" / f"replay_{h}_A{m}.csv", index=False)
    print(row[["auc", "auc_old", "delta_auc"]])
