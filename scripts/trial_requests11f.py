"""F6: controlled access to complementary, missing, or changing observations."""
import argparse
import json
from pathlib import Path
import tempfile

import trial_feedback11f as f5
from lesson11d import initial
from lesson11e import forecasts, teacher
from lesson11f import ROLES, PAIRS, WORLDS, exchange, material
from preschool_course11 import freeze
from trial_joint11d import ROOT, reserve
from trial_partial11d import update
from trial_permission11e import evaluate, legacy
from trial_questions11f import panel
from vibeweights import guard11e, peer11f, questions11f, request11f
from vibeweights.school10 import digest, encode, require

VERSION = "pt11f6-v1"
SEEDS = tuple(range(941,957))
SETTINGS = ("full","shared","split","switch")
MODES = ("solo","request","random","wrong","free","synth")


def parent():
    prior = json.loads((ROOT/"docs/evidence/pt11/feedback11f.json").read_text(encoding="utf-8"))
    require(prior["protocol"]==f5.VERSION and prior["parent"]==f5.parent() and
            prior["decision"]==f5.decision(prior["worlds"]), "bad F5 history")
    return digest(prior)


def classroom(seed,setting):
    """Only this simulator knows which observation is attenuated."""
    require(setting in SETTINGS,"unknown setup")
    groups = material(seed,VERSION)
    if setting!="full":
        for n,group in enumerate(groups):
            for o in ROLES:
                axis = 2 if setting=="shared" or (o=="a")!=(setting=="switch" and n>=12) else 1
                group[o] = [x[:axis]+(.1*x[axis],)+x[axis+1:] for x in group[o]]
    return groups


def channel(mode,group,ctx,n):
    axes = {o:request11f.need(group[o]) if mode!="solo" else None for o in ROLES}
    if mode=="solo":
        return axes,{o:[] for o in ROLES},{o:[] for o in ROLES}
    if mode=="synth":
        return (axes,{o:list(range(8)) for o in ROLES},
                {o:request11f.invent(group[o],axes[o]) for o in ROLES})
    outgoing = {}
    for o,peer in PAIRS:
        axis = axes[peer]
        if mode=="random":
            axis = None
        if mode=="wrong" and axis is not None:
            axis = (axis+1)%3
        outgoing[o] = request11f.suggest(group[o],axis)
    received,_ = exchange(digest([ctx,axes]),n,group,outgoing)
    return axes,outgoing,received


def lesson(base,heads,mode,group,ctx,n,ask,remove=None):
    axes,offers,received = channel(mode,group,ctx,n)
    batch,event = {},{}
    for o in ROLES:
        pool,extra = group[o],received[o]
        p,q = forecasts(base,heads[o],pool),forecasts(base,heads[o],extra)
        if mode in ("solo","free"):
            ids = questions11f.accept(pool,p,extra,q)
        else:
            ids = request11f.take(axes[o],pool,p,extra,q)
        batch[o] = [(pool+extra)[i] for i in ids]
        event[o] = dict(offer=offers[o],request=axes[o],chosen=ids)
    for o in ROLES:
        labels = [None if (n,o,x)==remove else ask(o,x) for x in batch[o]]
        require(all(y is None or type(y) is int and y in (0,1) for y in labels),"bad own answer")
        event[o]["labels"] = labels
    result = {o:update(base,heads[o],[(x,y) for x,y in zip(batch[o],event[o]["labels"],strict=True)
                                      if y is not None]) for o in ROLES}
    return result,event


