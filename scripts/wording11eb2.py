"""Evaluate the optional phrase retry separately on development and new pairs."""
import argparse
from dataclasses import replace
from pathlib import Path

import route11eb as eb


def reserve(prior):
    from phrases11eb2 import probes
    known = {f.tokens for f, _ in eb.training()}
    known.update(f.tokens for f, _, _ in eb.du.material()+eb.dz.lessons())
    known.update(eb.du.parse(t, eb.du.NAMES).tokens
                 for rows in prior.values() for _, _, t, _ in rows)
    cases, removed, truth = [], set(), {}
    for i, v in enumerate(('salutes', 'comforts')):
        for a, b, c in eb.dz.permutations(eb.du.NAMES):
            for form, (t, actor, obj, label) in enumerate(probes(a, v, b, c)):
                f = eb.du.parse(t, eb.du.NAMES)
                if f.tokens in known:
                    removed.add(form//2)
                record = f.tokens, f.people.index(actor), f.people.index(obj), label
                if (f.verb != v or type(label) is not bool or truth.setdefault(form, record) != record
                        or actor == obj):
                    raise ArithmeticError('inconsistent reserve')
                cases.append((i, form, t, (actor, v, obj)))
    kept = [row for row in cases if row[1]//2 not in removed]
    if (len(kept) != 24*(12-len(removed)) or len(truth) != 24 or not kept
            or any(truth[i][-1] == truth[i+1][-1] for i in range(0, 24, 2))):
        raise ArithmeticError('incomplete evaluation')
    return kept, sorted(removed), [truth[k][-1] for _, k, _, _ in kept[:len(kept)//12]]


def study(root):
    base = eb.models(root)['learned']
    trial = replace(base, model=replace(base.model, phrases=True))
    readers = dict(eb=base, phrases=trial)
    known = eb.previous()
    table = eb.du.counts(root)
    retained = {}
    for k, pool in known.items():
        before, after = [eb.ea.labels(m.model, pool)[0] for m in readers.values()]
        retained[k] = dict(before=before, after=after, **eb.delta(after, before))
    known['eb'] = eb.reserve(known)[0]
    fresh, removed, labels = reserve(known)
    reports = {}
    for key, cases in [('development', known['eb']), ('new', fresh)]:
        row = eb.ea.measure(readers, cases, table, True, baseline='eb')
        for name, reader in readers.items():
            arm = row['arms'][name]
            arm.pop('routes')
            arm['paths'] = [reader.model.infer(eb.du.parse(t, eb.du.NAMES))[1]
                            for _, _, t, _ in cases[:row['texts']]]
        reports[key] = row
    a, b = [reports['new']['arms'][k] for k in readers]
    checks = [r['arms']['phrases'] for r in reports.values()]+list(retained.values())
    improves = (b['complete'] > a['complete'] and b['cost'] < min(a['cost'], len(labels))
                and all(not (d['new'] or d['lost']) for d in checks))
    return dict(schema='vw-eb2-1', pin=eb.PIN, dz=eb.dz.PINS['linked'], retained=retained,
                improves=improves, excluded=removed, labels=labels, published=0, **reports)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('run', 'replay'))
    parser.add_argument('--out', required=True, type=Path)
    args = parser.parse_args()
    eb.du.lab.emit(args.out/'phrases.json', study(args.out), args.stage == 'replay')
