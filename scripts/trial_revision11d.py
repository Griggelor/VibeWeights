"""D6. Reduced sharing and exact withdrawal of a calibration observation."""
from vibeweights.joint11d import check_panels
import json
from pathlib import Path
import tempfile

import stories11d as stories
import trial_partial11d as d5
from lesson11d import initial, OWNERS, teach, WORLDS
from preschool_course11 import freeze
from trial_joint11d import parent, reserve, ROOT, WORDS, lesson
from trial_pt11c import follow
from trial_rates07 import examples, rng
from trial_school10 import probability
from vibeweights.local11c import local
from vibeweights.school10 import digest, encode, require

VERSION = "pt11d6-v1"
SEEDS = tuple(range(741,757))
ARMS = (*d5.MODES,"direct")
LANGUAGE = ("joint","repeat","free")


def material(seed):
    groups = d5.probes(seed)
    for group in groups:
        for i in range(1,len(group),2):
            group[i] = tuple(-x for x in group[i][:3])+(1.,)
    return groups


def calibrate(base, seed, world, withdraw=False, resume=None):
    """The host binds a clean two-round checkpoint to one learner and classroom."""
    groups = material(seed)
    origin = digest([VERSION,seed,world,base,groups])
    if resume is None:
        heads,labels = initial(base,seed),[]
    else:
        body, receipt = resume
        require(digest([origin,2,body])==receipt, "wrong origin or damaged checkpoint")
        heads,labels = json.loads(body)
        require(len(labels)==2, "wrong lesson")
    saved = resume
    for axis in range(len(labels),3):
        pair = {}
        for o in OWNERS:
            batch = []
            pair[o] = []
            for i,x in enumerate(groups[axis]):
                missing = withdraw and (axis,o,i)==(2,"a",0)
                y = None if missing else teach(world,o,x)
                pair[o].append(y)
                if not missing:
                    batch.append((x,y))
            heads[o] = d5.update(base,heads[o],batch)
        labels.append(pair)
        if axis==1:
            body = encode([heads,labels])
            saved = body,digest([origin,2,body])
    missing = sum(y is None for pair in labels for ys in pair.values() for y in ys)
    require(missing==int(withdraw), "withdrawal mismatch")
    relation = None if missing else d5.detect(labels)
    return heads,relation,saved,digest(labels)


def direct_start(base,seed,world,used):
    state = initial(base,seed)
    r = rng(VERSION,"direct",seed)
    for _ in range(3):
        for o in OWNERS:
            pool = [tuple(r.uniform(-1,1) for _ in range(3))+(1.,) for _ in range(32)]
            for x in pool:
                reserve(used,x)
            chosen = d5.choose(local(base,*state[o]),pool,8)
            state[o] = d5.update(base,state[o],[(x,teach(world,o,x)) for x in chosen])
    return state


def prepare(base,seed,world,inventory):
    prior = digest(base)
    used = inventory.copy()
    for group in material(seed):
        for x in group:
            reserve(used,x)
    start,relation,saved,stamp = calibrate(base,seed,world)
    menus = d5.schedule(seed,relation,2)
    for group in menus:
        for raw,plane in group.values():
            for x in raw+plane:
                reserve(used,x)

    def train(heads,rel,mode):
        # The raw menus stay identical with or without the calibration.
        return d5.learn(base,heads,menus,rel,mode,lambda o,x:teach(world,o,x),2)

    models = {k:train(start,relation,k) for k in d5.MODES}
    models["direct"] = train(direct_start(base,seed,world,used),None,"free")
    removed,none,_,new_stamp = calibrate(base,seed,world,True,saved)
    require(none is None and new_stamp!=stamp,"stale evidence")
    clean,empty,_,fresh_stamp = calibrate(base,seed,world,True)
    require(fresh_stamp==new_stamp and empty is None,"withdrawal transcript")
    withdrawn = train(removed,none,"joint")
    require(withdrawn==train(clean,empty,"joint") and not withdrawn[1],"withdrawal replay")
    confirmed,rel,_,again = calibrate(base,seed,world,False,saved)
    require(again==stamp and train(confirmed,rel,"joint")==models["joint"],"confirmation replay")
    stale = dict(withdrawn[0], b=models["joint"][0]["b"])
    practice = []
    for n in range(96):
        s = ("old_a","old_b")[n%2]
        for x,y in examples(s,f"{VERSION}-later-{n}",8,seed):
            reserve(used,tuple(x))
            practice.append((s,(x,y)))
    future,_ = follow(base,None,.1,practice)
    require(digest(base)==prior, "changed shared core")
    return base,future,models,withdrawn,stale,relation,used


def views(base,heads):
    return {o:local(base,*heads[o]) for o in OWNERS}


