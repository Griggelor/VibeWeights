"""F7. Let the recipient construct a question from one requested component."""
import argparse
from collections import Counter
import json
import math
from pathlib import Path
import tempfile

import trial_requests11f as f6
from lesson11e import forecasts, teacher
from lesson11f import ROLES, PAIRS, WORLDS, exchange, material
from preschool_course11 import freeze
from trial_joint11d import ROOT, reserve
from trial_partial11d import update
from trial_permission11e import evaluate, legacy
from trial_questions11f import panel
from trial_rates07 import rng
from vibeweights import peer11f, questions11f
from vibeweights.direction11f import construct, missing, project
from vibeweights.school10 import digest, encode, require

VERSION = "pt11f7-v1"
SEEDS = tuple(range(961,977))
SETTINGS = ("full","shared","split")
MODES = ("solo","raw","borrow","random","synth","adaptive")
SOURCES = ("none","raw","borrow","synth")


def parent():
    prior = json.loads((ROOT/"docs/evidence/pt11/requests11f.json").read_text(encoding="utf-8"))
    require(prior["protocol"]==f6.VERSION and prior["parent"]==f6.parent() and
            prior["decision"]==f6.decision(prior["groups"]),"bad F6 evidence")
    return digest(prior)


def classroom(seed,setting):
    require(setting in SETTINGS,"unknown setup")
    groups = material(seed,VERSION)
    if setting=="full":
        return groups
    theta = rng(VERSION,"angle",seed).uniform(math.pi/6,math.pi/3)
    c,s = math.cos(theta),math.sin(theta)
    def reduce(x,axis):
        amount = .9*math.fsum(a*b for a,b in zip(x[:3],axis,strict=True))
        point = tuple(a-amount*b for a,b in zip(x[:3],axis,strict=True))
        scale = max(1.,*map(abs,point))
        return tuple(v/scale for v in point)+(1.,)
    for group in groups:
        for o in ROLES:
            axis = (0.,c,s) if o=="a" or setting=="shared" else (0.,-s,c)
            group[o] = [reduce(x,axis) for x in group[o]]
    return groups


def channel(mode,group,context,n):
    axes = {o:missing(group[o]) if mode!="solo" else None for o in ROLES}
    if mode=="solo":
        return axes,{o:[] for o in ROLES},{o:[] for o in ROLES}
    outgoing = {}
    for o,peer in PAIRS:
        axis = axes[peer]
        ids = list(range(32))
        if mode!="random" and axis is not None:
            ids.sort(key=lambda i:-round(abs(project(group[o][i],axis)),12))
        outgoing[o] = sorted(ids[:8])
    incoming,_ = exchange(digest([context,axes]),n,group,outgoing)
    return axes,outgoing,incoming


def compose(mode,axis,own,extra):
    if axis is None:
        return "none",extra
    if mode=="raw":
        return "raw",extra
    if mode!="synth":
        mixed = [construct(x,axis,project(y,axis)) for x,y in zip(own[:8],extra,strict=True)]
        if mode!="adaptive" or sum(abs(project(x,axis))>=.6 for x in mixed)>=3:
            return "borrow",mixed
    return "synth",[construct(x,axis,1. if i%2 else -1.) for i,x in enumerate(own[:8])]


def lesson(base,heads,mode,group,ctx,n,ask,remove,blocked):
    require(remove is None,"use the F6 withdrawal protocol for direct questions")
    axes,offers,incoming = channel(mode,group,ctx,n)
    batch,event = {},{}
    for o in ROLES:
        pool,axis = group[o],axes[o]
        source,extra = compose(mode,axis,pool,incoming[o])
        if source in ("synth","borrow"):
            for x in extra:
                reserve(blocked,x)
        p,q = forecasts(base,heads[o],pool),forecasts(base,heads[o],extra)
        picked = [] if axis is None else [
            i for i in questions11f._rank(q) if abs(project(extra[i],axis))>=.6][:3]
        chosen = sorted(questions11f._rank(p)[:8-len(picked)]+[32+i for i in picked])
        batch[o] = [(pool+extra)[i] for i in chosen]
        event[o] = dict(offer=offers[o],request=axis,chosen=chosen,source=source)
    for o in ROLES:
        labels = [ask(o,x) for x in batch[o]]
        require(len(labels)==8 and all(type(y) is int and y in (0,1) for y in labels),"bad own answer")
        event[o]["labels"] = labels
    return {o:update(base,heads[o],zip(batch[o],event[o]["labels"],strict=True))
            for o in ROLES},event


