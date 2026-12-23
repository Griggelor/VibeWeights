"""Independently recompute the seven PT11AL decisions from per-run counts."""
from collections import Counter
import json
from pathlib import Path
import sys
from audit11ai import total

BASE = Path(__file__).resolve().parents[1]/'docs/evidence/pt11'
DATA = BASE/'self11al'
SEEDS = (16521,16522,17521,17522)
BUDGETS = (8,16,32,64,128)
TASKS = ('before','after','opposite')


def read(name, folder=DATA):
    return json.loads((folder/(name+'.json')).read_text())


def thresholds(curve):
    assert len(curve) == 5 and all(len(row) == 5 for row in curve)
    first = next((b for b,row in zip(BUDGETS,curve) if row[0] >= 192), None)
    held = next((b for i,b in enumerate(BUDGETS) if min(map(min,curve[i:])) >= 192), None)
    return first, held


def savings(records):
    answer = {}
    for kind in ('bridge','transfer'):
        table = [thresholds(q[kind]['curve']) for q in records]
        answer[kind] = dict(first=sum(bool(f) for f,h in table), held=sum(bool(h) for f,h in table),
                            crossings=table)
    # Include the 16 paid source answers once per jointly successful case.
    shared = [(h,t+16) for (_,h),(_,t) in zip(answer['bridge']['crossings'],answer['transfer']['crossings'])
              if h and t]
    answer['joint'] = dict(n=len(shared), direct=sum(k for k,_ in shared), transfer=sum(t for _,t in shared))
    return answer


def course(goals):
    rows = [read('course'+str(s)) for s in SEEDS]
    assert len({r['manifest'] for r in rows}) == 1
    modes = ('private','shared','error','gain','open')
    for s,r in zip(SEEDS,rows):
        assert s == r['seed'] and r['text'] == 8704 and r['restart'] and r['clean_replay']
        assert r['protection'] == read('course'+str(s),BASE/'roles11ak')['protection']
        assert r['withdrawn'] == 22 and r['sizes'] == [[k]*3 for k in (384,48,96,192)]
        assert sorted(i for group in r['people'] for part in group for i in part) == list(range(1,11))
        for mode in modes:
            arm = r['arms'][mode]
            assert arm['steps'] == 2400 and arm['exposures'] == 112680
            assert arm['parameters'] == (75456 if mode == 'open' else 50304)
            assert sum(arm['allocation']) == {'shared':288,'open':144}.get(mode,96)
            assert len(arm['hits']) == 5 and all(0<=v<=192 for h in arm['hits'] for v in h)
            for i,c in enumerate((1,0,2)):
                if mode != 'shared':
                    assert arm['hits'][i][c] == arm['hits'][i+1][c]
    data = read('roles')
    assert len(data) == 24
    roles = {(r['seed'],r['mode']):r['tasks'] for r in data}
    balanced = {r['seed']:r for r in read('balance')}
    counts, questions, checks = {}, {}, {}
    for mode in (*modes,'ideal'):
        arms = [roles[s,mode][task]['arms'] for s in SEEDS for task in TASKS]
        if mode!='ideal':
            counts[mode] = dict(named=total(r['arms'][mode]['hits'] for r in rows),
                                visits=sum(r['arms'][mode]['visits'] for r in rows),
                                savings=savings(arms))
        if mode not in ('ideal','error'):
            continue
        questions[mode] = {}
        for arm in ('bridge','random','uncertain','transfer'):
            aggregate = [sum(q[arm]['curve'][i][0] for q in arms) for i in range(5)]
            questions[mode][arm] = dict(hits=aggregate,
                components=sum(q[arm]['components'] for q in arms),
                distinct=sum(q[arm]['distinct'] for q in arms))
            if mode != 'error':
                continue
            balanced_scores = []
            for s in SEEDS:
                assert balanced[s]['manifest'] == rows[0]['manifest']
                for task in TASKS:
                    pos = roles[s,mode][task]['positive']
                    neg = 256-pos
                    raw = roles[s,mode][task]['arms'][arm]['curve']
                    counts_by_class = balanced[s]['tasks'][task][arm]
                    for curve,conf in zip(raw,counts_by_class,strict=True):
                        for n,(tp,tn) in zip(curve,conf,strict=True):
                            assert n == tp+tn and 0 <= tp <= pos and 0 <= tn <= neg
                    balanced_scores.append([[128*(tp/pos+tn/neg) for tp,tn in step] for step in counts_by_class])
            checks[arm] = dict(accuracy16=sum(x[1][0] for x in balanced_scores)/3072,
                               held=sum(bool(thresholds(x)[1]) for x in balanced_scores))
    q = questions['error']
    goals['bridges'] = q['bridge']['hits'][1] > max(q[k]['hits'][1] for k in ('random','uncertain'))
    primary = counts['error']['savings']
    joint = primary['joint']
    goals['transfer'] = (primary['transfer']['held'] >= primary['bridge']['held'] and
                         joint['n']>0 and joint['transfer'] < joint['direct'])
    return dict(arms=counts, questions=questions, balanced=checks, manifest=rows[0]['manifest'])


