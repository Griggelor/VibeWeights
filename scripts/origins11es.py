"""PT11ES. Trace injected assignment errors through EM and the EI host."""
import argparse
from collections import Counter, defaultdict
from dataclasses import replace
from itertools import permutations
import json
from pathlib import Path
import subprocess
import sys

import places11em as em
from vibeweights.concord11ds import PairGate
from vibeweights.corroborate11dn import Ledger
from vibeweights.origins11es import ancestry


ei = em.ei
REPORTS = ('first', 'second')


def contacts():
    raw = subprocess.check_output([sys.executable, '-I', str(Path(__file__).with_name('contacts11es.py'))],
                                  timeout=15)
    names = ('Nina', 'Paul', 'Zoe')
    result = {}
    for slot, pulse, x, y, u, v in json.loads(raw):
        if (type(slot) is not int or slot not in range(6)
                or type(pulse) is not int or pulse not in (1, 2)):
            raise ValueError('bad contact index')
        verb = {1: 'salutes', 2: 'comforts'}[pulse]
        key = slot, pulse-1
        if key in result or any(type(i) is not int or i not in range(3) for i in (x, y, u, v)):
            raise ValueError('bad contact')
        result[key] = (names[x], verb, names[y]), (names[u], verb, names[v])
    if set(result) != {(i, j) for i in range(6) for j in range(2)}:
        raise ValueError('incomplete contact log')
    return result


def check_contacts(signal, miswired, gold, shared_error):
    if signal != gold:
        raise ArithmeticError('contact schedule drift')
    if miswired != shared_error:
        raise ArithmeticError('missing matching contact fault')


def graph(shared=(), source='contact'):
    # Separate relay names mask the shared mapping from a direct-parent check.
    edges = {'mapping': (), 'export': ('mapping',)}
    for channel in (*REPORTS, source):
        relay, local = channel+'.relay', channel+'.local'
        edges[channel] = (relay,)
        edges[relay] = (local, 'export') if channel in shared else (local,)
        edges[local] = ()
    return edges


def evidence(key, texts, signal, parents, source='contact'):
    origins = ancestry(parents, (*REPORTS, source))
    ledger = Ledger(ei.SCOPE, origins)
    pair = PairGate(ledger, REPORTS, key)
    for name in REPORTS:
        ledger = ledger.tell(ei.SCOPE, name, pair.key(texts), True, 1)
    stream = ei.Observations(ei.SCOPE, source, origins[source]).record(ei.SCOPE, key, 1, signal)
    return ei.ObservationGate(replace(pair, ledger=ledger), stream, source)


def forms(a, b, c, j):
    # Same two EM controls, followed by new locations, syntax and negatives.
    left = f'while {a} is behind the kiln and {b} is under the arch '
    right = f'when {b} is under the arch and {a} is behind the kiln'
    old = ((left+f'the one behind the kiln salutes {c}',
            f'it is {c} whom the person behind the kiln salutes '+right),
           (left+f'{c} comforts the one behind the kiln',
            f'{c} comforts the person behind the kiln '+right))[j]
    intro = f'when {a} is seated beside the viaduct and {b} is waiting below the belfry'
    ending = f'while {b} is posted below the belfry and {a} is standing beside the viaduct'
    role = 'the person beside the viaduct'
    verb = ('salutes', 'comforts')[j]
    clause = (f'{role} {verb} {c}', f'{c} {verb} {role}')[j]
    clean = (intro+' '+clause, clause.replace('person', 'one')+' '+ending)
    yield 'em', old
    yield 'new', clean
    for side, text in enumerate(clean):
        variants = {
            'relation': text.replace('beside', 'above', 1),
            'location_negation': text.replace(f'{a} is', f'{a} is not'),
            'action_negation': text.replace(verb, 'never '+verb),
            'multiple_actions': text.replace(verb, verb+' and then helps'),
        }
        for kind, changed in variants.items():
            if changed == text:
                raise ArithmeticError('ineffective intervention')
            yield f'{kind}_{side}', (clean[0], changed) if side else (changed, clean[1])


def local_checks(arms):
    """Distinguish a missing answer from an early graph or EI rejection."""
    blocked = {
        'pair': ('clean_shared', 'all_shared', 'shared_reports', 'hidden_mapping'),
        'observation': ('shared_first_sensor', 'shared_second_sensor', 'renamed_sensor'),
        'graph': ('dangling',),
    }
    reasons = {'relation': 'uncertain', 'location_negation': 'operator',
               'action_negation': 'operator', 'multiple_actions': 'invalid'}
    language = {f'{kind}_{side}': reason for kind, reason in reasons.items() for side in range(2)}
    return (all(arms[k]['complete'] == 12 and arms[k]['intake'] == {'named': 24}
                for k in ('clean', 'new'))
            and all(arms[k]['abstained'] == 12 for k in ('independent_contact', 'miswired_only'))
            and all(arms[k]['abstained'] == 12 and arms[k]['intake'] == {'named': 12, reason: 12}
                    for k, reason in language.items())
            and all(arms[k]['rejected'] == {cause: 12}
                    for cause, labels in blocked.items() for k in labels))


