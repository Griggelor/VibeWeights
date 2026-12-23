"""Independently recompute the planned comparisons, controls, pairs and provenance."""
from collections import Counter
import hashlib
import json
from math import isclose, tanh
from pathlib import Path
from statistics import mean
import sys

BASE = Path(__file__).resolve().parents[1]/'docs/evidence/pt11'
OLD = BASE/'autonomy11an'
DATA = BASE/'inquiry11ao'
SEEDS = (16521,16522,17521,17522)
MODES = ('free','cycle','weak','solo','accuracy')
TASKS = ('ridge','retrieval','cross')


def read(name,folder=DATA):
    return json.loads((folder/(name+'.json')).read_text())


def digest(data):
    raw = json.dumps(data,allow_nan=False,sort_keys=True,separators=(',',':'))
    return hashlib.sha256(raw.encode()).hexdigest()


def group(rows,key):
    return [v for v in rows if all(v[k]==a for k,a in key.items())]


def one(rows,**key):
    matches = group(rows,key)
    assert len(matches)==1,key
    return matches[0]


def skills(rows,field='probe'):
    for r in rows:
        for v in r[field].values():
            assert v['cross'][0]==0
            assert all(len(v[k])==3 and all(0<=a<=192 for a in v[k]) for k in TASKS)
    return {space:{k:sum(sum(v[field][space][k]) for v in rows) for k in TASKS}
            for space in ('hidden','raw','output')}


def past():
    rows,old = read('past'),read('result',OLD)
    assert len(rows)==24
    report = {}
    for kind in ('live','cycle'):
        totals = []
        personal = []
        for j,t in enumerate((0,72,144)):
            r = [one(rows,kind=kind,t=t,seed=s) for s in SEEDS]
            for a in r:
                ref = one(old,seed=a['seed'],mode=kind)
                assert a['schedule']==ref['schedule'] and a['hits']==ref['hits'][3*j]
                assert a['loss']==ref['loss'][3*j]
            totals.append({k:skills(r,k) for k in ('probe','base','random')})
            personal.append([[sum(v['probe']['hidden'][k]) for k in TASKS] for v in r])
        gain = [b[0]-a[0] for a,b in zip(personal[0],personal[2])]
        report[kind] = dict(totals=totals,personal=personal,ridge_gain=gain,
                            criterion=sum(gain)>0 and sum(d>0 for d in gain)>=3)
    return report


