"""Fixed PT11CV word inventory and cross-topic implication probes."""

from itertools import permutations, product
from numbers import Integral

from vibeweights.implication11ch import infer

if __package__:
    from .bridge11ci import archive
else:
    from bridge11ci import archive


FRESH = {
    'temperature': (['frosty', 'arctic', 'glacial', 'subzero'],
                    ['searing', 'scalding', 'blistering', 'sizzling']),
    'speed': (['dawdling', 'creeping', 'languid', 'lumbering'],
              ['breakneck', 'hurried', 'racing', 'supersonic']),
    'size': (['microscopic', 'diminutive', 'puny', 'undersized'],
             ['gigantic', 'colossal', 'vast', 'gargantuan']),
    'volume': (['noiseless', 'inaudible', 'soundless', 'whispering'],
               ['roaring', 'clamorous', 'resounding', 'earsplitting']),
}


def _truth(start, middle, goal, reverse):
    """Enumerate A, B and C without constructing CH literals or reading model votes."""
    possible = set()
    for a, b, c in product((False, True), repeat=3):
        if a != (start > 0):
            continue
        literal_b = b if middle > 0 else not b
        z = c if goal > 0 else not c
        if reverse:
            valid = (not z or literal_b) and (not b or a)
        else:
            valid = (not a or literal_b) and (not b or z)
        if valid:
            possible.add(c)
    if not possible:
        raise ValueError('inconsistent reference')
    return 0 if len(possible) == 2 else (1 if True in possible else -1)


def _edges(middle, goal, reverse):
    if reverse:
        return ((3*goal, 2*middle), (2, 1))
    return ((1, 2*middle), (2, 3*goal))


def _rule(edges, facts):
    """Direct comparison. Close the given implications in both valid directions."""
    known = set(facts)
    while True:
        if any(-f in known for f in known):
            return None, True
        before = len(known)
        for left, right in edges:
            if left in known:
                known.add(right)
            if -right in known:
                known.add(-left)
        if len(known) == before:
            return (1 if 3 in known else -1 if -3 in known else None), False


def _counts():
    return dict(hits=0, wrong=0, missed=0, unsupported=0, withheld=0)


def _score(row, reference, prediction):
    if reference == 0:
        outcome = 'withheld' if prediction is None else 'unsupported'
    elif prediction is None:
        outcome = 'missed'
    else:
        outcome = 'hits' if prediction == reference else 'wrong'
    row[outcome] += 1


def _exam(labels):
    for start, middle, target in permutations(labels, 3):
        goal = 1 if start < target else -1
        for first, second, reverse, sign in product(labels[start], labels[middle],
                                                     (False, True), (1, -1)):
            truth = _truth(labels[start][first]*sign, labels[middle][second], goal, reverse)
            yield (start, first), (middle, second), goal, reverse, sign, truth


def run(predict, *, inventory=FRESH):
    """Freeze 32 word votes, then evaluate the same worlds in every arm."""
    labels = {topic: {word: pole for pole, words in zip((-1, 1), groups, strict=True)
                      for word in words} for topic, groups in inventory.items()}
    keys = sorted((topic, word) for topic in labels for word in labels[topic])
    model = {}
    for key in keys:
        v = predict(*key)
        if isinstance(v, bool) or not isinstance(v, Integral) or v not in (-1, 0, 1):
            raise ValueError('word vote must be -1, 0 or 1')
        model[key] = int(v)
    ideal = {(t, w): labels[t][w] for t, w in keys}
    hits = {t: sum(model[t, w] == label for w, label in words.items())
            for t, words in labels.items()}
    words = dict(tested=len(keys), hits=sum(hits.values()), ties=list(model.values()).count(0),
                 topic_hits=hits)
    head = archive()
    cases = tuple(_exam(labels))
    paths = {}
    for name, votes in [('model', model), ('ideal', ideal), ('off', dict.fromkeys(keys, 0))]:
        row = {kind: {role: _counts() for role in ('forward', 'reverse')}
               for kind in ('ch', 'direct')}
        row['missing_signal'] = 0
        for first, second, goal, reverse, sign, truth in cases:
            role = 'reverse' if reverse else 'forward'
            a, b = votes[first] * sign, votes[second]
            if not a or not b:
                row['missing_signal'] += 1
                learned = direct = None
            else:
                edges = _edges(b, goal, reverse)
                result = infer(head, edges, (a,), 3)
                direct, conflict = _rule(edges, (a,))
                if result.conflict or conflict:
                    raise ArithmeticError('unexpected conflict in single-fact chain')
                learned = result.value
            _score(row['ch'][role], truth, learned)
            _score(row['direct'][role], truth, direct)
        paths[name] = row

    blocked = 0
    for start, middle, goal, reverse in product((-1, 1), (-1, 1), (-1, 1), (False, True)):
        edges, facts = _edges(middle, goal, reverse), (start, -start)
        result = infer(head, edges, facts, 3)
        if (not result.conflict or result.value is not None
                or _rule(edges, facts) != (None, True)):
            raise ArithmeticError('contradictory inputs must block both paths')
        blocked += 1
    return dict(words=words, cases=len(cases), forced=sum(bool(c[-1]) for c in cases),
                conflicts_blocked=blocked, paths=paths)
