"""PT09: isolated question selection over explicit discrete predictive models.

This module has no persistence or connection to real-world knowledge. An oracle
and transfer cases are deliberately not arguments to the selection function.
"""
from dataclasses import dataclass
from math import isclose, log2
from random import Random
from typing import Mapping


@dataclass(frozen=True)
class Hypothesis:
    name: str
    prior: float
    # Intervention -> outcome -> probability. Transfer predictions may use
    # additional keys which are never offered as candidate questions.
    predictions: Mapping[str, Mapping[str, float]]


def _distribution(dist):
    if not dist or any(not isinstance(p, (int, float)) or not 0 <= p <= 1 for p in dist.values()):
        raise ValueError("invalid distribution")
    if not isclose(sum(dist.values()), 1.0, abs_tol=1e-9):
        raise ValueError("distribution must sum to one")


def validate(hypotheses, candidates):
    if not hypotheses or not candidates or len(set(candidates)) != len(candidates):
        raise ValueError("hypotheses and distinct candidates required")
    if len({h.name for h in hypotheses}) != len(hypotheses):
        raise ValueError("duplicate hypothesis")
    _distribution({h.name: h.prior for h in hypotheses})
    for h in hypotheses:
        for q in candidates:
            if q not in h.predictions:
                raise ValueError("missing prediction")
            _distribution(h.predictions[q])


def entropy(weights):
    return -sum(p * log2(p) for p in weights if p > 0)


def information_gain(hypotheses, question):
    """Expected reduction of hypothesis entropy, before any observation."""
    validate(hypotheses, [question])
    outcomes = set().union(*(h.predictions[question] for h in hypotheses))
    prior_entropy = entropy(h.prior for h in hypotheses)
    expected = 0.0
    for outcome in outcomes:
        joint = [h.prior * h.predictions[question].get(outcome, 0) for h in hypotheses]
        probability = sum(joint)
        if probability:
            expected += probability * entropy(p / probability for p in joint)
    return max(0.0, prior_entropy - expected)


def select_question(hypotheses, candidates, strategy, rng=None):
    """Return choice, expected gain and candidate evaluations; never see truth."""
    validate(hypotheses, candidates)
    if strategy == "none":
        return None, 0.0, 0
    if strategy == "random":
        if rng is None:
            raise ValueError("random strategy needs an explicit RNG")
        return rng.choice(list(candidates)), None, 0
    if strategy == "fixed":
        # Fixed, order-sensitive baseline: first distinct predicted distribution.
        for i, q in enumerate(candidates, 1):
            if any(h.predictions[q] != hypotheses[0].predictions[q] for h in hypotheses[1:]):
                return q, None, i
        return candidates[0], None, len(candidates)
    if strategy == "information":
        scores = [information_gain(hypotheses, q) for q in candidates]
        best = max(range(len(candidates)), key=lambda i: scores[i])
        return candidates[best], scores[best], len(candidates)
    raise ValueError("unknown strategy")


def update(hypotheses, question, observation):
    """Bayesian update or explicit abstention on missing/conflicting evidence."""
    if question is None or observation is None:
        return None, "missing"
    validate(hypotheses, [question])
    weights = [h.prior * h.predictions[question].get(observation, 0.0) for h in hypotheses]
    total = sum(weights)
    if total <= 0:
        return None, "conflict"
    return tuple(w / total for w in weights), "updated"


def predict(hypotheses, posterior, question, threshold=0.95):
    """Predict only with sufficient posterior predictive support; otherwise abstain."""
    if not 0 < threshold <= 1:
        raise ValueError("invalid threshold")
    if posterior is None:
        raise ValueError("posterior required; missing or conflicting evidence must abstain")
    if len(posterior) != len(hypotheses) or not isclose(sum(posterior), 1.0, abs_tol=1e-9) or any(p < 0 for p in posterior):
        raise ValueError("invalid posterior")
    validate(hypotheses, [question])
    predictive = {}
    for h, weight in zip(hypotheses, posterior):
        for outcome, probability in h.predictions[question].items():
            predictive[outcome] = predictive.get(outcome, 0) + weight * probability
    outcome, confidence = max(sorted(predictive.items()), key=lambda pair: pair[1])
    return (outcome if confidence >= threshold else None), confidence
