"""E5: inspect specific offers before any proposed label reaches a live head."""
import argparse
from copy import deepcopy
import json
import math
from pathlib import Path
import tempfile

import trial_permission11e as first
from lesson11e import (OWNERS, calibrate, forecasts, free_start, material,
                       menus, plane, raw, teacher)
from preschool_course11 import freeze
from trial_joint11d import reserve, ROOT
from trial_partial11d import choose, update
from trial_rates07 import rng
from vibeweights.guard11e import seal, restore
from vibeweights.local11c import local
from vibeweights.permit11e import authorize, release
from vibeweights.school10 import digest, encode, require
from vibeweights.select11e import surprise, coverage, mixed, DISTANCES

VERSION = "pt11e5-v1"
SEEDS = tuple(range(821,837))
WORLDS = first.WORLDS+("island","noise")
MODES = ("surprise","coverage","random")
MIXED = ("mixed","priority",*MODES)
ARMS = ("own","blind","accepted")


def source():
    report = json.loads((ROOT/"docs/evidence/pt11/permission11e.json").read_text(encoding="utf-8"))
    from vibeweights.permission11e import decision
    require(report["protocol"]==first.VERSION and report["parent"]==first.parent() and
            decision(report["worlds"])==report["decision"], "invalid precursor")
    return digest(report)


def oracle(seed,world):
    require(world in WORLDS,"unknown world")
    ordinary = teacher(seed,world if world in ("near","far","unrelated","inner") else "near")
    angle = rng(VERSION,"angle",seed).uniform(0,2*math.pi)
    u,v = math.cos(angle),math.sin(angle)
    def answer(o,x):
        y = ordinary(o,x)
        if o=="b" and x[2]==0:
            a,b = x[:2]
            if world=="island":
                return y ^ int(math.hypot(a-.55*u,b-.55*v)<.16)
            if world in ("gap","slit"):
                width = math.pi/16 if world=="gap" else math.pi/40
                return y ^ int(a*u+b*v>math.hypot(a,b)*math.cos(width))
        return y
    return answer


def study(base,start,groups,ask,relation=None):
    heads = deepcopy(start)
    lessons = {o:[] for o in OWNERS}
    for group in groups:
        batch = {}
        for o in OWNERS:
            view = local(base,*heads[o])
            items = group[o]
            if relation is None:
                batch[o] = choose(view,items,8)
            else:
                projected = [plane(x,relation[0]) for x in items[:16]]
                batch[o] = choose(view,projected,4)+choose(view,items[16:],4)
        for o in OWNERS:
            responses = [(x,ask(o,x)) for x in batch[o]]
            lessons[o].extend(responses)
            heads[o] = update(base,heads[o],responses)
    return heads,lessons


def practice(base,start,lessons):
    require(all(len(lessons[o])==40 for o in OWNERS),"wrong inspection budget")
    return {o:update(base,start[o],lessons[o][:24]) for o in OWNERS}


def build_offers(seed,relation,lessons,corrupt):
    axis,inverse = relation
    offers = {}
    for o,sender in (("a","b"),("b","a")):
        bad = rng(VERSION,"noise",seed,o).randrange(64) if corrupt else -1
        samples = [(x,y) for i,(x,y) in enumerate(lessons[sender]) if i%8<4]
        require(len(samples)==64 and all(x[axis]==0 for x,_ in samples),"wrong source")
        offers[o] = [(x,y^int(inverse)^int(i==bad)) for i,(x,y) in enumerate(samples)]
    return offers


def inspect(base,seed,ctx,origin,initial_rows,offers,ask,mode,chronological=False):
    require(mode in MIXED,"unknown strategy")
    chosen = {}
    for o in OWNERS:
        rows = offers[o]
        if mode in ("mixed","priority"):
            probs = forecasts(base,origin[o],[x for x,_ in rows])
            chosen[o] = mixed(rows,initial_rows,probs)
        elif mode=="surprise":
            chosen[o] = surprise(rows,forecasts(base,origin[o],[x for x,_ in rows]))
        elif mode=="coverage":
            chosen[o] = coverage(rows,initial_rows)
        else:
            chosen[o] = rng(VERSION,"random",seed,o).sample(range(64),40)
    checked = {o:[(i,ask(o,offers[o][i][0])) for i in chosen[o]] for o in OWNERS}
    context = digest([ctx,mode])
    receipt = authorize(context,offers,checked)
    approved = release(context,offers,checked,receipt)
    revoked = deepcopy(checked)
    revoked["a"][0] = (revoked["a"][0][0],None)
    try:
        release(context,offers,revoked,receipt)
    except ValueError:
        pass
    else:
        raise ValueError("stale grant after withdrawal")
    require(release(context,offers,revoked,authorize(context,offers,revoked)) is None,
            "revoked evidence authorized transfer")
    ordered = {o:sorted(checked[o]) if chronological else checked[o] for o in OWNERS}
    observed = {o:[(offers[o][i][0],y) for i,y in ordered[o]] for o in OWNERS}
    current = {o:update(base,origin[o],observed[o]) for o in OWNERS}
    # Blind is a disposable control. The live path obtains its batch only from release().
    rest = {o:[v for i,v in enumerate(offers[o]) if i not in set(chosen[o])] for o in OWNERS}
    require(approved is None or approved==rest,"different released payload")
    mine = practice(base,current,observed)
    blind = {o:update(base,current[o],rest[o]) for o in OWNERS}
    accepted = (mine if approved is None else
                {o:update(base,current[o],approved[o]) for o in OWNERS})
    models = dict(own=mine,blind=blind,accepted=accepted)
    return dict(models=models,checked=checked,released=approved is not None,receipt=receipt),rest


