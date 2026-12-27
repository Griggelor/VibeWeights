"""Evaluate separately stored contrast skills on paired reports through the host."""
import argparse
from collections import Counter
from pathlib import Path

import adapt11do as lab
import pairs11dr as training
from vibeweights.assurance11do import Guarded, Veto
from vibeweights.reader11dm import Reader


PIN = 'd11a33a718deba31085b689d5256f2491f4cd40bae1bcf7a1ed3a97808e3d23e'


def inventory():
    from contrast11dr import WORDS, pairs
    names = ('Iris', 'Noel')
    rows = []
    for i, (v, n) in enumerate(WORDS):
        for a, b in (names, names[::-1]):
            for j, (yes, no) in enumerate(pairs(a, v, b, n)):
                rows.append(lab.Report(i, j, 'event', yes, (a, v, b)))
                rows.append(lab.Report(i, j, 'contrast', no, (a, v, b)))
    if len(rows) != 384 or len({r.text for r in rows}) != 384:
        raise ArithmeticError('unexpected inventory')
    return names, rows


def complete(rows, predictions):
    good = [i for i in range(0, len(rows), 2)
            if predictions[i] == rows[i].gold and predictions[i+1] is None]
    return len(good), Counter(rows[i].form for i in good), Counter(rows[i].pair for i in good)


def compare(names, rows, models, counts, witnesses, paired):
    gold = [r.gold for r in rows]
    queries, target = zip(*lab.issues(rows))
    records, responses, conclusions = {}, {}, {}
    samples, drops = {}, {}
    for key, model in models.items():
        before = lab.count(witnesses)
        decisions = [model.read(row.text, names) for row in rows]
        calls = lab.count(witnesses)-before
        if calls != sum(d.used for d in decisions if d.path in ('word', 'unresolved')):
            raise ArithmeticError('wrong call count')
        predictions = [d.event for d in decisions]
        reading = lab.score(gold, predictions)
        pairs, forms, words = complete(rows, predictions) if paired else (None, {}, {})
        if key.startswith('random'):
            samples[key] = [reading[0]['cost'], pairs]
            continue
        roles = model.reader.roles
        dh = lab.dh
        env = dh.Environment([dh.EventExpert(dh.INSTANCE, dh.SCOPE, roles, counts,
                                              dh.Book(dh.SCOPE, {}), model)], {})
        before = lab.count(witnesses)
        votes = [dh.hypothesis(env, query) for query in queries]
        if lab.count(witnesses)-before != 4*calls:
            raise ArithmeticError('host activation drift')
        result = lab.score(target, votes)
        if key.startswith('drop'):
            drops[key] = [reading[0]['cost'], result[0]['cost'], pairs]
            continue
        record = dict(events=reading[0], host=result[0], calls=calls, host_calls=4*calls,
                      paths=Counter(d.path for d in decisions), complete=pairs,
                      event_pin=lab.digest(predictions), host_pin=lab.digest(votes),
                      false_polar=sum(votes[i] in (0, 1) for i in result[2]))
        if paired:
            record.update(complete_forms=forms, complete_words=words,
                          bad_forms=Counter(rows[i].form for i in reading[2]),
                          missed_forms=Counter(r.form for r, ans in zip(rows, predictions, strict=True)
                                               if r.gold and ans is None))
        records[key] = record
        responses[key] = reading
        conclusions[key] = result
    for key, record in records.items():
        record.update(new_errors=len(responses[key][2]-responses['local'][2]),
                      lost=len(responses['local'][1]-responses[key][1]),
                      host_better=lab.better(conclusions['local'], conclusions[key]))
    for key in ('raw', 'stable'):
        records[key]['helps'] = all(lab.better(conclusions[k], conclusions[key])
                                    and lab.better(responses[k], responses[key])
                                    for k in ('chosen', 'local'))
    if len(samples) != 64 or len(drops) != 8:
        raise ArithmeticError('missing comparisons')
    avg = sum(v[0] for v in samples.values())/len(samples)
    child, parent = records['chosen'], records['local']
    cost = child['events']['cost']
    gain = (child['complete'] > parent['complete'] and cost < min(avg, parent['events']['cost'])
            if paired else None)
    return dict(arms=records, withdrawals=drops, random=samples, mean=avg, rows=len(rows),
                invocations=len(target)*(len(records)+len(drops)), inventory=lab.digest(rows),
                improves=gain, published=0)


def study(root):
    if any((root/p).exists() for p in ('relations.safetensors', 'sparse.vw')):
        raise ValueError('source still present')
    data, heads = training.load(root, PIN)
    prior, policies = lab.teach.load(root, lab.PIN)
    roles, local, witnesses = lab.dm.load(root)
    base = Reader(roles, local)
    head = heads['chosen']
    previous = policies['chosen']
    empty = Veto()
    models = dict(local=Guarded(base, empty), prior=Guarded(base, previous),
                  none=Guarded(base, Veto(frozenset({'^'}))),
                  solo=Guarded(base, previous, head.solo),
                  reject=Guarded(base, head.rejection, head.solo),
                  lesson=Guarded(Reader(roles, local, lesson=head.lesson), previous, head.solo),
                  **{k: Guarded(Reader(roles, local, choice=v), head.rejection, head.solo)
                     for k, v in witnesses.items()},
                  **{k: h.install(base) for k, h in heads.items()})
    if prior['pins']['chosen'] != 'bed7878b84ef6118a7392bd8e139204c5cc57d0dd46567aa1a8a6456989bcd64':
        raise ValueError('changed parent')
    retained = sum(models['chosen'].read(t, lab.dm.dk.NAMES) == lab.Decision(gold, 'local')
                   for t, gold in lab.dm.prior())
    counts = lab.rule_table()
    results = {}
    for key in ('dr', 'dm', 'dq', 'hard'):
        batch = inventory() if key == 'dr' else lab.inventory(key)
        results[key] = compare(*batch, models, counts, witnesses, key == 'dr')
    dr = results['dr']
    child = dr['arms']['chosen']
    accept = (dr['improves'] and not child['new_errors'] and not child['lost']
              and child['host_better'] and retained == 23088)
    return dict(groups=results, retained=retained, accepted=accept, index=PIN, parent=lab.PIN,
                questions=data['queries'], files=data['files']['chosen'],
                bytes=list(map(len, training.blobs(head))), solo=sorted(head.solo.patterns),
                calls={k: v.calls for k, v in witnesses.items()})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('stage', choices=('fit', 'run', 'replay'))
    args = parser.parse_args()
    if args.stage == 'fit':
        training.fit(args.out)
    else:
        lab.emit(args.out/'contrast.json', study(args.out), args.stage == 'replay')
