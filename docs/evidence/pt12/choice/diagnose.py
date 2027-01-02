"""Post hoc diagnosis only. Held-out labels never enter the learning code."""
from collections import Counter
import json
import sys
import numpy as np
import compare as t


def inspect(name):
    (tr,extra,exam),hosts,truth = t.panel(name)
    report = json.loads((t.ROOT/(name+'-result.json')).read_bytes())
    follow = json.loads((t.ROOT/(name+'-follow.json')).read_bytes())
    # Optimistic bound, chosen with the exam answers, not a deployable control.
    _,votes,_ = t.c._space(tuple(exam))
    results = []
    counts = Counter()
    costs = Counter()
    effects = {}
    strength = {}
    for i,rec in enumerate(report['allocation']):
        bits = [truth(i,x) for x in exam]
        best = int(((votes>0)==bits).sum(axis=1).max())
        got = sum(t.g.infer(follow['models'][i],x)==y for x,y in zip(exam,bits,strict=True))
        if got!=report['summary']['shop3']['tasks'][i]:
            raise ValueError('inconsistent exported head')
        events = rec['events'][1:]
        trace = []
        before = got-sum(e['gain']-e['loss'] for e in events)
        for event in events:
            k = event['source']
            # Descriptive, not part of acquisition. Single-source scores use
            # their own complete feedback budget, unlike this one transition.
            single = report['summary'][k]['tasks'][i]
            band = 'weaker' if single<before else 'tie' if single==before else 'stronger'
            detail = strength.setdefault(band,Counter())
            detail[event['outcome']] += 1
            detail['gain'] += event['gain']
            detail['loss'] += event['loss']
            before += event['gain']-event['loss']
            eff = effects.setdefault(k,Counter())
            eff[event['outcome']] += 1
            eff['gain'] += event['gain']
            eff['loss'] += event['loss']
            costs[k] += event['reads']
            trace.append([k,event['reads'],event['outcome'],event['gain'],event['loss']])
        counts[rec['owner']] += 1
        results.append(dict(best=best,right=got,owner=rec['owner'],trace=trace,
                            old=got-sum(e['gain']-e['loss'] for e in events)))
    print(name, 'ceiling',sum(row['best'] for row in results),'actual',sum(row['right'] for row in results),
          'old',sum(row['old'] for row in results),'final',counts,'costs',costs,'transitions',effects)
    return dict(tasks=results,owners=counts,costs=costs,events=effects,strength=strength)


if __name__=='__main__':
    for name in sys.argv[1:]:
        t.save(t.ROOT/(name+'-diagnosis.json'),inspect(name))
