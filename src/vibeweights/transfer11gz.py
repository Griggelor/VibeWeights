"""Finite directional beliefs, paid query selection and local change evidence.

A caller supplies possible directions, observations and purchased rows. No
teacher, future traffic or generator is available here. Only the compiled
linear head needs to travel to the application process.
"""
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache

from .fused11gm import Head
from .specialists11gh import dot, name, vector


def _positive(v):
    return sum(1 << i for i,z in enumerate(v) if z > 0)


def _members(mask):
    while mask:
        low = mask & -mask
        yield low.bit_length()-1
        mask ^= low


@dataclass(frozen=True, slots=True)
class Decision:
    feature: tuple
    answer: int

    def __post_init__(self):
        vector(self.feature)
        if type(self.answer) is not int or self.answer not in (0,1):
            raise ValueError('invalid binary decision')

    def observe(self,success):
        if type(success) is not bool:
            raise ValueError('unobserved outcome')
        return self.feature,1 if (self.answer==0)==success else -1


@dataclass(frozen=True, slots=True)
class Estimate:
    row: tuple
    likelihood: Fraction
    conflicts: int
    count: int


@dataclass(frozen=True, slots=True, eq=False)
class Space:
    directions: tuple

    def __post_init__(self):
        if type(self.directions) is not tuple or not self.directions:
            raise ValueError('provide possible directions')
        d = len(vector(self.directions[0]))
        if (any(not any(vector(row,d)) for row in self.directions)
                or len(set(self.directions))!=len(self.directions)):
            raise ValueError('zero or repeated hypothesis')

    @property
    def width(self):
        return len(self.directions[0])

    @lru_cache(maxsize=4096)
    def _positive_mask(self,x):
        return sum(1<<j for j,v in enumerate(self.directions) if dot(v,x)>=0)

    @lru_cache(maxsize=1024)
    def _prior(self,positive,known):
        # A directional hint, its reversal or a completely unrelated row.
        # The odds for those three possibilities are 8 to 2 to 5.
        values = []
        for v in self.directions:
            # Marginalize both missing source values and inactive axes of
            # sparse hypotheses. Use the same denominator for every row.
            seen = known & sum(1<<j for j,z in enumerate(v) if z)
            n = seen.bit_count()
            k = n-((_positive(v)^positive)&seen).bit_count()
            values.append(((8*4**k+2*4**(n-k))*2**n+5*5**n)*5**(known.bit_count()-n))
        return tuple(values)

    def validate(self,observations,sources):
        if type(observations) is not tuple or type(sources) is not tuple:
            raise ValueError('immutable inputs required')
        for r in observations:
            if (type(r) is not tuple or len(r)!=2 or type(r[1]) is not int
                    or r[1] not in (-1,1)):
                raise ValueError('invalid observation')
            vector(r[0],self.width)
        for v in sources:
            vector(v,self.width)

    @lru_cache(maxsize=1024)
    def _mass(self,sources):
        mass = (1,)*len(self.directions)
        for row in sources:
            known = sum(1<<i for i,z in enumerate(row) if z)
            factors = self._prior(_positive(row),known)
            mass = tuple(x*y for x,y in zip(mass,factors,strict=True))
        return mass,sum(mass)

    @lru_cache(maxsize=8192)
    def _votes(self,observations,sources):
        full = (1<<len(self.directions))-1
        buckets = [full]
        for x,y in observations:
            right = self._positive_mask(x)
            if y==-1:
                right ^= full
            # One bucket per mistake count, including hypotheses ruled out
            # so far. A conflicting later observation can make those tie.
            buckets = [(a&right)|(b&~right) for a,b in
                       zip([*buckets,0],[0,*buckets],strict=True)]
        errors,mask = next((i,k) for i,k in enumerate(buckets) if k)
        mass,total = self._mass(sources)
        votes = tuple((j,mass[j]) for j in _members(mask))
        return votes,errors,Fraction(sum(m for _,m in votes),total*32**errors)

    def estimate(self,observations,sources=()):
        self.validate(observations,sources)
        return self._estimate(observations,sources)

    @lru_cache(maxsize=8192)
    def _estimate(self,observations,sources):
        votes,errors,evidence = self._votes(observations,sources)
        row = tuple(sum(self.directions[j][k]*m for j,m in votes) for k in range(self.width))
        return Estimate(row,evidence,errors,len(votes))

    def ask(self,observations,sources,pool):
        self.validate(observations,sources)
        if type(pool) is not tuple or not pool:
            raise ValueError('missing proposals')
        for x in pool:
            vector(x,self.width)
        votes = self._votes(observations,sources)[0]
        def disagreement(x):
            positive = self._positive_mask(x)
            return abs(sum(m if positive>>j & 1 else -m for j,m in votes))
        return min(pool,key=disagreement)

    def update(self,initial,additional,sources):
        """Compare a stable explanation to a local restart at each new contact."""
        self.validate(initial,sources)
        self.validate(additional,())
        stable = self.estimate(initial+additional,sources)
        best = stable.likelihood*7*len(additional)
        selected,cut = stable,None
        for i in range(len(additional)):
            first = self._votes(initial+additional[:i],sources)[2]
            last = self.estimate(additional[i:])
            if first*last.likelihood>best:
                best = first*last.likelihood
                selected,cut = last,i
        return selected,cut


