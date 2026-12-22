"""Recompute Open outcomes from sealed numerical programs without the learning engine."""
from hashlib import sha256
import json
from operator import add, mul, sub
from pathlib import Path
import sys

from oracle11o import parse
from vibeweights.curriculum11n import vocabulary

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'scripts'))
from tasks11o import training, panels


def stamp(data):
    raw = json.dumps(data, sort_keys=True, separators=(',', ':'), allow_nan=False)
    return sha256(raw.encode()).hexdigest()


def predict(model, policy, parsed, words, drop=None):
    """Use a backwards scan over the event log instead of a mutable register store."""
    initial, actions, target, goal = parsed
    key, reads, store = policy
    log = []

    def lookup(name, side):
        if key != 'none' and reads in ('both', side):
            for source, dest, value in reversed(log):
                if key == 'last' or name == (source if key == 'left' else dest):
                    return value
        return initial[name]

    def value(index):
        if index == drop:
            return 0
        node = model['nodes'][index]
        if node['op'] == 'input':
            return vector[node['a']]
        return {'+': add, '-': sub, '*': mul}[node['op']](value(node['a']), value(node['b']))

    for j, (source, threshold, verb, size, dest) in enumerate(actions):
        old = lookup(dest, 'right')
        vector = [lookup(source, 'left'), threshold, old, words[verb], size]
        a, b, op = model['guard']
        bit = int(vector[a] >= vector[b] if op == '>=' else vector[a] > vector[b])
        if j == 0:
            first = bit
        result = value(model['effects'][bit])
        log.append((source, dest, {'value': result, 'trigger': bit, 'change': result-old}[store]))
    return int(result >= goal), first


def audit(folder):
    data = ROOT/'docs/evidence/pt11'
    report = json.loads((data/'transfer11o.json').read_text(encoding='utf-8'))
    parents = json.loads((data/'curriculum11n.json').read_text(encoding='utf-8'))['rows']
    assert [r['seed'] for r in report['rows']] == [*range(1801, 1817), *range(1821, 1837)]
    count = 0
    for i, row in enumerate(report['rows']):
        seed = row['seed']
        words = vocabulary(1701+i % 16)
        lessons, exam = training(seed, words), panels(seed, words)
        assert row['parent'] == parents[i % 16]['arms']['active']['phases'][-1]['receipt']
        assert row['stream'] == stamp(['pt11o-v1', seed, row['parent'], lessons])
        assert stamp(exam) == row['exam'] and len(row['phases']) == 4
        for j, entry in enumerate(row['phases']):
            for tag, field in [('revised', 'revision'), ('normal', 'receipt')]:
                path = folder/f'{seed}-{j}-{tag}.json'
                state = json.loads(path.read_text(encoding='utf-8'))
                assert stamp(state) == entry[field] and state['origin'] == row['parent']
                assert state['identity'] == row['stream'] and len(state['journal']) == j+1
                child = json.loads(state['child'])
                assert stamp(child) == state['receipt'] and child['meanings'] == words
                assert child['used'] == 1100 + 96*(j+1) - int(tag == 'revised')
                for k, item in enumerate(state['journal']):
                    omit = 1 if k == j and tag == 'revised' else None
                    assert item['omit'] == omit
                    assert item['events'] == stamp([r for t, r in enumerate(lessons[k]) if t != omit])
            route = state['open']
            model = route['model']
            scores = route['scores']
            assert scores == entry['routes'] and entry['old'] == 1024
            assert entry['abstain'] == [True, True] and entry['facts'] == 12
            policy = report['policies'][scores.index(max(scores))]
            for kind, cases in exam.items():
                target = entry['scores']['open'][kind]
                if kind in ('flip', 'stable'):
                    correct = sum(all(predict(model, policy, parse(t), words)[0] == y
                                      for t, y, b in pair) for pair in cases)
                    assert target == correct
                else:
                    values = [(predict(model, policy, parse(t), words), (a, b)) for t, a, b in cases]
                    assert target == [sum(x[z] == y[z] for x, y in values) for z in (0, 1)] + [
                        sum(x == y for x, y in values)]
                    count += len(values)
        for removed in entry['trace']['removed']:
            trials = [(parse(t), (a, b)) for k in ('cycle', 'merge') for t, a, b in exam[k]]
            guesses = [predict(model, policy, p, words, removed['node']) for p, _ in trials]
            assert removed['joint'] == sum(x == y for x, (_, y) in zip(guesses, trials))
            assert removed['changed'] == sum(x != predict(model, policy, p, words)
                                             for x, (p, _) in zip(guesses, trials))
    assert count == 40960
    print(f'Checked {count} regular cases, 128 course snapshots and 128 withdrawals')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('replay requires assertions')
    audit(Path(sys.argv[1]))
