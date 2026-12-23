"""One continuous choice stream per PT11AU learner, with a matched control."""
from pathlib import Path
import argparse
import json
import time
from hashlib import sha256
import numpy as np
from campus11au import Bank, Course, SEEDS, Agenda, read, write, seal, require
from later11au import Readers, EVIDENCE
from boards11av import BY_NAME, SCHOOL, LESSONS, UNSEEN, answers, combinations, prompts
from vibeweights.ground11av import Hand, Tools, Context, unit, good, from_images, basis

TOPICS=['hands',*BY_NAME,'lecture']
STEPS=32768
BLOCK=64
HERE=EVIDENCE.parent/'ground11av'


def load_parent(root,index):
    seed=SEEDS[index]
    file=root/f'pupil-{index}/free-16384.npz'
    token=json.loads((EVIDENCE/f'line{seed}.json').read_text())['check'][0]['token']
    parent=Course.resume(Bank(root/'material.npz'),file,token)
    more=json.loads((EVIDENCE/f'further{seed}.json').read_text())['token']
    meta,a=read(root/f'more/further{seed}.npz',more)
    require(meta['parent']==token and meta['seed']==seed,'reader lineage')
    return parent,Readers.load('words0',a),meta['agenda'],[token,more]


def standardized(x,train):
    return unit((x-x[train].mean(0))/np.maximum(x[train].std(0),.0001))


class Material:
    def __init__(self,root,index):
        parent,reader,self.previous,self.lineage=load_parent(root,index)
        self.seed=SEEDS[index]
        self.w=np.stack([m.w.copy() for k,m in sorted(parent.math.models.items())])
        self.boards=combinations()
        self.pictures=[]
        self.hands=[]
        self.pool=[]
        hashes={}
        for filename in ['digits','clips']:
            with np.load(root/(filename+'.npz'),allow_pickle=False) as pack:
                d={k:pack[k] for k in pack.files}
            hashes.update({filename+'.'+k:sha256(a.tobytes()).hexdigest() for k,a in d.items()})
            if filename=='digits':
                for name in ('train','t10k'):
                    x,y=d[name+'x'],d[name+'y']
                    self.pictures.append(x.reshape(len(y),196).astype(np.float32)/255.)
                    self.hands.append(y)
                    self.pool.append([np.flatnonzero(y==k) for k in range(10)])
        self.source=seal(dict(lineage=self.lineage,hashes=hashes),{})
        self.hashes=hashes
        info=json.loads((root/'aligned.json').read_text())
        vocab=json.loads((root/'vocab.json').read_text())['words0'][1]
        require(info['vocab']==sha256(json.dumps(vocab,sort_keys=True).encode()).hexdigest(),'word order')
        require(all(hashes['clips.'+k]==v for k,v in info['hashes'].items()),'clip drift')
        self.lecture=d['lecture']
        self.kind=d['kind']
        self.ids=[np.flatnonzero((self.lecture%4==0)==b) for b in (False,True)]
        train=self.ids[0]
        grid=d['grid'].astype(float)
        # Reuse the learner's own PT11AU hidden states on the new matched modalities.
        mean,std=parent.bank.norm['change']
        motion=parent.heads['change'].forward(np.clip((grid[:,96:]-mean)/std,-6,6))[0]
        self.raw=unit(d['words'].astype(float))
        self.blind=unit(d['masked'].astype(float))
        hidden=sum(p*m.forward(d['words']*.25)[0] for p,m in zip(reader.weights(),reader.nets))
        self.views={'words':self.raw,'reader':unit(hidden),
                    'video':unit(np.hstack((standardized(grid,train),standardized(motion,train))))}
        require(seal(*parent.export())==self.lineage[0],'parent changed')
        self.origin=seal({},dict(w=self.w,**self.views))

    def board(self,rng,exam,n):
        pool=self.boards[exam]
        x=pool[rng.choice(len(pool),size=n,replace=False)]
        groups=self.pool[exam]
        picks=np.array([len(g) for g in groups])
        labels=x.astype(int)
        # Map uniform image draws to the requested digit buckets without leaking labels.
        ids=rng.integers(picks[labels])
        base=np.r_[0,np.cumsum(picks)[:-1]]
        lookup=self.lookup[exam]
        return x,self.pictures[exam][lookup[base[labels]+ids]]

    @property
    def lookup(self):
        if not hasattr(self,'_ids'):
            self._ids=[np.concatenate(g) for g in self.pool]
        return self._ids