def train(base,seed,groups,mode,ctx,ask,resume=None,remove=None,*,step=lesson,methods=MODES):
    require(mode in methods and len(groups)==24,"unknown method")
    origin = digest([ctx,mode])
    if resume is None:
        heads,events = initial(base,seed),[]
        stages = {}
    else:
        events,proof = resume
        events = events.copy()
        heads = guard11e.restore(base,origin,12,events,*proof)
        stages = {12:heads}
    stamp = digest([origin,events])
    saved = resume
    for n in range(len(events)+1,25):
        heads,event = step(base,heads,mode,groups[n-1],stamp,n,ask,remove)
        events.append(event)
        stamp = digest([stamp,event])
        if n==12:
            proof = guard11e.seal(base,origin,n,heads,events)
            saved = events.copy(),proof
            heads = guard11e.restore(base,origin,n,events,*proof)
            stamp = digest([origin,events])
        if n in (8,12,24):
            stages[n] = heads
    missing = sum(y is None for e in events for o in ROLES for y in e[o]["labels"])
    require(missing==int(remove is not None),"withdrawal count")
    proof = guard11e.seal(base,origin,24,heads,events)
    final = guard11e.restore(base,origin,24,events,*proof)
    return dict(events=events,heads=final,proof=proof,origin=origin,saved=saved,stages=stages)


def revise(base,seed,groups,ctx,ask,clean):
    events = clean["events"]
    hit = next(((k,i) for k in range(12,24) for i in events[k]["a"]["chosen"] if i>=32),None)
    if hit is None:
        return None
    k,i = hit
    key = k+1,"a",groups[k]["b"][events[k]["b"]["offer"][i-32]]
    args = base,seed,groups,"request",ctx,ask
    revised = train(*args,resume=clean["saved"],remove=key)
    fresh = train(*args,remove=key)
    require(revised["proof"]==fresh["proof"] and revised["events"]==fresh["events"]
            and revised["heads"]==fresh["heads"],"incorrect replay")
    changed = [sum(e[o]["chosen"]!=r[o]["chosen"] for e,r in zip(events,revised["events"],strict=True))
               for o in ROLES]
    require(not changed[1] and clean["heads"]["b"]==revised["heads"]["b"] and
            all(e[o]["offer"]==r[o]["offer"] for o in ROLES for e,r in zip(events,revised["events"])),
            "changed independent channel")
    try:
        guard11e.restore(base,clean["origin"],24,revised["events"],*clean["proof"])
    except ValueError:
        pass
    else:
        raise ValueError("foreign revision accepted")
    return revised["heads"],dict(round=k+1,changed=changed,exact=True)


def prepare(base,seed,world,setting,groups):
    ctx = digest([VERSION,seed,world,setting,base,groups])
    ask = teacher(seed,world)
    runs = {m:train(base,seed,groups,m,ctx,ask) for m in MODES}
    repair = None
    if setting in ("split","switch"):
        repair = revise(base,seed,groups,ctx,ask,runs["request"])
    return runs,repair


def assess(base,seed,world,setting,frozen,inventory,folder):
    runs,repair = frozen
    points = panel(seed,512,"exam",inventory.copy(),VERSION)
    ask = teacher(seed,world)
    target = {o:[ask(o,x) for x in points] for o in ROLES}
    def grade(heads):
        hits,scores = evaluate(base,heads,points,target)
        return hits,scores[:3]
    records,results = {},{}
    for m,run in runs.items():
        events = run["events"]
        scores = [grade(run["stages"][k])[1] for k in (8,12,24)]
        records[m] = dict(events=events,heads=run["heads"],results=scores[-1])
        used = [sum(i>=32 for e in events for i in e[o]["chosen"]) for o in ROLES]
        results[m] = dict(early=scores[0],mid=scores[1],after=scores[2],used=used)
    main = runs["request"]
    revoked = None
    if repair is not None:
        clean,revoked = repair
        before,after = grade(main["heads"])[0],grade(clean)[0]
        revoked["decisions"] = [sum(a!=b for a,b in zip(u,v)) for u,v in zip(before,after)]
    if folder is not None:
        payload = dict(seed=seed,world=world,setting=setting,base=base,runs=records)
        (folder/f"{seed}-{world}-{setting}.json").write_text(encode(payload),encoding="utf-8")
    return dict(seed=seed,results=results,withdrawal=revoked,record=digest(records),
                requests=[[sum(e[o]["request"]==i for e in main["events"]) for i in (0,1,2,None)]
                          for o in ROLES],identical=main["heads"]==runs["solo"]["heads"])


