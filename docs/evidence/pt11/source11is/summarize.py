"""Descriptive totals. Pair at the seed level within each condition."""
from pathlib import Path
import json

HERE=Path(__file__).resolve().parent


def score(mask,rare):
    v=int(mask,16)
    return (sum(v>>(24+j*3)&7==7 for j in range(24)),
            (v&0xffffff).bit_count(),(v>>(6*rare)&63).bit_count(),(v>>96).bit_count())


def pair(a,b):
    return sum(a)-sum(b),sum(x>y for x,y in zip(a,b,strict=True)),sum(x<y for x,y in zip(a,b,strict=True))


def show():
    d=json.loads((HERE/'is.json').read_bytes())
    print(d['arms'])
    allrows=[]
    for cell,fault,rows,_ in d['groups']:
        allrows+=rows
        totals=[[score(m,r[1])[0] for m in r[3]] for r in rows]
        arms=list(zip(*totals,strict=True))
        diffs=[pair(arms[0],x) for x in arms[1:-2]]
        print(*cell,fault,'sums',list(map(sum,arms)),'pass',all(t>0 and w>l for t,w,l in diffs))
        print('pairs',diffs)
    for i,arm in enumerate(d['arms']):
        print(arm,*map(sum,zip(*(score(r[3][i],r[1]) for r in allrows),strict=True)))
    for i in range(8):
        print('world',i,[sum(score(r[3][j],r[1])[0] for r in allrows if r[0]%8==i) for j in range(len(d['arms']))])
    for wrong in (True,False):
        amounts=[u for r in allrows for idx,a,b,_ in r[2] for j,u in enumerate([a,b]) if (idx==j)==wrong]
        print('wrong',wrong,'n',len(amounts),'mean',sum(amounts)/len(amounts),'cut',amounts.count(0),'full',amounts.count(1000))
    print('bytes',min(r[4] for r in allrows),max(r[4] for r in allrows))


if __name__=='__main__':
    show()
