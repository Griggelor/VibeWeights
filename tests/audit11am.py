"""Independently recompute PT11AM decisions from per-run counts."""
from collections import Counter
from statistics import mean
from math import isclose
import json
from pathlib import Path
import sys
from audit11ai import total

BASE = Path(__file__).resolve().parents[1]/'docs/evidence/pt11'
DATA = BASE/'experience11am'
SEEDS = (16521,16522,17521,17522)
BUDGETS = (8,16,32,64,128)
TASKS = ('before','after','opposite','conditional')


def read(name, folder=DATA):
    return json.loads((folder/(name+'.json')).read_text())


def thresholds(curve):
    assert len(curve) == 5 and all(len(row) == 5 for row in curve)
    first = next((b for b,row in zip(BUDGETS,curve) if row[0] >= 192), None)
    held = next((b for i,b in enumerate(BUDGETS) if min(map(min,curve[i:])) >= 192), None)
    return first, held


def savings(records):
    answer = {}
    for kind in ('mix','transfer'):
        table = [thresholds(q[kind]['curve']) for q in records]
        answer[kind] = dict(first=sum(bool(f) for f,h in table), held=sum(bool(h) for f,h in table),
                            crossings=table)
    # Include the 16 paid source answers once per jointly successful case.
    shared = [(h,t+16) for (_,h),(_,t) in zip(answer['mix']['crossings'],answer['transfer']['crossings'])
              if h and t]
    answer['joint'] = dict(n=len(shared), direct=sum(k for k,_ in shared), transfer=sum(t for _,t in shared))
    return answer


def course(goals):
    rows = [read('course'+str(s)) for s in SEEDS]
    assert len({r['manifest'] for r in rows}) == 1
    modes = ('private','shared','error','gain','open')
    for s,r in zip(SEEDS,rows):
        assert s == r['seed'] and r['text'] == 8704 and r['restart'] and r['clean_replay']
        assert r['protection'] == read('course'+str(s),BASE/'self11al')['protection']
        assert r['withdrawn'] == 16 and r['sizes'] == [[k]*3 for k in (384,48,96,192)]
        assert r['people'] == [[1,2,3,4],[5,6],[7,8]]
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
    counts, questions = {}, {}
    for mode in (*modes,'ideal'):
        arms = [roles[s,mode][task]['arms'] for s in SEEDS for task in TASKS]
        assert all(q['positive']==128 and 128<=q['unique']<=256 for s in SEEDS for q in roles[s,mode].values())
        if mode!='ideal':
            counts[mode] = dict(named=total(r['arms'][mode]['hits'] for r in rows),
                                visits=sum(r['arms'][mode]['visits'] for r in rows),
                                savings=savings(arms))
        if mode not in ('ideal','error'):
            continue
        questions[mode] = {}
        for arm in ('bridge','mix','uncertain','transfer'):
            aggregate = [sum(q[arm]['curve'][i][0] for q in arms) for i in range(5)]
            questions[mode][arm] = dict(hits=aggregate,
                components=sum(q[arm]['components'] for q in arms),
                distinct=sum(q[arm]['distinct'] for q in arms))
    q = questions['error']
    goals['bridges'] = q['mix']['hits'][1] > max(q[k]['hits'][1] for k in ('bridge','uncertain'))
    primary = counts['error']['savings']
    joint = primary['joint']
    goals['transfer'] = (primary['transfer']['held'] >= primary['mix']['held'] and
                         joint['n']>0 and joint['transfer'] < joint['direct'])
    return dict(arms=counts, questions=questions, manifest=rows[0]['manifest'])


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


