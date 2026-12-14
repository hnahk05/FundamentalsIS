import unittest
import numpy as np
from x_alarm import match, filtered, FILTERS, E


class AlarmChecks(unittest.TestCase):
    def test_leads(self):
        self.assertEqual(match([60,61,120],[0,61,120],60), [60,59])
        self.assertEqual(match([100],[39,100],60), [])
        self.assertEqual(match([60,90],[40],60), [20])

    def test_order_statistic(self):
        scores = np.random.default_rng(42).normal(size=200)
        for k,n in FILTERS:
            for threshold in (-1.,0.,1.):
                np.testing.assert_array_equal(filtered(scores,k,n)>=threshold,
                                              E.debounce(scores>=threshold,k,n))


if __name__ == "__main__":
    unittest.main()
