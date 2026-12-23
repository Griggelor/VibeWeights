"""Resumable free study plus a timing control with identical teaching streams."""
import argparse
import json
from pathlib import Path
from time import monotonic
import numpy as np
from vibeweights.campus11au import Agenda, read,write,seal
from vibeweights.ground11av import Hand,basis,good
from vibeweights.sheet11aw import Notebook,Inquiry,answer,amend
from paper11aw import TASKS,OFFERS,OLD,N
from leaves11aw import CODES, Leaves
from ground11av import HERE as AV, SEEDS,require
HERE=AV.parent/'sheet11aw'
STEPS=16384
NAMES=['hands',*OFFERS]


def start(root,i):
    seed=SEEDS[i]
    ref=json.loads((AV/f'{seed}-credit-40960.json').read_text())
    m,a=read(root/'extra'/ref['file'],ref['token'])
    require(m['seed']==seed and m['kind']=='credit' and len(a['formula'])==48,'wrong endpoint')
    return ref['token'],m,a


def reply(p,initial,choice,teacher):
    ids,kind,col,_,_=choice
    draw=kind==0
    return amend(p.hand,p.book,initial,choice,teacher['second'][ids[draw],col[draw]],
                 [CODES[i] for i in teacher['other'][ids[~draw]]])


def shuffle_schedule(names,seed):
    rng=np.random.default_rng([seed,9876])
    other=iter([v for v in names if v!='hands'])
    mask=rng.permutation(np.array(names)=='hands')
    return ['hands' if flag else next(other) for flag in mask]


class Pupil:
    def __init__(self,root,i,bank,mode='free'):
        self.seed=SEEDS[i]
        self.parent,m,a=start(root,i)
        self.bank=bank
        self.mode=mode
        self.hand=Hand.load(m['hand'],a)
        self.book=Notebook(a['formula'],m['cues'])
        self.plan=Agenda.load(m['agenda'])
        self.begin=self.plan.t
        for name in NAMES:
            self.plan.add('aw/'+name)
        self.ask=Inquiry()
        self.rng=np.random.default_rng([self.seed,840])
        self.traces=[]
        self.track=np.zeros(8,np.int64)
        self.redirect=False
        self.orders={k:np.random.default_rng([self.seed,645,j]).permutation(len(bank.papers[k]))
                     for j,k in enumerate(OFFERS)}

    @property
    def t(self):
        return self.plan.t-self.begin

    def choose(self):
        if self.redirect:
            return 'hands'
        old=self.plan.stats
        self.plan.stats={k:v for k,v in old.items() if k.startswith('aw/')}
        try:
            return self.plan.choose()[3:]
        finally:
            self.plan.stats=old

    def step(self,forced=None):
        name=forced or self.choose()
        visit=self.plan.stats['aw/'+name][0]
        self.redirect=False
        if name=='hands':
            rng=np.random.default_rng([self.seed,321,visit])
            images=self.bank.images
            ids=rng.integers(len(images.hands[0]),size=64)
            loss=self.hand.practice(images.pictures[0][ids],images.hands[0][ids])
        else:
            order=self.orders[name]
            block=self.bank.papers[name][order[visit%len(order)]]
            cues=[CODES[k] for k in block['cue']]
            valid=block['parsed']
            init=answer(self.hand,self.book,block['ink'],cues,valid)
            z,x,op,conf,first=init
            choice=self.ask.pick(z,conf,valid,self.rng)
            after=reply(self,init,choice,block)
            # Ground-truth digits and exercise identity never enter the learner.
            y=block['answer'].copy()
            if self.mode=='broken':
                y=np.roll(y,1)
            before=good(first,y)
            right=good(after,y)
            ids,kinds=choice[:2]
            gains=right.astype(int)-before.astype(int)
            self.ask.observe(choice,gains[ids])
            for j in np.flatnonzero(valid):
                self.book.learn(cues[j],x[j],y[j])
            risk=(1-z.max(2).min(1))
            self.redirect=bool(self.rng.random()<np.mean(risk*(~before)*valid))
            loss=1-float(before.mean())
            self.track+=np.array([len(y),before.sum(),right.sum(),len(ids),(kinds==0).sum(),
                                  (gains>0).sum(),(gains<0).sum(),valid.sum()],int)
        self.plan.observe('aw/'+name,loss)
        if self.t%1024==0:
            self.traces.append([self.t,self.track.tolist(),len(self.book.w),len(self.book.cues)])

    def export(self):
        h,a=self.hand.save()
        m=dict(version=1,seed=self.seed,parent=self.parent,mode=self.mode,begin=self.begin,
               hashes=self.bank.hashes,agenda=self.plan.state(),rng=self.rng.bit_generator.state,
               hand=h,cues=list(self.book.cues.items()),pending=self.book.pending,trials=self.book.trials,
               traces=self.traces,redirect=self.redirect)
        if self.book.notes:
            m['notes']=self.book.notes
        a.update(formula=self.book.w,track=self.track,count=self.ask.count,reward=self.ask.reward)
        return m,a

    @classmethod
    def restore(cls,root,i,bank,file,token):
        m,a=read(file,token)
        p=cls(root,i,bank,m['mode'])
        require(m['parent']==p.parent and m['hashes']==bank.hashes and m['seed']==p.seed,'input drift')
        require(np.array_equal(a['formula'][:len(p.book.w)],p.book.w),'old route changed')
        p.plan=Agenda.load(m['agenda'])
        p.rng.bit_generator.state=m['rng']
        p.hand=Hand.load(m['hand'],a)
        p.book=Notebook(a['formula'],m['cues'])
        p.book.pending=m['pending']
        p.book.notes=m.get('notes',{})
        p.book.trials=m['trials']
        p.traces=m['traces']
        p.redirect=m['redirect']
        p.track=a['track']
        p.ask.count,p.ask.reward=a['count'],a['reward']
        require(seal(*p.export())==token,'restore mismatch')
        return p


