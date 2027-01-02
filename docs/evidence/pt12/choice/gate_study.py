"""Exploratory paired challenge on already examined data."""
from collections import Counter
import json
import sys
import compare as t
import gate


def measure(name):
    (tr,extra,exam),hosts,truth = t.panel(name)
    baseline = json.loads((t.ROOT/(name+'-follow.json')).read_bytes())
    cells,series = {},{}
    for i,expected in enumerate(baseline['models']):
        names = {str(j):k for j,k in enumerate(t.HOSTS)}
        for mode,limit in [('standard',8),('advice',8),('verify',8),('verify',12)]:
            reads,asked = set(),{}
            def read(alias,x):
                if (alias,x) in reads or x not in tr:
                    raise ValueError('repeated reading')
                reads.add((alias,x))
                return hosts[names[alias]]['deltas'][24*i+tr.index(x)]
            def ask(x):
                if x in asked or x not in tr+extra or len(asked)>=limit:
                    raise ValueError('invalid check')
                asked[x] = truth(i,x)
                return asked[x]
            row = gate.learn(tr,extra,names,read,ask,mode=mode,limit=limit)
            head = row.pop('head')
            if (mode=='standard' and head!=expected or len(reads)!=row['reads']
                    or len(asked)!=row['bits'] or any(t.g.infer(head,x)!=y for x,y in asked.items())):
                raise ValueError('inconsistent treatment')
            row['id'] = t.g.digest(head)
            cells[row['id']] = head
            series.setdefault(mode+str(limit),[]).append(row)
    cold = t.s.evaluate_later(cells,exam)
    result = {}
    for method,rows in series.items():
        total = Counter()
        tasks = []
        for i,row in enumerate(rows):
            old = cold[series['standard8'][i]['id']]
            new = cold[row['id']]
            hits = 0
            for x,a,b in zip(exam,old,new,strict=True):
                y = truth(i,x)
                hits += b==y
                total['gains'] += int(a!=y and b==y)
                total['losses'] += int(a==y and b!=y)
            tasks.append(hits)
            total['right'] += hits
            total['reads'] += row['reads']
            total['bits'] += row['bits']
            total.update(d for _,d in row['trace'])
        print(name,method,dict(total))
        result[method] = dict(total,tasks=tasks,rows=rows)
    return result


if __name__=='__main__':
    for name in sys.argv[1:]:
        t.save(t.ROOT/(name+'-gate.json'),measure(name))
