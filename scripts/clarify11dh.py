"""Equal-cost, simulated source checks on the frozen DF experiment."""
import argparse
from hashlib import sha256
from pathlib import Path
from random import Random

from matching11df import DE_PIN, emit, summary
from scenes11df import scenes, truth
from vibeweights.exact11de import Exact
from vibeweights.feedback11dh import Book
from vibeweights.open11df import Similarity
from vibeweights.questions11dh import priorities, choose, consult


SCOPE = 'lab.df'
ORIGINS = {'a': 'source.a', 'b': 'source.b', 'copy': 'source.a'}
BUDGET = 16
SEEDS = 64
BASE = '95900bfd215c16da4277cd2fd316344d2d1bd6ab09da7f0c40582e41f6c40434'


def feedback(base, plan, mode):
    if mode not in ('independent', 'related', 'conflict', 'false'):
        raise ValueError('unknown source condition')
    current = base
    for pair in plan:
        verdict = truth(pair)
        a = not verdict if mode == 'false' else verdict
        b = not a if mode == 'conflict' else a
        current = current.tell(SCOPE, 'a', pair, a)
        current = current.tell(SCOPE, 'copy' if mode == 'related' else 'b', pair, b)
    return current


def plans(cases, model, score):
    records = priorities(cases, model.counts, score)
    selected = {k: choose(records, k, BUDGET) for k in ('margin', 'local', 'downstream')}
    pool = sorted(records)
    random = [tuple(Random(seed).sample(pool, BUDGET)) for seed in range(SEEDS)]
    if not all(len(set(plan)) == BUDGET for plan in [*selected.values(), *random]):
        raise ArithmeticError('different review budgets')
    return selected, random, records


def measure(cases, gold, counts, score, book):
    votes = [consult(c, counts, score, book, SCOPE) for c in cases]
    row = summary(votes, gold)
    row['harm'] = 4*row['unsupported']+row['missed']
    return row


def study(model, root, replay):
    cases = [c for _, c, _ in scenes()]
    score = Similarity(model.vector)
    # No simulated verdicts or task labels are passed to the selection code.
    selected, random, records = plans(cases, model, score)
    gold = [y for _, _, y in scenes()]
    base = Book(SCOPE, ORIGINS)

    def test(book):
        return measure(cases, gold, model.counts, score, book)

    original = test(base)
    if original['digest'] != BASE:
        raise ArithmeticError('DF decisions changed')
    methods = {}
    for method, plan in selected.items():
        child = feedback(base, plan, 'independent')
        methods[method] = dict(metrics=test(child), asked=[list(p) for p in plan],
                               positives=sum(truth(pair) for pair in plan))
    random_rows = [test(feedback(base, plan, 'independent')) for plan in random]
    mean = {k: sum(row[k] for row in random_rows)/SEEDS for k in original if k != 'digest'}
    plan = selected['downstream']
    child = feedback(base, plan, 'independent')
    raw = child.pack()
    digest = sha256(raw).hexdigest()
    path = root/'votes.json'
    if not replay:
        with path.open('xb') as f:
            f.write(raw)
    loaded = Book.load(path, digest)
    result = test(loaded)
    if result != methods['downstream']['metrics']:
        raise ArithmeticError('stored votes changed')
    related, conflict = [test(feedback(base, plan, mode)) for mode in ('related', 'conflict')]
    if related != original or conflict != original:
        raise ArithmeticError('unsupported evidence accepted')
    for pair in plan:
        loaded = loaded.withdraw(SCOPE, 'a', pair)
    if test(loaded) != original:
        raise ArithmeticError('withdrawal changed prior')
    for pair in plan:
        loaded = loaded.withdraw(SCOPE, 'b', pair)
    if loaded.pack() != base.pack() or base.pack() != Book(SCOPE, ORIGINS).pack():
        raise ArithmeticError('parent modified')
    if child.pack() != raw:
        raise ArithmeticError('child modified')
    try:
        consult(cases[0], model.counts, score, child, 'other')
    except ValueError:
        pass
    else:
        raise ArithmeticError('scope failure')
    false = test(feedback(base, plan, 'false'))
    abstain_harm = sum(v in (0, 1) for v in gold)
    costs = [abstain_harm, original['harm'], mean['harm'], *(methods[m]['metrics']['harm'] for m in ('local', 'margin'))]
    return dict(de=DE_PIN, budget=BUDGET, pool=len(records), votes=digest, origin=original,
                methods=methods, random=dict(seeds=SEEDS, mean=mean,
                    min_harm=min(r['harm'] for r in random_rows), max_harm=max(r['harm'] for r in random_rows)),
                related_prior=True, conflict_prior=True, withdrawn_prior=True, crossed_scope_rejected=True,
                all_abstain_harm=abstain_harm, both_wrong=false, wins=result['harm'] < min(costs))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('--replay', action='store_true')
    args = parser.parse_args()
    with Exact(args.out/'relations.safetensors', DE_PIN) as model:
        report = study(model, args.out, args.replay)
    emit(args.out/'questions.json', report, args.replay)


if __name__ == '__main__':
    main()
