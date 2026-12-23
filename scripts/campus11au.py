"""A continuous, resumable education run. The controller never receives exam results."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import tempfile
from time import perf_counter
import numpy as np
from life11as import require, digest, SEEDS
from study11at import DATA
from return11au import History
from transfer11au import transfer
from subjects11au import Arithmetic, TOPICS
from vibeweights.campus11au import Agenda, Learner, Function, read, write, seal

BATCH = 64
STEPS = 16384


def announce(key,obj):
    print('PT11AU '+key+' '+json.dumps(obj,allow_nan=False,sort_keys=True), flush=True)


class Bank:
    def __init__(self, path):
        self.train,self.test,self.groups,self.norm,self.hashes={},{},{},{},{}
        with np.load(path,allow_pickle=False) as data:
            for name in sorted({k.split('_')[0] for k in data.files}):
                for split,out in [('train',self.train),('test',self.test)]:
                    k=f'{name}_{split}_'
                    x,y,g=[data[k+key] for key in 'xyg']
                    for key,v in zip('xyg',(x,y,g)):
                        self.hashes[k+key]=sha256(v.tobytes()).hexdigest()
                    require(len(x)==len(y)==len(g) and len(x)>=64 and np.isfinite(x).all(),'invalid bank')
                    if name.startswith('words'):
                        require(x.shape[1]==12 and x.min()>=-1 and x.max()<768,'invalid context')
                    else:
                        if split=='train':
                            self.norm[name]=(x.mean(0),np.maximum(1.e-7,x.std(0)))
                        mean,sd=self.norm[name]
                        x=np.clip((x-mean)/sd,-6,6)
                    out[name]=(x,y)
                    self.groups[name,split]=g
                require(not set(self.groups[name,'train']) & set(self.groups[name,'test']),'shared exam group')
                require(self.test[name][1].max()<self.widths(name)[1],'unseen class')
        self.key=digest(self.hashes)

    def widths(self,name):
        x,y=self.train[name]
        return (768 if name.startswith('words') else x.shape[1],64 if name.startswith('words') else int(y.max())+1)

    @staticmethod
    def encode(name,x):
        if not name.startswith('words'):
            return x.astype(float)
        a=np.zeros((len(x),769))
        np.add.at(a,(np.arange(len(x))[:,None],x),1)
        return a[:,:768]


class Course:
    def __init__(self,seed,mode,bank):
        self.seed=seed
        self.parent=json.loads((DATA/f'line{seed}.json').read_text())
        self.origin=digest(self.parent)
        self.bank=bank
        self.history=History(self.parent)
        self.plan=Agenda([*TOPICS,*bank.train,'return'],seed,mode)
        self.math=Arithmetic()
        self.heads={s:Learner(*bank.widths(s),seed+101+j) for j,s in enumerate(bank.train)}
        self.sampling={s:np.random.default_rng([seed,213,j]) for j,s in enumerate(bank.train)}
        self.order={s:r.permutation(len(bank.train[s][1])) for s,r in self.sampling.items()}
        self.count={s:np.zeros(len(v[1]),np.int32) for s,v in bank.train.items()}
        self.revision={s:[] for s in bank.train}
        self.revisits={s:0 for s in bank.train}
        self.offset={s:0 for s in bank.train}

    def batch(self,s):
        order,rng=self.order[s],self.sampling[s]
        # Prior mistakes can be revisited. Each revision consumes a normal presentation.
        due=self.revision[s]
        reuse=min(16,len(due)) if due and self.plan.stats[s][2]>.12 else 0
        parts=[]
        if reuse:
            parts.append(np.array(due[:reuse]))
            del due[:reuse]
            self.revisits[s]+=reuse
        left=BATCH-reuse
        while left:
            start=self.offset[s]
            take=min(left,len(order)-start)
            parts.append(order[start:start+take].copy())
            left-=take
            self.offset[s]+=take
            if self.offset[s]==len(order):
                self.offset[s]=0
                rng.shuffle(order)
        return np.concatenate(parts)

    def step(self):
        s=self.plan.choose()
        if s=='return':
            loss=self.history.learn(self.seed,self.plan.stats[s][0])
        elif s in TOPICS:
            loss=self.math.practice(s,self.plan.stats[s][0],self.seed)
        else:
            ids=self.batch(s)
            x,y=self.bank.train[s]
            a=self.bank.encode(s,x[ids])
            pred=self.heads[s].scores(a)
            errors=pred.argmax(1)!=y[ids]
            loss=self.heads[s].learn(a,y[ids])
            # Prioritize the most confident mistakes. Keep a bounded replay queue for this run.
            wrong=np.flatnonzero(errors)
            ranking=wrong[np.argsort(-pred.max(1)[wrong],kind='stable')[:16]]
            self.revision[s]=(self.revision[s]+ids[ranking].tolist())[-1024:]
            np.add.at(self.count[s],ids,1)
        self.plan.observe(s,loss)

    def export(self):
        meta=dict(version=1,history=self.history.save(),seed=self.seed,origin=self.origin,source=self.bank.key,agenda=self.plan.state(),
                  cues=self.math.cues,revision=self.revision,offset=self.offset,revisits=self.revisits,
                  random={k:v.bit_generator.state for k,v in self.sampling.items()})
        arrays={}
        for group, models in [('net',self.heads), ('reg',self.math.models)]:
            for s,m in models.items():
                for j,v in enumerate(m.arrays()):
                    arrays[f'{group}.{s}.{j}']=v
        for s in self.heads:
            arrays['order.'+s]=self.order[s]
            arrays['count.'+s]=self.count[s]
        return meta,arrays

    @classmethod
    def resume(cls,bank,path,token):
        meta,arrays=read(path,token)
        require(meta['version']==1 and meta['source']==bank.key,'different course inputs')
        obj=cls(meta['seed'],meta['agenda']['mode'],bank)
        require(obj.origin==meta['origin'],'wrong parent')
        obj.plan=Agenda.load(meta['agenda'])
        obj.history.restore(meta['history'])
        obj.math.cues=meta['cues']
        obj.math.models={s:Function.load([arrays[f'reg.{s}.{i}'] for i in range(4)]) for s in obj.math.cues}
        for s in obj.heads:
            obj.heads[s]=Learner.load([arrays[f'net.{s}.{i}'] for i in range(13)])
            obj.sampling[s].bit_generator.state=meta['random'][s]
            obj.order[s],obj.count[s]=arrays['order.'+s],arrays['count.'+s]
        obj.revision,obj.offset,obj.revisits=meta['revision'],meta['offset'],meta['revisits']
        require(seal(*obj.export())==token,'checkpoint restore mismatch')
        return obj

    def exam(self):
        results={}
        for s,model in self.heads.items():
            x,y=self.bank.test[s]
            p=np.vstack([model.scores(self.bank.encode(s,x[i:i+512])) for i in range(0,len(x),512)])
            right=p.argmax(1)==y
            majority=int(np.bincount(self.bank.train[s][1]).argmax())
            g=self.bank.groups[s,'test']
            results[s]=dict(n=len(y),correct=int(right.sum()),baseline=int((y==majority).sum()),
                            top5=int((np.argsort(-p,axis=1)[:,:5]==y[:,None]).any(1).sum()),
                            by_group={str(int(j)):[int(right[g==j].sum()),int((g==j).sum())] for j in np.unique(g)},
                            loss=round(float(-np.log(np.maximum(1.e-25,p[np.arange(len(y)),y])).mean()),7),
                            unique=int(np.count_nonzero(self.count[s])),reviews=self.revisits[s])
        math={s:self.math.test(self.seed,s) for s in TOPICS}
        return dict(t=self.plan.t,visits={s:v[0] for s,v in self.plan.stats.items()},media=results,math=math,transfer=transfer(self.math,self.seed),history=self.history.exam(self.seed))


def course(seed,mode,bank,folder,steps=STEPS,prior=None):
    begin=perf_counter()
    if prior:
        pupil=Course.resume(bank,*prior)
        require(pupil.seed==seed and pupil.plan.mode==mode,'resume mismatch')
    else:
        pupil=Course(seed,mode,bank)
    start=pupil.plan.t
    marks=sorted({0,steps//16,steps//4,steps//2,steps})
    reports=[]
    for n in marks:
        while pupil.plan.t<start+n:
            pupil.step()
        if n>0:
            path=folder/f'{mode}-{start+n}.npz'
            token=write(path,*pupil.export())
            pupil=Course.resume(bank,path,token)
        reports.append(pupil.exam())
        announce('EXAM',dict(seed=seed,mode=mode,**reports[-1]))
    # Show that the next decisions also resume identically, without keeping the test update.
    clone=Course.resume(bank,path,token)
    for _ in range(16):
        pupil.step()
        clone.step()
    require(seal(*pupil.export())==seal(*clone.export()),'next lessons diverged')
    require(digest(pupil.parent)==pupil.origin,'parent modified')
    result=dict(seed=seed,mode=mode,parent=pupil.origin,source=bank.key,token=token,
                seconds=round(perf_counter()-begin,3),bytes=path.stat().st_size,
                lessons=steps,trace=digest(pupil.plan.record[:-16]),file=path.name)
    announce('STATE',result)
    (folder/f'{mode}-{start+steps}.json').write_text(json.dumps(dict(**result,exams=reports),indent=2))
    return result


if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('seed',type=int,choices=SEEDS)
    args.add_argument('--data',default='material.npz')
    args.add_argument('--folder',type=Path,required=True)
    args.add_argument('--steps',type=int,default=STEPS)
    args.add_argument('--mode',choices=('free','cycle','both'),default='both')
    args.add_argument('--resume',type=Path)
    p=args.parse_args()
    require(p.steps>=16,'short course')
    bank=Bank(p.data)
    p.folder.mkdir(parents=True,exist_ok=False)
    announce('SOURCE',bank.key)
    if p.resume:
        info=json.loads(p.resume.read_text())
        require(p.mode==info['mode'],'provide the previous mode')
        course(p.seed,p.mode,bank,p.folder,p.steps,(p.resume.parent/info['file'],info['token']))
    else:
        for mode in (('free','cycle') if p.mode=='both' else [p.mode]):
            course(p.seed,mode,bank,p.folder,p.steps)
