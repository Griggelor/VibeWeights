"""Reproducible, supervised PT11E experiment with held-out paired exams."""
import argparse
from collections import Counter
import json
from pathlib import Path
import tempfile

import roles11e
import trial_revision11d as d6
from lesson11e import (VERSION, SEEDS, WORLDS, OWNERS, calibrate, challenge, checkpoint,
                       free_start, material, menus, plane, raw, teacher, train)
from preschool_course11 import freeze
from trial_joint11d import ROOT, WORDS, lesson, reserve
from trial_rates07 import SUBJECTS, examples, rng
from trial_school10 import probability
from vibeweights.guard11e import probe, restore
from vibeweights.local11c import local
from vibeweights.school10 import digest, encode, require

VALID = ("near","far")
MAIN = ("own","peer","utility")
ARMS = MAIN+("blind","random","free")
EXTRA = ("fixed","removed")


def parent():
    folder = ROOT/"docs/evidence/pt11"
    prior = json.loads((folder/"revision11d.json").read_text(encoding="utf-8"))
    before = json.loads((folder/"partial11d.json").read_text(encoding="utf-8"))
    require(prior["protocol"]==d6.VERSION and prior["decision"]==d6.decision(prior["worlds"])
            and prior["parent"]==digest(before) and before==d6.d5.aggregate(before["worlds"]),
            "invalid preschool history")
    return digest(prior)


def withdrawal(base,seed,ctx,cal,options,groups,ask,saved,active,record):
    # Three nested changes. No revoked answer enters the new transcript.
    start,history,rel,_ = challenge(base,ctx,saved,options,ask,remove=True)
    require(rel is None and history[-1]["answers"][0][0] is None,"withdrawal failed")
    fixed = train(base,start,groups,None,ask,active["history"])
    removed = train(base,start,groups,None,ask)
    restored = challenge(base,ctx,saved,options,ask)
    confirmed = train(base,restored[0],groups,restored[2],ask)
    new_saved = calibrate(base,seed,ctx,cal,ask)
    fresh = challenge(base,ctx,new_saved,options,ask,remove=True)
    direct = train(base,fresh[0],groups,fresh[2],ask)
    require(active==confirmed and record==checkpoint(base,ctx,restored[1],confirmed)
            and removed==direct and fixed["history"]==active["history"]
            and not removed["sent"] and not fixed["sent"], "replay failure")
    clean,proof = checkpoint(base,ctx,history,removed)
    require((clean,proof)==checkpoint(base,ctx,fresh[1],direct), "different origin")
    try:
        restore(base,ctx,24,clean,*record[1])
    except ValueError:
        pass
    else:
        raise ValueError("stale authorization")
    return dict(fixed=fixed["heads"]["own"],removed=removed["heads"]["own"])


def prepare(base,seed,world,inventory):
    stamp = digest(base)
    ctx = f"{VERSION}-{seed}-{world}"
    ask = teacher(seed,world)
    cal,options,groups = material(seed)
    early = menus(seed,"early",4)
    seen = inventory.copy()
    for group in cal+options:
        for x in group:
            reserve(seen,x)
    saved = calibrate(base,seed,ctx,cal,ask)
    proposal = saved[2]
    axis = 2 if proposal is None else proposal[0]
    for group in early+groups:
        for items in group.values():
            for x in items:
                reserve(seen,x)
    for group in groups:
        for items in group.values():
            for x in items[:8]:
                reserve(seen,plane(x,axis))
    start,history,rel,picks = challenge(base,ctx,saved,options,ask)
    other,_,alt,_ = challenge(base,ctx,saved,options,ask,random=True)
    active = train(base,start,groups,rel,ask)
    record = checkpoint(base,ctx,history,active)
    checks = probe(base,ctx,24,record[0],*record[1])
    require(len(checks)==10 and all(checks.values()),"unsafe checkpoint")
    blind = active if rel==proposal else train(base,start,groups,proposal,ask)
    random = train(base,other,groups,alt,ask)
    free = train(base,free_start(base,seed,early,ask),groups,None,ask)
    heads = dict(active["heads"],blind=blind["heads"]["peer"],
                 random=random["heads"]["peer"],free=free["heads"]["own"])
    if world in VALID:
        heads.update(withdrawal(base,seed,ctx,cal,options,groups,ask,saved,active,record))
    require(digest(base)==stamp,"shared core changed")
    journal = dict(calibration=cal,candidates=options,menus=groups,axis=axis,picks=picks,
                   proposed=proposal,confirmed=rel,history=active["history"],
                   scores=active["scores"],heads=active["heads"])
    return dict(heads=heads,seen=seen,journal=journal,receipt=record[1][1],
                allowed=dict(peer=rel,blind=proposal,random=alt),use=active["use"],
                sent=dict(peer=active["sent"],blind=blind["sent"],random=random["sent"]))


