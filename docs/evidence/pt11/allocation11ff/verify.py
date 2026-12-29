"""Reconcile the seven committed reports without importing models or reading R2."""
from collections import Counter
from copy import deepcopy
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from re import fullmatch

import verify_paths
import verify_scope

HERE = Path(__file__).resolve().parent
NAMES = ('shared11ff','strategy11ff2','reopen11fg','context11fh','scope11fi','paths11fj','native11fj')
PROFILES = ('routine','fault','shift','kin')
GROUPS = ('stable','swap','collapse','recover')


def require(ok, label):
    if not ok:
        raise ValueError(label)


def pin(s):
    return type(s) is str and fullmatch('[a-f0-9]{64}',s)


def counts(v, n):
    require(type(v) is list and len(v)==n and all(type(x) is int and x>=0 for x in v),'counts')


def panel(d, schema, start, stop, profiles, key):
    rows = d['rows']
    require(d['schema']==schema and type(d['published']) is int and d['published']==0,'scope')
    expected = product(range(start,stop),GROUPS,profiles)
    require(Counter((r['seed'],r['group'],r['profile']) for r in rows)==Counter(expected),'panel')
    parents = {}
    for r in rows:
        require(pin(r['parent']) and pin(r[key]),'pins')
        require(parents.setdefault((r['seed'],r['group']),r['parent'])==r['parent'],'parent')
    return rows


def allocations(a,b):
    old = panel(a,'vw-ff-1',288,304,PROFILES,'stamp')
    fresh = panel(b,'vw-ff2-1',320,368,PROFILES,'plans')
    require(a['base']==b['base'] and a['initiative']==b['initiative']
            and [a['base']['spent'],a['initiative']['spent']]==[574,576],'calibration')
    require(b['training']==sha256((HERE/'shared11ff.json').read_bytes()).hexdigest(),'training')
    arms = ('fa2','fe','previous','split','sequential','joint','masked')
    net = Counter()
    training = 0
    for r in old:
        require(set(r['arms'])==set(arms),'controls')
        for k in arms:
            s = r['arms'][k]
            require(pin(s['model']) and pin(s['proof']),'receipt')
            counts([s[t] for t in ('verify','own','teach','missing','paid')],5)
            require(s['paid']==s['verify']+s['own']+2*s['teach']<=6
                    and s['missing']<=s['paid']-s['teach'],'money')
            for name in ('regular','change'):
                counts(s[name],3)
                require(sum(s[name])==640,'uses')
            net[k] += s['regular'][0]-4*s['regular'][1]
            if k in ('joint','split'):
                training += s['paid']
    require(a['net']=={k:v/len(old) for k,v in net.items()} and
            a['passed'] is (net['joint']>max(net[k] for k in arms[:5])),'FF')
    require(training==b['paired_units']==3028,'learning costs')
    controls = ('fe','split','joint','matched')
    total,spent = Counter(),Counter()
    by_start = {s:Counter() for s in range(320,368)}
    for r in fresh:
        scores = r['scores']
        require(set(scores)==set(controls) and len(r['selection'])==3 and
                set(r['selection'])<={'joint','split'},'selection')
        require(scores['matched'][0]==scores['split'][0],'matched costs')
        for k in controls+('learned',):
            s = scores[r['selection'][1] if k=='learned' else k]
            counts(s,7)
            require(max(s[1:3])<=s[0]<=6 and max(sum(s[3:5]),sum(s[5:]))<=640,'budget')
            spent[k] += s[0]
            total[k] += s[3]-4*s[4]
            by_start[r['seed']][k] += s[3]-4*s[4]
    require([spent[k] for k in controls+('learned',)]==[4608,4434,4608,4434,4478],'paid')
    require(b['means']=={k:v/len(fresh) for k,v in total.items()},'FF2 net')
    wins = {}
    for k in ('joint','split'):
        diffs = [s['learned']-s[k] for s in by_start.values()]
        wins[k] = [sum(x>0 for x in diffs),diffs.count(0),sum(x<0 for x in diffs)]
    require(wins==b['wins'] and b['confirmed'] is (total['joint']>max(total['fe'],total['split']))
            and b['passed'] is (total['learned']>max(total['joint'],total['split'])
                                and all(w>l for w,_,l in wins.values())),'FF2 decision')


