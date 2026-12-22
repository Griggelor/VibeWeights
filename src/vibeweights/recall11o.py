"""Rescore local programs without changing their ages, weights, or current selection."""
from .school10 import require


def outputs(pupil, text, *, all_rules=None):
    inputs = pupil.inputs(text)
    require(inputs is not None, 'missing observation')
    results = []
    for j, (head, archive, x) in enumerate(zip(pupil.heads, pupil.methods, inputs, strict=True)):
        direct = int(head.predict(x) >= .5)
        values = archive._values(x)
        options = range(len(values)) if all_rules is None else all_rules[j]
        votes = {None: direct}
        for i in options:
            if i is not None:
                votes[i] = direct if values[i] is None else archive._answer(values[i], archive.rules[i])
        results.append(votes)
    return results


def recall(pupil, entry, examples):
    require(examples, 'missing return evidence')
    choices = dict(current=[m.selected for m in pupil.methods],
                   entry=[m.selected for m in entry.methods], recall=[], restricted=[])
    predictions = [(outputs(pupil, text), (a, b)) for text, a, b in examples]
    costs = {}
    for j, archive in enumerate(pupil.methods):
        prior = entry.methods[j]
        def rule(r):
            return r['expr'], r['cut'], r['left']
        require([rule(r) for r in archive.rules[:len(prior.rules)]] ==
                [rule(r) for r in prior.rules], 'foreign archive')
        for mode, extra in [('recall', range(len(archive.rules))), ('restricted', [prior.selected])]:
            candidates = list(dict.fromkeys([archive.selected, None, *extra]))
            scores = {i: sum(votes[j][i] == y[j] for votes, y in predictions) for i in candidates}
            choices[mode].append(max(candidates, key=scores.get))
            costs[mode] = costs.get(mode, 0) + len(candidates)*len(examples)
    return choices, costs