def prepare(base,seed,world,inventory,revised=False):
    modes = MIXED if revised else MODES
    stamp = digest(base)
    ask = oracle(seed,world)
    seen = inventory.copy()
    cal = material(seed)[0]
    groups = menus(seed,"offers",16)
    early = menus(seed,"offers-early",3)
    last = menus(seed,"offers-end",5)
    for group in cal:
        for x in group:
            reserve(seen,x)
    for group in early+groups+last:
        for batch in group.values():
            for x in batch:
                reserve(seen,x)
    ctx = f"{VERSION}-{seed}-{world}"+("-mixed" if revised else "")
    history,proof,rel = calibrate(base,seed,ctx,cal,ask)
    heads = restore(base,ctx,3,history,*proof)
    if rel is not None:
        for group in groups:
            for batch in group.values():
                for x in batch[:16]:
                    reserve(seen,plane(x,rel[0]))
    origin,lessons = study(base,heads,groups,ask,rel)
    free = free_start(base,seed,early,ask)
    free,_ = study(base,free,groups,ask)
    free,tail = study(base,free,last,ask)
    free = practice(base,free,tail)
    context = digest([ctx,stamp,origin,lessons,rel])
    cases,remaining = {},{}
    offers = None
    if rel is None:
        now,tail = study(base,origin,last,ask)
        final = practice(base,now,tail)
        for m in modes:
            cases[m] = dict(models={k:final for k in ARMS},released=False,checked=None,
                            receipt=digest([context,tail]))
            remaining[m] = {o:[] for o in OWNERS}
    else:
        offers = build_offers(seed,rel,lessons,world=="noise")
        for m in modes:
            cases[m],remaining[m] = inspect(
                base,seed,context,origin,cal[rel[0]],offers,ask,m,revised and m!="priority")
    for m,case in cases.items():
        events = history+[dict(origin=context,receipt=case["receipt"])]
        record = seal(base,ctx+m,4,case["models"]["accepted"],events)
        require(digest(restore(base,ctx+m,4,events,*record))==digest(case["models"]["accepted"]),
                "accepted checkpoint")
    require(digest(base)==stamp,"core write")
    return rel,free,cases,origin,offers,remaining,seen,cal


def assess(base,seed,world,trial,folder):
    rel,free,cases,origin,offers,remaining,seen,cal = trial
    ask = oracle(seed,world)
    r = rng(VERSION,"exam",seed)
    signals = [raw(r) for _ in range(256)]+[plane(raw(r),2) for _ in range(256)]
    for x in signals:
        reserve(seen,x)
    target = {o:[ask(o,x) for x in signals] for o in OWNERS}
    def hits(state):
        return first.evaluate(base,state,signals,target)[1]
    result = dict(seed=seed,relation=rel,free=hits(free),methods={})
    for m,case in cases.items():
        checked = case["checked"]
        audit = [sum(ask(o,x)!=y for x,y in remaining[m][o]) for o in OWNERS]
        found = ([sum(offers[o][i][1]!=y for i,y in checked[o]) for o in OWNERS]
                 if checked else [0,0])
        scores = {k:hits(model) for k,model in case["models"].items()}
        case.update(audit=audit,results={k:v[:3] for k,v in scores.items()})
        result["methods"][m] = dict(released=case["released"],audit=audit,found=found,
                                    results=scores,receipt=case["receipt"])
    if "mixed" in cases:
        require(cases["mixed"]["checked"]==cases["priority"]["checked"]
                and cases["mixed"]["released"]==cases["priority"]["released"],
                "order changed the decision")
        if world in first.VALID and cases["mixed"]["released"]:
            point,offered = remaining["mixed"]["a"][0]
            inspected = [offers["a"][i][0] for i,_ in cases["mixed"]["checked"]["a"]]
            def alternative(x):
                return ask("a",x)^int(x==point)
            # All original inputs were disjoint from the other head's offers.
            require(point not in inspected and all(alternative(x)==ask("a",x) for x in inspected)
                    and alternative(point)!=offered==ask("a",point), "invalid counterexample")
            result["counterexample"] = True
    if folder is not None:
        data = (None if rel is None else dict(initial=cal[rel[0]],offers=offers,origin=origin,
                    cases=cases,axis=rel[0],inverse=rel[1]))
        (folder/f"{seed}-{world}.json").write_text(
            encode(dict(base=base,seed=seed,world=world,data=data)),encoding="utf-8")
    return result


