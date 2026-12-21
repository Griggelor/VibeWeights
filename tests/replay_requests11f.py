"""Reconstruct the PT11F6 restricted classrooms without invoking their policies.

PYTHONPATH=src python tests/replay_requests11f.py --journal-dir DIR
"""
import argparse
from collections import Counter
import json
import math
from pathlib import Path

from replay11f import ROLES, WORLDS, check, encode, label, margins, material, starting_pair
from test_exchange_audit11d import infer, learn

SETTINGS = ("full","shared","split","switch")
MODES = ("solo","request","random","wrong","free","synth")


def restrict(groups, setting, exam):
    modified = []
    for n,raw in enumerate(groups):
        axes = {"full":(None,None),"shared":(2,2),"split":(2,1),
                "switch":(2,1) if n<12 else (1,2)}[setting]
        group = {}
        for o,axis in zip(ROLES,axes):
            group[o] = [tuple(.1*v if j==axis else v for j,v in enumerate(x)) for x in raw[o]]
        modified.append(group)
    seen = {x for group in modified for xs in group.values() for x in xs}
    check(len(seen.union(exam))==24*64+512, "repeated sample")
    return modified,seen.union(exam)


def request(pool):
    low = [i for i in range(3) if math.fsum(x[i]*x[i] for x in pool)<.12*32]
    return low[0] if len(low)==1 else None


def indices(mode, points, axis):
    if mode=="solo":
        return []
    if axis is None or mode in ("random","synth"):
        return list(range(8))
    direction = (axis+1)%3 if mode=="wrong" else axis
    ranked = sorted(range(32),key=lambda i:round(abs(points[i][direction]),12),reverse=True)
    return sorted(ranked[:8])


def generate(pool, axis):
    if axis is None:
        return pool[:8]
    return [x[:axis]+((1. if i%2 else -1.),)+x[axis+1:] for i,x in enumerate(pool[:8])]


def pick(mode, core, pair, own, incoming, axis):
    values = margins(core,pair,own+incoming)
    ranked = sorted(range(len(values)),key=values.__getitem__)
    if mode=="free":
        return sorted(ranked[:8])
    extra = [] if axis is None else [
        i for i in ranked if i>=32 and abs(incoming[i-32][axis])>=.6][:3]
    local = [i for i in ranked if i<32][:(8-len(extra))]
    return sorted(local+extra)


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
            if mode=="synth":
                incoming = generate(group[o],axis)
                if axis is not None:
                    check(len(set(incoming))==8 and not blocked.intersection(incoming),"synth overlap")
                    blocked.update(incoming)
            else:
                incoming = [group[peer][i] for i in offered[peer]]
            ids = pick(mode,core,heads[o],group[o],incoming,axis)
            points = group[o]+incoming
            batch = [(points[i],label(world,o,points[i])) for i in ids]
            row = dict(request=axis,offer=offered[o],chosen=ids,labels=[v for _,v in batch])
            for k,v in row.items():
                check(encode(event[o][k])==encode(v),n,o,k,event[o][k],v)
            updated[o] = learn(core,heads[o],batch)
            stats["requested"] += axis is not None
            stats["head_events"] += 1
            stats["updates"] += len(batch)
            stats["accepted"] += sum(i>=32 for i in ids)
            if mode!="synth":
                stats["different_peer_label"] += sum(
                    i>=32 and label(world,peer,x)!=y for i,(x,y) in zip(ids,batch,strict=True))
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
    for seed in range(941,957):
        original,exam = material(seed,"pt11f6-v1")
        stamp = None
        for setting in SETTINGS:
            groups,blocked = restrict(original,setting,exam)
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
                if setting in ("full","shared"):
                    check(encode(runs["solo"]["heads"])==encode(runs["request"]["heads"]),
                          source,"spurious transfer")
                check(encode(base)==stamp,source,"shared write")
    return totals


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--journal-dir", type=Path, required=True)
    print(encode(audit(parser.parse_args().journal_dir)))
