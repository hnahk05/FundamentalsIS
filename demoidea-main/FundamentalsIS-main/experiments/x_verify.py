"""Regression checks for data provenance, pairing and post-training perturbations."""
import unittest
import numpy as np
import pandas as pd
from x_paper import EDGE, HORIZONS, RULES, S, labels, load, target, features
from x_stress import faults


class ProtocolChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.df, cls.survey = next(iter(load("kaskasi", 10, 1).values()))

    def test_support_and_alignment(self):
        for h in HORIZONS:
            for _, (widths, _, _, center) in RULES.items():
                left = max(widths)//2 if center else max(widths)-1
                right = max(widths)//2-1 if center else 0
                self.assertGreaterEqual(EDGE+h, left)
                self.assertLess(len(self.df)-EDGE-1+h+right, len(self.df))
            ramp = np.arange(len(self.df))
            np.testing.assert_array_equal(target(ramp,h),ramp[EDGE:-EDGE]+h)

    def test_clean_labels_stay_intact(self):
        before = self.df.Is_Peak.copy()
        for rule in RULES:
            y = labels(self.df, rule)
            self.assertTrue(set(np.unique(y)) <= {0,1})
        pd.testing.assert_series_equal(before, self.df.Is_Peak)

    def test_faults_do_not_modify_targets_or_the_original_features(self):
        baseline = features((self.df,self.survey), "A1", 60)
        for _, modified in faults(self.df, 1, np.random.default_rng(0)):
            pd.testing.assert_series_equal(modified.Is_Peak, self.df.Is_Peak)
            np.testing.assert_array_equal(features((modified,self.survey), "A1", 60), baseline)

    def test_no_future_in_features(self):
        original = self.df
        changed = original.copy()
        cutoff = len(original)//2
        for channel in ("pfwd", "speed", "depth", "load"):
            changed.loc[changed.index[cutoff:], S.COL[channel]] += 100
        changed.loc[changed.index[cutoff:], "pos_m"] += 9
        for tag in ("A0", "A1", "A4", "B5"):
            for h in (15, 120, 300):
                before, after = [features((d,self.survey),tag,h)[:cutoff-EDGE] for d in (original,changed)]
                np.testing.assert_allclose(before, after, atol=1e-8, rtol=1e-7)


if __name__ == "__main__":
    unittest.main()
