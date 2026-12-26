"""Paired admission comparisons with frozen data and a new draw."""
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
import argparse
import json
from pathlib import Path
from population11bn import run,aggregate,material,Pocket


def trial(params):
    data,model,method,offset=params
    x,bank=material(data)
    eyes=Pocket.load(model)._sensors['digits']
    rows=[run(x,bank,eyes,old,27180+offset+i,method) for i,old in enumerate(combinations(range(6),3))]
    return dict(**aggregate(rows),rows=rows)


def compare(block):
    base=block['legacy']
    for method,group in block.items():
        for r,b in zip(group['rows'],base['rows'],strict=True):
            if (r['seed']!=b['seed'] or r['old']!=b['old'] or
                    r['results']['sequential']!=b['results']['sequential'] or
                    [(h['voice'],h['asked']) for h in r['history']]!=
                    [(h['voice'],h['asked']) for h in b['history']]):
                raise AssertionError('unpaired controls')
        group['improved']=(group['totals']['population']['new']['correct']>
                           base['totals']['population']['new']['correct'])


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--data',type=Path,default=Path('data'))
    p.add_argument('--model',type=Path,default=Path('tmp/bm/pocket/model.vwp'))
    p.add_argument('--out',type=Path,default=Path('tmp/bn/admission.json'))
    p.add_argument('--workers',type=int,default=2)
    a=p.parse_args()
    methods=('legacy','small','solo','group')
    result={}
    with ProcessPoolExecutor(max_workers=a.workers) as pool:
        for offset in (0,100):
            block=dict(zip(methods,pool.map(trial,[(a.data,a.model,m,offset) for m in methods]),strict=True))
            compare(block)
            for k,v in block.items():
                print(offset,k,v['multi'],v['passed'],v['totals']['population'],flush=True)
            result[offset]=block
    with a.out.open('x') as out:
        json.dump(result,out,separators=(',',':'),allow_nan=False)
        out.write('\n')
