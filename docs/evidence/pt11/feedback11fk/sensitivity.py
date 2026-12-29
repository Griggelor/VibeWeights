"""Exploratory FQ follow-up. Score 256 reassignments on the same recorded outcomes."""
from dataclasses import replace
from itertools import product
import json
from pathlib import Path
from random import Random
from statistics import median

import credit11fq as study
from vibeweights.outcome11fk import contrasts
from vibeweights.assess11fa import ACTIONS, pin

HERE = Path(__file__).resolve().parent


def reassigned(examples, seed):
    rng = Random(seed)
    result = []
    for a in ACTIONS:
        group = [(r,x,w) for r,x,w in examples if r.action==a]
        values = [r.correct for r,_,_ in group if r.correct is not None]
        rng.shuffle(values)
        labels = iter(values)
        for r,x,w in group:
            y = None if r.correct is None else next(labels)
            result.append((replace(r,correct=y),x,w))
    return study.batch(result)[0]


def decisions(old,extra,heads):
    # Rebuild input features and freeze all choices first.
    for seed,group in product(study.TEST,study.fk.fa.TEACHING):
        parent,state,_ = study.fk.fa.history(group,seed)
        for profile in study.fk.fa.PROFILES:
            cases,options = study.fk.inputs(seed,profile,parent,state)
            fixed,cap = study.fk.offers(old,extra,cases,options)
            rows = contrasts(cases,options,fixed,study.fk.equal_spend(fixed,cap))
            yield (seed,group,profile),[h._pick(rows) for h in heads]


def run():
    old,extra,course,expected = study.load()
    head,examples = study.restore(old,extra,course)
    heads = [head,study.batch(examples,weighted=False)[0]]
    heads.extend(reassigned(examples,seed) for seed in range(464,720))
    frozen = list(decisions(old,extra,heads))
    raw = (HERE/'credit11fq.json').read_bytes()
    if pin(raw)!='8739d5a1504c1a0c3509fcc7ef5dad5f409080d105ed5ca6c97f3ffab1cccf28':
        raise ValueError('different FQ trial')
    data = json.loads(raw)
    if (expected!=data['heads']['fk'] or
            [pin(h.pack()) for h in heads[:3]]!=[data['heads'][a] for a in ('fk','plain','shuffled')]):
        raise ValueError('changed estimator')
    totals = [[0,0] for _ in heads]
    for (case,choices),row in zip(frozen,data['rows'],strict=True):
        if (case!=(row['seed'],row['group'],row['profile']) or
                row['choices']!=[choices[i] for i in (0,2,1)]):
            raise ValueError('different choice')
        for k,choice in enumerate(choices):
            v = row['scores'][choice]
            for j in (0,1):
                totals[k][j] += v[3+2*j]-4*v[4+2*j]
    for i,scenario in enumerate(('regular','change')):
        results = [r[i] for r in totals[2:]]
        actual = totals[0][i]
        print(scenario,'FK',actual,'first',results[0],'range',min(results),median(results),max(results),
              'FK wins/ties/losses',sum(actual>r for r in results),results.count(actual),sum(actual<r for r in results))
    print('paired totals',pin(study.encode(totals)))


if __name__=='__main__':
    run()
