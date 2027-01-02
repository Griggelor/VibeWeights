"""Exploratory paired audit of choices, holding each query and its verdict fixed."""
from collections import Counter
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent/'evidence'/'pt12'/'choice'
sys.path.insert(0,str(ROOT))
import compare as t

c,g = t.c,t.g


def paired(name):
    (tr,extra,exam),hosts,judge = t.panel(name)
    data = json.loads((ROOT/(name+'-result.json')).read_bytes())
    rows = []
    cells = {}
    for i,r in enumerate(data['allocation']):
        student = c.Student(tr,extra)
        def ask(x):
            if x not in tr+extra:
                raise ValueError('exam access')
            return judge(i,x)
        for ev in r['events']:
            k = ev['source']
            if k=='self':
                got = student.visit(k,None,ask,budget=4)
            else:
                vals = hosts[k]['deltas'][24*i:24*i+ev['reads']]
                got = student.visit(k,lambda x:vals[tr.index(x)],ask,
                                    policy='all' if len(vals)==24 else 'sample')
            if (ev['id']!=g.digest(student.head) or ev['questions']!=got['questions']
                    or ev['outcome']!=got['outcome'] or ev['reads']!=got['reads']):
                raise ValueError('different replay')
            if k=='self':
                continue
            live = student._live()
            # Same independent answers as the deployed candidate. Do not select
            # new questions for the alternative. No inference-time attribution.
            score = student._prior
            if ev['outcome']=='keep':
                score = score+6*c._support(student._votes,vals)*(len(vals)/len(tr))
            alt = c._head(student._weights[c._best(live,score)])
            if any(g.infer(alt,x)!=y for x,y in student.labels.items()):
                raise ValueError('mismatched evidence')
            actual,other = ev['id'],g.digest(alt)
            if ev['outcome']=='revise' and actual!=other:
                raise ValueError('local provenance mismatch')
            if ev['outcome']=='adopt' and actual==other:
                raise ValueError('spurious adoption')
            cells[actual],cells[other] = student.head,alt
            rows.append((i,k,ev['outcome'],actual,other))
    cold = t.s.evaluate_later(cells,exam)
    result = {}
    for i,k,action,actual,other in rows:
        a,b = cold[actual],cold[other]
        gain = sum(x!=y and x==judge(i,p) for x,y,p in zip(a,b,exam,strict=True))
        loss = sum(x!=y and y==judge(i,p) for x,y,p in zip(a,b,exam,strict=True))
        for key in (action,action+'/'+k):
            row = result.setdefault(key,Counter())
            row['count'] += 1
            row['different_vectors'] += int(actual!=other)
            row['better' if gain>loss else 'worse' if gain<loss else 'equal'] += 1
            row['gains'] += gain
            row['losses'] += loss
    return result


if __name__=='__main__':
    report = {name:paired(name) for name in ('fresh','confirm')}
    for name,panel in report.items():
        print(name,{k:r for k,r in panel.items() if '/' not in k})
    t.save(ROOT.parents[2]/'PT12N50_COUNTERFACTUAL.json',report)
