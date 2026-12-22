"""Deterministic named-register sensor tasks for the PT11O curriculum."""

import random
import re

_REGISTERS = ('Rot', 'Blau', 'Grün', 'Gelb')
_TOPOLOGIES = {
    'single': ((0, 1),),
    'chain': ((0, 1), (1, 2)),
    'cycle': ((0, 1), (1, 0), (0, 2)),
    'merge': ((0, 1), (0, 1), (1, 2)),
}


def truth(initial, events, goal):
    """Return final-target and first-guard labels; events carry signed effects.

    An event is (source, threshold, sign, size, target); register keys can be
    arbitrary hashable objects. The final event's target is the queried register.
    """
    state = dict(initial)
    first = int(state[events[0][0]] >= events[0][1])
    for source, threshold, sign, size, target in events:
        if state[source] >= threshold:
            state[target] += sign * size
    return int(state[events[-1][4]] >= goal), first


def _verbs(meanings):
    by_sign = {s: sorted(v for v, value in meanings.items() if value == s)
               for s in (-1, 1)}
    if not all(by_sign.values()) or len(by_sign[-1]) + len(by_sign[1]) != len(meanings):
        raise ValueError('meanings must contain positive and negative verbs only')
    return by_sign


def _candidate(rng, topology, base):
    initial = [rng.randint(base, base + 11) for _ in range(3)]
    events = []
    for source, target in topology:
        threshold = max(0, initial[source] + rng.randint(-7, 7))
        size = rng.randint(1, 7)
        sign = rng.choice((-1, 1))
        events.append((source, threshold, sign, size, target))
    goal = max(0, initial[topology[-1][1]] + rng.randint(-10, 10))
    return initial, events, goal


def _signature(initial, events, goal):
    # Deliberately omit verb identities, signs and register names.
    return (tuple(initial), tuple((s, threshold, size, t)
                                  for s, threshold, _, size, t in events), goal)


def _render(rng, case, verbs):
    initial, events, goal = case
    names = rng.sample(_REGISTERS, 3)
    chosen = [rng.choice(verbs[sign]) for _, _, sign, _, _ in events]
    stands = [f'Stand {names[i]} {value}.' for i, value in enumerate(initial)]
    actions = [f'Falls {names[source]} ab {threshold}, {verb} {names[target]} um {size}.'
               for (source, threshold, _, size, target), verb in zip(events, chosen)]
    query = f'Ziel {names[events[-1][4]]} mindestens {goal}.'
    text = ' '.join(stands + actions + [query])
    return text, *truth(dict(enumerate(initial)), events, goal)


def _balanced(rng, topology, base, count, verbs, used):
    rows = []
    quotas = {(a, b): count // 4 for a in range(2) for b in range(2)}
    while any(quotas.values()):
        case = _candidate(rng, topology, base)
        signature = _signature(*case)
        label = truth(dict(enumerate(case[0])), case[1], case[2])
        if signature in used or not quotas[label]:
            continue
        used.add(signature)
        quotas[label] -= 1
        rows.append((case, _render(rng, case, verbs)))
    rng.shuffle(rows)
    return rows


def training(seed, meanings):
    """Four balanced, numerically disjoint training phases of 96 cases."""
    rng = random.Random(seed)
    verbs = _verbs(meanings)
    used = set()
    return [[row for _, row in _balanced(rng, _TOPOLOGIES[kind], 4, 96, verbs, used)]
            for kind in ('single', 'single', 'chain', 'chain')]


def panels(seed, meanings):
    """Balanced held-out topologies, alternate wording, and intervention pairs."""
    rng = random.Random(seed ^ 0x11F0)
    verbs = _verbs(meanings)
    used = set()
    result = {}
    for kind in ('single', 'chain', 'cycle', 'merge'):
        cases = _balanced(rng, _TOPOLOGIES[kind], 24, 64, verbs, used)
        result[kind] = [row for _, row in cases]
        if kind == 'cycle':
            # Preserve the exact case, names and verbs: rearrange clauses only.
            result['alternate'] = []
            for _, (text, a, b) in cases:
                clauses = text.rstrip('.').split('. ')
                query = re.fullmatch(r'Ziel (\w+) mindestens (\d+)', clauses[-1])
                alt = [f'Mindestens {query[2]} Ziel {query[1]}.']
                for clause in reversed(clauses[:3]):
                    match = re.fullmatch(r'Stand (\w+) (\d+)', clause)
                    alt.append(f'{match[2]} Stand {match[1]}.')
                for clause in clauses[3:-1]:
                    match = re.fullmatch(r'Falls (\w+) ab (\d+), (\w+) (\w+) um (\d+)', clause)
                    alt.append(f'Ab {match[2]} falls {match[1]}, um {match[5]} {match[3]} {match[4]}.')
                result['alternate'].append((' '.join(alt), a, b))
    for kind in ('flip', 'stable'):
        pairs = []
        quotas = {0: 16, 1: 16}
        while any(quotas.values()):
            case = _candidate(rng, _TOPOLOGIES['cycle'], 40)
            initial, events, goal = case
            signature = _signature(*case)
            a, b = truth(dict(enumerate(initial)), events, goal)
            changed_events = list(events)
            source, threshold, sign, size, target = events[0]
            changed_events[0] = (source, threshold, -sign, size, target)
            changed_label = truth(dict(enumerate(initial)), changed_events, goal)
            if (not b or signature in used or not quotas[a] or
                    (a != changed_label[0]) != (kind == 'flip')):
                continue
            used.add(signature)
            quotas[a] -= 1
            first = _render(rng, case, verbs)
            old = re.search(r'Falls \w+ ab \d+, (\w+) ', first[0])[1]
            new = rng.choice(verbs[-sign])
            second_text = first[0].replace(f', {old} ', f', {new} ', 1)
            pairs.append((first, (second_text, *changed_label)))
        rng.shuffle(pairs)
        result[kind] = pairs
    return result
