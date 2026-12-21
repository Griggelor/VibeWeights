"""Independently replay every PT11N checkpoint on the frozen exam.

Usage: PYTHONPATH=src python tests/replay11n.py REPORT RECORD_DIRECTORY
This validates forward passes and report receipts, not the training history.
"""

import hashlib
import json
import math
from pathlib import Path
import sys

from vibeweights.curriculum11n import features, items, vocabulary

ARMS = ('active', 'linked', 'subject', 'mixed', 'random', 'flat', 'blind')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def stamp(value):
    encoded = json.dumps(value, sort_keys=True, separators=(',', ':'),
                         ensure_ascii=True, allow_nan=False).encode('utf-8')
    return hashlib.sha256(encoded).hexdigest()


def head_probability(head, raw):
    values = {}
    for key in sorted(raw):
        value = float(raw[key])
        if math.isfinite(value) and value:
            values[key] = value / (1.0 + abs(value))
    selected = head['selected']
    activations = []
    if selected:
        for unit in head['units']:
            parent = unit['parent']
            require(-1 <= parent < len(activations), 'invalid unit dependency')
            previous = activations[parent] if parent >= 0 else 0.0
            activations.append(math.tanh(unit['direction'] * values.get(unit['feature'], 0.0)
                                         + 0.7 * previous))
    model = head['methods'][selected]
    total = model['bias']
    for key, value in values.items():
        total += model['weights'].get(key, 0.0) * value
    # JSON key ordering is lexicographic; the restored runtime sorts unit indices numerically.
    for index in sorted(model['unit_weights'], key=int):
        total += model['unit_weights'][index] * activations[int(index)]
    total = max(-40.0, min(40.0, total))
    return 1.0 / (1.0 + math.exp(-total))


def rule_prediction(method, x, neural):
    selected = method['selected']
    if selected is None:
        return neural
    values = []
    for rule in method['rules'][:selected + 1]:
        op, first, second = rule['expr']
        def operand(arg):
            if isinstance(arg, int):
                require(0 <= arg < len(values), 'invalid rule dependency')
                return values[arg]
            return x.get(arg, 0.0)
        a, b = operand(first), operand(second)
        if a is None or b is None:
            values.append(None)
            continue
        if op == 'add':
            value = a + b
        elif op == 'sub':
            value = a - b
        elif op == 'mul':
            value = a * b
        elif op == 'distance':
            value = abs(a - b)
        elif op == 'magnitude':
            value = abs(a + b)
        else:
            raise ValueError('unknown rule operation')
        values.append(value if math.isfinite(value) else None)
    value = values[selected]
    if value is None:
        return neural
    rule = method['rules'][selected]
    return int(value <= rule['cut']) ^ (1 - rule['left'])


def forecast(state, raw):
    x = dict(raw)
    if state['arm'] == 'blind':
        x = {k: v for k, v in x.items() if not k.startswith('meaning_')}
    signal = (x['number_0'], x['number_1'], x.get('meaning_0', 0.0), 1.0)
    for k, row in enumerate(state['projection']):
        require(len(row) == len(signal), 'bad projection dimensions')
        x[f'core:{k}'] = math.tanh(sum(a*b for a, b in zip(row, signal, strict=True)))
    p, q = (head_probability(head, x) for head in state['heads'])
    inputs = ({**x, 'peer': 2*q-1}, {**x, 'peer': 2*p-1})
    neural = [head_probability(head, entry) for head, entry in zip(state['heads'], inputs, strict=True)]
    prediction = [rule_prediction(method, entry, prob)
                  for method, entry, prob in zip(state['methods'], inputs, neural, strict=True)]
    return prediction, neural