def assess(seed,world,frozen,books):
    base,future,models,withdrawn,stale,relation,seen = frozen
    blocked,results = seen.copy(), {}
    for phase,core in (("after",base),("fresh",future)):
        r = rng(VERSION,"exam",seed,phase)
        inputs = [tuple(r.uniform(-1,1) for _ in range(3))+(1.,) for _ in range(512)]
        for x in inputs:
            reserve(blocked,x)
        target = {o:[stories.truth(o,x[:3],world) for x in inputs] for o in OWNERS}
        results[phase] = {}
        heads = {k:v[0] for k,v in models.items()}
        if phase=="after":
            heads.update(withdrawn=withdrawn[0],stale=stale)
        decisions = {}
        for mode,state in heads.items():
            experts = views(core,state)
            hit = [[(probability(experts[o],"switch",x)>=.5)==y
                    for x,y in zip(inputs,target[o],strict=True)] for o in OWNERS]
            decisions[mode] = hit
            results[phase][mode] = [sum(hit[0]),sum(hit[1]),sum(a and b for a,b in zip(*hit))]
        if phase=="after":
            require(decisions["withdrawn"][0]==decisions["stale"][0] and
                    decisions["joint"][1]==decisions["stale"][1], "wrong stale control")
            stale_changes = sum(x!=y for x,y in zip(decisions["withdrawn"][1],decisions["stale"][1]))
    audit = {k:[len(sent),sum(stories.truth(o,x[:3],world)!=y for o,x,y in sent)]
             for k,(_,sent,_) in models.items()}
    cases = stories.panel(f"{VERSION}-{seed}")
    for c in cases:
        for x in c.signals:
            reserve(blocked,x+(1.,))
    outcome = {}
    for key in LANGUAGE:
        experts = views(base,models[key][0])
        predictions = [tuple(probability(experts[o],"switch",x+(1.,))
                             for o,x in zip(c.owners,c.signals,strict=True)) for c in cases]
        outcome[key] = stories.evaluate(cases,predictions,books,world)
    return dict(seed=seed,relation=relation,scores=results,audit=audit,stale_changes=stale_changes,
                exact_replay=True, selections={k:v[2] for k,v in models.items()}),outcome


def decision(worlds):
    require(set(worlds)==set(WORLDS),"missing worlds")
    comparisons, verified = {}, True
    for w,group in worlds.items():
        rows = group["rows"]
        require([row["seed"] for row in rows]==list(SEEDS), "wrong starts")
        for r in rows:
            require(r["exact_replay"] is True and type(r["stale_changes"]) is int
                    and 0<=r["stale_changes"]<=512, "replay failure")
            require(set(r["audit"])==set(r["selections"])==set(ARMS),"missing arms")
            rel = r["relation"]
            verified &= rel is not None
            if rel is not None:
                require(type(rel[0]) is int and rel[0] in range(3) and type(rel[1]) is bool,
                        "bad relation")
            for key,(n,wrong) in r["audit"].items():
                expected = 0 if rel is None or key in ("free","direct","repeat") else 84 if key=="joint" else 42
                require(expected==n and type(wrong) is int and 0<=wrong<=n, "invalid audit")
                verified &= wrong==0
            for phase in ("after","fresh"):
                table = r["scores"][phase]
                require(set(table)==set(ARMS)|({"stale","withdrawn"} if phase=="after" else set()),
                        "incomplete scores")
                for a,b,c in table.values():
                    require(all(type(v) is int and 0<=v<=512 for v in (a,b,c)) and
                            max(0,a+b-512)<=c<=min(a,b), "invalid scores")
                require(table["to_a"][1]==table["repeat"][1] and table["to_b"][0]==table["repeat"][0],
                        "wrong direction")
            after = r["scores"]["after"]
            require(after["stale"][:2]==[after["withdrawn"][0],after["joint"][1]],
                    "mixed withdrawal control")
            delta = abs(after["withdrawn"][1]-after["stale"][1])
            n = after["withdrawn"][1]+after["stale"][1]
            require(delta<=r["stale_changes"]<=min(n,1024-n)
                    and (r["stale_changes"]-delta)%2==0, "invalid withdrawal changes")
        require(set(group["stories"])==set(LANGUAGE),"missing story arm")
        check_panels(group["stories"])
        comparisons[w] = {}
        for key in ("repeat","free","direct","to_a","to_b"):
            def diff(phase):
                return [r["scores"][phase]["joint"][2]-r["scores"][phase][key][2] for r in rows]
            d = diff("after")
            comparisons[w][key] = dict(delta=sum(d),wins=sum(v>0 for v in d),ties=d.count(0),
                                       fresh_delta=sum(diff("fresh")))
    passes = {k:verified and all(x[k]["delta"]>0 and x[k]["wins"]>=9 and x[k]["fresh_delta"]>0
                                 for x in comparisons.values()) for k in ("repeat","free","direct")}
    both = all(t[k]["delta"]>0 for t in comparisons.values() for k in ("to_a","to_b"))
    return dict(comparisons=comparisons,verified=verified,passes=passes,both_directions=both,
                general_pass=both and all(passes.values()),autonomous_release=False,grade_one=False)


def aggregate(rows):
    from collections import Counter
    prior = json.loads((ROOT/"docs/evidence/pt11/partial11d.json").read_text(encoding="utf-8"))
    require(d5.aggregate(prior["worlds"])==prior, "bad D5 report")
    worlds = {}
    for w in WORLDS:
        counts = {k:{arm:Counter() for arm in stories.ARMS} for k in LANGUAGE}
        for row,group in rows[w]:
            for k,arms in group.items():
                for arm,values in arms.items():
                    counts[k][arm].update(values)
        worlds[w] = dict(rows=[r[0] for r in rows[w]],stories=counts)
    return dict(protocol=VERSION,parent=digest(prior),worlds=worlds,decision=decision(worlds))


def run(folder):
    parent()
    frozen = {}
    for seed in SEEDS:
        states,_,inv = freeze(folder,seed)
        for w in WORLDS:
            frozen[seed,w] = prepare(states["spaced96"],seed,w,inv)
    books = [lesson(i,roles)["taught"] for i,roles in enumerate(WORDS)]
    return aggregate({w:[assess(s,w,frozen[s,w],books) for s in SEEDS] for w in WORLDS})


if __name__=="__main__":
    with tempfile.TemporaryDirectory() as tmp:
        print(encode(run(Path(tmp))))
