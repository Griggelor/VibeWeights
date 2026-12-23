"""Restore verified personal checkpoints. Construct new, disjoint opportunities."""
import io
import json
import zipfile
import numpy as np
from discover11ap import (SEEDS,DEST,parent,life,episodes,senses,digest,require,
                          fingerprint,query,answer)
from resume11ap import checkpoint,restore
from episodes11ap import COLUMNS
from material11am import vector
from material11an import ACTIVITIES
from vibeweights.explore11ap import parse
from vibeweights.depth11aq import Reflect


def recover(seed):
    pupil,_,data = parent(seed)
    proof = next(v for v in json.loads((DEST/'life.json').read_text()) if v['seed']==seed)
    x,log = episodes('explore')
    cache = senses(pupil.net,x)
    obj,seals = life(seed,fingerprint(pupil),cache,True)
    require(proof['seals']==seals,'AP trajectory')
    package = checkpoint(pupil,obj,digest(log))
    parent_copy,obj = restore(package,data[0],proof,6)
    require(fingerprint(parent_copy)==proof['origin'],'original changed')
    return parent_copy,obj,cache,proof


def windows():
    # Earlier AO secondary material stopped at segment 32. Activity 18 was unused.
    results = {}
    seen = set()
    with zipfile.ZipFile('activities.zip') as archive:
        for split,people in [('train',(1,2,3,4)),('dev',(5,6)),('test',(7,8))]:
            actions = ACTIVITIES[1]+((18,) if split=='test' else ())
            keys = [(p,a,s) for p in people for a in actions for s in range(33,61,2)]
            signals,log = [],[]
            for p,a,s in keys:
                log.append([p,a,f'{p}/{a}/{s}',s])
                for i in (s,s+1):
                    name = f'data/a{a:02}/p{p}/s{i:02}.txt'
                    require(name not in seen,'duplicate observation')
                    seen.add(name)
                    data = np.loadtxt(io.BytesIO(archive.read(name)),delimiter=',')
                    require(data.shape==(125,45) and np.isfinite(data).all(),'invalid signal')
                    signals.extend(data[:,j:j+6].T for j in COLUMNS)
            results[split] = vector(signals).reshape(len(log),2,5,512),log
    return results


def sensor_cases(net,key,raw):
    src,lag,to = parse(key)
    parts = {}
    for split,(features,log) in raw.items():
        x,y = senses(net,features)
        parts[split] = query(x,key),answer(y,key),y[:,0,to] if lag and to in src else None,log
    return parts


def selected(proof):
    goals = proof['goals']
    return min(goals,key=lambda k:(-goals[k][1],-goals[k][0],k))


def visual_cases(net,raw):
    # All normalizers use training prefixes alone. Prior image route plus direct input.
    x = raw['train'][0].astype(float)
    mu,sigma = x.mean(0),np.maximum(.001,x.std(0))
    parts = {}
    for split,(a,y,last,log) in raw.items():
        z = np.clip((a-mu)/sigma,-5,5)
        h = net.forward(0,z)[0]
        parts[split] = (np.column_stack([z,h]),y.astype(float)*8,last.astype(float)*8,log)
    return parts

