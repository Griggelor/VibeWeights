"""Refuse paired updates if swapping two sensor outputs explains votes as well."""
from itertools import combinations

import numpy as np

from .voices11bm import select


def conflicts(image_votes, speech_votes):
    for votes in (image_votes, speech_votes):
        if (votes.shape != (300, 10) or votes.dtype.kind != 'f'
                or not np.isfinite(votes).all() or votes.min() < 0
                or not np.allclose(votes.sum(axis=1), 1.)):
            raise ValueError('expected 300 normalized ten-way predictions')
    counts = np.zeros((10, 10), dtype=int)
    np.add.at(counts, (image_votes.argmax(1), speech_votes.argmax(1)), 1)
    flagged = []
    for i, j in combinations(range(10), 2):
        a, b = counts[i, i], counts[j, j]
        c, d = counts[i, j], counts[j, i]
        if c+d >= a+b:
            flagged.append(dict(pair=[i, j], margin=int(c+d-a-b),
                                reciprocal=bool(c > a and d > b)))
    return flagged


def guarded(pocket, audio, images, reserve):
    if (audio.shape != (300, 480) or images.shape != (300, 196)
            or reserve.shape != (250, 480) or
            not all(np.isfinite(v).all() for v in (audio, images, reserve))):
        raise ValueError('unexpected pair or reserve data')
    ear = pocket._sensors['speech']
    flags = conflicts(pocket._sensors['digits'].scores(images), ear.scores(audio))
    if flags:
        return ear, dict(flags=flags, quarters=0)
    model, info = select(pocket, audio[:200], images[:200], reserve, audio[200:], images[200:])
    return model, dict(flags=[], quarters=info['quarters'])
