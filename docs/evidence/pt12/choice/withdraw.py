"""Exploratory counterfactual. Remove variation, preserving the four slots."""
import json
import sys
import compare as t
import follow


def inspect(name):
    (tr,extra,exam),hosts,truth = t.panel(name)
    baseline = json.loads((t.ROOT/(name+'-follow.json')).read_bytes())
    cells = {}
    records = {}
    for blank in [*t.HOSTS,'everyone']:
        runs = []
        for i in range(len(baseline['models'])):
            lines = {str(j):([0.0]*24 if blank in (k,'everyone') else
                             hosts[k]['deltas'][24*i:24*i+24]) for j,k in enumerate(t.HOSTS)}
            row = follow.lesson(tr,extra,lines,lambda x:truth(i,x),'shop')
            cell = row.pop('head')
            row['id'] = t.g.digest(cell)
            cells[t.g.digest(cell)] = cell
            runs.append(row)
        records[blank] = runs
    cold = t.s.evaluate_later(cells,exam)
    result = {}
    for blank,runs in records.items():
        scores = [sum(y==truth(i,x) for x,y in zip(exam,cold[r['id']],strict=True))
                  for i,r in enumerate(runs)]
        result[blank] = dict(tasks=scores,right=sum(scores),reads=sum(r['reads'] for r in runs),
                             bits=sum(r['bits'] for r in runs))
    print(name,result)
    return result


if __name__=='__main__':
    for name in sys.argv[1:]:
        t.save(t.ROOT/(name+'-withdraw.json'),inspect(name))