class Student:
    def __init__(self,material,mode):
        self.data=material
        self.mode=mode
        self.plan=Agenda.load(json.loads(json.dumps(material.previous)))
        self.plan.mode=mode
        self.start=self.plan.t
        for name in TOPICS:
            self.plan.add('av/'+name)
        self.hand=Hand(material.seed+189)
        self.ops=Tools(material.w)
        self.context=Context(material.views)
        self.order={k:np.random.default_rng([material.seed,325,j]) for j,k in enumerate(TOPICS)}
        self.clips=self.order['lecture'].permutation(material.ids[0])

    @property
    def t(self):
        return self.plan.t-self.start

    def choose(self):
        old=self.plan.stats
        self.plan.stats={k:v for k,v in old.items() if k.startswith('av/')}
        try:
            return self.plan.choose()[3:]
        finally:
            self.plan.stats=old

    def read(self,imgs):
        raw=self.hand
        net=raw.net if raw.old is None or raw.loss[0]<=raw.loss[1] else raw.old
        return (net.scores(imgs.reshape(-1,196))[:,1:].argmax(1)+1).reshape(len(imgs),4).astype(float)

    def step(self):
        self.regular(self.choose())

    def regular(self,name):
        rng=self.order[name]
        seen=self.plan.stats['av/'+name][0]
        if name=='hands':
            ix=rng.integers(len(self.data.hands[0]),size=BLOCK)
            error=self.hand.practice(self.data.pictures[0][ix],self.data.hands[0][ix])
        else:
            x,images=self.data.board(rng,0,BLOCK)
            if name=='lecture':
                i=int(self.clips[seen%len(self.clips)])
                op=self.context.route(i)
                target=LESSONS[self.data.kind[i]]
            else:
                target=name
                cue=str(rng.choice(prompts(name,False)))
                op=self.ops.infer(cue)
            pred=self.ops.solve(op,self.read(images))
            # The learner sees the numerical correction only after committing its answer.
            y=answers(target,x)
            error=1.-float(good(pred,y).mean())
            self.feedback(op,x,pred,y)
            if name=='lecture':
                self.context.remember(i,self.ops.explain(x,y))
            else:
                self.ops.teach(cue,x,y)
        self.plan.observe('av/'+name,error)

    def feedback(self,op,x,pred,y):
        pass

    def export(self):
        h,a=self.hand.save()
        m=dict(version=1,seed=self.data.seed,mode=self.mode,source=self.data.source,
               origin=self.data.origin,lineage=self.data.lineage,agenda=self.plan.state(),
               rng={k:r.bit_generator.state for k,r in self.order.items()},start=self.start,
               cues=list(self.ops.cues.items()),hand=h,scenes=list(self.context.memory.items()))
        a.update(formula=self.ops.w,errors=self.context.errors,clips=self.clips)
        return m,a

    @classmethod
    def restore(cls,data,path,token):
        m,a=read(path,token)
        require(m['version']==1 and m['source']==data.source and m['origin']==data.origin and
                m['seed']==data.seed and m['lineage']==data.lineage,'wrong learner or source')
        self=cls(data,m['mode'])
        self.plan=Agenda.load(m['agenda'])
        self.start=m['start']
        self.ops=Tools(a['formula'])
        self.ops.cues=dict(m['cues'])
        self.hand=Hand.load(m['hand'],a)
        self.context.errors=a['errors']
        self.context.memory=dict(m['scenes'])
        self.clips=a['clips']
        for k,r in self.order.items():
            r.bit_generator.state=m['rng'][k]
        require(seal(*self.export())==token,'restart drift')
        return self


def hits(pred,y):
    return int(good(pred,y).sum())


def school_exam(p):
    rng=np.random.default_rng(99873)
    d=p.data
    rows={}
    for j,key in enumerate(BY_NAME):
        x,imgs=d.board(rng,1,512)
        y=answers(key,x)
        seen=p.read(imgs)
        record=dict(n=len(x),digit_hits=hits(seen,x),exact=int(np.all(seen==x,1).sum()))
        record['known']=hits(p.ops.solve(p.ops.infer(prompts(key,False)[0]),seen),y)
        record['new']=record['clean']=record['image_swap']=record['text_swap']=record['abstain']=0
        record['per_phrase']=[]
        for t,cue in enumerate(prompts(key,True)):
            sl=slice(t*256,(t+1)*256)
            other=list(BY_NAME)[(j+7)%len(BY_NAME)]
            route=p.ops.infer(cue)
            v=hits(p.ops.solve(route,seen[sl]),y[sl])
            record['per_phrase'].append(v)
            record['new']+=v
            record['clean']+=hits(p.ops.solve(route,x[sl]),y[sl])
            record['abstain']+=256*int(route is None)
            record['image_swap']+=hits(p.ops.solve(route,np.roll(seen[sl],1,axis=0)),y[sl])
            record['text_swap']+=hits(p.ops.solve(p.ops.infer(prompts(other,True)[t]),seen[sl]),y[sl])
        rows[key]=record
    digits=d.pictures[1]
    result=sum(hits(p.hand.read(digits[i:i+500]),d.hands[1][i:i+500]) for i in range(0,len(digits),500))
    return dict(rows=rows,digits=result,formulas=len(p.ops.w),learned=len(p.ops.cues),
                scenes=len(p.context.memory),reading=p.hand.seen,promotions=p.hand.promotions)


