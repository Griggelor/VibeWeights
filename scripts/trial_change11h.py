"""H1–4. Is a change in observed errors a reason to retire old checks?"""
import argparse
import json
from math import fsum,isfinite
from pathlib import Path
import tempfile

import trial_revision11g as g6
from lesson11h import (VERSION, SETTINGS, MODES, ROLES, material, course, scene, forecasts,
                       truth, review, guard11e)
from preschool_course11 import freeze
from trial_joint11d import ROOT, reserve
from trial_permission11e import legacy
from trial_rates07 import rng
from vibeweights import peer11f
from vibeweights.school10 import digest, encode, require

SEEDS = tuple(range(1101,1117))


def parent():
    prior = json.loads((ROOT/"docs/evidence/pt11/revision11g.json").read_text(encoding="utf-8"))
    require(prior["protocol"]==g6.VERSION and prior["parent"]==g6.parent() and
            prior["decision"]==g6.decision(prior["groups"]),"bad G6 report")
    return digest(prior)


def panel(r,seen,size):
    points = [scene.draw(r) for _ in range(size)]
    for x in points:
        reserve(seen,x)
    return points


def grade(probs,targets):
    hits = [[(p>=.5)==y for p,y in zip(probs[o],targets[o],strict=True)] for o in ROLES]
    joint = sum(a and b for a,b in zip(*hits,strict=True))
    return [sum(hits[0]),sum(hits[1]),joint],[review.assess(probs[o],targets[o]) for o in ROLES]


def audit(seed,base,run,confirm,seen):
    r = rng(VERSION,"audit",seed)
    gains = {o:[] for o in ROLES}
    for n,(event,choices) in enumerate(zip(run["events"],run["trials"],strict=True),1):
        for o in ROLES:
            xs = panel(r,seen,64)
            ys = [confirm(n,o,x) for x in xs]
            def loss(k):
                return review.assess(forecasts(base,choices[o][k],xs),ys)
            gains[o].append(loss(1)-loss(event[o]["passes"]))
    return [fsum(gains[o]) for o in ROLES]


def repair(base,run,repeat):
    saved = run["checkpoint"]
    fresh = repeat(withdraw=True)
    revised = repeat(resume=saved,withdraw=True)
    for k in ("heads","events","origin","proof","checkpoint"):
        require(digest(fresh[k])==digest(revised[k]),"inexact reconstruction")
    before,after = run["events"],fresh["events"]
    require(before[:17]==after[:17] and after[17]["a"]["second"] is None and
            all(before[17]["a"][k]==after[17]["a"][k] for k in ("first","index","points")),
            "intervention affected its own request")
    require([e["b"] for e in before]==[e["b"] for e in after] and
            run["heads"]["b"]==fresh["heads"]["b"],"foreign influence")
    try:
        guard11e.restore(base,run["origin"],len(after),after,*run["proof"])
    except ValueError:
        pass
    else:
        raise ValueError("stale authorization")
    def differences(key):
        return sum(a["a"][key]!=b["a"][key] for a,b in zip(before,after,strict=True))
    return fresh,dict(exact=True,probe=before[17]["a"]["index"]>=5,
                      cut=differences("start"),choice=differences("passes"),query=differences("index"))


def summarize(run):
    events = run["events"]
    flat = [e[o] for e in events for o in ROLES]
    require(all(e["second"] is not None and e["first"].count(None)==1 for e in flat),
            "missing paid response")
    changes = {o:[n for n in range(2,len(events)+1)
                  if events[n-1][o]["start"]!=events[n-2][o]["start"]] for o in ROLES}
    disputes = [e for e in flat if e["first"][e["index"]]!=e["second"]]
    return dict(detected=len(disputes),control=sum(e["index"]>=5 for e in disputes),
                cuts=changes,retained=[len(events)-events[-1][o]["start"] for o in ROLES],
                applied=sum(e["passes"]*4 for e in flat))


