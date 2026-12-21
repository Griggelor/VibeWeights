"""Variable-width private addends. Curriculum budgets do not bound their shape."""
from math import fsum

from lesson11d import initial
from lesson11h import ROLES, memory, review, guard11e, scene
from trial_joint11d import reserve
from trial_partial11d import update
from trial_rates07 import forward, rng
from vibeweights import sprout11h as radial
from vibeweights.local11c import local
from vibeweights.school10 import digest, require

VERSION = "pt11h6-v1"
SETTINGS = ("linear","xor","turn")
MODES = ("plain","limited","open","forced")
RADII = (.35,.8)


def material(seed,inventory,rounds=40):
    require(type(rounds) is int and rounds>0,"invalid lesson budget")
    menu,probe,slots = (rng(VERSION,key,seed) for key in ("menu","probe","outage"))
    rows,seen = [],inventory.copy()
    for _ in range(rounds):
        group = {}
        for o in ROLES:
            xs = [scene.draw(menu) for _ in range(5)]
            tests = [scene.draw(probe) for _ in range(2)]
            for x in xs+tests:
                reserve(seen,x)
            group[o] = xs,tests,slots.randrange(5)
        rows.append(group)
    return rows,seen


def truth(setting,n,o,x):
    require(setting in SETTINGS and o in ROLES and scene.feasible(x),"unknown classroom")
    a,b,c,_ = x
    if setting=="xor" or setting=="turn" and n>=17:
        return int((a*b if o=="a" else b*c)>0)
    return int(5*a-7*b+3*c>0 if o=="a" else a+b-c>0)


def anchors(base,pair,xs):
    view = local(base,*pair)
    weights = pair[0]
    def logit(x):
        hidden,_ = forward(view,"switch",x)
        return fsum(w*v for w,v in zip(weights,hidden+[1.],strict=True))
    return [(x,logit(x)) for x in xs]


def predict(base,state,xs):
    pair,units = state
    return radial.probabilities(units,anchors(base,pair,xs))


def proposals(base,state,batch,mode,radii=RADII):
    """The four arms fund different candidate sets on the same paid lesson."""
    require(mode in MODES and radii,"unknown comparison")
    pair,units = state
    if mode!="forced":
        yield 0,state
        first = update(base,pair,batch)
        yield 1,(first,units)
        yield 2,(update(base,first,batch),units)
    if mode=="plain":
        return
    xs = [x for x,_ in batch]
    paid = [(x,z,y) for (x,z),(_,y) in zip(anchors(base,pair,xs),batch,strict=True)]
    if mode!="forced":
        yield 3,(pair,radial.fit(units,paid))
    if mode=="limited" and len(units)>=4:
        return
    for k,radius in enumerate(radii,4):
        neutral = radial.grow(units,paid,radius)
        yield k,(pair,radial.fit(neutral,paid))


def choose(base,candidates,xs,ys):
    """Score only the current head's active checks. Reuse shared anchor predictions."""
    cache = {}
    scores,choices = [],[]
    for k,(pair,units) in candidates:
        key = tuple(map(tuple,pair))
        if key not in cache:
            cache[key] = anchors(base,pair,xs)
        scores.append(review.assess(radial.probabilities(units,cache[key]),ys))
        choices.append((k,(pair,units)))
    # Candidate identifiers need not be consecutive (forced starts at index four).
    loss = [round(s,12) for s in scores]
    i = min(range(len(choices)),key=lambda i:(loss[i],choices[i][0]!=1,choices[i][0]))
    return choices[i]


def split(heads):
    return ({o:heads[o][0] for o in ROLES},{o:heads[o][1] for o in ROLES})


def seal(base,token,events,heads):
    """Bind the entire private extension by role in addition to the prior PT11A guard."""
    pairs,units = split(heads)
    context = digest([token,units])
    return events.copy(),units,guard11e.seal(base,context,len(events),pairs,events)


def restore(base,token,revision,saved):
    events,units,proof = saved
    require(set(units)==set(ROLES),"incomplete private state")
    pairs = guard11e.restore(base,digest([token,units]),revision,events,*proof)
    heads = {}
    for o in ROLES:
        neurons = tuple((tuple(c),r,w) for c,r,w in units[o])
        radial.probabilities(neurons,[])
        require(len(neurons)==events[-1][o]["width"] and all(len(c)==4 for c,_,_ in neurons),
                "inconsistent classroom adapter")
        heads[o] = tuple(pairs[o]),neurons
    return events.copy(),heads


def course(base,seed,origin,mode,rows,confirm,*,resume=None,withdraw=False,radii=RADII):
    require(mode in MODES and (not withdraw or mode=="open" and len(rows)>=18),"invalid course")
    token = digest([origin,mode,radii])
    if resume is None:
        heads = {o:(pair,()) for o,pair in initial(base,seed).items()}
        events = []
    else:
        events,heads = restore(base,token,16,resume)
    states,checkpoint = [heads],resume
    trackers = {o:memory.Tracker() for o in ROLES}
    bank = {o:[] for o in ROLES}
    for group,e in zip(rows[:len(events)],events,strict=True):
        for o in ROLES:
            trackers[o].push(e[o]["error"])
            bank[o].extend(zip(group[o][1],e[o]["probe"],strict=True))
    for n in range(len(events)+1,len(rows)+1):
        event,future = {},{}
        for o in ROLES:
            pool,tests,slot = rows[n-1][o]
            missing = {slot}
            if withdraw and n==18 and o=="a":
                missing.add(1 if slot==0 else 0)
            labels = [confirm(n,o,x) if i not in missing else None for i,x in enumerate(pool)]
            paid = [(x,y) for x,y in zip(pool,labels,strict=True) if y is not None]
            priors = predict(base,heads[o],tests)
            answers = [confirm(n,o,x) for x in tests]
            require(len(paid)==len(pool)-len(missing) and all(type(y) is int and y in (0,1)
                    for y in answers+[v for _,v in paid]),"bad confirmation")
            error = review.assess(priors,answers)
            start = trackers[o].push(error)
            bank[o].extend(zip(tests,answers,strict=True))
            xs,ys = zip(*bank[o][2*start:],strict=True)
            k,state = choose(base,proposals(base,heads[o],paid,mode,radii),xs,ys)
            future[o] = state
            event[o] = dict(labels=labels,probe=answers,pick=k,start=start,
                            width=len(state[1]),error=error)
        heads = future
        states.append(heads)
        events.append(event)
        if n==16:
            checkpoint = seal(base,token,events,heads)
    return dict(origin=token,events=events,heads=heads,states=states,checkpoint=checkpoint,
                saved=seal(base,token,events,heads))
