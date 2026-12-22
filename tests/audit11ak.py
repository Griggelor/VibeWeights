"""Verify PT11AK archived evidence and derive each predeclared decision."""
from collections import Counter
import json
from pathlib import Path
import sys
from audit11ai import total

BASE = Path(__file__).resolve().parents[1]/'docs/evidence/pt11'
DATA = BASE/'roles11ak'
SEEDS = (16521, 16522, 17521, 17522)
BUDGETS = (8, 16, 32, 64, 128)


def read(name, folder=DATA):
    return json.loads((folder/(name+'.json')).read_text())


def motion(goals):
    g = read('grip')
    scores = g['scores']
    assert g['train'] > 0 and g['horizon'] == 12 and g['threshold'] > 0
    assert scores['new']['episodes'] == 15 and scores['late']['episodes'] == 35
    parts = [scores['new_'+p] for p in ('early', 'late')]
    for key in ('n', 'opening', 'closing'):
        assert sum(p[key] for p in parts) == scores['new'][key]
    m = scores['new']['methods']
    for k, v in m.items():
        assert abs(sum(p['methods'][k]['mae']*p['n'] for p in parts)-v['mae']*scores['new']['n']) < 1e-5
        for key in ('hits', 'changed_error'):
            assert abs(sum(p['methods'][k][key] for p in parts)-v[key]) < 1e-5
    goals['grip'] = (m['film']['mae'] <= .95*m['image']['mae'] and
                     m['film']['mae'] < min(m[k]['mae'] for k in ('history','velocity')))
    scenes = read('track')
    assert len({r['scene'] for r in scenes}) == len(scenes) == 7
    assert sum(r['events'] for r in scenes) == 135
    def add(rows):
        result = Counter()
        for row in rows:
            result.update(row)
        return dict(result)
    methods = ('previous', 'single', 'multiple')
    times = ('return', 'plus5', 'plus15')
    for s in scenes:
        for t in times:
            assert sum(s['coverage'][t].values()) == s['paired'] <= s['events']
            for k in methods:
                assert sum(s['stats'][k][t].values()) == s['paired']
                assert sum(s['return_given_proposal'][k].values()) == s['coverage']['return'].get('available',0)
    coverage = {t:add(s['coverage'][t] for s in scenes) for t in times}
    given = {k:add(s['return_given_proposal'][k] for s in scenes) for k in methods}
    stats = {k:{t:add(s['stats'][k][t] for s in scenes) for t in times} for k in methods}
    view = read('view')
    assert view['second']-view['first'] == view['gains']-view['losses']
    assert 0 < view['asked'] <= view['cases'] and view['second'] <= view['candidates']
    goals['tracking'] = (given['multiple']['hit'] > given['single']['hit'] and
                         given['multiple']['other'] <= given['single']['other'] and
                         stats['multiple']['return']['other'] <= stats['single']['return']['other'] and
                         view['second'] > max(view['rotated'], view['first']))
    return dict(paired=sum(s['paired'] for s in scenes), coverage=coverage, given=given, stats=stats,
                costs={k:add(s['costs'][k] for s in scenes) for k in methods}, view=view)


def questions(goals):
    rows = {r['key']:r for r in read('ask')}
    costs = rows['setup']['costs']
    rev = rows['withdrawal']
    assert len(rows) == 8 and len(set(rev['sources'])) == 2 and rev['removed_variants'] == 8 and rev['reload_equal']
    gaps = {}
    for c in (50,75,100):
        for phase in ('before', 'after'):
            key = f'{phase}_{c}'
            row = rows[key]
            assert row['uncertain'] == rows['before_100']['uncertain'] == 152
            for k in (*costs, 'learned'):
                r = row[k]
                assert r['answered'] == sum(r['choices'].values()) == r['correct'] + r['wrong'] == 152*c//100
                assert r['answered']+r['abstained'] == 152
                assert r['correct']-row['direct']['correct'] == r['improved']-r['harmed']
                assert r['extra_features'] == r['choices']['sensor'] + r['choices']['window']
                assert r['bank_lookups'] == r['choices']['take']
                assert abs(r['cost'] - sum(costs[a]*n for a,n in r['choices'].items())) < 1e-6
                assert abs(r['utility']-r['correct']+r['wrong']+r['cost']) < 1e-6
            gap = (row['learned']['utility']-max(row[a]['utility'] for a in costs))/152
            assert round(gap, 6) == row['learned_minus_best_fixed_per_case']
            gaps[key] = round(gap, 6)
    goals['questions'] = all(gaps['before_'+c] > 0 for c in ('50','75','100'))
    return gaps


