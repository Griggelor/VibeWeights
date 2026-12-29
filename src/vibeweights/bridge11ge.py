"""Estimate a missing FT preference from other activities of the same source."""
from collections import Counter

from . import transfer11ge as ge
from .local11gd import TIMES, WORDS, observed

ARMS = ('full', 'swapped', 'positive', 'simple', 'selected')


def directions(missing, block):
    if (type(missing) is not str or missing not in WORDS
            or type(block) is not tuple or len(block) != 12):
        raise ValueError('invalid bridge request')
    vote, count = Counter(), Counter()
    for example in block:
        if type(example) is not tuple or len(example) != 3:
            raise ValueError('invalid local evidence')
        word, _, action, reward = observed(*example)
        if word == missing or example[0] != word+' '+TIMES[WORDS.index(word)//2]:
            raise ValueError('exam or missing activity in local observations')
        count[word] += 1
        if reward:
            vote[word] += action*(reward-2)
    if any(count[w] != 4 for w in WORDS if w != missing):
        raise ValueError('unbalanced calibration')
    return {w: v for w, v in vote.items() if abs(v) >= 2}


def evidence(missing, signs, source):
    support = [score*source[w] for w, score in signs.items()]
    return source[missing], sum(s > 0 for s in support), sum(s < 0 for s in support)


def select(values, *, invert):
    return sum(weight if agree >= 2 and not oppose
               else -weight if invert and oppose >= 2 and not agree else 0
               for weight, agree, oppose in values)


def decide(receiver, missing, block, local, expected):
    """No access to the world, donor examples, hidden reliability or exam."""
    signs = directions(missing, block)
    if (type(receiver) is not ge.Receiver or receiver.stage
            or receiver.approve('bridge', missing, block, local) != expected):
        raise ValueError('unconfirmed bridge observations')
    # Enforce identical, clean local gap in the initial and updated GD heads.
    ge.Receiver(receiver.owner, local)
    if dict(local)[missing] or dict(receiver.local)[missing]:
        raise ValueError('missing activity already has a local score')
    sources = {}
    for key, word, value, _ in receiver.entries:
        sources.setdefault(key, {})[word] = value
    if not sources or any(set(table) != set(WORDS) for table in sources.values()):
        raise ValueError('incomplete source')
    values = [evidence(missing, signs, table) for table in sources.values()]
    reverse = dict(zip(WORDS, WORDS[::-1], strict=True))
    switched = [evidence(missing, signs, {w: t[reverse[w]] for w in WORDS}) for t in sources.values()]
    best = max(a-b for _, a, b in values)
    simple = sum(w for w, a, b in values if a-b == best > 0)
    scores = dict(full=sum(w for w, _, _ in values), swapped=select(switched, invert=True),
                  positive=select(values, invert=False), simple=simple, selected=select(values, invert=True))
    counts = tuple((key, a, b) for key, (_, a, b) in zip(sources, values, strict=True))
    return scores, counts
