"""One private trajectory per learner and matched comparisons."""
import argparse
import json
from pathlib import Path
from time import monotonic
import numpy as np
from material11ax import (HERE,SEEDS,TASKS,prior,EXTRA,OPS,KEYS,corpus,combinations,good,basis,
                          unique_ids,cards,require,Hand,read)
from vibeweights.campus11au import Agenda,seal,write
from vibeweights.transfer11ax import Seminar,Lexicon,decode
from vibeweights.search11ax import discover,evaluate
from context11ax import CONTEXT,stream,Observer,compare

STEPS=16384
BLOCK=64
NAMES=['Sprache','Lesen','Wechsel','Entdecken']


def test_weights(w,ops,keys):
    x=combinations()[1][:64]
    y=np.stack([OPS[k](*x.T) for k in keys])
    pred=(basis(x)@w.T).T[ops]
    return int((good(pred,y)&(ops[:,None]>=0)).sum())


def language_trial(book,texts,asked,log,exam,base=None):
    cues=dict(book.cues if base is None else base)
    if base is None:
        cues.update(book.notes)
    for i,_,_,op,_ in log[:asked]:
        cues[texts[i]]=op
    return decode(Lexicon(cues,len(book.w)).predict(exam))


def examine_language(book,texts,logs):
    exams=[corpus(k) for k in ('a','b')]
    test={k:v for e in exams for k,v in e.items()}
    keys=list(test.values())
    require(len(test)==180 and not set(test)&set(texts),'exam overlap')
    def score(ops):
        return [test_weights(book.w,ops[:90],keys[:90]),test_weights(book.w,ops[90:],keys[90:])]
    # The PT11AW reader remembers notes only for exact matches.
    res={'literal':score(np.array([book.route(s)[0] for s in test])),
         'without_notes':score(language_trial(book,texts,0,[],test,book.cues)),
         'notes':score(language_trial(book,texts,0,[],test))}
    for name,runs in logs.items():
        res[name]={}
        for n in (12,36):
            res[name][str(n)]=[score(language_trial(book,texts,n,g,test)) for g in runs]
    return res


def ask_first(book,seed):
    pairs=corpus('lessons')
    texts=list(pairs)
    pool=combinations()[0][:512]
    session=Seminar(book,texts,pool)
    def teacher(t,x):
        return OPS[pairs[t]](*x)
    # Questions refer to lesson strings. The teacher returns one scalar per query.
    logs={'active':[session.study(teacher,seed)]}
    for name,r1,r2 in [('random',True,True),('random_text',True,False),('random_numbers',False,True)]:
        logs[name]=[session.study(teacher,seed+154*j,r1,r2) for j in range(8)]
    return logs


def combined_prior(book,ids):
    texts=[r[0] for r in CONTEXT]
    refs={s:int(ids[o]) for s,o in {**book.cues,**book.notes}.items()}
    p=Lexicon(refs,len(book.w)).predict(texts)
    return dict(zip(texts,p))


