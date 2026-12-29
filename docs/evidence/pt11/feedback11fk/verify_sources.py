"""Recompute PT11FL independently from recorded case outcomes. Stdlib only."""
from collections import Counter
from copy import deepcopy
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
import json
from random import Random
from re import fullmatch

WORLDS = ('campus','kitchen','port','space')
GROUPS = ('stable','swap','recover','collapse')
ARMS = ('first','overall','recent','paid','adapt')


def require(ok, label):
    if not ok:
        raise ValueError(label)


def raw(data):
    return json.dumps(data,sort_keys=True,separators=(',',':'),allow_nan=False).encode()


@lru_cache(maxsize=1024)
def demand(seed, turn):
    layout = Random(seed*100000+12)
    order = list(WORLDS)
    layout.shuffle(order)
    preferred = {w:layout.randrange(2) for w in order}
    rng = Random(seed*100000+turn*100+97)
    return Counter((w,preferred[w] ^ (rng.random()>=.8))
                   for w in rng.choices(order,[10,5,2,1],k=32))


def inspect_case(seed, case):
    group,profile,world,cue,correct,change,a,b,n,keep = case
    require(group in GROUPS and profile in ('routine','fault','shift')
            and fullmatch('nova[a-t][ab]',cue),'case')
    t,side = ord(cue[4])-97, int(cue[-1]=='b')
    i = WORLDS.index(world)*2+side
    require(type(n) is int and n==demand(seed,t)[world,side],'demand')
    base = seed*100000+100*t
    rng = Random(base+77+i)
    require(change is (rng.random()<.2 and profile=='shift'),'meaning')
    rates = (.07,.31) if seed%8<4 else (.31,.07)
    require(type(correct) is bool and type(keep) is bool,'verdict')
    for vote,p in zip((a,b),rates):
        require(vote is (correct ^ (rng.random()<p)),'vote')
    labels = Random(base+2)
    truth = [labels.randrange(2) for _ in range(8)][i]
    return ('doctor','pilot')[truth ^ change ^ (not correct)]


def calibration(rows, second):
    prior, counts = [0,0], {}
    for row in rows:
        for case in row['cases']:
            correct = case[4]
            prior[correct] += 1
            for name,vote in zip(('first',row['second']),case[6:8]):
                counts.setdefault(name,[0]*4)[2*correct+vote] += 1
    if not counts:
        return 'first',None
    order = sorted(counts)
    if second not in counts:
        order.append(second)
        counts[second] = [0]*4
    def rate(name):
        c = counts[name]
        return Fraction(c[0]+c[3],sum(c)) if sum(c) else -1
    best = second if rate(second)>rate('first') else 'first'
    return best,[prior,[[s,counts[s]] for s in order]]


def tally(row, policy, overall, recent):
    scores = {k:[0]*4 for k in ARMS}
    for case in row['cases']:
        correct,_,a,b,n,keep = case[4:]
        votes = {'first':a,row['second']:b}
        expected = a
        if policy:
            (wrong,right),table = policy
            odds = Fraction(right+1,wrong+1)
            for s,v in votes.items():
                c = dict(table)[s]
                odds *= Fraction((c[2+v]+1)*(sum(c[:2])+2),(c[v]+1)*(sum(c[2:])+2))
            expected = odds>=4
        require(keep is expected,'posterior')
        for arm,use in zip(ARMS,(a,votes[overall],votes[recent],correct if a!=b else a,keep)):
            scores[arm][2 if not use else int(not correct)] += n
        scores['paid'][3] += a!=b
    require(raw(row['scores'])==raw(scores),'score or payment')


