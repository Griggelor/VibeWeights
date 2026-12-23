"""Bounded private residual experiment and reversible consolidation diagnostic.

The specialist uses 32 full-batch gradient steps per domain on confirmed known
examples, weighting existing errors fourfold. Dreaming uses 24 full-batch
steps per domain, distilling the accepted specialist on known and feedback
examples into the existing output rows. Monitor labels alone govern both gates;
test labels are read only after both decisions. No model is committed.
"""
import numpy as np


def _softmax(z):
    z = z - z.max(axis=1, keepdims=True)
    q = np.exp(z)
    return q / q.sum(axis=1, keepdims=True)


def _base(model, c, x):
    return np.log(np.maximum(model.scores(c, x), 1e-12))


def _expanded(model, weights, c, x):
    return _softmax(_base(model, c, x) + np.column_stack((x, np.ones(len(x)))) @ weights[c])


def _metrics(prob, y):
    pred = prob.argmax(axis=1)
    return {"correct": int(np.sum(pred == y)), "count": int(len(y)),
            "loss": float(-np.log(np.maximum(prob[np.arange(len(y)), y], 1e-12)).mean())}


def _measure(model, data, weights=None):
    return [_metrics(model.scores(c, x) if weights is None else _expanded(model, weights, c, x), y)
            for c, (x, y) in enumerate(data)]


def _gate(before, after):
    # Preserve aggregate and each domain's correct count, with a strict overall gain.
    return (all(a['correct'] >= b['correct'] for b, a in zip(before, after))
            and sum(a['correct'] for a in after) > sum(b['correct'] for b in before))


def diagnose(pupil, known, monitor, feedback, test, seed):
    """Return JSON-ready diagnostic; input pupil is never modified.

    ``seed`` is reserved for reproducible extensions; this full-batch procedure
    uses no randomness. All four banks must contain three nonempty (x, y) pairs.
    """
    del seed
    for bank in (known, monitor, feedback):
        if len(bank) != 3:
            raise ValueError('each bank must contain three domains')
        for x, y in bank:
            if x.ndim != 2 or x.shape[1] != 512 or len(x) == 0 or y.shape != (len(x),):
                raise ValueError('expected nonempty (n, 512) features and (n,) labels')
            if not np.all(np.isfinite(x)) or np.any(y < 0) or np.any(y >= 6) or not np.issubdtype(y.dtype, np.integer):
                raise ValueError('invalid features or labels')
    original = pupil.save()
    weights = []
    mistakes = []
    for c, (x, y) in enumerate(known):
        features = np.column_stack((x, np.ones(len(x))))
        base = _base(pupil, c, x)
        miss = base.argmax(axis=1) != y
        mistakes.append(int(miss.sum()))
        w = np.zeros((513, 6))
        # Bounded deterministic steps; normalization bounds the feature scale.
        scale = max(1.0, float(np.max(np.sum(features * features, axis=1))))
        importance = 1.0 + 3.0 * miss
        for _ in range(32):
            delta = (_softmax(base + features @ w) - np.eye(6)[y]) * importance[:, None]
            w -= (0.5 / scale) * (features.T @ delta / len(x))
        weights.append(w)
    before_monitor = _measure(pupil, monitor)
    expanded_monitor = _measure(pupil, monitor, weights)
    expand_accept = _gate(before_monitor, expanded_monitor)

    # The clone is disposable, including its optimizer state. Dream is attempted
    # only if the monitor admits the private expansion.
    clone = type(pupil).load(original)
    dream_steps = 0
    if expand_accept:
        for c in range(3):
            x = np.concatenate((known[c][0], feedback[c][0]))
            target = _expanded(pupil, weights, c, x)
            ids = clone.active(c)
            for _ in range(24):
                h, _ = clone.forward(c, x)
                pred = clone.scores(c, x)
                grad = h.T @ (pred - target) / len(x)
                # Work only in output weights, leaving hidden representations intact.
                clone.p[ids, 513:519] -= 0.1 * grad / max(1, len(ids))
                dream_steps += 1
    dream_monitor = _measure(clone, monitor)
    dream_accept = bool(expand_accept and _gate(before_monitor, dream_monitor))
    # Verify a full rollback, not just prediction equivalence.
    restored = type(pupil).load(original)
    rollback_exact = bool(restored.equal(pupil) and restored.save() == original and pupil.save() == original)
    if not rollback_exact:
        raise RuntimeError('rollback was not bit exact')

    # Held-out answers are first accessed after decisions are fixed.
    before_test = _measure(pupil, test)
    expanded_test = _measure(pupil, test, weights)
    dream_test = _measure(clone, test)
    transitions = []
    for c, (x, y) in enumerate(test):
        old = pupil.scores(c, x).argmax(1) == y
        new = _expanded(pupil, weights, c, x).argmax(1) == y
        dream = clone.scores(c, x).argmax(1) == y
        transitions.append(dict(prior_correct=int(old.sum()), new_wins=int((~old & new).sum()),
                                expanded_lost_prior=int((old & ~new).sum()),
                                dream_lost_prior=int((old & ~dream).sum()),
                                dream_retained_new=int((~old & new & dream).sum())))
    return dict(mistakes=mistakes, costs=dict(specialist_steps=96, dream_steps=dream_steps,
                specialist_parameters=3*513*6), expansion_accepted=bool(expand_accept),
                dream_accepted=dream_accept, rollback_exact=rollback_exact,
                monitor=dict(before=before_monitor, expanded=expanded_monitor, dream=dream_monitor),
                test=dict(before=before_test, expanded=expanded_test, dream=dream_test,
                          transitions=transitions))
