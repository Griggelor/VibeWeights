"""Recompute the GA interventions and use-level gains with the FZ audit simulator."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from random import Random
import runpy

fz = runpy.run_path(str(Path(__file__).with_name('verify_fz.py')))
wire, worlds, words = fz['wire'], fz['WORLDS'], fz['WORDS']
PIN = 'ae4bf1f083f99cda072d0e2623d92bd56c64c541bcea07920f4ceca16d415942'
ARMS = ['before','local','table','full','pooled','filtered']


def learn(seed,world,stage):
    draws = Random(f'fz-paid-{stage}-{seed}')
    head,feedback = Counter(),defaultdict(list)
    for word,time,returns in fz['scenes'](seed,stage,world,8):
        a = draws.randrange(2)
        value = returns[a]
        feedback[word].append((a,value))
        head[word] += value*(-1)**a
        head[time] += value*(-1)**a
    return head,feedback


def direction(rows):
    x,y = ([v for i,v in rows if i==a] for a in range(2))
    if not x or not y:
        return 0
    return (sum(x)/len(x)>sum(y)/len(y))-(sum(x)/len(x)<sum(y)/len(y))


def simulate(seed,world):
    donor = fz['learn'](seed,'donor')[0]
    prior,first = learn(seed,world,'local')
    a,left = learn(seed,world,'first')
    b,right = learn(seed,world,'second')
    local = prior.copy()
    local.update(a)
    local.update(b)
    table = {}
    for w in words:
        reports = first[w]+left[w]+right[w]
        q = [[n for action,n in reports if action==i] or [0] for i in range(2)]
        table[w] = int(sum(q[1])/len(q[1]) > sum(q[0])/len(q[0]))
    changes = []
    copy,pooled,filtered = [local.copy() for _ in range(3)]
    for w in sorted(words,key=lambda k:(abs(prior[k]),k))[:2]:
        x = donor[w]
        simple = x if direction(left[w]+right[w])*x>0 else 0
        votes = [direction(z[w])*x for z in (left,right)]
        scale = 0 if min(votes)<0 else sum(v>0 for v in votes)
        value = int(x*scale/2)
        copy[w] += x
        pooled[w] += simple
        filtered[w] += value
        changes.append([w,x,simple,scale,value])
    size = len(wire(['ft-delta-1',sorted(c[:2] for c in changes)]))
    plans, results = [], []
    cases = list(fz['scenes'](seed,'exam',world,16))
    possible = sum(sum(g) for _,_,g in cases)
    for head in (prior,local,None,copy,pooled,filtered):
        hits = set()
        plan = []
        for j,(w,t,g) in enumerate(cases):
            action = table[w] if head is None else int(head[w]+head[t]<0)
            hits.update((j,action,i) for i in range(g[action]))
            plan.append(('geprueft','freigegeben')[action])
        plans.append(plan)
        results.append(hits)
    totals = [[len(h),possible-len(h),80-possible,32,len(h-results[1]),len(results[1]-h)] for h in results]
    return [seed,world,size,changes,totals],plans


def verify():
    rows,decisions,summary = [],[],{}
    for seed in range(13001,13025):
        for world in worlds:
            row,plans = simulate(seed,world)
            rows.append(row)
            decisions.append(plans)
    for world in worlds:
        comparisons = {}
        for j,arm in enumerate(ARMS[1:-1],1):
            delta = [out[5][0]-out[j][0] for _,k,_,_,out in rows if k==world]
            comparisons[arm] = [sum(delta),sum(d>0 for d in delta),sum(d<0 for d in delta)]
        summary[world] = dict(diffs=comparisons,passed=all(min(d,w-l)>0
                             for d,w,l in comparisons.values()))
    expected = dict(schema='vw-ga-1',arms=ARMS,fields=['right','lost','silent','contacts','gained','dropped'],
                    costs=dict(donor=64,local=48,later=16),replay=sha256(wire(decisions)).hexdigest(),
                    rows=rows,summary=summary,passed=all(s['passed'] for s in summary.values()))
    raw = Path(__file__).with_name('filter11ga.json').read_bytes()
    if sha256(raw).hexdigest()!=PIN or raw!=wire(expected)+b'\n':
        raise ValueError('GA evidence mismatch')
    print('GA: 72 trials, 6912 choices, signed feedback, application sets and SHA agree')


if __name__=='__main__':
    verify()
