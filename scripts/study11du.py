"""Evaluate roles for all possible pairs without revealing a target to the reader."""
import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations, permutations
from pathlib import Path

import numpy as np

from course11du import lessons
import remedy11dt as dt
from vibeweights.triad11du import Bound, Head, parse


NAMES = ('Nina', 'Paul', 'Zoe')
TRAIN = ('Amy', 'Ben', 'Clem')
TITLES = frozenset('coach referee porter clerk guard cook captain nurse courier'.split())
MARGIN = .25
TABLE = '27ae994abf3bd29c1498065cfca3496c2f4a053be108a9cbcaa7f88054e4243c'
lab, dh = dt.lab, dt.dh


def material():
    # Order the unlabelled offers by their masked content, not the teacher's grouping.
    data = [(parse(t, TRAIN), a, b) for t, a, b in lessons('Amy', 'helps', 'Ben', 'Clem')]
    if len({x.tokens for x, _, _ in data}) != 48:
        raise ArithmeticError('duplicated lesson')
    return sorted(data, key=lambda e: lab.digest(e[0].tokens))


def sequence():
    # A fixed order heuristic. Among the names to either side, prefer the closest.
    return Head((('after', 0., 1., 0.), ('before', 1., 0., 0.),
                 ('near after', 0., 1., 0.), ('near before', 1., 0., 0.)), 0., False)


def fit(root):
    data = material()
    heads = dict(context=Head.fit(data, margin=MARGIN),
                 position=Head.fit(data, context=False, margin=MARGIN),
                 inverted=Head.fit([(x, b, a) for x, a, b in data], margin=MARGIN),
                 sequence=sequence())
    with (root/'rules.bin').open('xb') as f:
        f.write(lab.rule_table().tobytes())
    for key, head in heads.items():
        raw = head.pack()
        with (root/(key+'.du')).open('xb') as f:
            f.write(raw)
        print('VWINFO head', key, sha256(raw).hexdigest(), len(raw))


PINS = {
    'context': '680d385eff27f0485853cd90574894448a632f8893ca661101cccca5f61f2221',
    'position': '025e272596ce1c7b52fe24c95dbc4bed23dc7cd9522b66b415ce82eb697c47d8',
    'inverted': '91105018baf8645191a7d81e8581fe28761afe94819bb943322191a00329b984',
    'sequence': '8f6904a5910495818850ea02980ad546ec7a36b3b105507845800d26762a10d3',
}


def counts(root):
    with (root/'rules.bin').open('rb') as f:
        raw = f.read(513)
    if sha256(raw).hexdigest() != TABLE:
        raise ValueError('unexpected inference table')
    return np.frombuffer(raw, '<u4').reshape(32, 4)


def observers(root):
    base = dt.reader(root)
    _, heads = dt.dr.training.load(root, dt.dr.PIN)
    parent = heads['chosen'].install(base)
    revised = dt.apply(parent, dt.Veto.load(root/'corrected.vw', dt.PINS['corrected']))
    return dict(dr=parent, dt=revised,
                **{k: Bound(revised, Head.load(root/(k+'.du'), pin), frozenset(NAMES), TITLES)
                   for k, pin in PINS.items()})


def reserve(second=False):
    if second:
        from second11dw import triples
    else:
        from holdout11du import triples
    from holdout11du import WORDS
    known = {x.tokens for x, _, _ in material()}
    cases, removed = [], set()
    for i, v in enumerate(WORDS):
        for a, b, c in permutations(NAMES):
            for form, (t, actor, obj) in enumerate(triples(a, v, b, c)):
                x = parse(t, NAMES)
                if x.verb != v:
                    raise ArithmeticError('predicate changed')
                if x.tokens in known:
                    removed.add(form)
                    continue
                cases.append((i, form, t, (actor, v, obj)))
    if not cases or len(cases) != (12-len(removed))*72:
        raise ArithmeticError('reserve overlap or size')
    return cases, sorted(removed)


def expand(cases):
    for i, form, text, event in cases:
        actor, verb, obj = event
        for pair in combinations(NAMES, 2):
            valid = {actor, obj} == set(pair)
            triple = event if valid else (pair[0], verb, pair[1])
            yield lab.Report(i, form, 'event' if valid else 'other', text, triple), pair


def host(model, table, queries, target):
    env = dh.Environment([dh.EventExpert(dh.INSTANCE, dh.SCOPE, model.reader.roles, table,
                                         dh.Book(dh.SCOPE, {}), model)], {})
    answers = [dh.hypothesis(env, query) for query in queries]
    return lab.score(target, answers), lab.digest(answers)


