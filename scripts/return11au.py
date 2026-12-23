"""Continue PT11AT state. Compare archived and locally repaired hypotheses before routing."""
import json
import numpy as np
from life11as import target, DEST, digest, require
from vibeweights.trust11at import Risk, Memory
from vibeweights.experience11as import Head


class History:
    def __init__(self,line):
        base=json.loads((DEST/f"line{line['seed']}.json").read_text())
        require(digest(base)==line['parent'],'parent mismatch')
        earlier=line['stream']['duplicates']['state']
        self.keys=np.array(base['state']['heads']+earlier['extra'])
        self.maps=self.keys.argmax(-1)
        self.risk=Risk.load(line['stream']['risk'])
        self.live=[Memory.load(m) for m in earlier['memory']]
        self.gram=np.eye(6)
        self.value=np.zeros(6)
        self.stats=[0,0,0,0]
        self.known=np.stack([target(i,True) for i in range(48)])

    def save(self):
        return dict(risk=self.risk.save(),live=[m.save() for m in self.live],gram=self.gram.tolist(),
                    value=self.value.tolist(),stats=self.stats)

    def restore(self,d):
        self.live=[Memory.load(m) for m in d['live']]
        self.gram,self.value=np.array(d['gram']),np.array(d['value'])
        self.risk=Risk.load(d['risk'])
        self.stats=list(d['stats'])

    def panel(self,seed,number,size,test):
        rng=np.random.default_rng([seed,3124,number,int(test)])
        # Eight previously learned contexts are excluded from this round's practice.
        for j in range(size):
            channel=j%4
            i=int(rng.integers(40,48) if test else rng.integers(40))
            real=self.known[i].copy()
            changed=bool(rng.integers(2))
            if changed:
                a,b=rng.choice(8,2,replace=False)
                real[a]=(real[a]+rng.integers(1,4))%4
                real[b]=(real[b]+rng.integers(1,4))%4
            yield channel,real,rng.permutation(8),changed

    def options(self,m,ids,seen):
        local=m.head.w.argmax(-1)
        errors=(local[ids]!=seen).sum()
        local[ids]=seen
        mismatch=(self.maps[:,ids]!=seen).sum(1)
        winners=np.flatnonzero(mismatch==mismatch.min())
        # Retain uncertainty when several past situations fit the demonstration.
        tally=np.eye(4)[self.maps[winners]].mean(0)
        recall=tally.argmax(-1)
        recall[ids]=seen
        z=np.array([1.,errors/3.,mismatch.min()/3.,1./len(winners),
                    (recall!=local).mean(),tally.max(1).mean()])
        return local,recall,z

    def learn(self,seed,visit):
        wrong=0
        for chan,truth,perm,_ in self.panel(seed,visit,16,False):
            m=self.live[chan]
            m.advance()
            local,recall,z=self.options(m,perm[:3],truth[perm[:3]])
            for r in perm[:3]:
                m.observe(int(r),int(truth[r]))
            features=m.features(self.keys)
            priority=features@self.risk.weights()+.5*(local!=recall)
            r=int(perm[3:][np.argmax(priority[perm[3:]])])
            use=bool(z@np.linalg.solve(self.gram,self.value)>0)
            a,b=int(local[r]!=truth[r]),int(recall[r]!=truth[r])
            # Use only the fourth observed value to assess the two earlier hypotheses.
            self.gram+=np.outer(z,z)
            self.value+=z*(a-b)
            self.risk.update(features[r],a)
            if use:
                m.head=Head(m.head.w.max()*4/3*(np.eye(4)[recall]-.25))
                m.switches+=1
            m.observe(r,int(truth[r]))
            self.stats=[v+x for v,x in zip(self.stats,[a,b,int(use),int(a!=b)])]
            wrong+=b if use else a
        return wrong/16

    def exam(self,seed):
        result=np.zeros((2,5),int)
        beta=np.linalg.solve(self.gram,self.value)
        for chan,truth,perm,changed in self.panel(seed,0,512,True):
            local,recall,z=self.options(self.live[chan],perm[:3],truth[perm[:3]])
            use=z@beta>0
            ids=perm[3:]
            counts=[int((pred[ids]==truth[ids]).sum()) for pred in (local,recall,recall if use else local)]
            result[int(changed)]+=[*counts,int(use),len(ids)]
        return result.tolist()
