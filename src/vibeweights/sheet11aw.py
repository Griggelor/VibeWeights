"""Perception, grouping and inquiry. No worksheet generator or formula labels here."""
from collections import Counter
from functools import lru_cache
import numpy as np
from .ground11av import near,language,good,basis,from_images


def spans(v):
    a=np.flatnonzero(v)
    if not len(a):
        return []
    i=np.r_[0,np.flatnonzero(np.diff(a)>3)+1]
    return list(zip(a[i],a[np.r_[i[1:],len(a)]-1]+1))


@lru_cache(maxsize=4096)
def instruction(text):
    row,body=text.split(' Zeile, ')
    idx=('erste','zweite','dritte','vierte').index(row)
    return idx,None if body=='unterstrichen' else tuple(int(v)-1 for v in body.split()[1:])


def scan(pages,refs):
    # Find horizontal annotations independently of the glyphs. Boxes do not cross
    # the interface. A failed parse abstains, preserving the original denominator.
    ink=pages.copy()
    lines=(ink==255).sum(2)>=40
    ink[lines]=0
    flags=np.where(lines[:,:,None],pages,0)
    out=np.zeros((len(refs),4,196),np.float32)
    ok=np.zeros(len(refs),bool)
    indices=[]
    for k,page in enumerate(ink):
        rows=spans(page.max(1)>9)
        if len(rows)!=4:
            continue
        for j in range(4*k,4*k+4):
            row,loc=instruction(refs[j])
            top,bottom=rows[row]
            band=page[top:bottom]
            cols=spans(band.max(0)>9)
            if len(cols)!=6:
                continue
            if loc is None:
                marker=flags[k,bottom:bottom+9].max(0)
                loc=[i for i,(l,r) in enumerate(cols) if marker[(l+r)//2]]
            if len(loc)!=4:
                continue
            indices.extend((k,j,i,top,bottom,*cols[c]) for i,c in enumerate(loc))
            ok[j]=True
    if not indices:
        return out,ok
    pg,j,i,t,b,l,r=np.asarray(indices).T
    # Center by ink mass. Gather all regions in parallel and discard neighboring ink.
    yy=(t+b)//2
    xx=(l+r)//2
    def crop(y,x,size):
        shift=np.arange(-size,size)
        rows=y[:,None]+shift
        cols=x[:,None]+shift
        a=ink[pg[:,None,None],rows.clip(0,ink.shape[1]-1)[:,:,None],
              cols.clip(0,ink.shape[2]-1)[:,None,:]]
        return a*((rows>=t[:,None])&(rows<b[:,None]))[:,:,None]*((cols>=l[:,None])&(cols<r[:,None]))[:,None,:]
    wide=crop(yy,xx,9).astype(float)
    mass=np.maximum(1,wide.sum((1,2)))
    delta=np.arange(-9,9)+.5
    cy=np.rint(wide.sum(2)@delta/mass).astype(int)
    cx=np.rint(wide.sum(1)@delta/mass).astype(int)
    out[j,i]=crop(yy+cy,xx+cx,7).reshape(len(j),196)/255.
    return out,ok


@lru_cache(maxsize=16384)
def similarity(x,y):
    return near(language(x),language(y))


class Notebook:
    """Collect scattered evidence by surface wording, merge by numerical agreement."""
    def __init__(self,w,cues):
        self.w=w.copy()
        self.cues=dict(cues)
        self.pending={}
        self.notes={}
        self.cache={}
        self.trials=0

    def route(self,text):
        if text in self.notes:
            return self.notes[text],1.
        if text in self.cues:
            return self.cues[text],1.
        if text not in self.cache:
            scores=Counter()
            for s,k in self.cues.items():
                scores[k]=max(scores[k],similarity(text,s))
            first=scores.most_common(2)
            if not first or first[0][1]==0:
                return -1,0.
            k,a=first[0]
            gap=a-(first[1][1] if len(first)>1 else 0.)
            self.cache[text]=(k if gap>1.e-9 else -1,min(.99,.4*a+1.5*gap))
        return self.cache[text]

    def learn(self,text,x,y):
        if text in self.cues:
            return
        entry=self.pending.setdefault(text,dict(x=[],y=[],waiting=None))
        entry['x'].append(x.tolist())
        entry['y'].append(float(y))
        n=len(entry['y'])
        if n%32:
            return
        z=basis(np.asarray(entry['x']))
        targets=np.asarray(entry['y'])
        agree=good(z@self.w.T,targets[:,None]).mean(0)
        best=int(agree.argmax())
        if agree[best]>=.6:
            self.link(text,best)
        elif entry['waiting'] is not None and n>=64:
            candidate=np.asarray(entry['waiting'])
            if good(z@candidate,targets).mean()>=.6:
                self.w=np.vstack((self.w,candidate))
                self.link(text,len(self.w)-1)
            else:
                entry['waiting']=None
        elif n>=256:
            self.trials+=1
            w=from_images(np.asarray(entry['x']),targets)
            if w is not None:
                entry['waiting']=w.tolist()
            entry['x'],entry['y']=[],[]

    def link(self,text,k):
        self.cues[text]=k
        self.pending.pop(text,None)
        self.cache.clear()

    def solve(self,op,x):
        values=np.einsum('ij,ij->i',basis(x),self.w[np.maximum(0,op)])
        values[np.asarray(op)<0]=np.nan
        return values


def recognize(hand,images):
    if images.dtype!=np.uint8:
        raise ValueError("use byte-scale handwriting")
    model=hand.net if hand.old is None or hand.loss[0]<=hand.loss[1] else hand.old
    p=model.scores(images.reshape(-1,196).astype(float)/255.)[:,1:]
    return (p/p.sum(1,keepdims=True)).reshape(*images.shape[:-1],9)


class Inquiry:
    """Estimate the value of one clarification from observed answer changes."""
    def __init__(self):
        # Confidence bins for vision and language. Counts refer to requested replies.
        self.count=np.zeros((2,6,6),int)
        self.reward=np.zeros_like(self.count)

    def options(self,p,confidence,rng=None):
        uncertain=1-p.max(2)
        col=uncertain.argmax(1)
        vision=uncertain.max(1)
        words=1-confidence
        a=np.minimum((vision*6).astype(int),5)
        b=np.minimum((words*6).astype(int),5)
        n=self.count[:,a,b]
        v=(self.reward[:,a,b]+np.stack([vision,words])*4)/(n+4)
        if rng is not None:
            v+=rng.normal(0,.15,v.shape)/np.sqrt(1+n)
        return a,b,col,v

    def pick(self,p,confidence,valid,rng=None,maximum=8):
        a,b,col,v=self.options(p,confidence,rng)
        score=np.where(valid,v.max(0),-np.inf)
        ids=np.argsort(-score,kind='stable')[:maximum]
        ids=ids[score[ids]>0]
        action=v[:,ids].argmax(0)
        return ids,action,col[ids],a[ids],b[ids]

    def observe(self,choice,gains):
        _,kind,_,a,b=choice
        np.add.at(self.count,(kind,a,b),1)
        np.add.at(self.reward,(kind,a,b),gains)


def answer(hand,book,ink,cues,valid):
    p=recognize(hand,ink)
    x=p.argmax(2).astype(float)+1.
    routes=[book.route(t) for t in cues]
    op=np.array([v[0] for v in routes])
    conf=np.array([v[1] for v in routes])
    before=book.solve(op,x)
    before[~valid]=np.nan
    return p,x,op,conf,before


def amend(hand,book,initial,choice,redrawn,rephrased):
    # The caller supplies only the specific requested glyphs and reformulations.
    p,x,op,conf,before=initial
    ids,kinds,cols,_,_=choice
    after=before.copy()
    if not len(ids):
        return after
    obs=x[ids].copy()
    route=op[ids].copy()
    i=np.flatnonzero(kinds==0)
    if len(i):
        again=recognize(hand,redrawn)
        obs[i,cols[i]]=(p[ids[i],cols[i]]*again).argmax(1)+1
    for j,cue in zip(np.flatnonzero(kinds==1),rephrased,strict=True):
        k,score=book.route(cue)
        if score>=conf[ids[j]]:
            route[j]=k
    after[ids]=book.solve(route,obs)
    return after
