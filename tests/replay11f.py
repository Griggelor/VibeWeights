"""Rebuild PT11F question exchanges and local learning from the saved PT11A bases.

PYTHONPATH=src python tests/replay11f.py --journal-dir DIR --report docs/evidence/pt11/questions11f.json

The independent model uses scalar recurrences. Nothing is selected using the
saved decisions, teacher answers, weights, exam predictions or report.
"""
import argparse
from collections import Counter
import json
import math
from pathlib import Path

from replay11d import encode, starting_pair, stream
from test_exchange_audit11d import infer, learn

ROLES = ("a", "b")
WORLDS = ("near", "far", "unrelated")
MODES = ("solo", "random", "uncertain", "confident", "diverse", "union")


def check(ok, *where):
    if not ok:
        raise ValueError(f"PT11F replay mismatch: {where}")


def material(seed, version="pt11f-v1"):
    def signal(r):
        return tuple(r.uniform(-1,1) for _ in range(3))+(1.,)
    r = stream(f"{version}:menu:{seed}")
    rounds = [{o:[signal(r) for _ in range(32)] for o in ROLES} for _ in range(24)]
    r = stream(f"{version}:exam:{seed}")
    exam = [signal(r) for _ in range(512)]
    seen = {x for group in rounds for batch in group.values() for x in batch}
    check(len(seen.union(exam))==24*64+512, seed, "reused signal")
    return rounds,exam


def label(world, owner, point):
    a,b,c,_ = point
    if owner=="a":
        return int(5*a+3*c>7*b)
    if world=="unrelated":
        return int(a+b>c)
    if world=="far":
        return int(7*b+3*c>5*a)
    return int(5*a>7*b+2*c)


def margins(core, head, points):
    return [round(abs(infer(core,head,v)[1]-.5),12) for v in points]


def offer(mode, pool, costs):
    if mode in ("solo","random","union"):
        return list(range({"solo":0,"random":8,"union":32}[mode]))
    ranked = sorted(range(32),key=costs.__getitem__,reverse=mode=="confident")
    if mode=="diverse":
        # Recompute all nearest-neighbour distances at every choice.
        selected = ranked[:1]
        rest = sorted(ranked[1:16])
        while len(selected)<8:
            def distance(i):
                def to(j):
                    return math.sqrt(math.fsum((a-b)**2 for a,b in zip(pool[i],pool[j],strict=True)))
                return round(min(map(to,selected)),12)
            next_id = max(rest,key=distance)
            selected.append(next_id)
            rest.remove(next_id)
        return sorted(selected)
    return sorted(ranked[:8])


def diagnose(core, world, o, group, costs, batch, before, actual, points, tally):
    """Replace this block alone with eight locally selected questions."""
    own_ids = sorted(sorted(range(32),key=costs.__getitem__)[:8])
    own = [(group[o][j],label(world,o,group[o][j])) for j in own_ids]
    control = learn(core,before,own)
    displaced = len(set(own)-set(batch))
    check(displaced or actual==control, "identical questions changed the head")
    def hits(head):
        return {i for i,x in enumerate(points) if (infer(core,head,x)[1]>=.5)==label(world,o,x)}
    left,right = hits(actual),hits(control)
    tally.update(extra=displaced,won=len(left-right),lost=len(right-left),
                 better=int(len(left)>len(right)),worse=int(len(left)<len(right)),
                 same=int(len(left)==len(right)))


