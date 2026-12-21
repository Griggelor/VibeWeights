"""H5. Revisit earlier private states or try a fresh branch without a core write."""
import argparse
import json
from pathlib import Path
import tempfile

import trial_change11h as h
from lesson11h import (SETTINGS, ROLES, material, initial, truth, forecasts, questions, consult,
                       portfolio, options, memory, review, guard11e)
from preschool_course11 import freeze
from trial_joint11d import ROOT
from trial_partial11d import update
from trial_rates07 import rng
from vibeweights import peer11f
from vibeweights.school10 import digest, encode, require

VERSION = "pt11h5-v1"
SEEDS = tuple(range(1121,1137))
MODES = ("all","short","adaptive","archive","reset","expand")


def parent():
    prior = json.loads((ROOT/"docs/evidence/pt11/change11h.json").read_text(encoding="utf-8"))
    require(prior["protocol"]==h.VERSION and prior["parent"]==h.parent() and
            prior["decision"]==h.decision(prior["groups"]),"bad H1–4 report")
    return digest(prior)


def alternatives(base,states,seed,n,o,batch,mode):
    choices = options(base,states[-1][o],batch,2)
    if mode in ("archive","expand"):
        choices.extend(state[o] for state in states[:-1])
    if mode in ("reset","expand"):
        r = rng(VERSION,"new",seed,n,o)
        private = ([r.uniform(-.3,.3) for _ in range(4)]+[0.],[0.]*4)
        choices.append(update(base,private,batch*2))
    return choices


def history(events,states):
    return [dict(event=e,prior=s) for e,s in zip(events,states[:-1],strict=True)]


def checkpoint(base,token,events,states):
    require(len(states)==len(events)+1,"incomplete archive")
    proof = guard11e.seal(base,token,len(events),states[-1],history(events,states))
    return events.copy(),states.copy(),proof


def restore(base,token,saved):
    events,states,proof = saved
    require(len(events)==16 and len(states)==17,"wrong archive boundary")
    heads = guard11e.restore(base,token,16,history(events,states),*proof)
    require(digest(heads)==digest(states[-1]),"wrong live head")
    return events.copy(),states.copy()


def course(base,seed,origin,mode,rows,confirm,*,resume=None,withdraw=False):
    require(mode in MODES and len(rows)>=18 and (not withdraw or mode=="expand"),"invalid course")
    token = digest([origin,mode])
    events,states = ([],[initial(base,seed)]) if resume is None else restore(base,token,resume)
    trackers = {o:memory.Tracker() for o in ROLES}
    for e in events:
        for o in ROLES:
            trackers[o].push(e[o]["error"])
    saved,blocked = resume,set()
    for n in range(len(events)+1,len(rows)+1):
        group = rows[n-1]
        def predict(o):
            return lambda xs:forecasts(base,states[-1][o],xs)
        selected = {o:questions(group[o][0],predict(o),blocked) for o in ROLES}
        event,future = {},{}
        for o in ROLES:
            _,fresh,slot,faults,random_slot = group[o]
            item,batch = consult(selected[o],fresh,slot,faults,random_slot,mode,predict(o),
                                 lambda x:confirm(n,o,x),withdraw and n==18 and o=="a")
            left = trackers[o].push(item["error"])
            if mode!="adaptive":
                left = 0 if mode=="all" else max(0,n-3)
            event[o] = item
            xs,ys = portfolio(rows,events+[event],o,left,mode)
            choices = alternatives(base,states,seed,n,o,batch,mode)
            k = memory.pick([review.assess(forecasts(base,c,xs),ys) for c in choices])
            item.update(start=left,pick=k)
            future[o] = choices[k]
        events.append(event)
        states.append(future)
        if n==16:
            saved = checkpoint(base,token,events,states)
    proof = checkpoint(base,token,events,states)[2]
    return dict(origin=token,events=events,heads=states[-1],states=states,checkpoint=saved,
                proof=proof,blocked=blocked)


def repair(base,run,train):
    fresh = train(withdraw=True)
    revised = train(resume=run["checkpoint"],withdraw=True)
    for k in ("heads","states","events","origin","proof","checkpoint"):
        require(digest(fresh[k])==digest(revised[k]),"inexact archive repair")
    before,after = run["events"],fresh["events"]
    require(before[:17]==after[:17] and after[17]["a"]["second"] is None and
            all(before[17]["a"][k]==after[17]["a"][k] for k in ("first","index","points")),
            "withdrawal affected earlier questions")
    require([e["b"] for e in before]==[e["b"] for e in after] and
            all(x["b"]==y["b"] for x,y in zip(run["states"],fresh["states"],strict=True)),
            "changed other archive")
    try:
        guard11e.restore(base,run["origin"],len(after),history(after,fresh["states"]),
                         *run["proof"])
    except ValueError:
        pass
    else:
        raise ValueError("stale authorization")
    return fresh,dict(exact=True,probe=before[17]["a"]["index"]>=5,
                      choice=sum(e["a"]["pick"]!=r["a"]["pick"] for e,r in zip(before,after,strict=True)))