def storage(data):
    s = data['storage']
    seed = s['seed']
    row = data['series']['switch'][seed-448]
    case = row['cases'][0]
    basis = s['basis']
    require(seed==449 and s['policy']==row['policy'] and basis['events']==[]
            and basis['case'][:2]==case[2:4] and basis['case'][6]=='withdrawn'
            and basis['parent']==data['parents'][seed-448][GROUPS.index(case[0])],'basis')
    events, sizes, sessions = [], [], []
    total = 0
    answer = inspect_case(seed,case)
    for i in range(129):
        if i==128:
            events.append(['first','release',138,None,'v127'])
        elif i:
            events.append(['first','v'+str(i),10+i,False,None])
        packed = raw(dict(basis,events=events))
        total += len(packed)
        if i in (0,1,8,32,64,127,128):
            sizes.append([i,len(packed),total])
        if i in (0,127,128):
            result = [None,'new-evidence'] if i==127 else [answer,'alias']
            sessions.append([i,sha256(packed).hexdigest(),*result])
    orphan = len(raw(dict(basis,events=events+[['first','future',139,False,None]])))
    sizes.append([128,len(packed),total+orphan])
    require(s['sizes']==sizes and s['orphan']==orphan and s['loose']==len(packed),'bytes')
    require(s['sessions']==sessions+[sessions[-1]],'sessions')
    require(s['blocked']==dict(update='observation not recorded',missing='missing object',
            late='old, repeated or dependent observation',stale='wrong timeline anchor',
            damaged='wrong timeline anchor',future='wrong timeline anchor'),'recovery')


def check(data):
    require(data['schema']=='vw-fl-1' and type(data['published']) is int
            and data['published']==0 and len(data['parents'])==16,'scope')
    require(set(data['net'])==set(data['series'])=={'switch','new','kin'},'series')
    base = data['series']['switch']
    for name,rows in data['series'].items():
        require(len(rows)==16 and sum(len(r['cases']) for r in rows)==690,'coverage')
        for i,row in enumerate(rows):
            seed = 448+i
            second = 'newcomer' if name=='new' and i>=8 else 'second'
            require(row['seed']==seed and row['second']==second,'order')
            require(row['rejected']==(len(row['cases']) if name=='kin' else 0),'ancestry')
            if name=='switch':
                parents = data['parents'][i]
                require(len(parents)==4 and all(fullmatch('[0-9a-f]{64}',p) for p in parents),'parent')
                original, ids = {}, set()
                for case in row['cases']:
                    key = case[0],case[2],case[3]
                    require(tuple(case[:4]) not in ids,'duplicate')
                    ids.add(tuple(case[:4]))
                    answer = inspect_case(seed,case)
                    require(original.setdefault(key,answer)==answer,'answer changed')
            else:
                cut = -1 if name=='new' and i>=8 else None
                require(raw([c[:cut] for c in row['cases']])==
                        raw([c[:cut] for c in base[i]['cases']]),'unpaired cases')
            overall,_ = calibration(rows[:i],second)
            recent,policy = calibration(rows[max(i-4,0):i],second)
            require((overall,recent)==(row['overall'],row['recent'])
                    and raw(policy)==raw(row['policy']),'calibration')
            tally(row,policy,overall,recent)
        totals = []
        for start in (0,4):
            scores = {arm:0 for arm in ARMS}
            for row in rows[start:]:
                for arm,(r,w,_,p) in row['scores'].items():
                    scores[arm] += r-4*w-p
            totals.append(scores)
        require(raw(data['net'][name])==raw(totals),'net')
    storage(data)
    require(data['passed'] is all(t['adapt']>max(t['overall'],t['recent'])
                                  for t in data['net']['switch']),'criterion')


def faults(data):
    check(data)
    changes = [
        ('series','switch',0,'cases',0,8,-1),
        ('series','switch',1,'cases',0,6,None),
        ('series','switch',2,'cases',0,9,None),
        ('series','new',8,'policy',0,0,-1),
        ('series','new',8,'second','second'),
        ('series','kin',0,'rejected',0),
        ('series','switch',1,'scores','paid',3,0),
        ('net','switch',1,'overall',0),
        ('storage','sessions',3,2,None),
        ('storage','sizes',5,2,0),
        ('storage','blocked','future','accepted'),
        ('passed',not data['passed'])]
    for *path,key,value in changes:
        mutated = deepcopy(data)
        node = mutated
        for part in path:
            node = node[part]
        node[key] = value
        try:
            check(mutated)
        except ValueError:
            continue
        raise ValueError('mutation accepted: '+str(path))
    return len(changes)
