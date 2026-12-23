"""Independent arithmetic and provenance checks for the PT11AQ archive."""
from pathlib import Path
import math
import sys
import json
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]/'docs/evidence/pt11'
PARENT = ROOT/'exploration11ap'
DATA = ROOT/'depth11aq'
SEEDS = (16521,16522,17521,17522)


def read(name,folder=DATA):
    return json.loads((folder/(name+'.json')).read_text())


def subset(rows,**filters):
    return [v for v in rows if all(v[k]==a for k,a in filters.items())]


def one(rows,**filters):
    v, = subset(rows,**filters)
    return v


def close(a,b):
    return math.isclose(a,b,abs_tol=1.e-12,rel_tol=1.e-10)


def compare(values,names):
    base,*controls = names
    wins = [all(v[base]<v[c] for c in controls) for v in values]
    return dict(wins=sum(wins),passed=sum(wins)>=3 and all(
        mean(v[base] for v in values)<mean(v[c] for v in values) for c in controls))


def average(lines):
    assert all(v.keys()==lines[0].keys() for v in lines)
    return {k:mean(r[k] for r in lines) for k in lines[0]}


def study(media):
    runs = subset(read('run'),media=media)
    scores = subset(read('score'),media=media)
    assert len({tuple(v['manifests']) for v in runs})==1
    assert len(runs)==4 and len({v['state'] for v in runs})==4
    lines,fees = [],[]
    for seed in SEEDS:
        parent = one(read('life',PARENT),seed=seed)
        r = one(runs,seed=seed)
        assert r['student']!=r['state'] and len(r['steps'])==len(r['prefix'])==4
        if media=='sensor':
            guard = one(read('guard'),seed=seed)
            assert guard['key']==r['source'] and guard['old']==parent['seals'][-1]
            assert guard['origin']==parent['origin'] and guard['experts']==len(parent['goals'])
            assert guard['checks']==guard['experts']*720 and r['examples']==[336,168,196]
            assert guard['rare']==720*sum(v[0]<=5 for v in parent['goals'].values())
            assert r['state']!=guard['reduced']
        else:
            assert r['source']==parent['seals'][-1]
        records = subset(scores,seed=seed)
        n = r['examples'][-1]
        allcases = one(records,group='all')
        s = allcases['scores']
        assert allcases['n']==n==sum(r['steps'])
        assert close(r['depth'],sum((j+1)*v for j,v in enumerate(r['steps']))/n)
        assert close(s['d4'],r['prefix'][-1])
        assert close(r['random'],sum(a*b for a,b in zip(r['steps'],r['prefix']))/n)
        for groups in [('familiar','transfer'),tuple(v['group'] for v in records
                if v['group'].startswith('person')),('steady','change')]:
            parts = [v for v in records if v['group'] in groups]
            if not parts:
                continue
            assert sum(v['n'] for v in parts)==n
            for k in s:
                assert close(s[k],sum(v['scores'][k]*v['n'] for v in parts)/n)
        lines.append(s)
        fees.append(dict(dynamic=s['adaptive']+(r['depth']-1)*r['price'],
                         fixed=s['d'+str(r['fixed'])]+(r['fixed']-1)*r['price'],
                         random=r['random']+(r['depth']-1)*r['price'],steps=r['depth']))
    partial = {}
    for group in ('transfer','familiar','change','steady'):
        items = subset(scores,group=group)
        if items:
            partial[group] = {k:mean(v['scores'][k] for v in items) for k in
                ('d1','d4','sleep','mean','reader','adaptive','review')}
    shared = [k for k in lines[0] if all(k in v for v in lines)]
    return dict(scores=average([{k:s[k] for k in shared} for s in lines]),cost=average(fees),
                examples=runs[0]['examples'],detail=partial,
                depth=compare(lines,('d4','d1','single')),
                choice=compare(fees,('dynamic','random','fixed')),
                dream=compare(lines,('sleep','d1','shuffled','review')),
                gate=compare(lines,('d4','constant')),
                transfer=compare([v['scores'] for v in subset(scores,group='transfer')],
                                 ('d4','d1','single')))


def valuation():
    outcome = []
    evidence = []
    skipped = []
    for seed in SEEDS:
        m = one(read('missed'),seed=seed)
        trials = sorted(subset(read('trial'),seed=seed),key=lambda v:v['block'])
        assert [v['block'] for v in trials]==list(range(4))
        rows = [r for t in trials for r in t['trials']]
        evidence.extend(rows)
        assert len(rows)==96 and len(set(v[0] for v in rows))==96
        assert not {v[0] for v in rows}&set(m['pool']) and len(set(m['pool']))==144
        assert all(close(r[3],(1-r[6])*r[1]+r[6]*r[2]) and 0<=r[6]<=1 for r in rows)
        values = subset(read('value'),seed=seed)
        assert len(values)==5 and len(set(v['before'] for v in values))==1
        for v in values:
            assert len(v['ids'])==len(set(v['ids']))==72 and set(v['ids'])<=set(m['pool'])
            if v['name']=='own':
                assert set(m['omitted'])==set(m['pool'])-set(v['ids'])
        assert len(m['omitted'])==len(m['gains'])==72
        skipped.extend(m['gains'])
        outcome.append({v['name']:v['after'] for v in values})
    return dict(after=average(outcome),beats=compare(outcome,('own','prior','now','later','uniform')),
                forecast=[mean((row[k]-row[5])**2 for row in evidence) for k in (1,2,3)]+
                         [mean(row[5]**2 for row in evidence)],
                revised=sum(r[4]*r[5]<0 for r in evidence),trials=len(evidence),
                omitted=len(skipped),positive=sum(v[1]>0 for v in skipped),
                late=mean(v[1] for v in skipped))


def summary():
    assert read('core')==read('core',PARENT)
    assert len(read('guard'))==len(read('core'))==4 and len(read('run'))==8
    return {**{k:study(k) for k in ('sensor','video')},'value':valuation()}


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('requires assertions')
    result = summary()
    if sys.argv[1:]==['--write']:
        (DATA/'summary.json').write_text(json.dumps(result,allow_nan=False,sort_keys=True,indent=2)+'\n')
    assert result==read('summary')
    print('PT11AQ verified', {k:[result[k][n]['passed'] for n in ('depth','choice','dream')]
                              for k in ('sensor','video')})

