"""D5. Use peer examples only on a subspace supported by paired evidence."""
from copy import deepcopy
import json
import math
from pathlib import Path
import tempfile

from lesson11d import initial, OWNERS, teach, WORLDS
from preschool_course11 import freeze
from stories11d import truth
from trial_joint11d import parent, reserve, ROOT
from trial_pt11c import follow
from trial_rates07 import examples, rng, step
from trial_school10 import probability
from vibeweights.joint11d import decision as validate_prior
from vibeweights.local11c import local, project
from vibeweights.school10 import digest, encode, require

SEEDS = tuple(range(721,737))
MODES = ("repeat","joint","to_a","to_b","free")
VERSION = "pt11d5-v1"


def circle(axis, angle):
    coords = [math.cos(angle),math.sin(angle)]
    coords.insert(axis,0.)
    return tuple(coords)+(1.,)


def probes(seed):
    r = rng(VERSION,"probe",seed)
    result = []
    for axis in range(3):
        start = r.uniform(0.,2*math.pi)
        result.append([circle(axis,start+i*math.pi/8) for i in range(8)])
    return result


def detect(labels):
    """Infer an axis and polarity solely from two binary response sequences."""
    require(len(labels)==3, "missing plane")
    options = []
    for axis, pair in enumerate(labels):
        require(set(pair)==set(OWNERS), "missing observer")
        for ys in pair.values():
            require(len(ys)==8 and all(type(y) is int and y in (0,1) for y in ys), "missing label")
        if any(len(set(ys))!=2 for ys in pair.values()):
            continue
        differences = sum(a!=b for a,b in zip(pair["a"],pair["b"],strict=True))
        if differences in (0,8):
            options.append((axis,differences==8))
    return options[0] if len(options)==1 else None


def schedule(seed, relation, count=4):
    r = rng(VERSION,"offer",seed)
    result = []
    for _ in range(21):
        group = {}
        for owner in OWNERS:
            raw = [tuple(r.uniform(-1,1) for _ in range(3))+(1.,) for _ in range(32)]
            plane = []
            if relation is not None:
                axis = relation[0]
                plane = [x[:axis]+(0.,)+x[axis+1:] for x in raw[:4*count]]
            group[owner] = (raw,plane)
        result.append(group)
    return result


def update(base,pair,batch):
    view = local(base,*pair)
    for x,y in batch:
        step(view,"switch",(x,y),1.,1.)
        head = view["heads"]["switch"]
        pair = (head,project(base,view))
        view = local(base,*pair)
    return pair


def choose(view, rows, size):
    ranked = sorted(range(len(rows)),key=lambda i:abs(probability(view,"switch",rows[i])-.5))
    return [rows[i] for i in sorted(ranked[:size])]


def learn(base, start, menus, relation, mode, teacher, count=4):
    require(mode in MODES and len(menus)==21 and count in (2,4), "incomplete course")
    state, forwarded, selections = deepcopy(start), [], []
    work = dict(forwards=0,labels=0,updates=0)
    for groups in menus:
        selected, labeled = {}, {}
        free = mode=="free" or relation is None
        for o in OWNERS:
            raw,plane = groups[o]
            require(len(raw)==32 and (free or len(plane)==4*count), "wrong offer")
            view = local(base,*state[o])
            selected[o] = (choose(view,raw,8) if free else
                           choose(view,plane,count)+choose(view,raw[4*count:],8-count))
            work["forwards"] += 32
        for o in OWNERS:
            labeled[o] = [(x,teacher(o,x)) for x in selected[o]]
            work["labels"] += len(labeled[o])
            require(all(type(y) is int and y in (0,1) for _,y in labeled[o]), "invalid response")
        selections.append(selected)
        for o,peer in (("a","b"),("b","a")):
            own = labeled[o]
            incoming = own[:count]
            if not free and mode in ("joint","to_"+o):
                axis, inverse = relation
                incoming = [(x, y ^ int(inverse)) for x,y in labeled[peer][:count]]
                require(all(x[axis]==0 for x,_ in incoming), "outside supported plane")
                forwarded.extend((o,x,y) for x,y in incoming)
            batch = [sample for pair in zip(own[:count],incoming,strict=True) for sample in pair]+own[count:]
            state[o] = update(base,state[o],batch)
            work["updates"] += len(batch)
    require(work==dict(forwards=1344,labels=336,updates=42*(8+count)), "budget mismatch")
    return json.loads(encode(state)), forwarded, digest(selections)


def prepare(base,seed,world,inventory):
    stamp = digest(base)
    blocked = inventory.copy()
    samples = probes(seed)
    teacher = lambda o,x:teach(world,o,x)
    observations = []
    heads = initial(base,seed)
    for group in samples:
        for x in group:
            reserve(blocked,x)
        pair = {o:[teacher(o,x) for x in group] for o in OWNERS}
        observations.append(pair)
        heads = {o:update(base,heads[o],zip(group,pair[o],strict=True)) for o in OWNERS}
    relation = detect(observations)
    menus = schedule(seed,relation)
    for group in menus:
        for raw,plane in group.values():
            for x in raw+plane:
                reserve(blocked,x)
    models = {k:learn(base,heads,menus,relation,k,teacher) for k in MODES}
    practice = []
    for n in range(96):
        subject = ("old_a","old_b")[n%2]
        for x,y in examples(subject,f"{VERSION}-old-{n}",8,seed):
            reserve(blocked,tuple(x))
            practice.append((subject,(x,y)))
    future,_ = follow(base,None,.1,practice)
    require(stamp==digest(base),"core write")
    return base,future,models,blocked,relation,samples,observations