class Student:
    def __init__(self,root,index,mode,questions):
        self.seed=SEEDS[index]
        self.mode=mode
        self.parent,m,a,self.book=prior(root,index)
        self.initial=len(self.book.w)
        self.plan=Agenda.load(m['agenda'])
        self.plan.mode='free' if mode=='free' else 'cycle'
        self.begin=self.plan.t
        self.hand=Hand.load(m['hand'],a)
        self.images=cards(root)
        self.pool=combinations()[0]
        self.pairs=corpus('lessons')
        self.texts=list(self.pairs)
        self.log=questions
        self.ids=unique_ids(self.book.w)
        for i,j,y,op,n in questions:
            self.book.link(self.texts[i],op)
        self.picks=np.zeros(len(self.texts),int)
        self.misses=np.full(len(self.texts),.5)
        self.errors=np.zeros((len(self.texts),len(self.book.w)),int)
        self.examples=np.zeros(len(self.texts),int)
        self.uncertain=1-Lexicon({**self.book.cues,**self.book.notes},len(self.book.w)).predict(self.texts).max(1)
        self.rng=np.random.default_rng([self.seed,721])
        self.observer=Observer(self.book.w,combined_prior(self.book,self.ids))
        self.expressions={}
        self.effort={}
        self.trace=[]
        self.hits={k:[0,0] for k in NAMES}
        for name in NAMES:
            self.plan.add('ax/'+name)
        self.reset_stream()

    def reset_stream(self):
        # The current episode horizon is computational only. Earlier events can be regenerated.
        self.events=stream(self.seed,2**61,False)
        for _ in range(int(self.observer.metrics[0])):
            next(self.events)

    @property
    def t(self):
        return self.plan.t-self.begin

    def choose(self):
        orig=self.plan.stats
        self.plan.stats={k:v for k,v in orig.items() if k.startswith('ax/')}
        try:
            return self.plan.choose()[3:]
        finally:
            self.plan.stats=orig

    def phrase(self):
        if self.mode=='cycle':
            i=self.plan.stats['ax/Sprache'][0]%len(self.texts)
        else:
            score=self.misses+self.uncertain*.25+1.5/np.sqrt(1+self.picks)
            i=int((score+self.rng.gumbel(0,.15,len(score))).argmax())
        self.picks[i]+=1
        cue=self.texts[i]
        # No rule id is supplied to the language learner. New numerical inputs for each lesson.
        tup=self.pool[self.rng.choice(len(self.pool),BLOCK,replace=False)]
        matrix=basis(tup)@self.book.w.T
        op=self.book.route(cue)[0]
        y=OPS[self.pairs[cue]](*tup.T)
        correct=good(matrix,y[:,None])
        success=int(correct[:,op].sum()) if op>=0 else 0
        self.misses[i]=.8*self.misses[i]+.2*(1-success/BLOCK)
        self.examples[i]+=BLOCK
        self.errors[i]+=(~correct).sum(0)
        if self.errors[i].min()<=self.examples[i]*.05:
            self.book.link(cue,int(self.errors[i].argmin()))
        return success,BLOCK

    def discover(self):
        names=list(EXTRA)
        visits=self.plan.stats['ax/Entdecken'][0]
        if self.mode=='cycle':
            name=names[visits%len(names)]
        else:
            remaining=[s for s in names if s not in self.expressions]
            name=str(self.rng.choice(remaining or names))
        x=self.pool[self.rng.choice(len(self.pool),BLOCK,replace=False)]
        expr=self.expressions.get(name)
        y=EXTRA[name](*x.T)
        if expr is not None:
            return int(good(evaluate(expr,x),y).sum()),BLOCK
        # A lesson is grouped by its text. A distinct tail checks any proposed expression.
        proposed,effort=discover(x[:48],y[:48],self.expressions.values())
        self.effort[name]=self.effort.get(name,0)+effort
        if proposed is not None and good(evaluate(proposed,x[48:]),y[48:]).all():
            self.expressions[name]=proposed
        return 0,BLOCK

    def step(self):
        name=self.choose()
        visit=self.plan.stats['ax/'+name][0]
        if name=='Sprache':
            hits,n=self.phrase()
        elif name=='Entdecken':
            hits,n=self.discover()
        elif name=='Lesen':
            x,y=self.images[0]
            idx=np.random.default_rng([self.seed,714,visit]).integers(len(x),size=BLOCK)
            hits=round((1-self.hand.practice(x[idx].astype(float)/255.,y[idx]))*BLOCK)
            n=BLOCK
        elif name=='Wechsel':
            key,text,x,task,_,_=next(self.events)
            ok,asked,skipped,guess=self.observer.event(key,text,x,lambda u:OPS[task](*u),'active')
            hits,n=int(ok),1
        else:
            raise ValueError(name)
        self.hits[name][0]+=hits
        self.hits[name][1]+=n
        self.plan.observe('ax/'+name,1-hits/n)
        if self.t%1024==0:
            self.trace.append([self.t,len(self.book.cues),len(self.expressions),self.observer.metrics.tolist()])

    def export(self):
        h,a=self.hand.save()
        m=dict(version=1,parent=self.parent,seed=self.seed,mode=self.mode,begin=self.begin,h=h,agenda=self.plan.state(),
               rng=self.rng.bit_generator.state,log=self.log,cues=list(self.book.cues.items()),notes=self.book.notes,
               expressions=self.expressions,effort=self.effort,trace=self.trace,hits=self.hits,
               contexts=self.observer.mem.state())
        a.update(formula=self.book.w,stats=self.observer.metrics,picks=self.picks,misses=self.misses,
                 errors=self.errors,examples=self.examples,uncertain=self.uncertain)
        return m,a

    @classmethod
    def load(cls,root,i,file,token):
        m,a=read(file,token)
        s=cls(root,i,m['mode'],m['log'])
        require(s.parent==m['parent'] and s.seed==m['seed'] and np.array_equal(s.book.w,a['formula']),'source')
        s.rng.bit_generator.state=m['rng']
        s.plan=Agenda.load(m['agenda'])
        s.book.cues=dict(m['cues'])
        s.book.notes=m['notes']
        s.hand=Hand.load(m['h'],a)
        for key in ('expressions','effort','trace','hits'):
            setattr(s,key,m[key])
        for key in ('picks','misses','errors','examples','uncertain'):
            setattr(s,key,a[key])
        s.observer.mem.load(m['contexts'])
        s.observer.metrics=a['stats']
        s.reset_stream()
        require(seal(*s.export())==token,'reload drift')
        return s


