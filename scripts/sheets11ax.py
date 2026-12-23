"""Variable whole-page exam. The parser sees only the raster and the textual reference."""
import argparse
from study11ax import (HERE,SEEDS,Student,Path,json,np,OPS,good,basis,corpus,combinations,seal,require,
                       Lexicon,decode,cards)
from material11ax import represented
from vibeweights.page11ax import scan,locate,numbers


def sheets(root,repeats=12,seed=411454,questions=None):
    rng=np.random.default_rng(seed)
    img,y=cards(root)[1]
    bank=[img[y==k].reshape(-1,14,14) for k in range(10)]
    pairs=questions if questions is not None else {**corpus('a'),**corpus('b')}
    jobs=[(i,n,k%3) for n in range(1,4) for i in range(len(pairs)) for k in range(repeats)]
    rng.shuffle(jobs)
    pool=combinations()[1]
    while jobs:
        count=min(len(jobs),int(rng.integers(2,9)))
        page=np.zeros((count*28+6,540),np.uint8)
        refs=[]
        bottom=2
        for row in range(count):
            i,n,method=jobs.pop()
            size=int(rng.integers(5,10))
            idx=rng.choice(size,4,replace=False)
            if method==2:
                idx.sort()
            x=rng.integers(10**(n-1),10**n,4) if n>1 else pool[rng.integers(len(pool))].astype(int)
            values=rng.integers(1,10**n,size)
            values[idx]=x
            left=int(rng.integers(2,23))
            bottom+=int(rng.integers(22,29))
            for col,v in enumerate(values):
                pad=int(rng.integers(0,3))
                width=14*len(str(v))+2*pad
                page[bottom,left:left+width]=230 if col in idx and method==2 else 61
                for pos,d in enumerate(str(v)):
                    a=left+pad+14*pos
                    page[bottom-16:bottom-2,a:a+14]=bank[int(d)][rng.integers(len(bank[int(d)]))]
                left+=width+rng.integers(5,11)
            ref=f'Zeile {row+1} von oben, ' if rng.integers(2) else f'Zeile {count-row} von unten, '
            if method==2:
                ref+='markierte Felder von links'
            else:
                ref+='Felder '+'/'.join(map(str,size-idx if method else idx+1))
                ref+=' von rechts' if method else ' von links'
            refs.append((ref,i,n,method,x))
        rng.shuffle(refs)
        yield page,refs


def generate(root,**options):
    blocks=[]
    meta=[]
    pages=0
    for page,refs in sheets(root,**options):
        rows=scan(page)
        pages+=1
        for ref,i,n,method,x in refs:
            result=locate(rows,ref)
            blocks.extend(result or [np.zeros((1,196),np.uint8)]*4)
            meta.append((i,n,method,result is not None,x))
    cols=[np.array(s) for s in zip(*meta)]
    return blocks,*cols,pages


def check(s,data):
    blocks,idx,length,style,ok,x,pages=data
    pairs={**corpus('a'),**corpus('b')}
    x=x.astype(float)
    obs=numbers(s.hand,blocks).reshape(-1,4)
    valid=ok&(obs>0).all(1)
    safe=np.where(obs>0,obs,1)
    route=decode(Lexicon({k:int(s.ids[v]) for k,v in {**s.book.cues,**s.book.notes}.items()},
                         len(s.book.w)).predict(pairs))[idx]
    key=list(pairs.values())
    y=np.array([OPS[key[i]](*v) for i,v in zip(idx,x)])
    gold=represented(s.book)
    ideal=np.array([gold[key[i]] for i in idx])
    def solve(op,values):
        return (op>=0)&good(s.book.solve(op,values),y)
    scores=dict(n=np.ones(len(x)),parsed=ok,positive=valid,read=valid&(obs==x).all(1),
                clean=solve(route,x),oracle=solve(ideal,x),vision=valid&solve(ideal,safe),
                joint=valid&solve(route,safe),text_swap=valid&solve(np.roll(route,1),safe),
                image_swap=np.roll(valid,1)&solve(route,np.roll(safe,1,axis=0)))
    def subset(mask):
        return {k:int(v[mask].sum()) for k,v in scores.items()}
    return dict(pages=pages,all=subset(length>0),digits=[subset(length==i) for i in range(1,4)],
                style=[subset(style==i) for i in range(3)],
                per_task={k:subset(np.asarray(key)[idx]==k) for k in OPS})


def main():
    a=argparse.ArgumentParser()
    for arg in ('root','states','out'):
        a.add_argument(arg,type=Path)
    p=a.parse_args()
    data=generate(p.root)
    results={}
    for i,seed in enumerate(SEEDS):
        r=json.loads((HERE/f'{seed}-free-16384.json').read_text())
        s=Student.load(p.root,i,p.states/r['file'],r['token'])
        results[seed]=check(s,data)
        require(seal(*s.export())==r['token'],'exam mutation')
        print(seed,results[seed]['all'],flush=True)
    (p.out/'pages.json').write_text(json.dumps(results,indent=1)+'\n')


if __name__=='__main__':
    main()
