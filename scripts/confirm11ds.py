"""Cross two independently phrased accounts of one incident through the real host."""
import argparse
from collections import Counter
from dataclasses import replace
from pathlib import Path

import compare11dr as dr
from vibeweights.concord11ds import PairGate
from vibeweights.corroborate11dn import Ledger


lab = dr.lab
dh = lab.dh
SOURCES = ('first', 'second')


def inventory():
    from witness11ds import WORDS, reports
    result = []
    for i, (v, n) in enumerate(WORDS):
        for a, b in (('Erik', 'Dora'), ('Dora', 'Erik')):
            for j, (left, right, warranted) in enumerate(reports(a, v, b, n)):
                row = lab.Report(i, j, 'event' if warranted else 'unsupported', left, (a, v, b))
                result.append((row, right))
    if (len(result) != 240 or sum(bool(r.gold) for r, _ in result) != 120 or
            len({t for r, b in result for t in (r.text, b)}) != 480):
        raise ArithmeticError('unexpected reports')
    return result


def gates(texts, incident):
    result = {}
    for kind, last in [('agree', 'observation.b'), ('shared', 'observation.a')]:
        ledger = Ledger(dh.SCOPE, {'first': ('observation.a',), 'second': (last,)})
        empty = PairGate(ledger, SOURCES, incident)
        key = empty.key(texts)
        first = ledger.tell(dh.SCOPE, 'first', key, True, 1)
        both = first.tell(dh.SCOPE, 'second', key, True, 1)
        result[kind] = replace(empty, ledger=both)
        if kind == 'agree':
            removed = both.withdraw(dh.SCOPE, 'first', key, 2)
            result.update(single=replace(empty, ledger=first),
                          conflict=replace(empty, ledger=both.tell(dh.SCOPE, 'second', key, False, 2)),
                          removed=replace(empty, ledger=removed),
                          restored=replace(empty, ledger=removed.tell(dh.SCOPE, 'first', key, True, 3)),
                          swapped=replace(empty, ledger=both, sources=SOURCES[::-1]),
                          other=replace(empty, ledger=both, incident=incident+'.other'))
    return result


def batch():
    for index, (row, second) in enumerate(inventory()):
        texts = (row.text, second)
        variants = dict(left=texts[:1], right=texts[1:], union=texts, agree=texts)
        packet = gates(texts, f'incident.{index}')
        groups = {}
        # Check both directions and question signs independently of the reader.
        a, verb, b = row.event
        for key in (*variants, 'reversed', 'repeat'):
            group = variants.get(key, texts[::-1] if key == 'reversed' else (texts[0],)*2)
            groups[key] = []
            for x, y in ((a, b), (b, a)):
                rules = ((x, verb, y, False), (x, 'helps', y, True))
                for negative in (False, True):
                    groups[key].append(dh.request(dh.SCOPE, rules, negative, group))
        yield row, groups, packet


def votes(model, counts, groups, packet, variant):
    key = variant if variant in groups else 'agree'
    gate = packet.get(variant, packet['agree'] if key in ('repeat', 'reversed') else None)
    expert = dh.EventExpert(dh.INSTANCE, dh.SCOPE, model.reader.roles, counts,
                            dh.Book(dh.SCOPE, {}), model, gate)
    env = dh.Environment([expert], {})
    return [dh.hypothesis(env, query) for query in groups[key]]


