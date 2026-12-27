"""PT11EI. End-to-end numerical questions with checked names and scoped observations."""
import argparse
from collections import Counter, defaultdict
from dataclasses import replace
from itertools import permutations
from pathlib import Path

import contexts11eh as eh
import paired11dw as dw
from vibeweights.incident11ei import combine, incident
from vibeweights.observe11ee import ObservationGate, Observations
from vibeweights.triad11du import parse

SCOPE, du = eh.SCOPE, eh.du


def inventory():
    for idx, label in enumerate(eh.LABELS):
        for cue, term in eh.data.BINDINGS[idx].items():
            for other in eh.data.TERMS:
                if term == other:
                    continue
                for a, b, c in permutations(du.NAMES):
                    left = f'with {a} as the {term} and {b} as the {other} '
                    right = f'with {b} as the {other} and {a} as the {term} '
                    for before in (True, False):
                        def ending(word):
                            return f'the {word} salutes {c}' if before else f'{c} comforts the {word}'
                        event = (a, 'salutes', c) if before else (c, 'comforts', a)
                        texts = (left+ending(cue), right+ending(term))
                        yield label, dw.Trial(idx, texts, event, b), a


def votes(duet, gate, counts, row):
    expert = du.dh.EventExpert(du.dh.INSTANCE, SCOPE, duet.reader.roles, counts,
                               du.dh.Book(SCOPE, {}), duet, gate)
    env = du.dh.Environment([expert], {})
    return tuple(du.dh.hypothesis(env, query) for query in row.questions())


def study(root):
    book, base, counts = eh.read(root), eh.ef.recipient(root), du.counts(root)
    stream = Observations(SCOPE, 'camera', ('independent',))
    results, blocked, paths = defaultdict(list), Counter(), Counter()
    for i, (world, row, actor) in enumerate(inventory()):
        context = eh.data.RESERVE[row.form][i % 5]
        if book.router.route(context)[0] != world:
            raise ArithmeticError('misclassified control')
        ref = f'joined.{i}'
        key = incident(book, SCOPE, ref, context)
        packet = dw.gates(row.texts, key)
        observed = stream.record(SCOPE, key, 1, row.event)
        gate = ObservationGate(packet['agree'], observed, stream.source)

        def vote(name, case=row, evidence=gate, reader=base):
            duet = combine(reader, book, ref, context, case.texts, evidence)
            values = votes(duet, evidence, counts, case)
            results[name].append(values)
            if name == 'clean':
                for text in case.texts:
                    event, route = duet.left.bound.model.infer(parse(text, du.NAMES))
                    if event != case.event:
                        raise ArithmeticError('alias or learned reader was bypassed')
                    paths[route] += 1
            return values

        def reject(name, **changes):
            kwargs = dict(base=base, book=book, reference=ref, context=context,
                          texts=row.texts, gate=gate)
            kwargs.update(changes)
            try:
                combine(**kwargs)
            except ValueError:
                blocked[name] += 1
                return
            raise ArithmeticError('bad packet reached observer: '+name)

        vote('clean')
        # One permutation per term/competitor/direction for the fault panel.
        if i % 12 >= 2:
            continue
        for kind in ('conflict', 'shared', 'removed', 'swapped', 'other'):
            reject(kind, gate=replace(gate, pair=packet[kind]))
        reject('reference', reference=ref+'.other')
        reject('same_world', context=context+' again')
        reject('other_world', context=eh.data.RESERVE[1-row.form][0])
        reject('ambiguous', context='stage football')
        reject('changed_text', texts=row.texts[::-1])
        reject('old_snapshot', book=book.record(SCOPE, world, 'a', book.cues[0], 2, None))
        reject('withdrawn', gate=replace(gate, observations=observed.record(SCOPE, key, 2, None)))
        reject('overlap', gate=replace(gate, observations=replace(observed, roots=('observation.a',))))
        vote('restored', evidence=replace(gate, pair=packet['restored']))
        vote('wrong_direction', evidence=replace(gate, observations=observed.record(
             SCOPE, key, 2, row.event[::-1])))
        vote('register_gap', reader=replace(base, registry=base.registry-{row.third}))

        def swap(text):
            return ' '.join({actor: row.third, row.third: actor}.get(t, t) for t in text.split())
        left, right = row.texts
        for name, pair in (
                ('negated_role', (left.replace('as the', 'not as the', 1), right)),
                ('negated_action', (left.replace(row.event[1], 'never '+row.event[1]), right)),
                ('extra_clause', (left+' and helps me', right)),
                ('unregistered', (left.replace(row.third, 'Unlisted'), right)),
                ('disagreement', (left, swap(right))),
                ('false_pair', (swap(left), swap(right)))):
            case = replace(row, texts=pair)
            evidence = replace(gate, pair=dw.gates(pair, key)['agree'])
            vote(name, case, evidence)
            if name == 'false_pair':
                # The sensor independently repeats the very same false statement.
                event = tuple(row.third if t == actor else t for t in row.event)
                faulty = stream.record(SCOPE, key, 1, event)
                vote('correlated', case, replace(evidence, observations=faulty))
    arms = {}
    for name, rows in results.items():
        stats = dw.tally(rows)
        if name in ('clean', 'restored'):
            ok = stats['complete'] == len(rows)
        elif name == 'correlated':
            ok = all(v in ((None, 0, None), (None, None, 0)) for v in rows)
        else:
            ok = all(v == (None,)*3 for v in rows)
        if not ok:
            raise ArithmeticError(f'unexpected host behavior {name} {stats}')
        arms[name] = dict(cases=len(rows), **stats)
    if paths != {'alias': 576, 'single': 576} or set(blocked.values()) != {96}:
        raise ArithmeticError(f'missing integration paths {paths}')
    return dict(schema='vw-ei-1', published=0, simulated=True, arms=arms, paths=dict(paths),
                rejected=dict(blocked), invocations=3*sum(map(len, results.values())))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('run', 'replay'))
    parser.add_argument('--out', required=True, type=Path)
    args = parser.parse_args()
    du.lab.emit(args.out/'joined.json', study(args.out), args.stage == 'replay')
