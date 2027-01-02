"""Probe selection and delayed, request-specific decisions for detached operators."""
from copy import deepcopy
from functools import lru_cache
import json
import math
from uuid import uuid4

from . import explore12 as e
from . import phrasing12 as language


def _pairs(xs):
    if not xs:
        raise ValueError('empty pairs')
    tag = e.kind(xs[0])
    if any(e.kind(x)!=tag for x in xs) or len({tuple(x) for x in xs})!=len(xs):
        raise ValueError('duplicate or mixed pairs')
    return tag


@lru_cache(maxsize=384)
def _fits(rows):
    return e.rank(rows)


def hypotheses(bank,rows,*,direct=False):
    """Use observations, never a lesson number. Ties prefer existing skills."""
    tag = _pairs([x for x,_ in rows])
    if any(type(y) is not str for x,y in rows):
        raise ValueError('bad response')
    choices = []
    for m in (e.seed() if direct else bank):
        if m[0]==tag:
            choices.append((sum(bool(y) and e.infer(m,x)==y for x,y in rows),m))
    known = [m for n,m in choices]
    if len(rows)>=2:
        choices.extend((n,m) for n,m in _fits(tuple((tuple(x),y) for x,y in rows)) if m not in known)
    return deepcopy(sorted(choices,key=lambda p:-p[0]))


def question(bank,pool,rows):
    """Choose a fresh argument pair separating the best competing explanations."""
    tag = _pairs(pool)
    if any(tuple(x) not in set(map(tuple,pool)) for x,_ in rows):
        raise ValueError('unknown pair')
    previous = [x for x,y in rows]
    unused = [x for x in pool if tuple(x) not in set(map(tuple,previous))]
    if not unused:
        raise ValueError('pool exhausted')
    if rows:
        options = hypotheses(bank,rows)
        limit = options[min(len(options)-1,1)][0] if options else 0
        models = [m for n,m in options if n>=limit]
    else:
        models = [m for m in bank if m[0]==tag]
    return e.distinguish(models,unused,previous)


class Batch:
    """One frozen parent and any number of interleaved requests.

    Replies refer to one exact proposition, including its inputs and prediction.
    Finish is atomic. Missing bits must be explicitly submitted as None.
    """
    def __init__(self,bank):
        self._session = uuid4().hex
        self._bank = deepcopy(bank)
        self._pending = {}
        self._replies = {}
        self._closed = False

    def begin(self,request,text,rows,checks,*,direct=False):
        if (self._closed or type(request) is not str or not request.strip() or
                type(text) is not str or not text.strip() or request in self._pending or
                len(checks)!=4 or type(direct) is not bool):
            raise ValueError('invalid request')
        _pairs([x for x,_ in rows]+list(checks))
        choices = hypotheses(self._bank,rows,direct=direct)[:2]
        if len(choices)!=2 or choices[0][1]==choices[1][1]:
            raise ValueError('need two alternatives')
        payload = [self._session,request,text,e.digest(self._bank),rows,checks,choices,direct]
        signature = e.digest(payload)
        proposals = []
        for j,x in enumerate(checks):
            predicted = e.infer(choices[j//2][1],x)
            token = e.digest([signature,j,predicted])
            proposals.append((token,tuple(x),predicted))
        self._pending[request] = (text,choices,proposals)
        self._replies.update({t:[] for t,x,y in proposals})
        return list(proposals)

    def reply(self,token,bit):
        if (self._closed or type(token) is not str or token not in self._replies or
                self._replies[token] or (bit is not None and type(bit) is not bool)):
            raise ValueError('unbound, repeated or invalid reply')
        self._replies[token].append(bit)

    def finish(self):
        if self._closed or not self._pending or not all(self._replies.values()):
            raise ValueError('incomplete or closed batch')
        models = {e.digest(m):m for m in self._bank}
        decisions = {}
        bindings = []
        additions = {}
        for key,(text,options,proposals) in sorted(self._pending.items()):
            votes = [self._replies[t][0] for t,x,y in proposals]
            winners = [j for j in range(2) if all(v is True for v in votes[2*j:2*j+2])]
            decision = dict(status='ambiguous' if winners else 'open',skill=None)
            if len(winners)==1:
                j = winners[0]
                hits,cell = options[j]
                ident = e.digest(cell)
                if ident in models or hits>=2:
                    status = 'known' if ident in models else 'new'
                    if status=='new':
                        additions[ident] = cell
                    bindings.append([text,ident])
                    decision.update(skill=ident,status=status,choice=j)
            decisions[key] = decision
        result = dict(bank=self._bank+[additions[k] for k in sorted(additions)],
                      decisions=decisions,bindings=sorted(bindings))
        self._closed = True
        return deepcopy(result)


def export(result):
    fields = dict(bank=result['bank'],head=language.fit(result['bindings']))
    return e.encode(dict(**fields,checksum=e.digest(fields)))


def _valid(head):
    if (type(head) is not dict or set(head)!={'version','weights','idf'}
            or type(head['version']) is not int or head['version']!=1
            or type(head['weights']) is not dict or type(head['idf']) is not dict):
        return False
    vocab = head['idf']
    if any(type(w) is not float or not math.isfinite(w) or w<1 for w in vocab.values()):
        return False
    for row in head['weights'].values():
        if (type(row) is not dict or not row.keys()<=vocab.keys()
                or any(type(w) is not float or not 0<w<=1 for w in row.values())
                or math.fsum(w*w for w in row.values())>1+1e-10):
            return False
    return True


def load(raw):
    obj = json.loads(raw)
    if (type(obj) is not dict or e.encode(obj)!=raw or set(obj)!={'bank','head','checksum'}
            or type(obj['bank']) is not list or not _valid(obj['head'])):
        raise ValueError('bad encoding or invalid text model')
    if obj.pop('checksum')!=e.digest(obj):
        raise ValueError('changed state')
    models = {e.digest(m):m for m in obj['bank']}
    if (len(models)!=len(obj['bank']) or not set(obj['head']['weights'])<=models.keys()):
        raise ValueError('broken binding')
    for cell in models.values():
        if type(cell) is not list or len(cell)!=3:
            raise ValueError('bad operator')
        e.infer(cell,('1','2') if cell[0]=='number' else ('one','two'))
    return models,obj['head']


def route(student,text,x,*,guard=True):
    models,head = student
    tag = e.kind(x)
    scores = [(score,k) for score,k in language.rank(head,text) if models[k][0]==tag]
    if not scores:
        return None
    best,ident = scores[0]
    runner = scores[1][0] if len(scores)>1 else 0
    if best<=runner or guard and (best<.18 or best-runner<.08):
        return None
    return ident


def boundary_checks(bank,rows,checks,ties):
    """Probe equality and a change of winner whenever a length rule is proposed."""
    result = list(checks)
    tag = _pairs(result+list(ties)+[x for x,y in rows])
    if len(result)!=4 or len(ties)!=2:
        raise ValueError('bad challenge pool')
    if tag=='word':
        for j,(_,m) in enumerate(hypotheses(bank,rows)[:2]):
            if m[1]=='length':
                tie = ties[j]
                u,v = result[2*j]
                if tie[0]==tie[1] or len(tie[0])!=len(tie[1]) or len(u)<=len(v):
                    raise ValueError('need distinct tied words and unequal lengths')
                result[2*j:2*j+2] = [tie,(v,u)]
    _pairs(result+[x for x,y in rows])
    return result
