"""Audit mixed place markers against EB2, retaining the older form suites."""
import argparse
from collections import Counter
from dataclasses import replace
from itertools import combinations, permutations, product
from pathlib import Path

import wording11eb2 as wording
from quay11ei2 import scenes

eb, du = wording.eb, wording.eb.du


def inventory():
    for v in ('salutes', 'comforts'):
        for a, b, c in permutations(du.NAMES):
            for i, (text, x, y, kind) in enumerate(scenes(a, v, b, c)):
                yield i, text, (x, v, y) if x else None, kind


def compare(observer, table, known):
    outcomes, paths, rows, excluded, kinds = {}, {}, [], set(), Counter()
    for i, text, gold, kind in inventory():
        frame = du.parse(text, du.NAMES)
        prediction, route = observer.model.infer(frame)
        status = ('+' if gold else '.') if prediction == gold else (
            '-' if prediction is None else 'x' if gold else '!')
        if outcomes.setdefault(i, status) != status or paths.setdefault(i, route) != route:
            raise ArithmeticError('renaming changed a prediction')
        if frame.tokens in known:
            excluded.add(i)
            continue
        kinds[i] += 1
        if gold is not None:
            rows.extend(r for r, _ in du.expand([(0, i, text, gold)]))
        else:
            rows.extend(du.lab.Report(0, i, 'other', text, (x, frame.verb, y))
                        for x, y in combinations(du.NAMES, 2))
    if len(outcomes) != 20 or set(kinds.values()) != {12}:
        raise ArithmeticError('incomplete inventory')
    queries, target = zip(*du.lab.issues(rows))
    scores, pin = du.host(observer, table, queries, target)
    values = ''.join(v for i, v in outcomes.items() if i not in excluded)
    cost = sum(values.count(symbol)*weight for symbol, weight in [('-', 1), ('x', 5), ('!', 4)])
    if scores[0]['cost'] != 48*cost or scores[0]['right'] != 48*values.count('+'):
        raise ArithmeticError('host mismatch')
    return dict(outcomes=values, paths=list(paths.values()), all_forms=''.join(outcomes.values()),
                excluded=sorted(excluded), cost=cost, host=scores[0], pin=pin, calls=len(queries))


def diagnostics(model):
    prefixes = ('', 'is ', 'is on duty ', 'waiting ', 'standing ', 'seated ', 'posted ', 'resting ')
    a, b, c = du.NAMES
    hits = errors = blocked = 0
    for x, y, left, right in product(prefixes, prefixes, ('at', 'by'), ('at', 'by')):
        intro = f'while {a} {x}{left} the shed and {b} {y}{right} the dock '
        tail = f'it is {c} whom the one '
        for marker, place, actor in ((left, 'shed', a), (right, 'dock', b)):
            t = intro+tail+f'{marker} the {place} salutes'
            answer, path = model.infer(du.parse(t, du.NAMES))
            if answer == (actor, 'salutes', c) and path == 'place':
                hits += 1
            else:
                errors += 1
        for t in (intro+tail+'at the park salutes',
                  intro.replace('dock', 'shed')+tail+'at the shed salutes',
                  intro.replace('shed', 'left')+tail+f'{left} the left salutes'):
            if model.infer(du.parse(t, du.NAMES)) != (None, 'place_conflict'):
                raise ArithmeticError('unexpected fallback in ambiguous construction')
            blocked += 1
    if errors:
        raise ArithmeticError('fronted object lost on normalization')
    return dict(correct=hits, errors=errors, blocked=blocked)


def study(root):
    base = eb.models(root)['learned']
    old = replace(base, model=replace(base.model, phrases=True))
    new = replace(old, model=replace(old.model, places=True))
    previous = eb.previous()
    previous['eb'] = eb.reserve(previous)[0]
    previous['eb2'] = wording.reserve(previous)[0]
    retained = {}
    seen = {f.tokens for f, _ in eb.training()}
    seen.update(f.tokens for f, _, _ in du.material()+eb.dz.lessons())
    for name, pool in previous.items():
        seen.update(du.parse(t, du.NAMES).tokens for _, _, t, _ in pool)
        before, after = [eb.ea.labels(m.model, pool)[0] for m in (old, new)]
        retained[name] = dict(before=before, after=after, **eb.delta(after, before))
    counts = du.counts(root)
    a, b = [compare(observer, counts, seen) for observer in (old, new)]
    delta = eb.delta(b['outcomes'], a['outcomes'])
    quay = retained['eb2']['after'][0] == '+'
    success = (quay and b['cost'] < a['cost'] and '!' not in b['all_forms']
               and all(not (d['lost'] or d['new']) for d in [delta, *retained.values()]))
    return dict(schema='vw-ei3-1', published=0, baseline=a, current=b, delta=delta,
                relative=diagnostics(new.model),
                retained=retained, success=success, quay=quay)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('run', 'replay'))
    parser.add_argument('--out', required=True, type=Path)
    args = parser.parse_args()
    du.lab.emit(args.out/'repaired.json', study(args.out), args.stage == 'replay')
