"""Reconstruct reports, online forecasts, sealed actions and their exact utility."""
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
from random import Random
import runpy

ROOT = Path(__file__).resolve().parent
gg = runpy.run_path(str(ROOT.parent/'social11gf'/'verify_gg2.py'))
WORDS = gg['WORDS']
PIN = '3cfac2a4ac7243d0a503ee4ad92e2271502fdfa48f3cc96993fd4227e4def938'
NAMES = ('constant', 'visibility', 'truth', 'demand')
METHODS = ('chosen', 'blind', 'full', 'short', 'always', 'opposite', 'withdrawn')


def packed(bits):
    return sum(int(v)*2**j for j,v in enumerate(bits))


def situation(seed, world):
    seq, n = divmod(seed-15761, 16)
    d = Random(f'gu-need-{seq}').sample([1,1,2,4], 4)
    if n < 8:
        world = 'constant'
    if world == 'demand':
        i,j = d.index(1),d.index(4)
        d[i],d[j] = 4,1
    return d, (2 if world == 'visibility' else 4, 2 if world == 'truth' else 4)


def event(seed, i, visit, test, proposed, rates):
    rng = Random(f'gu-{seed}-{WORDS[i]}-{visit}-{test}')
    high = rng.randrange(2)
    large, small = rng.randrange(4,6),rng.randrange(1,4)
    outcomes = []
    for side,(p,q) in enumerate((rates,(4,3))):
        # Four disjoint intervals with independent marginal probabilities.
        lengths = (p*q,p*(5-q),(5-p)*q,(5-p)*(5-q))
        at = rng.randrange(25)
        category = sum(at >= sum(lengths[:j]) for j in (1,2,3))
        size = large if proposed[i] == (high ^ side) else small
        outcomes.append((int(category < 2), size if category == 0 else 0,
                         size if category % 2 == 0 else 0))
    return outcomes


def forecast(history):
    n = 4*len(history)
    return [(F(1+sum(h[i][0] for h in history), n+2),
             F(1+sum(h[i][1] for h in history), 2+sum(h[i][0] for h in history)))
            for i in (0,1)]


def penalty(prior, counts):
    total = 0
    for (p,q),(observed,valid) in zip(prior,counts,strict=True):
        total += observed*(1-p)**2+(4-observed)*p*p
        total += valid*(1-q)**2+(observed-valid)*q*q
    return total


def policies(seed,world,prediction,record,memory):
    demand, rates = situation(seed, world)
    signals = [event(seed,i,s,False,prediction,rates)[s] for s in (0,1) for i in range(4)]
    visible = [s for s,_,_ in signals]
    numbers = [n for _,n,_ in signals]
    answers,windows = [],[]
    for blind,(past,losses) in enumerate(memory):
        pair = [(4 if blind else sum(visible[i:i+4]),sum(v > 0 for v in numbers[i:i+4])) for i in (0,4)]
        losses.append(penalty(forecast(past),pair)-penalty(forecast(past[-4:]),pair))
        past.append(pair)
        recent = sum(losses[-4:]) > 0
        windows.append(recent)
        answers.append(forecast(past[-4:] if recent else past))
    seen = memory[0][0]
    answers.extend((forecast(seen),forecast(seen[-4:])))
    rates_saved = [[round(p*1000000),round(q*1000000)] for ((p,q),_) in answers]
    select = [trial[0][1] >= trial[1][1] for trial in answers]+[True,False,False]
    base = [seed,world,demand,packed(prediction),packed(visible),numbers,
            packed(windows),packed(select),rates_saved]
    totals = [0]*4
    for i,count in enumerate(demand):
        for visit in range(count):
            outcomes = event(seed,i,visit,True,prediction,rates)
            for k,(_,_,v) in enumerate(outcomes):
                totals[k] += v
                if count == 1:
                    totals[k+2] += v
    record.append(base+[totals])
    return [[prediction[i] if keep else 1-prediction[i]
             for i,n in enumerate(demand) for _ in range(n)] for keep in select]


def totals(rows):
    by_series = {}
    uses,rare,changes = [0]*7,[0]*7,[0]*7
    errors = [[0,0] for _ in range(4)]
    for seed,world,_,_,_,_,_,selected,estimates,hits in rows:
        series = (seed-15761)//16
        votes = [(selected//2**k)%2 for k in range(7)]
        prior,score = by_series.setdefault(series, ({},[0]*7))
        for i,v in enumerate(votes):
            right = hits[1-v]
            uses[i] += right
            score[i] += right
            rare[i] += hits[3-v]
            if world in prior and prior[world][i] != v:
                changes[i] += 1
        prior[world] = votes
        target = situation(seed,world)[1]
        for j,est in enumerate(estimates):
            for i,m in enumerate(target):
                errors[j][i] += (m*200000-est[i])**2
    wins = [[sum(s[0]>s[j] for _,s in by_series.values()),
             sum(s[0]<s[j] for _,s in by_series.values())] for j in range(7)]
    return dict(changes=changes,right=uses,rare=rare,wins=wins,squared=errors)


def verify():
    rows,plans = [],[]
    head = gg['fit']()
    for seq in range(32):
        h = gg['history'](500000+seq,'both')
        prediction = [int(gg['score'](head,h,w) < 0) for w in WORDS]
        records = {w:[([],[]),([],[])] for w in NAMES}
        for seed in range(15761+seq*16,15777+seq*16):
            for world in NAMES:
                plans += policies(seed,world,prediction,rows,records[world])
            if rows[-3][5] != rows[-2][5] or plans[-20] != plans[-13]:
                raise ValueError('different observations or raw policies')
    summary = {}
    for period in (0,1):
        block = [r for r in rows if ((r[0]-15761)//8)%2 == period]
        for name in NAMES+('paired',):
            worlds = NAMES[1:3] if name == 'paired' else [name]
            summary[name+str(period)] = totals([r for r in block if r[1] in worlds])
    result = summary['paired1']
    w,l = result['wins'][1]
    correct,blind,full,short = result['right'][:4]
    errors = [summary[k+'1']['squared'] for k in NAMES[1:3]]
    passed = correct > blind and w > l and all(e[0][1] < e[1][1] for e in errors)
    expected = dict(schema='vw-gu-1',gg2=gg['PIN'],arms=METHODS,rows=rows,
                    replay=gg['digest'](plans),isolated=gg['digest'](plans[::7]),
                    summary=summary,passed=passed,general=passed and correct>=full and correct>=short)
    actual = (ROOT/'visibility11gu.json').read_bytes()
    if gg['wire'](expected)+b'\n' != actual or sha256(actual).hexdigest() != PIN:
        raise ValueError('inconsistent GU evidence')
    print('GU matched FT histories, rates, 114688 choices and withdrawals agree')


if __name__ == '__main__':
    verify()
