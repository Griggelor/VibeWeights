"""Recompute the evidence summary and check denominators and protection independently."""
from collections import Counter
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]/'docs/evidence/pt11'
DATA = ROOT/'transfer11ai'
SEEDS = (16521,16522,17521,17522,16523,16524,17523,17524)


def load(name, parent=DATA):
    return json.loads((parent/(name+'.json')).read_text())


def total(rows):
    rows = list(rows)
    first = rows[0]
    if isinstance(first, dict):
        assert all(set(r) == set(first) for r in rows)
        return {k:total(r[k] for r in rows) for k in first}
    if isinstance(first, list):
        return [total(a) for a in zip(*rows, strict=True)]
    return sum(rows)


def switches():
    records = []
    for seed in SEEDS:
        row = load('switch'+str(seed))
        assert row['seed'] == seed
        assert row['proof'] == load('switch'+str(seed), ROOT/'video11ah')['proof']
        for k, n in [('stable',8),('revised',4)]:
            group = row['groups'][k]
            assert group['tasks'] == n and group['applications'] == 128*n and group['paid_per_arm'] == 96*n
            assert all(0 <= v <= 128*n for v in group['hits'].values())
            for stat in group['decisions'].values():
                assert stat['confirmed']+stat['returns'] == stat['proposals'] <= n
            for name, pair in group['paired'].items():
                a,b = name.split('_')
                assert group['hits'][a]-group['hits'][b] == pair['gains']-pair['losses']
        records.append(row['groups'])
    return total(records)


def vision():
    food = load('breakfast')
    assert sum(a[0] for a in food['by_actor']) == food['test']
    for i, method in enumerate(food['order']):
        counts = food['modes'][method]
        assert sum(a[i+1] for a in food['by_actor']) == counts['hits'][0]
        for j,h in enumerate(counts['hits']):
            assert 0 <= counts['first'][j] <= min(food['first'], h) <= food['test']
            assert food['modes']['movie']['hits'][j]-h == counts['gains'][j]-counts['losses'][j]
    records = load('track')
    stress = load('stress')
    assert {r['scene'] for r in records} == set(stress) and len(stress) == len(records) == 30
    for row in records:
        n = (row['frames']-1)*row['objects']
        s = row['scores']
        for method in ('track','static','velocity'):
            assert sum(sum(s[k][method].values()) for k in ('visible','absent')) == n
            assert Counter(s['visible'][method]) == Counter(s['competition'][method])+Counter(s['alone'][method])
            assert not s['absent'][method].get('correct',0)
            for k,methods in s.items():
                assert sum(methods[method].values()) == sum(methods['track'].values())
    summary = {k:{m:dict(sum((Counter(r['scores'][k][m]) for r in records), Counter()))
                  for m in modes} for k,modes in records[0]['scores'].items()}
    interventions = total(stress.values())
    for method, windows in interventions.items():
        for i,(v,h,a,q) in enumerate(windows):
            assert 0 <= h <= v and 0 <= q <= a and v+a == [5,1,5][i]*sum(r['objects'] for r in records)
    return dict(tracking=summary, interventions=interventions)


def questions(ask):
    offset = ask.get('offset',0)
    for k, ids in dict(train=[0,1,2], cal=[3,4], test=[5,6]).items():
        assert ask['actors'][k] == sorted((i+offset)%7 for i in ids)
    values = {}
    for p,r in ask['prices'].items():
        removed = r['revocation']
        assert removed['removed_variants'] == 16 and removed['restart_equal'] and removed['restart_test_equal']
        values[p] = {}
        for arm, outcome in dict(r['strategies'], reduced=removed['test']).items():
            c = outcome['calls']
            n = outcome['n']
            assert n == ask['scenes']['test']*16 == sum(c.values())-c['features']
            assert c['features'] == n+c['sensor']+c['window']
            net = 2*outcome['correct']-n+c['abstain']-float(p)*(c['sensor']+c['window']+c['clarify'])
            assert abs(net-outcome['utility']) < 1e-6
            values[p][arm] = round(net/n,6)
    return values


