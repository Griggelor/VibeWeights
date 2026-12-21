"""Private learning under changing conditions. Only the simulator knows the regime."""
from lesson11d import initial
from lesson11e import forecasts
from lesson11f import ROLES
from trial_joint11d import reserve
from trial_partial11d import update
from trial_rates07 import rng
from vibeweights import (scene11g as scene, retention11h as memory, recheck11h as review,
                         guard11e)
from vibeweights.school10 import digest, require

VERSION = "pt11h-v1"
SETTINGS = ("stable","menu","rule","noise","both","return")
MODES = ("all","short","adaptive","random","blind","once")


def truth(setting,n,o,x):
    require(setting in SETTINGS and o in ROLES and scene.feasible(x),"unknown situation")
    a,b,c,_ = x
    if o=="b":
        return int(a+b-c>0)
    inverted = setting in ("rule","both") and n>=17 or setting=="return" and 17<=n<=24
    return int(5*a-7*b+3*c>0) ^ inverted


def material(seed,setting,inventory,rounds=32,version=VERSION):
    require(setting in SETTINGS and type(rounds) is int and rounds>0,"invalid course")
    r,p,f,z,k = (rng(version,key,seed) for key in ("menu","probe","outage","noise","random"))
    rows,seen = [],inventory.copy()
    for n in range(1,rounds+1):
        axes = (1,2) if setting in ("menu","both") and n>=17 else (2,1)
        group = {}
        for o,axis in zip(ROLES,axes,strict=True):
            pool = [scene.draw(r,axis) for _ in range(32)]
            fresh = [scene.draw(p) for _ in range(2)]
            for x in pool+fresh:
                reserve(seen,x)
            faults = z.sample(range(6),2)
            if setting not in ("noise","both") or not 13<=n<=22:
                faults = []
            group[o] = pool,fresh,f.randrange(5),faults,k.randrange(6)
        rows.append(group)
    return rows,seen


def questions(pool,predict,blocked):
    axis = scene.missing(pool)
    extra = scene.candidates("make",pool,[],axis)
    if axis is not None:
        blocked.update(extra)
    return scene.choose("make",pool,[],axis,predict(pool),predict(extra))[:5]


def consult(points,fresh,slot,faults,random_slot,mode,predict,confirm,withdraw):
    """The first source may be wrong. Only one independently confirmed reply is revealed."""
    inputs = points+fresh
    require(len(points)==5 and len(fresh)==2 and len(set(inputs))==7 and
            all(map(scene.feasible,inputs)) and type(slot) is int and 0<=slot<5,"invalid menu")
    priors = predict(inputs)
    allowed = [i for i in range(len(inputs)) if i!=slot]
    first = [None]*len(inputs)
    for j,i in enumerate(allowed):
        y = confirm(inputs[i])
        require(type(y) is int and y in (0,1),"invalid first answer")
        first[i] = y ^ (j in faults)
    i = allowed[random_slot] if mode=="random" else review.select(priors,first)
    second = None if withdraw else confirm(inputs[i])
    answers = review.resolve(first,i,second)
    if mode=="blind":
        answers = first
    batch = [(x,y) for x,y in zip(points,answers[:5],strict=True) if y is not None]
    error = None if None in answers[5:] else review.assess(priors[5:],answers[5:])
    event = dict(points=points,first=first,index=i,second=second,error=error)
    return event,batch


def portfolio(rows,events,o,start,mode):
    """Build the active paired checks from the transcript, excluding disputed pairs."""
    xs,ys = [],[]
    for n in range(start,len(events)):
        e = events[n][o]
        if e["error"] is None:
            continue
        answers = e["first"]
        if mode!="blind" and e["index"]>=5:
            answers = review.resolve(answers,e["index"],e["second"])
        xs.extend(rows[n][o][1])
        ys.extend(answers[5:])
    return xs,ys


def options(base,head,batch,passes):
    """The host funds a finite comparison. The learner has no maximum pass count."""
    require(type(passes) is int and passes>=1,"missing funded practice")
    states = [head]
    for _ in range(passes):
        states.append(update(base,states[-1],batch))
    return states


def course(base,seed,origin,mode,rows,confirm,*,resume=None,withdraw=False,passes=2):
    require(mode in MODES and (not withdraw or mode=="adaptive" and len(rows)>=18),"invalid course")
    token = digest([origin,mode,passes])
    if resume is None:
        heads,events = initial(base,seed),[]
    else:
        prefix,proof = resume
        heads = guard11e.restore(base,token,16,prefix,*proof)
        events = prefix.copy()
    trackers = {o:memory.Tracker() for o in ROLES}
    for e in events:
        for o in ROLES:
            trackers[o].push(e[o]["error"])
    states,trials,checkpoint,blocked = [heads],[],resume,set()
    for n in range(len(events)+1,len(rows)+1):
        def predict(o):
            return lambda xs:forecasts(base,heads[o],xs)
        group = rows[n-1]
        selected = {o:questions(group[o][0],predict(o),blocked) for o in ROLES}
        event,choices,future = {},{},{}
        for o in ROLES:
            _,fresh,slot,faults,random_slot = group[o]
            item,batch = consult(selected[o],fresh,slot,faults,random_slot,mode,predict(o),
                                 lambda x:confirm(n,o,x),withdraw and n==18 and o=="a")
            left = trackers[o].push(item["error"])
            if mode in ("all","once"):
                left = 0
            elif mode=="short":
                left = max(0,n-3)
            event[o] = item
            xs,ys = portfolio(rows,events+[event],o,left,mode)
            candidates = options(base,heads[o],batch,passes)
            chosen = 1 if mode=="once" or not ys else memory.pick(
                [review.assess(forecasts(base,h,xs),ys) for h in candidates])
            item.update(start=left,passes=chosen)
            choices[o] = candidates
            future[o] = candidates[chosen]
        heads = future
        states.append(heads)
        events.append(event)
        if mode=="adaptive":
            trials.append(choices)
        if n==16:
            checkpoint = (events.copy(),guard11e.seal(base,token,n,heads,events))
    proof = guard11e.seal(base,token,len(events),heads,events)
    return dict(origin=token,events=events,heads=heads,states=states,checkpoint=checkpoint,
                proof=proof,trials=trials,blocked=blocked)
