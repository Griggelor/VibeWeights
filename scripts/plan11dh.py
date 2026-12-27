"""Spend the same 16 questions while requiring invariant conclusions."""
import argparse
from hashlib import sha256
from pathlib import Path

from assign11dc import character
from clarify11dh import BUDGET, SCOPE, ORIGINS, feedback, plans
from matching11df import DE_PIN, emit, summary
from scenes11df import scenes, ambiguous
from vibeweights.certain11dh import decide
from vibeweights.exact11de import Exact
from vibeweights.feedback11dh import Book
from vibeweights.open11df import Similarity, BACKGROUND
from vibeweights.plan11dh import plan


def arm(cases, gold, counts, book, pairs):
    if book.scope != SCOPE:
        raise ValueError('scope mismatch')
    known = {pair: value for pair in pairs if (value := book.resolve(pair)) is not None}
    votes = [decide(case, counts, known) for case in cases]
    row = summary(votes, gold)
    row['polar'] = sum(x in (0, 1) for x in votes)
    row['ambiguous_answered'] = sum(decide(c, counts, known) is not None for c in ambiguous())
    return row


def choose_all(model, cases):
    words = sorted({r[1] for c in cases for r in c.rules+c.facts})
    permutation = dict(zip(words, words[1:]+words[:1], strict=True))
    table = character(sorted(set(words) | set(BACKGROUND)))
    native = Similarity(model.vector)
    methods, _, _ = plans(cases, model, native)
    expected = {}
    for name, score in [('native', native), ('uniform', None),
                        ('rotated', Similarity(lambda w: model.vector(permutation.get(w, w)))),
                        ('spelling', Similarity(table.__getitem__))]:
        chosen, polar, total = plan(cases, model.counts, score, BUDGET)
        methods[name] = chosen
        expected[name] = [round(polar, 6), round(total, 6)]
    return methods, expected


def study(model, root, replay):
    cases = [c for _, c, y in scenes()]
    methods, expected = choose_all(model, cases)
    gold = [y for _, c, y in scenes()]
    base = Book(SCOPE, ORIGINS)
    results = {'empty': arm(cases, gold, model.counts, base, ())}
    for name, selected in methods.items():
        if len(set(selected)) != BUDGET:
            raise ArithmeticError('different review budget')
        book = feedback(base, selected, 'independent')
        results[name] = arm(cases, gold, model.counts, book, selected)
    pairs = methods['native']
    book = feedback(base, pairs, 'independent')
    path = root/'evidence.json'
    blob = book.pack()
    pin = sha256(blob).hexdigest()
    if not replay:
        with path.open('xb') as f:
            f.write(blob)
    held = Book.load(path, pin)
    if arm(cases, gold, model.counts, held, pairs) != results['native']:
        raise ArithmeticError('stored facts changed')
    for pair in pairs:
        held = held.withdraw(SCOPE, 'a', pair)
    if (arm(cases, gold, model.counts, held, pairs) != results['empty']
            or arm(cases, gold, model.counts, feedback(base, pairs, 'related'), pairs) != results['empty']
            or arm(cases, gold, model.counts, feedback(base, pairs, 'conflict'), pairs) != results['empty']):
        raise ArithmeticError('failure of withdrawal or provenance')
    bad = arm(cases, gold, model.counts, feedback(base, pairs, 'false'), pairs)
    invariant = (all(v['wrong'] == 0 and v['ambiguous_answered'] == 0 for v in results.values())
                 and results['native']['polar'] > results['empty']['polar'])
    wins = invariant and all(results['native']['polar'] > row['polar']
                             for key, row in results.items() if key != 'native')
    return dict(results=results, de=DE_PIN, expected=expected, wins=wins, invariant=invariant,
                withdrawals=True, both_wrong=bad, selected=pairs, evidence=pin,
                selection_hashes={k: sha256(repr(v).encode()).hexdigest() for k, v in methods.items()})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('--replay', action='store_true')
    args = parser.parse_args()
    with Exact(args.out/'relations.safetensors', DE_PIN) as model:
        report = study(model, args.out, args.replay)
    emit(args.out/'invariant.json', report, args.replay)


if __name__ == '__main__':
    main()
