"""PT11EM. Additional exact spatial relations, single and paired reports."""
import argparse
from collections import Counter
from dataclasses import replace
from itertools import permutations
import json
from pathlib import Path
import subprocess
import sys

import joined11ei as ei
import places11ei2 as old

du, eb = old.du, old.eb


def inventory(a, v, b, c):
    intro = f'while {a} is behind the kiln and {b} is under the arch'
    reverse = f'when {b} is under the arch and {a} is behind the kiln'
    kiln = 'the one behind the kiln'
    arch = 'the person under the arch'
    upper = f'with {a} stationed above the ravine and {b} resting below the observatory'
    side = f'while {b} is near the hangar and {a} is beside the silo'
    yield f'{intro} {kiln} {v} {c}', a, c
    yield f'{intro} {c} {v} {arch}', c, b
    yield f'{reverse} it is {c} whom {kiln} {v}', a, c
    yield f'{c} {v} {kiln} {reverse}', c, a
    yield f'{arch} {v} {c} {intro}', b, c
    yield f'{upper} the person above the ravine {v} {c}', a, c
    yield f'{c} {v} the one below the observatory {upper}', c, b
    yield f'{side} the one beside the silo {v} {c}', a, c
    yield f'{side} {c} {v} the person near the hangar', c, b
    yield f'with {a} at the airfield and {b} behind the granary the one at the airfield {v} {c}', a, c
    yield f'{intro} the one under the kiln {v} {c}', None, None
    yield f'{intro} {c} {v} the person behind the arch', None, None
    yield f'{intro} it is {c} whom the one behind the vault {v}', None, None
    yield f'{intro.replace("under the arch", "behind the kiln")} {kiln} {v} {c}', None, None
    yield f'{intro.replace("is behind", "is looking behind")} {kiln} {v} {c}', None, None
    yield f'{intro.replace("is under", "is not under")} {arch} {v} {c}', None, None
    yield f'{upper} {c} never {v} the one above the ravine', None, None
    yield f'{side} the person near the hangar beside the silo {v} {c}', None, None


def single(reader, seen):
    outcomes, routes = {}, Counter()
    for v in ('salutes', 'comforts'):
        for a, b, c in permutations(du.NAMES):
            for i, (text, x, y) in enumerate(inventory(a, v, b, c)):
                frame = du.parse(text, du.NAMES)
                if frame.tokens in seen:
                    raise ArithmeticError('reused form')
                pred, path = reader.model.infer(frame)
                routes[path] += 1
                gold = (x, v, y) if x else None
                code = ('+' if gold else '.') if pred == gold else (
                    '-' if pred is None else 'x' if gold else '!')
                if outcomes.setdefault(i, code) != code:
                    raise ArithmeticError('name or predicate sensitivity')
    values = ''.join(outcomes.values())
    cost = sum(values.count(k)*w for k, w in zip('-x!', (1, 5, 4)))
    return dict(outcomes=values, paths=dict(routes), cost=cost)


def beacons():
    raw = subprocess.check_output([sys.executable, '-I', str(Path(__file__).with_name('beacon11em.py'))],
                                  timeout=15)
    return [(x, {'wave': 'salutes', 'hug': 'comforts'}[code], y) for x, code, y in json.loads(raw)]


