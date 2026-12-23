"""Teachers and fixed splits. Training never imports evaluation labels into the learner."""
from pathlib import Path
import json
import numpy as np
from paper11aw import TASKS
from worksheet11aw import HERE as AW, SEEDS,read,require
from vibeweights.ground11av import basis,good,Hand
from vibeweights.sheet11aw import Notebook
from boards11av import combinations
HERE=AW.parent/'transfer11ax'
OPS={k:f for k,_,_,f in TASKS}
KEYS=list(OPS)
EXTRA={
 'Mindestabstand mit Zugabe':lambda a,b,c,d:abs(a-b)+c,
 'größere der beiden Rechteckflächen':lambda a,b,c,d:np.maximum(a*b,c*d),
 'Anzahl der Kombinationen aus vier Gruppen':lambda a,b,c,d:a*b*c*d,
 'Seitenlänge aus zwei Teilflächen eines Quadrats':lambda a,b,c,d:np.sqrt(a+b)
}


def corpus(name):
    obj=json.loads((HERE/(name+'.json')).read_text())
    require(set(obj)==set(KEYS),'incorrect lesson family')
    return {text:k for k,items in obj.items() for text in items}


def numeric(words):
    known=corpus('lessons')
    return lambda text,x:OPS[known[text]](*x)


def prior(root,i):
    ident=SEEDS[i]
    r=json.loads((AW/f'dialog{ident}.json').read_text())
    m,a=read(root/'state'/f'{ident}-dialog.npz',r['extended'])
    require(m['seed']==ident and m['mode']=='free' and len(m['notes'])==12,'source mismatch')
    b=Notebook(a['formula'],m['cues'])
    b.notes=m['notes']
    return r['extended'],m,a,b


def represented(book):
    x=combinations()[0][:256]
    values=basis(x)@book.w.T
    result={}
    for k,f in OPS.items():
        labels=np.flatnonzero(good(values,f(*x.T)[:,None]).all(0))
        require(len(labels)>0,'missing skill')
        result[k]=int(labels[0])
    return result


def unique_ids(w):
    x=combinations()[0][:256]
    h=basis(x)@w.T
    result=[]
    for i in range(h.shape[1]):
        group=np.flatnonzero(good(h,h[:,i,None]).all(0))
        result.append(int(group[0]))
    return np.array(result)


def cards(root):
    with np.load(root/'digits.npz',allow_pickle=False) as d:
        return [(d[k+'x'].reshape(-1,196),d[k+'y']) for k in ('train','t10k')]
