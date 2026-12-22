"""Private threshold conjunctions, learned only from confirmed examples."""
import numpy as np
from .exceptions11aa import propose as single


def _gate(x, term):
    v = x[:, term['column']]
    return v >= term['threshold'] if term['direction'] == 1 else v < term['threshold']


def mask(rule, x):
    x = np.asarray(x, float)
    if rule is None:
        return np.zeros(len(x), bool)
    result = np.ones(len(x), bool)
    for term in rule['terms']:
        result &= _gate(x, term)
    return result


def fit(x, baseline, y, conjunction):
    """Select one or up to two threshold tests using training answers only.

    Candidate cutoffs are midpoints of observed training values. Up to 16
    evenly spread cutoffs per feature bound the computational search. The
    score is improvement over the supplied frozen baseline; ties prefer the
    smaller selected region, then a single condition.
    """
    x = np.asarray(x, float); baseline = np.asarray(baseline, int); y = np.asarray(y, int)
    if x.ndim != 2 or baseline.shape != (len(x),) or y.shape != (len(x),) or not np.isfinite(x).all() or not np.isin(y, [0, 1]).all() or not np.isin(baseline, [0, 1]).all():
        raise ValueError('invalid observations')
    if not np.any(y != baseline):
        return None
    wrong = (y != baseline).astype(int)*2 - 1
    # Keep the existing single-condition method exactly as the comparator.
    first = single(x, baseline, y)
    best_rule = None if first is None else dict(terms=[{k: first[k] for k in ('column', 'threshold', 'direction')}], train_gain=first['train_gain'])
    best_score = None
    if best_rule is not None:
        n = int(mask(best_rule, x).sum())
        best_score = (best_rule['train_gain'], -n, -1)
    if not conjunction:
        return best_rule
    terms, gates = [], []
    for col in range(x.shape[1]):
        values = np.unique(x[:, col])
        cuts = (values[:-1] + values[1:])/2
        if len(cuts) > 16:
            cuts = cuts[np.unique(np.linspace(0, len(cuts)-1, 16, dtype=int))]
        for threshold in cuts:
            for direction in (1, -1):
                term = dict(column=col, threshold=float(threshold), direction=direction)
                terms.append(term); gates.append(_gate(x, term))
    if not gates:
        return best_rule
    gates = np.asarray(gates)
    for i, t in enumerate(terms):
        # Distinct features make the two-condition claim explicit.
        valid = np.array([u['column'] != t['column'] for u in terms])
        joint = gates & gates[i]
        counts = joint.sum(axis=1)
        gains = joint @ wrong
        valid &= (counts >= 2) & (counts <= len(x)*.75) & (gains > 0)
        for j in np.flatnonzero(valid):
            score = (int(gains[j]), -int(counts[j]), -2)
            if best_score is None or score > best_score:
                best_score = score
                best_rule = dict(terms=[t, terms[j]], train_gain=int(gains[j]))
    return best_rule


def confirm(candidate, x, baseline, y, minimum=2):
    if candidate is None:
        return None
    selected = mask(candidate, x); baseline = np.asarray(baseline); y = np.asarray(y)
    gain = int(np.sum(selected & (baseline != y)) - np.sum(selected & (baseline == y)))
    return dict(candidate, confirmation_gain=gain) if gain >= minimum else None


def predict(rule, x, baseline):
    return np.asarray(baseline, int) ^ mask(rule, x).astype(int)
