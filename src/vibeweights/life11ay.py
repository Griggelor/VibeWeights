"""Open agenda over personal practice, demonstrations, motion and recorded speech."""
import numpy as np
from .campus11au import Agenda,Learner,basis,read
from .ground11av import Hand,good
from .workshop11ax import Workshop
from .search11ax import discover,evaluate
from .transfer11ax import kernel,beliefs
from .motion11ay import camera

CUE='Fahrstrecke bei gleichbleibendem Tempo und gegebener Fahrzeit'
LESSONS={
 CUE:lambda a,b,c,d:a*b,
 'Vorsprung der schnelleren Bahn nach gleicher Zeit':lambda a,b,c,d:abs(a-b)*c,
 'Längere der beiden Fahrstrecken':lambda a,b,c,d:np.maximum(a*b,c*d),
 'Abstand zwischen zwei zurückgelegten Wegen':lambda a,b,c,d:abs(a*b-c*d),
 'Summe aus der längeren und der kürzeren Fahrzeit':lambda a,b,c,d:a+b,
 'Zwei Fahrstrecken nacheinander addieren':lambda a,b,c,d:a*b+c*d,
 'Kürzere der beiden Fahrstrecken':lambda a,b,c,d:np.minimum(a*b,c*d),
 'Weg bis zur Pause und anschließende Weiterfahrt':lambda a,b,c,d:a+b*c}
BASE=['Stimme','Bewegung','Fahrt','Werkstatt','Erklärung','Gegenprobe']


def formula(w,op,x):
    if isinstance(op,int):
        return basis(x)@w[op]
    return evaluate(op,x)


class Materials:
    def __init__(self,root):
        with np.load(root/'digits.npz',allow_pickle=False) as d:
            x=d['trainx'].reshape(-1,196)
            self.bank=[x[d['trainy']==j] for j in range(10)]
        with np.load(root/'speech.npz',allow_pickle=False) as d:
            train=d['s']==0
            self.audio=d['x'][train]
            self.labels=d['y'][train]
        self.voices=[np.flatnonzero(self.labels==k) for k in range(10)]
        rng=np.random.default_rng(116003)
        self.speeds=np.tile(np.arange(1,10),96)
        self.motion=camera(rng,self.speeds)
        self.tracks=[np.flatnonzero(self.speeds==k) for k in range(10)]


