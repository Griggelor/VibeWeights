"""Bounded, exact whole-number expression induction.

This deliberately small hypothesis class is a bias, not evidence that a learned
rule is unique outside the observed inputs. External evaluation remains useful.
"""

_OPS = ('add', 'mul', 'diff', 'min', 'max')
_LEAVES = ('a', 'b', '0', '1', '2', '3')
_MIN_EXAMPLES = 8


def _canonical(s):
    return (type(s) is str and bool(s) and s.isascii() and s.isdecimal()
            and (len(s) == 1 or s[0] != '0'))


def _number(s):
    # Chunking avoids Python's configurable decimal conversion limit.
    value = 0
    for i in range(0, len(s), 9):
        chunk = s[i:i+9]
        value = value * 10**len(chunk) + int(chunk)
    return value


def _decimal(value):
    if value == 0:
        return '0'
    chunks = []
    while value:
        value, chunk = divmod(value, 1_000_000_000)
        chunks.append(chunk)
    return str(chunks[-1]) + ''.join(f'{x:09d}' for x in reversed(chunks[:-1]))


def _apply(op, x, y):
    if op == 'add': return x + y
    if op == 'mul': return x * y
    if op == 'diff': return abs(x - y)
    if op == 'min': return min(x, y)
    return max(x, y)


def _tree_cost(tree, depth=0):
    if type(tree) is str:
        return 0 if tree in _LEAVES else None
    if depth >= 2:
        return None
    if (type(tree) is not list or len(tree) != 3 or type(tree[0]) is not str
            or tree[0] not in _OPS):
        return None
    left, right = _tree_cost(tree[1], depth + 1), _tree_cost(tree[2], depth + 1)
    if left is None or right is None:
        return None
    return 1 + left + right


def valid(model):
    if type(model) is not dict or set(model) != {'expression', 'examples'}:
        return False
    if type(model['examples']) is not int or model['examples'] < _MIN_EXAMPLES:
        return False
    cost = _tree_cost(model['expression'])
    return cost is not None and cost <= 2


def _eval(tree, a, b):
    if type(tree) is str:
        return a if tree == 'a' else b if tree == 'b' else int(tree)
    return _apply(tree[0], _eval(tree[1], a, b), _eval(tree[2], a, b))


def predict(model, a, b):
    if not valid(model) or not _canonical(a) or not _canonical(b):
        return None
    return _decimal(_eval(model['expression'], _number(a), _number(b)))


def _labels(rows):
    """Collect distinct, consistent labels with variation in both inputs.

    Distinct input pairs count once; contradictory labels cause abstention. Eight
    pairs and variation in each operand are required. No training data is saved.
    """
    labels = {}
    for a, b, y in rows:
        if not all(map(_canonical, (a, b, y))):
            raise ValueError('expected canonical unsigned decimal strings')
        key = (a, b)
        if key in labels and labels[key] != y:
            return None
        labels[key] = y
    if (len(labels) < _MIN_EXAMPLES or len({a for a, _ in labels}) < 3
            or len({b for _, b in labels}) < 3):
        return None
    return labels


def _proposals(inputs):
    pairs = [(_number(a), _number(b)) for a, b in inputs]
    n = len(pairs)
    vectors = [tuple(a for a, _ in pairs), tuple(b for _, b in pairs)]
    vectors += [(int(c),) * n for c in _LEAVES[2:]]
    levels = [[] for _ in range(3)]
    seen = set()
    for leaf, vector in zip(_LEAVES, vectors):
        if vector not in seen:
            seen.add(vector)
            levels[0].append((leaf, vector))
            yield leaf, vector
    for cost in (1, 2):
        # All operators are commutative; the smaller subtree can be first.
        for left_cost in range((cost - 1) // 2 + 1):
            right_cost = cost - 1 - left_cost
            for i, (left, x) in enumerate(levels[left_cost]):
                for j, (right, y) in enumerate(levels[right_cost]):
                    if left_cost == right_cost and j < i:
                        continue
                    for op in _OPS:
                        values = tuple(_apply(op, a, b) for a, b in zip(x, y))
                        if values in seen:
                            continue
                        seen.add(values)
                        tree = [op, left, right]
                        yield tree, values
                        levels[cost].append((tree, values))
    return None


def learn(rows):
    """Stop at a simplest exact fit. Never infer uniqueness from observed equality."""
    labels = _labels(rows)
    if not labels:
        return None
    target = tuple(_number(y) for y in labels.values())
    for tree, values in _proposals(labels):
        if values == target:
            return dict(expression=tree, examples=len(labels))
    return None


def search(rows, confirm, *, seed=0, budget=8, active=True, prior=True, focused=False):
    """Noisy whole-answer induction. An examiner only confirms proposed integers.

    Equal fingerprints are temporary representatives, not proof of equivalence.
    Return an unapproved proposal. Independent checks belong to guard12.
    """
    from .practice12 import probes
    if (type(seed) is not int or type(active) is not bool or type(prior) is not bool
            or type(focused) is not bool or (focused and not active) or type(budget) is not int or budget < 0):
        raise ValueError('bad search options')
    labels = _labels(rows)
    if not labels:
        return dict(proposal=None, trace=[], candidates=0, compared=0)
    pairs = [p for p in probes(seed) if p not in labels and p[::-1] not in labels]
    if not pairs:
        raise ValueError('no unused questions')
    target = tuple(_number(y) for y in labels.values())
    n = len(labels)
    choices = {}
    for tree, values in _proposals([*labels, *pairs]):
        votes = sum(a == b for a, b in zip(values[:n], target)) if prior else 0
        signature = values[n:]
        if signature not in choices or votes > choices[signature][0]:
            choices[signature] = (votes, tree)
    live = list(choices)
    available = list(range(len(pairs)))
    trace = []
    compared = 0
    while len(live)>1 and available and len(trace)<budget:
        weights = [2**min(12, choices[key][0]) for key in live]
        total = sum(weights)
        best = None
        leader = max(live,key=lambda k: choices[k][0]) if focused else None
        examined = 0
        for j in available:
            if focused:
                value = leader[j]
                count = sum(key[j]==value for key in live)
                compared += len(live)
                if count==len(live):
                    continue
                examined += 1
                if best is None or -count>best[0]:
                    best = (-count, j, value)
                if count==1 or examined==4:
                    break
                continue
            mass = {}
            for key, w in zip(live, weights):
                value = key[j]
                mass[value] = mass.get(value, 0) + w
            compared += len(live)
            if len(mass)==1:
                continue
            quality, neg = max((m*(total-m) if active else m, -v) for v,m in mass.items())
            if best is None or quality>best[0]:
                best = (quality, j, -neg)
            if not active:
                break
        if best is None:
            break
        _, j, value = best
        a, b = pairs[j]
        accepted = confirm(a, b, str(value))
        if type(accepted) is not bool:
            raise ValueError('nonbinary judgment')
        live = [key for key in live if (key[j]==value)==accepted]
        available.remove(j)
        trace.append(dict(a=a,b=b,guess=str(value),accepted=accepted,remaining=len(live)))
    model = None
    if len(live)==1 and trace:
        model = dict(expression=choices[live[0]][1], examples=n)
    return dict(proposal=model, trace=trace, candidates=len(choices), compared=compared)
