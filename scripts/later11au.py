"""One pass over subsequent lectures. Only prequential feedback controls recall."""
import argparse
import json
from pathlib import Path
import numpy as np
from campus11au import Bank, Course, Learner, SEEDS, DATA, digest, require, seal, write, read
from material11au import announce
from sleep11au import copy

EVIDENCE=DATA.parent/'campus11au'
METHODS=('last','continue','uniform','adaptive','cold')


def assess(p,y):
    idx=np.arange(len(y))
    return [int((p.argmax(1)==y).sum()),len(y),
            round(float(-np.log(np.maximum(1.e-25,p[idx,y])).sum()),7)]


class Readers:
    def __init__(self,states,name,seed):
        self.nets=[copy(state.heads[name]) for state in states]
        self.nets.extend((copy(self.nets[-1]),copy(self.nets[1])))
        self.losses=np.zeros(len(self.nets))
        self.cold=Learner(768,64,seed)
        self.n=0

    def weights(self):
        # Exponentially weighted relative surprise. Every hypothesis stays available.
        a=-self.losses
        w=np.exp(a-a.max())
        return .98*w/w.sum()+.02/len(w)

    def forecasts(self,x):
        p=np.stack([m.scores(x) for m in self.nets])
        adaptive=np.einsum('i,ijk->jk',self.weights(),p)
        return p,dict(last=p[3],continue_=p[4],uniform=p.mean(0),adaptive=adaptive,cold=self.cold.scores(x))

    def observe(self,x,y):
        p,pred=self.forecasts(x)
        l=-np.log(np.maximum(1.e-25,p[:,np.arange(len(y)),y])).mean(1)
        self.losses=.96*self.losses+l-l.min()
        for model in [*self.nets[4:],self.cold]:
            model.learn(x,y)
        self.n+=len(y)
        return assess(pred['adaptive'],y)[2]/len(y)

    def exam(self,x,y):
        _,p=self.forecasts(x)
        return {k.rstrip('_'):assess(v,y) for k,v in p.items()}

    def arrays(self,name):
        a={f'{name}.{j}.{i}':v for j,m in enumerate([*self.nets,self.cold]) for i,v in enumerate(m.arrays())}
        a[name+'.losses']=self.losses
        a[name+'.count']=np.array(self.n)
        return a

    @classmethod
    def load(cls,name,a):
        obj=cls.__new__(cls)
        models=[Learner.load([a[f'{name}.{j}.{i}'] for i in range(13)]) for j in range(7)]
        obj.nets,obj.cold=models[:-1],models[-1]
        obj.losses=a[name+'.losses']
        obj.n=int(a[name+'.count'])
        return obj


def prior(folder,bank):
    info=json.loads((folder/'free-16384.json').read_text())
    seed=info['seed']
    evidence=json.loads((EVIDENCE/f'line{seed}.json').read_text())
    require(info['token']==evidence['check'][0]['token'],'wrong protected endpoint')
    states=[]
    for n in (1024,4096,8192,16384):
        path=folder/f'free-{n}.npz'
        with np.load(path,allow_pickle=False) as rec:
            token=str(rec['seal'])
        obj=Course.resume(bank,path,token)
        require(obj.seed==seed and obj.plan.t==n and obj.plan.mode=='free','wrong trajectory')
        states.append(obj)
    require(seal(*states[-1].export())==info['token'],'endpoint changed')
    for s in states[:-1]:
        require(states[-1].plan.record[:s.plan.t]==s.plan.record,'unrelated intermediate state')
    return states,info


def lesson(readers,bank,plan,offset):
    # A finite library. Selection considers only the remaining subjects.
    available=[name for name,(x,_) in bank.train.items() if offset[name]<len(x)]
    if not available:
        return None
    all_stats=plan.stats
    plan.stats={k:all_stats[k] for k in available}
    try:
        name=plan.choose()
    finally:
        plan.stats=all_stats
    x,y=bank.train[name]
    start=offset[name]
    stop=min(start+64,len(y))
    cost=readers[name].observe(bank.encode(name,x[start:stop]),y[start:stop])
    plan.observe(name,1.-np.exp(-cost))
    offset[name]=stop
    return name


def extend(folder,bank,new,out):
    states,info=prior(folder,bank)
    seed=info['seed']
    names=list(new.train)
    readers={name:Readers(states,name,seed+43+i) for i,name in enumerate(names)}
    plan=type(states[-1].plan).load(json.loads(json.dumps(states[-1].plan.state())))
    offset={name:0 for name in names}
    start=plan.t
    for name in names:
        old_groups=set(bank.groups[name,'train'])|set(bank.groups[name,'test'])
        require(not old_groups.intersection(set(new.groups[name,'train'])|set(new.groups[name,'test'])),
                'lecture already seen')
    while lesson(readers,new,plan,offset):
        pass
    arrays={k:v for name,r in readers.items() for k,v in r.arrays(name).items()}
    meta=dict(seed=seed,parent=info['token'],source=new.key,agenda=plan.state(),offset=offset)
    path=out/f'further{seed}.npz'
    token=write(path,meta,arrays)
    _,restored=read(path,token)
    def score(collection):
        result={}
        for name,reader in collection.items():
            entry={}
            for key,source in [('prior',bank),('later',new)]:
                x,y=source.test[name]
                entry[key]=reader.exam(source.encode(name,x),y)
            result[name]=dict(**entry,examples=reader.n,weights=reader.weights().tolist())
        return result
    after=score({s:Readers.load(s,restored) for s in names})
    require(after==score(readers),'reader restart')
    require(seal(*states[-1].export())==info['token'],'original pupil changed')
    return dict(seed=seed,parent=info['token'],source=new.key,token=token,results=after,
                order=plan.record[start:],bytes=path.stat().st_size)


if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('root',type=Path)
    args.add_argument('out',type=Path)
    p=args.parse_args()
    bank,new=Bank(p.root/'material.npz'),Bank(p.root/'later.npz')
    p.out.mkdir(parents=True,exist_ok=False)
    for i,seed in enumerate(SEEDS):
        summary=extend(p.root/f'pupil-{i}',bank,new,p.out)
        require(seed==summary['seed'],'artifact order')
        (p.out/f'further{seed}.json').write_text(json.dumps(summary,indent=2)+'\n')
        announce('FURTHER',{k:v for k,v in summary.items() if k!='order'})
