"""G1–4. Does progress on paid checks predict which practice to select?"""
import argparse
from collections import Counter
import json
from math import fsum, isfinite
from pathlib import Path
import tempfile

import trial_direction11f as f7
from lesson11e import teacher
from lesson11f import WORLDS, ROLES
from lesson11g import (VERSION, SETTINGS, MODES, material, course, cost, diagnose,
                       policy, scene)
from preschool_course11 import freeze
from revoke11g import revoke
from trial_joint11d import ROOT, reserve
from trial_permission11e import legacy, evaluate
from trial_rates07 import rng
from vibeweights import peer11f, guard11e
from vibeweights.school10 import digest, encode, require

SEEDS = tuple(range(1001,1017))


def parent():
    prior = json.loads((ROOT/"docs/evidence/pt11/direction11f.json").read_text(encoding="utf-8"))
    require(prior["protocol"]==f7.VERSION and prior["parent"]==f7.parent() and
            prior["decision"]==f7.decision(prior["groups"]),"bad PT11F evidence")
    return digest(prior)


def exam(seed,seen,version=VERSION):
    r = rng(version,"exam",seed)
    panel = [scene.draw(r) for _ in range(512)]
    for x in panel:
        reserve(seen,x)
    return panel


def one_world(base,seed,setting,world,lesson,folder):
    rows,orders,inventory = lesson
    seen = inventory.copy()
    ask = teacher(seed,world)
    origin = digest([VERSION,base,seed,world,setting,rows,orders])
    def train(mode="progress",**kwargs):
        return course(base,seed,origin,mode,lesson,ask,**kwargs)
    runs = {m:train(m) for m in MODES}
    for run in runs.values():
        require(run["blocked"].isdisjoint(inventory),"constructed question reused")
        seen.update(run["blocked"])
    main = runs["progress"]
    checks = guard11e.probe(base,main["origin"],24,main["events"],*main["proof"])
    require(len(checks)==10 and all(checks.values()),"invalid checkpoint admitted")
    diagnosis = diagnose(base,seed,main,ask,seen)
    panel = exam(seed,seen)
    answers = {o:[ask(o,x) for x in panel] for o in ROLES}
    def grade(heads):
        return evaluate(base,heads,panel,answers)
    def flags(heads):
        return dict(zip(ROLES,grade(heads)[0],strict=True))
    withdrawal = revoke(base,main,train,flags)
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
    return dict(seed=seed,results=results,withdrawal=withdrawal,checks=len(checks),
                diagnosis=diagnosis,record=digest(records))


def one(base,seed,inventory,folder=None):
    stamp = digest(base)
    before = legacy(base,seed,inventory)
    results = {}
    for setting in SETTINGS:
        lesson = material(seed,setting,inventory)
        results[setting] = {w:one_world(base,seed,setting,w,lesson,folder) for w in WORLDS}
    require(stamp==digest(base) and before==legacy(base,seed,set()),"old skills changed")
    return results


def validate(row):
    require(set(row["results"])==set(MODES) and row["checks"]==10,"incomplete methods")
    for mode,res in row["results"].items():
        for phase in ("early","mid","after"):
            peer11f.check_scores(res[phase])
        work = res["cost"]
        counts = res["usage"]
        require(len(work)==3 and sum(work)==288 and work[0]<=240 and work[1]<=48 and
                len(counts)==4 and sum(counts)==48 and work[2]<=3*counts[2] and
                all(type(v) is int and v>=0 for v in work+counts),"invalid costs")
        if mode in policy.SOURCES:
            require(counts[policy.SOURCES.index(mode)]==48,"contaminated control")
        elif mode=="cycle":
            require(counts==[12]*4,"unbalanced cycle")
        else:
            require(min(counts)>=4,"missing exploration")
    for o in ROLES:
        a,b,*errors = row["diagnosis"][o]
        require(type(a) is type(b) is int and min(a,b)>=0 and a+b<=24 and len(errors)==5
                and all(isfinite(x) and x>=0 for x in errors),"invalid diagnosis")
    for kind in ("train","probe"):
        e = row["withdrawal"][kind]
        if e is None and kind=="train":
            continue
        require(e is not None and e["exact"] is True and 9<=e["round"]<=24 and
                (kind=="train" or e["round"]==9) and 0<=e["changed"]<=512 and
                all(0<=e[k]<=24-e["round"] for k in ("switches","questions")),"bad replay")


def decision(groups):
    require(set(groups)==set(SETTINGS),"missing classroom")
    tests = {}
    passed = {m:True for m in MODES if m!="progress"}
    measured = predicted = True
    for setting,worlds in groups.items():
        require(set(worlds)==set(WORLDS),"missing worlds")
        tests[setting] = {}
        for world,rows in worlds.items():
            require([r["seed"] for r in rows]==list(SEEDS),"wrong starts")
            for row in rows:
                validate(row)
            totals = [fsum(col) for col in zip(*(r["diagnosis"][o] for r in rows for o in ROLES),
                                                strict=True)]
            yes,no,seen,zero,forecast,pooled,late = totals
            measured &= yes>no and seen<zero
            predicted &= forecast<min(late,pooled)
            comparisons = {m:peer11f.compare(rows,"progress",m) for m in passed}
            for m,result in comparisons.items():
                passed[m] &= result["passed"]
            tests[setting][world] = dict(diagnosis=totals,comparisons=comparisons)
    return dict(measured=measured,predicted=predicted,selection=passed["cycle"] and passed["reverse"],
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