def check_report(report, folder):
    require(report['protocol'] == 'pt11n-v1', 'incorrect protocol')
    rows = report['rows']
    require([row['seed'] for row in rows] == list(range(1701, 1717)),
            'duplicate, missing, or unexpected seeds')
    checked_states = checked_cases = 0
    for row in rows:
        seed = row['seed']
        data = [items(seed, family, 'exam', 64 if family < 4 else 128) for family in range(5)]
        require(stamp(data) == row['exam'], f'{seed}: exam receipt mismatch')
        require(set(row['arms']) == set(ARMS), f'{seed}: incomplete arms')
        expected_meanings = vocabulary(seed)
        # Inputs are constructed independently of the checkpoint and cached only within the audit.
        inputs = [[(features(text, expected_meanings), y, z) for text, y, z in tasks] for tasks in data]
        require(all(x is not None for family in inputs for x, _, _ in family), 'unknown exam word')
        for arm in ARMS:
            branch = row['arms'][arm]
            phases = branch['phases']
            require(len(phases) == 4, f'{seed}/{arm}: incomplete phases')
            previous = None
            for phase, record in enumerate(phases):
                path = folder / f'{seed}-{arm}-{phase}.json'
                state = json.loads(path.read_text(encoding='utf-8'))
                prefix = f'{seed}/{arm}/{phase}'
                require(stamp(state) == record['receipt'], f'{prefix}: checkpoint receipt mismatch')
                require(state['version'] == report['protocol'] and state['arm'] == arm and
                        state['identity'] == branch['stream'] and state['parent'] == row['parent'],
                        f'{prefix}: checkpoint identity mismatch')
                require(state['meanings'] == expected_meanings and not state['pending'] and
                        len(state['heads']) == len(state['methods']) == 2 and
                        len(state['timeline']) == phase + 1 and state['used'] == 275*(phase+1),
                        f'{prefix}: checkpoint state mismatch')
                require(record['n'] == 250*(phase+1) and record['facts'] == len(expected_meanings)
                        and record['choices'] == state['timeline'][-1]['choices']
                        and record['delayed'] == state['timeline'][-1]['deferred'],
                        f'{prefix}: phase evidence mismatch')
                if arm == 'active':
                    path = folder / f'{seed}-revised-{phase}.json'
                    revised = json.loads(path.read_text(encoding='utf-8'))
                    require(stamp(revised) == record['revision'] != record['receipt'] and
                            revised['parent'] == state['parent'] and revised['identity'] == state['identity']
                            and revised['used'] == state['used'] - 1 and not revised['pending'] and
                            revised['timeline'][:-1] == state['timeline'][:-1] and
                            revised['timeline'][-1]['omit'] == 1, 'wrong withdrawal evidence')
                scored, current = [], []
                for family, tasks in enumerate(inputs):
                    a, b = [0]*4, [0]*4
                    joint = normal = 0
                    flags = []
                    for raw, y, z in tasks:
                        predicted, neural = forecast(state, raw)
                        first, second = (int(p >= 0.5) for p in predicted)
                        a[2*y + first] += 1
                        b[2*z + second] += 1
                        correct = (first, second) == (y, z)
                        flags.append(correct)
                        joint += correct
                        normal += tuple(int(p >= 0.5) for p in neural) == (y, z)
                    lost = sum(was and not now for was, now in zip(previous[family], flags, strict=True)) if previous else 0
                    scored.append(dict(a=a, b=b, joint=joint, neural=normal, lost=lost))
                    current.append(flags)
                require(scored == record['exam'], f'{prefix}: exam mismatch: {scored} != {record["exam"]}')
                previous = current
                checked_states += 1
                checked_cases += sum(map(len, inputs))
        print(f'geprüft: Seed {seed}, {checked_states} Zustände, {checked_cases} Fälle', flush=True)
    comparisons = {}
    for pair in ('active-linked', 'active-random', 'active-flat', 'active-blind',
                 'linked-subject', 'linked-mixed'):
        first, second = pair.split('-')
        differences = [row['arms'][first]['phases'][-1]['exam'][4]['joint']
                       - row['arms'][second]['phases'][-1]['exam'][4]['joint'] for row in rows]
        delta, wins = sum(differences), sum(value > 0 for value in differences)
        comparisons[pair] = dict(delta=delta, wins=wins, passed=delta > 0 and wins >= 9)
    require(report['comparisons'] == comparisons, 'comparison summary mismatch')
    require(checked_states == 448 and checked_cases == 172032, 'incomplete replay')
    return checked_states, checked_cases


def main():
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    report = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
    states, cases = check_report(report, Path(sys.argv[2]))
    print(f'OK: {states} Zustände, {cases} Fälle, {cases*2} Entscheidungen')


if __name__ == '__main__':
    main()
