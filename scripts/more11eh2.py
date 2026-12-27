"""PT11EH2. Select additional utterances before opening the evaluation groups."""
import argparse
from pathlib import Path
from random import Random

import contexts11eh as eh
from vibeweights.reader11dm import _HAZARDS
from choose11eh2 import choose


def prepare():
    from contextmore11eh2 import EXTRA
    lessons = dict(eh.labelled(EXTRA))
    offers = tuple(sorted(lessons))
    known = tuple(t for t, _ in eh.labelled(eh.data.TRAIN))
    if len(offers) != 16 or len(set(known).intersection(offers)):
        raise ValueError('invalid offers')
    picks = dict(base=(), active=choose(known, offers, 8), first=offers[:8], all=offers)
    for i in range(32):
        picks['random'+str(i)] = tuple(Random(i).sample(offers, 8))
    # An inadmissible lesson still consumes a question. No replacement draws.
    unavailable = {s for s in offers if _HAZARDS.intersection(s.split())}
    costs = {k: len(set(group) & unavailable) for k, group in picks.items()}
    books = {k: eh.school((t, lessons[t]) for t in group if t not in unavailable)
             for k, group in picks.items()}
    return picks, books, costs


def evaluate(books, trials, arm):
    group = {}
    base, right, wrong = eh.decisions(books['base'].router, trials, arm)
    for label, book in books.items():
        score, hit, mistakes = eh.decisions(book.router, trials, arm)
        group[label] = dict(score, gained=len(hit-right), lost=len(right-hit),
                            new_errors=len(mistakes-wrong))
    costs = [group.pop('random'+str(i))['cost'] for i in range(32)]
    score = group['active']
    average = sum(costs)/len(costs)
    safe = not (score['lost'] or score['new_errors'])
    return dict(arms=group, random_costs=costs, mean=average, retained=safe,
                wins=safe and score['cost'] < min(base['cost'], group['first']['cost'], average))


def study(root):
    picks, books, rejected = prepare()
    from contextmore11eh2 import NEW, NEUTRAL
    new, old = eh.cases(NEW, NEUTRAL), eh.cases(eh.data.RESERVE, eh.data.OPEN)
    results = {}
    for arm in ('two', 'one'):
        result, transfer = evaluate(books, new, arm), evaluate(books, old, arm)
        results[arm] = dict(new=result, previous=transfer,
                            success=result['wins'] and transfer['retained'])
    # Exercise the primary policy with both the baseline and selected lessons.
    hosts = {k: eh.host(root, books[k], new, 'two') for k in ('base', 'active')}
    return dict(schema='vw-eh2-1', published=0, selected=picks['active'],
                rejected=rejected, plans=eh.du.lab.digest(picks), results=results, host=hosts)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('run', 'replay'))
    parser.add_argument('--out', required=True, type=Path)
    args = parser.parse_args()
    eh.du.lab.emit(args.out/'more.json', study(args.out), args.stage == 'replay')
