"""One causal mixture per activity. Only the resulting GM row is deployed."""
from dataclasses import dataclass
from threading import Lock

from .fusion11gp2 import basis
from .specialists11gh import UNIT, dot, name, normalized, rounded, vector
from .transfer11gz import Decision


@dataclass(frozen=True, slots=True)
class Proposal:
    key: str
    row: tuple
    restart: bool = False

    def __post_init__(self):
        name(self.key)
        vector(self.row)
        if type(self.restart) is not bool:
            raise ValueError('invalid route')


def mixture(proposals, weights):
    """L1-normalize before combining. Zero rows contribute no amplitude but forecast bit zero."""
    if (type(proposals) is not tuple or not proposals or
            any(type(p) is not Proposal for p in proposals) or
            len({p.key for p in proposals}) != len(proposals) or
            min(vector(weights, len(proposals))) <= 0):
        raise ValueError('invalid candidates or mass')
    rows = [normalized(p.row) for p in proposals]
    return tuple(dot(col, weights) for col in zip(*rows, strict=True))


@dataclass(frozen=True, slots=True)
class Forecast:
    decision: Decision
    votes: tuple


class Selector:
    """Bind the whole comparison to one real binary use, before its outcome.

    No candidate needs a separate environmental query. One action and its
    Boolean result identify the correct bit. Never use this for bandit rewards.
    """
    def __init__(self, proposals):
        if type(proposals) is not tuple:
            raise ValueError('immutable panel required')
        self._weights = (1,)*len(proposals)
        self._width = len(mixture(proposals, self._weights))
        self._keys = tuple(p.key for p in proposals)
        self._pending = None
        self._lock = Lock()

    @property
    def weights(self):
        return self._weights

    def compile(self, panel):
        row = mixture(panel, self._weights)
        if len(row) != self._width or tuple(p.key for p in panel) != self._keys:
            raise ValueError('changed panel or width')
        return row

    def issue(self, panel, x):
        with self._lock:
            if self._pending is not None:
                raise ValueError('feedback outstanding')
            row = self.compile(panel)
            action = Decision(vector(x, self._width), int(dot(row, x)<0))
            votes = tuple(int(dot(p.row, x)<0) for p in panel)
            self._pending = Forecast(action, votes)
            return self._pending

    def observe(self, ticket, success):
        with self._lock:
            if ticket is None or ticket is not self._pending:
                raise ValueError('unexpected or consumed forecast')
            lesson = ticket.decision.observe(success)
            correct = ticket.decision.answer ^ int(not success)
            # Odds 3:1. Share 1/32 of total mass with the full panel to
            # allow recovery after a long stable run. Keep integers bounded.
            mass = tuple(m*(3 if v == correct else 1)
                         for m,v in zip(self._weights, ticket.votes, strict=True))
            total = sum(mass)
            self._weights = tuple(max(1, rounded(UNIT*(31*len(mass)*v+total),
                                                 32*len(mass)*total)) for v in mass)
            self._pending = None
            return lesson

    def restarts(self, panel):
        self.compile(panel)
        return 2*sum(m for m,p in zip(self._weights,panel,strict=True) if p.restart) > sum(self._weights)


def project(row, lesson):
    """Conservative margin update on a learned direction, no fixed grid."""
    x,y = lesson
    norm = dot(vector(x,len(vector(row))),x)
    if not norm or type(y) is not int or y not in (-1,1):
        raise ValueError('invalid projection')
    gap = max(0, UNIT//8 - y*dot(row,x))
    return tuple(v+rounded(gap*y*z,norm) for v,z in zip(row,x,strict=True))


def fuse(observations, given, beta):
    own = tuple(sum(z*y for z,(_,y) in zip(col,observations,strict=True))
                for col in zip(*(x for x,_ in observations),strict=True))
    if not given:
        return own
    if not observations:
        own = (0,)*len(given[0])
    return tuple(dot(x,beta) for x in basis(own,len(observations),given))


class Activity:
    """Track competing explanations using paid experience of one activity."""
    def __init__(self, initial, given, beta, small, large):
        small.validate(initial, given)
        large.validate(initial, given)
        if small.width != large.width or not initial and not given:
            raise ValueError('missing or inconsistent evidence')
        self.initial, self.given, self.beta = initial, given, vector(beta,10)
        self.spaces = small, large
        self.lessons = ()
        self.base = fuse(initial, given, beta)
        self.growing = normalized(self.base)
        self.panel = self._propose()
        self.router = Selector(self.panel)
        self._transition = Lock()

    def _propose(self):
        all_rows = self.initial+self.lessons
        own = fuse(all_rows, (), self.beta) if all_rows else (0,)*len(self.base)
        rows = [Proposal('gp2',fuse(all_rows,self.given,self.beta)),Proposal('local',own)]
        for key,space in zip(('grid','wide'),self.spaces,strict=True):
            rows.append(Proposal(key,space.estimate(all_rows,self.given).row))
            estimate,cut = space.update(self.initial,self.lessons,self.given)
            rows.append(Proposal(key+'_hl',estimate.row,cut is not None))
        short = self.spaces[1].estimate(all_rows[-4:]).row
        return (*rows, Proposal('short',short), Proposal('inverse',tuple(-v for v in self.base),True),
                Proposal('project',self.growing))

    def issue(self,x):
        if not any(vector(x,len(self.base))):
            raise ValueError('null feature')
        with self._transition:
            return self.router.issue(self.panel,x)

    def settle(self,ticket,success):
        with self._transition:
            lesson = self.router.observe(ticket,success)
            self.growing = project(self.growing,lesson)
            self.lessons += (lesson,)
            self.panel = self._propose()
            return lesson
