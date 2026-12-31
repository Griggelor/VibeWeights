"""Pay for extra representations only when a cheap history warrants a replay."""
from dataclasses import dataclass
from threading import Lock

import numpy as np

from .choice11ht import Activity, fuse, project
from .specialists11gh import UNIT, dot, name, normalized, rounded, vector
from .transfer11gz import Decision

ROUTES = ('project', 'bank', 'hl', 'ht', 'hx')
WIDTH = 20


def negate(v):
    return tuple(-a for a in v)


def average(rows, mass):
    return tuple(dot(mass, column) for column in zip(*map(normalized, rows), strict=True))


def rate(items):
    return 100 * sum(items) // max(1, len(items))


@dataclass(frozen=True, slots=True)
class Snapshot:
    word: str
    lessons: tuple
    projected: tuple
    bank: tuple
    signals: tuple
    origin: tuple = ()

    def __post_init__(self):
        name(self.word)
        n = len(vector(self.projected))
        vector(self.bank, n)
        vector(self.signals, WIDTH)
        if type(self.lessons) is not tuple or any(
                type(p) is not tuple or len(p)!=2 or not any(vector(p[0], n))
                or type(p[1]) is not int or p[1] not in (-1, 1) for p in self.lessons):
            raise ValueError('invalid history')


class Learner:
    """One outstanding action per activity. None records a missing outcome."""
    def __init__(self, word, base):
        self.word = name(word)
        self._base = normalized(vector(base))
        self._projected = self._base
        self._other = negate(self._base)
        self._cold = (0,)*len(base)
        self._lock = Lock()
        self._pending = None
        self._mass = (4,8,1,1,1,1)
        self._lessons = []
        self._errors = []
        self._lost = 0
        self._origin = ()

    @classmethod
    def from_paid(cls, word, initial, sources, beta):
        """Keep the original immutable inputs to disambiguate equal projections."""
        if (type(initial) is not tuple or type(sources) is not tuple or
                not initial and not sources):
            raise ValueError('missing paid history')
        for record in initial:
            if (type(record) is not tuple or len(record)!=2 or type(record[1]) is not int
                    or record[1] not in (-1,1)):
                raise ValueError('invalid history')
            vector(record[0])
        for source in sources:
            vector(source)
        student = cls(word,fuse(initial,sources,vector(beta,10)))
        student._origin = word,initial,sources,beta
        return student

    def _rows(self):
        recent = tuple(sum(y*x[i] for x,y in self._lessons[-4:])
                       for i in range(len(self._base)))
        return (self._base, self._projected, negate(self._base), self._other, self._cold, recent)

    def candidates(self):
        """Frozen cheap rows before the next forecast."""
        with self._lock:
            if self._pending is not None:
                raise ValueError("unresolved decision")
            return self._rows()

    def issue(self, x):
        with self._lock:
            if self._pending is not None or not any(vector(x,len(self._base))):
                raise ValueError('pending use or zero input')
            rows = self._rows()
            decision = Decision(x,int(dot(average(rows,self._mass),x)<0))
            votes = tuple(int(dot(row,x)<0) for row in rows)
            self._pending = decision,votes
            return decision

    def finish(self, decision, success):
        with self._lock:
            if self._pending is None or self._pending[0] is not decision:
                raise ValueError('wrong or repeated contact')
            if success is None:
                self._lost += 1
            else:
                x,y = decision.observe(success)
                miss = tuple(int(a!=(y<0)) for a in self._pending[1])+(int(not success),)
                odds = tuple(m*(1 if v else 3) for m,v in zip(self._mass,miss[:6],strict=True))
                total = sum(odds)
                self._mass = tuple(rounded(UNIT*(63*6*v+total),64*6*total) for v in odds)
                self._projected = project(self._projected,(x,y))
                self._other = project(self._other,(x,y))
                self._cold = project(self._cold,(x,y))
                self._errors.append(miss)
                self._lessons.append((x,y))
            self._pending = None

    def snapshot(self):
        with self._lock:
            if self._pending is not None:
                raise ValueError('unresolved decision')
            errors = self._errors
            n = len(errors)
            def rates(block):
                return tuple(map(rate,zip(*block,strict=True))) if block else (0,)*7
            now = rates(errors[-4:])
            signals = (100,100//(1+n),100*self._lost//max(n+self._lost,1),
                       *rates(errors),*now,now[0]*now[0]//100,
                       100*int(now[0]>=75),100*int(now[0]==100))
            return Snapshot(self.word,tuple(self._lessons),self._projected,
                            average(self._rows(),self._mass),signals,self._origin)


@dataclass(frozen=True, slots=True)
class Replay:
    snapshot: Snapshot
    rows: tuple | None
    work: int

    def __post_init__(self):
        if (type(self.snapshot) is not Snapshot or type(self.work) is not int
                or not 0 <= self.work <= len(self.snapshot.lessons)+1):
            raise ValueError('invalid replay charge')
        if self.rows is not None:
            if (type(self.rows) is not tuple or len(self.rows)!=3
                    or self.work!=len(self.snapshot.lessons)+1):
                raise ValueError('incomplete replay')
            for row in self.rows:
                vector(row,len(self.snapshot.projected))


