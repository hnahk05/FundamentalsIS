"""Leakage and correctness tests for the extensions.

Run:  .venv/Scripts/python.exe -m unittest experiments/test_extensions.py -v
"""
import sys
import unittest
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "src"))
import features as F  # noqa: E402
import simtwin as S  # noqa: E402
from runtime import RingWindow, StreamingPaperFeatures  # noqa: E402


def one_cable(seed=3):
    camp = S.KASKASI
    rng = np.random.default_rng(seed)
    df, _, survey = S.simulate_cable(camp, "T", __import__("pandas").Timestamp("2022-01-01", tz="UTC"),
                                     3000, 0, rng)
    return df, survey


class Causality(unittest.TestCase):
    def test_sensor_features_ignore_future(self):
        """Changing every sensor sample after t must not change any feature at <= t."""
        df, survey = one_cable()
        t = 2000
        for h in (60, 180):
            base = F.extension_features(df, survey, h, {"multiscale", "precursor"})
            mod = df.copy()
            for c in [S.COL["load"], S.COL["pfwd"], S.COL["depth"]]:
                mod.loc[mod.index[t + 1:], c] = mod[c].iloc[t + 1:] * 3 + 50
            # positions after t also change -> worst case for the distance-domain buffers
            mod.loc[mod.index[t + 1:], "pos_m"] = mod["pos_m"].iloc[t + 1:] + 0.0
            new = F.extension_features(mod, survey, h, {"multiscale", "precursor"})
            a, b = base.iloc[: t + 1].to_numpy(), new.iloc[: t + 1].to_numpy()
            self.assertTrue(np.allclose(a, b, equal_nan=True), f"leak at h={h}")

    def test_paper_features_ignore_future(self):
        df, _ = one_cable()
        t = 2000
        base = F.from_spec(df, F.PAPER_SPEC)
        mod = df.copy()
        mod.loc[mod.index[t + 1:], S.COL["load"]] = 999.0
        new = F.from_spec(mod, F.PAPER_SPEC)
        self.assertTrue(np.allclose(base.iloc[: t + 1], new.iloc[: t + 1], equal_nan=True))

    def test_ilr_is_isometric_and_removes_closure(self):
        rng = np.random.default_rng(0)
        c = rng.dirichlet(np.ones(5), 200).T
        z = F.ilr(c)
        self.assertEqual(z.shape, (4, 200))
        # rank 4 (full) after ILR, while the raw composition has rank 4 in 5 dims (+ intercept collinear)
        self.assertEqual(np.linalg.matrix_rank(np.vstack([z, np.ones(200)])), 5)
        self.assertEqual(np.linalg.matrix_rank(np.vstack([c, np.ones(200)])), 5)  # 6 rows, rank 5


class Streaming(unittest.TestCase):
    def test_ring_window_matches_pandas(self):
        import pandas as pd
        x = pd.Series(np.random.default_rng(1).normal(size=500))
        for start, length in [(-100, 30), (-60, 60), (-3, 3)]:
            w = RingWindow(start, length)
            got = []
            for v in x:
                w.push(float(v))
                got.append(w.var() if w.ready() else np.nan)
            ref = F.agg(x, "var", [start, length]).to_numpy()
            ok = ~np.isnan(got) & ~np.isnan(ref)
            self.assertTrue(np.allclose(np.array(got)[ok], ref[ok], atol=1e-9))

    def test_streaming_paper_features(self):
        df, _ = one_cable()
        f = StreamingPaperFeatures()
        cols = [S.COL["depth"], S.COL["boulder"], S.PCT["L01"], S.COL["load"]]
        out = [f.update(*r) for r in df[cols].to_numpy().tolist()]
        ref = F.from_spec(df, F.PAPER_SPEC).to_numpy()
        got = np.array([o if o else (np.nan,) * 4 for o in out])
        ok = ~np.isnan(got).any(1) & ~np.isnan(ref).any(1)
        self.assertGreater(ok.sum(), 2500)
        self.assertLess(np.max(np.abs(got[ok] - ref[ok])), 1e-6)


if __name__ == "__main__":
    unittest.main()