def summary(run,mode):
    counts,applied = {},0
    for o in ROLES:
        old = born = returned = total = 0
        for n,event in enumerate(run["events"],1):
            k = event[o]["pick"]
            size = n-1 if mode in ("archive","expand") else 0
            extra = mode in ("reset","expand")
            require(0<=k<3+size+extra,"unavailable alternative")
            restored = 3<=k<3+size
            old += restored
            born += k==3+size
            returned += restored and n>=25 and k-3<=16
            total += 3+size+extra
            applied += 4*(k if k<3 else 0 if restored else 2)
        counts[o] = [old,born,returned,total]
    return dict(use=counts,applied=applied)


def one_setting(base,seed,setting,rows,seen,folder):
    context = digest([VERSION,base,seed,setting,rows])
    def confirm(n,o,x):
        return truth(setting,n,o,x)
    def train(mode="expand",**kw):
        return course(base,seed,context,mode,rows,confirm,**kw)
    runs = {m:train(m) for m in MODES}
    main = runs["expand"]
    corrected,withdrawal = repair(base,main,train)
    for run in [*runs.values(),corrected]:
        require(run["blocked"].isdisjoint(seen),"reused check")
    for run in [*runs.values(),corrected]:
        seen.update(run["blocked"])
    xs = h.panel(rng(VERSION,"exam",seed),seen,512)
    targets = {n:{o:[confirm(n,o,x) for x in xs] for o in ROLES} for n in (16,24,32)}
    def predict(heads):
        return {o:forecasts(base,heads[o],xs) for o in ROLES}
    results,records = {},{}
    for mode,run in runs.items():
        res = summary(run,mode)
        for key,n in (("early",16),("mid",24),("after",32)):
            res[key],res["brier"] = h.grade(predict(run["states"][n]),targets[n])
        results[mode] = res
        records[mode] = dict(events=run["events"],heads=run["heads"],results=res["after"])
    a,b = (predict(r["heads"])["a"] for r in (main,corrected))
    withdrawal["changed"] = sum((p>=.5)!=(q>=.5) for p,q in zip(a,b,strict=True))
    if folder is not None:
        payload = dict(seed=seed,setting=setting,base=base,runs=records)
        (folder/f"{seed}-{setting}.json").write_text(encode(payload),encoding="utf-8")
    return dict(seed=seed,results=results,withdrawal=withdrawal,record=digest(records))


def one(base,seed,inventory,folder=None):
    stamp = digest(base)
    before = h.legacy(base,seed,inventory)
    results = {s:one_setting(base,seed,s,*material(seed,s,inventory,version=VERSION),folder)
               for s in SETTINGS}
    require(stamp==digest(base) and before==h.legacy(base,seed,set()),"old skills changed")
    for mode in MODES:
        baseline = results["stable"]["results"][mode]
        for s in ("rule","return"):
            trial = results[s]["results"][mode]
            require(baseline["brier"][1]==trial["brier"][1] and baseline["early"]==trial["early"],
                    "future or partner leak")
    return results


def validate(row):
    require(set(row["results"])==set(MODES),"missing control")
    for m,res in row["results"].items():
        for phase in ("early","mid","after"):
            peer11f.check_scores(res[phase])
        require(len(res["brier"])==2 and all(0<=x<=1 for x in res["brier"]) and
                0<=res["applied"]<=512 and res["applied"]%4==0,"bad practice")
        for o in ROLES:
            old,born,returned,total = res["use"][o]
            archive = m in ("archive","expand")
            new = m in ("reset","expand")
            require(0<=old<=31*archive and 0<=born<=32*new and old+born<=32 and
                    0<=returned<=min(8,old) and total==96+496*archive+32*new,"bad archive use")
    e = row["withdrawal"]
    require(e["exact"] is True and 0<=e["choice"]<=15 and 0<=e["changed"]<=512,"bad revision")


def decision(groups):
    require(set(groups)==set(SETTINGS),"missing situation")
    comparisons = {}
    for setting,rows in groups.items():
        require([r["seed"] for r in rows]==list(SEEDS),"wrong starts")
        for row in rows:
            validate(row)
        comparisons[setting] = {m:peer11f.compare(rows,"expand",m) for m in MODES if m!="expand"}
    return dict(comparisons=comparisons,
                recall=all(comparisons["return"][m]["passed"] for m in ("short","adaptive","reset")),
                restart=all(comparisons[s][m]["passed"] for s in ("rule","both")
                            for m in ("archive","short")),autonomous_release=False,grade_one=False)


def aggregate(rows,source):
    groups = {s:[row[s] for row in rows] for s in SETTINGS}
    return dict(protocol=VERSION,parent=source,groups=groups,decision=decision(groups),
                costs=dict(attempts=160,probes=64,rechecks=32))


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