def evaluate(cases, models, table):
    expanded = list(expand(cases))
    rows = [r for r, _ in expanded]
    gold = [r.gold for r in rows]
    queries, target = zip(*lab.issues(rows))
    results, scores, hosts = {}, {}, {}
    for key, model in models.items():
        routes = Counter()
        answers = []
        for row, pair in expanded:
            if type(model) is Bound:
                event, route = model.route(row.text, pair)
                routes[route] += 1
            else:
                event = model.discover(row.text, pair)
            answers.append(event)
        scores[key] = lab.score(gold, answers)
        hosts[key], pin = host(model, table, queries, target)
        good = [i for i in range(len(cases)) if answers[3*i:3*i+3] == gold[3*i:3*i+3]]
        if type(model) is Bound:
            if (routes['parent'] or routes['invalid']
                    or any(sum(a is not None for a in answers[j:j+3]) > 1
                           for j in range(0, len(answers), 3))):
                raise ArithmeticError('ambiguous resolution or unintended fallback')
        results[key] = dict(events=scores[key][0], host=hosts[key][0], routes=routes,
                            complete=len(good), forms=Counter(cases[i][1] for i in good),
                            pairs=Counter(cases[i][0] for i in good), host_pin=pin,
                            pin=lab.digest(answers))
    for k, record in results.items():
        for label, totals in [('event', scores), ('host', hosts)]:
            _, old, errors = totals['dt']
            _, right, wrong = totals[k]
            record[label+'_changes'] = dict(lost=len(old-right), gained=len(right-old),
                                            new=len(wrong-errors), fixed=len(errors-wrong))
    return dict(arms=results, decline=dict(events=len(cases), host=len(cases)*4),
                reports=len(cases), invocations=len(queries)*len(models), published=0)


def previous(root, model, table):
    old = {}
    for group in ('dt', 'dr', 'dm', 'dq', 'hard'):
        names, rows = (dt.reserve() if group == 'dt' else dt.dr.inventory() if group == 'dr'
                       else lab.inventory(group))
        gold = [r.gold for r in rows]
        prior = [model.parent.discover(r.text, names) for r in rows]
        events, routes = zip(*(model.route(r.text, names) for r in rows))
        a, b = lab.score(gold, prior), lab.score(gold, events)
        old[group] = dict(earlier=a[0], current=b[0], lost=len(a[1]-b[1]), new=len(b[2]-a[2]),
                          routes=Counter(routes), pin=lab.digest(list(events)))
        if group == 'dt':
            old[group]['complete'] = dt.dr.complete(rows, events)[0]
    kept = sum(model.discover(t, lab.dm.dk.NAMES) == g for t, g in lab.dm.prior())
    tasks = list(dt.ds.batch())
    target = [y for row, _, _ in tasks for y in ([0, 1, 2, 2] if row.gold else [None]*4)]
    answers = [v for _, queries, packet in tasks
               for v in dt.ds.votes(model, table, queries, packet, 'agree')]
    paired = dt.ds.summarize(target, answers)[0]
    stress = dt.ds.stress(model, table)
    preserved = (kept == 23088 and not any(g['lost'] or g['new'] for g in old.values())
                 and paired['pin'] == 'aba318fc7b169dc2811d85ade3c860bc41800166025991e53b12cfacf8c700a7'
                 and not any(stress['false'].values()))
    return dict(controls=old, retained=kept, paired=paired, stress=stress, preserved=preserved)


def substitutions(cases, model):
    # Substitute each name in turn. The remaining two are the query endpoints.
    gold, answers = [], []
    for _, _, text, event in cases:
        for missing in NAMES:
            pair = tuple(n for n in NAMES if n != missing)
            words = ['the courier' if w == missing else w for w in text.split()]
            answers.append(model.discover(' '.join(words), pair))
            gold.append(event if missing not in event else None)
    if any(v is not None and 'Anonymous' in v for v in answers):
        raise ArithmeticError('internal handle escaped')
    a = lab.score(gold, answers)[0]
    return dict(events=a, complete=sum(gold[i:i+3] == answers[i:i+3]
                                       for i in range(0, len(gold), 3)),
                pin=lab.digest(answers))


def study(root):
    models = observers(root)
    table = counts(root)
    cases, removed = reserve()
    result = evaluate(cases, models, table)
    arms = result['arms']
    check = previous(root, models['context'], table)
    chosen = arms['context']
    improve = (chosen['complete'] > arms['dt']['complete']
               and all(chosen[k]['cost'] < min(arms['dt'][k]['cost'], result['decline'][k])
                       for k in ('events', 'host')))
    exchange = (improve and check['preserved'] and all(not chosen[k+'_changes'][label]
                for k in ('event', 'host') for label in ('lost', 'new')))
    titles = {k: substitutions(cases, models[k]) for k in ('dt', 'context')}
    return dict(**result, previous=check, removed=removed, pins=PINS, table=TABLE, titles=titles,
                improves=improve, exchange=exchange, inventory=lab.digest(cases))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('stage', choices=('fit', 'run', 'replay'))
    args = parser.parse_args()
    if args.stage == 'fit':
        fit(args.out)
    else:
        lab.emit(args.out/'roles.json', study(args.out), args.stage == 'replay')
