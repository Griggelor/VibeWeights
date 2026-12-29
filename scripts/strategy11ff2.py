"""Recheck FF on fresh starts. Prior matched comparisons become calibration data."""
from dataclasses import astuple
import json
from pathlib import Path
from statistics import mean

from vibeweights.assess11fa import PRICE, encode, pin
from vibeweights.shared11ff import shared
from vibeweights.strategy11ff2 import Strategy, describe

if __package__:
    from . import shared11ff as ff
else:
    import shared11ff as ff

fa, fe = ff.fa,ff.fe
REFERENCE = '3ec1f311f5e813ac24aa304e5fd5ca6656bae72c0a8dd407ebafb1edda2b642c'
# Bind the actual pre-contact examples to the reviewed execution of FF.
# Equal costs do not imply equal purchases.
EXAMPLES = '62405fc145e8e73496f017d4ff1accb5747e9f439710118873c1a207312817d7'
SEEDS = range(320,368)
ARMS = ('fe','split','joint','matched')
COSTS = (2,4,8)


def prepare(old,head,cases,options,seed):
    plans = ff.choices(old,head,cases,options,seed)
    cap = sum(PRICE[a] for a in plans['split'])
    plans['matched'] = shared(old,head,cases,options,cap)
    features = describe(cases,options,plans['joint'],plans['split'])
    return {k:plans[k] for k in ARMS},features


def check_inputs(inputs, expected=EXAMPLES):
    if pin(encode(inputs)) != expected:
        raise ValueError('different calibration inputs or decisions')


def fit(old, head):
    raw = (Path(__file__).resolve().parents[1]/'docs/evidence/pt11/allocation11ff/shared11ff.json').read_bytes()
    if pin(raw)!=REFERENCE:
        raise ValueError('wrong calibration report')
    rows = iter(json.loads(raw)['rows'])
    examples,inputs,cost = [],[],0
    for seed in ff.SEEDS:
        for group in fa.TEACHING:
            parent,state,binding = fa.history(group,seed)
            for p in fa.PROFILES:
                row = next(rows)
                if (row['seed'],row['group'],row['profile'],row['parent'])!=(seed,group,p,binding):
                    raise ValueError('different matched example')
                cases = fa.notices(seed,p,parent,state)
                options = fe.pool(state,frozenset(c.key for c in cases))
                plans,features = prepare(old,head,cases,options,seed)
                inputs.append([list(map(astuple,cases)),list(map(astuple,options)),
                               plans['joint'],plans['split'],features])
                a,b = (row['arms'][k] for k in ('joint','split'))
                for k,score in (('joint',a),('split',b)):
                    if sum(PRICE[x] for x in plans[k])!=score['paid']:
                        raise ArithmeticError('different calibration actions')
                    cost += score['paid']
                examples.append((features,tuple(a['regular'][i]-b['regular'][i] for i in (0,1))))
    if next(rows,None) is not None:
        raise ValueError('extra examples')
    check_inputs(inputs)
    return Strategy.fit(examples),cost


def run():
    old,meta = fa.fit()
    head,calibration = fe.fit()
    policy,spent = fit(old,head)
    rows = []
    for seed in SEEDS:
        for g in fa.TEACHING:
            parent,state,binding = fa.history(g,seed)
            frozen = {}
            for p in fa.PROFILES:
                selections = []
                def planner(a,b,cases,options,i):
                    plans,features = prepare(a,b,cases,options,i)
                    selections.extend(policy.choose(features,c) for c in COSTS)
                    return plans
                sheet = ff.freeze(seed,g,p,parent,state,old,head,planner=planner,names=ARMS)
                frozen[p] = sheet,tuple(selections)
            for p,(sheet,selections) in frozen.items():
                scores = ff.evaluate(seed,g,p,parent,sheet,names=ARMS)
                if scores['matched']['paid']>scores['split']['paid']:
                    raise ArithmeticError('unmatched budget')
                compact = {k:[v['paid'],v['own'],v['missing'],*v['regular'][:2],*v['change'][:2]]
                           for k,v in scores.items()}
                rows.append(dict(seed=seed,group=g,profile=p,parent=binding,plans=sheet[-1],
                                 selection=selections,scores=compact))
    def net(row,k):
        score = row['scores'][row['selection'][1] if k=='learned' else k]
        return score[3]-4*score[4]
    means = {k:mean(net(row,k) for row in rows) for k in ARMS+('learned',)}
    wins = {}
    for other in ('joint','split'):
        paired = [sum(net(r,'learned')-net(r,other) for r in rows if r['seed']==s) for s in SEEDS]
        wins[other] = [sum(x>0 for x in paired),paired.count(0),sum(x<0 for x in paired)]
    return dict(schema='vw-ff2-1',published=0,base=meta,initiative=calibration,training=REFERENCE,
                paired_units=spent,weights=astuple(policy),means=means,wins=wins,rows=rows,
                confirmed=means['joint']>max(means['fe'],means['split']),
                passed=means['learned']>max(means['joint'],means['split'])
                       and all(w>l for w,_,l in wins.values()))


if __name__=='__main__':
    print(encode(run()).decode())
