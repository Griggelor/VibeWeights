"""Private residual experts, conditioned on an observed numeric range.

The parent is always an existing operator. The exported model has no learning
history, validation answers or source callback. A new task has its own branch.
"""
from dataclasses import asdict, dataclass
import json
from uuid import uuid4

from . import explore12 as e


def _integer(x,minimum=1):
    if type(x) is not int or x<minimum or x>=10**12:
        raise ValueError('bad coordinate')
    return x


def pair(x):
    if type(x) not in (tuple,list) or len(x)!=2:
        raise ValueError('expected two inputs')
    return tuple(map(_integer,x))


def axis_pair(axis,v,s):
    return (s,v) if axis else (v,s)


def parent_value(parent,x):
    return int(e.infer(parent,tuple(map(str,pair(x)))))


@dataclass(frozen=True)
class Patch:
    axis: int
    mode: str
    weight: int
    low: int
    high: int

    def __post_init__(self):
        if (type(self.axis) is not int or self.axis not in (0,1) or
                self.mode not in ('flat','rate','bulk') or type(self.weight) is not int
                or not 0<abs(self.weight)<=10**12 or _integer(self.low)>_integer(self.high)):
            raise ValueError('bad patch')

    def delta(self,x):
        v = x[self.axis]
        if v<self.low or v>self.high:
            return 0
        multiplier = v//self.low if self.mode=='bulk' else 1
        return self.weight*multiplier*(1 if self.mode=='flat' else x[1-self.axis])


@dataclass(frozen=True)
class Model:
    parent_id: str
    protected: int
    reach: int
    expert: Patch | None = None

    def __post_init__(self):
        if (type(self.parent_id) is not str or len(self.parent_id)!=64 or
                any(c not in '0123456789abcdef' for c in self.parent_id)
                or _integer(self.protected)>_integer(self.reach)):
            raise ValueError('invalid state')
        if self.expert is not None and (not isinstance(self.expert,Patch) or
                self.expert.low<=self.protected or self.expert.high>self.reach):
            raise ValueError('invalid scope')

    def correction(self,x):
        x = pair(x)
        if self.expert is None or max(x)>self.reach:
            return 0
        return self.expert.delta(x)

    def predict(self,parent,x):
        if e.digest(parent)!=self.parent_id:
            raise ValueError('changed parent')
        return parent_value(parent,x)+self.correction(x)

    def dump(self):
        data = asdict(self)
        return e.encode(dict(version=1,model=data,checksum=e.digest(data)))

    @classmethod
    def load(cls,raw,parent):
        parent_value(parent,(2,6))
        obj = json.loads(raw)
        if (type(obj) is not dict or set(obj)!={'model','checksum','version'} or
                type(obj['version']) is not int or obj['version']!=1
                or obj['checksum']!=e.digest(obj['model']) or type(obj['model']) is not dict):
            raise ValueError('inconsistent checkpoint')
        data = obj['model']
        try:
            if data['expert'] is not None:
                data['expert'] = Patch(**data['expert'])
            out = cls(**data)
        except (KeyError,TypeError) as err:
            raise ValueError('invalid fields') from err
        if out.dump()!=raw or out.parent_id!=e.digest(parent):
            raise ValueError('checkpoint mismatch')
        return out


def _observations(history,axis,floor):
    return sorted((x[axis],x[1-axis],y) for x,y in history if x[axis]>floor)