def scout(observations,rows):
    """Information from exactly two purchased rows, before any follow-up order."""
    if type(rows) is not tuple or len(rows)!=2 or type(observations) is not tuple or not observations:
        raise ValueError('two paid rows and local experience required')
    d = len(vector(rows[0]))
    vector(rows[1],d)
    for record in observations:
        if (type(record) is not tuple or len(record)!=2 or type(record[1]) is not int
                or record[1] not in (-1,1)):
            raise ValueError('invalid local experience')
        vector(record[0],d)
    signs = [tuple(1 if dot(row,x)>=0 else -1 for x,_ in observations) for row in rows]
    lo,hi = sorted(sum(y==a for (_,y),a in zip(observations,s,strict=True)) for s in signs)
    same = sum(a==b for a,b in zip(*signs,strict=True))
    axes = sum((x>0)==(y>0) for x,y in zip(*rows,strict=True))
    return (1,lo,hi,same,axes,abs(2*lo-len(observations)),lo*hi,axes*same)


def fit(samples):
    """Learn the value difference from randomized, executed acquisition routes."""
    import numpy as np
    records = tuple(samples)
    if not records:
        raise ValueError('no observations')
    design,targets = [],[]
    for x,bought,correct,total in records:
        vector(x,8)
        if (type(bought) is not bool or type(correct) is not int or type(total) is not int
                or total<1 or not 0<=correct<=total):
            raise ValueError('invalid route outcome')
        design.append(x)
        targets.append((1 if bought else -1)*(2*correct-total))
    a = np.asarray(design,dtype=np.float64)
    beta = np.linalg.solve(a.T@a+32*np.eye(8),a.T@targets)
    return tuple(round(float(c)*10**6) for c in beta)


def purchase(features,weights):
    return dot(vector(features,8),vector(weights,8))>0


@dataclass(frozen=True, slots=True)
class Pupil:
    """A node with a private lesson history and paid incoming edges."""
    key: str
    lessons: tuple
    parents: tuple

    def __post_init__(self):
        name(self.key)
        if (type(self.lessons) is not tuple or type(self.parents) is not tuple
                or any(name(p)==self.key for p in self.parents)
                or len(set(self.parents))!=len(self.parents)):
            raise ValueError('invalid node')
        for item in self.lessons:
            if (type(item) is not tuple or len(item)!=3 or type(item[2]) is not int
                    or item[2] not in (-1,1)):
                raise ValueError('malformed personal lesson')
            name(item[0])
            vector(item[1])


@dataclass(frozen=True, slots=True)
class Lineage:
    roots: tuple
    pupils: tuple
    removed: tuple = ()

    def __post_init__(self):
        if (type(self.roots) is not tuple or not self.roots or type(self.pupils) is not tuple
                or not self.pupils or type(self.removed) is not tuple):
            raise ValueError('invalid graph')
        seen = set()
        for pair in self.roots:
            if (type(pair) is not tuple or len(pair)!=2 or type(pair[1]) is not Head
                    or name(pair[0]) in seen):
                raise ValueError('duplicate or invalid source')
            seen.add(pair[0])
        for node in self.pupils:
            if type(node) is not Pupil or node.key in seen or not set(node.parents)<=seen:
                raise ValueError('duplicate, forward or unavailable dependency')
            seen.add(node.key)
        if (tuple(sorted(set(map(name,self.removed))))!=self.removed
                or not set(self.removed)<=seen-{self.pupils[-1].key}):
            raise ValueError('unknown removal')

    def withdraw(self,key):
        return Lineage(self.roots,self.pupils,tuple(sorted((*self.removed,name(key)))))

    def compile(self,space,words,*,deduplicate=True):
        if (type(space) is not Space or type(words) is not tuple or not words
                or len(set(map(name,words)))!=len(words) or type(deduplicate) is not bool):
            raise ValueError('invalid application request')
        heads,ancestry = {},{}
        for key,head in self.roots:
            for w,v in head.weights:
                if w not in words:
                    raise ValueError('unknown delivered activity')
                vector(v,space.width)
            if key not in self.removed:
                heads[key] = dict(head.weights)
                ancestry[key] = {w:{key} for w in heads[key]}
        for node in self.pupils:
            if node.key in self.removed:
                continue
            if any(w not in words for w,_,_ in node.lessons):
                raise ValueError('unknown local activity')
            heads[node.key],ancestry[node.key] = {},{}
            for w in words:
                lesson = tuple((x,y) for word,x,y in node.lessons if word==w)
                claimed,sources = set(),[]
                for p in node.parents:
                    if w not in heads.get(p,{}):
                        continue
                    if deduplicate and claimed.intersection(ancestry[p][w]):
                        continue
                    claimed.update(ancestry[p][w])
                    sources.append(heads[p][w])
                heads[node.key][w] = space.estimate(lesson,tuple(sources)).row
                ancestry[node.key][w] = claimed|{node.key}
        return Head.build(heads[self.pupils[-1].key])
