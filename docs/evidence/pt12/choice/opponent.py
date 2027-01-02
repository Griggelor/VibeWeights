"""Independent source-selection baseline with adaptive binary feedback.

Each source supplies two sparse approximations, one using its signed votes and
one using its centered logit magnitudes. Simple source-free candidates protect
against universally misleading sources. Feedback multiplicatively reweights
candidates; the next question maximizes weighted vote disagreement.
"""
import numpy as np
from vibeweights import growth12 as g
from vibeweights import head12 as h


def learn(teach, extra, streams, oracle, budget=8):
    teach, extra = tuple(teach), tuple(extra)
    keys = teach + extra
    g._points(keys)
    if type(budget) is not int or not 0 <= budget <= min(8, len(keys)):
        raise ValueError('bad question budget')
    data = np.asarray(streams, dtype=float)
    if data.shape != (4, len(teach)) or not np.isfinite(data).all():
        raise ValueError('need four finite host streams')
    weights, votes, contrast = g._basis(teach)
    # Merge identical heads, accumulating evidence from independent sources.
    candidates = {}

    def add(w, amount):
        key = tuple(int(v) for v in w)
        candidates[key] = candidates.get(key, 0.0) + amount

    for w in weights[:42]:
        add(w, 0.25)
    for bias in (-1, 1):
        add([0] * 21 + [bias], 0.25)
    for row in data:
        signed = np.where(row > 0, 1., -1.)
        centered = row - row.mean()
        for scores in (np.einsum('ij,j->i', votes, signed),
                       np.einsum('ij,j->i', contrast, centered)):
            # Canonical tie breaking does not depend on source ordering.
            best = int(np.argmax(np.round(scores, 10)))
            add(weights[best], 1.0)
            add([-v for v in weights[best]], 0.25)
    ordered = sorted(candidates)
    matrix = np.asarray(ordered, dtype=float)
    features = np.asarray([h._features(x, 'hidden') + [1.] for x in keys])
    predictions = np.einsum('ij,kj->ik', matrix, features) > 1e-10
    mass = np.asarray([candidates[w] for w in ordered], dtype=float)
    available = sorted(range(len(keys)), key=lambda j: keys[j])
    for _ in range(budget):
        # Soft likelihood retains a recovery path if no candidate is perfect.
        p = np.einsum('i,ij->j', mass, predictions[:, available]) / mass.sum()
        question = available.pop(int(np.argmin(np.abs(p - 0.5))))
        answer = oracle(keys[question])
        if type(answer) is not int or answer not in (0, 1):
            raise ValueError('need an independent bit')
        mass *= np.where(predictions[:, question] == bool(answer), 1., 0.1)
    w = ordered[int(np.argmax(mass))]
    size = 21 if any(w[6:-1]) else 6
    return {'kind': 'hidden' if size == 21 else 'linear',
            'weights': list(w[:size]), 'bias': w[-1]}
