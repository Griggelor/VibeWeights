"""Private source choice. Only a disconfirmed incumbent may be replaced.

The inference artifact is an ordinary head12 cell. The richer checkpoint is
private to one task and records independent feedback, never teacher logits.
"""
from functools import lru_cache
from itertools import combinations, product
import json
import math

import numpy as np
from . import growth12 as g, head12 as h


@lru_cache(maxsize=12)
def _space(keys):
    """Previous 1,602 threshold proposals plus compiled two-way branches."""
    g._points(keys)
    weights = list(map(tuple,g._basis(keys)[0]))
    pairs = list(combinations(range(6),2))
    for gate in range(6):
        others = [j for j in range(6) if j!=gate]
        for left,right in product(others,repeat=2):
            for a,b in product((-1,1),repeat=2):
                if left==right and a==b:
                    continue
                w = [0]*22
                for feature,sign,side in ((left,a,-1),(right,b,1)):
                    w[feature] += sign
                    w[6+pairs.index(tuple(sorted((gate,feature))))] += side*sign
                weights.append(tuple(w))
    # Do not let identical vectors cast multiple votes.
    weights = tuple(dict.fromkeys(weights))
    points = np.array([h._features(x,'hidden')+[1] for x in keys])
    votes = np.where(np.array(weights)@points.T>0,1.,-1.)
    size = np.count_nonzero(weights,axis=1)
    prior = -np.log2(np.bincount(size)[size])
    votes.flags.writeable = prior.flags.writeable = False
    return weights,votes,prior


@lru_cache(maxsize=12)
def _binding(keys,n):
    return g.digest([keys,n,_space(keys)[0]])


def _head(w):
    n = 21 if any(w[6:-1]) else 6
    return dict(kind='hidden' if n==21 else 'linear',weights=list(w[:n]),bias=w[-1])


def _support(votes,values):
    # The sign of a token preference depends on the prompt. Direction must
    # be learned from the private checks, even for an apparently strong hint.
    if any(type(y) not in (int,float) or abs(y)>1e50 or not math.isfinite(y) for y in values):
        raise ValueError('invalid teacher measurement')
    y = np.array(values,dtype=float)
    y -= y.mean()
    matrix = votes[:,:len(values)]
    z = matrix-matrix.mean(axis=1,keepdims=True)
    norm = np.linalg.norm(z,axis=1)*np.linalg.norm(y)
    return np.round((np.einsum('ij,j->i',z,y)/np.maximum(1e-12,norm))**2,10)


def _best(live,scores):
    return int(live[np.argmax(np.round(scores[live],8))])


def _question(votes,live,available,scores,old,duel):
    mass = np.exp2(scores[live]-max(scores[live]))
    table = votes[np.ix_(live,available)]
    balance = np.abs(np.einsum('i,ij->j',mass,table))/mass.sum()
    if np.min(balance)>=1-1e-12:
        return None
    if duel and old is not None:
        disagree = votes[old,available]!=votes[_best(live,scores),available]
        if disagree.any():
            balance = balance+2*(~disagree)
    return available[int(np.argmin(np.round(balance,9)))]