def rotations():
    cases = [load('ask')]+load('rotate')
    assert [r.get('offset',0) for r in cases] == list(range(7))
    assert sum(r['scenes']['test'] for r in cases) == 2*sum(cases[0]['scenes'].values())
    values = [questions(r) for r in cases]
    return {p:[round(v[p]['learned']-max(v[p][k] for k in ('direct','window','sensor','clarify','abstain')),6)
               for v in values] for p in values[0]}


def courses():
    records = []
    for seed in SEEDS[:4]:
        r = load('course'+str(seed))
        assert r['seed'] == seed and r['protection'] == load('switch'+str(seed))['proof']
        assert r['text'] == 8704 and r['restart'] and r['clean_replay'] and r['withdrawn'] >= 2
        assert r['manifest'] == load('material',ROOT/'video11ah')['manifest']
        assert r['sizes'] == {'flower':[320,120,80],'film':[598,154,385]}
        arms = r['arms']
        assert arms['private_alternate']['curve'][-1] == arms['private_block']['curve'][-1]
        for key, arm in arms.items():
            assert arm['steps'] == 1024
            if key.startswith('private'):
                assert arm['unchanged'] > 0
            assert [v[0] for v in arm['curve']] == [2,16,32,64,96,128]
            for j, a, b in arm['curve']:
                assert 0 <= a <= 80 and (b is None if j <= 32 and key.endswith('block') else 0 <= b <= 385)
        for c, methods in r['transfer'].items():
            for counts in methods.values():
                assert len(counts) == 4 and all(0 <= h <= r['sizes'][c][-1] for h in counts)
        for case in r['methods']['faelle'].values():
            for v in case.values():
                assert 0 <= v['gesamt'] <= min(v['deutung'],v['gruppen'],v['weg']) <= v['n'] == 385
        records.append(r)
    curves = {}
    for key in arms:
        table = [r['arms'][key]['curve'] for r in records]
        curves[key] = [[row[0][0], sum(v[1] for v in row),
                        None if row[0][2] is None else sum(v[2] for v in row)] for row in zip(*table,strict=True)]
    return dict(curves=curves, transfer=total(r['transfer'] for r in records),
                methods=total(r['methods']['faelle'] for r in records))


def targets(data):
    f = load('breakfast')
    steps = {k:v['hits'][0] for k,v in f['modes'].items()}
    tr = data['tracking']
    visible, absent = tr['visible'], tr['absent']
    by_method = total(data['methods'].values())
    ss = [v['hits'] for v in data['switches'].values()]
    return dict(
        next_action=100*(steps['movie']-max(steps['still'],steps['frequent'])) >= 5*f['test'],
        tracking=(10*(visible['track']['correct']-visible['static']['correct']) >= sum(visible['track'].values())
                  and 5*absent['track']['abstain'] >= 3*sum(absent['track'].values())),
        method=10*(by_method['beispiele']['deutung']-max(by_method[k]['deutung']
                   for k in ('schluessel','pt11ah'))) >= by_method['beispiele']['n'],
        questions=sum(v['learned'] > max(v[k] for k in ('direct','window','sensor','clarify','abstain'))
                      for v in data['questions'].values()) >= 2,
        switching=all(g['renewed'] >= g['fixed'] for g in ss) and sum(g['renewed']-g['open'] for g in ss) > 0,
        transfer=all(sum(v['named']) > max(sum(v['raw']),sum(v['shuffled'])) for v in data['transfer'].values()))


if __name__ == '__main__':
    data = dict(switches=switches(), questions=questions(load('ask')), rotations=rotations(), **vision(), **courses())
    data['targets'] = targets(data)
    if sys.argv[1:] == ['--print']:
        print(json.dumps(data, sort_keys=True, indent=2))
    else:
        assert data == load('summary')
        print('PT11AI evidence and protected references verified')
