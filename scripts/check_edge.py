"""Desktop parity and latency on a deterministic test fixture."""
from pathlib import Path
from timeit import repeat
import json
import struct
import tracemalloc
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import PolynomialFeatures
from trencher.model.edge import probability


def main():
    rng = np.random.default_rng(71)
    x = rng.normal(size=(64, 4))
    poly = PolynomialFeatures(2, interaction_only=True, include_bias=False)
    model = LogisticRegression().fit(poly.fit_transform(x), x[:, 0] > x[:, 1])
    terms = [np.repeat(range(4), powers).tolist() for powers in poly.powers_]
    weights = model.coef_[0].tolist()
    intercept = float(model.intercept_[0])
    inputs = x.tolist()
    predicted = [probability(row, terms, weights, intercept) for row in inputs]
    reference = model.predict_proba(poly.transform(x))[:, 1]
    error = float(np.max(abs(reference - predicted)))
    assert error < 1e-12
    def score():
        return probability(inputs[0], terms, weights, intercept)
    times = repeat(score, number=10000, repeat=5)
    tracemalloc.start()
    score()
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    result = dict(fixture_rows=len(x), terms=len(weights), max_abs_error=error,
                  desktop_median_us=float(np.median(times) * 100),
                  temporary_traced_peak_bytes=peak,
                  float64_parameter_bytes=struct.calcsize("d") * (len(weights) + 1))
    print(result)
    Path("results/edge-desktop.json").write_text(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
