"""Deterministic sparse text-to-skill retrieval with learned class centroids.

Scores are similarities, not calibrated probabilities. No vocabulary overlap
produces a deterministic tie; callers should handle that uncertainty.
"""
from collections import Counter
import math
import re

_WORDS = re.compile(r"[^\W_]+", re.UNICODE)
_ID = re.compile(r"[0-9a-fA-F]{64}\Z")


def _features(text):
    if not isinstance(text, str):
        raise ValueError('text must be a string')
    features = Counter()
    for word in _WORDS.findall(text.casefold()):
        features['w:' + word] += 1
        padded = '^' + word + '$'
        for size in (3, 4, 5):
            for i in range(len(padded) - size + 1):
                features['c:' + padded[i:i + size]] += 1
    return features


def _vector(features, idf):
    weights = {key: (1.0 + math.log(count)) * idf[key]
               for key, count in sorted(features.items()) if key in idf}
    norm = math.sqrt(math.fsum(value * value for value in weights.values()))
    return {key: value / norm for key, value in weights.items()} if norm else {}


def fit(rows):
    """Fit an iterable of ``(text, 64-hex skill ID)`` pairs.

    Duplicates contribute repeatedly. Conflicting labels are retained. Empty
    text establishes a class but contributes no evidence. Returns JSON data.
    """
    examples = []
    for text, ident in rows:
        if not isinstance(ident, str) or not _ID.fullmatch(ident):
            raise ValueError('skill ID must be a 64-character hexadecimal string')
        examples.append((ident, text, _features(text)))
    examples.sort(key=lambda row: (row[0], row[1]))
    counts = Counter()
    for _, _, features in examples:
        counts.update(features.keys())
    n = len(examples)
    idf = {key: 1.0 + math.log((1 + n) / (1 + counts[key]))
           for key in sorted(counts)}
    classes = {}
    for ident, _, features in examples:
        classes.setdefault(ident, []).append(_vector(features, idf))
    weights = {}
    for ident, vectors in sorted(classes.items()):
        keys = sorted({key for vector in vectors for key in vector})
        weights[ident] = {key: math.fsum(vector.get(key, 0.0) for vector in vectors) / len(vectors)
                          for key in keys}
    return {'version': 1, 'idf': idf, 'weights': weights}


def rank(model, text):
    """Return all trained IDs, sorted by descending score and then ID."""
    query = _vector(_features(text), model['idf'])
    scores = [(math.fsum(value * query.get(key, 0.0)
                         for key, value in sorted(weights.items())), ident)
              for ident, weights in model['weights'].items()]
    return sorted(scores, key=lambda item: (-item[0], item[1]))