def trace(seed,table):
    rows = read('events'+str(seed))
    active = table[seed,'free']
    proof = one(read('restart'),seed=seed)
    assert digest(rows)==proof['history']==active['history']
    assert proof['original']==proof['reloaded']!=proof['withdrawn']==proof['altered']
    first = next(r for r in rows if r['q'])
    assert proof['removed']==[first['c'],first['q'][0]] and proof['time']==first['t']
    assert [r['t'] for r in rows]==list(range(288))
    width = 2
    for r in rows:
        cost = len(r['q'])
        assert cost in (0,4) and all(96<=i<96+48*(1+r['t']//48) for i in r['q'])
        assert cost+r['steps']+r['paid']==12 and r['steps']>=4
        assert r['k'] in ('none','omit','question','generator')
        if r['k']=='none':
            assert not r['paid'] and r['delayed'] is None and r['contrast'] is None
            value = r['actual'][0]
        else:
            assert r['paid']==(2 if r['k']=='omit' else r['steps'])
            assert r['k']!='question' or cost==4
            assert r['k']!='generator' or r['g']==1
            value = r['delayed'][0]
        assert isclose(tanh(20*value),r['credit'],abs_tol=1e-12)
        assert r['adopt']==(r['k']=='generator' and value>0)
        assert abs(r['width']-width)<=int(r['adopt'])
        width = r['width']
    for c in range(3):
        bought = [j for r in rows if r['c']==c for j in r['q']]
        assert len(bought)==len(set(bought))==active['purchases'][c]
        assert sum(r['c']==c for r in rows)==active['focus'][c]
        assert sum(r['f']==c for r in rows)==active['follow'][c]
    for k,j in [('probes','paid'),('updates','steps'),('generated','g'),('adopted','adopt')]:
        assert sum(r[j] for r in rows)==active[k]
    policy = read('policy'+str(seed))
    assert set(policy)=={'gram','rhs','recipe'} and digest(policy)==active['policy']
    assert len(policy['recipe'])==width and all(len(r)==5 for r in policy['recipe'])
    assert len(policy['gram'])==len(policy['rhs'])==16
    assert policy['gram'][0][0]==288.5
    for i in range(4):
        assert isclose(policy['rhs'][0][i],sum(([r['credit']]+r['actual'])[i] for r in rows),
                       abs_tol=1e-11)
    core = one(read('core'),seed=seed)
    assert core['text']==8704 and core['protection']==one(read('core',OLD),root=seed)['protection']
    return rows


def course(table):
    assert len(table)==20
    trace_rows = [r for s in SEEDS for r in trace(s,table)]
    contrasts = {}
    for k in ('omit','generator','question'):
        rr = [v for v in trace_rows if v['k']==k]
        contrasts[k] = dict(n=len(rr),positive=sum(v['credit']>0 for v in rr),
                            early=mean(v['contrast'][0] for v in rr),
                            late=mean(v['delayed'][0] for v in rr),
                            reversals=sum(v['contrast'][0]*v['delayed'][0]<0 for v in rr))
    predictions = {}
    for j,k in enumerate(('loss','error','overconfidence')):
        predictions[k] = dict(model=mean((r['prediction'][j+1]-r['actual'][j])**2 for r in trace_rows),
                              zero=mean(r['actual'][j]**2 for r in trace_rows))
    report = {}
    skill = read('skill')
    for mode in MODES:
        rr = [table[s,mode] for s in SEEDS]
        for r in rr:
            assert r['manifest']==table[SEEDS[0],'free']['manifest']
            assert r['loss'][0]==table[r['seed'],'free']['loss'][0]
            assert sum(r['purchases'])+r['updates']+r['probes']==3456
            assert sum(r['focus'])==sum(r['follow'])==288
            assert len(r['late'])==3 and len(r['loss'])==7
            for i,t in enumerate((0,144,288)):
                measured = one(skill,mode=mode,seed=r['seed'],t=t)['measured']
                for j,v in enumerate(measured):
                    assert isclose(v[0],r['loss'][3*i][j]) and round((1-v[1])*144)==r['hits'][3*i][j]
        probes = [skills([one(skill,mode=mode,seed=s,t=t) for s in SEEDS]) for t in (0,144,288)]
        report[mode] = dict(late=mean(mean(r['late']) for r in rr),
                            personal=[mean(r['late']) for r in rr],retained=sum(sum(r['retained']) for r in rr),
                            curve=[mean(mean(r['loss'][i]) for r in rr) for i in range(7)],
                            hits=[sum(sum(r['hits'][i]) for r in rr) for i in range(7)],
                            answers=sum(sum(r['purchases']) for r in rr),skills=probes,
                            **{k:sum(r[k] for r in rr) for k in ('probes','updates','generated','adopted')})
    live = report['free']['late']
    return dict(modes=report,contrasts=contrasts,forecasts=predictions,
                beats_fixed=live<min(report[k]['late'] for k in ('cycle','weak')),
                beats_solo=live<report['solo']['late'])


def controls(table):
    cal,readers,layers = read('cal'),read('readers'),read('layers')
    assert len(cal)==72 and len(readers)==48 and len(layers)==12
    calibrated = {}
    for mode in (*MODES,'past'):
        calibrated[mode] = []
        for j in range(3):
            values = []
            for s in SEEDS:
                old = mode=='past'
                rec = one(cal,mode=mode,seed=s,t=j*(72 if old else 144))
                r = one(read('result',OLD),mode='live',seed=s) if old else table[s,mode]
                assert rec['history']==(digest(read('events'+str(s),OLD)) if old else r['history'])
                for c,d in enumerate(rec['scores']):
                    assert .25<=d['temperature']<=8
                    assert d['before']['hits']==d['after']['hits']==r['hits'][3*j][c]
                    assert isclose(d['before']['loss'],r['loss'][3*j][c],abs_tol=1e-11)
                    values.append(d)
            calibrated[mode].append({k:dict(loss=mean(q[k]['loss'] for q in values),
                brier=mean(q[k]['brier'] for q in values),hits=sum(q[k]['hits'] for q in values),
                wrong=sum(q[k]['very_wrong'] for q in values)) for k in ('before','after')})
    sensitivity,swaps = {},{}
    for k in ('past','free','cycle'):
        sensitivity[k] = {}
        for t in ('initial','half','end','layout'):
            items = [one(readers,kind=k,time=t,seed=s) for s in SEEDS]
            space_results = {}
            for space in ('hidden','raw','output'):
                sums = {m:[sum(sum(v['scores'][space][m][i]) for v in items) for i in range(8)]
                        for m in ('ridge','cross')}
                space_results[space] = dict(ridge=mean(sums['ridge']),cross=mean(sums['cross']),
                                           samples=sums,apart=sum(sum(v['apart'][space]) for v in items))
            sensitivity[k][t] = space_results
        items = [one(layers,kind=k,seed=s) for s in SEEDS]
        for v in items:
            if k!='past':
                ref = table[v['seed'],k]
                assert one(read('replay'),seed=v['seed'],mode=k)['history']==ref['history']
                assert [z[0] for z in v['grades']['11']]==ref['loss'][-1]
        swaps[k] = {m:dict(loss=mean(z[0] for v in items for z in v['grades'][m]),
                           accuracy=1-mean(z[1] for v in items for z in v['grades'][m]))
                    for m in ('00','01','10','11')}
    return dict(calibration=calibrated,sensitivity=sensitivity,swaps=swaps)


def expansion(table):
    counts = Counter()
    for s in SEEDS:
        row = one(read('dream'),seed=s)
        assert row['rollback_exact'] and row['costs']['dream_steps']==144
        assert row['dream_counterfactual']!=row['expansion_accepted']
        for k,field in [('specialist','expansion_accepted'),('dream','dream_accepted')]:
            delta = [a['correct']-b['correct'] for a,b in
                     zip(row['monitor'][k],row['monitor']['before'],strict=True)]
            ok = min(delta)>=0 and sum(delta)>0
            assert (ok and (k=='specialist' or row['expansion_accepted']))==row[field]
            counts[field] += int(row[field])
        for c,r in enumerate(row['test']['transitions']):
            assert r['old_correct']==table[s,'free']['hits'][-1][c]
            assert r['old_correct']+r['special_gained']-r['special_lost_old']==row['test']['specialist'][c]['correct']
            assert r['dream_retained_new']<=r['special_gained']
            counts.update(r)
    return dict(counts)


def crossed(table,repeat=False):
    pupils = tuple(range(48100,48104)) if repeat else SEEDS
    rows = read('repeat' if repeat else 'cross')
    if repeat:
        assert len(rows)==112
        rows = [r for r in rows if r['age']!='regular']
    assert len(rows)==96
    def cell(s,i,age,method):
        return one(rows,seed=s,rep=i,age=age,donor=method)
    donors = tuple(map(str,SEEDS))
    report = {}
    seen = set()
    for age in ('basic','grown'):
        for s in pupils:
            hashes = set()
            for i in range(2):
                start = cell(s,i,age,'cold')['initial']
                for method in (*donors,'cycle','cold'):
                    v = cell(s,i,age,method)
                    hashes.add(v['body'])
                    assert v['target']==table[SEEDS[0],'free']['manifest']['target']
                    assert v['initial']==start and v['turns']==72
                    assert sum(v['purchases'])+v['updates']+v['probes']==864
                    assert sum(v['focus'])==sum(v['follow'])==72 and len(v['late'])==3
                    assert v['incoming']==(table[int(method),'free']['policy'] if method in donors else None)
            assert len(hashes)==1 and seen.isdisjoint(hashes)
            seen.update(hashes)
        by_method = {}
        for m in (*donors,'cycle','cold','learned'):
            group_methods = donors if m=='learned' else [m]
            paired = [[mean(mean(cell(s,i,age,h)['late']) for h in group_methods)
                       for i in range(2)] for s in pupils]
            by_method[m] = dict(loss=mean(mean(v) for v in paired),
                accuracy=mean(sum(cell(s,i,age,h)['retained'])/576
                              for h in group_methods for s in pupils for i in range(2)),
                by_seed=[mean(v) for v in paired],by_repeat=list(map(mean,zip(*paired))),paired=paired)
        report[age] = by_method
    def loss(a,m):
        return report[a][m]['loss']
    def advantage(a,m,b,n):
        diff = [[x-y for x,y in zip(l,r)] for l,r in zip(report[a][m]['paired'],report[b][n]['paired'])]
        return dict(mean=loss(a,m)-loss(b,n),by_seed=list(map(mean,diff)),
                    by_repeat=list(map(mean,zip(*diff))),positive=sum(mean(q)>0 for q in diff))
    report['effects'] = dict(body=advantage('basic','cold','grown','cold'),
        teaching=advantage('basic','cold','basic','learned'),
        both=advantage('basic','cold','grown','learned'),
        teaching_after_growth=advantage('grown','cold','grown','learned'),
        body_after_teaching=advantage('basic','learned','grown','learned'),
        interaction=loss('grown','cold')+loss('basic','learned')-loss('grown','learned')-loss('basic','cold'))
    # Balanced sums of squares of the 16 matched cell means, conditional on development.
    for a in ('basic','grown'):
        z = report[a]
        mu = z['learned']['loss']
        row = z['learned']['by_seed']
        total = sum((x-mu)**2 for m in donors for x in z[m]['by_seed'])
        body = 4*sum((x-mu)**2 for x in row)
        teacher = 4*sum((z[m]['loss']-mu)**2 for m in donors)
        mixed = sum((x-row[j]-z[m]['loss']+mu)**2 for m in donors for j,x in enumerate(z[m]['by_seed']))
        assert isclose(total,body+teacher+mixed,abs_tol=1e-12)
        residual = sum((z[m]['paired'][j][i]-z[m]['by_seed'][j])**2
                       for m in donors for j in range(4) for i in range(2))
        z['spread'] = dict(body=body/total,method=teacher/total,mixed=mixed/total,
                           cell_sd=(total/16)**.5,repeat_sd=(residual/32)**.5)
    return report



def regular(table):
    rows = read('repeat')
    out = {}
    for mode in ('cold','cycle'):
        out[mode] = {}
        for age in ('basic','grown','regular'):
            rr = [one(rows,age=age,donor=mode,seed=s,rep=j)
                  for s in range(48100,48104) for j in range(2)]
            for r in rr:
                assert r['target']==table[SEEDS[0],'free']['manifest']['target']
                assert r['updates']+r['probes']+sum(r['purchases'])==864
                assert r['initial']==one(rows,seed=r['seed'],age=age,donor='cold',rep=r['rep'])['initial']
            out[mode][age] = dict(loss=mean(mean(v['late']) for v in rr),
                                  hits=sum(sum(v['retained']) for v in rr))
    return out


def summary():
    table = {(v['seed'],v['mode']):v for v in read('result')}
    data = dict(past=past(),course=course(table),controls=controls(table),
                expansion=expansion(table),cross=crossed(table),
                repeat=crossed(table,True),regular=regular(table))
    return json.loads(json.dumps(data,allow_nan=False))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('requires assertions')
    data = summary()
    if sys.argv[1:]==['--write']:
        (DATA/'summary.json').write_text(json.dumps(data,allow_nan=False,indent=2,sort_keys=True)+'\n')
    assert data==read('summary')
    print('PT11AO verified',data['past']['live']['criterion'],
          data['course']['beats_fixed'],data['course']['beats_solo'])