def summarize(target, answers):
    result = lab.score(target, answers)
    return dict(**result[0], pin=lab.digest(answers),
                false_polar=sum(answers[i] in (0, 1) for i in result[2]),
                bad_forms=Counter((i//4) % 12 for i in result[2]),
                complete=sum(answers[i:i+4] == [0, 1, 2, 2] and target[i] == 0
                             for i in range(0, len(target), 4))), result


def run(models, counts, witnesses):
    tasks = list(batch())
    target = [y for row, _, _ in tasks for y in ([0, 1, 2, 2] if row.gold else [None]*4)]
    controls = ('single', 'conflict', 'shared', 'removed', 'swapped', 'other', 'reversed', 'repeat')
    records, scores = {}, {}
    total = 0
    for name, model in models.items():
        paths = ('left', 'right', 'union', 'agree')
        if name == 'chosen':
            paths += (*controls, 'restored')
        records[name], scores[name] = {}, {}
        for variant in paths:
            start = lab.count(witnesses)
            answers = [v for _, queries, packet in tasks
                       for v in votes(model, counts, queries, packet, variant)]
            total += len(answers)
            record, result = summarize(target, answers)
            record['calls'] = lab.count(witnesses)-start
            if variant in controls and any(v is not None for v in answers):
                raise ArithmeticError('unconfirmed observation contributed a hypothesis')
            if variant == 'restored' and record != records[name]['agree']:
                raise ArithmeticError('restoration drift')
            records[name][variant], scores[name][variant] = record, result
        record = records[name]
        union, agreed = scores[name]['union'], scores[name]['agree']
        record['lost'] = len(union[1]-agreed[1])
        record['new_errors'] = len(agreed[2]-union[2])
        record['improves'] = (not record['lost'] and not record['new_errors']
                              and record['agree']['cost'] < record['union']['cost'])
        if name in witnesses:
            if record['agree']['calls'] != record['union']['calls']:
                raise ArithmeticError('unexpected number of word decisions')
            record['helps'] = lab.better(scores['chosen']['agree'], agreed)
    child = records['chosen']
    beats = lab.better(scores['local']['agree'], scores['chosen']['agree'])
    return dict(arms=records, published=0, invocations=total, events=len(tasks), parent=dr.PIN,
                inventory=lab.digest(inventory()), decline=lab.score(target, [None]*len(target))[0],
                improves_over_local=beats,
                calls={k: w.calls for k, w in witnesses.items()},
                accepted=child['improves'] and beats and child['agree']['cost'] < len(target)-target.count(None))


def stress(model, counts):
    """Post-hoc falsification. Both phrasings put a third person in the object role."""
    from witness11ds import WORDS
    errors = Counter()
    for v, n in WORDS:
        for a, b in (('Erik', 'Dora'), ('Dora', 'Erik')):
            texts = (f'By the {n} {a} {v} the guide rather than {b}',
                     f'Beside the {n} {a} {v} the driver rather than {b}')
            rules = ((a, v, b, False), (a, 'helps', b, True))
            pair = {'agree': [dh.request(dh.SCOPE, rules, False, texts)]}
            packet = gates(texts, 'stress')
            for variant in ('agree', 'shared'):
                value, = votes(model, counts, pair, packet, variant)
                errors[variant] += int(value is not None)
    if errors['shared']:
        raise ArithmeticError('shared witness accepted')
    return dict(pairs=len(WORDS)*2, false=errors, published=0)


def study(root):
    if any((root/p).exists() for p in ('relations.safetensors', 'sparse.vw')):
        raise ValueError('source still present')
    _, heads = dr.training.load(root, dr.PIN)
    _, policies = lab.teach.load(root, lab.PIN)
    roles, local, witnesses = lab.dm.load(root)
    base = dr.Reader(roles, local)
    head = heads['chosen']
    models = dict(local=dr.Guarded(base, dr.Veto()), prior=dr.Guarded(base, policies['chosen']),
                  chosen=head.install(base), full=heads['full'].install(base),
                  **{k: dr.Guarded(dr.Reader(roles, local, choice=v), head.rejection, head.solo)
                     for k, v in witnesses.items()})
    counts = lab.rule_table()
    result = run(models, counts, witnesses)
    result['stress'] = stress(models['chosen'], counts)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('--replay', action='store_true')
    args = parser.parse_args()
    lab.emit(args.out/'confirm.json', study(args.out), args.replay)
