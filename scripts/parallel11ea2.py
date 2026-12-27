"""Confirm a revised binder on separate reports with non-canonical word order."""
import argparse
from dataclasses import replace
from pathlib import Path

import retain11ea as ea


du, dz = ea.du, ea.dz


def reserve(controls, seen):
    import reverse11ea2
    probes = reverse11ea2.incidental if controls else reverse11ea2.probes
    cases = []
    for i, v in enumerate(('salutes', 'comforts')):
        for a, b, c in dz.permutations(du.NAMES):
            for form, (t, actor, obj) in enumerate(probes(a, v, b, c)):
                f = du.parse(t, du.NAMES)
                if (f.tokens in seen or f.verb != v or {actor, obj} - set(f.people)
                        or actor == obj):
                    raise ArithmeticError('overlap, ambiguity or wrong target')
                cases.append((i, form, t, (actor, v, obj)))
    if len(cases) != (8 if controls else 16)*12:
        raise ArithmeticError('inventory size')
    return cases


def study(root):
    base = replace(du.observers(root)['context'], occupations=frozenset())

    def observer(parallel, key='linked', *, strict=False):
        model = dz.Extension.load(root/(key+'.dz'), dz.PINS[key], base.model)
        return replace(base, model=ea.Open(model, parallel=parallel, strict=strict))

    models = dict(ea=observer(False), ea2=observer(True), inverted=observer(True, 'inverted'),
                  ea3=observer(True, strict=True))
    seen = {f.tokens for f, _, _ in du.material()+dz.lessons()}
    checks = {}
    for name, pool in [('du', du.reserve()[0]), ('dw', du.reserve(True)[0]),
                       ('dy', dz.reserve(False)[0]), ('dz', dz.reserve(True)[0]),
                       ('ea', ea.pool(False)[0]), ('incidental', ea.pool(True)[0])]:
        seen.update(du.parse(t, du.NAMES).tokens for _, _, t, _ in pool)
        a, b = [ea.labels(models[k].model, pool)[0] for k in ('ea', 'ea2')]
        c = ea.labels(models['ea3'].model, pool)[0]
        if b != c:
            raise ArithmeticError('stricter activation changed previous evaluation')
        checks[name] = dict(prior=a, current=b, strict=c,
                            lost=sum(x == '+' and y != '+' for x, y in zip(a, b, strict=True)),
                            new=sum(x != 'x' and y == 'x' for x, y in zip(a, b, strict=True)))
    new, controls = [ea.measure(models, reserve(control, seen), du.counts(root),
                                not control, baseline='ea') for control in (False, True)]
    before, after = new['arms']['ea'], new['arms']['ea2']
    improves = (after['complete'] > before['complete'] and after['wrong'] <= before['wrong']
                and after['cost'] < min(before['cost'], new['texts'])
                and all(not (r['lost'] or r['new'])
                        for r in [*checks.values(), controls['arms']['ea2']]))
    safer = controls['arms']['ea3']
    repaired = (safer['wrong'] < controls['arms']['ea2']['wrong'] and not safer['lost']
                and new['arms']['ea3']['pin'] == after['pin'])
    return dict(repaired=repaired, schema='vw-ea2-1', pin=dz.PINS['linked'], published=0, improves=improves,
                new=new, incidental=controls, checks=checks)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('stage', choices=('run', 'replay'))
    args = parser.parse_args()
    du.lab.emit(args.out/'parallel.json', study(args.out), args.stage == 'replay')
