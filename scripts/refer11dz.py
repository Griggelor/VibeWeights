"""Contrast pairs, separate reader weights and rollback through the event host."""
import argparse
from dataclasses import replace
from hashlib import sha256
from itertools import permutations
from pathlib import Path

import contrast11dz
import study11du as du
from vibeweights.reference11dz import Extension, locate, rows
from vibeweights.triad11du import Head


def lessons():
    return [(du.parse(t, du.TRAIN), a, b) for t, a, b in
            contrast11dz.lessons('Amy', 'helps', 'Ben', 'Clem')]


def fit(root):
    data = lessons()
    base = Head.load(root/'context.du', du.PINS['context'])
    heads = dict(joint=Head.fit(du.material()+data, margin=du.MARGIN),
                 wide=Extension.fit(base, data, 'wide'), linked=Extension.fit(base, data),
                 inverted=Extension.fit(base, [(f, b, a) for f, a, b in data]))
    for key, model in heads.items():
        raw = model.pack()
        with (root/(key+'.dz')).open('xb') as f:
            f.write(raw)
        print('VWINFO extension', key, sha256(raw).hexdigest(), len(raw))


PINS = {
    'joint': '4ae5a2a83d96fc0d56a1568bc9700beb21c057adc6a92ed718c388b3be4c595f',
    'wide': 'd316b2ce5f3fa1d18de6c82475c359e7790078e357502590fce8cad7f8e715cb',
    'linked': '8be14082dceddcb5b0a6e9e54cbb760bb055f3b8b698218e18d26734b047cf09',
    'inverted': 'd6d1b97b152289903271dc73bc9aac9c006011f21cb2d15d1cea01fdc2ea1c13',
}


def reserve(second):
    if second:
        from transfer11dz import probes
    else:
        from probe11dy import probes
    seen = {f.tokens for f, _, _ in du.material()+lessons()}
    cases, removed = [], set()
    for i, v in enumerate(('salutes', 'comforts')):
        for a, b, c in permutations(du.NAMES):
            for form, (t, actor, obj) in enumerate(probes(a, v, b, c)):
                f = du.parse(t, du.NAMES)
                if f.tokens in seen:
                    removed.add(form//2)
                if f.verb != v:
                    raise ArithmeticError('verb mismatch')
                cases.append((i, form, t, (actor, v, obj)))
    kept = [r for r in cases if r[1]//2 not in removed]
    if len(kept) != (12-len(removed))*24:
        raise ArithmeticError('paired reserve size')
    return kept, sorted(removed)


def evaluate(model, pool, removed):
    # Score each masked form once after checking every verb and permutation.
    by_form = {}
    for _, idx, text, (actor, verb, obj) in pool:
        frame = du.parse(text, du.NAMES)
        pred = model.predict(frame)
        status = '-' if pred is None else '+' if pred == (actor, verb, obj) else 'x'
        if by_form.setdefault(idx, status) != status:
            raise ArithmeticError('permutation changed prediction')
    paired = []
    for i in range(12):
        if i not in removed:
            paired.append(by_form[2*i]+by_form[2*i+1])
    status = ''.join(paired)
    return dict(pairs=paired, complete=paired.count('++'), correct=status.count('+'),
                skipped=status.count('-'), wrong=status.count('x'),
                cost=status.count('-')+5*status.count('x'))


def experiment(root, second, models, table):
    cases, removed = reserve(second)
    forms = [du.parse(t, du.NAMES) for _, _, t, _ in cases[:2*(12-len(removed))]]
    pairs = [i for i in range(12) if i not in removed]
    collisions = [idx for idx, a, b in zip(pairs, forms[::2], forms[1::2], strict=True)
                  if rows(a) == rows(b)]
    arms = {k: evaluate(m.model, cases, removed) for k, m in models.items()}
    active = models['linked']
    # Go through the event host for both the active reader and the unmodified DU.
    subset = {k: models[k] for k in ('du', 'linked')}
    expanded = list(du.expand(cases))
    queries, target = zip(*du.lab.issues([r for r, _ in expanded]))
    hosts = {}
    for k, m in subset.items():
        totals, pin = du.host(m, table, queries, target)
        if totals[0]['cost'] != arms[k]['cost']*48:
            raise ArithmeticError('reader and host mismatch')
        hosts[k] = dict(totals=totals[0], pin=pin)
    return dict(excluded=removed, collisions=collisions, forms=len(forms), reports=len(cases),
                blocked=sum(f.blocked for f in forms),
                routed=sum(not f.blocked and bool(locate(f, active.model.families)) for f in forms),
                arms=arms, host=hosts, invocations=len(queries)*len(subset),
                inventory=du.lab.digest(cases))


def study(root):
    base = du.observers(root)['context']
    models = dict(du=base)
    for k, pin in PINS.items():
        path = root/(k+'.dz')
        h = Head.load(path, pin) if k == 'joint' else Extension.load(path, pin, base.model)
        models[k] = replace(base, model=h)
    table = du.counts(root)
    cases = {k: experiment(root, i, models, table) for i, k in enumerate(('dy', 'dz'))}
    retained = {}
    for key, observer in models.items():
        retained[key] = []
        for second in (False, True):
            old, _ = du.reserve(second)
            answers = [observer.discover(row.text, pair) for row, pair in du.expand(old)]
            retained[key].append(du.lab.digest(answers))
    if retained['du'] != retained['linked']:
        raise ArithmeticError('old decisions changed')
    if replace(models['linked'], model=models['linked'].model.base) != base:
        raise ArithmeticError('rollback changed reader')
    results = cases['dz']['arms']
    main, control = results['linked'], results['joint']
    improves = (main['complete'] > control['complete'] and main['wrong'] <= control['wrong']
                and main['cost'] < min(control['cost'], cases['dz']['forms']))
    return dict(schema='vw-dz-1', pins=PINS, base=du.PINS['context'], preserved=retained,
                studies=cases, improves=improves, published=0,
                families=models['linked'].model.families, train=len(lessons()))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('stage', choices=('fit', 'run', 'replay'))
    args = parser.parse_args()
    if args.stage == 'fit':
        fit(args.out)
    else:
        du.lab.emit(args.out/'contrast.json', study(args.out), args.stage == 'replay')
