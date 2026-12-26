"""Independent text replay of the discounted arm, without cached outcomes or restart."""
import json
import random

from study11bc import OUT, parent
from vibeweights.practice11bl import Practice
from vibeweights.questions11bc import read_policy


def task(family, value, world):
    if family == 'fahrt':
        text = f'Fahrt zeit {value} s'
        facts = ({'tempo': '2 m/s', 'halt': '0 s'},
                 {'tempo': '0 m/s', 'halt': 'nie'})
        decisive = ('halt', 'tempo')
    else:
        text = f'Versand Warenwert {value} €'
        facts = ({'porto': '0 €', 'freigrenze': f'{value + 1} €'},
                 {'porto': '5 €', 'freigrenze': f'{value} €'})
        decisive = ('porto', 'freigrenze')
    return text, facts[world], decisive[world]


def run():
    _, lesson, anchor = parent()
    weights = read_policy(OUT / 'policy.json', anchor)
    results = {}
    for family, limit in [('fahrt', 20), ('versand', 98)]:
        runs = []
        for seed in range(16):
            stream = random.Random(73100 + seed)
            learner = Practice(anchor, lesson['reader'], weights, seed=60030 + seed)
            hits = [0, 0]
            for phase in range(2):
                for i in range(64):
                    value = stream.choice(range(phase + 1, limit + 1, 2))
                    world = (phase + seed + int(stream.random() >= .8)) % 2
                    text, facts, decisive = task(family, value, world)
                    first = learner.execute(text)
                    field = first.get('field')
                    if (first['kind'] != 'missing' or field not in facts
                            or first['updates'] != 64 * phase + i):
                        raise AssertionError((family, seed, phase, i, 'first request'))
                    answer = learner.execute(f'Angabe {field} {facts[field]}')
                    if answer['updates'] != 64 * phase + i + 1:
                        raise AssertionError((family, seed, phase, i, 'feedback'))
                    if field == decisive:
                        if (answer['kind'] != 'result' or type(answer.get('value')) not in (int, float)
                                or answer['value'] != 0 or answer['reply'] != '0'):
                            raise AssertionError((family, seed, phase, i, 'wrong result'))
                        hits[phase] += 1
                    elif (answer['kind'] != 'missing' or answer.get('field') != decisive
                          or 'value' in answer):
                        raise AssertionError((family, seed, phase, i, 'remaining question'))
            runs.append(hits)
        results[family] = dict(runs=runs, sums=[sum(column) for column in zip(*runs, strict=True)])
    return dict(results=results, trials_per_family=2048, method='Practice.execute', restarts=0)


if __name__ == '__main__':
    print(json.dumps(run(), allow_nan=False))
