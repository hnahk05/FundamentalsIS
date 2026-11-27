import unittest
import pandas as pd
from trencher.data.cleaner import _find_largest_monotonic_range
from trencher.model.pipeline import Pipeline
from trencher.model.peak_definer import peak_definer


class TemporalTests(unittest.TestCase):
    def test_turning_point_and_final_sample(self):
        data = pd.DataFrame({"kp": [0, 1, 0, -1, -2]})
        self.assertEqual(_find_largest_monotonic_range(data, "kp"), (1, 5))

    def test_past_window_on_decreasing_kp(self):
        p = Pipeline([dict(varname="x", aggregation="mean", window=[-5, 2])],
                     dict(varname="y", aggregation=""), {}, pd.DataFrame({"Cycle": []}))
        p.current_cable_raw = pd.DataFrame({"x": range(10), "y": 0}, index=range(9, -1, -1))
        p.aggregate_current_cable()
        self.assertEqual(list(p.current_cable_aggregated.index), list(range(5, -1, -1)))
        self.assertEqual(p.current_cable_aggregated.loc[3, "x_mean"], 2.5)
        p.current_cable_raw.iloc[7:, 0] = 1000
        p.aggregate_current_cable()
        self.assertEqual(p.current_cable_aggregated.loc[3, "x_mean"], 2.5)

    def test_single_spike(self):
        frame = pd.DataFrame({"load": [0.0] * 1600})
        frame.loc[800, "load"] = 10
        labeled, *windows = peak_definer(frame, "load")
        self.assertEqual(labeled.index[labeled.Is_Peak.eq(1)].tolist(), [800])
        self.assertTrue(all(w.loc[800] == 1 for w in windows))