def study(host):
    base = em.eb.models(host)['learned']
    reader = replace(base, model=replace(base.model, phrases=True, places=True, extended_places=True))
    book, counts = ei.eh.read(host), em.du.counts(host)
    baseline = em.joined(reader, book, counts, em.beacons())['arms']
    if baseline['correlated']['false_pair'] != 12 or baseline['clean']['complete'] != 12:
        raise ArithmeticError('EM reference drift')
    observed = contacts()
    rows, rejected, routes = defaultdict(list), defaultdict(Counter), defaultdict(Counter)
    all_channels = (*REPORTS, 'contact')
    independent = graph()
    full = graph(all_channels)
    dangling = dict(full)
    del dangling['mapping']
    concealed = dict(full, export=())
    # Concealing only the remote root still leaves the common export visible.
    omitted = {k: (v[0],) if k.endswith('.relay') else v for k, v in full.items()}

    for i, (a, b, c) in enumerate(permutations(em.du.NAMES)):
        for j, gold in enumerate(((a, 'salutes', c), (c, 'comforts', a))):
            signal, miswired = observed[i, j]
            ref, ctx = f'em.{i}.{j}', ei.eh.data.RESERVE[j][i % 5]
            key = ei.incident(book, ei.SCOPE, ref, ctx)
            shared_error = tuple(b if w == a else w for w in gold)
            check_contacts(signal, miswired, gold, shared_error)

            def score(label, texts, event=signal, parents=independent, source='contact'):
                try:
                    gate = evidence(key, texts, event, parents, source)
                except ValueError as exc:
                    if parents is not dangling or str(exc) != 'duplicate, missing or excessive dependencies':
                        raise
                    rejected[label]['graph'] += 1
                    return
                try:
                    duet = ei.combine(reader, book, ref, ctx, texts, gate)
                except ValueError as exc:
                    if gate.accepts(texts) or str(exc) != 'incompatible or unconfirmed report pair':
                        raise
                    rejected[label]['observation' if gate.pair.accepts(texts) else 'pair'] += 1
                    return
                case = ei.dw.Trial(j, texts, gold, b)
                rows[label].append(ei.votes(duet, gate, counts, case))
                for intake, text in zip((duet.left, duet.right), texts, strict=True):
                    routes[label][intake.route(text, tuple(sorted((gold[0], gold[2]))))[1]] += 1

            variants = dict(forms(a, b, c, j))
            original = variants.pop('em')
            swapped = tuple(' '.join({a: b, b: a}.get(w, w) for w in t.split()) for t in original)
            score('clean', original)
            score('clean_shared', original, signal, full)
            score('all_shared', swapped, shared_error, full)
            score('shared_reports', swapped, signal, graph(REPORTS))
            score('shared_first_sensor', swapped, shared_error, graph(('first', 'contact')))
            score('shared_second_sensor', swapped, shared_error, graph(('second', 'contact')))
            score('renamed_sensor', swapped, shared_error, graph(('first', 'backup'), 'backup'), 'backup')
            score('dangling', swapped, shared_error, dangling)
            score('hidden_mapping', swapped, shared_error, concealed)
            score('hidden_edges', swapped, shared_error, omitted)
            score('false_origins', swapped, shared_error, graph(source='replacement'), 'replacement')
            score('independent_contact', swapped)
            score('miswired_only', original, miswired)
            score('miswired_matching', swapped, miswired)
            for label, texts in variants.items():
                score(label, texts)

    arms = {}
    for name in sorted(set(rows) | set(rejected)):
        answers = rows[name]
        if len(answers) + rejected[name].total() != 12:
            raise ArithmeticError('incomplete arm')
        arms[name] = dict(rejected=dict(rejected[name]), voted=len(answers),
                          abstained=answers.count((None,)*3), intake=dict(routes[name]),
                          **ei.dw.tally(answers))
    for label, reference in [('clean', 'clean'), ('hidden_edges', 'correlated'),
                             ('independent_contact', 'false_pair')]:
        if arms[label]['pin'] != baseline[reference]['pin']:
            raise ArithmeticError('changed EM answers')
    return dict(schema='vw-es-1', published=0, simulated=True, arms=arms,
                baseline={k: baseline[k] for k in ('clean', 'correlated', 'false_pair')},
                invocations=3*sum(map(len, rows.values())),
                local_success=local_checks(arms),
                correlated_safe=all(not arms[k]['errors'] for k in
                                    ('hidden_edges', 'false_origins', 'miswired_matching')))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('run', 'replay'))
    parser.add_argument('--host', required=True, type=Path)
    parser.add_argument('--out', required=True, type=Path)
    args = parser.parse_args()
    em.du.lab.emit(args.out/'origins11es.json', study(args.host), args.stage == 'replay')
