"""G6. A head can retain, decline or repeat a local update on the same budget."""
import argparse
from collections import Counter
import json
from math import fsum, isfinite
from pathlib import Path
import tempfile

import trial_memory11g as g5
from lesson11d import initial
from lesson11e import forecasts, teacher
from lesson11f import WORLDS, ROLES
from lesson11g import SETTINGS, material, channel, decide, teach, cost, scene
from preschool_course11 import freeze
from trial_joint11d import ROOT, reserve
from trial_partial11d import update
from trial_permission11e import legacy, evaluate
from trial_progress11g import exam
from trial_rates07 import rng
from vibeweights import peer11f, guard11e, revision11g as judge
from vibeweights.school10 import digest, encode, require

VERSION = "pt11g6-v1"
SEEDS = tuple(range(1041,1057))
SCHEDULES = ("make","cycle")
POLICIES = ("once","twice","recent","shuffled","review","matched")
MODES = tuple(s+"_"+p for s in SCHEDULES for p in POLICIES)


def parent():
    prior = json.loads((ROOT/"docs/evidence/pt11/memory11g.json").read_text(encoding="utf-8"))
    require(prior["protocol"]==g5.VERSION and prior["parent"]==g5.parent() and
            prior["decision"]==g5.decision(prior["groups"]),"bad G5 evidence")
    return digest(prior)


def match(seed,events):
    order = {o:[e[o]["passes"] for e in events] for o in ROLES}
    for o in ROLES:
        rng(VERSION,"match",seed,o).shuffle(order[o])
    return order


def choose(base,candidates,rule,history,planned):
    if rule in ("once","twice"):
        return 1 if rule=="once" else 2
    if rule=="matched":
        require(type(planned) is int and planned in (0,1,2),"missing dose control")
        return planned
    xs,ys = judge.bank(history,rule)
    return judge.best(judge.losses([forecasts(base,h,xs) for h in candidates],ys))


def course(base,seed,origin,mode,lesson,ask,*,resume=None,remove=None,plan=None):
    rows,orders,_ = lesson
    require(mode in MODES and len(rows)==24,"wrong lesson")
    schedule,rule = mode.split("_")
    require((rule=="matched")==(plan is not None),"wrong control")
    require(remove is None or (rule=="review" and remove==(9,"a","probe",0)),"invalid withdrawal")
    token = digest([origin,mode,plan])
    if resume is None:
        heads,events = initial(base,seed),[]
    else:
        prefix,proof = resume
        heads = guard11e.restore(base,token,8,prefix,*proof)
        events = prefix.copy()
    checkpoint,states,blocked,trials = resume,[heads],set(),[]
    stamp = token
    for event in events:
        stamp = digest([stamp,event])
    for n in range(len(events)+1,25):
        pools,probes,outage = rows[n-1]
        axes,offers,incoming = channel(pools,stamp,n)
        event,selected,options = {},{},{}
        for o in ROLES:
            # The fixed schedule only needs the length of the previous history.
            prior = [(e[o]["source"],None) for e in events]
            source,_,xs = decide(base,heads[o],schedule,orders[o],prior,pools[o],incoming[o],
                                 axes[o],blocked)
            event[o] = dict(axis=axes[o],offer=offers[o],source=source,points=xs)
        for o,item in event.items():
            first = teach(base,heads[o],item,probes[o],outage[o],ask,o,n,remove)
            del item["gain"]
            paid = [(x,y) for x,y in zip(item["points"],item["labels"],strict=True) if y is not None]
            options[o] = (heads[o],first,update(base,first,paid))
            history = [(r[1][o],e[o]["probe"]) for r,e in zip(rows[:n],events+[event],strict=True)]
            number = choose(base,options[o],rule,history,None if plan is None else plan[o][n-1])
            item["passes"] = number
            selected[o] = options[o][number]
        heads = selected
        events.append(event)
        states.append(heads)
        if rule=="review":
            trials.append(options)
        stamp = digest([stamp,event])
        if n==8:
            checkpoint = (events.copy(),guard11e.seal(base,token,n,heads,events))
    proof = guard11e.seal(base,token,24,heads,events)
    return dict(origin=token,events=events,heads=heads,checkpoint=checkpoint,proof=proof,
                states=states,blocked=blocked,trials=trials)


def audit(base,seed,run,ask,seen):
    r = rng(VERSION,"audit",seed)
    result = {o:[0,0,0.,0.] for o in ROLES}
    for event,options in zip(run["events"],run["trials"],strict=True):
        for o in ROLES:
            panel = [scene.draw(r) for _ in range(64)]
            for x in panel:
                reserve(seen,x)
            values = [forecasts(base,candidate,panel) for candidate in options[o]]
            losses = judge.losses(values,[ask(o,x) for x in panel])
            k = event[o]["passes"]
            row = result[o]
            row[0] += k==judge.best(losses)
            row[1] += round(losses[k],12)>round(losses[1],12)
            row[2] += losses[1]-losses[k]
            row[3] += losses[k]-min(losses)
    return result


