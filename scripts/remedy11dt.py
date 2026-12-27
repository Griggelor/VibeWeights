"""Can one confirmed correction fix the shared error after reload?"""
import argparse
from collections import Counter
from hashlib import sha256
from pathlib import Path

import confirm11ds as ds
from vibeweights.rivals11dt import apply, learn, Veto


dr, lab, dh = ds.dr, ds.lab, ds.dh
PINS = dict(corrected='dce88955bc8e44d212daecd9944e87dd0d6d90f2ae6e0109dd6c45e4a6afb6bc',
            reversed='de91e59825fe073cedf405a4c59e8731ae4445c991eb730d6e2a78396f8f8f74')


def reader(root):
    roles = lab.teach.RoleReader.load(root/'curriculum/chosen.vw', lab.dm.READER)
    local = lab.teach.Neighbors.load(root/'neighbors.vw', lab.dm.LOCAL)
    return dr.Reader(roles, local)


def fit(root):
    from contrast11dr import pairs
    base = reader(root)
    yes, no = pairs('Amy', 'helps', 'Ben', 'chairs')[0]
    if Counter(yes.split()) != Counter(no.split()):
        raise ArithmeticError('word inventory could distinguish the sides')
    for key, items in [('corrected', (yes, no)), ('reversed', (no, yes))]:
        head = learn(base.roles, ('Amy', 'Ben'), *items)
        with (root/(key+'.vw')).open('xb') as f:
            f.write(head.pack())


def reserve():
    from rivals11dt import WORDS, pairs
    names = ('Leon', 'Maya')
    rows = []
    for i, (v, n) in enumerate(WORDS):
        for a, b in (names, names[::-1]):
            for j, (yes, no) in enumerate(pairs(a, v, b, n)):
                if Counter(yes.split()) != Counter(no.split()):
                    raise ArithmeticError('bag-of-words shortcut')
                rows.append(lab.Report(i, j, 'event', yes, (a, v, b)))
                rows.append(lab.Report(i, j, 'contrast', no, (a, v, b)))
    if len(rows) != 256 or len({r.text for r in rows}) != 256:
        raise ArithmeticError('unexpected inventory')
    return names, rows


def evaluate(names, rows, models, counts, paired):
    gold = [r.gold for r in rows]
    metrics, outcomes = {}, {}
    for k, model in models.items():
        answers = [model.discover(row.text, names) for row in rows]
        result = lab.score(gold, answers)
        outcomes[k] = result
        record = metrics[k] = dict(events=result[0], pin=lab.digest(answers),
                                   lost=len(outcomes['parent'][1]-result[1]),
                                   new_errors=len(result[2]-outcomes['parent'][2]))
        if paired:
            good, forms, words = dr.complete(rows, answers)
            env = dh.Environment([dh.EventExpert(dh.INSTANCE, dh.SCOPE, model.reader.roles, counts,
                                                  dh.Book(dh.SCOPE, {}), model)], {})
            queries, target = zip(*lab.issues(rows))
            votes = [dh.hypothesis(env, query) for query in queries]
            record.update(complete=good, forms=forms, words=words,
                          false_forms=Counter(rows[i].form for i in result[2]),
                          host=lab.score(target, votes)[0], host_pin=lab.digest(votes))
    if metrics['parent'] != metrics['withdrawn'] or metrics['bag'] != metrics['parent']:
        raise ArithmeticError('unexpected bag decision or withdrawal drift')
    return metrics


def trial(root):
    base = reader(root)
    _, heads = dr.training.load(root, dr.PIN)
    parent = heads['chosen'].install(base)
    loaded = {k: Veto.load(root/(k+'.vw'), pin) for k, pin in PINS.items()}
    snapshot = dr.training.blobs(heads['chosen'])
    models = dict(parent=parent, **{k: apply(parent, v) for k, v in loaded.items()},
                  bag=apply(parent, Veto()), withdrawn=heads['chosen'].install(base))
    counts = lab.rule_table()
    results = {}
    for key in ('dt', 'dr', 'dm', 'dq', 'hard'):
        batch = reserve() if key == 'dt' else dr.inventory() if key == 'dr' else lab.inventory(key)
        results[key] = evaluate(*batch, models, counts, key in ('dt', 'dr'))
    kept = sum(models['corrected'].read(t, lab.dm.dk.NAMES) == lab.Decision(g, 'local')
               for t, g in lab.dm.prior())
    paired = {}
    tasks = list(ds.batch())
    target = [y for row, _, _ in tasks for y in ([0, 1, 2, 2] if row.gold else [None]*4)]
    for key, model in models.items():
        decisions = [v for _, queries, packet in tasks
                     for v in ds.votes(model, counts, queries, packet, 'agree')]
        paired[key] = dict(scores=ds.summarize(target, decisions)[0], stress=ds.stress(model, counts))
    if (snapshot != dr.training.blobs(heads['chosen']) or paired['parent'] != paired['withdrawn']
            or paired['parent']['stress']['false']['agree'] != 20):
        raise ArithmeticError('failed parent control')
    fixed = paired['corrected']
    preserved = (kept == 23088 and fixed['scores'] == paired['parent']['scores']
                 and not fixed['stress']['false']['agree']
                 and all(not m['corrected']['lost'] and not m['corrected']['new_errors']
                         for m in results.values()))
    before, after = results['dt']['parent'], results['dt']['corrected']
    improves = (after['complete'] > before['complete']
                and all(after[k]['cost'] < before[k]['cost'] for k in ('events', 'host')))
    return dict(pins=PINS, parent=dr.PIN, groups=results, paired=paired, retained=kept,
                preserved=preserved, accepted=improves and preserved, published=0,
                solved=after['complete'] == 128, bytes=len(loaded['corrected'].pack()),
                parent_pins=[sha256(blob).hexdigest() for blob in snapshot])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('stage', choices=('fit', 'run', 'replay'))
    args = parser.parse_args()
    if args.stage == 'fit':
        fit(args.out)
    else:
        lab.emit(args.out/'remedy.json', trial(args.out), args.stage == 'replay')
