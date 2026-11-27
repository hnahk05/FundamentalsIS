"""Binary logistic scoring of an already constructed feature vector."""
from math import exp


def probability(features, terms, coefficients, intercept):
    """Each term lists base-feature indices, repeating an index for a power."""
    if len(terms) != len(coefficients):
        raise ValueError("Expected one coefficient per term")
    score = intercept
    for indices, weight in zip(terms, coefficients):
        product = weight
        for index in indices:
            product *= features[index]
        score += product
    if score >= 0:
        return 1 / (1 + exp(-score))
    e = exp(score)
    return e / (1 + e)