def behavior(goals,manifest):
    actions = ['direct','small','full','ask','skip']
    units = [(0,0,16),(2,0,14),(8,0,8),(0,4,12),(0,0,0)]
    rows = []
    changes = conflicts = 0
    for s in SEEDS:
        r = read('self'+str(s))
        steps = read('steps'+str(s))
        assert r['seed']==s and r['manifest']==manifest and r['training_choices']==36
        assert [x['t'] for x in steps]==list(range(36,60))
        assert r['ledger'][0]['origin']=='report' and len(r['ledger'])==37
        stale = r['ledger'][0]['values']
        latest = list(stale)
        for t,e in enumerate(r['ledger'][1:],24):
            c = t%3
            assert e['t']==t and e['c']==c and e['origin']=='measurement'
            if t>=36:
                step = steps[t-36]
                assert step['links']==latest[c] and step['seed']==s and step['c']==c
                assert all(0<a<1 for j,a in enumerate(step['truth']) if j!=c)
                changes += sum(abs(a-b)>.25 for a,b in zip(latest[c],e['values']))
                assert step['conflicts_before']==[i for i,(a,b) in enumerate(zip(stale[c],latest[c])) if abs(a-b)>.25]
                assert step['conflicts_after']==[i for i,(a,b) in enumerate(zip(stale[c],e['values'])) if abs(a-b)>.25]
                conflicts += sum(abs(a-b)>.25 for a,b in zip(stale[c],e['values']))
                v,k = step['values'],step['choice']
                assert v[-1]==0 and k==(actions[v.index(max(v))] if max(v)>0 else 'skip')
                bill = step['cost']
                assert tuple(bill[f] for f in ('probes','answers','steps'))==units[actions.index(k)]
                assert len(step['delayed'])==5
            latest[c] = e['values']
        rows.extend(steps)
    estimates = {}
    for card in ('current','stale','hidden','observed'):
        pairs = [(r['predictions'][card][i],actual) for r in rows
                 for i,actual in enumerate(r['actual']) if i!=r['c']]
        assert len(pairs)==192
        estimates[card] = dict(mse=mean((p[0]-y[0])**2 for p,y in pairs),
                               direction=sum(p[1]*y[1]>0 for p,y in pairs),
                               flip_brier=mean(p[2]**2+(1-2*p[2])*y[2] for p,y in pairs))
        for fresh in (True,False):
            group = [(r['predictions'][card][i],actual) for r in rows if (r['t']%12<3)==fresh
                     for i,actual in enumerate(r['actual']) if i!=r['c']]
            estimates[card]['first' if fresh else 'later'] = dict(n=len(group),
                direction=sum(p[1]*y[1]>0 for p,y in group),
                mse=mean((p[0]-y[0])**2 for p,y in group))
    obs = estimates['observed']
    goals['self'] = (obs['mse'] < min(estimates[k]['mse'] for k in ('stale','hidden'))
                     and obs['direction']>estimates['hidden']['direction'])
    fixed = {k:mean(r['delayed'][i] for r in rows) for i,k in enumerate(actions)}
    learned = mean(r['delayed'][actions.index(r['choice'])] for r in rows)
    decisions = Counter(r['choice'] for r in rows)
    goals['inspection'] = learned<min(fixed.values()) and len(decisions)>=2
    return dict(estimates=estimates, changes=changes,conflicts=conflicts,choices=decisions,
                fixed=fixed,learned=learned,oracle=mean(min(r['delayed']) for r in rows),
                bill={k:sum(r['cost'][k] for r in rows) for k in ('steps','probes','answers')})


def compare(records):
    out = {}
    assert len(records)==len(set((s,c,k) for s,c,k,*_ in records))
    for k in ('learned','initial','hard','random'):
        cases = {(s,c):z for s,c,m,_,_,z in records if k==m}
        base = {(s,c):z for s,c,m,_,_,z in records if m=='learned'}
        assert cases.keys()==base.keys()
        assert all(len({v for t,j,m,v,_,_ in records if s==t and c==j})==1 for s,c in cases)
        out[k] = dict(before=mean(v for s,c,m,v,_,_ in records if k==m),
                      early=mean(v for s,c,m,_,v,_ in records if k==m),
                      late=mean(cases.values()),n=len(cases),
                      wins_for_learned=sum(base[i]<cases[i] for i in base),
                      ties=sum(base[i]==cases[i] for i in base),
                      subjects=[mean(v for (s,c),v in cases.items() if c==j) for j in range(3)])
    return out