def groups(p):
    rows={}
    for name,cues,exam,fn in TASKS[OLD:]:
        ops=[p.book.cues.get(s,-1) for s in cues]
        x=p.bank.images.boards[1]
        rows[name]=dict(routes=ops,correct=[int(good(p.book.solve(np.full(len(x),v),x),fn(*x.T)).sum())
                                           for v in ops])
    return rows


def exam(p):
    rng=np.random.default_rng(411)
    keys='n parsed read first asked random random_cell clean text_swap image_swap known questions vision fixed harmed marked marked_first'.split()
    by=np.zeros((N,3,len(keys)),np.int64)
    tests=p.bank.papers['exam']
    variants={v:j for _,_,q,_ in TASKS for j,v in enumerate(q)}
    for r in tests:
        cues=[CODES[i] for i in r['cue']]
        valid=r['parsed']
        init=answer(p.hand,p.book,r['ink'],cues,valid)
        z,x,op,confidence,first=init
        choice=p.ask.pick(z,confidence,valid)
        after=reply(p,init,choice,r)
        ids,kind,col,_,_=choice
        other=rng.choice(np.flatnonzero(valid),size=len(ids),replace=False)
        random=reply(p,init,(other,kind,rng.integers(4,size=len(other)),None,None),r)
        low=z[other].max(2).argmin(1)
        same=reply(p,init,(other,kind,low,None,None),r)
        known=np.array([p.book.route(CODES[i])[0] for i in r['other']])
        y=r['answer']
        clean=p.book.solve(op,r['truth'].astype(float))
        moved=p.book.solve(np.roll(op,1),x)
        shuffled=p.book.solve(op,np.roll(x,1,axis=0))
        familiar=p.book.solve(known,x)
        asked=np.zeros(len(y),bool)
        vision=asked.copy()
        asked[ids]=True
        vision[ids[kind==0]]=True
        ok=good(first,y)
        later=good(after,y)
        score=np.column_stack([np.ones(len(y),int),valid,valid&np.all(x==r['truth'],1),ok,later,
                               good(random,y),good(same,y),good(clean,y),valid&good(moved,y),
                               valid&good(shuffled,y),valid&good(familiar,y),asked,vision,
                               later&~ok,ok&~later,r['mark'],r['mark']&ok])
        np.add.at(by,(r['kind'],[variants[c] for c in cues]),score)
    def row(a):
        return dict(zip(keys,a.tolist()))
    return dict(all=row(by.sum((0,1))),old=row(by[:OLD].sum((0,1))),new=row(by[OLD:].sum((0,1))),
                per_task={t[0]:[row(v) for v in b] for t,b in zip(TASKS,by)},groups=groups(p))


def conduct(root,i,bank,out,mode,steps=STEPS,forced=None,resume=None):
    begin=monotonic()
    if resume:
        meta=json.loads(resume.read_text())
        p=Pupil.restore(root,i,bank,resume.parent/meta['file'],meta['token'])
        require(p.mode==mode,'wrong mode')
    else:
        p=Pupil(root,i,bank,mode)
    initial=p.t
    prefix=None
    for j in range(steps):
        p.step(None if forced is None else forced[j])
        if mode=='free' and p.t==2048:
            prefix=exam(p)
        if (j+1)%4096==0:
            print(p.seed,p.mode,p.t,p.track.tolist(),len(p.book.w),round(monotonic()-begin,2),flush=True)
    names=[v[0][3:] for v in p.plan.record[p.begin:]]
    visits={k:names.count(k) for k in NAMES}
    out.mkdir(exist_ok=True,parents=True)
    file=out/f'{p.seed}-{mode}-{p.t}.npz'
    token=write(file,*p.export())
    restored=Pupil.restore(root,i,bank,file,token)
    report=exam(restored)
    require(report==exam(p),'exam changed on reload')
    result=dict(seed=p.seed,mode=mode,parent=p.parent,source=bank.hashes,token=token,file=file.name,
                visits=visits,initial=initial,t=p.t,track=p.track.tolist(),traces=list(p.traces),
                prefix=prefix,total=len(p.book.w),trials=p.book.trials,exam=report)
    for _ in range(32):
        p.step()
        restored.step()
    result['next']=seal(*p.export())
    require(result['next']==seal(*restored.export()),'next steps changed')
    result['seconds']=round(monotonic()-begin,3)
    print(file.name,report['all']['first'],report['all']['asked'],result['seconds'],flush=True)
    file.with_suffix('.json').write_text(json.dumps(result,indent=1)+'\n')
    return names


if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('root',type=Path)
    a.add_argument('bank',type=Path)
    a.add_argument('index',type=int,choices=range(4))
    a.add_argument('out',type=Path)
    a.add_argument('--steps',type=int,default=STEPS)
    a.add_argument('--resume',type=Path)
    a.add_argument('--controls',action='store_true')
    args=a.parse_args()
    require(args.steps>0 and not (args.resume and args.controls),'invalid settings')
    bank=Leaves(args.root,args.bank,json.loads((HERE/'leaves.json').read_text()))
    names=conduct(args.root,args.index,bank,args.out,'free',args.steps,resume=args.resume)
    if args.controls:
        schedule=shuffle_schedule(names,SEEDS[args.index])
        conduct(args.root,args.index,bank,args.out,'timing',args.steps,schedule)
        # Compare incorrect supervision over the same initial prefix.
        size=min(2048,args.steps)
        conduct(args.root,args.index,bank,args.out,'broken',size,names[:size])
