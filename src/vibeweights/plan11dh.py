"""Finite laboratory optimizer for one batch of directed yes/no questions."""
from collections import defaultdict
from itertools import product
from math import fsum, prod

from .certain11dh import decide
from .open11df import infer


def _questions(case):
    verbs = {r[1] for r in case.rules}
    return {(r, w) for _, w, _ in case.facts if w not in verbs for r in verbs}


def _utilities(case, counts, score, positions):
    """Estimate value by grouping complete worlds by observable reply bits."""
    rules = [r[1] for r in case.rules]
    words = sorted({f[1] for f in case.facts} - set(rules))
    width = 2*len(words)
    if score is None:
        probabilities = [(1/3, 1/3, 1/3)]*len(words)
    else:
        lookup = {w: (a, b, null) for w, a, b, null in infer(case, counts, score).links}
        probabilities = [lookup[w] for w in words]
    pairs = [(r, w) for w in words for r in rules]
    worlds = []
    for assignment in product(range(3), repeat=len(words)):
        probability = prod(p[i] for p, i in zip(probabilities, assignment, strict=True))
        bits = sum(1 << (2*i+v) for i, v in enumerate(assignment) if v != 2)
        facts = {pair: bool(bits & (1 << i)) for i, pair in enumerate(pairs)}
        worlds.append((bits, probability, decide(case, counts, facts)))
    if abs(fsum(p for _, p, _ in worlds)-1) > 1e-10:
        raise ArithmeticError('incomplete worlds')
    utility = {}
    for selected in range(1 << width):
        answers = {}
        for bits, probability, label in worlds:
            replies = bits & selected
            known, total = answers.get(replies, (label, 0.))
            answers[replies] = (known if known == label else None, total+probability)
        key = sum(1 << positions[pair] for i, pair in enumerate(pairs) if selected & (1 << i))
        utility[key] = (fsum(v for y, v in answers.values() if y in (0, 1)),
                        fsum(v for y, v in answers.values() if y is not None))
    return max(utility), utility


def _keep(best, row):
    # Deterministic lexicographic objectives. Round only to break numerical ties.
    key = len(row[2])
    def rank(x):
        return (-round(x[0], 10), -round(x[1], 10), x[2])
    if key not in best or rank(row) < rank(best[key]):
        best[key] = row


def plan(cases, counts, score, budget):
    if type(budget) is not int or budget < 0:
        raise ValueError('invalid budget')
    groups = defaultdict(list)
    for case in cases:
        groups[tuple(sorted(r[1] for r in case.rules))].append(case)
    options = {0: (0., 0., ())}
    seen = set()
    for key in sorted(groups):
        block = groups[key]
        pairs = sorted(set().union(*(_questions(c) for c in block)))
        if len(pairs) > 8 or seen.intersection(pairs):
            raise ValueError('expected disjoint groups with at most eight candidate questions')
        seen.update(pairs)
        positions = {v: i for i, v in enumerate(pairs)}
        tables = [_utilities(c, counts, score, positions) for c in block]
        frontier = {}
        for mask in range(1 << len(pairs)):
            if mask.bit_count() > budget:
                continue
            chosen = tuple(v for i, v in enumerate(pairs) if mask & (1 << i))
            values = [table[mask & available] for available, table in tables]
            _keep(frontier, (fsum(x for x, _ in values), fsum(y for _, y in values), chosen))
        merged = {}
        for a, b, partial in options.values():
            for x, y, selected in frontier.values():
                if len(partial)+len(selected) <= budget:
                    _keep(merged, (a+x, b+y, tuple(sorted(partial+selected))))
        options = merged
    if budget not in options:
        raise ValueError('question budget exceeds available pairs')
    polar, total, selected = options[budget]
    return selected, polar, total
