"""Equal-text comparison of why a role reader is called and what it predicts."""
import argparse
from collections import Counter
from dataclasses import replace
from hashlib import sha256
from pathlib import Path

import course11eb
import parallel11ea2 as old
from vibeweights.select11eb import Gate, Selector, masked

du, dz, ea = old.du, old.dz, old.ea
SMALL = '447fa84609abbc8eb56a4c0687e5704eceb7cbc92dd5891b5a0b5688368d8ffb'


PIN = '620ca83822d682e7ecf5075e427818a7f905bd62be241dacf01fe38de3e4e269'


def rehearsal():
    known = previous()
    return [(du.parse(t, du.NAMES), k in ('ea', 'ea2'))
            for k, n in [('ea', 24), ('ea2', 16), ('incidental', 12), ('control', 8)]
            for _, _, t, _ in known[k][:n]]


def training():
    return [(du.parse(text, du.TRAIN), value)
            for text, _, _, value in course11eb.lessons('Amy', 'helps', 'Ben', 'Clem')]


def fit(root):
    for name, examples, pin in [('small', training(), SMALL),
                                 ('selection', training()+rehearsal(), PIN)]:
        raw = Gate.fit(examples).pack()
        if sha256(raw).hexdigest() != pin:
            raise ArithmeticError('training drift')
        with (root/(name+'.eb')).open('xb') as f:
            f.write(raw)
        print('VWINFO selector', pin, len(raw))


def models(root):
    base = replace(du.observers(root)['context'], occupations=frozenset())
    head = dz.Extension.load(root/'linked.dz', dz.PINS['linked'], base.model)
    gate = Gate.load(root/'selection.eb', PIN)
    loose = ea.Open(head, True)
    readers = dict(small=Selector(loose, Gate.load(root/'small.eb', SMALL)), dz=head, ea2=loose, ea3=ea.Open(head, True, True),
                   always=Selector(loose, gate, 'always'), reverse=Selector(loose, gate, 'reverse'),
                   learned=Selector(loose, gate))
    return {k: replace(base, model=m) for k, m in readers.items()}


def previous():
    return dict(du=du.reserve()[0], dw=du.reserve(True)[0], dy=dz.reserve(False)[0],
                dz=dz.reserve(True)[0], ea=ea.pool(False)[0], incidental=ea.pool(True)[0],
                ea2=old.reserve(False, set()), control=old.reserve(True, set()))


def reserve(prior):
    import blind11eb
    known = {f.tokens for f, _ in training()}
    known.update(f.tokens for f, _, _ in du.material()+dz.lessons())
    known.update(du.parse(t, du.NAMES).tokens for rows in prior.values() for _, _, t, _ in rows)
    cases, removed, truth = [], set(), {}
    for i, v in enumerate(('salutes', 'comforts')):
        for a, b, c in dz.permutations(du.NAMES):
            for form, (t, actor, obj, label) in enumerate(blind11eb.probes(a, v, b, c)):
                f = du.parse(t, du.NAMES)
                if f.tokens in known:
                    removed.add(form//2)
                record = f.tokens, f.people.index(actor), f.people.index(obj), label
                if (f.verb != v or type(label) is not bool or truth.setdefault(form, record) != record
                        or actor == obj):
                    raise ArithmeticError('inconsistent reserve')
                cases.append((i, form, t, (actor, v, obj)))
    kept = [row for row in cases if row[1]//2 not in removed]
    if (len(kept) != 24*(16-len(removed)) or len(truth) != 32
            or any(truth[i][-1] == truth[i+1][-1] for i in range(0, 32, 2))):
        raise ArithmeticError('incomplete evaluation')
    return kept, sorted(removed), truth


def delta(values, original):
    pairs = list(zip(original, values, strict=True))
    return dict(new=sum(x != 'x' and y == 'x' for x, y in pairs),
                lost=sum(x == '+' and y != '+' for x, y in pairs),
                fixed=sum(x == 'x' and y != 'x' for x, y in pairs),
                gained=sum(x != '+' and y == '+' for x, y in pairs))


def benchmark(readers, known, table):
    cases, removed, truth = reserve(known)
    totals = ea.measure(readers, cases, table, True, baseline='ea3')
    gate = readers['learned'].model.gate
    labels, scores, routes, triggered = [], [], [], []
    for _, form, t, _ in cases[:totals['texts']]:
        f = du.parse(t, du.NAMES)
        labels.append(truth[form][-1])
        scores.append(round(gate.score(f), 8))
        _, route = readers['learned'].model.infer(f)
        routes.append(route)
        triggered.append(route in ('double', 'single'))
    arms = totals['arms']
    for key in ('learned', 'small', 'always', 'reverse'):
        arms[key].pop('routes')
        arms[key].pop('paths')
    for key in ('ea3', 'ea2'):
        arms[key].pop('paths')
    for row in arms.values():
        for label, wanted in [('references', True), ('incidental', False)]:
            row[label] = dict(Counter(x for x, v in zip(row['outcomes'], labels, strict=True)
                                      if v == wanted))
    return dict(**totals, excluded=removed, labels=labels, scores=scores, routes=routes,
                use=sum(triggered), false_use=sum(used and not v for used, v in zip(triggered, labels)),
                gate_wrong=sum((s > 0) != v and abs(s) > .15 for s, v in zip(scores, labels)),
                unsure=sum(abs(s) <= .15 for s in scores))


def study(root):
    readers = models(root)
    known = previous()
    retained = {}
    for name, pool in known.items():
        before, after, small = [ea.labels(readers[k].model, pool)[0] for k in ('ea3', 'learned', 'small')]
        retained[name] = dict(before=before, after=after, small=small, **delta(after, before))
    result = benchmark(readers, known, du.counts(root))
    current = result['arms']['learned']
    prior = result['arms']['ea3']
    improves = (current['complete'] > prior['complete']
                and current['cost'] < min(prior['cost'], result['texts'])
                and all(not (d['new'] or d['lost']) for d in [current, *retained.values()]))
    return dict(schema='vw-eb-1', pin=PIN, dz=dz.PINS['linked'], retained=retained,
                bytes=len(readers['learned'].model.gate.pack()), improves=improves,
                gate_benefit=delta(current['outcomes'], result['arms']['always']['outcomes']),
                published=0, **result)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('fit', 'run', 'replay'))
    parser.add_argument('--out', required=True, type=Path)
    args = parser.parse_args()
    if args.stage == 'fit':
        fit(args.out)
    else:
        du.lab.emit(args.out/'selection.json', study(args.out), args.stage == 'replay')