def lessons(goals,manifest):
    records,others = [],{}
    for s in SEEDS:
        r = read('recipe'+str(s))
        a = read('lesson'+str(s))
        assert s==r['seed']==a['seed'] and manifest==a['manifest']!=r['source']
        assert len(r['initial'])==len(r['learned'])==72 and r['initial']!=r['learned']
        assert len(r['trace'])==16 and r['trials']==sum(6*len(p) for t in r['trace'] for p in t['trials'])
        assert len(a['scores'])==12
        for row in a['scores']:
            c,k = row['c'],row['method']
            assert row['mixtures']==(768 if k in ('learned','initial') else 0)
            records.append([s,c,k,*(row[t][c] for t in ('before','early','late'))])
            others.setdefault(k,[]).extend(row['late'][j] for j in range(3) if j!=c)
    primary = compare(records)
    goals['generator'] = primary['learned']['late']<min(primary[k]['late'] for k in ('initial','random'))
    extra = read('repeat')
    assert sorted(r['seed'] for r in extra)==list(range(26000,26032))
    for r in extra:
        assert r['source']==SEEDS[(r['seed']-26000)//8] and r['manifest']==manifest and len(r['scores'])==12
    further = [[r['seed'],*s] for r in extra for s in r['scores']]
    omitted = read('omit')
    assert all(r['manifest']==manifest for r in omitted)
    control = {(r['seed'],c):(a,b) for r in omitted for c,a,b in r['scores']}
    assert len(control)==108
    def pause(table):
        pairs = [(control[s,c][1],after) for s,c,k,start,_,after in table if k=='learned']
        assert all(isclose(control[s,c][0],start,abs_tol=1e-12) for s,c,k,start,_,after in table)
        return dict(loss=mean(a for a,b in pairs),wins_for_learned=sum(a>b for a,b in pairs))
    return dict(primary=primary,other_subjects={k:mean(v) for k,v in others.items()},
                additional=compare(further),omitted=[pause(records),pause(further)])


def observe(goals):
    rows = read('track')
    assert len({r['scene'] for r in rows})==7
    for r in rows:
        assert r['calibration_frames']==sum(x['frames'] for x in rows if x!=r)
        for v in r['stats'].values():
            v.setdefault('abstain',0)
            assert v['n']==r['frames']==sum(v[k] for k in ('hit','other','miss','abstain'))
            assert isclose(v['utility'],v['hit']-v['other']-.001*v['region_descriptors'])
    tracks = total(r['stats'] for r in rows)
    goals['regions'] = tracks['learned']['utility']>max(tracks[k]['utility'] for k in ('previous','search'))
    setup,*measurements = read('ask')
    views = {r['key']:r for r in measurements}
    assert sorted(i for group in setup['actors'].values() for i in group)==list(range(7))
    for v in measurements:
        assert v['n']==v['correct']+v['wrong']==setup['scenes']['test']
        assert isclose(v['utility'],v['correct']-v['wrong']-.08*v['extra_reads'])
    goals['camera'] = views['learned']['utility']>max(views[k]['utility'] for k in ('camera1','camera5','both'))
    return dict(tracks=tracks,views=views)


def objects(goals):
    rows = read('object')
    result = {}
    assert len(rows)==24 and len({j for r in rows for j in r['jobs']})==12
    for name in sorted({r['robot'] for r in rows}):
        group = [r for r in rows if r['robot']==name]
        data = {r['model']:r['metrics'] for r in group}
        chosen = group[0]['chosen']
        assert len(data)==6 and all(chosen==r['chosen']==min(r['cv'],key=r['cv'].get) for r in group)
        m = data[chosen]['all']
        for d in data.values():
            assert d['all']['n']==m['n']==d['movement']['n']+d['still']['n']
            assert d['near_goal']['n']+d['unsuccessful']['n']==m['n']
            assert [d[k]['n'] for k in ('contact','movement','near_goal')]==m['positives']
        controls = [data[k]['all'] for k in ('prevalence_still','persistence_velocity')]
        ok = all(m['mm']<v['mm'] and all(a<=b for a,b in zip(m['brier'],v['brier'])) for v in controls)
        gate = ('pass' if ok else 'fail') if all(0<n<m['n'] for n in m['positives']) else 'open'
        assert all(r['gate']==gate for r in group)
        result[name] = dict(chosen=chosen,gate=gate,selected=m,controls=controls)
    assert len(result)==4
    goals['objects'] = all(r['gate']=='pass' for r in result.values())
    return result


def summary():
    goals = {}
    courses = course(goals)
    output = dict(course=courses,behavior=behavior(goals,courses['manifest']),
                  lessons=lessons(goals,courses['manifest']),observation=observe(goals),
                  objects=objects(goals),dreams=dreams(goals),goals=goals)
    assert len(goals)==9
    return json.loads(json.dumps(output,allow_nan=False))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('verification requires assertions')
    result = summary()
    if sys.argv[1:] == ['--write']:
        (DATA/'summary.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    assert result==read('summary')
    print('PT11AM verified',result['goals'])