def dreams():
    groups = []
    for index in (2,6):
        for ref in read('course'+str(index), BASE/'recall11af'):
            r = read('switch'+str(ref['seed']))
            assert r['seed'] == ref['seed'] and r['proof'] == ref['proof'] and r['text'] == 8704
            assert r['routes'] == ref['safety']['1632']
            assert all(not x['changed'] and not x['missing'] for x in r['routes'].values())
            for name, n in [('stable',8),('revised',4)]:
                g = r['groups'][name]
                assert g['tasks'] == n and g['applications'] == 128*n
                assert all(g['cost'][k+'_per_arm'] == 48*n for k in ('initial','discovery','confirmation'))
                assert g['consolidation']['restored'] == g['consolidation']['tried'] == n
                assert g['consolidation']['cases'] == 128*n
                for d in g['decisions'].values():
                    assert d['returned']+d['confirmed'] == d['proposals'] <= n
                for k,v in g['paired'].items():
                    a,b = k.split('_')
                    assert g['hits'][a]-g['hits'][b] == v['gains']-v['losses']
            groups.append(r['groups'])
    assert len(groups) == 8
    return total(groups)


def crossing(curve):
    for n, scores in zip(BUDGETS, curve, strict=True):
        if scores[0] >= 192:
            return dict(first=n, paused=scores[1] >= 192, kept=min(scores[1:]) >= 192,
                        withdrawn=scores[2] >= 192, hits=scores)
    return dict(first=None, paused=False, kept=False, withdrawn=False, hits=None)


