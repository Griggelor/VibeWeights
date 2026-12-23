"""Private error-neighborhood specialists and reversible consolidation.

Each subject learns up to 24 local contrastive corrections from *current* known
errors. A disposable clone distills the resulting specialist while replaying
originally correct known/feedback examples with their original predictions.
Monitor labels decide acceptance; test labels are first read after both gates.
The low-margin threshold (0.10) and all training budgets are fixed beforehand.
"""
import numpy as np

from .specialist11an import _base, _gate, _measure, _softmax


def _validate(bank):
    if len(bank) != 3:
        raise ValueError('each bank must contain three subjects')
    for x, y in bank:
        if (x.ndim != 2 or x.shape[1] != 512 or len(x) == 0
                or y.shape != (len(x),) or not np.issubdtype(y.dtype, np.integer)
                or not np.all(np.isfinite(x)) or np.any(y < 0) or np.any(y >= 6)):
            raise ValueError('expected finite nonempty (n, 512) features and six-class labels')


def _unit(x):
    return x / np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-12)


def _expanded(model, specialists, c, x):
    centers, updates = specialists[c]
    logits = _base(model, c, x)
    if len(centers):
        similarity = np.clip(_unit(x) @ centers.T, -1.0, 1.0)
        logits = logits + np.exp(4.0 * (similarity - 1.0)) @ updates
    return _softmax(logits)


def _special_measure(model, bank, specialists):
    from .specialist11an import _metrics
    return [_metrics(_expanded(model, specialists, c, x), y)
            for c, (x, y) in enumerate(bank)]


def _transitions(model, clone, specialists, c, x, y):
    base = model.scores(c, x)
    ordered = np.sort(base, axis=1)
    rare = (ordered[:, -1] - ordered[:, -2] <= 0.10) & (base.argmax(1) == y)
    old = base.argmax(1) == y
    special = _expanded(model, specialists, c, x).argmax(1) == y
    dream = clone.scores(c, x).argmax(1) == y
    return dict(count=int(len(y)), old_correct=int(old.sum()),
                special_gained=int((~old & special).sum()),
                special_lost_old=int((old & ~special).sum()),
                dream_retained_new=int((~old & special & dream).sum()),
                dream_lost_old=int((old & ~dream).sum()),
                rare_old_correct=int(rare.sum()),
                rare_special_lost=int((rare & ~special).sum()),
                rare_dream_lost=int((rare & ~dream).sum()))


def diagnose(pupil, known, monitor, feedback, test, seed):
    """Return a JSON-ready diagnostic without changing the pupil or banks.

    All banks hold three (features, integer labels) pairs. The dream result is
    explicitly counterfactual if the expansion gate rejects the specialist.
    No trained model is committed, regardless of either gate.
    """
    for bank in (known, monitor, feedback):
        _validate(bank)
    original = pupil.save()
    rng = np.random.default_rng(seed)
    specialists, errors, corrections = [], [], []
    for c, (x, y) in enumerate(known):
        centers, updates = [], []
        specialists.append((np.empty((0, 512)), np.empty((0, 6))))
        initial = pupil.scores(c, x).argmax(1) != y
        errors.append(int(initial.sum()))
        for _ in range(24):
            pred = _expanded(pupil, specialists, c, x).argmax(1)
            wrong = np.flatnonzero(pred != y)
            if not len(wrong):
                break
            i = int(rng.choice(wrong))
            update = np.zeros(6)
            update[y[i]] = 0.75
            update[pred[i]] = -0.75
            centers.append(_unit(x[i:i+1])[0])
            updates.append(update)
            specialists[c] = (np.asarray(centers), np.asarray(updates))
        corrections.append(len(centers))
    before_monitor = _measure(pupil, monitor)
    special_monitor = _special_measure(pupil, monitor, specialists)
    expansion_accepted = bool(_gate(before_monitor, special_monitor))

    # Always run the attempted consolidation, even after a rejected expansion.
    clone = type(pupil).load(original)
    dream_steps = 0
    for c in range(3):
        x = np.concatenate((known[c][0], feedback[c][0]))
        y = np.concatenate((known[c][1], feedback[c][1]))
        old = pupil.scores(c, x)
        target = _expanded(pupil, specialists, c, x)
        preserve = old.argmax(1) == y
        target[preserve] = old[preserve]
        # Double the weight on preserved examples, with specialist targets on errors.
        importance = 1.0 + preserve.astype(float)
        ids = clone.active(c)
        for _ in range(48):
            h, _ = clone.forward(c, x)
            pred = clone.scores(c, x)
            grad = h.T @ ((pred - target) * importance[:, None]) / len(x)
            clone.p[ids, 513:519] -= 0.1 * grad / max(1, len(ids))
            dream_steps += 1
    dream_monitor = _measure(clone, monitor)
    dream_accepted = bool(expansion_accepted and _gate(before_monitor, dream_monitor))
    restored = type(pupil).load(original)
    rollback_exact = bool(restored.equal(pupil) and restored.save() == original and pupil.save() == original)
    if not rollback_exact:
        raise RuntimeError('rollback was not bit exact')

    # Neither the test features nor answers affect any decision above.
    _validate(test)
    return dict(initial_errors=errors, corrections=corrections,
                expansion_accepted=expansion_accepted, dream_accepted=dream_accepted,
                dream_counterfactual=not expansion_accepted, rollback_exact=rollback_exact,
                costs=dict(specialist_steps=sum(corrections), specialist_step_limit=72,
                           dream_steps=dream_steps, specialist_centers=sum(corrections),
                           specialist_stored_scalars=sum(corrections) * 518),
                monitor=dict(before=before_monitor, specialist=special_monitor, dream=dream_monitor),
                test=dict(before=_measure(pupil, test),
                          specialist=_special_measure(pupil, test, specialists),
                          dream=_measure(clone, test),
                          transitions=[_transitions(pupil, clone, specialists, c, x, y)
                                       for c, (x, y) in enumerate(test)]),
                rare_definition='baseline correct and top-two probability margin <= 0.10')
