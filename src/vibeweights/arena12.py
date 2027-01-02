"""Private, competing residual programs for an existing two-input operator."""
from dataclasses import asdict, dataclass
import json
from uuid import uuid4

from . import scope12 as s

e = s.e
FLOOR = 32


@dataclass(frozen=True, order=True)
class Gene:
    mode: str
    axis: int
    start: int
    weight: int
    second: int = 0

    def __post_init__(self):
        if (self.mode not in ('flat','rate','bulk','joint') or type(self.axis) is not int
                or self.axis not in (0,1) or type(self.weight) is not int
                or not 0 < abs(self.weight) <= 10**12 or s._integer(self.start)<=FLOOR
                or type(self.second) is not int):
            raise ValueError('bad specialist')
        if self.mode=='joint':
            if self.axis or s._integer(self.second)<=FLOOR:
                raise ValueError('bad joint condition')
        elif self.second:
            raise ValueError('unexpected condition')

    def delta(self,x):
        v = x[self.axis]
        if v<self.start or x[1]<self.second:
            return 0
        if self.mode in ('joint','flat'):
            return self.weight
        return self.weight*x[1-self.axis]*(v//self.start if self.mode=='bulk' else 1)


@dataclass(frozen=True)
class Model:
    parent_id: str
    reach: int
    genes: tuple = ()

    def __post_init__(self):
        s.Model(self.parent_id,FLOOR,self.reach)
        if (type(self.genes) is not tuple or len(self.genes)>2 or
                any(type(g) is not Gene or max(g.start,g.second)>self.reach for g in self.genes)
                or len(self.genes)==2 and (tuple(g.axis for g in self.genes)!=(0,1)
                                           or any(g.mode=='joint' for g in self.genes))):
            raise ValueError('invalid composition')

    def correction(self,x):
        x = s.pair(x)
        return sum(g.delta(x) for g in self.genes) if max(x)<=self.reach else 0

    def predict(self,parent,x):
        if e.digest(parent)!=self.parent_id:
            raise ValueError('different base')
        return s.parent_value(parent,x)+self.correction(x)

    def dump(self):
        data = asdict(self)
        return e.encode(dict(arena=1,data=data,checksum=e.digest(data)))

    @classmethod
    def load(cls,raw,parent):
        s.parent_value(parent,(2,6))
        try:
            data = json.loads(raw)['data']
            model = cls(data['parent_id'],data['reach'],tuple(Gene(**g) for g in data['genes']))
        except (TypeError,KeyError) as err:
            raise ValueError('bad fields') from err
        if model.dump()!=raw or model.parent_id!=e.digest(parent):
            raise ValueError('invalid snapshot')
        return model


def candidates(history,limit,*,joint=True,cross=True):
    """Infer threshold brackets, then compete using every residual, including zeros."""
    pool = set()
    parts = [set(),set()]
    for i in range(2):
        all_rows = s._observations(history,i,FLOOR)
        alone = [r for r in all_rows if r[1]<=FLOOR]
        for rows in (alone,all_rows):
            if not rows:
                continue
            for p in list(s._proposals(rows,i,FLOOR,limit))+list(s._consensus(rows,i,FLOOR,limit)):
                start = p.low
                if p.mode!='bulk':
                    start = min(v for v,z,y in rows if y and p.delta(s.axis_pair(i,v,z))==y)
                parts[i].add(Gene(p.mode,i,start,p.weight))
        pool.update((g,) for g in parts[i])
    if cross:
        pool.update((a,b) for a in parts[0] for b in parts[1])
    if joint:
        for y in {r for x,r in history if 0<abs(r)<=10**12 and min(x)>FLOOR}:
            hits = [x for x,r in history if r==y and min(x)>FLOOR]
            start = [min(x[i] for x in hits) for i in range(2)]
            pool.add((Gene('joint',0,start[0],y,start[1]),))
    ranked = []
    for genes in pool:
        misses = hits = together = 0
        votes = [0]*len(genes)
        for x,y in history:
            values = [g.delta(x) for g in genes]
            together += int(all(values) and sum(values)==y)
            if sum(values)!=y:
                misses += 1
            elif y:
                hits += 1
                for j,v in enumerate(values):
                    votes[j] += int(v!=0)
        if (not together or min(votes)<2 or misses>max(1,len(history)//5)
                or misses and hits<3 or hits<=misses):
            continue
        cost = sum(1+(g.mode in ('bulk','joint')) for g in genes)
        ranked.append((misses,-hits,cost,genes))
    return [r[-1] for r in sorted(ranked)]


def legal(x,limit):
    a,b = s.pair(x)
    return 2<=min(a,b) and max(a,b)<=limit and (min(a,b)<=5 or a%4==0 or b%4==0)


def _near(x,limit,blocked,ok=lambda p: True):
    # At most len(blocked) fresh choices can have been taken on a slice.
    for d in range(4*len(blocked)+9):
        for i in (0,1):
            for v in (x[i]-d,x[i]+d):
                p = s.axis_pair(i,v,x[1-i])
                if 2<=v<=limit and p not in blocked and legal(p,limit) and ok(p):
                    return p
    return None


def choose(limit,history,blocked,*,focus=True):
    """Test independent and simultaneous changes, refine inferred boundaries."""
    s._integer(limit,FLOOR)
    step = len(history)%4
    low = 2+len(history)//4%4
    corners = [(limit,low),(low,limit),(limit//4*4,limit),(limit//2,limit//4*4)]
    if not focus:
        return _near(corners[step],limit,blocked)
    rows = [[(x[i],r) for x,r in history if x[1-i]<=FLOOR and x[i]>FLOOR]
            for i in range(2)]
    isolated = [any(y for v,y in data) for data in rows]
    both = [x for x,r in history if r and min(x)>FLOOR]
    # Retest both axes on expansion, but exploit a confirmed change on revisits.
    for i in (0,1):
        if (not any(v==limit for v,r in rows[i]) and limit>FLOOR
                and not isolated[i]
                and not (len(both)>=2 and not any(isolated))):
            p = _near(corners[i],limit,blocked,lambda x: x[i]==limit and x[1-i]<=FLOOR)
            if p:
                return p
    if (not any(min(x)>=limit-3 for x,r in history)
            and (not any(isolated) or all(isolated))):
        return _near(corners[2],limit,blocked)
    choices = []
    for i,obs in enumerate(rows):
        if not any(r for v,r in obs):
            continue
        hi = min(v for v,r in obs if r)
        lo = max([FLOOR]+[v for v,r in obs if not r and v<hi])
        if not any(v==limit for v,r in obs) and any(
                y and y%x[1-i]==0 and x[1-i]<=FLOOR for x,y in history):
            choices.append((limit,s.axis_pair(i,limit,low)))
        elif sum(1 for v,r in obs if r)==1:
            choices.append((limit+1,s.axis_pair(i,limit if hi<limit else hi-1,2+(low-1)%4)))
        elif hi-lo>1:
            choices.append((hi-lo,s.axis_pair(i,(lo+hi)//2,low)))
    if both and not choices and not any(isolated):
        for i in (0,1):
            hi = min(x[i] for x in both)
            other = min(x[1-i] for x in both)
            lo = max([FLOOR]+[x[i] for x,r in history if not r and x[i]<hi and x[1-i]>=other])
            if hi-lo>1:
                choices.append((hi-lo,s.axis_pair(i,(lo+hi)//2,limit//4*4)))
    if choices:
        return _near(max(choices)[1],limit,blocked)
    return _near(corners[step],limit,blocked)


def _checks(model,blocked):
    limit = model.reach
    points = []
    for g in model.genes:
        corner = (limit,limit) if g.mode=='joint' else s.axis_pair(g.axis,limit,4)
        p = _near(corner,limit,blocked,lambda x: g.delta(x) and model.correction(x))
        if p is None:
            return None
        points.append(p)
        blocked.add(p)
    for i in range(len(points),2):
        anchor = s.axis_pair(i,limit,3)
        if model.genes:
            g = model.genes[0]
            anchor = s.axis_pair(g.axis,FLOOR,limit//4*4)
        p = _near(anchor,limit,blocked,lambda x: not model.correction(x))
        if p is None:
            return None
        points.append(p)
        blocked.add(p)
    return points


class Arena:
    """One private course. A pending candidate cannot change the active predictor."""
    def __init__(self,parent,*,joint=True,cross=True):
        s.parent_value(parent,(2,6))
        self._parent = json.loads(e.encode(parent))
        self.model = Model(e.digest(parent),FLOOR)
        self._options = dict(joint=joint,cross=cross)
        self._history = []
        self._blocked = set()
        self._pending = None
        self._limit = FLOOR
        self._start = 0
        self.competitors = 0

    @property
    def history(self):
        return self._history.copy()

    @property
    def blocked(self):
        return self._blocked.copy()

    def offer(self,x,y):
        x = s.pair(x)
        if (self._pending or x in self._blocked or not legal(x,max(x))
                or type(y) is not int or abs(y)>10**36):
            raise ValueError('invalid observation')
        delta = y-s.parent_value(self._parent,x)
        self._history.append((x,delta))
        self._blocked.add(x)
        self._limit = max(self._limit,max(x))

    def propose(self,limit):
        if self._pending or self._start==len(self._history) or s._integer(limit)<self._limit:
            raise ValueError('no new evidence or invalid range')
        choices = candidates(self._history,limit,**self._options)
        self.competitors = len(choices)
        for genes in [*choices,()]:
            trial = Model(self.model.parent_id,limit,genes)
            points = _checks(trial,self.blocked)
            if points:
                break
        else:
            raise ValueError('no checks available')
        ballots = [(uuid4().hex,x,trial.predict(self._parent,x)) for x in points]
        self._blocked.update(points)
        self._limit = limit
        self._pending = trial,{token:[] for token,_,_ in ballots}
        return ballots

    def reply(self,token,bit):
        if not self._pending:
            raise ValueError('no outstanding vote')
        trial,slots = self._pending
        if (type(token) is not str or token not in slots or slots[token]
                or bit is not None and type(bit) is not bool):
            raise ValueError('invalid vote')
        slots[token].append(bit)
        if not all(slots.values()):
            return None
        ok = all(v==[True] for v in slots.values()) and bool(trial.genes or not self.model.genes)
        if ok:
            self.model = trial
        self._pending = None
        self._start = len(self._history)
        return ok


class Clock:
    """One opportunity per 20 requests, advanced by observed growth only."""
    def __init__(self,*,sparse=False):
        self.reach = self.last = FLOOR
        self.count = 0
        self.done = False
        self.sparse = sparse

    def observe(self,x):
        self.reach = max(self.reach,*s.pair(x))
        self.count += 1
        if self.count%20==1:
            self.done = False
        growth = self.reach*5>=self.last*(9 if self.sparse else 8)
        if self.done or (not growth and self.count%20):
            return False
        self.done = True
        if self.sparse and not growth:
            return False
        self.last = self.reach
        return True