def lecture_exam(p):
    rng=np.random.default_rng(18384)
    d=p.data
    ids=d.ids[1]
    ctx=p.context
    silent=Context({'masked':d.blind})
    silent.memory=ctx.memory
    equal=Context(ctx.views)
    equal.memory=ctx.memory
    tests=[]
    for j,i in enumerate(ids):
        x,imgs=d.board(rng,1,64)
        y=answers(LESSONS[d.kind[i]],x)
        seen=p.read(imgs)
        control=int(ids[(j+len(ids)//2)%len(ids)])
        routes={k:ctx.route(i,k,control) for k in [*ctx.views,'mix','wrong_image','wrong_text']}
        routes['masked']=silent.route(i)
        routes['uniform']=equal.route(i)
        routes['no_context']=max(set(ctx.memory.values()),key=list(ctx.memory.values()).count,default=None)
        scores={k:[hits(p.ops.solve(op,seen),y),hits(p.ops.solve(op,x),y)] for k,op in routes.items()}
        tests.append(dict(i=int(i),lecture=int(d.lecture[i]),task=int(d.kind[i]),scores=scores))
    return dict(weights=ctx.weights().tolist(),tests=tests)


def induction(p):
    # This branch never updates the student. Teacher supplies only the resulting scalar.
    rng=np.random.default_rng(29170)
    rows={}
    for j,key in enumerate(UNSEEN):
        teach,images=p.data.board(rng,0,256)
        x,probe=p.data.board(rng,1,512)
        y=answers(key,teach)
        want=answers(key,x)
        obs=p.read(images)
        current=p.read(probe)
        prior=p.ops.w
        err=np.mean(np.abs(basis(obs)@prior.T-y[:,None]),axis=0)
        row=dict(n=len(x),prior=hits(basis(current)@prior[err.argmin()],want),
                 exact=int(np.all(teach==obs,axis=1).sum()))
        for mode,board,labels in [('image',obs,y),('clean',teach,y),
                                  ('scrambled',np.roll(obs,1,axis=0),y),
                                  ('other',obs,answers(list(UNSEEN)[(j+1)%len(UNSEEN)],teach))]:
            w=from_images(board,labels)
            row[mode]=[0,0] if w is None else [hits(basis(current)@w,want),hits(basis(x)@w,want)]
            row[mode+'_fit']=w is not None
        rows[key]=row
    return rows


def summary(p):
    return dict(t=p.t,topics={k[3:]:v[0] for k,v in p.plan.stats.items() if k.startswith('av/')},
                school=school_exam(p),weights=p.context.weights().tolist())


def final(p):
    return dict(**summary(p),lectures=lecture_exam(p),novel=induction(p))


def run(data,mode,out,steps,resume=None):
    begin=time.monotonic()
    out.mkdir(exist_ok=True,parents=True)
    tag=f'{data.seed}-{mode}'
    if resume:
        old=json.loads(resume.read_text())
        p=Student.restore(data,resume.parent/old['file'],old['token'])
        require(p.mode==mode,'mode changed')
    else:
        p=Student(data,mode)
    start=p.t
    marks=[]
    for n in sorted({0,steps//16,steps//4,steps//2,steps}):
        while p.t<start+n:
            p.step()
        if n<steps:
            marks.append(summary(p))
        print(tag,p.t,p.hand.seen,len(p.ops.w),len(p.context.memory),round(time.monotonic()-begin,2),flush=True)
    path=out/f'{tag}-{p.t}.npz'
    token=write(path,*p.export())
    before=final(p)
    q=Student.restore(data,path,token)
    require(before==final(q),'different exams')
    require(np.array_equal(p.ops.w[:len(data.w)],data.w),'calculator changed')
    require(data.origin==seal({},dict(w=data.w,**data.views)),'features changed')
    require(not set(data.ids[1]).intersection(p.context.memory),'exam exposure')
    result=dict(seed=data.seed,mode=mode,start=start,steps=steps,source=data.source,
                lineage=data.lineage,origin=data.origin,token=token,file=path.name,
                bytes=path.stat().st_size,marks=marks,end=before)
    for _ in range(32):
        p.step()
        q.step()
    result['next']=seal(*p.export())
    require(result['next']==seal(*q.export()),'continuation drift')
    result['seconds']=round(time.monotonic()-begin,3)
    path.with_suffix('.json').write_text(json.dumps(result,ensure_ascii=False,indent=1)+'\n')
    print(tag,'done',token,result['seconds'],flush=True)


if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('root',type=Path)
    a.add_argument('index',type=int,choices=range(4))
    a.add_argument('mode',choices=('free','cycle'))
    a.add_argument('out',type=Path)
    a.add_argument('--steps',type=int,default=STEPS)
    a.add_argument('--resume',type=Path)
    opt=a.parse_args()
    require(opt.steps>=16,'short course')
    run(Material(opt.root,opt.index),opt.mode,opt.out,opt.steps,opt.resume)
