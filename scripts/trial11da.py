"""Blind selection before simulated word feedback, evaluated with the CW controls."""
from itertools import permutations, product
import json

import review11cw as cw
from vibeweights.risk11da import select


def _requests(keys):
    topics = sorted({t for t, _ in keys})
    groups = {t: [k for k in keys if k[0] == t] for t in topics}
    for a, b, _ in permutations(topics, 3):
        yield from product(groups[a], groups[b], (1, -1))


def _feedback(chosen, records):
    """Only one unrevoked, correctly scoped simulated response per question."""
    answers = {}
    for source, key, value in records:
        if (source != 'simulated-inventory' or key not in chosen or key in answers
                or type(value) is not int or value not in (-1, 1)):
            raise ValueError('invalid, foreign or conflicting feedback')
        answers[key] = value
    if set(answers) != set(chosen):
        raise ValueError('incomplete feedback')
    return answers


def _outcome(row):
    if (row['wrong'] or row['hits'] + row['missed'] != 768
            or row['unsupported'] + row['withheld'] != 2304):
        raise ArithmeticError('reverse inference control changed')
    return dict(hits=row['hits'], missed=row['missed'], unsupported=row['unsupported'],
                loss=4*row['unsupported'] + row['missed'])


def _win(result, cw_result, random, original, abstain):
    return (result['loss'] < min(r['loss'] for r in (cw_result, random, original, abstain))
            and result['unsupported'] <= min(cw_result['unsupported'], random['unsupported']))


def run(model, inventory):
    """Each call starts from the caller's intact CT model and one 32-word list."""
    if (set(inventory) != set(cw.cs.WORDS) or any(
            len(pair) != 2 or any(len(words) != 4 for words in pair) for pair in inventory.values())):
        raise ValueError('expected four topics with four words at each pole')
    keys = sorted((t, w) for t, pair in inventory.items() for words in pair for w in words)
    if (len({w for _, w in keys}) != 32 or any(not w.isascii() or not w.isalpha()
            or not w.islower() or len(w) > 64 for _, w in keys) or set(keys) & cw.examples(0).keys()):
        raise ValueError('invalid or overlapping inventory')
    parent = model.pack()
    scores = {k: float(model.scores(k[1])[model.names.index(k[0])]) for k in keys}
    before = cw.predict(model, keys)
    chosen = select(scores, _requests(keys))
    near = cw.questions(model, keys, per_topic=2)
    for plan in (chosen, near):
        if len(set(plan)) != 8 or any(sum(t == topic for t, _ in plan) != 2 for topic in inventory):
            raise ArithmeticError('unequal question budget')

    # Only now open the labels. Each selector receives its own eight responses.
    gold = cw.labels(inventory)

    def simulate(plan):
        return _feedback(plan, [('simulated-inventory', key, gold[key]) for key in plan])

    def evaluate(votes):
        return _outcome(cw.examine(votes, inventory)['reverse'])

    answers, baseline = simulate(chosen), simulate(near)
    exact = before | answers
    result, margin = evaluate(exact), evaluate(before | baseline)
    random = _outcome(cw.random_expectation(gold, before)['reverse'])
    original = evaluate(before)
    abstain = evaluate(before | dict.fromkeys(chosen, 0))
    corrupted = evaluate(exact | {chosen[0]: -answers[chosen[0]]})
    try:
        edited = cw.revise(model, cw.examples(0), answers, preserve=sorted(set(keys) - answers.keys()))
    except ValueError as exc:
        revision = dict(accepted=False, reason=str(exc))
    else:
        if cw.predict(edited, keys) != exact or cw.predict(edited, cw.examples(0)) != cw.examples(0):
            raise ArithmeticError('protected revision diverges from exact feedback')
        revision = dict(accepted=True, matches_exact=True, sha256=cw.digest(edited.pack()))
    if model.pack() != parent or cw.predict(model, keys) != before:
        raise ArithmeticError('withdrawal changed the untouched parent')

    report = dict(source='simulated-inventory', asked=[w for _, w in chosen],
                  cw_asked=[w for _, w in near], found=sum(before[k] != answers[k] for k in chosen),
                  risk=result, cw=margin, random=random, original=original, abstain=abstain,
                  first_flipped=corrupted, revision=revision, withdrawn=True,
                  win=_win(result, margin, random, original, abstain))
    if len(json.dumps(report, allow_nan=False).encode()) >= 3000:
        raise ArithmeticError('report exceeds budget')
    return report
