"""Audit FK truth reassignment and recompute paired FQ diagnostics without models."""
from collections import Counter
from copy import deepcopy
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from random import Random
import re

HERE = Path(__file__).resolve().parent
SOURCE = '0f29884efc73c0e2e255e9920d39a87bcf38928dbf5b902bf18284a03fc91c3e'
SEEDS = range(464,496)
HEADS = ('fk','shuffled','plain')
PLANS = ('split','matched')
OTHERS = ('split','matched','shuffled','plain')


def require(ok, label):
    if not ok:
        raise ValueError('FQ '+label)


def pin(s):
    return type(s) is str and re.fullmatch('[a-f0-9]{64}',s)


def calibration(data):
    raw = (HERE/'outcome11fk.json').read_bytes()
    require(sha256(raw).hexdigest()==SOURCE==data['source'],'training source')
    prior = json.loads(raw)
    heads = data['heads']
    require(set(heads)==set(HEADS) and all(pin(v) for v in heads.values())
            and len(set(heads.values()))==3 and heads['fk']==prior['head'],'heads')
    rng = Random(464)
    distribution = {}
    for action in ('keep','check','teach'):
        answers = [truth for start in prior['training'] for entry in start['entries']
                   for _,what,_,truth in (entry[-1] or ()) if what==action and truth is not None]
        permuted = answers.copy()
        rng.shuffle(permuted)
        changed = sum(a!=b for a,b in zip(answers,permuted,strict=True))
        distribution[action] = [len(answers),sum(answers),changed]
    require(sum(v[0] for v in distribution.values())==396 and type(data['changed']) is int
            and sum(v[2] for v in distribution.values())==data['changed'],'permutation')
    return distribution


def inspect_rows(rows):
    grid = product(SEEDS,('stable','swap','recover','collapse'),('routine','fault','kin','shift'))
    require([(r['seed'],r['group'],r['profile']) for r in rows]==list(grid),'grid')
    seen = set()
    for r in rows:
        scores,choices = r['scores'],r['choices']
        require(type(choices) is list and len(choices)==3 and all(c in PLANS for c in choices)
                and set(scores)==set(PLANS),'frozen choices')
        require(pin(r['proof']) and r['proof'] not in seen,'receipt')
        seen.add(r['proof'])
        for plan,v in scores.items():
            require(type(v) is list and len(v)==7 and all(type(x) is int and x>=0 for x in v),'counts')
            paid,own,missing,right,wrong,shifted,errors = v
            require(max(own,missing)<=paid<=6 and (plan!='split' or own<=2 and paid-own<=4),'spend')
            require(right+wrong<=640 and shifted+errors<=640,'uses')
        split,matched = (scores[p] for p in PLANS)
        require(split[0]==matched[0],'different prices')
        require(type(r['fallback']) is bool and (not r['fallback'] or
                (split==matched and choices==['split']*3)),'fallback')
    return {h:Counter(r['choices'][i] for r in rows) for i,h in enumerate(HEADS)}


def summarize(rows):
    """Report differences in FK's favour. Rank starts per comparison and condition."""
    results = {}
    for name,i in [('regular',3),('change',5)]:
        results[name] = {}
        for price in (2,4,8):
            values = {a:Counter() for a in ('fk',*OTHERS)}
            differences = Counter()
            affected = Counter()
            for row in rows:
                plans = dict(zip(HEADS,row['choices'],strict=True),split='split',matched='matched')
                for arm,plan in plans.items():
                    v = row['scores'][plan]
                    values[arm][row['seed']] += v[i]-price*v[i+1]
                    if plan!=plans['fk']:
                        differences[arm] += 1
                        affected[arm] += v[i:i+2]!=row['scores'][plans['fk']][i:i+2]
            comparisons = {}
            for arm in OTHERS:
                delta = {s:values['fk'][s]-values[arm][s] for s in SEEDS}
                top = sorted(delta.items(),key=lambda x:-x[1])[:2]
                wins = sum(d>0 for d in delta.values())
                losses = sum(d<0 for d in delta.values())
                comparisons[arm] = dict(different=differences[arm],affected=affected[arm],
                    wins=wins,ties=len(delta)-wins-losses,losses=losses,
                    gain=sum(delta.values()),best=top,trimmed=sum(delta.values())-sum(d for _,d in top))
            means = {k:sum(c.values())/len(rows) for k,c in values.items()}
            results[name][price] = dict(means=means,comparisons=comparisons)
    return results


def check(data):
    require(data['schema']=='vw-fq-1' and type(data['published']) is int
            and data['published']==0,'scope')
    distribution = calibration(data)
    rows = data['rows']
    choices = inspect_rows(rows)
    results = summarize(rows)
    tests = results['regular'][4]['comparisons']
    passed = all(d['gain']>0 and d['wins']>d['losses'] and d['trimmed']>0
                 for k,d in tests.items() if k!='plain')
    require(data['passed'] is passed,'decision')
    totals = {name:[0]*7 for name in (*PLANS,*HEADS)}
    for row in rows:
        plans = dict(zip(HEADS,row['choices'],strict=True),split='split',matched='matched')
        for arm,plan in plans.items():
            for i,value in enumerate(row['scores'][plan]):
                totals[arm][i] += value
    return dict(distribution=distribution,choices=choices,totals=totals,
                fallback=[[r[k] for k in ('seed','group','profile')] for r in rows if r['fallback']],
                results=results)


def faults(data):
    check(data)
    start = ('rows',0)
    other = next(i for i,r in enumerate(data['rows']) if r['scores']['split']!=r['scores']['matched'])
    charges = data['rows'][0]['scores']['split'][0]
    changes = [('schema','vw-fq-2'),('published',False),('changed',data['changed']+1),
               ('source','a'*64),('heads','fk','1'*64),('heads','plain',data['heads']['shuffled']),
               start+('profile','fault'),start+('choices',2,'joint'),
               start+('proof',data['rows'][1]['proof']),start+('scores','split',1,3),
               start+('scores','matched',0,charges-1),start+('scores','split',3,641),
               start+('scores','matched',6,641),start+('scores','split',2,True),
               ('rows',other,'fallback',True),('passed',not data['passed'])]
    for *path,key,value in changes:
        mutated = deepcopy(data)
        node = mutated
        for frag in path:
            node = node[frag]
        node[key] = value
        try:
            check(mutated)
        except ValueError:
            continue
        raise ArithmeticError('undetected FQ mutation '+str(path))
    return len(changes)


if __name__=='__main__':
    data = json.loads((HERE/'credit11fq.json').read_bytes())
    print(json.dumps(check(data),indent=2))
    print(faults(data),'detected')
