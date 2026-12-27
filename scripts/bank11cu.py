"""Cross-fitted topic selector for independent R2 blocks. See PT11CU_PLAN.md."""
import numpy as np

import meaning11cs as cs


_NAMES = ['embedding'] + [f'{mode}{i:02d}' for i in range(40) for mode in ('M', 'R')]


def _inventory(fresh):
    if not isinstance(fresh, dict) or set(fresh) != set(cs.WORDS):
        raise ValueError('expected all CS topics')
    groups = []
    for topic, training in cs.WORDS.items():
        pair = fresh[topic]
        if (not isinstance(pair, (list, tuple)) or len(pair) != 2 or
                any(not isinstance(p, (list, tuple)) or len(p) != 4 for p in pair)):
            raise ValueError('expected four fresh words per pole')
        groups.append([s.split() for s in training] + [list(p) for p in pair])
    flat = [w for topic in groups for pole in topic for w in pole]
    if (any(type(w) is not str or not w.isascii() or not w.isalpha() or not w.islower()
            for w in flat) or len(set(flat)) != 88 or len(flat) != 88):
        raise ValueError('expected 88 distinct lowercase ASCII words')
    words = sorted(flat)
    ids = {w: i for i, w in enumerate(words)}
    indices = [np.array([[[ids[w] for w in p] for p in t[j:j+2]] for t in groups])
               for j in (0, 2, 4)]
    return words, indices


def _head(fit):
    centers = cs._unit(fit.mean(axis=2))
    return centers[:, 1] - centers[:, 0]


def _credit(pred):
    # [topic, negative / positive, examples per pole]
    return (1 + pred * np.array([-1, 1])[None, :, None]) / 2


def _cv(fit):
    points = np.zeros(4)
    for j in range(4):
        head = _head(np.delete(fit, j, axis=2))
        pred = cs._predict(head, fit[:, :, j])
        points += _credit(pred[:, :, None]).sum(axis=(1, 2))
    return points


def _select(cv):
    # Candidate rows are in declared precedence, independent of iterator order.
    return cv.argmax(axis=0)


def _probe(a, indices):
    fit, known, fresh = indices
    vectors = cs._unit(a)
    train = vectors[fit]
    cv = _cv(train)
    head = _head(train)

    def predict(rows):
        return cs._predict(head, vectors[rows.reshape(4, -1)]).reshape(rows.shape)

    return cv, predict(known), predict(fresh)


def _summary(pred, baseline):
    score = _credit(pred)
    delta = score - baseline
    return dict(hits=int((score == 1).sum()), ties=int((score == .5).sum()),
                points=float(score.sum()), topic_hits=(score == 1).sum(axis=(1, 2)).tolist(),
                better=int((delta > 0).sum()), worse=int((delta < 0).sum()))


def _evaluate(all_preds, chosen, word, chars):
    baseline = _credit(all_preds[0])
    selected = all_preds[chosen, np.arange(4)]
    vote = np.sign(all_preds.sum(axis=0))
    return dict(n=int(baseline.size), embedding=_summary(all_preds[0], baseline),
                selected=_summary(selected, baseline), vote=_summary(vote, baseline),
                word=_summary(word, baseline), chars=_summary(chars, baseline),
                points=_credit(all_preds).sum(axis=(1, 2, 3)).tolist())


def run(embed, layers, fresh, *, inspect_votes=None):
    """Stream 40 blocks. Keep only the fit scores and individual predictions."""
    words, indices = _inventory(fresh)
    features = np.stack([cs._checked(embed(w), (2048,)) for w in words])
    rms = (cs._unit(features) * np.sqrt(2048)).astype(np.float32)
    candidates = [None] * len(_NAMES)
    candidates[0] = _probe(features, indices)
    for i, transform in layers:
        if type(i) is not int or not 0 <= i < 40 or candidates[1+2*i] is not None:
            raise ValueError('invalid or duplicate R2 layer')
        y = cs._checked(transform(rms.copy()), features.shape)
        candidates[1+2*i] = _probe(y, indices)
        with np.errstate(over='raise', invalid='raise'):
            candidates[2+2*i] = _probe(rms + y, indices)
        del transform, y
    if any(row is None for row in candidates):
        raise ValueError('missing R2 layer')
    cv, known, held = map(np.stack, zip(*candidates))
    chosen = _select(cv)
    if inspect_votes is not None:
        frozen = dict(embedding=held[0], selected=held[chosen, np.arange(4)],
                      vote=np.sign(held.sum(axis=0)))
        for key, votes in frozen.items():
            inspect_votes(key, {(topic, word): int(v)
                                for topic, arr in zip(cs.WORDS, votes, strict=True)
                                for group, row in zip(fresh[topic], arr, strict=True)
                                for word, v in zip(group, row, strict=True)})
    _, word_known, word_held = _probe(np.eye(len(words)), indices)
    _, char_known, char_held = _probe(cs._chars(words), indices)
    return dict(topics=list(cs.WORDS), fit=32, candidates=len(candidates),
                chosen=[_NAMES[k] for k in chosen],
                cv=dict(embedding=cv[0].tolist(), selected=cv.max(axis=0).tolist(),
                        tied_best=(cv == cv.max(axis=0)).sum(axis=0).tolist()),
                known=_evaluate(known, chosen, word_known, char_known),
                fresh=_evaluate(held, chosen, word_held, char_held))
