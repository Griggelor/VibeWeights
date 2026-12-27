"""Spend eight binary replies on isolated proposals and audit the withheld alternatives."""
import argparse
from dataclasses import replace
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import random

import confirm11ef2 as prior
import novel11ef3 as group
from vibeweights.inquiry11ef3 import Review, propose
from vibeweights.mutual11ef2 import Bank, Links


ef = prior.ef
TERMS, CUES = prior.names(group)
BUDGET = 8
METHODS = (*prior.CONTROLS, 'both')


def questions(tables):
    if set(tables) != set(prior.CONTROLS):
        raise ValueError('missing control')
    plans = {k: propose((t,), BUDGET) for k, t in tables.items()}
    plans['both'] = propose((tables['inputs'], tables['block']), BUDGET)
    return plans


def prepare(root, front):
    from extract11ef import extract
    raw, mixed, trace = extract(front, tuple(sorted(TERMS+CUES)))
    tables = ef.compile_tables(raw, mixed, TERMS, CUES)
    plans = questions(tables)
    # Discard all dense vectors and matrices at process end. No simulated
    # responses are generated until a separate process starts without R2.
    receipts = {}
    for key, review in plans.items():
        data = review.offers.pack()
        with (root/(key+'.offers')).open('xb') as f:
            f.write(data)
        receipts[key] = dict(pin=sha256(data).hexdigest(), order=review.order)
    with (root/'receipt.ef3').open('x') as out:
        json.dump(dict(trace=trace, offers=receipts), out, sort_keys=True, allow_nan=False)


def grade(unit):
    # Independent exhaustive enumeration. Do not query the teacher here.
    hit = wrong = extra = 0
    for target, cue in group.PAIRS:
        for alt in TERMS:
            if target != alt:
                p = unit.choose(cue, target, alt)
                hit += p == target
                wrong += p is not None and p != target
    for cue in group.UNKNOWN:
        extra += sum(unit.choose(cue, a, b) is not None for a, b in combinations(TERMS, 2))
    w = dict(correct=hit, wrong=wrong, false=extra, absent=552-hit-wrong)
    return dict(**w, cost=ef.cost(w, 552, 3312))


def ask(review, teach):
    prefix = [review.confirmed()]
    while (question := review.next_pair()) is not None:
        review = review.answer(question, teach(question))
        prefix.append(review.confirmed())
    return review, prefix


def measure(unit, base, rules):
    m = prior.measure(Bank((unit,)), group, base, rules)
    if m['words'] != grade(unit):
        raise ArithmeticError('decision mismatch')
    return m


def audit(review, base, rules):
    seen = set()

    def teacher(pair):
        if pair in seen or len(seen) >= BUDGET:
            raise ArithmeticError('teacher budget')
        seen.add(pair)
        cue, term = pair
        return (term, cue) in group.PAIRS

    completed, steps = ask(review, teacher)
    if len(seen) != BUDGET:
        raise ArithmeticError('offers exhausted')
    checked = steps[-1]
    result = measure(checked, base, rules)
    costs = [grade(unit)['cost'] for unit in steps]
    # The planned order does not depend on feedback, so withholding one
    # accepted offer cannot expose a different set of later questions.
    without = [grade(completed.revise(i, False).confirmed())['cost'] for i in range(BUDGET)]
    if not all(costs[i]-costs[i+1] == without[i]-costs[-1] == int(ok)*23*3312
               for i, ok in enumerate(completed.replies)):
        raise ArithmeticError('contribution mismatch')
    return dict(**result, unverified=grade(review.offers), approved=sum(completed.replies),
                asks=len(seen), costs=costs, without=without, bytes=len(checked.pack()),
                pin=sha256(checked.pack()).hexdigest()), completed


def injection(completed, base, rules):
    if False in completed.replies:
        i = completed.replies.index(False)
        altered = completed.revise(i, True)
        fixed = altered.revise(i, False)
        kind = 'rejected'
    else:
        # Preserve the eight confirmations, then add a separate bad offer.
        # If the budget covered all eight successfully, use a ninth isolated
        # control with an unrelated cue and a term not already covered.
        u = completed.confirmed()
        cue = CUES.index(group.UNKNOWN[0])
        term = next(j for j in range(len(TERMS)) if all(j != y for _, y in u.pairs))
        all_pairs = tuple(sorted(u.pairs+((cue, term),)))
        extended = replace(u, pairs=all_pairs)
        order = tuple(all_pairs.index(u.pairs[k]) for k in completed.order)+(all_pairs.index((cue, term)),)
        altered = Review(extended, order, completed.replies).answer((CUES[cue], TERMS[term]), True)
        fixed = altered.revise(BUDGET, False)
        kind = 'additional'
    restored = fixed.confirmed()
    if restored.pack() != completed.confirmed().pack():
        raise ArithmeticError('revision left a weight behind')
    return dict(kind=kind, altered=measure(altered.confirmed(), base, rules),
                restored=measure(restored, base, rules), pin=sha256(restored.pack()).hexdigest())


def study(root, front):
    if front.exists() or any((root/(k+'.ef')).exists() for k in prior.CONTROLS):
        raise ValueError('remove donor and dense projections')
    receipt = json.loads((root/'receipt.ef3').read_bytes())
    base, rules = ef.recipient(root), ef.du.counts(root)
    arms = {}
    for key in METHODS:
        info = receipt['offers'][key]
        unit = Links.load(root/(key+'.offers'), info['pin'])
        if (unit.terms, unit.cues) != (TERMS, CUES) or len(unit.pairs) != BUDGET:
            raise ArithmeticError('invalid offers')
        arms[key], checked = audit(Review(unit, tuple(info['order'])), base, rules)
        if key == 'inputs':
            edit = injection(checked, base, rules)
            if any(edit['restored'][k] != arms[key][k] for k in ('words', 'test')):
                raise ArithmeticError('host did not recover')
    direct = [sum(w not in group.UNKNOWN for w in random.Random(seed).sample(CUES, BUDGET))
              for seed in range(64)]

    def wins(k, controls):
        return all(arms[k]['approved'] > arms[c]['approved']
                   and all(arms[k][t]['cost'] < arms[c][t]['cost'] for t in ('words', 'test'))
                   for c in controls)
    local = ('spelling', 'random', 'shifted')
    return dict(schema='vw-ef3-1', trace=receipt['trace'], donor_removed=True,
                budget=BUDGET, arms=arms, direct=direct, edit=edit, published=0,
                inputs_gain=wins('inputs', local), block_gain=wins('block', (*local, 'inputs')),
                both_gain=wins('both', (*local, 'inputs')))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('check', 'extract', 'run', 'replay'))
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('--front', required=True, type=Path)
    args = parser.parse_args()
    if args.stage == 'check':
        # Confirm both the response path and the extra-error branch without R2.
        pairs = tuple(sorted((CUES.index(y), TERMS.index(x)) for x, y in group.PAIRS[:BUDGET]))
        probe = Review(Links(TERMS, CUES, pairs), tuple(range(BUDGET)))
        host, counts = ef.recipient(args.out), ef.du.counts(args.out)
        metrics, checked = audit(probe, host, counts)
        edit = injection(checked, host, counts)
        if (metrics['approved'] != 8 or metrics['test']['correct'] != 32
                or edit['altered']['words']['false'] != 23
                or edit['restored']['test'] != metrics['test']):
            raise ArithmeticError('positive control')
        print('VWINFO control', metrics['approved'], edit['kind'])
    elif args.stage == 'extract':
        prepare(args.out, args.front)
    else:
        ef.du.lab.emit(args.out/'confirmed.json', study(args.out, args.front), args.stage == 'replay')
