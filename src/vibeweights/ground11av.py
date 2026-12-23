"""Private, expandable calculator memory. The teacher never sets a route."""
from collections import Counter
from functools import lru_cache
import re
import numpy as np
from .campus11au import Learner, basis


@lru_cache(maxsize=4096)
def language(text):
    tokens=re.findall('[a-zäöüß]+',text.lower())
    vec=Counter()
    for word in tokens:
        if len(word)<4:
            continue
        vec['='+word]+=2
        for i in range(len(word)-2):
            vec[word[i:i+3]]+=1
    norm=max(1.,sum(x*x for x in vec.values())**.5)
    return {k:x/norm for k,x in vec.items()}


def near(a,b):
    return sum(x*b.get(k,0) for k,x in a.items())


def good(pred,y):
    return np.isclose(pred,y,atol=1.e-4,rtol=1.e-6)


class Tools:
    def __init__(self,weights):
        self.w=np.asarray(weights,dtype=float).copy()
        self.cues={}

    def infer(self,text):
        x=language(text)
        if not x or not self.cues:
            return None
        values=[(near(x,language(s)),k) for s,k in self.cues.items()]
        best=max(p for p,_ in values)
        winners={k for p,k in values if abs(p-best)<1.e-10}
        return next(iter(winners)) if best>0 and len(winners)==1 else None

    def solve(self,k,x):
        if k is None:
            return np.full(len(x),np.nan)
        return basis(x)@self.w[k]

    def explain(self,x,y):
        # A lesson consists of examples governed by the same unknown relationship.
        z=basis(x)
        fits=np.flatnonzero(good(z@self.w.T,y[:,None]).all(0))
        if len(fits):
            return int(fits[0])
        if len(z)<z.shape[1] or not np.isfinite(z).all():
            return None
        w,_,rank,_=np.linalg.lstsq(z,y,rcond=1.e-12)
        if rank<z.shape[1] or not good(z@w,y).all():
            return None
        self.w=np.vstack((self.w,w))
        return len(self.w)-1

    def teach(self,text,x,y):
        k=self.explain(x,y)
        if k is not None:
            self.cues[text]=k
        return k


class Hand:
    """Compare the live reader and a retained copy on later training batches."""
    def __init__(self,seed):
        self.net=Learner(196,10,seed,96)
        self.old=None
        self.loss=np.zeros(2)
        self.seen=0
        self.promotions=0

    def read(self,x):
        shape=x.shape[:-1]
        z=x.reshape(-1,196)
        net=self.net if self.old is None or self.loss[0]<=self.loss[1] else self.old
        return net.scores(z).argmax(1).reshape(shape)

    def practice(self,x,y):
        error=(self.read(x)!=y).mean()
        if self.old is not None:
            recent=[-np.log(m.scores(x)[np.arange(len(x)),y].clip(1.e-20)).mean()
                    for m in (self.net,self.old)]
            self.loss=.97*self.loss+np.asarray(recent)
        self.net.learn(x,y)
        self.seen+=1
        if self.seen%64==0 and (self.old is None or self.loss[0]<self.loss[1]):
            self.old=Learner.load([a.copy() for a in self.net.arrays()])
            self.promotions+=1
            self.loss.fill(0)
        return float(error)

    def save(self):
        meta=dict(seen=self.seen,promotions=self.promotions,loss=self.loss.tolist())
        return meta,{k+str(i):a for k,m in [('live',self.net),('old',self.old)]
                     if m is not None for i,a in enumerate(m.arrays())}

    @classmethod
    def load(cls,meta,a):
        self=cls.__new__(cls)
        self.seen,self.promotions=meta['seen'],meta['promotions']
        self.loss=np.array(meta['loss'])
        self.net=Learner.load([a['live'+str(i)] for i in range(13)])
        self.old=Learner.load([a['old'+str(i)] for i in range(13)]) if 'old0' in a else None
        return self


def unit(x):
    return x/np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1.e-8)


class Context:
    """Compare views before admitting each new scene. Test features never enter memory."""
    def __init__(self,views):
        self.views=views
        self.memory={}
        self.errors=np.zeros(len(views))

    def weights(self):
        p=np.exp(-.4*(self.errors-self.errors.min()))
        return p/p.sum()

    def route(self,i,variant='mix',other=None):
        if not self.memory:
            return None
        ids=np.fromiter(self.memory,int)
        if variant=='mix' or variant in ('wrong_image','wrong_text'):
            views=self.views
            weights=self.weights()
        else:
            views={variant:self.views[variant]}
            weights=[1.]
        scores=np.zeros(len(ids))
        for weight,(name,x) in zip(weights,views.items()):
            want_other=(variant=='wrong_image' and name=='video') or (variant=='wrong_text' and name!='video')
            scores+=weight*(x[ids]@x[other if want_other else i])
        return self.memory[int(ids[scores.argmax()])]

    def remember(self,i,op):
        if i not in self.memory and op is not None:
            if self.memory:
                votes=[self.route(i,k) for k in self.views]
                self.errors=.96*self.errors+np.array([v!=op for v in votes])
            self.memory[i]=op


def from_images(x,y):
    """Fit on possibly misread inputs by reweighting residuals. No clean operands."""
    z=basis(x)
    w=np.ones(len(y))
    for _ in range(24):
        b=np.linalg.lstsq(z*w[:,None],y*w,rcond=1.e-10)[0]
        r=np.abs(z@b-y)
        keep=good(z@b,y)
        if keep.mean()>=.6 and np.linalg.matrix_rank(z[keep])==z.shape[1]:
            return np.linalg.lstsq(z[keep],y[keep],rcond=1.e-10)[0]
        w=1/np.maximum(r,1.e-7)**.5
    return None
