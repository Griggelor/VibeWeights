"""Paired inference intervention after admission, no change to learning."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
import json
from pathlib import Path
from population11bn import run,aggregate,material,Pocket
from admission11bn import compare


def trial(params):
    data,model,threshold,offset=params
    x,bank=material(data)
    eyes=Pocket.load(model)._sensors['digits']
    rows=[run(x,bank,eyes,old,27180+offset+i,'group',threshold)
          for i,old in enumerate(combinations(range(6),3))]
    return dict(**aggregate(rows),rows=rows)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--data',type=Path,default=Path('data'))
    p.add_argument('--model',type=Path,default=Path('tmp/bm/pocket/model.vwp'))
    p.add_argument('--out',type=Path,default=Path('tmp/bn/reserve.json'))
    p.add_argument('--workers',type=int,default=2)
    a=p.parse_args()
    with ProcessPoolExecutor(max_workers=a.workers) as pool:
        trials=pool.map(trial,[(a.data,a.model,t,o) for o in (0,100,200) for t in (0,.5)])
        results={}
        for offset in (0,100,200):
            plain,guard=next(trials),next(trials)
            compare(dict(legacy=plain,guard=guard))
            for u,v in zip(plain['rows'],guard['rows'],strict=True):
                if (u['heads']!=v['heads'] or any(u['results'][k]!=v['results'][k] for k in
                                                ('oracle','last','sequential','base'))):
                    raise AssertionError('training changed')
            results[offset]=dict(group=plain,guard=guard)
            for name,r in results[offset].items():
                print(offset,name,r['multi'],r['passed'],r['totals']['population'],flush=True)
    with a.out.open('x') as out:
        json.dump(results,out,separators=(',',':'),allow_nan=False)
        out.write('\n')
