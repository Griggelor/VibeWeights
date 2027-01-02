"""Private competing learners with one budget, versioned labels and delayed credit."""
from dataclasses import dataclass
import json
import math
from uuid import uuid4

import numpy as np
from . import choice12 as c, growth12 as g


def _bit(y):
    if type(y) is not int or y not in (0,1):
        raise ValueError('expected binary feedback')
    return y


def _natural(n):
    if type(n) is not int or n<0:
        raise ValueError('expected natural number')
    return n


@dataclass(frozen=True)
class Decision:
    heads: tuple
    features: tuple
    credit: tuple
    winner: int
    count: int

    @property
    def head(self):
        return self.heads[self.winner] if self.heads else None


# These statistics are computed before asking the next question. The meta-model
# has no branch ID, task ID, raw input bits, correctness key or model identity.
FEATURES = ('local','pool','accuracy','recent','changes','confidence','support',
            'agreement','distance','simplicity','lead','survival','margin','new','coverage','certainty')


def _params(coefficients):
    w = tuple(coefficients)
    if len(w)!=len(FEATURES) or any(type(x) not in (float,int) or abs(x)>1e6
                                    or not math.isfinite(x) for x in w):
        raise ValueError('invalid selector')
    return w


class Paths:
    """One local problem. Resume without raw measurements, models or callbacks.

    Order for scoring is the order of issued questions. Replies can arrive out
    of order. Unsettled suffixes cannot affect the exported decision.
    """
    def __init__(self,teach,extra,streams,coefficients):
        keys = tuple(teach)+tuple(extra)
        streams = tuple(streams)
        g._points(keys)
        n = len(teach)
        if n<4 or not extra or any(len(row)!=n for row in streams):
            raise ValueError('invalid teaching panel')
        votes = c._space(keys)[1]
        signals = [np.rint(c._support(votes,row)*1000000).astype(int).tolist()
                   for row in streams]
        self._setup(keys,n,signals,coefficients,uuid4().hex)
        self._events = []

    def _setup(self,keys,n,signals,coefficients,session):
        g._points(keys)
        if (_natural(n)<4 or n>=len(keys) or type(session) is not str or len(session)!=32
                or any(x not in '0123456789abcdef' for x in session)):
            raise ValueError('invalid session')
        self.keys = tuple(keys)
        self._weights,self._votes,self._prior = c._space(self.keys)
        self._binding = c._binding(self.keys,n)
        self._n = n
        self._params = _params(coefficients)
        self._session = session
        self._signals = tuple(tuple(row) for row in signals)
        if any(len(row)!=len(self._weights) or any(_natural(x)>1000000 for x in row)
               for row in self._signals):
            raise ValueError('invalid support')
        layers = [np.zeros(len(self._weights))]
        if signals:
            data = np.array(signals,dtype=float)*1e-6
            layers.extend([data.max(axis=0),*data])
        self._hints = np.stack(layers)
        self._scores = self._prior[None,:]+8*self._hints
        self._cache = None

    def _ticket(self,j):
        return self._session+'-'+str(j)

    @property
    def history(self):
        return tuple((self._ticket(j),self.keys[j],y,rev) for j,y,rev in self._events)

    def issue(self):
        """Reserve one fresh input. None means no known discriminating probe."""
        state,live = self._compute()
        used = {j for j,_,_ in self._events}
        free = [j for j in range(len(self.keys)) if j not in used]
        if not free or len(live)<2:
            return None
        # The local warm-up is identical across treatments. Afterwards every
        # path gets the same new evidence, with no second charge per candidate.
        scores = self._scores[:,live] if state.count>=4 else self._scores[:1,live]
        mass = np.exp2(scores-scores.max(axis=1,keepdims=True))
        mixture = (mass/mass.sum(axis=1,keepdims=True)).mean(axis=0)
        imbalance = abs(np.einsum('i,ij->j',mixture,self._votes[np.ix_(live,free)]))
        if min(imbalance)>=1-1e-12:
            return None
        j = free[int(np.argmin(np.round(imbalance,9)))]
        self._events.append((j,None,0))
        return self._ticket(j),self.keys[j]

    def reply(self,ticket,value,*,revision=1):
        """Use revision 2+ only to explicitly correct an earlier verdict."""
        _bit(value)
        _natural(revision)
        if type(ticket) is not str:
            raise ValueError('invalid ticket')
        for pos,(j,y,rev) in enumerate(self._events):
            if ticket==self._ticket(j):
                if revision!=rev+1 or y==value:
                    raise ValueError('stale or duplicate verdict')
                self._events[pos] = j,value,revision
                self._cache = None
                return
        raise ValueError('foreign ticket')

    def _compute(self):
        if self._cache is not None:
            return self._cache
        live = np.arange(len(self._weights))
        size = len(self._scores)
        credits = np.zeros(size)
        recent = np.zeros(size)
        moves = np.zeros(size)
        previous = None
        anchor = None
        count = since = 0
        for j,y,_ in self._events:
            if y is None:
                break
            if count>=4 and len(live):
                # Forecast is scored before filtering any candidate on this bit.
                hit = (self._votes[previous,j]==2*y-1).astype(float)
                credits += hit
                recent = .5*recent+.5*hit
                since += 1
            count += 1
            live = live[self._votes[live,j]==2*y-1]
            if not len(live):
                continue
            best = live[np.argmax(np.round(self._scores[:,live],9),axis=1)]
            if count==4:
                anchor = best[0]
            if since:
                moves += previous!=best
            previous = best
        if not count or not len(live):
            decision = Decision((),(),(),0,count)
        else:
            heads = tuple(c._head(self._weights[i]) for i in best)
            if anchor is None:
                anchor = best[0]
            agreement = self._votes[best]
            mean = agreement.mean(axis=0)
            # How much of each proposal is supported by the full set of
            # plausible alternatives, including ones no branch currently leads?
            mass = np.exp2(self._scores[:,live]-self._scores[:,live].max(axis=1,keepdims=True))
            posterior = (mass/mass.sum(axis=1,keepdims=True))@self._votes[live]
            consensus = posterior.mean(axis=0)
            rows = []
            for k,i in enumerate(best):
                scores = self._scores[k,live]
                probs = np.exp2(scores-scores.max())
                confidence = 1/probs.sum()
                margin = 1. if len(probs)<2 else 1.-np.partition(probs,-2)[-2]
                vector = (int(k==0),int(k==1),credits[k]/max(1,since),recent[k],
                          moves[k]/max(1,since),confidence,self._hints[k,i],
                          np.mean(agreement[k]*mean),np.mean(agreement[k]!=self._votes[anchor]),
                          1/np.count_nonzero(self._weights[i]),
                          (credits[k]-credits[0])/max(1,since),int(i==anchor),margin,
                          np.mean(agreement[k]!=agreement[0]),
                          np.mean(agreement[k]*consensus),np.mean(abs(posterior[k])))
                rows.append(tuple(round(float(v),9) for v in vector))
            ranking = [round(sum(a*b for a,b in zip(row,self._params,strict=True)),8)
                       for row in rows]
            # Do not release a host path until it has faced two later questions.
            # Resolve exact score ties by content rather than source position.
            winner = 0 if since<2 else max(range(size),key=lambda k:(ranking[k],k==0,-int(best[k])))
            decision = Decision(heads,tuple(rows),tuple(map(int,credits)),winner,count)
        self._cache = decision,live
        return self._cache

    def decision(self):
        state,_ = self._compute()
        # A caller modifying a returned weight vector cannot change the learner.
        return Decision(tuple(json.loads(g.encode(state.heads))),state.features,
                        state.credit,state.winner,state.count)

    def dump(self):
        body = dict(session=self._session,binding=self._binding,events=self._events,
                    signals=self._signals,params=self._params)
        return g.encode(dict(paths=1,body=body,checksum=g.digest(body)))

    @classmethod
    def load(cls,raw,teach,extra,coefficients):
        try:
            body = json.loads(raw)['body']
            obj = cls.__new__(cls)
            obj._setup(tuple(teach)+tuple(extra),len(teach),body['signals'],
                       coefficients,body['session'])
            obj._events = []
            seen = set()
            for j,y,rev in body['events']:
                if (_natural(j)>=len(obj.keys) or j in seen
                        or (_natural(rev)==0)!=(y is None)):
                    raise ValueError('invalid question record')
                if y is not None:
                    _bit(y)
                seen.add(j)
                obj._events.append((j,y,rev))
            if obj.dump()!=raw:
                raise ValueError('changed checkpoint or contract')
            return obj
        except (KeyError,TypeError,IndexError) as err:
            raise ValueError('malformed checkpoint') from err