def replay(snapshot, initial, sources, beta, small, large, router, expired=lambda:False):
    """Cold start plus one charged transition per observed contact.

    A missed deadline publishes no partial row. The count includes the
    initial construction even if the caller must discard its result.
    """
    if (type(snapshot) is not Snapshot or snapshot.origin!=(snapshot.word,initial,sources,beta)
            or type(beta) is not tuple):
        raise ValueError('unbound or foreign paid history')
    vector(beta,10)
    if expired():
        return Replay(snapshot,None,0)
    model = Activity(initial,sources,beta,small,large)
    events = []
    for x,y in snapshot.lessons:
        if expired():
            return Replay(snapshot,None,1+len(events))
        ticket = model.issue(x)
        bit = ticket.decision.answer
        ok = bit==int(y<0)
        model.settle(ticket,ok)
        events.append(sum(int(v)<<i for i,v in enumerate((*ticket.votes,bit,ok))))
    if model.growing != snapshot.projected:
        raise ValueError('incompatible start or lessons')
    panel = model.panel
    if expired():
        return Replay(snapshot,None,1+len(events))
    mixture = model.router.compile(panel)
    if expired():
        return Replay(snapshot,None,1+len(events))
    result = (panel[5].row,mixture,router.compile(panel,events))
    return Replay(snapshot,None if expired() else result,1+len(events))


def fit(samples):
    """Four differences against projection on future paid applications."""
    rows = tuple(samples)
    if not rows:
        raise ValueError('no paid trials')
    x,y = [],[]
    for features,hits in rows:
        vector(features,WIDTH)
        vector(hits,len(ROUTES))
        if min(hits)<0 or max(hits)>8:
            raise ValueError('unpaid reward')
        x.append(features)
        y.append([v-hits[0] for v in hits[1:]])
    a = np.array(x,dtype=np.float64)/100
    c = np.linalg.solve(a.T@a+4*np.eye(WIDTH),a.T@np.asarray(y))
    return tuple(tuple(round(float(v)*10000) for v in row) for row in c.T)


@dataclass(frozen=True, slots=True)
class Grant:
    word: str
    fallback: int
    route: int
    value: int


def schedule(states, demand, coefficients, policy, limit, turn=0):
    """Use cheap observables only. Ties are settled by activity identifier."""
    if (type(states) is not tuple or not states or any(type(s) is not Snapshot for s in states)
            or len(set(s.word for s in states))!=len(states)
            or set(demand)!={s.word for s in states}
            or any(type(v) is not int or v<1 for v in demand.values())
            or type(limit) is not int or not 0<=limit<=len(states)
            or type(turn) is not int or turn<0
            or type(coefficients) is not tuple or len(coefficients)!=4
            or policy not in (*ROUTES,'economy','periodic','mistakes','priority')):
        raise ValueError('invalid allocation request')
    grants = []
    for s in sorted(states,key=lambda s:s.word):
        values = (0,*(dot(s.signals,vector(r,WIDTH)) for r in coefficients))
        basic = int(values[1]>0)
        pick = max(range(5),key=values.__getitem__)
        if policy in ROUTES:
            pick = ROUTES.index(policy)
            basic = pick if pick<2 else 0
        if policy=='economy':
            pick = basic
        gain = demand[s.word]*(values[pick]-values[basic])
        # Projection error is the second error feature after the three constants.
        if policy=='mistakes':
            gain = s.signals[4]
        grants.append(Grant(s.word,basic,pick,gain))
    if policy=='periodic':
        off = (turn*limit)%len(states)
        grants = grants[off:]+grants[:off]
    elif policy in ('mistakes','priority'):
        grants.sort(key=lambda g:(-g.value,g.word))
    result = []
    for rank,g in enumerate(grants):
        active = rank<limit and g.route>=2
        result.append(g if active else Grant(g.word,g.fallback,g.fallback,g.value))
    return tuple(result)


def apply(states, demand, coefficients, policy, limit, materialize, turn=0, expired=lambda:False):
    """No expensive state is present until a grant invokes materialize."""
    grants = schedule(states,demand,coefficients,policy,limit,turn)
    known = {s.word:s for s in states}
    rows,log = {},[]
    for grant in grants:
        s = known[grant.word]
        used = grant.fallback
        row = (s.projected,s.bank)[used]
        effort = 0
        if grant.route>=2 and not expired():
            bill = materialize(s,expired)
            if (type(bill) is not Replay or bill.snapshot is not s
                    or (bill.rows is None and not expired())):
                raise ValueError('unbound replay or unexplained fallback')
            effort = bill.work
            if bill.rows is not None and not expired():
                used = grant.route
                row = bill.rows[used-2]
        rows[s.word] = row
        log.append((s.word,grant.route,used,effort))
    return rows,tuple(log)