def prepare(base,seed,world,setting,groups,seen):
    ctx = digest([VERSION,seed,world,setting,base,groups])
    ask = teacher(seed,world)
    runs,all_inputs = {},seen.copy()
    for mode in MODES:
        blocked = seen.copy()
        def step(*args):
            return lesson(*args,blocked=blocked)
        runs[mode] = f6.train(base,seed,groups,mode,ctx,ask,step=step,methods=MODES)
        all_inputs.update(blocked)
    return runs,all_inputs


def assess(base,seed,world,setting,frozen,folder):
    runs,blocked = frozen
    points = panel(seed,512,"exam",blocked,VERSION)
    ask = teacher(seed,world)
    target = {o:[ask(o,x) for x in points] for o in ROLES}
    def grade(heads):
        return evaluate(base,heads,points,target)[1][:3]
    results,records = {},{}
    for m,run in runs.items():
        events = run["events"]
        scores = [grade(run["stages"][k]) for k in (8,12,24)]
        records[m] = dict(events=events,heads=run["heads"],results=scores[-1])
        used = [sum(i>=32 for e in events for i in e[o]["chosen"]) for o in ROLES]
        sources = Counter(e[o]["source"] for e in events for o in ROLES)
        count = [sources[k] for k in SOURCES]
        results[m] = dict(early=scores[0],mid=scores[1],after=scores[2],used=used,sources=count)
    if folder is not None:
        payload = dict(seed=seed,world=world,setting=setting,base=base,runs=records)
        (folder/f"{seed}-{world}-{setting}.json").write_text(encode(payload),encoding="utf-8")
    return dict(seed=seed,results=results,record=digest(records),
                identical=runs["adaptive"]["heads"]==runs["solo"]["heads"])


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
        frozen = {w:prepare(base,seed,w,setting,groups,seen) for w in WORLDS}
        result[setting] = {w:assess(base,seed,w,setting,frozen[w],folder) for w in WORLDS}
    require(stamp==digest(base) and before==legacy(base,seed,set()),"old skills changed")
    return result


def decision(groups):
    require(set(groups)==set(SETTINGS),"missing regime")
    comparisons = {}
    useful,independent,creative,neutral = True,True,True,True
    for setting,worlds in groups.items():
        require(set(worlds)==set(WORLDS),"missing worlds")
        comparisons[setting] = {}
        for world,rows in worlds.items():
            require([r["seed"] for r in rows]==list(SEEDS),"wrong starts")
            for r in rows:
                methods = r["results"]
                require(set(methods)==set(MODES) and type(r["identical"]) is bool,"bad methods")
                for m,arm in methods.items():
                    for phase in ("early","mid","after"):
                        peer11f.check_scores(arm[phase])
                    counts = arm["sources"]
                    require(len(counts)==4 and sum(counts)==48 and
                            all(type(x) is int and x>=0 for x in counts),"wrong sources")
                    allowed = dict(raw=["raw"],borrow=["borrow"],random=["borrow"],
                                   synth=["synth"],adaptive=["borrow","synth"],solo=[])[m]
                    require(all(s=="none" or n==0 or s in allowed for s,n in zip(SOURCES,counts)),
                            "undeclared source")
                    require(len(arm["used"])==2 and all(type(v) is int and 0<=v<=72 for v in arm["used"])
                            and sum(arm["used"])<=3*(48-counts[0]),"excess questions")
                if r["identical"]:
                    require(methods["adaptive"]["after"]==methods["solo"]["after"],"state mismatch")
                if setting=="full":
                    neutral &= r["identical"] and methods["adaptive"]==methods["solo"]
            pairs = {k:{m:peer11f.compare(rows,k,m) for m in MODES if k!=m}
                     for k in ("adaptive","borrow")}
            comparisons[setting][world] = pairs
            if setting!="full":
                useful &= pairs["adaptive"]["solo"]["passed"]
            if setting=="split":
                independent &= all(pairs["borrow"][m]["passed"] for m in ("solo","raw","random"))
                creative &= pairs["borrow"]["synth"]["passed"]
    return dict(comparisons=comparisons,adaptive_pass=useful,borrow_pass=independent,
                versus_synth_pass=creative,neutral_pass=neutral,autonomous_release=False,grade_one=False)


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
