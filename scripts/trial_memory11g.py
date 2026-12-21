"""G5. How reliable are progress checks after keeping earlier paid probes?"""
import argparse
from collections import Counter
import json
from math import fsum, isfinite
from pathlib import Path
import tempfile

import trial_progress11g as g
from lesson11e import forecasts, teacher
from lesson11f import WORLDS, ROLES
from lesson11g import SETTINGS, material, course, cost, diagnose, policy, decide
from preschool_course11 import freeze
from trial_joint11d import ROOT
from trial_permission11e import legacy, evaluate
from vibeweights import peer11f, guard11e, memory11g
from vibeweights.school10 import digest, encode, require

VERSION = "pt11g5-v1"
SEEDS = tuple(range(1021,1037))
MODES = ("cycle","make","progress","memory","opposite","shuffled","local")


def parent():
    prior = json.loads((ROOT/"docs/evidence/pt11/progress11g.json").read_text(encoding="utf-8"))
    require(prior["protocol"]==g.VERSION and prior["parent"]==g.parent() and
            prior["decision"]==g.decision(prior["groups"]),"bad PT11G evidence")
    return digest(prior)


def select(base,head,mode,order,past,*args):
    chosen = memory11g.choose(mode,past,order)
    return decide(base,head,chosen,order,past,*args)


def review(base,old,new,pairs,mode):
    if None in pairs[-1][1]:
        return None
    # Forget a withdrawn pair as a unit. The order and time of every other pair stay fixed.
    points,labels = [],[]
    for xs,ys in pairs:
        if None not in ys:
            points.extend(xs)
            labels.extend(ys[::-1] if mode=="shuffled" else ys)
    before,after = (forecasts(base,h,points) for h in (old,new))
    return memory11g.reduction(before,after,labels)[0]


def verify_removal(base,clean,train,grade):
    saved = clean["checkpoint"]
    key = (9,"a","probe",0)
    revoked = train("memory",resume=saved,remove=key)
    fresh = train("memory",remove=key)
    for k in ("events","heads","proof","origin","checkpoint"):
        require(digest(revoked[k])==digest(fresh[k]),"inexact memory replay")
    old,now = clean["events"],revoked["events"]
    require(digest(old[:8])==digest(now[:8]) and old[8]["a"]["points"]==now[8]["a"]["points"]
            and clean["states"][9]==fresh["states"][9] and now[8]["a"]["gain"] is None and
            now[8]["a"]["probe"]==[None,old[8]["a"]["probe"][1]],"wrong probe withdrawal")
    require(all(a["b"]==b["b"] for a,b in zip(old,now,strict=True))
            and clean["heads"]["b"]==fresh["heads"]["b"],"other head changed")
    try:
        guard11e.restore(base,clean["origin"],24,now,*clean["proof"])
    except ValueError:
        pass
    else:
        raise ValueError("stale memory grant")
    before,after = (grade(r["heads"])[0] for r in (clean,fresh))
    return dict(exact=True,changed=sum(a!=b for a,b in zip(before[0],after[0],strict=True)),
                switches=sum(a["a"]["source"]!=b["a"]["source"] for a,b in zip(old,now,strict=True)))


def one_world(base,seed,setting,world,lesson,folder):
    rows,orders,inventory = lesson
    ask = teacher(seed,world)
    origin = digest([VERSION,base,seed,world,setting,rows,orders])
    def train(mode,**kwargs):
        monitor = None if mode in ("progress","cycle","make") else review
        return course(base,seed,origin,mode,lesson,ask,selector=select,review=monitor,**kwargs)
    runs = {m:train(m) for m in MODES}
    seen = inventory.copy()
    for run in runs.values():
        require(run["blocked"].isdisjoint(inventory),"constructed question reused")
        seen.update(run["blocked"])

    main = runs["memory"]
    same = {o:[0.,0.] for o in ROLES}
    def compare(n,o,actual):
        item = main["events"][n-1][o]
        pair = rows[n-1][1][o]
        p,q = (forecasts(base,main["states"][k][o],pair) for k in (n-1,n))
        raw = policy.gain(p,q,item["probe"])
        full = item["gain"]*(2*n+16)/(2*n)
        same[o][0] += (raw-actual)**2
        same[o][1] += (full-actual)**2
    diagnosis = {"progress":diagnose(base,seed,runs["progress"],ask,seen.copy(),VERSION),
                 "memory":diagnose(base,seed,main,ask,seen,VERSION,compare)}
    panel = g.exam(seed,seen,VERSION)
    answers = {o:[ask(o,x) for x in panel] for o in ROLES}
    def grade(heads):
        return evaluate(base,heads,panel,answers)
    withdrawal = verify_removal(base,main,train,grade)
    results,records = {},{}
    for mode,run in runs.items():
        events = run["events"]
        scores = [grade(run["states"][n])[1][:3] for n in (8,12,24)]
        tally = Counter(e[o]["source"] for e in events for o in ROLES)
        results[mode] = dict(early=scores[0],mid=scores[1],after=scores[2],cost=cost(events,rows),
                             usage=[tally[s] for s in policy.SOURCES])
        records[mode] = dict(events=events,heads=run["heads"],results=scores[-1])
    if folder is not None:
        payload = dict(seed=seed,setting=setting,world=world,base=base,runs=records)
        (folder/f"{seed}-{setting}-{world}.json").write_text(encode(payload),encoding="utf-8")
    return dict(seed=seed,results=results,withdrawal=withdrawal,same_path=same,
                diagnosis=diagnosis,record=digest(records))


