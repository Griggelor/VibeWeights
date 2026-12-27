"""Evaluate the frozen property head on previously unopened descriptions."""
import argparse
from collections import Counter
from dataclasses import replace
from pathlib import Path

import refer11dz as dz
from vibeweights.attribute11ea import Open


du = dz.du


def pool(incidental):
    if incidental:
        from incidental11ea import probes
    else:
        from attributes11ea import probes
    seen = {f.tokens for f, _, _ in du.material()+dz.lessons()}
    cases, removed = [], set()
    for i, v in enumerate(('salutes', 'comforts')):
        for a, b, c in dz.permutations(du.NAMES):
            for form, (t, actor, obj) in enumerate(probes(a, v, b, c)):
                f = du.parse(t, du.NAMES)
                if f.tokens in seen:
                    removed.add(form if incidental else form//2)
                if f.verb != v or {actor, obj} - set(f.people) or actor == obj:
                    raise ArithmeticError('annotation')
                cases.append((i, form, t, (actor, v, obj)))
    kept = [r for r in cases if (r[1] if incidental else r[1]//2) not in removed]
    if len(kept) != (12-len(removed))*(12 if incidental else 24):
        raise ArithmeticError('wrong size')
    return kept, sorted(removed)


def labels(reader, cases):
    by_form, routes = {}, {}
    for _, form, text, gold in cases:
        f = du.parse(text, du.NAMES)
        if isinstance(reader, Open):
            prediction, route = reader.infer(f)
        else:
            prediction, route = reader.predict(f), 'prior'
        status = '-' if prediction is None else '+' if prediction == gold else 'x'
        if by_form.setdefault(form, status) != status or routes.setdefault(form, route) != route:
            raise ArithmeticError('renaming changed decision')
    return ''.join(by_form.values()), list(routes.values())


def measure(models, cases, table, paired, *, baseline='dz'):
    expanded = list(du.expand(cases))
    queries, target = zip(*du.lab.issues([r for r, _ in expanded]))
    original = labels(models[baseline].model, cases)[0]
    arms = {}
    for name, observer in models.items():
        values, paths = labels(observer.model, cases)
        cost = values.count('x')*5+values.count('-')
        good = sum(values[i:i+2] == '++' for i in range(0, len(values), 2)) if paired else None
        new = sum(b == 'x' and a != 'x' for a, b in zip(original, values, strict=True))
        lost = sum(b != '+' and a == '+' for a, b in zip(original, values, strict=True))
        stats, pin = du.host(observer, table, queries, target)
        if stats[0]['cost'] != 48*cost or stats[0]['right'] != 48*values.count('+'):
            raise ArithmeticError('host mismatch')
        arms[name] = dict(correct=values.count('+'), wrong=values.count('x'),
                          skipped=values.count('-'), cost=cost, complete=good,
                          outcomes=values, paths=paths, routes=Counter(paths),
                          new=new, lost=lost, host=stats[0], pin=pin)
    return dict(arms=arms, texts=len(original), invocations=len(queries)*len(arms),
                inventory=du.lab.digest(cases))


def study(root):
    base = replace(du.observers(root)['context'], occupations=frozenset())

    def load(key):
        return dz.Extension.load(root/(key+'.dz'), dz.PINS[key], base.model)

    prior = replace(base, model=load('linked'))
    candidate = replace(prior, model=Open(prior.model))
    models = dict(dz=prior, ea=candidate, inverted=replace(prior, model=Open(load('inverted'))))
    report = {}
    for i, key in enumerate(('new', 'incidental')):
        cases, removed = pool(bool(i))
        report[key] = measure(models, cases, du.counts(root), not i)
        report[key]['excluded'] = removed
    for name, cases in [('du', du.reserve()[0]), ('dw', du.reserve(True)[0]),
                        ('dy', dz.reserve(False)[0]), ('dz', dz.reserve(True)[0])]:
        a, b = [labels(m.model, cases)[0] for m in (prior, candidate)]
        pairs = list(zip(a, b, strict=True))
        report[name] = dict(prior=a, current=b, lost=sum(x == '+' and y != '+' for x, y in pairs),
                            new=sum(x != 'x' and y == 'x' for x, y in pairs))
    before = report['new']['arms']['dz']
    after = report['new']['arms']['ea']
    controls = [report['incidental']['arms']['ea']]+[report[k] for k in ('du', 'dw', 'dz')]
    improves = (after['complete'] > before['complete'] and after['wrong'] <= before['wrong']
                and after['cost'] < min(before['cost'], report['new']['texts'])
                and all(not (r['lost'] or r['new']) for r in controls))
    return dict(schema='vw-ea-1', pin=dz.PINS['linked'], published=0, improves=improves, **report)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('stage', choices=('run', 'replay'))
    args = parser.parse_args()
    du.lab.emit(args.out/'attributes.json', study(args.out), args.stage == 'replay')
