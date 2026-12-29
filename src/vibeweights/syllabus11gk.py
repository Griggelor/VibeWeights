"""Empirical value of one additional paid FT lesson."""
from collections import Counter
from fractions import Fraction

from . import partial11gg2 as gg

ARMS = ('targeted', 'uniform', 'uncertain', 'weighted', 'blind', 'learned')


def cell(n, score):
    count = 0 if n == 0 else 1 if n == 1 else 2 if n < 4 else 3
    return 4*count + min(3, abs(score)//250000)


def fit(head, samples):
    """Estimate change, using a distinct uniform-action probe as the target."""
    total, count = [0]*16, [0]*16
    for history, probe in samples:
        word, action, reward = probe
        gg.hist((probe,), word)
        before = 0
        for n, observation in enumerate(history):
            if observation[0] != word:
                raise ValueError('unrelated intervention')
            after = gg.score(head, history[:n+1], word)
            k = cell(n, before)
            count[k] += 1
            if (before < 0) != (after < 0):
                # Signed importance correction only when an action changes.
                sign = 1 if gg.ACTIONS[int(after < 0)] == action else -1
                total[k] += sign*(2*reward-2)
            before = after
    if not sum(count):
        raise ValueError('empty training history')
    # Pool small cells toward the marginal gain for their count.
    result = []
    for i in range(0, 16, 4):
        prior = Fraction(sum(total[i:i+4]), sum(count[i:i+4]) or 1)
        for k in range(i, i+4):
            result.append(round(gg.UNIT*(total[k]+32*prior)/(count[k]+32)))
    return result


def choose(policy, head, lessons, demand, arm='learned'):
    if (type(policy) is not list or len(policy) != 16 or any(type(v) is not int for v in policy)
            or type(lessons) is not tuple or type(demand) is not tuple or len(demand) != 4
            or any(type(d) is not int or d < 1 for d in demand) or arm not in ARMS):
        raise ValueError('invalid syllabus inputs')
    seen = Counter(r[0] for r in lessons)
    scores = [gg.score(head, lessons, w) for w in gg.WORDS]
    if arm == 'targeted':
        initial = [w for w, _, _ in lessons[:6]]
        if (not 6 <= len(lessons) < 14 or sorted(Counter(initial).values()) != [2]*3):
            raise ValueError('expected three known activities')
        gap, = set(gg.WORDS)-set(initial)
        return gap if len(lessons) < 10 else initial[len(lessons)-10]

    def priority(j):
        n = seen[gg.WORDS[j]]
        if arm == 'uniform':
            value = -n
        elif arm in ('weighted', 'uncertain'):
            value = Fraction(demand[j] if arm == 'weighted' else 1, gg.UNIT+abs(scores[j]))
        else:
            value = policy[cell(n, scores[j])]*(1 if arm == 'blind' else demand[j])
        return value, -n
    return gg.WORDS[max(range(4), key=priority)]
