"""Aggregate complete jobs and paired starts from archived bit masks."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def score(mask,rare,changed):
    value = int(mask,16)
    singles = [(value>>(6*k)&63).bit_count() for k in range(4)]
    triples = sum(value>>(24+3*k)&7==7 for k in range(24))
    keep = sum(v for i,v in enumerate(singles) if not changed>>i&1)
    return triples,sum(singles),singles[rare],keep


def compare(name):
    data = json.loads((HERE/(name+'.json')).read_bytes())
    arms = data['arms']
    sizes = [r[-1] for r in data['rows']]
    print(name,min(sizes),max(sizes))
    for f,w in dict.fromkeys((r[1],r[2]) for r in data['rows']):
        tests = [r for r in data['rows'] if r[1:3]==[f,w]]
        totals, differences = [], []
        for j,arm in enumerate(arms):
            scores = [score(r[6][j],r[3],r[4]) for r in tests]
            diff = [score(r[6][-1],r[3],r[4])[0]-v[0] for r,v in zip(tests,scores,strict=True)]
            totals.append(list(map(sum,zip(*scores,strict=True))))
            differences.append([sum(x>0 for x in diff),sum(x<0 for x in diff)])
        ok = all(v[0]<totals[-1][0] and wins>losses
                 for v,(wins,losses) in zip(totals[:-1],differences[:-1],strict=True))
        if name=='hx':
            ok &= totals[-1][2]>=totals[arms.index('learned')][2]
        print(f,w,'passed',ok)
        for k,v,d in zip(arms,totals,differences,strict=True):
            print(k,*v,*d)


if __name__=='__main__':
    for name in ('ht','hx'):
        compare(name)