class Student:
    """One local problem. External identities are opaque duplicate guards only."""
    def __init__(self,teach,extra,*,incumbent=None):
        keys = tuple(teach)+tuple(extra)
        g._points(keys)
        if len(teach)<4 or not extra:
            raise ValueError('missing probe or control inputs')
        self.keys = keys
        self.n = len(teach)
        self._weights,self._votes,self._prior = _space(keys)
        self._binding = _binding(keys,self.n)
        self._index = None
        if incumbent is not None:
            if not h.valid(incumbent):
                raise ValueError('invalid incumbent')
            w = incumbent['weights']
            self._index = self._weights.index(tuple(w+[0]*(21-len(w))+[incumbent['bias']]))
        self._labels = {}
        self._pending = {}
        self._used = set()
        self._sources = []
        self._origin = 'self'
        self._busy = False

    @property
    def head(self):
        return None if self._index is None else _head(self._weights[self._index])

    @property
    def labels(self):
        return {self.keys[j]:y for j,y in self._labels.items()}

    @property
    def pending(self):
        return {self.keys[j]:y for j,y in self._pending.items()}

    @property
    def origin(self):
        return self._origin

    def dump(self):
        body = dict(binding=self._binding,index=self._index,origin=self._origin,
                    labels=sorted(self._labels.items()),pending=sorted(self._pending.items()),
                    used=sorted(self._used),sources=self._sources)
        return g.encode(dict(version=1,body=body,checksum=g.digest(body)))

    @classmethod
    def load(cls,raw,teach,extra):
        obj = cls(teach,extra)
        try:
            body = json.loads(raw)['body']
            obj._sources = body['sources']
            obj._origin = body['origin']
            obj._index = body['index']
            obj._labels = dict(body['labels'])
            obj._pending = dict(body['pending'])
            obj._used = set(body['used'])
            if (type(obj._sources) is not list or any(type(x) is not str or not x or x=='self'
                    for x in obj._sources) or len(obj._sources)!=len(set(obj._sources))
                    or obj._origin not in ['self',*obj._sources]
                    or any(type(j) is not int or not 0<=j<len(obj.keys) for j in obj._used)
                    or obj._labels.keys() & obj._pending.keys()
                    or any(type(j) is not int or j not in obj._used or type(y) is not int
                           or y not in (0,1) for j,y in (obj._labels|obj._pending).items())
                    or obj._index is not None and (type(obj._index) is not int
                           or not 0<=obj._index<len(obj._weights))
                    or obj._index is None and (obj._labels or obj._origin!='self')
                    or any(g.infer(obj.head,x)!=y for x,y in obj.labels.items())
                    or obj.dump()!=raw):
                raise ValueError('inconsistent checkpoint')
            if not len(obj._live()):
                raise ValueError('no consistent candidate')
        except (KeyError,TypeError,IndexError) as err:
            raise ValueError('invalid checkpoint') from err
        return obj

    def _live(self):
        live = np.arange(len(self._weights))
        for j,y in sorted((self._labels|self._pending).items()):
            live = live[self._votes[live,j]==2*y-1]
        return live

    def visit(self,source,read,ask,*,budget=1,policy='select'):
        """Request values by input, then distinct external verdicts. Atomic on error."""
        if (self._busy or type(source) is not str or not source or source in self._sources
                or (source=='self')!=(read is None) or type(budget) is not int or budget<0
                or policy not in ('select','all','fixed','replace','local','last','pooled','sample')):
            raise ValueError('invalid lesson')
        self._busy = True
        try:
            return self._visit(source,read,ask,budget,policy)
        finally:
            self._busy = False

    def _visit(self,source,read,ask,budget,policy):
        labels = self._labels|self._pending
        used = self._used.copy()
        old = self._index
        live = self._live()
        free = [j for j in range(len(self.keys)) if j not in used]
        prior = self._prior
        values = []
        scores = prior
        if read is not None and policy!='local' and len(live)>1 and budget and free:
            first = min(8,self.n) if policy in ('select','sample') else min(12,self.n) if policy=='fixed' else self.n
            values = [read(x) for x in self.keys[:first]]
            hint = _support(self._votes,values)
            # Pay for refinement only if a remaining hypothesis fits the scout
            # readings and the scout can distinguish plausible candidates.
            if (policy=='select' and first<self.n and max(hint[live])>=0.5
                    and np.ptp(hint[live])>1e-8):
                values.extend(read(x) for x in self.keys[first:self.n])
                hint = _support(self._votes,values)
            scores = prior+6*hint*(len(values)/self.n)
            if policy=='last':
                scores = 64*hint+prior
        questions = []
        error = None
        for _ in range(budget):
            if not free or len(live)<2:
                break
            j = _question(self._votes,live,free,scores,old if old in live else None,
                          bool(values) and policy!='pooled')
            if j is None:
                break
            y = ask(self.keys[j])
            if y is not None and (type(y) is not int or y not in (0,1)):
                raise ValueError('need a binary check or missing result')
            used.add(j)
            free.remove(j)
            questions.append(self.keys[j])
            if y is None:
                error = 'missing'
                break
            labels[j] = y
            live = live[self._votes[live,j]==2*y-1]
            if not len(live):
                error = 'conflict'
                break
        owner = self._origin
        winner = old
        if not error and (questions or self._pending and budget):
            local = _best(live,prior)
            proposed = _best(live,scores)
            if policy in ('replace','last','pooled') or old not in live:
                winner = proposed
                if winner!=old:
                    owner = source if values and proposed!=local else 'self'
            self._labels = labels
            self._pending = {}
        elif error=='missing':
            self._pending = {j:y for j,y in labels.items() if j not in self._labels}
        self._used = used
        if source!='self':
            self._sources.append(source)
        self._index,self._origin = winner,owner
        return dict(source=source,origin=owner,reads=len(values),questions=questions,
                    outcome=error or ('keep' if old==winner else 'adopt' if owner!='self' else 'revise'),
                    remaining=len(live),head=self.head)


def shop(student,sources,read,ask,*,refinements=1):
    """Choose the order and allocation from anonymous, equally priced samples.

    A read costs one recorded logit. The task owner accounts for each prefix
    exactly once, including sources not selected for a longer interview.
    """
    sources = tuple(sources)
    if (type(refinements) is not int or not 0<=refinements<=len(sources)
            or any(type(n) is not str or n in ('','self') or n in student._sources
                   for n in sources) or len(set(sources))!=len(sources)):
        raise ValueError('invalid offers')
    # One transaction over a private copy. No unfinished state becomes active.
    keys,n = student.keys,student.n
    work = Student.load(student.dump(),keys[:n],keys[n:])
    rows = {}
    prefix = min(n,8)
    for name in sources:
        rows[name] = {x:read(name,x) for x in keys[:prefix]}
    hints = {name:_support(work._votes,list(line.values())) for name,line in rows.items()}
    path = []
    while rows:
        live = work._live()
        # Prefer measurements that separate plausible functions. An almost
        # constant source has zero resolving power despite high raw confidence.
        def rank(name):
            support = hints[name][live]
            return (rank_score(support),
                    g.digest(list(rows[name].values())))
        name = max(rows,key=rank)
        data = rows.pop(name)
        extend = refinements>0 and rank_score(hints[name][live])>0
        if extend:
            refinements -= 1
        def value(x):
            if x not in data:
                data[x] = read(name,x)
            return data[x]
        event = work.visit(name,value,ask,policy='all' if extend else 'sample')
        event['reads'] = len(data)
        path.append(event)
    return work,path


def rank_score(values):
    return round(float(values.max()-values.mean()),9)