def one_setting(base,seed,setting,rows,seen,folder):
    context = digest([VERSION,base,seed,setting,rows])
    def confirm(n,o,x):
        return truth(setting,n,o,x)
    def train(mode="adaptive",**kw):
        return course(base,seed,context,mode,rows,confirm,**kw)
    runs = {m:train(m) for m in MODES}
    main = runs["adaptive"]
    corrected,withdrawal = repair(base,main,train)
    for run in [*runs.values(),corrected]:
        require(run["blocked"].isdisjoint(seen),"reused practice or check")
    for run in [*runs.values(),corrected]:
        seen.update(run["blocked"])
    guard = guard11e.probe(base,main["origin"],32,main["events"],*main["proof"])
    require(len(guard)==10 and all(guard.values()),"bad receipt admitted")
    gain = audit(seed,base,main,confirm,seen)
    xs = panel(rng(VERSION,"exam",seed),seen,512)
    targets = {n:{o:[confirm(n,o,x) for x in xs] for o in ROLES} for n in (16,24,32)}
    def predict(heads):
        return {o:forecasts(base,heads[o],xs) for o in ROLES}
    results,records = {},{}
    for mode,run in runs.items():
        res = summarize(run)
        for key,n in (("early",16),("mid",24),("after",32)):
            res[key],res["brier"] = grade(predict(run["states"][n]),targets[n])
        if mode=="adaptive":
            res["gain"] = gain
        results[mode] = res
        records[mode] = dict(events=run["events"],heads=run["heads"],results=res["after"])
    a,b = (predict(r["heads"])["a"] for r in (main,corrected))
    withdrawal["changed"] = sum((p>=.5)!=(q>=.5) for p,q in zip(a,b,strict=True))
    if folder is not None:
        payload = dict(seed=seed,setting=setting,base=base,runs=records)
        (folder/f"{seed}-{setting}.json").write_text(encode(payload),encoding="utf-8")
    return dict(seed=seed,results=results,withdrawal=withdrawal,checks=len(guard),record=digest(records))


def one(base,seed,inventory,folder=None):
    stamp = digest(base)
    before = legacy(base,seed,inventory)
    results = {s:one_setting(base,seed,s,*material(seed,s,inventory),folder) for s in SETTINGS}
    require(stamp==digest(base) and before==legacy(base,seed,set()),"old skills changed")
    for mode in MODES:
        baseline = results["stable"]["results"][mode]
        for s in ("rule","return"):
            trial = results[s]["results"][mode]
            require(baseline["brier"][1]==trial["brier"][1] and baseline["early"]==trial["early"],
                    "future or partner leak")
    return results


def validate(row,setting):
    require(set(row["results"])==set(MODES) and row["checks"]==10,"incomplete comparison")
    for m,res in row["results"].items():
        for phase in ("early","mid","after"):
            peer11f.check_scores(res[phase])
        limit = 20 if setting in ("noise","both") else 0
        require(0<=res["control"]<=res["detected"]<=limit and len(res["brier"])==2 and
                all(0<=v<=1 for v in res["brier"]) and 0<=res["applied"]<=512 and
                res["applied"]%4==0 and (m!="once" or res["applied"]==256),"invalid cost or loss")
        for o,size in zip(ROLES,res["retained"],strict=True):
            cuts = res["cuts"][o]
            require(sorted(set(cuts))==cuts and all(4<=n<=32 for n in cuts) and 2<=size<=32,
                    "bad memory")
            if m in ("all","once","short"):
                require(size==(3 if m=="short" else 32),"changed control")
    require(len(row["results"]["adaptive"]["gain"])==2 and
            all(isfinite(x) and abs(x)<=32 for x in row["results"]["adaptive"]["gain"]),"bad gain")
    repair = row["withdrawal"]
    require(repair["exact"] is True and 0<=repair["changed"]<=512 and
            all(0<=repair[k]<=15 for k in ("choice","query","cut")),"bad replay")


def decision(groups):
    require(set(groups)==set(SETTINGS),"missing situation")
    comparisons,finds = {},{}
    for setting,rows in groups.items():
        require([r["seed"] for r in rows]==list(SEEDS),"wrong starts")
        for row in rows:
            validate(row,setting)
        comparisons[setting] = {m:peer11f.compare(rows,"adaptive",m) for m in MODES if m!="adaptive"}
        if setting in ("noise","both"):
            differences = [r["results"]["adaptive"]["detected"]-r["results"]["random"]["detected"]
                           for r in rows]
            wins = sum(d>0 for d in differences)
            finds[setting] = dict(delta=sum(differences),wins=wins,passed=wins>=9 and sum(differences)>0)
    def passed(settings,controls):
        return all(comparisons[s][m]["passed"] for s in settings for m in controls)
    return dict(comparisons=comparisons,finds=finds,detection=all(x["passed"] for x in finds.values()),
                verification=passed(finds,("random","blind")),
                retention=passed(("rule","both","return"),("all","short")),
                autonomous_release=False,grade_one=False)


def aggregate(rows,source):
    groups = {s:[row[s] for row in rows] for s in SETTINGS}
    return dict(protocol=VERSION,parent=source,groups=groups,decision=decision(groups),
                costs=dict(attempts=160,probes=64,rechecks=32,audit_per_head=2048))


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
