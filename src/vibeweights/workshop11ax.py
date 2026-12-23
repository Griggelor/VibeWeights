"""Rehearsal from the learner's own named knowledge, with a growing agenda."""
import numpy as np
from .campus11au import Agenda,basis
from .ground11av import good
from .search11ax import evaluate
from .page11ax import numbers
from .review11ax import simplify


class Workshop:
    def __init__(self,student,mode):
        self.plan=Agenda([],student.seed+741,mode)
        self.rng=np.random.default_rng([student.seed,4425])
        self.known={**student.book.cues,**student.book.notes,**student.expressions}
        self.hand=student.hand
        self.w,_=simplify(student.book.w,student.pool)
        x,y=student.images[0]
        self.bank=[x[y==j] for j in range(10)]
        self.count=np.zeros(4,dtype=np.int64)
        self.sync()

    def sync(self):
        for k in self.known:
            if k not in self.plan.stats:
                self.plan.add(k)

    def answer(self,key,x):
        f=self.known[key]
        return basis(x)@self.w[f] if isinstance(f,int) else evaluate(f,x)

    def practice(self):
        self.sync()
        key=self.plan.choose()
        lengths=np.minimum(9,self.rng.geometric(.5,4))
        labels=self.rng.integers(10,size=int(lengths.sum()))
        idx=np.cumsum(lengths)-lengths
        labels[idx]=self.rng.integers(1,10,4)
        ink=np.stack([self.bank[u][self.rng.integers(len(self.bank[u]))] for u in labels])
        expected=np.add.reduceat(labels*10.**(np.repeat(idx+lengths,lengths)-np.arange(len(ink))-1),idx)
        actual=numbers(self.hand,np.split(ink,idx[1:]))
        success=bool((actual>0).all() and good(self.answer(key,actual[None,:]),
                                                self.answer(key,expected[None,:]))[0])
        if not success:
            self.hand.practice(ink.astype(float)/255.,labels)
        self.count+=[1,not success,len(ink),0 if success else len(ink)]
        self.plan.observe(key,float(not success))

    def export(self):
        h,a=self.hand.save()
        m=dict(plan=self.plan.state(),rng=self.rng.bit_generator.state,known=self.known,h=h)
        a.update(w=self.w,count=self.count)
        return m,a

    def load(self,m,a):
        self.plan=Agenda.load(m['plan'])
        self.rng.bit_generator.state=m['rng']
        self.known=m['known']
        self.hand=type(self.hand).load(m['h'],a)
        self.count,self.w=a['count'],a['w']
