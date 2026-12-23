"""Language transfer, queries and mutable beliefs. No teacher functions or task names."""
from collections import Counter
from functools import lru_cache
import re
import numpy as np
from .ground11av import basis,good


@lru_cache(maxsize=8192)
def tokens(s):
    out=Counter()
    for word in re.findall('[a-zäöüß]+',s.casefold()):
        if len(word)<3:
            continue
        out['='+word]+=1.7
        word='^'+word+'$'
        for n in (3,4):
            for i in range(len(word)-n+1):
                out[word[i:i+n]]+=1./np.sqrt(n)
    return dict(out)


def kernel(sample,queries):
    # Train-only document frequencies. Unseen strings receive no fitted statistics.
    df=Counter(k for s in sample for k in tokens(s))
    where={k:i for i,k in enumerate(df)}
    scale=np.array([np.log1p(len(sample)/df[k]) for k in df])
    def vector(items):
        a=np.zeros((len(items),len(df)))
        for row,t in zip(a,items):
            for k,val in tokens(t).items():
                if k in where:
                    row[where[k]]=val
        a*=scale
        return a/np.maximum(np.linalg.norm(a,axis=1,keepdims=True),1.e-10)
    return vector(queries)@vector(sample).T


def decode(dist):
    return np.where(dist.max(axis=1)>0,dist.argmax(1),-1)


def margin(dist):
    a=np.partition(dist,-2,axis=1)
    return a[:,-1]-a[:,-2]


def beliefs(k,labels,width):
    # Support from both the nearest explanation and several related ones.
    y=np.eye(width)[labels]
    support=(k**3)@y
    close=np.zeros_like(support)
    for group in np.unique(labels):
        close[:,group]=k[:,labels==group].max(1)
    score=.55*close**3+.45*support
    p=score/np.maximum(score.sum(1,keepdims=True),1.e-10)
    return p


def separation(w,pool):
    # Include every old path, but do not count near-duplicate answers twice.
    vals=basis(pool)@w.T
    z=np.sort(vals,axis=1)
    return vals,(np.diff(z,axis=1)>.001).sum(1)


class Seminar:
    def __init__(self,book,lessons,pool):
        self.book=book
        self.texts=list(lessons)
        self.old=dict(book.cues)
        self.start={**self.old,**book.notes}
        docs=[*self.start,*self.texts]
        self.sim=kernel(docs,self.texts)
        self.pool=pool
        self.values,self.distinct=separation(book.w,pool)
        self.affinity=self.sim[:,len(self.start):]
        self.penalty=(self.affinity**2).sum(1)**.5

    def choose(self,p,unused,asked):
        # Prefer ambiguous examples with neighbors, discount near duplicates.
        uncertainty=1-margin(p)
        novelty=1-self.affinity[:,asked].max(1) if len(asked) else np.ones(len(p))
        e=uncertainty*novelty*self.penalty
        return int(unused[e[unused].argmax()])

    def example(self,scores):
        ids=np.argsort(-scores)[:6]
        v=self.values[:,ids]
        # An input separating explanations is preferable to a collision.
        objective=.05*self.distinct.copy()
        for i,k in enumerate(ids):
            for j in range(i):
                objective+=scores[k]*scores[ids[j]]*20*(abs(v[:,i]-v[:,j])>.001)
        return int(objective.argmax())

    def probabilities(self,entries):
        selection=[*range(len(self.start)),*(len(self.start)+i for i in entries)]
        labels=np.array([*self.start.values(),*entries.values()])
        return beliefs(self.sim[:,selection],labels,len(self.book.w))

    def study(self,teacher,seed,random_text=False,random_numbers=False,budget=36):
        rng=np.random.default_rng([93829,seed])
        order=rng.permutation(len(self.texts))
        choices={}
        log=[]
        for j in range(budget):
            p=self.probabilities(choices)
            unused=np.array([i for i in order if i not in choices])
            i=int(order[j]) if random_text else self.choose(p,unused,list(choices))
            a=int(rng.integers(len(self.pool))) if random_numbers else self.example(p[i])
            y=float(teacher(self.texts[i],self.pool[a]))
            ids=np.flatnonzero(good(self.values[a],y))
            if not len(ids):
                raise ValueError('example outside current repertoire')
            op=int(ids[p[i,ids].argmax()])
            log.append((i,a,y,op,len(ids)))
            choices[i]=op
        return log


class Lexicon:
    def __init__(self,cues,number):
        self.cues=dict(cues)
        self.width=number

    def predict(self,questions):
        k=kernel(list(self.cues),questions)
        return beliefs(k,np.array(list(self.cues.values())),self.width)


class Revision:
    """Reusable per-context score plus recent evidence. The caller supplies no switch flags."""
    def __init__(self,w,pool):
        self.w=w
        self.evals,_=separation(w,pool)
        self.archive={}
        self.recent={}
        self.n={}

    def state(self):
        return {k:[a.tolist(),self.recent[k].tolist(),self.n[k]] for k,a in self.archive.items()}

    def load(self,meta):
        for k,(a,b,c) in meta.items():
            self.archive[k]=np.array(a,dtype=float)
            self.recent[k]=np.array(b,dtype=float)
            self.n[k]=c

    def forecast(self,key,prior,method):
        if key not in self.archive:
            self.archive[key]=np.zeros(len(prior))
            self.recent[key]=np.zeros(len(prior))
            self.n[key]=0
        if method=='literal':
            return prior
        a,b=self.archive[key],self.recent[key]
        if method=='cumulative':
            scores=prior+a
        else:
            scores=.3*prior+.35*a/(1.+a.sum())+b
        return scores/np.maximum(scores.sum(),1.e-12)

    def query(self,p):
        ids=np.argsort(-p)[:5]
        v=self.evals[:,ids]
        z=np.zeros(len(v))
        for i,k in enumerate(ids):
            for j in range(i):
                z+=(p[k]+.01)*(p[ids[j]]+.01)*(abs(v[:,i]-v[:,j])>.001)
        return int(z.argmax())

    def observe(self,key,v,y):
        match=good(v,y)
        if not match.any():
            return
        signal=match/match.sum()
        self.archive[key]+=signal
        self.recent[key]=(.6 if match[self.recent[key].argmax()] else .08)*self.recent[key]+signal
        self.n[key]+=1
