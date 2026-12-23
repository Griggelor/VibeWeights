"""Reversible optional continuation from every free AX endpoint."""
import argparse
from copy import copy
from study11ax import (HERE,SEEDS,Student,Path,json,np,EXTRA,good,seal,require,write,read)
from sheets11ax import check,generate,numbers
from vibeweights.workshop11ax import Workshop


def assess(s,w,data,added):
    v=copy(s)
    v.book=copy(s.book)
    v.book.w=w.w
    v.hand=w.hand
    exams=check(v,data)
    blocks,idx,length,style,ok,x,pages=added
    obs=numbers(w.hand,blocks).reshape(-1,4)
    valid=ok&(obs>0).all(1)
    extra={}
    for i,(name,fn) in enumerate(EXTRA.items()):
        mask=idx==i
        target=fn(*x[mask].astype(float).T)
        hit=valid[mask]&good(w.answer(name,obs[mask]),target)
        extra[name]=[int(mask.sum()),int(hit.sum()),int(good(w.answer(name,x[mask].astype(float)),target).sum())]
    return dict(pages=exams['pages'],all=exams['all'],digits=exams['digits'],added=extra)


def run(root,states,out,i,mode,data,added,steps,resume=None):
    seed=SEEDS[i]
    r=json.loads((HERE/f'{seed}-free-16384.json').read_text())
    def start():
        return Student.load(root,i,states/r['file'],r['token'])
    s=start()
    w=Workshop(s,mode)
    if resume:
        meta=json.loads(resume.read_text())
        require(meta['parent']==r['token'] and meta['mode']==mode,'resume')
        w.load(*read(resume.parent/meta['file'],meta['token']))
        require(seal(*w.export())==meta['token'],'previous workshop')
    first=assess(s,w,data,added)
    for _ in range(steps):
        w.practice()
    file=out/f'{seed}-{mode}-work-{w.plan.t}.npz'
    token=write(file,*w.export())
    z=Workshop(start(),mode)
    z.load(*read(file,token))
    require(seal(*z.export())==token,'reload workshop')
    after=assess(s,z,data,added)
    report=dict(parent=r['token'],token=token,mode=mode,seed=seed,file=file.name,
                visits={k:v[0] for k,v in w.plan.stats.items()},effort=w.count.tolist(),
                before=first,after=after)
    for _ in range(32):
        w.practice()
        z.practice()
    report['next']=seal(*z.export())
    require(report['next']==seal(*w.export()),'next workshop')
    file.with_suffix('.json').write_text(json.dumps(report,indent=1,ensure_ascii=False)+'\n')
    print(seed,mode,first['all']['joint'],after['all']['joint'],report['effort'],flush=True)


if __name__=='__main__':
    a=argparse.ArgumentParser()
    for arg in ('root','states','out'):
        a.add_argument(arg,type=Path)
    a.add_argument('--index',type=int,choices=range(4))
    a.add_argument('--mode',choices=('free','cycle'))
    a.add_argument('--steps',type=int,default=4096)
    a.add_argument('--resume',type=Path)
    p=a.parse_args()
    require(p.steps>0 and (not p.resume or (p.index is not None and p.mode)),'specify line')
    p.out.mkdir(parents=True,exist_ok=True)
    data=generate(p.root,seed=717121)
    added=generate(p.root,seed=717122,questions=EXTRA,repeats=120)
    for i in ([p.index] if p.index is not None else range(4)):
        for mode in ([p.mode] if p.mode else ['free','cycle']):
            run(p.root,p.states,p.out,i,mode,data,added,p.steps,p.resume)
