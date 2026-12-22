"""PT11AI fixed demonstration/evaluation probe; import run from this module."""
import json
import numpy as np
from vibeweights.learning11ah import Methods
from vibeweights.methods11ai import ExampleMethod

# Indexed by the sorted IXMAS action labels [1,2,3,4,5,6,7,8,9,10,12].
GROUPS = {'flower': (0, 0, 1, 0, 1), 'film': (0, 0, 1, 1, 0, 0, 1, 0, 1, 1, 1)}
TABLES = {'xor': (0, 1, 1, 0), 'and': (0, 0, 0, 1), 'or': (0, 1, 1, 1)}
PHRASES = {'xor': ('pruefe anders', 'teste ungleich'),
           'and': ('pruefe gemeinsam', 'teste beide'),
           'or': ('pruefe mindestens', 'teste irgendeine')}
# Four evaluation sets are frozen before predictions or truth are provided.
CASES = (('bekannt', 'pruefe anders', 'xor'),
         ('umformuliert', 'bitte teste anders jetzt', 'xor'),
         ('neue_bedingung', 'bitte teste gemeinsam jetzt', 'and'),
         ('neue_komposition', 'bitte pruefe irgendeine jetzt', 'or'))
# A tiny executable branching graph, shared by every method and case.
GRAPH = {'start': ('links', 'rechts'), 'links': ('ziel_l',), 'rechts': ('ziel_r',)}


def demos():
    return [(phrase, a, b, TABLES[name][2*a+b])
            for name, phrases in PHRASES.items() for phrase in phrases
            for a in (0, 1) for b in (0, 1)]


def path(branch):
    if branch is None:
        return None
    node = GRAPH['start'][branch]
    return ('start', node, GRAPH[node][0])


def checked(source):
    if not isinstance(source, dict) or set(source) != set(GROUPS):
        raise ValueError('expected flower and film arrays')
    result = {}
    for key, size in (('flower', 80), ('film', 385)):
        arr = np.asarray(source[key])
        if arr.shape != (size,) or not np.issubdtype(arr.dtype, np.integer):
            raise ValueError(f'{key}: expected {size} integer class indices')
        if np.any(arr < 0) or np.any(arr >= len(GROUPS[key])):
            raise ValueError(f'{key}: class index out of range')
        result[key] = arr
    return result


def run(predictions, truth):
    """Run frozen demonstrations then evaluate against held-out class labels."""
    predictions, truth = checked(predictions), checked(truth)
    examples = demos()
    model = ExampleMethod().fit(examples)
    # PT11AH's reader receives the same commands, but its fixed pair operation
    # is XOR irrespective of wording. Repeated rows are collapsed by Methods.
    reader = Methods().fit([(phrase, ('both', 'path')) for phrase, _, _, _ in examples])
    totals = {}
    for case, phrase, name in CASES:
        target_table = TABLES[name]
        tables = {
            'beispiele': model.interpret(phrase),
            'schluessel': model.exact.get(phrase),
            'pt11ah': TABLES['xor'] if reader.choose(phrase, {'both', 'plan'}) else None,
        }
        results = {}
        for method, table in tables.items():
            count = dict(n=385, deutung=0, gruppen=0, zweig=0, weg=0, gesamt=0, enthaltung=0)
            for i in range(385):
                pred = tuple(GROUPS[k][int(predictions[k][i % len(predictions[k])])] for k in ('flower', 'film'))
                gold = tuple(GROUPS[k][int(truth[k][i % len(truth[k])])] for k in ('flower', 'film'))
                branch = model.branch(table, *pred)
                target = model.branch(target_table, *gold)
                meaning = table == target_table
                groups = pred == gold
                way = path(branch) == path(target)
                count['deutung'] += int(meaning)
                count['gruppen'] += int(groups)
                count['zweig'] += int(branch == target)
                count['weg'] += int(way)
                count['gesamt'] += int(meaning and groups and way)
                count['enthaltung'] += int(branch is None)
            results[method] = count
        totals[case] = results
    return {'lehrbeispiele': len(examples), 'faelle': totals}


if __name__ == '__main__':
    import sys
    data = json.load(sys.stdin)
    print(json.dumps(run(data['predictions'], data['truth']), ensure_ascii=False, separators=(',', ':')))