def one(base,seed,inventory,folder=None):
    stamp = digest(base)
    before = legacy(base,seed,inventory)
    result = {}
    for setting in SETTINGS:
        groups = classroom(seed,setting)
        seen = inventory.copy()
        for group in groups:
            for pool in group.values():
                for x in pool:
                    reserve(seen,x)
                axis = request11f.need(pool)
                if axis is not None:
                    for x in request11f.invent(pool,axis):
                        reserve(seen,x)
        frozen = {w:prepare(base,seed,w,setting,groups) for w in WORLDS}
        result[setting] = {w:assess(base,seed,w,setting,frozen[w],seen,folder) for w in WORLDS}
    require(stamp==digest(base) and before==legacy(base,seed,set()),"old skills changed")
    return result


def decision(groups):
    require(set(groups)==set(SETTINGS),"missing observation regimes")
    comparisons = {}
    solo,targeted,synthetic,neutral = True,True,True,True
    for setting,worlds in groups.items():
        require(set(worlds)==set(WORLDS),"missing worlds")
        comparisons[setting] = {}
        exposed = setting in ("split","switch")
        for w,rows in worlds.items():
            require([r["seed"] for r in rows]==list(SEEDS),"wrong starts")
            for r in rows:
                methods = r["results"]
                require(set(methods)==set(MODES) and type(r["identical"]) is bool,"bad methods")
                for m,arm in methods.items():
                    for phase in ("early","mid","after"):
                        peer11f.check_scores(arm[phase])
                    limit = 192 if m=="free" else 0 if m=="solo" else 72
                    require(len(arm["used"])==2 and all(type(n) is int and 0<=n<=limit
                            for n in arm["used"]),"invalid question count")
                require(len(r["requests"])==2,"missing requestor")
                for j,counts in enumerate(r["requests"]):
                    require(len(counts)==4 and all(type(n) is int and n>=0 for n in counts)
                            and sum(counts)==24 and methods["request"]["used"][j]<=3*(24-counts[3]),
                            "inconsistent requests")
                if r["identical"]:
                    require(methods["request"]["after"]==methods["solo"]["after"],"state mismatch")
                repair = r["withdrawal"]
                if not exposed:
                    neutral &= r["identical"] and methods["request"]==methods["solo"]
                    require(repair is None,"unexpected repair")
                elif repair is not None:
                    n = repair["round"]
                    require(repair["exact"] is True and type(n) is int and 13<=n<=24
                            and repair["changed"][1]==repair["decisions"][1]==0
                            and 0<=repair["changed"][0]<=24-n and 0<=repair["decisions"][0]<=512,
                            "withdrawal mismatch")
            pairs = {m:peer11f.compare(rows,"request",m) for m in MODES if m!="request"}
            comparisons[setting][w] = pairs
            if exposed:
                solo &= pairs["solo"]["passed"]
                targeted &= pairs["random"]["passed"] and pairs["wrong"]["passed"]
                synthetic &= pairs["synth"]["passed"]
    return dict(comparisons=comparisons,solo_pass=solo,targeted_pass=targeted,
                synthetic_pass=synthetic,neutral_pass=neutral,autonomous_release=False,grade_one=False)


def aggregate(rows,source):
    groups = {s:{w:[r[s][w] for r in rows] for w in WORLDS} for s in SETTINGS}
    return dict(protocol=VERSION,parent=source,groups=groups,decision=decision(groups),
                costs=dict(answers=192,updates=192,solo=768,other=960))


def run(folder):
    source = parent()
    folder.mkdir(exist_ok=True,parents=True)
    require(not any(folder.iterdir()),"empty folder required")
    rows = []
    for seed in SEEDS:
        states,_,inv = freeze(folder,seed)
        rows.append(one(states["spaced96"],seed,inv,folder))
    return aggregate(rows,source)


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--journal-dir",type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        print(encode(run(args.journal_dir or Path(tmp))))
