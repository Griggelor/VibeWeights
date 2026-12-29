"""Independent follow-up to FA, with stronger controls and grouped uncertainty."""
from argparse import ArgumentParser
from collections import defaultdict
from dataclasses import astuple
from pathlib import Path
from statistics import mean

from vibeweights.assess11fa import encode, pin, plan, receipt
from vibeweights.confidence11fa2 import Projected, conserve
from vibeweights.experts11el import Council

if __package__:
    from . import assess11fa as fa
else:
    import assess11fa as fa


SEEDS = range(256, 272)
ARMS = ('frequent', 'independent', 'learned', 'projected', 'cautious', 'conserve')


def independent(cases, budget):
    eligible = sorted((c for c in cases if not c.same_origin and c.status != 'withdrawn'),
                      key=lambda c: (-c.uses, c.key))
    buy = {c.key for c in eligible[:budget]}
    return tuple('keep' if c.status == 'withdrawn' else 'check' if c.key in buy else 'hold'
                 for c in cases)


def compare(cases, seed, heads):
    choices = {a:fa.choice(heads.head, cases, a, seed) for a in ('frequent', 'learned')}
    choices['independent'] = independent(cases, fa.LIMIT)
    choices['projected'] = plan(Projected(heads.head), cases, fa.LIMIT)
    choices['cautious'] = plan(heads, cases, fa.LIMIT)
    # Post hoc ablation. The five planned comparisons are unchanged.
    choices['conserve'] = conserve(heads.head, cases, fa.LIMIT)
    return choices


def freeze(heads):
    for seed in SEEDS:
        for group in fa.TEACHING:
            parent, state, binding = fa.history(group, seed)
            for profile in fa.PROFILES:
                cases = fa.notices(seed, profile, parent, state)
                choices = compare(cases, seed, heads)
                frozen = {}
                for name in ARMS:
                    actions = choices[name]
                    model, replies = fa.perform(seed, group, profile, parent, cases, actions)
                    raw = model.pack()
                    key = pin(raw)
                    proof = receipt(pin(parent.pack()), cases, actions, replies, fa.LIMIT, key)
                    frozen[name] = raw, dict(actions=actions, replies=replies, model=key, proof=proof)
                yield seed, group, binding, parent, profile, dict(cases=tuple(map(astuple, cases))), frozen


def run(host):
    groups = defaultdict(list)
    head, meta = fa.fit(capture=lambda seed, row: groups[seed].append(row))
    heads = Projected.from_groups(tuple(groups[s] for s in fa.CALIBRATION))
    if head != heads.head or set(groups).intersection(SEEDS):
        raise ArithmeticError('calibration drift or overlap')
    # Finish all paid decisions before opening any test stream or host reader.
    trials = list(freeze(heads))
    import coverage11ef4 as cover
    reader = cover.ef.recipient(host).model
    results = []
    for seed, group, binding, parent, profile, sheet, frozen in trials:
        exercise = fa.exam(seed, profile)
        arms = {}
        for name, (raw, arm) in frozen.items():
            model = Council.unpack(raw, arm['model'])
            result = fa.assess(parent, model, seed, profile, sheet, arm, exercise, reader,
                               first=SEEDS.start)
            if name not in ('frequent', 'learned') and result['linked']:
                raise ArithmeticError('paid for an impossible confirmation')
            arms[name] = result
        saved, original = arms['conserve'], arms['learned']
        if (saved['model'] != original['model']
                or saved['spent'] != original['spent'] - original['linked']):
            raise ArithmeticError('skipping dependent checks changed learning')
        results.append(dict(seed=seed, group=group, history=binding, profile=profile, arms=arms))
    def avg(a, k):
        return mean(r['arms'][a][k] for r in results)
    scores = {a:avg(a, 'net') for a in ARMS}
    return dict(schema='vw-fa2-1', published=0, calibration=meta,
                omitted=[pin(h.pack()) for h in heads.omissions], overall=scores, rows=results,
                passed=scores['projected'] > scores['independent'],
                improved=(scores['cautious'] > scores['projected']
                          and avg('cautious', 'wrong') <= avg('projected', 'wrong')))


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--host', required=True, type=Path)
    print(encode(run(parser.parse_args().host)).decode())