def one(base,seed,inventory,folder=None):
    stamp = digest(base)
    before = legacy(base,seed,inventory)
    results = {}
    for setting in SETTINGS:
        lesson = material(seed,setting,inventory,VERSION)
        results[setting] = {w:one_world(base,seed,setting,w,lesson,folder) for w in WORLDS}
    require(stamp==digest(base) and before==legacy(base,seed,set()),"old skills changed")
    return results


def validate(row):
    require(set(row["results"])==set(MODES),"wrong modes")
    for mode,res in row["results"].items():
        for phase in ("early","mid","after"):
            peer11f.check_scores(res[phase])
        work = res["cost"]
        counts = res["usage"]
        require(len(work)==3 and sum(work)==288 and work[0]<=240 and work[1]<=48 and
                len(counts)==4 and sum(counts)==48 and work[2]<=3*counts[2] and
                all(type(v) is int and v>=0 for v in work+counts),"invalid costs")
        if mode=="local":
            require(counts[1:3]==[0,0] and min(counts[0],counts[3])>=6,"foreign questions")
        elif mode=="make":
            require(counts[3]==48,"wrong control")
        elif mode=="cycle":
            require(counts==[12]*4,"wrong cycle")
        else:
            require(min(counts)>=4,"missing exploration")
    for o in ROLES:
        for mode in ("memory","progress"):
            a,b,*errors = row["diagnosis"][mode][o]
            other = row["same_path"][o]
            require(type(a) is type(b) is int and min(a,b)>=0 and a+b<=24 and len(errors)==5
                    and len(other)==2 and all(isfinite(x) and x>=0 for x in errors+other),
                    "invalid diagnosis")
    e = row["withdrawal"]
    require(e["exact"] is True and 0<=e["changed"]<=512 and 0<=e["switches"]<=15,"bad replay")


def decision(groups):
    require(set(groups)==set(SETTINGS),"missing classroom")
    tests = {}
    passed = {m:True for m in MODES if m!="memory"}
    measured = predicted = True
    for setting,worlds in groups.items():
        require(set(worlds)==set(WORLDS),"missing worlds")
        tests[setting] = {}
        for world,rows in worlds.items():
            require([r["seed"] for r in rows]==list(SEEDS),"wrong starts")
            for row in rows:
                validate(row)
            totals = [fsum(col) for col in zip(*(r["diagnosis"]["memory"][o]+r["same_path"][o]
                                                for r in rows for o in ROLES),strict=True)]
            yes,no,seen,zero,forecast,pooled,late,raw,full = totals
            measured &= yes>no and seen<min(zero,raw)
            predicted &= forecast<min(late,pooled)
            comparisons = {m:peer11f.compare(rows,"memory",m) for m in passed}
            for m,result in comparisons.items():
                passed[m] &= result["passed"]
            tests[setting][world] = dict(diagnosis=totals,comparisons=comparisons)
    selected = all(passed[m] for m in ("cycle","progress","opposite","shuffled"))
    return dict(measured=measured,predicted=predicted,selection=selected,
                beats=passed,tests=tests,autonomous_release=False,grade_one=False)


def aggregate(rows,source):
    groups = {s:{w:[r[s][w] for r in rows] for w in WORLDS} for s in SETTINGS}
    return dict(protocol=VERSION,parent=source,groups=groups,decision=decision(groups),
                costs=dict(attempts=144,probes=48,audit_per_head=1536))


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
