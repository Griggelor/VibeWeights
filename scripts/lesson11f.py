"""Questions cross the boundary. Scores, labels and model state stay local."""
from copy import deepcopy

from lesson11d import initial
from lesson11e import forecasts, raw
from trial_partial11d import update
from trial_rates07 import rng
from vibeweights import guard11e, inbox11f, questions11f
from vibeweights.school10 import digest, require

VERSION = "pt11f-v1"
ROLES = ("a","b")
PAIRS = (("a","b"),("b","a"))
MODES = ("solo","random","uncertain","confident","diverse","union")
WORLDS = ("near","far","unrelated")


def material(seed,version=VERSION):
    r = rng(version,"menu",seed)
    return [{o:[raw(r) for _ in range(32)] for o in ROLES} for _ in range(24)]


def selected(group,event,o):
    other = inbox11f.OTHER[o]
    pool = group[o]+[group[other][i] for i in event[other]["offer"]]
    return [pool[i] for i in event[o]["chosen"]]


def senders(mode,group,own):
    if mode in ("solo","union"):
        return {o:list(range(32 if mode=="union" else 0)) for o in ROLES}
    return {o:questions11f.offer(mode,group[o],own[o]) for o in ROLES}


def exchange(context,n,group,offers,full=False,check=False):
    """Classroom host resolves opaque indices against an authoritative pool."""
    incoming = {}
    refused = 0
    for o,peer in PAIRS:
        ids = offers[peer]
        if full:
            require(ids==[] or ids==list(range(32)), "bad pool control")
            incoming[o] = [group[peer][i] for i in ids]
        else:
            proof = inbox11f.send(context,n,peer,group[peer],ids)
            args = context,n,o,group[peer],*proof
            incoming[o] = inbox11f.receive(*args)
            if check:
                checks = inbox11f.probe(*args)
                require(len(checks)==12 and all(checks.values()),"bad receipt")
                refused += len(checks)
    return incoming,refused


def advance(base,heads,group,ask,mode,context,n,withdraw=None,check=False,policy=None):
    own = {o:forecasts(base,heads[o],group[o]) for o in ROLES}
    offers = senders(mode,group,own) if policy is None else policy(group,own)
    incoming,checks = exchange(context,n,group,offers,mode in ("solo","union"),check)
    event = {}
    for o in ROLES:
        extra = forecasts(base,heads[o],incoming[o])
        chosen = questions11f.accept(group[o],own[o],incoming[o],extra)
        event[o] = dict(offer=offers[o],chosen=chosen)
    # Both selections are immutable before the first label is requested.
    for o in ROLES:
        points = selected(group,event,o)
        event[o]["labels"] = [None if (n,o,x)==withdraw else ask(o,x) for x in points]
    return teach(base,heads,group,event),event,checks


def teach(base,heads,group,event):
    next_heads = {}
    for o in ROLES:
        pairs = list(zip(selected(group,event,o),event[o]["labels"],strict=True))
        require(len(pairs)==8 and all(y is None or (type(y) is int and y in (0,1))
                                      for _,y in pairs),"bad own answer")
        next_heads[o] = update(base,heads[o],[(x,y) for x,y in pairs if y is not None])
    return next_heads


def course(base,seed,world,mode,groups,ask,*,resume=None,withdraw=None,inspect=False):
    require(mode in MODES and len(groups)==24 and world in WORLDS,"bad course")
    origin = digest([VERSION,seed,world,mode,base,groups])
    if resume is None:
        heads,events = initial(base,seed),[]
    else:
        events,proof = resume
        events = deepcopy(events)
        heads = guard11e.restore(base,origin,8,events,*proof)
    stamp = digest([origin,events])
    checks = 0
    checkpoint = resume
    for n in range(len(events)+1,25):
        heads,event,tests = advance(base,heads,groups[n-1],ask,mode,stamp,n,withdraw,
                                    check=inspect and n==9)
        events.append(event)
        checks += tests
        stamp = digest([stamp,event])
        if n==8:
            proof = guard11e.seal(base,origin,n,heads,events)
            checkpoint = (events.copy(),proof)
            heads = guard11e.restore(base,origin,n,events,*proof)
            stamp = digest([origin,events])
    missing = sum(y is None for ev in events for o in ROLES for y in ev[o]["labels"])
    require(missing==int(withdraw is not None),"incorrect withdrawal")
    proof = guard11e.seal(base,origin,24,heads,events)
    final = guard11e.restore(base,origin,24,events,*proof)
    return dict(events=events,heads=final,checkpoint=checkpoint,origin=origin,
                proof=proof,checks=checks)


def withdraw_one(base,seed,world,groups,ask,clean):
    """Separate removing one confirmed answer from revising its descendants."""
    events = clean["events"]
    hit = next(((n,j) for n in range(8,24) for j,i in enumerate(events[n]["a"]["chosen"])
                if i>=32),None)
    if hit is None:
        return None
    n,j = hit
    key = n+1,"a",selected(groups[n],events[n],"a")[j]
    start = clean["checkpoint"]
    args = base,seed,world,"uncertain",groups,ask
    confirmed = course(*args,resume=start)
    revised = course(*args,resume=start,withdraw=key)
    fresh = course(*args,withdraw=key)
    require(confirmed["proof"]==clean["proof"] and revised==fresh, "checkpoint replay differs")
    try:
        guard11e.restore(base,clean["origin"],24,revised["events"],*clean["proof"])
    except ValueError:
        pass
    else:
        raise ValueError("stale authorization")
    frozen = deepcopy(events)
    frozen[n]["a"]["labels"][j] = None
    fixed = guard11e.restore(base,clean["origin"],8,start[0],*start[1])
    for i in range(8,24):
        fixed = teach(base,fixed,groups[i],frozen[i])
    require(digest(fixed["b"])==digest(clean["heads"]["b"]), "fixed partner changed")
    changes = {}
    for o in ROLES:
        changed = [i for i in range(24) if selected(groups[i],events[i],o)!=
                   selected(groups[i],revised["events"][i],o)]
        offers = [i for i in range(24) if events[i][o]["offer"]!=revised["events"][i][o]["offer"]]
        require(all(i>n for i in changed+offers),"intervention traveled backwards")
        changes[o] = [len(offers),len(changed),digest(clean["heads"][o])!=digest(revised["heads"][o])]
    return fixed,revised["heads"],dict(round=n+1,changes=changes,exact=True)