def counterexample(samples,labels,relation):
    """Construct an alternative B on a narrow cone missed by all paired probes."""
    if relation is None:
        return None
    axis,inverse = relation
    center = tuple(a+b for a,b in zip(samples[axis][0][:3],samples[axis][1][:3]))
    direction = [v/math.hypot(*center) for v in center]
    point = tuple(direction)+(1.,)
    def alternative(x,normal):
        inside = sum(a*b for a,b in zip(direction,x[:3])) > math.cos(math.pi/32)
        return normal ^ int(inside and x[axis]==0)
    modified = deepcopy(labels)
    for i,group in enumerate(samples):
        modified[i]["b"] = [alternative(x,y) for x,y in zip(group,labels[i]["b"],strict=True)]
    y = int(truth("a",point[:3],"near")) ^ int(inverse)
    return modified==labels and detect(modified)==relation and alternative(point,y)!=y


def assess(seed,world,frozen):
    base,future,models,used,relation,samples,observations = frozen
    blocked,results = used.copy(),{}
    for phase,core in (("after",base),("fresh",future)):
        r = rng(VERSION,"exam",seed,phase)
        inputs = [tuple(r.uniform(-1,1) for _ in range(3))+(1.,) for _ in range(512)]
        for x in inputs:
            reserve(blocked,x)
        results[phase] = {}
        for mode,(heads,_,_) in models.items():
            correct = []
            for o in OWNERS:
                view = local(core,*heads[o])
                correct.append([(probability(view,"switch",x)>=.5)==truth(o,x[:3],world) for x in inputs])
            results[phase][mode] = [sum(correct[0]),sum(correct[1]),
                                    sum(a and b for a,b in zip(*correct,strict=True))]
    audit = {k:[len(sent),sum(truth(o,x[:3],world)!=y for o,x,y in sent)]
             for k,(_,sent,_) in models.items()}
    return dict(seed=seed,relation=relation,scores=results,audit=audit,
                selections={k:v[2] for k,v in models.items()},
                counterexample=counterexample(samples,observations,relation))


def decision(worlds):
    require(set(worlds)==set(WORLDS),"missing world")
    reports = {}
    for world,rows in worlds.items():
        require([r["seed"] for r in rows]==list(SEEDS),"wrong starts")
        for row in rows:
            require(set(row["audit"])==set(row["selections"])==set(MODES), "missing controls")
            relation = row["relation"]
            if relation is not None:
                axis,inverse = relation
                require(type(axis) is int and axis in range(3) and type(inverse) is bool
                        and row["counterexample"] is True, "unsupported relation")
            else:
                require(row["counterexample"] is None and len(set(row["selections"].values()))==1
                        and all(len({tuple(z) for z in row["scores"][p].values()})==1
                                for p in ("after","fresh")), "fallback mismatch")
            for key,(n,wrong) in row["audit"].items():
                expected = 0 if relation is None or key in ("free","repeat") else 168 if key=="joint" else 84
                require(n==expected and type(wrong) is int and 0<=wrong<=n, "invalid audit")
            for phase in ("after","fresh"):
                values = row["scores"][phase]
                require(set(values)==set(MODES), "missing arm")
                for a,b,both in values.values():
                    require(all(type(v) is int and v in range(513) for v in (a,b,both))
                            and max(0,a+b-512)<=both<=min(a,b), "invalid results")
                require(values["repeat"][0]==values["to_b"][0] and
                        values["repeat"][1]==values["to_a"][1], "one-way leak")
        comparisons = {}
        for arm in ("repeat","free","to_a","to_b"):
            def diff(phase):
                return [r["scores"][phase]["joint"][2]-r["scores"][phase][arm][2] for r in rows]
            d = diff("after")
            comparisons[arm] = dict(delta=sum(d),wins=sum(v>0 for v in d),ties=d.count(0),
                                    fresh_delta=sum(diff("fresh")))
        reports[world] = comparisons
    # A missing relation mandates abstention. Report the stricter all-start
    # coverage diagnostic separately from the error count on actual transfers.
    covered = {w:sum(r["relation"] is not None for r in rows) for w,rows in worlds.items()}
    complete = all(n==len(SEEDS) for n in covered.values())
    clear = all(covered.values()) and all(wrong==0 for rows in worlds.values()
             for row in rows for n,wrong in row["audit"].values())
    def passes(arm):
        return clear and all(x[arm]["delta"]>0 and x[arm]["wins"]>=9 and x[arm]["fresh_delta"]>0
                             for x in reports.values())
    return dict(comparisons=reports,verified=clear,covered=covered,complete=complete,
                strict_repeat_pass=complete and passes("repeat"),
                repeat_pass=passes("repeat"),free_pass=passes("free"),
                both_directions=clear and all(x[k]["delta"]>0 for x in reports.values()
                                               for k in ("to_a","to_b")),
                autonomous_release=False,grade_one=False)


def aggregate(worlds):
    prior = json.loads((ROOT/"docs/evidence/pt11/joint11d.json").read_text(encoding="utf-8"))
    require(parent()==prior["parent"] and validate_prior(prior)==prior["decision"], "stale source")
    return dict(protocol=VERSION,parent=digest(prior),worlds=worlds,decision=decision(worlds))


def run(folder):
    parent()
    frozen = {}
    for seed in SEEDS:
        states,_,inv = freeze(folder,seed)
        for w in WORLDS:
            frozen[seed,w] = prepare(states["spaced96"],seed,w,inv)
    return aggregate({w:[assess(s,w,frozen[s,w]) for s in SEEDS] for w in WORLDS})


if __name__=="__main__":
    with tempfile.TemporaryDirectory() as tmp:
        print(encode(run(Path(tmp))))
