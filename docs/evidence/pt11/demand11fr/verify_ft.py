"""Recount the synthetic FT experiment from its seeds without importing the learner."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
from random import Random

ARMS = 'check release direct table learned swapped literal withdrawn both_wrong'.split()


def digest(values):
    return sha256(json.dumps(values, separators=(',', ':')).encode()).hexdigest()


def require(value):
    if not value:
        raise ValueError('inconsistent FT record')


def stream(seed, exam):
    rng = Random(f'ft-{seed}-{exam}')
    items = ('schlauch motor sicherung schraube sensor taste bolzen halter' if exam else
             'ventil deckel stecker kabel leitung filter feder griff pumpe schalter platte regler kurbel lager kette hebel')
    for anchor in ('ofen', 'ton'):
        order = items.split()
        rng.shuffle(order)
        for i, item in enumerate(order):
            kind = ('wartung', 'betrieb', 'diagnose', 'einsatz')[i//2 % 4]
            time = ('heute', 'morgen')[i % 2]
            direct = int(kind in ('betrieb', 'einsatz'))
            primary = direct ^ bool(seed & 2) ^ (rng.randrange(8) == 0)
            yield anchor, item, kind, time, direct, primary, [rng.randrange(4)>0 for _ in range(2)]


def verify(report):
    require(report['schema'] == 'vw-ft-1' and report['arms'] == ARMS)
    answers = []
    points = defaultdict(list)
    for seed, row in zip(range(11001, 11017), report['trials'], strict=True):
        require(row['seed'] == seed and row['reverse'] is bool(seed % 2))
        rng = Random(f'explore-{seed}')
        lessons, weights, cells = [], Counter(), defaultdict(list)
        for _, _, kind, time, _, hot, truth in stream(seed, False):
            a = rng.randrange(2)
            reward = int(truth[a]) * (3 if hot == a else 1)
            lessons.append([kind+' '+time, ('geprueft','freigegeben')[a], reward])
            cells[kind, time, a].append(reward)
            for word in (kind, time):
                weights[word] += (1-2*a)*reward
        require(digest(lessons) == row['lessons'] and dict(weights) == row['weights'])
        totals = {a: dict(contacts=32, training=0 if a in ARMS[:3] else 64, ambiguous=16,
                          lost=0, right=0, silent=0, wrong=0, points=0) for a in ARMS}
        for data, case in zip(stream(seed, True), row['cases'], strict=True):
            anchor, item, kind, time, direct, hot, truth = data
            means = [sum(v)/len(v) if v else 0 for v in (cells[kind,time,i] for i in range(2))]
            diff = weights[kind] + weights[time]
            a = int(diff < 0)
            choices = [0,1,direct,int(means[1]>means[0]),a,int(diff>0),a,a,a]
            require(case == [anchor, item, time+' '+kind, hot, truth, ''.join(map(str, choices))])
            count = [1,1]
            count[hot] = 3
            possible = sum(n*t for n,t in zip(count,truth))
            role = 'manager' if (anchor=='ton') ^ row['reverse'] else 'assistant'
            out = []
            for j in (0,1):
                result = ([None,'other'] if j!=a else
                          [role,'clarified'] if truth[j] else [None,'unconfirmed'])
                out.extend([result]*count[j])
            answers.append([('geprueft','freigegeben')[a], out+[[None,'unresolved']]])
            for arm, i in zip(ARMS, choices, strict=True):
                right = count[i]*truth[i]
                if arm in ('both_wrong','withdrawn'):
                    right = 0
                if arm == 'literal':
                    right = int(hot == i and truth[i])
                wrong = count[i] if arm=='both_wrong' and not truth[i] else 0
                totals[arm]['right'] += right
                totals[arm]['wrong'] += wrong
                totals[arm]['lost'] += possible-right
                totals[arm]['silent'] += 5-possible-wrong
                totals[arm]['points'] += right-4*wrong
        require(totals == row['totals'])
        for arm in ARMS:
            points[arm].append(totals[arm]['points'])
    best = max(ARMS[:4], key=lambda arm: sum(points[arm]))
    delta = [a-b for a,b in zip(points['learned'], points[best])]
    goal = sum(delta)>0 and sum(points['learned'])>sum(points['swapped']) and (
        sum(x>0 for x in delta)>sum(x<0 for x in delta))
    require(report['replay']==digest(answers) and report['best']==best
            and report['delta']==delta and report['goal'] is goal)
    return {arm:sum(points[arm]) for arm in ARMS}


if __name__ == '__main__':
    data = json.loads(Path(__file__).with_name('meaning11ft.json').read_bytes())
    print(verify(data))
    paths = [('replay',),('goal',),('delta',0),('trials',0,'reverse'),
             ('trials',0,'lessons'), ('trials',0,'weights','heute'),
             ('trials',1,'cases',0,5),('trials',2,'cases',1,4,0),
             ('trials',15,'totals','learned','right')]
    for path in paths:
        damaged = json.loads(json.dumps(data))
        target = damaged
        for key in path[:-1]:
            target = target[key]
        old = target[path[-1]]
        target[path[-1]] = (not old if type(old) is bool else
                            old + 1 if type(old) is int else old + 'x')
        try:
            verify(damaged)
        except ValueError:
            continue
        raise RuntimeError(f'accepted damaged FT report at {path}')
    print('mutations', len(paths))