def courses(goals, dream):
    courses = [read('course'+str(seed)) for seed in SEEDS]
    roles = {(r['seed'], r['mode']):r['tasks'] for r in read('roles')}
    assert len(roles) == 24 and len(set(v['manifest'] for v in courses)) == 1
    modes = ('private','shared','error','gain','open')
    for seed, row in zip(SEEDS, courses):
        assert row['seed'] == seed and row['protection'] == read('course'+str(seed), BASE/'state11aj')['protection']
        assert row['text'] == 8704 and row['restart'] and row['clean_replay'] and row['withdrawn'] > 1
        assert sorted(sum(row['people'], [])) == list(range(1,31))
        assert row['sizes'] == [[k]*3 for k in (384,48,96,192)]
        assert set(row['arms']) == set(modes)
        assert len({a['exposures'] for a in row['arms'].values()}) == 1
        for mode, a in row['arms'].items():
            assert a['parameters'] == (75456 if mode == 'open' else 50304) and a['steps'] == 2048
            assert len(a['allocation']) == 16 and len(a['hits']) == 3
            assert all(len(v) == 3 and all(0 <= n <= 192 for n in v) for v in a['hits'])
            if mode != 'shared':
                assert a['hits'][0][1] == a['hits'][1][1]
            for i, alloc in enumerate(a['allocation'],1):
                assert sum(alloc) == {'private':96, 'shared':288, 'open':48+6*i}.get(mode, 48+3*i)
    named = {k:total(c['arms'][k]['hits'] for c in courses) for k in modes}
    goals['growth_and_dream'] = (sum(named['gain'][1]) > max(sum(named[k][1]) for k in ('error','private'))
                                  and all(g['hits']['dream'] > g['hits']['representative'] for g in dream.values()))
    tasks = ('less','greater','group')
    metrics = {}
    for mode in (*modes, 'ideal'):
        results = {}
        paired = []
        for name in tasks:
            rows = [roles[s,mode][name] for s in SEEDS]
            for r in rows:
                assert r['cv'][r['method']] == max(r['cv'].values()) <= 128
                for k in ('warm','cold'):
                    assert len(r[k]) == 5
                    for v in r[k]:
                        assert len(v) == (1 if mode == 'ideal' else 3) and all(0 <= n <= 256 for n in v)
                if mode != 'ideal':
                    paired.append({k:crossing(r[k]) for k in ('warm','cold')})
            results[name] = dict(methods=dict(Counter(r['method'] for r in rows)),
                                 warm=sum(r['warm'][-1][0] for r in rows),
                                 cold=sum(r['cold'][-1][0] for r in rows),
                                 swapped=sum(r['swapped'] for r in rows),
                                 fixed=total(r['fixed'] for r in rows), positive=sum(r['baseline'] for r in rows))
        metrics[mode] = dict(tasks=results)
        if paired:
            kept = [p for p in paired if p['warm']['kept'] and p['cold']['kept']]
            metrics[mode]['thresholds'] = {k:{field:sum(bool(p[k][field]) for p in paired)
                                        for field in ('first','paused','withdrawn','kept')} for k in ('warm','cold')}
            metrics[mode]['common'] = dict(saved=sum(p['warm']['first'] < p['cold']['first'] for p in kept),
                                           extra=sum(p['warm']['first'] > p['cold']['first'] for p in kept),
                                           same=sum(p['warm']['first'] == p['cold']['first'] for p in kept))
            metrics[mode]['first'] = paired
    gain = metrics['gain']
    r = list(gain['tasks'].values())
    goals['roles'] = 20*(sum(v['warm'] for v in r) - max(sum(v['fixed']['symmetric'] for v in r),
                        sum(v['swapped'] for v in r))) >= 12*256
    goals['transfer'] = (gain['thresholds']['warm']['kept'] > gain['thresholds']['cold']['kept'] and
                         gain['common']['saved'] >= gain['common']['extra'])
    diagnostic = {}
    trials = read('connect')
    assert [v['seed'] for v in trials] == list(SEEDS)
    for mode in ('gain','ideal'):
        for record in trials:
            assert record['manifest'] == courses[0]['manifest']
            original, *other = record[mode]
            assert original['parts'] == [2]*3 and len(other) == 8 and all(o['parts'] == [1]*3 for o in other)
            for name in tasks:
                r = roles[record['seed'], mode][name]
                assert original[name] == [r['method'], r['warm'][-1][0], r['cv']['factor']]
        diagnostic[mode] = {name:[sum(record[mode][i][name][1] for record in trials) for i in range(9)]
                            for name in tasks}
    oracle = read('oracle')
    assert [v['seed'] for v in oracle] == list(SEEDS)
    for record in oracle:
        assert record['manifest'] == courses[0]['manifest']
        for name, row in record['tasks'].items():
            assert row['real'] == roles[record['seed'], 'gain'][name]['warm'][-1][0]
            assert row['both_recognized'] + row['incidental'] == row['oracle'] <= 256
    return dict(named=named, metrics=metrics, diagnostic=diagnostic, oracle=total(r['tasks'] for r in oracle))


def summarize():
    goals = {}
    dreams_result = dreams()
    result = dict(motion=motion(goals), question_gaps=questions(goals), dreams=dreams_result,
                  courses=courses(goals, dreams_result), goals=goals)
    assert len(goals) == 6
    return result


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('verification requires assertions')
    result = summarize()
    if sys.argv[1:] == ['--write']:
        (DATA/'summary.json').write_text(json.dumps(result, indent=2, sort_keys=True)+'\n')
    assert read('summary') == result
    print('PT11AK verified', result['goals'])