def behavior(goals, manifest):
    result = {}
    for group in ('self','imagine'):
        records = read(group)
        seeds = SEEDS if group=='self' else range(18521,18525)
        assert len(records)==36 and {(r['seed'],r['private'],r['focus']) for r in records} == {
            (s,p,f) for s in seeds for p in range(3) for f in range(3)}
        ref = 'accurate' if group=='self' else 'early_accurate'
        for r in records:
            assert r['manifest'] == manifest and len(r['loss']) == 2 and min(r['loss']) >= 0
            for key, values in r['predicted'].items():
                assert r['action'][key] == values.index(min(values))
            if group=='self':
                t,f = r['private'],r['focus']
                assert r['card']['accurate'] == [float((t==f)==(t==i)) for i in range(3)]
                assert r['card']['wrong'] != r['card']['accurate']
                assert r['card']['corrected'] == r['card']['experience'] == [int(x>r['cut']) for x in r['drift']]
        stats = {}
        for arm in records[0]['action']:
            chosen = [r['loss'][r['action'][arm]] for r in records]
            stats[arm] = dict(loss=sum(chosen)/len(records),
                              best=sum(k == min(r['loss']) for r,k in zip(records,chosen)),
                              changed=sum(r['action'][arm] != r['action'][ref] for r in records),
                              per_seed=[sum(x for x,r in zip(chosen,records) if r['seed']==s)/9 for s in seeds])
            if group=='self':
                stats[arm]['hits'] = sum(r['hits'][r['action'][arm]] for r in records)
                stats[arm]['edges'] = sum(r['card'][arm][j]==r['card'][ref][j]
                                          for r in records for j in range(3) if j!=r['focus'])
        result[group] = stats
    a = result['self']
    goals['self_model'] = (a['hidden']['changed']>0 and a['wrong']['changed']>0 and
                           a['accurate']['loss'] < min(a['wrong']['loss'],a['hidden']['loss']) and
                           a['corrected']['loss'] < a['wrong']['loss'])
    return result


def dreams(goals):
    groups = []
    for index in (2,6):
        for ref in read('course'+str(index),BASE/'recall11af'):
            r = read('switch'+str(ref['seed']))
            assert r['proof'] == ref['proof'] and r['text'] == 8704 and r['seed'] == ref['seed']
            assert r['routes'] == ref['safety']['1632']
            assert all(not x['changed'] and not x['missing'] for x in r['routes'].values())
            for key,n in [('stable',8),('revised',4)]:
                g = r['groups'][key]
                assert n == g['tasks'] == g['missing_newest']+g['no_distinct_route']+g['eligible']
                m = g['eligible']
                assert m == g['restored'] == g['pass']+g['reject']+g['insufficient_rare']
                assert g['cost']['train_rows'] == 512*m and g['cost']['audit_rows'] == 128*m
                assert g['sets']['challenge']['cases']==64*m and g['sets']['representative']['cases']==128*m
                assert 8*g['pass'] <= g['sets']['rare']['cases'] <= 64*m
                for trial in g['sets'].values():
                    assert all(0 <= count <= trial['cases'] for count in trial['mismatch'])
            groups.append(r['groups'])
    out = total(groups)
    goals['dream'] = all(g['pass']>0 for g in out.values())
    return out


def questions(goals):
    rows = {r['key']:r for r in read('ask')}
    assert len(rows)==17
    costs = rows['setup']['costs']
    results = {}
    for cond in ('instruction','no_instruction'):
        setup = rows[cond+'_setup']
        withdrawal = rows[cond+'_withdrawal']
        assert withdrawal['reload_equal'] and withdrawal['reload_test_equal']
        assert withdrawal['retained_source_references']==0
        assert withdrawal['removed_records']==4+withdrawal['removed_dependent_records']
        assert (withdrawal['removed_dependent_records']>0)==(cond=='instruction')
        for phase in ('before','after'):
            key = cond+'_'+phase
            gaps = []
            for coverage in (50,75,100):
                row = rows[key+'_'+str(coverage)]
                for arm in ('learned','sensor','direct','confirm'):
                    if arm == 'confirm' and cond=='no_instruction':
                        assert arm not in row
                        continue
                    v = row[arm]
                    assert v['n']==sum(v['choices'].values())==v['correct']+v['wrong']==setup['examined_uncertain']*coverage//100
                    assert v['improved']-v['harmed']==v['correct']-row['direct']['correct']
                    assert v['camera_reads']==v['choices']['sensor']
                    assert v['teacher_requests']==v['confirmation_reads']==v['choices'].get('confirm',0)
                    assert abs(v['cost']-sum(n*costs[k] for k,n in v['choices'].items())) < 1e-6
                    assert abs(v['utility']-v['correct']+v['wrong']+v['cost']) < 1e-6
                gaps.append(round(row['learned']['utility']-row['sensor']['utility'],4))
                assert gaps[-1] == row['learned_minus_sensor']
            results[key] = gaps
    goals['questions'] = min(results['instruction_before'])>0
    return results


