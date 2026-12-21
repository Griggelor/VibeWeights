"""Independent PT11F7 direction, offer and local-state checks.

PYTHONPATH=src python tests/replay_direction11f.py --journal-dir DIR
"""
import argparse
from collections import Counter
import json
import math
from pathlib import Path

from replay11f import ROLES, WORLDS, check, encode, label, margins, material, starting_pair, stream
from test_exchange_audit11d import infer, learn

SETTINGS = ("full","shared","split")
MODES = ("solo","raw","borrow","random","synth","adaptive")


def projection(x,d):
    return math.fsum(a*b for a,b in zip(x[:3],d,strict=True))


def request(pool):
    # Recover the largest column of the cofactor matrix from its 2x2 minors.
    axes = list(zip(*pool,strict=True))[:3]
    rows = [[math.fsum(a*b for a,b in zip(u,v,strict=True))/len(pool)
             for v in axes] for u in axes]
    def normal(u,v):
        return [(u[(j+1)%3]*v[(j+2)%3]-v[(j+1)%3]*u[(j+2)%3]) for j in range(3)]
    choices = [normal(rows[a],rows[b]) for a,b in ((0,1),(0,2),(1,2))]
    vector = max(choices,key=lambda v:round(math.hypot(*v),12))
    size = math.hypot(*vector)
    if size<.005:
        return None
    scale = math.copysign(size,max(vector,key=abs))
    direction = tuple(v/scale for v in vector)
    if math.fsum(projection(x,direction)**2 for x in pool)>=len(pool)*.025:
        return None
    return tuple(round(v,10) for v in direction)


def bounded(x):
    scale = max([1.]+list(map(abs,x)))
    return tuple(v/scale for v in x)+(1.,)


def restrict(seed, original, setting, exam):
    r = stream(f"pt11f7-v1:angle:{seed}")
    angle = r.uniform(math.pi/6,math.pi/3)
    c,s = math.cos(angle),math.sin(angle)
    def restrict_one(o,x):
        if setting=="full":
            return x
        u,v = (-s,c) if setting=="split" and o=="b" else (c,s)
        a,b,d,_ = x
        # Apply the two-dimensional contraction matrix directly.
        return bounded((a,(1-.9*u*u)*b-.9*u*v*d,(1-.9*v*v)*d-.9*u*v*b))
    groups = [{o:[restrict_one(o,x) for x in group[o]] for o in ROLES} for group in original]
    seen = {x for group in groups for xs in group.values() for x in xs}
    check(len(seen.union(exam))==24*64+512, "repeated sample")
    return groups,seen.union(exam)


def indices(mode,pool,normal):
    if mode=="solo":
        return []
    if normal is None or mode=="random":
        return list(range(8))
    def strength(i):
        return round(abs(projection(pool[i],normal)),12)
    return sorted(sorted(range(32),key=strength,reverse=True)[:8])


def reconstruct(mode,own,other,axis):
    if axis is None:
        return "none",other
    if mode=="raw":
        return "raw",other
    def replace(x,t):
        old = projection(x,axis)
        return bounded(tuple(v-old*w+t*w for v,w in zip(x[:3],axis,strict=True)))
    borrowed = [replace(x,projection(y,axis)) for x,y in zip(own[:8],other,strict=True)]
    enough = sum(abs(projection(x,axis))>=.6 for x in borrowed)>=3
    if mode=="synth" or (mode=="adaptive" and not enough):
        return "synth",[replace(x,(-1.)**(i+1)) for i,x in enumerate(own[:8])]
    return "borrow",borrowed