def exam(s):
    texts={**corpus('a'),**corpus('b')}
    cues={k:int(s.ids[v]) for k,v in {**s.book.cues,**s.book.notes}.items()}
    p=Lexicon(cues,len(s.book.w)).predict(texts)
    exact=np.array([s.book.route(t)[0] for t in texts])
    ans={'kernel':decode(p),'nearest':exact}
    results={name:[test_weights(s.book.w,op[:90],list(texts.values())[:90]),
                   test_weights(s.book.w,op[90:],list(texts.values())[90:])] for name,op in ans.items()}
    train,test=combinations()
    for name,fn in EXTRA.items():
        raw=np.linalg.lstsq(basis(train),fn(*train.T),rcond=1e-10)[0]
        expr=s.expressions.get(name)
        y=fn(*test.T)
        results[name]=[int(good(basis(test)@raw,y).sum()),
                       0 if expr is None else int(good(evaluate(expr,test),y).sum())]
    x,y=s.images[1]
    results['digits']=int(sum((s.hand.read(x[i:i+500].astype(float)/255.)==y[i:i+500]).sum()
                              for i in range(0,len(y),500)))
    return results


def run(root,i,out,mode,steps,resume=None):
    seed=SEEDS[i]
    out.mkdir(parents=True,exist_ok=True)
    _,_,_,base=prior(root,i)
    if resume:
        meta=json.loads(resume.read_text())
        s=Student.load(root,i,resume.parent/meta['file'],meta['token'])
        require(s.mode==mode,'resume mode')
        q=None
    else:
        logs=ask_first(base,seed)
        s=Student(root,i,mode,logs['active'][0])
        q=examine_language(base,list(s.pairs),logs) if mode=='free' else None
    begin=monotonic()
    t=s.t
    for j in range(steps):
        s.step()
        if (j+1)%(max(1,steps//4))==0:
            print(seed,mode,s.t,s.hits,flush=True)
    file=out/f'{seed}-{mode}-{s.t}.npz'
    token=write(file,*s.export())
    restored=Student.load(root,i,file,token)
    score=exam(s)
    require(score==exam(restored),'exam drift')
    result=dict(seed=seed,parent=s.parent,mode=mode,start=t,t=s.t,token=token,file=file.name,
                visits={k:v[0] for k,v in s.plan.stats.items() if k.startswith('ax/')},
                trace=list(s.trace),pretest=q,exam=score,expressions=s.expressions.copy(),effort=s.effort.copy(),
                learned=len(s.book.cues),nphrases=int(np.count_nonzero(s.picks)),asks=s.observer.metrics.tolist(),
                hits={k:list(v) for k,v in s.hits.items()})
    for j in range(32):
        s.step()
        restored.step()
    result['next']=seal(*s.export())
    require(result['next']==seal(*restored.export()),'next steps')
    result['seconds']=round(monotonic()-begin,3)
    file.with_suffix('.json').write_text(json.dumps(result,ensure_ascii=False,indent=1)+'\n')
    print(file.name,token,result['seconds'],flush=True)


if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('root',type=Path)
    a.add_argument('index',type=int,choices=range(4))
    a.add_argument('out',type=Path)
    a.add_argument('mode',choices=('free','cycle'))
    a.add_argument('--steps',type=int,default=STEPS)
    a.add_argument('--resume',type=Path)
    args=a.parse_args()
    require(args.steps>0,'empty course')
    run(args.root,args.index,args.out,args.mode,args.steps,args.resume)
