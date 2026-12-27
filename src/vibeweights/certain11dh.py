"""Conclusions invariant under every binding consistent with resolved testimony."""
import numpy as np

from .open11df import Case, _verb


def possibilities(case, counts, evidence):
    """Empty means inconsistent. None within the set means an unresolved table row.

    Each distinct observed verb has one shared meaning, including the null option.
    After each word the two rule activation bits suffice for all remaining words.
    This keeps at most four states, even for 64 distinct observations.
    """
    if (type(case) is not Case or not isinstance(counts, np.ndarray)
            or counts.dtype != np.dtype('<u4') or counts.shape != (32, 4)
            or type(evidence) is not dict):
        raise ValueError('invalid case, learned table or evidence')
    for key, verdict in evidence.items():
        if (type(key) is not tuple or len(key) != 2 or not all(_verb(w) for w in key)
                or type(verdict) is not bool):
            raise ValueError('expected directed verb pairs with resolved Boolean verdicts')

    roles = {}
    for actor, word, target in case.facts:
        roles.setdefault(word, set()).add((actor, target))

    verbs = tuple(rule[1] for rule in case.rules)
    states = {0}
    for word, observed in roles.items():
        candidates = (word,) if word in verbs else (*verbs, None)
        effects = set()
        for meaning in candidates:
            if any((v, word) in evidence and evidence[v, word] != (meaning == v) for v in verbs):
                continue
            effect = 0
            if meaning is not None:
                i = verbs.index(meaning)
                actor, _, target, _ = case.rules[i]
                if (actor, target) in observed:
                    effect = 1 << i
            effects.add(effect)
        if not effects:
            return frozenset()
        states = {state | effect for state in states for effect in effects}

    base = 4*case.rules[0][3] + 8*case.rules[1][3] + 16*case.negative
    results = set()
    for state in states:
        classes = np.flatnonzero(counts[base + state])
        results.add(int(classes[0]) if len(classes) == 1 else None)
    return frozenset(results)


def decide(case, counts, evidence):
    """Release a class only if every feasible world gives that trained class."""
    results = possibilities(case, counts, evidence)
    return next(iter(results)) if len(results) == 1 else None