def withdrawal(base,clean,train,grade):
    key = (9,"a","probe",0)
    revised = train(resume=clean["checkpoint"],remove=key)
    fresh = train(remove=key)
    for k in ("events","heads","origin","proof","checkpoint"):
        require(digest(revised[k])==digest(fresh[k]),"inexact replay")
    old,now = clean["events"],revised["events"]
    require(old[:8]==now[:8] and now[8]["a"]["probe"]==[None,old[8]["a"]["probe"][1]]
            and old[8]["a"]["points"]==now[8]["a"]["points"] and
            old[8]["a"]["labels"]==now[8]["a"]["labels"],"wrong memory removal")
    require([e["b"] for e in old]==[e["b"] for e in now] and
            clean["heads"]["b"]==revised["heads"]["b"],"foreign influence")
    try:
        guard11e.restore(base,clean["origin"],24,now,*clean["proof"])
    except ValueError:
        pass
    else:
        raise ValueError("old review grant admitted")
    a,b = (grade(r["heads"])[0][0] for r in (clean,fresh))
    return dict(exact=True,changed=sum(x!=y for x,y in zip(a,b,strict=True)),
                switches=sum(x["a"]["passes"]!=y["a"]["passes"] for x,y in zip(old,now,strict=True)))


def one_world(base,seed,setting,world,lesson,folder):
    rows,orders,inventory = lesson
    ask = teacher(seed,world)
    origin = digest([VERSION,base,seed,world,setting,rows,orders])
    def train(mode,**kwargs):
        return course(base,seed,origin,mode,lesson,ask,**kwargs)
    runs,seen = {},inventory.copy()
    for m in MODES:
        schedule,rule = m.split("_")
        plan = match(seed,runs[schedule+"_review"]["events"]) if rule=="matched" else None
        run = train(m,plan=plan)
        require(run["blocked"].isdisjoint(inventory),"constructed question reused")
        seen.update(run["blocked"])
        runs[m] = run
    checks = {s:audit(base,seed,runs[s+"_review"],ask,seen.copy() if s=="make" else seen)
              for s in SCHEDULES}
    panel = exam(seed,seen,VERSION)
    answers = {o:[ask(o,x) for x in panel] for o in ROLES}
    def grade(heads):
        return evaluate(base,heads,panel,answers)
    repairs = {}
    for s in SCHEDULES:
        mode = s+"_review"
        repairs[s] = withdrawal(base,runs[mode],lambda **kw:train(mode,**kw),grade)
    results,records = {},{}
    for mode,run in runs.items():
        events = run["events"]
        scores = [grade(run["states"][n])[1][:3] for n in (8,12,24)]
        tally = Counter(e[o]["passes"] for e in events for o in ROLES)
        applied = sum(e[o]["passes"]*sum(y is not None for y in e[o]["labels"])
                      for e in events for o in ROLES)
        results[mode] = dict(early=scores[0],mid=scores[1],after=scores[2],cost=cost(events,rows),
                             histogram=[tally[j] for j in range(3)],applied=applied)
        records[mode] = dict(events=events,heads=run["heads"],results=scores[-1])
    if folder is not None:
        payload = dict(seed=seed,setting=setting,world=world,base=base,runs=records)
        (folder/f"{seed}-{setting}-{world}.json").write_text(encode(payload),encoding="utf-8")
    return dict(seed=seed,results=results,withdrawal=repairs,audit=checks,record=digest(records))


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
    require(set(row["results"])==set(MODES),"missing comparison")
    for mode,res in row["results"].items():
        for phase in ("early","mid","after"):
            peer11f.check_scores(res[phase])
        work = res["cost"]
        h = res["histogram"]
        s,p = mode.split("_")
        require(len(work)==3 and sum(work)==288 and work[0]<=240 and work[1]<=48 and
                len(h)==3 and sum(h)==48 and work[2]<=(0 if s=="make" else 36) and
                all(type(v) is int and v>=0 for v in work+h+[res["applied"]]),"invalid costs")
        count = h[1]+2*h[2]
        require(5*count-2*(240-work[0])<=res["applied"]<=min(2*work[0],5*count),"invalid dose")
        if p in ("once","twice"):
            k = 1 if p=="once" else 2
            require(h[k]==48 and res["applied"]==k*work[0],"incorrect fixed passes")
        if p=="matched":
            require(h==row["results"][s+"_review"]["histogram"],"unmatched dose")
    for s in SCHEDULES:
        for o in ROLES:
            a,b,gap,regret = row["audit"][s][o]
            require(type(a) is type(b) is int and a>=0 and b>=0 and a+b<=24 and
                    isfinite(gap) and isfinite(regret) and regret>=0,"wrong audit")
        e = row["withdrawal"][s]
        require(e["exact"] is True and 0<=e["changed"]<=512 and 0<=e["switches"]<=16,"bad replay")


def decision(groups):
    require(set(groups)==set(SETTINGS),"missing classroom")
    tests = {}
    passed = {s:{p:True for p in POLICIES if p!="review"} for s in SCHEDULES}
    direct = {s:True for s in SCHEDULES}
    for setting,worlds in groups.items():
        require(set(worlds)==set(WORLDS),"missing worlds")
        tests[setting] = {}
        for world,rows in worlds.items():
            require([r["seed"] for r in rows]==list(SEEDS),"wrong starts")
            for row in rows:
                validate(row)
            tests[setting][world] = {}
            for s in SCHEDULES:
                total = fsum(r["audit"][s][o][2] for r in rows for o in ROLES)
                direct[s] &= total>0
                comparisons = {p:peer11f.compare(rows,s+"_review",s+"_"+p) for p in passed[s]}
                for p,result in comparisons.items():
                    passed[s][p] &= result["passed"]
                tests[setting][world][s] = dict(gain=total,comparisons=comparisons)
    selected = {s:all(passed[s][p] for p in ("once","twice","matched")) for s in SCHEDULES}
    return dict(direct=direct,selection=selected,beats=passed,tests=tests,
                autonomous_release=False,grade_one=False)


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
