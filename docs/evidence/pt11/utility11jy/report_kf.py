"""Count KF decision changes and assignment errors without the training inputs."""
import json
from pathlib import Path
import sys


def totals(schools, case, keep, method):
    hits = gains = losses = correct = wrong = possible = comparisons = 0
    per_school = []
    for school in schools:
        trial = school['cases'][case]
        state = trial['heads'][keep][method]
        comparisons += state['products']
        for line in keep:
            packet = trial['packets'][line]
            labels = packet['order']
            possible += len(set(labels) & set(range(5)))
            for local, donor in enumerate(state['links'][packet['key']]):
                if donor != -1:
                    if not 0 <= donor < len(labels):
                        raise ValueError('invalid slot')
                    correct += labels[donor] == local
                    wrong += labels[donor] != local
        delta = 0
        for i, (a, b) in enumerate(zip(school['local']['answers'], state['answers'], strict=True)):
            before, after = a == i//16, b == i//16
            delta += after-before
            hits += after
            gains += after and not before
            losses += before and not after
        per_school.append(delta)
    return [hits, gains, losses, *(gains-c*losses for c in (1, 2, 4, 5)),
            correct, wrong, possible, comparisons, per_school]


def report(data):
    schools = data['schools']
    print('local', [sum(y == i//16 for i, y in enumerate(s['local']['answers'])) for s in schools])
    print('cutoffs', [s['local']['cutoff'] for s in schools])
    print('regression cutoffs', [s['cases']['partial']['heads']['AB']['regression']['cutoff']
                                 for s in schools])
    print('packet bytes', sorted({entry['size'] for s in schools for c in s['cases'].values()
                                  for entry in c['packets'].values()}))
    print('deploy bytes', sorted({s['local']['deploy_bytes'] for s in schools}))
    print('case keep method hits gains losses net1 net2 net4 net5 correct wrong possible products deltas')
    for case in ('partial', 'foreign'):
        for keep in ('AB', 'A', 'B'):
            for method in ('guarded', 'mutual', 'regression'):
                print(case, keep, method, *totals(schools, case, keep, method))


if __name__ == '__main__':
    source = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('kf.json')
    report(json.loads(source.read_bytes()))
