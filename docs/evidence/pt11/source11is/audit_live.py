"""Exploratory paired baselines on the recorded IX outcomes, including delayed feedback."""
import json
from pathlib import Path
import runpy

HERE=Path(__file__).resolve().parent
r=runpy.run_path(str(HERE/'verify_is.py'))
bank=r['io']['simulate']


def compare():
    d=json.loads((HERE/'ix.json').read_bytes())
    gates=json.loads((HERE/'is.json').read_bytes())['gates']
    groups=[]
    for cell,fault,delayed,rows,_ in d['groups']:
        cases=[]
        for seed,records,_,_ in rows:
            scores=[0]*4
            for w,(cut,n,live,plain,valid,negative,*_) in zip(r['W'],records,strict=True):
                own,sources,visits,_,end,_,_,_,_,extra,_=r['course'](seed,w,*cell,fault)
                stream=visits+tuple(r['lessons'](extra,end))
                if (len(stream)!=n or r['bits'](y is not None for _,y in stream)!=valid
                        or r['bits'](y==-1 for _,y in stream)!=negative):
                    raise ValueError('different receipts')
                for t,(x,y) in enumerate(stream):
                    if y is None:
                        continue
                    available=tuple(stream[j] for j in range(t) if not delayed or
                                    j//3*3+(2 if j%3 else 3)<t)
                    remaining=sources if t<len(visits)//2 else (sources[1-cut],) if t<len(visits)+2 else ()
                    baseline=bank(own,remaining,available)[1]
                    signals=r['evidence'](own,remaining,available)[0]
                    guarded=r['transform'](own,remaining,available,r['credits'](gates,signals),True)[1]
                    actions=(live>>t&1,plain>>t&1,r['sign'](baseline,x)<0,r['sign'](guarded,x)<0)
                    for i,prediction in enumerate(actions):
                        scores[i]+=prediction==(y<0)
            cases.append(scores)
        per_arm=list(zip(*cases,strict=True))
        wins=[(sum(a>b for a,b in zip(per_arm[0],x,strict=True)),
               sum(a<b for a,b in zip(per_arm[0],x,strict=True))) for x in per_arm[1:]]
        groups.append((cell,fault,delayed,tuple(map(sum,per_arm)),wins))
    return dict(schema='vw-ix-audit-1',published=0,arms=['ix','fixed','if','gate_if'],groups=groups)


if __name__=='__main__':
    print(r['wire'](compare()).decode())