def _bulk_bounds(obs,floor,weight):
    low,high = floor+1,max(v for v,_,_ in obs)
    for v,s,y in obs:
        q,r = divmod(y,s*weight)
        if r or q<0:
            return None
        low = max(low,v//(q+1)+1)
        if q:
            high = min(high,v//q)
    return (low,high) if low<=high else None


def _proposals(obs,axis,floor,limit):
    positive = [(v,s,y) for v,s,y in obs if y]
    if not positive:
        return
    lo = min(v for v,_,_ in positive)
    hi = max(v for v,_,_ in positive)
    left = max([floor]+[v for v,_,_ in obs if v<lo])
    right = min([limit+1]+[v for v,_,_ in obs if v>hi])
    low = (lo+left+1)//2
    high = limit if right>limit else (hi+right-1)//2
    for mode in ('flat','rate'):
        _,s,y = positive[0]
        k = y if mode=='flat' else y//s
        if not 0<abs(k)<=10**12:
            continue
        model = Patch(axis,mode,k,low,high)
        if all(model.delta(axis_pair(axis,v,z))==r for v,z,r in obs):
            yield model
    ratios = [y//s for v,s,y in positive if y%s==0]
    if len(ratios)!=len(positive) or len(set(ratios))<2:
        return
    # Candidate weights from common divisors of measured per-unit errors.
    from math import gcd
    common = gcd(*ratios)
    for k in sorted({common,1,*(abs(r) for r in ratios if common%r==0)}):
        if k>10**12:
            continue
        w = k if ratios[0]>0 else -k
        bounds = _bulk_bounds(obs,floor,w)
        if bounds:
            yield Patch(axis,'bulk',w,sum(bounds)//2,limit)


def _consensus(obs,axis,floor,limit):
    # A bad observation need not invalidate unrelated evidence. Form independent
    # candidate groups by exact equality and by per-unit effect, then score against
    # the complete unfiltered history. No labels or expected error positions.
    if not obs:
        return
    groups = {}
    zeros = []
    for v,z,y in obs:
        if not y:
            zeros.append((v,z,y))
            continue
        groups.setdefault(('flat',y),[]).append((v,z,y))
        if y%z==0:
            groups.setdefault(('rate',y//z),[]).append((v,z,y))
    for (mode,w),points in groups.items():
        if len(points)<2 or abs(w)>10**12:
            continue
        start,end = points[0][0],points[-1][0]
        left = max([floor]+[v for v,_,_ in zeros if v<start])
        right = min([limit+1]+[v for v,_,_ in zeros if v>end])
        # Under conflicting evidence round toward the observed correction, not
        # toward the previously correct side of the bracket.
        yield Patch(axis,mode,w,(left+start+2)//2,limit if right>limit else (end+right-1)//2)
    # A floor division by a period produces intervals for that period.
    # Sweep those intervals; no loop proportional to the numeric range.
    weights = {w for mode,w in groups if mode=='rate'}
    for w in weights:
        if abs(w)>10**12:
            continue
        intervals = []
        for v,z,y in obs:
            q,r = divmod(y,w*z)
            if r or q<0:
                continue
            lo,hi = max(floor+1,v//(q+1)+1),v//q if q else limit
            if lo<=hi:
                intervals.append((lo,hi,q))
        for lo in sorted({v for v,_,_ in intervals}):
            overlap = [(hi,q) for a,hi,q in intervals if a<=lo<=hi]
            if len({q for _,q in overlap if q})>=2:
                high = min(hi for hi,_ in overlap)
                yield Patch(axis,'bulk',w,(lo+high)//2,limit)


def fit(history,floor,limit):
    """Require independent support and a bounded fraction of unexplained observations."""
    nonzero = sum(y!=0 for x,y in history)
    if nonzero<2:
        return None
    ranked = []
    for axis in (0,1):
        obs = _observations(history,axis,floor)
        if sum(y!=0 for _,_,y in obs)<2:
            continue
        candidates = set(_proposals(obs,axis,floor,limit))
        if not candidates:
            candidates.update(_consensus(obs,axis,floor,limit))
        for m in candidates:
            hits = [(x,y) for x,y in history if y and m.delta(x)==y]
            errors = sum(m.delta(x)!=y for x,y in history)
            if (errors>max(1,len(history)//5) or len(hits)<(3 if errors else 2) or
                    len({x[1-axis] for x,y in hits})<2 or len({x[axis] for x,y in hits})<2):
                continue
            ranked.append(((errors,-len(hits),m.mode=='bulk',abs(m.weight),m.low,m.high,axis,m.mode,m.weight),m))
    return min(ranked,key=lambda p:p[0])[1] if ranked else None


def _free(axis,v,preferred,blocked):
    for j in range(4):
        x = axis_pair(axis,v,2+(preferred-2+j)%4)
        if x not in blocked:
            return x
    return None


def choose(limit,history,blocked,*,floor=32,focus=True):
    """Probe unexplored ranges, then spend remaining observations on boundaries."""
    rows = [_observations(history,i,5 if limit<=floor else floor) for i in (0,1)]
    options = []
    def add(score,i,v,pref):
        if 6<=v<=limit:
            p = _free(i,v,pref,blocked)
            if p is not None:
                options.append((score,p))
    for i,obs in enumerate(rows):
        pref = 2+len(obs)%4
        points = {v for v,_,_ in obs}
        positives = [(v,s,y) for v,s,y in obs if y]
        if limit not in points:
            add((7 if positives else 3,0,-len(obs)),i,limit,pref)
        edges = sorted({6 if limit<=floor else floor,limit,*points})
        for a,b in zip(edges,edges[1:]):
            if b-a>1:
                add((2,b-a,-len(obs)),i,(a+b)//2,pref)
        if positives:
            isolated = {v for v,_,_ in positives if (v-1 in points or v+1 in points)
                        and not any(abs(v-w)==1 for w,_,_ in positives)}
            if isolated:
                positives = [p for p in positives if p[0] not in isolated]
        if positives:
            lo,hi = positives[0][0],positives[-1][0]
            left = max([floor]+[v for v in points if v<lo])
            right = min([limit+1]+[v for v in points if v>hi])
            if len(positives)==1 and not ({lo-1,lo+1}&points):
                add((5,0,0),i,lo-1 if lo==limit else lo+1,2+(positives[0][1]-1)%4)
            if focus:
                for a,b in ((left,lo),(hi,right)):
                    if b-a>1 and b<=limit:
                        add((4,b-a,0),i,(a+b)//2,pref)
    if focus and any(y for x,y in history):
        m = fit(history,floor,limit)
        if m and m.mode=='bulk':
            bounds = _bulk_bounds(rows[m.axis],floor,m.weight)
            if bounds and bounds[0]<bounds[1]:
                add((6,0,0),m.axis,sum(bounds)//2,3)
    if options:
        return max(options)[1]
    for v in range(limit,5,-1):
        for i in (0,1):
            p = _free(i,v,2,blocked)
            if p:
                return p
    raise ValueError('no probes remain')


def _checks(candidate,history,blocked,limit):
    """Two fresh arguments. Recheck a changed prediction and its surroundings."""
    m = candidate.expert
    def locate(i,start,stop):
        for v in range(start,stop-1,-1):
            p = _free(i,v,5,blocked)
            if p is not None:
                blocked.add(p)
                return p
        raise ValueError('no independent check')
    if m is None:
        return [locate(i,limit,6) for i in (0,1)]
    support = [x[m.axis] for x,y in history if y and m.delta(x)==y]
    mid = limit if m.high==limit else max(support)
    try:
        first = locate(m.axis,mid,m.low)
    except ValueError:
        first = locate(m.axis,m.high,mid+1)
    if m.high<limit:
        second = locate(m.axis,limit,m.high+1)
    else:
        second = locate(m.axis,m.low-1,6)
    return [first,second]


def bounded_proposal(model,history):
    """Apply a candidate only inside observed numerical support, and test its largest gap."""
    m = model.expert
    if not m:
        return model
    hits = sorted({x[m.axis] for x,y in history if y and m.delta(x)==y})
    low = m.low if m.mode=='bulk' else min(hits)
    expert = Patch(m.axis,m.mode,m.weight,low,max(hits))
    return Model(model.parent_id,model.protected,model.reach,expert)


def gap_checks(candidate,history,blocked,limit):
    m = candidate.expert
    fallback = _checks(candidate,history,blocked.copy(),limit)
    if not m:
        return fallback
    points = sorted({m.low,m.high,*(x[m.axis] for x,y in history if m.delta(x))})
    gaps = sorted(((b-a,(a+b)//2) for a,b in zip(points,points[1:])),reverse=True)
    for width,v in gaps:
        if width<=1:
            break
        probe = _free(m.axis,v,5,blocked)
        if probe:
            return [probe,fallback[1]]
    return fallback


def cautious(model,history,blocked):
    """Cover new territory only after testing its edge; round inward elsewhere."""
    m = model.expert
    if not m:
        return model,_checks(model,history,blocked,model.reach)
    limit = model.reach
    observed = bounded_proposal(model,history).expert
    # Keep the largest new point as an explicit extrapolation challenge.
    top = limit if m.high==limit else observed.high
    narrower = Patch(m.axis,m.mode,m.weight,observed.low,top)
    trial = Model(model.parent_id,model.protected,limit,narrower)
    checks = gap_checks(trial,history,blocked,limit)
    if top>observed.high:
        checks[0] = _checks(trial,history,blocked.copy(),limit)[0]
    if top==limit:
        # Distinguish an uncertain boundary from the last observed normal region.
        outside = max([model.protected]+[x[m.axis] for x,y in history if not y and x[m.axis]<m.low])
        alt = _free(m.axis,outside,4,blocked)
        if alt and outside>=6:
            checks[1] = alt
    return trial,checks


class Apprentice:
    """One local, append-only observation stream. Only settled models can leave it."""
    def __init__(self,parent,protected=32):
        parent_value(parent,(2,6))
        self._parent = json.loads(e.encode(parent))
        self.model = Model(e.digest(parent),protected,protected)
        self._history = []
        self._blocked = set()
        self._pending = None
        self._limit = protected
        self._start = 0

    @property
    def history(self):
        return list(self._history)

    @property
    def blocked(self):
        return set(self._blocked)

    def offer(self,x,y):
        x = pair(x)
        if (self._pending or x in self._blocked or min(x) not in range(2,6)
                or max(x)<6 or type(y) is not int or abs(y)>10**36):
            raise ValueError('invalid observation')
        delta = y-parent_value(self._parent,x)
        self._history.append((x,delta))
        self._blocked.add(x)
        self._limit = max(self._limit,max(x))

    def propose(self,limit,*,bounded=''):
        if bounded not in ('','guard','gap','cautious'):
            raise ValueError('unknown admission policy')
        if (self._pending or self._start==len(self._history)
                or _integer(limit)<self._limit):
            raise ValueError('no fresh evidence or invalid range')
        floor = self.model.protected
        patch = fit(self._history,floor,limit)
        trial = Model(self.model.parent_id,floor,limit,patch)
        if bounded=='cautious':
            trial,checks = cautious(trial,self._history,self.blocked)
        elif bounded=='gap':
            checks = gap_checks(trial,self._history,self.blocked,limit)
        elif bounded:
            trial = bounded_proposal(trial,self._history)
            checks = gap_checks(trial,self._history,self.blocked,limit)
        else:
            checks = _checks(trial,self._history,self.blocked,limit)
        votes = [(uuid4().hex,x,trial.predict(self._parent,x)) for x in checks]
        self._pending = (trial,{token:[] for token,_,_ in votes})
        self._blocked.update(checks)
        self._limit = limit
        return votes

    def reply(self,token,bit):
        if not self._pending:
            raise ValueError('no pending review')
        trial,slots = self._pending
        if (type(token) is not str or token not in slots or slots[token]
                or bit is not None and type(bit) is not bool):
            raise ValueError('invalid reply')
        slots[token].append(bit)
        if not all(slots.values()):
            return None
        ok = all(slot[0] is True for slot in slots.values())
        # No silent removal of a previously learned specialist on a failed fit.
        if self.model.expert is not None and trial.expert is None:
            ok = False
        if ok:
            self.model = trial
        self._pending = None
        self._start = len(self._history)
        return ok