def tracking():
    rows = read('track')
    old = {r['scene']:r for r in read('track',BASE/'roles11ak')}
    assert len(rows)==len(old)==7 and sum(r['paired'] for r in rows)==72
    assert sum(r['events'] for r in rows)==135 and {r['scene'] for r in rows}==set(old)
    methods = ('previous','multiple','region')
    for r in rows:
        prior = old[r['scene']]
        assert r['delay_frames']==dict(plus15=15,plus5=5, **{'return':5})
        assert r['coverage']==prior['coverage']
        for k in ('previous','multiple'):
            assert r['stats'][k]==prior['stats'][k]
        for k in methods:
            assert all(sum(counts.values())==r['paired'] for counts in r['stats'][k].values())
    def add(values):
        c = Counter()
        for row in values:
            c.update(row)
        return dict(c)
    stats = {k:{t:add(r['stats'][k][t] for r in rows) for t in ('return','plus5','plus15')} for k in methods}
    costs = {k:add(r['costs'][k] for r in rows) for k in methods}
    reference = max((stats[k]['return'] for k in ('previous','multiple')),key=lambda s:s['hit'])
    actual = stats['region']['return']
    return dict(stats=stats,costs=costs,improved=actual['hit']>reference['hit'] and actual['other']<=reference['other'])


def cubes(goals, tracks):
    rows = read('cube')
    jobs = [j for r in rows for j in r['jobs']]
    assert len(rows)==4 and len({j['job'] for j in jobs})==len({j['sha256'] for j in jobs})==12
    assert len({j['robot'] for j in jobs})==4
    for r in rows:
        assert len({j['robot'] for j in r['jobs']})==1
        test = r['jobs'][2]
        for scores in [*r['forecast'].values(), *r['reentry'].values()]:
            assert scores['movement']['n']==test['moved'] and scores['force']['n']==test['contact_samples']
            for a,b in [('movement','still'),('force','no_force')]:
                assert scores[a]['n']+scores[b]['n']==scores['all']['n']==test['n']
                for field in ('within20','mm_sum'):
                    assert abs(scores[a][field]+scores[b][field]-scores['all'][field]) < 1e-5
    def aggregate(key):
        stats = total(r[key] for r in rows)
        out = {}
        for arm, metrics in stats.items():
            errors = {k:v['mm_sum']/v['n'] if v['n'] else None for k,v in metrics.items()}
            out[arm] = dict(errors=errors, balanced=(errors['movement']+errors['still'])/2,
                            within20=metrics['all']['within20'])
        return out
    forecast = aggregate('forecast')
    reentry = aggregate('reentry')
    n = {k:v['n'] for k,v in total(r['forecast']['movie'] for r in rows).items()}
    goals['object'] = forecast['movie']['balanced'] < min(v['balanced'] for k,v in forecast.items() if k!='movie')
    # Compare identical second-camera reader with time-shifted input and the separately fitted lag control.
    goals['tracking'] = (tracks['improved'] and reentry['second']['errors']['all'] <
                         min(reentry[k]['errors']['all'] for k in ('first','late_input','stale')))
    force = read('force')
    assert len(force)==12 and {r['job'] for r in force}=={j['job'] for j in jobs}
    for r in force:
        assert [x['minimum'] for x in r['rows']]==[.03,.05,.1]
        for x in r['rows']:
            assert x['sample'] >= 200 and min(x['confidence'])>.7
            delta = sum((a-b)**2 for a,b in zip(x['before'],x['after'],strict=True))**.5*1000
            assert abs(delta-x['displacement_mm']) < 1e-6
    above = [sum(r['rows'][i]['displacement_mm']>=20 for r in force) for i in range(3)]
    return dict(n=n,forecast=forecast,reentry=reentry,force_above20=above)


def summary():
    goals = {}
    courses = course(goals)
    decisions = behavior(goals,courses['manifest'])
    tracks = tracking()
    out = dict(course=courses,behavior=decisions,tracks=tracks,dream=dreams(goals),questions=questions(goals),
               cubes=cubes(goals,tracks),goals=goals)
    assert len(goals)==7
    return json.loads(json.dumps(out,allow_nan=False))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('verification requires assertions')
    result = summary()
    if sys.argv[1:] == ['--write']:
        (DATA/'summary.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    assert result==read('summary')
    print('PT11AL verified',result['goals'])
