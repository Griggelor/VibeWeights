"""Filter FZ contributions using only observed, paid receiver outcomes."""
from collections import Counter

from .meaning11ft import ACTIONS, features
from .partial11fz import rows


def direction(word, observations):
    count, reward = Counter(), Counter()
    for hint,action,value in observations:
        if action not in ACTIONS or type(value) is not int or value not in (0,1,3):
            raise ValueError('invalid FT observation')
        if word in features(hint):
            count[action] += 1
            reward[action] += value
    a,b = ACTIONS
    # A missing arm or tied empirical means give no directional evidence.
    delta = reward[a]*count[b]-reward[b]*count[a]
    return int(delta>0)-int(delta<0)


def filter_weights(delivered, first, second, *, pooled=False):
    """Use a pooled sign test as a direct comparator, or two separate votes."""
    if type(first) is not tuple or type(second) is not tuple or type(pooled) is not bool:
        raise ValueError('expected closed evidence batches')
    kept, scales = {}, {}
    for word,value in rows(delivered):
        sign = int(value>0)-int(value<0)
        if pooled:
            scale = 2*int(sign*direction(word,first+second)>0)
        else:
            scale = max(0,sign*(direction(word,first)+direction(word,second)))
        scales[word] = scale
        kept[word] = sign*(abs(value)*scale//2)
    return kept,scales