class Life:
    def __init__(self,materials):
        self.data=materials
        self.work=Workshop.__new__(Workshop)
        self.work.bank=materials.bank
        self.work.rng=np.random.default_rng(0)
        self.work.hand=Hand(0)
        self.cache=None

    @classmethod
    def begin(cls,data,archive,token,seed,mode):
        self=cls(data)
        self.work.load(*read(archive,token))
        self.work.plan.mode=mode
        self.seed=seed
        self.parent=token
        self.plan=Agenda(BASE,seed+291,mode)
        self.rng=np.random.default_rng([seed,524])
        self.ear=Learner(data.audio.shape[1],10,seed+756,80)
        self.eye=Learner(data.motion.shape[1],9,seed+890,48)
        self.costs={}
        self.pending={}
        self.log=[]
        self.original=list(self.work.known)
        self.questions=Agenda(LESSONS,seed+123,mode)
        self.user={}
        self.contests={}
        return self

    def export(self):
        meta,a=self.work.export()
        m=dict(version=1,parent=self.parent,seed=self.seed,work=meta,plan=self.plan.state(),
               rng=self.rng.bit_generator.state,costs=self.costs,pending=self.pending,
               log=self.log,original=self.original,questions=self.questions.state(),
               user=self.user,contests=self.contests)
        for name,model in [('ear',self.ear),('eye',self.eye)]:
            a.update({name+str(i):v for i,v in enumerate(model.arrays())})
        return m,a

    @classmethod
    def restore(cls,data,m,a):
        if m['version']!=1:
            raise ValueError('Unbekannter Lernstand')
        s=cls(data)
        for k in ('parent','seed','costs','pending','log','original','user','contests'):
            setattr(s,k,m[k])
        s.work.load(m['work'],a)
        s.plan=Agenda.load(m['plan'])
        s.questions=Agenda.load(m['questions'])
        s.rng=np.random.default_rng(0)
        s.rng.bit_generator.state=m['rng']
        for name in ('ear','eye'):
            setattr(s,name,Learner.load([a[name+str(i)] for i in range(13)]))
        return s

    def routes(self,texts,legacy=False):
        items=dict(self.work.known)
        if legacy:
            items={k:items[k] for k in self.original}
        docs=list(items)
        # Repeated aliases of an expression vote for one route.
        ids={}
        options=[]
        labels=[]
        for v in items.values():
            if str(v) not in ids:
                ids[str(v)]=len(ids)
                options.append(v)
            labels.append(ids[str(v)])
        sim=kernel(docs,texts)
        prob=beliefs(sim,np.array(labels),len(options))
        result=[]
        for t,k,p in zip(texts,sim,prob):
            if t in items:
                result.append((items[t],t,1.,1.))
                continue
            j=int(p.argmax())
            pos=int(np.argmax(np.where(np.asarray(labels)==j,k,-1)))
            result.append((options[j],docs[pos],float(p[j]),float(k[pos])))
        return result

    def remember(self,key,op):
        self.work.known[key]=op
        self.work.sync()
        self.cache=None

    def learn_rule(self,name):
        x=self.rng.integers(1,10,(64,4)).astype(float)
        y=LESSONS[name](*x.T)
        known=self.work.known
        if name in known:
            return float((~good(self.work.answer(name,x),y)).mean())
        op=self.routes([name])[0][0]
        loss=float((~good(formula(self.work.w,op,x),y)).mean())
        # Only numerical examples reach the search. Validate on a disjoint suffix.
        pool=[v for v in known.values() if isinstance(v,list)]
        candidates=np.flatnonzero(good(basis(x[:48])@self.work.w.T,y[:48,None]).all(0))
        if len(candidates):
            chosen=int(candidates[0])
        else:
            chosen,_=discover(x[:48],y[:48],pool)
        if chosen is not None and good(formula(self.work.w,chosen,x[48:]),y[48:]).all():
            self.remember(name,chosen)
            self.log.append([self.plan.t,name,chosen])
        return loss

    def mistakes(self,kind,pred,y):
        for a,b in zip(pred,y):
            if a!=b:
                key=f'{kind} {min(a,b)} {max(a,b)}'
                self.pending[key]=self.pending.get(key,0)+1

    def drill(self,kind,pair=None):
        data=self.data
        audio=kind=='Stimme'
        model=self.ear if audio else self.eye
        x,y=(data.audio,data.labels) if audio else (data.motion,data.speeds)
        if pair:
            groups=data.voices if audio else data.tracks
            ids=np.concatenate([self.rng.choice(groups[d],16) for d in pair])
        else:
            ids=self.rng.integers(0,len(y),32)
        target=y[ids]
        offset=0 if audio else 1
        self.mistakes(kind,model.scores(x[ids]).argmax(1)+offset,target)
        return model.learn(x[ids],target-offset)

    def trip(self):
        d=self.data
        i=self.rng.integers(0,len(d.audio),32)
        j=self.rng.integers(0,len(d.motion),32)
        speech=self.ear.scores(d.audio[i]).argmax(1)
        speed=self.eye.scores(d.motion[j]).argmax(1)+1
        self.mistakes('Stimme',speech,d.labels[i])
        self.mistakes('Bewegung',speed,d.speeds[j])
        if CUE not in self.work.known:
            self.learn_rule(CUE)
            return 1.
        pred=self.distance(speed,speech)
        return float((~good(pred,d.labels[i]*d.speeds[j])).mean())

    def distance(self,speed,duration):
        # The inherited basis has reciprocal features. Substitute an operand only
        # on columns whose coefficients are exactly zero for the active route.
        if CUE not in self.work.known:
            return np.full(len(speed),np.nan)
        op=self.work.known[CUE]
        x=np.column_stack([speed,duration,np.ones((len(speed),2))]).astype(float)
        if isinstance(op,int):
            with np.errstate(divide='ignore',invalid='ignore'):
                z=basis(x)
            active=self.work.w[op]!=0
            return z[:,active]@self.work.w[op,active]
        return evaluate(op,x)

    def step(self):
        name=self.plan.choose()
        if name in ('Stimme','Bewegung'):
            loss=self.drill(name)
        elif name=='Fahrt':
            loss=self.trip()
        elif name=='Werkstatt':
            n=int(self.work.count[1])
            self.work.practice()
            loss=float(self.work.count[1]-n)
        elif name=='Erklärung':
            q=self.questions.choose()
            loss=self.learn_rule(q)
            self.questions.observe(q,loss)
        elif name=='Gegenprobe':
            if self.pending:
                keys=list(self.pending)
                k=keys[int(np.argmax([self.pending[s] for s in keys]))] if self.plan.mode=='free' else keys[0]
                self.pending.pop(k)
                kind,a,b=k.split()
                self.costs[k]=self.costs.get(k,0)+1
                loss=self.drill(kind,[int(a),int(b)])
            else:
                loss=self.trip()
        else:
            raise ValueError(name)
        self.plan.observe(name,loss)
        return name,loss
