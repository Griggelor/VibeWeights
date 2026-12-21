"""H6. Distinguish useful capacity from a fixed cap and forced growth."""
import argparse
import json
from pathlib import Path
import tempfile

import trial_archive11h as archive
from lesson_growth11h import (VERSION,SETTINGS,MODES,ROLES,material,truth,predict,course,restore)
from preschool_course11 import freeze
from trial_change11h import panel,grade,legacy
from trial_joint11d import ROOT
from trial_rates07 import rng
from vibeweights import peer11f
from vibeweights.school10 import digest, encode, require

SEEDS = tuple(range(1141,1157))


def parent():
    prior = json.loads((ROOT/"docs/evidence/pt11/archive11h.json").read_text(encoding="utf-8"))
    require(prior["protocol"]==archive.VERSION and prior["parent"]==archive.parent() and
            prior["decision"]==archive.decision(prior["groups"]),"bad archive report")
    return digest(prior)


def repair(base,run,train):
    fresh = train(withdraw=True)
    revised = train(resume=run["checkpoint"],withdraw=True)
    for k in ("heads","events","origin","saved","checkpoint"):
        require(digest(fresh[k])==digest(revised[k]),"inexact growth replay")
    before,after = run["events"],fresh["events"]
    require(before[:17]==after[:17] and after[17]["a"]["labels"].count(None)==2 and
            before[17]["a"]["probe"]==after[17]["a"]["probe"],"invalid withdrawal")
    require([e["b"] for e in before]==[e["b"] for e in after] and
            run["heads"]["b"]==fresh["heads"]["b"],"foreign influence")
    events,units,proof = run["saved"]
    restore(base,run["origin"],len(events),run["saved"])
    changed = dict(units)
    changed["a"] = units["a"]+(((0.,0.,0.,1.),.35,0.),)
    swapped = {"a":units["b"],"b":units["a"]}
    failures = [(after,units,proof),(events,changed,proof)]
    if swapped!=units:
        failures.append((events,swapped,proof))
    for saved in failures:
        try:
            restore(base,run["origin"],len(events),saved)
        except ValueError:
            continue
        raise ValueError("unapproved growth")
    return fresh,dict(exact=True,refusals=len(failures),choice=sum(
        a["a"]["pick"]!=b["a"]["pick"] for a,b in zip(before,after,strict=True)),
        different_units=run["heads"]["a"][1]!=fresh["heads"]["a"][1])


def one_setting(base,seed,setting,rows,seen,folder):
    context = digest([VERSION,base,seed,setting,rows])
    def confirm(n,o,x):
        return truth(setting,n,o,x)
    def train(mode="open",**kw):
        return course(base,seed,context,mode,rows,confirm,**kw)
    runs = {m:train(m) for m in MODES}
    main = runs["open"]
    corrected,withdrawal = repair(base,main,train)
    xs = panel(rng(VERSION,"exam",seed),seen,512)
    targets = {n:{o:[confirm(n,o,x) for x in xs] for o in ROLES} for n in (16,24,40)}
    def forecasts(heads):
        return {o:predict(base,heads[o],xs) for o in ROLES}
    results,records = {},{}
    for mode,run in runs.items():
        events = run["events"]
        res = dict(widths=[len(run["heads"][o][1]) for o in ROLES])
        hist = [0]*6
        for e in events:
            for o in ROLES:
                hist[e[o]["pick"]] += 1
        res["picks"] = hist
        for key,n in (("early",16),("mid",24),("after",40)):
            res[key],res["brier"] = grade(forecasts(run["states"][n]),targets[n])
        results[mode] = res
        records[mode] = dict(events=events,heads=run["heads"],results=res["after"])
    active = forecasts(main["heads"])
    off = forecasts({o:(main["heads"][o][0],()) for o in ROLES})
    def differences(a,b):
        return sum((p>=.5)!=(q>=.5) for p,q in zip(a,b,strict=True))
    ablated = dict(after=grade(off,targets[40])[0],changed=[differences(off[o],active[o]) for o in ROLES])
    withdrawal["changed"] = differences(active["a"],forecasts(corrected["heads"])["a"])
    if folder is not None:
        payload = dict(seed=seed,setting=setting,base=base,runs=records)
        (folder/f"{seed}-{setting}.json").write_text(encode(payload),encoding="utf-8")
    return dict(seed=seed,results=results,withdrawal=withdrawal,ablated=ablated,record=digest(records))


def one(base,seed,inventory,folder=None):
    stamp = digest(base)
    before = legacy(base,seed,inventory)
    rows,seen = material(seed,inventory)
    results = {s:one_setting(base,seed,s,rows,seen.copy(),folder) for s in SETTINGS}
    require(stamp==digest(base) and before==legacy(base,seed,set()),"old skills changed")
    for mode in MODES:
        require(results["linear"]["results"][mode]["early"]==results["turn"]["results"][mode]["early"],
                "future leaked")
    return results


def validate(row):
    require(set(row["results"])==set(MODES),"missing controls")
    for m,res in row["results"].items():
        for phase in ("early","mid","after"):
            peer11f.check_scores(res[phase])
        widths = res["widths"]
        hist = res["picks"]
        require(len(res["brier"])==2 and all(0<=v<=1 for v in res["brier"]) and
                len(widths)==2 and len(hist)==6 and sum(hist)==80 and
                all(type(v) is int and v>=0 for v in widths+hist) and
                max(widths)<=40 and sum(widths)==sum(hist[4:]),"bad growth")
        if m=="plain":
            require(sum(hist[3:])==0,"unexpected extension")
        if m=="limited":
            require(max(widths)<=4,"invalid cap control")
        if m=="forced":
            require(widths==[40,40],"missing forced growth")
    peer11f.check_scores(row["ablated"]["after"])
    require(all(0<=n<=512 for n in row["ablated"]["changed"]),"invalid ablation")
    e = row["withdrawal"]
    require(e["exact"] is True and e["refusals"]>=2 and 0<=e["changed"]<=512 and
            0<=e["choice"]<=23,"bad replay")


def decision(groups):
    require(set(groups)==set(SETTINGS),"missing situation")
    comparisons = {}
    for setting,rows in groups.items():
        require([r["seed"] for r in rows]==list(SEEDS),"wrong starts")
        for row in rows:
            validate(row)
        comparisons[setting] = {m:peer11f.compare(rows,"open",m) for m in MODES if m!="open"}
    def beaten(m):
        return all(comparisons[s][m]["passed"] for s in ("xor","turn"))
    return dict(comparisons=comparisons,growth=beaten("plain") and beaten("limited"),
                versus_forced=beaten("forced"),autonomous_release=False,grade_one=False)


def aggregate(rows,source):
    groups = {s:[row[s] for row in rows] for s in SETTINGS}
    return dict(protocol=VERSION,parent=source,groups=groups,decision=decision(groups),
                costs=dict(attempts=200,probes=80,rechecks=0))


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