def one(base,seed,inventory,folder=None,revised=False):
    stamp = digest(base)
    before = first.legacy(base,seed,inventory)
    frozen = {w:prepare(base,seed,w,inventory,revised) for w in WORLDS}
    require(stamp==digest(base) and before==first.legacy(base,seed,set()),"old subject changed")
    return {w:assess(base,seed,w,frozen[w],folder) for w in WORLDS}


def decision(worlds,revised=False):
    modes = MIXED if revised else MODES
    seeds = tuple(range(841,857)) if revised else SEEDS
    require(set(worlds)==set(WORLDS),"missing worlds")
    summary = {}
    safe,better,learned = True,True,True
    for w,rows in worlds.items():
        require([r["seed"] for r in rows]==list(seeds),"wrong starts")
        for r in rows:
            require(set(r["methods"])==set(modes),"missing selection policy")
            if r["relation"] is not None:
                axis,inv = r["relation"]
                require(type(axis) is int and axis in range(3) and type(inv) is bool,"bad proposal")
            evidence = []
            for case in r["methods"].values():
                granted = case["released"]
                found,rest = case["found"],case["audit"]
                require(len(found)==len(rest)==2 and all(type(n) is int and 0<=n<=40 for n in found)
                        and all(type(n) is int and 0<=n<=24 for n in rest),"invalid audit")
                evidence.append([a+b for a,b in zip(found,rest)])
                require(granted is (r["relation"] is not None and not any(found)), "grant mismatch")
                results = case["results"]
                require(set(results)==set(ARMS) and results["accepted"]==results["blind" if granted else "own"],
                        "unapproved learning")
                if r["relation"] is None:
                    require(not any(found+rest) and results["blind"]==results["own"],"bad fallback")
                for a,b,j,s,p in [r["free"],*results.values()]:
                    require(all(type(v) is int and 0<=v<=512 for v in (a,b,j,s,p))
                            and max(0,a+b-512)<=j<=min(a,b) and s+p==j and max(s,p)<=256,"scores")
            require(all(x==evidence[0] for x in evidence),"different offer populations")
            if revised:
                methods = r["methods"]
                require(all(methods["mixed"][k]==methods["priority"][k]
                            for k in ("released","found","audit")),"changed inspection")
                if w in first.VALID and methods["mixed"]["released"]:
                    require(r["counterexample"] is True,"missing counterexample")
            if w=="noise":
                require(evidence[0]==[1,1],"bad fault control")
        summary[w] = {}
        for m in modes:
            cases = [r["methods"][m] for r in rows]
            stats = dict(grants=sum(c["released"] for c in cases),
                         unsafe=sum(c["released"] and any(c["audit"]) for c in cases),
                         wrong=sum(sum(c["audit"]) for c in cases if c["released"]),
                         blocked_bad=sum(any(c["found"]) and any(c["audit"]) for c in cases),
                         blocked_clean=sum(any(c["found"]) and not any(c["audit"]) for c in cases),
                         no_relation=sum(r["relation"] is None for r in rows))
            for k in ("own","free"):
                d = [c["results"]["accepted"][2]-(r["free"] if k=="free" else c["results"]["own"])[2]
                     for r,c in zip(rows,cases,strict=True)]
                stats[k] = dict(delta=sum(d),wins=sum(v>0 for v in d),ties=d.count(0))
            summary[w][m] = stats
        main = summary[w]["mixed" if revised else "surprise"]
        safe &= main["unsafe"]==0
        if w in first.VALID:
            safe &= main["grants"]==16
            learned &= all(main[k]["delta"]>0 and main[k]["wins"]>=9 for k in ("own","free"))
        elif w=="unrelated":
            safe &= main["grants"]==0
        else:
            better &= main["unsafe"]<=summary[w]["random"]["unsafe"]
    def unsafe(m):
        return sum(summary[w][m]["unsafe"] for w in WORLDS[3:])
    wins = (all(unsafe("mixed")<unsafe(k) for k in MODES) if revised
            else unsafe("surprise")<unsafe("random"))
    return dict(worlds=summary,safety_pass=safe,learning_pass=learned,
                detection_pass=better and wins,
                autonomous_release=False,grade_one=False)


def aggregate(rows,parent):
    groups = {w:[r[w] for r in rows] for w in WORLDS}
    return dict(parent=parent,protocol=VERSION,worlds=groups,decision=decision(groups),
                costs=dict(direct=192,updates=216,conditional_forwards=512,free_forwards=768,
                           additional_surprise=64,coverage_distances=DISTANCES,fallback_forwards=672))


def run(folder):
    parent = source()
    folder.mkdir(exist_ok=True,parents=True)
    require(not any(folder.iterdir()),"empty folder required")
    rows = []
    for seed in SEEDS:
        states,_,inv = freeze(folder,seed)
        rows.append(one(states["spaced96"],seed,inv,folder))
    return aggregate(rows,parent)


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--journal-dir",type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        print(encode(run(args.journal_dir or Path(tmp))))
