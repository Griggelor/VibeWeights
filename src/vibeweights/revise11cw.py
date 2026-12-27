"""Minimum-L2 lexical corrections. Recompute from the original to revoke reviews."""
from numbers import Integral

import numpy as np

from .lexical11ct import LexicalHeads, _word, encode_words


def _groups(model, anchors, reviews):
    if (not isinstance(model, LexicalHeads) or not isinstance(anchors, dict)
            or not isinstance(reviews, dict) or len(anchors) + len(reviews) > 512
            or not anchors.keys().isdisjoint(reviews)):
        raise ValueError('invalid revision inputs, overlap or budget')
    groups = {}
    for items in (anchors, reviews):
        for key, label in items.items():
            if (type(key) is not tuple or len(key) != 2 or type(key[0]) is not str
                    or key[0] not in model.names or not isinstance(label, Integral)
                    or isinstance(label, bool) or label not in (-1, 1)):
                raise ValueError('expected (known topic, word) and an integer polarity')
            topic, word = key
            rows = groups.setdefault(topic, [])
            if len(rows) >= 128:
                raise ValueError('per-topic revision budget exceeded')
            rows.append((_word(word), int(label), key in anchors))
    return groups


def _correct(model, topic, rows, table):
    column = model.names.index(topic)
    ids = [encode_words(model.ranks, word) for word, _, _ in rows]
    labels = np.array([label for _, label, _ in rows])
    fixed = np.array([anchor for _, _, anchor in rows])
    old = model.table[:, column]
    scores = np.array([old[tokens].mean(dtype=np.float64) for tokens in ids])
    correct = np.array([model.predict(topic, word) == label for word, label, _ in rows])
    if not correct[fixed].all():
        raise ValueError('anchor is not correct before revision')
    if not fixed.all() and set(labels[fixed]) != {-1, 1}:
        raise ValueError('each reviewed topic needs anchors of both polarities')
    if correct.all():
        return scores

    targets = np.where(correct, scores, labels * np.median(np.abs(scores[fixed])))
    unique = sorted({token for tokens in ids for token in tokens})
    if len(rows) * len(unique) > 131072:
        raise ValueError('revision matrix budget exceeded')
    # One variable per token, including shared tokens in protected words.
    # Repeated occurrences contribute repeatedly to the same mean.
    index = {token: j for j, token in enumerate(unique)}
    matrix = np.zeros((len(rows), len(unique)))
    for row, tokens in zip(matrix, ids):
        for token in tokens:
            row[index[token]] += 1
        row /= len(tokens)
    rhs = targets - scores
    try:
        delta = np.linalg.lstsq(matrix, rhs, rcond=None)[0]
    except np.linalg.LinAlgError as exc:
        raise ValueError('lexical constraints did not converge') from exc
    # Inconsistent constraints also yield a least-squares compromise. Reject it.
    if not np.allclose(matrix @ delta, rhs, rtol=1e-10,
                       atol=1e-12 * np.max(np.abs(rhs))):
        raise ValueError('incompatible lexical constraints')
    revised = old[unique].astype(float) + delta
    if not np.isfinite(revised).all() or np.any(np.abs(revised) > np.finfo('f').max):
        raise ValueError('revision exceeds FP32 range')
    table[unique, column] = revised
    return targets


def revise(model, anchors, reviews):
    """Return a detached lexical model or reject the whole revision.

    anchors and reviews map distinct (topic, word) pairs to -1 or +1.
    The input is never updated. Only listed words have score guarantees.
    """
    groups = _groups(model, anchors, reviews)
    table = model.table.copy()
    checks = []
    for topic in sorted(groups):
        rows = sorted(groups[topic])
        targets = _correct(model, topic, rows, table)
        checks.extend((topic, word, label, target)
                      for (word, label, _), target in zip(rows, targets, strict=True))
    result = LexicalHeads(model.names, [token.decode('ascii') for token in model.ranks], table)
    for topic, word, label, target in checks:
        score = result.scores(word)[result.names.index(topic)]
        if (result.predict(topic, word) != label
                or not np.isclose(score, target, rtol=2e-5, atol=1e-14)):
            raise ValueError('lexical constraint lost in FP32')
    return result
