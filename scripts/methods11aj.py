"""PT11AJ relation-composition probe. No media loading or external calls."""
import json
import numpy as np
from vibeweights.methods11ai import ExampleMethod
from vibeweights.methods11aj import Composed, Neural, Nonlinear, lesson

GROUPS = {'flower': (0, 0, 1, 0, 1), 'film': (0, 0, 1, 1, 0, 0, 1, 0, 1, 1, 1)}
# Full negated relation families are excluded from lessons, including synonyms.
CASES = (('nand', 'umgekehrt beide', (1, 1, 1, 0)),
         ('nor', 'umgekehrt irgendeine', (1, 0, 0, 0)),
         ('xnor', 'umgekehrt ungleich', (1, 0, 0, 1)),
         ('gegenbeispiel', 'beide', (0, 0, 0, 1)),
         ('unbekannt', 'unbekannt', None),
         ('widerspruch', 'beide ungleich', None))
GRAPH = (('start', 'links', 'ziel_l'), ('start', 'rechts', 'ziel_r'))


def checked(data):
    if not isinstance(data, dict) or set(data) != set(GROUPS):
        raise ValueError('expected flower and film arrays')
    out = {}
    for key in GROUPS:
        a = np.asarray(data[key])
        if a.ndim != 1 or len(a) < 40 or not np.issubdtype(a.dtype, np.integer):
            raise ValueError(f'{key}: expected at least 40 integer indices')
        if np.any(a < 0) or np.any(a >= len(GROUPS[key])):
            raise ValueError(f'{key}: class index out of range')
        out[key] = a
    return out


def run(predictions, truth, seed):
    predictions, truth = checked(predictions), checked(truth)
    if any(len(predictions[k]) != len(truth[k]) for k in GROUPS):
        raise ValueError('prediction and truth lengths must match')
    rows = lesson()
    models = {'vorschlag': Composed().fit(rows), 'tabelle': ExampleMethod().fit(rows),
              'neural': Neural().fit(rows, seed), 'nonlinear': Nonlinear().fit(rows, seed)}
    n = len(truth['film'])
    results = {}
    for name, phrase, target in CASES:
        results[name] = {}
        for label, model in models.items():
            table = model.interpret(phrase)
            counts = dict(deutung=int(table == target), n=n, gruppen=0, weg=0, gesamt=0, enthaltung=0)
            for i in range(n):
                p = tuple(GROUPS[k][int(predictions[k][i % len(predictions[k])])] for k in GROUPS)
                t = tuple(GROUPS[k][int(truth[k][i % len(truth[k])])] for k in GROUPS)
                branch = None if table is None else table[2*p[0]+p[1]]
                answer = None if target is None else target[2*t[0]+t[1]]
                counts['gruppen'] += int(p == t)
                # Abstention is scored separately, never as an executed path.
                path = branch is not None and answer is not None and GRAPH[branch] == GRAPH[answer]
                counts['weg'] += int(path)
                counts['gesamt'] += int(table == target and p == t and path)
                counts['enthaltung'] += int(branch is None)
            results[name][label] = counts
    return {'unterricht': len(rows), 'parameter': 44, 'faelle': results}


if __name__ == '__main__':
    import sys
    data = json.load(sys.stdin)
    print(json.dumps(run(data['predictions'], data['truth'], data['seed']), ensure_ascii=False, separators=(',', ':')))