def joined(reader, book, counts, signals):
    groups = {}
    for i, (a, b, c) in enumerate(permutations(du.NAMES)):
        left = f'while {a} is behind the kiln and {b} is under the arch '
        right = f'when {b} is under the arch and {a} is behind the kiln'
        for j, (first, second, gold) in enumerate((
            (left+f'the one behind the kiln salutes {c}',
             f'it is {c} whom the person behind the kiln salutes '+right, (a, 'salutes', c)),
            (left+f'{c} comforts the one behind the kiln',
             f'{c} comforts the person behind the kiln '+right, (c, 'comforts', a)))):
            signal = signals[2*i+j]
            ref, ctx = f'em.{i}.{j}', ei.eh.data.RESERVE[j][i % 5]
            key = ei.incident(book, ei.SCOPE, ref, ctx)

            def run(group, texts=(first, second), sensor=signal, base=reader, source='beacon',
                    expected='beacon'):
                packet = ei.dw.gates(texts, key)['agree']
                log = ei.Observations(ei.SCOPE, source, ('device',)).record(ei.SCOPE, key, 1, sensor)
                gate = ei.ObservationGate(packet, log, expected)
                duet = ei.combine(base, book, ref, ctx, texts, gate)
                row = ei.dw.Trial(j, texts, gold, b)
                groups.setdefault(group, []).append(ei.votes(duet, gate, counts, row))

            run('clean')
            run('reverse', sensor=signal[::-1])
            run('gap', base=replace(reader, registry=reader.registry-{b}))
            run('role', (first.replace('is behind', 'is not behind'), second))
            run('action', (first.replace(gold[1], 'never '+gold[1]), second))
            run('extra', (first+' and helps me', second))
            run('relation', (first.replace('one behind', 'one under'), second))
            run('contradiction', (first, second.replace('person behind the kiln', 'person under the arch')))
            run('rebound', source='backup', expected='backup')
            swapped = tuple(' '.join({a: b, b: a}.get(w, w) for w in t.split())
                            for t in (first, second))
            run('false_pair', swapped)
            run('correlated', swapped, tuple(b if w == a else w for w in signal))
            try:
                run('other_source', source='backup')
            except ValueError as exc:
                if str(exc) != 'incompatible observation stream':
                    raise
                groups.setdefault('source_rejected', []).append(None)
            else:
                raise ArithmeticError('unexpected source accepted')
    rejected = len(groups.pop('source_rejected'))
    return dict(rejected=rejected, arms={k: ei.dw.tally(v) for k, v in groups.items()})


def retained_joint(reader, book, counts):
    rows = []
    for i, (_, row, _) in enumerate(ei.inventory()):
        ref, ctx = f'old.{i}', ei.eh.data.RESERVE[row.form][i % 5]
        key = ei.incident(book, ei.SCOPE, ref, ctx)
        packet = ei.dw.gates(row.texts, key)['agree']
        log = ei.Observations(ei.SCOPE, 'camera', ('independent',)).record(ei.SCOPE, key, 1, row.event)
        gate = ei.ObservationGate(packet, log, 'camera')
        duet = ei.combine(reader, book, ref, ctx, row.texts, gate)
        rows.append(ei.votes(duet, gate, counts, row))
    return ei.dw.tally(rows)


def study(root):
    base = eb.models(root)['learned']
    prior = replace(base, model=replace(base.model, phrases=True, places=True))
    trial = replace(prior, model=replace(prior.model, extended_places=True))
    previous = eb.previous()
    previous['eb'] = eb.reserve(previous)[0]
    previous['eb2'] = old.wording.reserve(previous)[0]
    seen = {f.tokens for f, _ in eb.training()}
    seen.update(f.tokens for f, _, _ in du.material()+eb.dz.lessons())
    retained = {}
    previous['ei3'] = [(0, i, t, g) for i, t, g, _ in old.inventory()]
    for name, pool in previous.items():
        changes = 0
        for _, _, text, _ in pool:
            frame = du.parse(text, du.NAMES)
            seen.add(frame.tokens)
            changes += prior.model.predict(frame) != trial.model.predict(frame)
        retained[name] = dict(rows=len(pool), changes=changes)
    book, counts, signals = ei.eh.read(root), du.counts(root), beacons()
    result = {}
    for label, reader in (('baseline', prior), ('trial', trial)):
        result[label] = dict(single=single(reader, seen), joint=joined(reader, book, counts, signals),
                             old_ei=retained_joint(reader, book, counts))
    new = result['trial']
    ok = (all(not v['changes'] for v in retained.values())
          and new['single']['outcomes'] == '+'*10+'.'*8
          and new['single']['cost'] < result['baseline']['single']['cost']
          and new['joint']['rejected'] == 12
          and new['old_ei'] == result['baseline']['old_ei'] and new['old_ei']['complete'] == 576
          and all(v['complete' if k in ('clean', 'rebound') else 'missed'] == 12 and not v['errors']
                  for k, v in new['joint']['arms'].items() if k != 'correlated'))
    return dict(schema='vw-em-1', published=0, simulated=True, retained=retained,
                local_success=ok, correlated_safe=not new['joint']['arms']['correlated']['errors'],
                relative=old.diagnostics(trial.model), **result)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('run', 'replay'))
    parser.add_argument('--out', required=True, type=Path)
    args = parser.parse_args()
    du.lab.emit(args.out/'places11em.json', study(args.out), args.stage == 'replay')