def inputs(seed):
    r = rng(VERSION,"exam",seed)
    return [raw(r) for _ in range(256)]+[plane(raw(r),2) for _ in range(256)]


def evaluate(base,heads,signals,target):
    views = {o:local(base,*heads[o]) for o in OWNERS}
    hits = [[(probability(views[o],"switch",x)>=.5)==y
             for x,y in zip(signals,target[o],strict=True)] for o in OWNERS]
    joint = [a and b for a,b in zip(*hits,strict=True)]
    return hits,[sum(hits[0]),sum(hits[1]),sum(joint),sum(joint[:256]),sum(joint[256:])]


def legacy(base,seed,blocked):
    # Query the original four subjects, never a private switch view.
    flags = []
    for subject in SUBJECTS:
        for x,y in examples(subject,VERSION+"-old",256,seed):
            reserve(blocked,tuple(x))
            flags.append((probability(base,subject,x)>=.5)==y)
    return flags


def assess(base,seed,world,trial,books,folder):
    stamp = digest(base)
    blocked = trial["seen"].copy()
    signals = inputs(seed)
    for x in signals:
        reserve(blocked,x)
    ask = teacher(seed,world)
    target = {o:[ask(o,x) for x in signals] for o in OWNERS}
    hits,results = {},{}
    for arm,pair in trial["heads"].items():
        hits[arm],results[arm] = evaluate(base,pair,signals,target)
    audit = {arm:[len(sent),sum(ask(o,x)!=y for o,x,y in sent)]
             for arm,sent in trial["sent"].items()}
    kept = [v for v in trial["sent"]["peer"] if trial["use"][v[0]]]
    audit["utility"] = [len(kept),sum(ask(o,x)!=y for o,x,y in kept)]
    for i,o in enumerate(OWNERS):
        require(hits["utility"][i]==hits["peer" if trial["use"][o] else "own"][i],
                "wrong final learner")
    row = dict(seed=seed,allowed=trial["allowed"],use=trial["use"],audit=audit,
               results=results,receipt=trial["receipt"],checks=10)
    story = None
    if world in VALID:
        change = {}
        for a,b in (("peer","own"),("own","fixed"),("fixed","removed"),("peer","removed")):
            change[a+"_"+b] = [sum(x!=y for x,y in zip(left,right,strict=True))
                                for left,right in zip(hits[a],hits[b],strict=True)]
        require(change["own_fixed"][1]==0, "partner changed under fixed selection")
        row.update(changes=change,replay=True)
        models = {o:local(base,*trial["heads"]["utility"][o]) for o in OWNERS}
        story = roles11e.exam(seed,world,lambda o,x:probability(models[o],"switch",x),books,blocked)
    data = dict(trial["journal"],audit=audit["peer"],results={m:results[m][:3] for m in MAIN})
    row["journal"] = digest(data)
    if folder is not None:
        path = folder/f"{seed}-{world}.json"
        path.write_text(encode(dict(seed=seed,world=world,base=base,data=data)),encoding="utf-8")
    require(digest(base)==stamp,"exam wrote to core")
    return row,story


def one(base,seed,inv,books,folder=None):
    original = digest(base)
    before = legacy(base,seed,inv)
    trials = {w:prepare(base,seed,w,inv) for w in WORLDS}
    require(original==digest(base) and before==legacy(base,seed,set()),"old answers changed")
    return {w:assess(base,seed,w,trials[w],books,folder) for w in WORLDS}


def aggregate(rows,source):
    from vibeweights.permission11e import decision
    worlds = {}
    for w in WORLDS:
        group = dict(rows=[r[w][0] for r in rows])
        if w in VALID:
            stories = [r[w][1] for r in rows]
            require(all(s["costs"]==stories[0]["costs"] for s in stories),"role budget")
            group["roles"] = dict(costs=stories[0]["costs"],trace=[s["trace"] for s in stories])
            for k in ("totals","routing"):
                counters = {arm:Counter() for arm in roles11e.ARMS}
                for s in stories:
                    for m,d in s[k].items():
                        counters[m].update(d)
                group["roles"][k] = counters
        worlds[w] = group
    return dict(protocol=VERSION,parent=source,worlds=worlds,decision=decision(worlds))


def run(folder):
    source = parent()
    folder.mkdir(exist_ok=True,parents=True)
    require(not any(folder.iterdir()),"empty folder required")
    books = [lesson(i,roles)["taught"] for i,roles in enumerate(WORDS)]
    rows = []
    for seed in SEEDS:
        states,_,inv = freeze(folder,seed)
        rows.append(one(states["spaced96"],seed,inv,books,folder))
    return aggregate(rows,source)


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--journal-dir",type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        print(encode(run(args.journal_dir or Path(tmp))))