def reopen(d):
    rows = panel(d,'vw-fg-1',304,320,PROFILES[:3],'evidence')
    require(d['prior']==[40,248] and d['sources']==[['first',[37,3,13,235]],
            ['second',[23,17,92,156]]],'prior')
    sessions = d['sessions']
    require(len(sessions)==5 and len({s[1] for s in sessions})==5,'restarts')
    for i,(rev,key,answer,reason) in enumerate(sessions):
        expected = ['pilot','alias'] if i in (0,4) else [None,'new-evidence']
        require(i==rev and pin(key) and [answer,reason]==expected,'restart')
    require([sum(r[k] for r in rows) for k in ('cases','changed')]==[541,33],'cases')
    totals = {k:[0,0,0] for k in ('continue','simple','learned')}
    for r in rows:
        counts([r['changed'],r['cases']],2)
        require(r['changed']<=r['cases'] and (r['changed']==0 or r['profile']=='shift'),'changes')
        s = r['scores']
        require(set(s)=={'closed','first','together','second','released'},'phases')
        base = s['closed']['continue']
        require(base[2]==0 and s['closed']==s['released'],'release')
        for phase,v in s.items():
            require(set(v)==set(totals) and v['continue']==base,'reference')
            for k,t in v.items():
                counts(t,3)
                require(sum(t)==sum(base) and t[0]<=base[0] and t[1]<=base[1],'applications')
                if phase in ('closed','released'):
                    require(base==t,'restoration')
                else:
                    for i,x in enumerate(t):
                        totals[k][i]+=x
        require(s['first']['learned']==s['together']['learned'] and
                all(s[p]['simple']==s[p]['learned'] for p in ('first','second')),'source effect')
    net = {k:t[0]-4*t[1] for k,t in totals.items()}
    require(d['totals']==totals and d['net']==net and d['passed'] is (
            net['learned']>net['continue'] and totals['learned'][0]>totals['simple'][0]),'FG')


def faults(a,b,c):
    cuts = ((0,'rows.0.seed',303),(0,'rows.0.arms.fe.paid',7),(0,'net.fe',0),
            (0,'rows.0.arms.joint.change.0',0),(1,'paired_units',0),(1,'confirmed',False),
            (1,'passed',True),(1,'rows.0.scores.matched.0',1),(1,'wins.split.0',0),
            (1,'rows.0.selection.1','oracle'),(2,'sessions.1.2','pilot'),(2,'prior.0',0),
            (2,'rows.0.scores.released.learned.0',0),(2,'totals.learned.1',0))
    for which,path,x in cuts:
        reports = [a,b,c]
        v = reports[which] = deepcopy(reports[which])
        steps = [int(s) if s.isdigit() else s for s in path.split('.')]
        for step in steps[:-1]:
            v = v[step]
        v[steps[-1]] = x
        try:
            if which==2:
                reopen(reports[2])
            else:
                allocations(*reports[:2])
        except ValueError:
            continue
        raise RuntimeError('undetected '+path)
    return len(cuts)


def main():
    files = json.loads((HERE/'index.json').read_bytes())['files']
    require(set(files)=={n+'.json' for n in NAMES},'inventory')
    reports = []
    for name in NAMES:
        raw = (HERE/(name+'.json')).read_bytes()
        require(files[name+'.json']==dict(bytes=len(raw),sha256=sha256(raw).hexdigest()),name)
        reports.append(json.loads(raw))
    a,b,c,h,i,j,n = reports
    allocations(a,b)
    reopen(c)
    caught = faults(a,b,c)+verify_scope.faults(h,i)+verify_paths.faults(j,n)
    print(len(reports),'reports,',caught,'mutations rejected, OK')


if __name__=='__main__':
    main()
