"""End-to-end plumbing check with artificial numeric inputs only."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import pandas as pd
import numpy as np
import yaml

from evaluate_cables import evaluate


class EvaluationTest(unittest.TestCase):
    def test_only_later_cables_receive_predictions(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            cfg = yaml.safe_load(Path("config.yaml").read_text(encoding="utf8"))
            cfg["paths"].update(data=".", data_constructed=".")
            cfg["model"]["trim_observations"] = 1
            cfg["model"]["X_agg"] = [dict(varname="signal", aggregation="diff")]
            (root / "config.yaml").write_text(yaml.safe_dump(cfg))
            starts = pd.date_range("2000-01-01", periods=4, freq="D")
            intervals = pd.DataFrame({"Cable": list("ABCD"), "Start UTC": starts})
            intervals.to_csv(root / cfg["importer"]["intervals_csv"], index=False)
            for cable, start in zip("ABCD", starts):
                x = np.arange(40)
                frame = pd.DataFrame({"NAV_DATA_KP": x, "Timestamp": pd.date_range(start, periods=40, freq="s"),
                                      "signal": x % 3, "Is_Peak": (x % 4 == 0).astype(int)})
                frame.to_csv(root / f"EXPORT {cable}.csv", index=False)
            evaluate(root / "config.yaml", 2, 0.5, ["signal"], root / "out")
            output = pd.read_csv(root / "out/predictions.csv")
            self.assertEqual(set(output.cable), {"C", "D"})
            self.assertTrue(output.raw.between(0, 1).all())