def replay(seed, world, mode, base, run, groups, exam, stats, diagnosis=None, feedback=None):
    core = base["shared"]
    heads = starting_pair(base,seed)
    if diagnosis is not None:
        r = stream(f"pt11f-v1:audit:{seed}")
        points = [tuple(r.uniform(-1,1) for _ in range(3))+(1.,) for _ in range(128)]
        seen = {x for group in groups for batch in group.values() for x in batch}
        check(len(seen.union(exam,points))==24*64+512+128,"audit leakage")
        totals = {o:Counter() for o in ROLES}
    check(len(run["events"])==len(groups), "round count")
    for n,(group,event) in enumerate(zip(groups,run["events"],strict=True),start=1):
        own = {o:margins(core,heads[o],group[o]) for o in ROLES}
        sent = ({o:offer(mode,group[o],own[o]) for o in ROLES}
                if feedback is None else feedback.offer(group))
        chosen = {}
        next_heads = {}
        # Read only pre-round heads and visit the two receivers in reverse order.
        for o,peer in (("b","a"),("a","b")):
            extra = [group[peer][i] for i in sent[peer]]
            pool = group[o]+extra
            costs = own[o]+margins(core,heads[o],extra)
            indices = sorted(sorted(range(len(pool)),key=costs.__getitem__)[:8])
            batch = [(pool[i],label(world,o,pool[i])) for i in indices]
            expected = dict(offer=sent[o],chosen=indices,labels=[v for _,v in batch])
            for key,values in expected.items():
                check(encode(event[o][key])==encode(values), n,o,key)
            next_heads[o] = learn(core,heads[o],batch)
            chosen[o] = indices
            if diagnosis is not None:
                diagnose(core,world,o,group,own[o],batch,heads[o],next_heads[o],points,totals[o])
            stats["updates"] += len(batch)
            stats["offers"] += len(sent[o])
            stats["selected_peer"] += sum(i>=32 for i in indices)
            stats["different_peer_label"] += sum(
                i>=32 and label(world,peer,x)!=y for i,(x,y) in zip(indices,batch,strict=True))
            stats["head_events"] += 1
        if feedback is not None:
            feedback.observe(group,own,sent,chosen)
        heads = next_heads

    if diagnosis is not None:
        check(encode(totals)==encode(diagnosis),"block counterfactual",totals)
        stats["blocks_checked"] += 48

    hits = {}
    check(set(run["heads"])==set(ROLES), "missing head")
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


def audit(folder,report=None, *, version="pt11f-v1", seeds=range(901,917),
          modes=MODES, feedback_factory=None):
    if report is not None:
        rows = json.loads(report.read_text(encoding="utf-8"))
        check(rows["protocol"]==version and set(rows["worlds"])==set(WORLDS),"wrong report")
        for group in rows["worlds"].values():
            check([r["seed"] for r in group]==list(seeds),"wrong starts")
    totals = {w:{m:Counter() for m in modes} for w in WORLDS}
    for index,seed in enumerate(seeds):
        groups,exam = material(seed,version)
        origin = None
        for world in WORLDS:
            data = json.loads((folder/f"{seed}-{world}.json").read_text(encoding="utf-8"))
            check(data["seed"]==seed and data["world"]==world, seed,world,"source")
            base = data["base"]
            check(origin is None or encode(base)==origin, seed,world,"changed base")
            origin = encode(base)
            check(set(data["runs"])==set(modes), seed,world,"incomplete methods")
            for mode in modes:
                try:
                    run = data["runs"][mode]
                    diagnosis = None
                    if report is not None:
                        row = rows["worlds"][world][index]
                        check(encode(run["results"])==encode(row["results"][mode]["after"]),
                              "reported score")
                        if mode=="uncertain":
                            diagnosis = row["diagnosis"]
                    feedback = None if feedback_factory is None else feedback_factory(mode)
                    replay(seed,world,mode,base,run,groups,exam,totals[world][mode],
                           diagnosis=diagnosis,feedback=feedback)
                except ValueError as exc:
                    raise ValueError(f"{seed}/{world}/{mode}: {exc}") from exc
            check(encode(base)==origin, seed,world,"core write")
    return totals


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--journal-dir", type=Path, required=True)
    parser.add_argument("--report", type=Path, help="Also check per-start block counterfactuals")
    args = parser.parse_args()
    print(encode(audit(args.journal_dir,args.report)))
