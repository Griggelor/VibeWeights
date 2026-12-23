"""Chronological tasks. The observer never receives the generator's change marks."""
import numpy as np
from material11ax import KEYS,OPS,combinations,good,basis
from vibeweights.transfer11ax import Revision
CONTEXT=[
 ('Wie viel müssen wir bezahlen?',('versand','kasse','preis')),
 ('Was kommt zusammen?',('gesamt','gruppen','doppelt')),
 ('Wie lang ist der Rand?',('umfang','rand','rahmen')),
 ('Wie groß ist die Fläche?',('platten','dreieck','quader')),
 ('Wie hoch ist das Ergebnis?',('gewinn','erlös','kasse')),
 ('Welchen Abstand soll ich melden?',('abstand','delta','rest')),
 ('Wie weit kommen wir?',('weg','tempo','mittel')),
 ('Wie lautet der Wert der Funktion?',('parabel','integral','steigung')),
 ('Was ergibt die Rechnung mit der Tabelle?',('skalar','det','spur')),
 ('Was ist das Ergebnis der Messreihe?',('streuung','mittel','delta')),
 ('Was ist für die Bestellung einzutragen?',('preis','streifen','versand')),
 ('Was steht auf dem Lieferschein?',('schachtel','quader','platten'))]


def stream(seed,count,test):
    rng=np.random.default_rng([seed,832,int(test)])
    pool=combinations()[int(test)]
    active={}
    for j in range(count):
        name,options=CONTEXT[rng.integers(len(CONTEXT))]
        location=int(rng.integers(3))
        key=('Gast' if test else 'Gruppe')+str(location)+' '+name
        if key not in active:
            active[key]=(list(rng.permutation(options)),0,0,int(rng.integers(6,23)))
        order,phase,age,length=active[key]
        if age>=length:
            phase,age,length=phase+1,0,int(rng.integers(6,23))
        task=order[phase%len(order)]
        x=pool[rng.integers(len(pool))]
        active[key]=order,phase,age+1,length
        yield key,name,x,task,phase,age


class Observer:
    def __init__(self,w,prior):
        self.w=w
        self.pool=combinations()[0][:256]
        self.mem=Revision(w,self.pool)
        self.prior=prior
        self.fixed={}
        self.metrics=np.zeros(6,int)

    def event(self,key,name,x,teach,mode,force=False):
        prior=self.prior[name]
        method='cumulative' if mode=='cumulative' else 'literal' if mode=='literal' else 'recent'
        p=self.mem.forecast(key,prior,method)
        if mode=='first' and key in self.fixed:
            p=self.fixed[key]
        op=int(p.argmax())
        # One teaching example costs one quarter of a failed answer.
        # A selected abstention has a half-unit cost. Forced attempts are also logged.
        worth=1-float(p[op])
        ask=mode=='active' and worth>.25 or mode=='random' and force
        if ask:
            j=self.mem.query(p)
            v=self.mem.evals[j]
            y=teach(self.pool[j])
            self.mem.observe(key,v,y)
            p=self.mem.forecast(key,prior,method)
            op=int(p.argmax())
        abstain=bool(p[op]<.5)
        v=basis(x[None,:])[0]@self.w.T
        y=teach(x)
        right=bool(good(v[op],y))
        if mode!='literal':
            self.mem.observe(key,v,y)
            if mode=='first' and key not in self.fixed:
                self.fixed[key]=self.mem.forecast(key,prior,'recent').copy()
        self.metrics+=np.array([1,right and not abstain,ask,abstain,right,right and not ask],int)
        return right and not abstain,ask,abstain,right


def compare(w,priors,seed,count=4096):
    events=list(stream(seed,count,True))
    # Fix observations first, replay a random request schedule of identical size.
    def run(method,asked=(),ignore=()):
        ob=Observer(w,priors)
        choices=[]
        scores={k:[0,0,0,0,0] for k in ('all','first','switch','settled','return','later')}
        for j,(key,name,x,task,phase,age) in enumerate(events):
            ok,q,skip,guess=ob.event(key,name,x,lambda u:OPS[task](*u),method,j in asked)
            if q:
                choices.append(j)
            tags=['all','first' if phase==0 and age==0 else 'switch' if age==0 else 'settled']
            if phase>=3:
                tags.append('return')
            if j not in ignore:
                tags.append('later')
            for k in tags:
                r=scores[k]
                for i,v in enumerate((True,ok,q,skip,guess)):
                    r[i]+=int(v)
        return choices,scores
    q,_=run('active')
    ids=set(np.random.default_rng([seed,612]).choice(count,len(q),replace=False))
    skip=ids|set(q)
    return {k:run(k,ids,skip)[1] for k in ('literal','first','cumulative','recent','random','active')}