def replay(seed,world,base,mode,run,groups,exam,blocked,stats):
    core = base["shared"]
    heads = starting_pair(base,seed)
    check(len(run["events"])==24,"wrong lesson count")
    for n,(group,event) in enumerate(zip(groups,run["events"],strict=True),start=1):
        wanted = {o:(None if mode=="solo" else request(group[o])) for o in ROLES}
        offered = {o:indices(mode,group[o],wanted[peer]) for o,peer in zip(ROLES,ROLES[::-1])}
        updated = {}
        for o,peer in zip(ROLES[::-1],ROLES):
            axis = wanted[o]
            received = [group[peer][j] for j in offered[peer]]
            source,extra = reconstruct(mode,group[o],received,axis)
            if source in ("borrow","synth"):
                check(len(set(extra))==8 and not blocked.intersection(extra),"new questions overlap")
                blocked.update(extra)
            points = group[o]+extra
            costs = margins(core,heads[o],points)
            order = sorted(range(len(points)),key=costs.__getitem__)
            feasible = [] if axis is None else [
                i for i in order if i>=32 and abs(projection(points[i],axis))>=.6][:3]
            own = [i for i in order if i<32][:(8-len(feasible))]
            ids = sorted(own+feasible)
            batch = [(points[i],label(world,o,points[i])) for i in ids]
            row = dict(request=axis,offer=offered[o],source=source,chosen=ids,labels=[v for _,v in batch])
            for k,v in row.items():
                check(encode(event[o][k])==encode(v),n,o,k,event[o][k],v)
            updated[o] = learn(core,heads[o],batch)
            stats["head_events"] += 1
            stats["updates"] += len(batch)
            stats["rounds_"+source] += 1
            stats["used_"+source] += len(feasible)
        heads = updated

    hits = {}
    check(set(run["heads"])==set(ROLES),"missing head")
    for o in ROLES:
        stored = run["heads"][o]
        delta = max(abs(a-b) for ref,pair in zip(heads[o],stored,strict=True)
                    for a,b in zip(ref,pair,strict=True))
        check(all(type(x) in (float,int) and math.isfinite(x) for part in stored for x in part)
              and delta<1.e-10, o,"weights",delta)
        stats["max_abs_error"] = max(stats["max_abs_error"],delta)
        hits[o] = set()
        for i,x in enumerate(exam):
            predicted = infer(core,heads[o],x)[1]>=.5
            check(predicted==(infer(core,stored,x)[1]>=.5), o,"prediction",i)
            if predicted==label(world,o,x):
                hits[o].add(i)
        stats["decisions"] += len(exam)
    scores = [len(hits["a"]),len(hits["b"]),len(hits["a"] & hits["b"])]
    check(encode(scores)==encode(run["results"]), "scores", scores)
    stats["both"] += scores[2]
    stats["trajectories"] += 1


def audit(folder):
    totals = {s:{w:{m:Counter() for m in MODES} for w in WORLDS} for s in SETTINGS}
    for seed in range(961,977):
        original,exam = material(seed,"pt11f7-v1")
        stamp = None
        for setting in SETTINGS:
            groups,blocked = restrict(seed,original,setting,exam)
            for world in WORLDS:
                source = folder/f"{seed}-{world}-{setting}.json"
                data = json.loads(source.read_text(encoding="utf-8"))
                check((data["seed"],data["world"],data["setting"])==(seed,world,setting),source)
                base,runs = data["base"],data["runs"]
                check(stamp is None or stamp==encode(base),source,"wrong base")
                stamp = encode(base)
                check(set(runs)==set(MODES),source,"incomplete control")
                for mode in MODES:
                    try:
                        replay(seed,world,base,mode,runs[mode],groups,exam,blocked.copy(),
                               totals[setting][world][mode])
                    except ValueError as exc:
                        raise ValueError(f"{seed}/{world}/{setting}/{mode}: {exc}") from exc
                if setting=="full":
                    check(encode(runs["solo"]["heads"])==encode(runs["adaptive"]["heads"]),
                          source,"spurious transfer")
                check(encode(base)==stamp,source,"shared write")
    return totals


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--journal-dir", type=Path, required=True)
    print(encode(audit(parser.parse_args().journal_dir)))
