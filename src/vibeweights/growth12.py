"""Growing private heads from a stream of teachers. Does not import the examiner."""
from copy import deepcopy
from functools import lru_cache
from hashlib import sha256
from itertools import combinations, product
import json
import math

from . import head12 as h


def encode(data):
    return json.dumps(data, sort_keys=True, allow_nan=False, separators=(',',':')).encode('ascii')


def digest(data):
    return sha256(encode(data)).hexdigest()


def infer(head, x):
    if head is None:
        h._input(x)
        return None
    return int(h.score(head,x)>1e-10)


def _points(xs):
    if type(xs) not in (list,tuple) or not xs:
        raise ValueError('missing questions')
    for x in xs:
        h._input(x)
    if len(set(xs))!=len(xs):
        raise ValueError('duplicate questions')


@lru_cache(maxsize=32)
def _basis(xs):
    """Signed inputs, pair interactions and compositions of up to three literals."""
    import numpy as np
    weights = []
    for j in range(21):
        for sign in (-1,1):
            w = [0]*22
            w[j] = sign
            weights.append(w)
    for width in (2,3):
        for group in combinations(range(6),width):
            for signs in product((-1,1),repeat=width):
                for threshold in range(1-width,width,2):
                    w = [0]*22
                    for j,v in zip(group,signs):
                        w[j] = v
                    w[-1] = threshold
                    weights.append(w)
    # Learn asymmetric combinations by giving one feature a second vote.
    for group in combinations(range(6),3):
        for first in group:
            for signs in product((-1,1),repeat=3):
                for bias in (-1,1):
                    w = [0]*22
                    for j,v in zip(group,signs):
                        w[j] = v*(1+(j==first))
                    w[-1] = bias
                    weights.append(w)
    patterns = np.array([h._features(x,'hidden')+[1] for x in xs])
    votes = np.where(np.array(weights)@patterns.T>0,1.,-1.)
    centered = votes-votes.mean(axis=1,keepdims=True)
    norm = np.maximum(1.,np.linalg.norm(centered,axis=1,keepdims=True))
    return weights,votes,centered/norm


def sparse(xs, deltas, soft):
    """Choose a signed threshold neuron by agreement or normalized logit contrast."""
    import numpy as np
    _points(xs)
    if len(xs)!=len(deltas) or any(type(v) not in (float,int) or not math.isfinite(v) for v in deltas):
        raise ValueError('invalid observations')
    weights,votes,contrast = _basis(tuple(xs))
    y = np.asarray(deltas,dtype=float)
    if soft:
        scores = contrast@(y-y.mean())
    else:
        scores = votes@np.where(y>0,1.,-1.)
    w = weights[int(np.round(scores,10).argmax())]
    size = 21 if any(w[6:-1]) else 6
    return dict(kind='hidden' if size==21 else 'linear',weights=w[:size],bias=w[-1])


def propose(xs, deltas, latent=None):
    """One source, one task. No feedback or exam available to this step."""
    import numpy as np
    _points(xs)
    hard = sparse(xs,deltas,False)
    rows = [(x,int(v>0)) for x,v in zip(xs,deltas,strict=True)]
    models = dict(linear=h.fit(rows,'linear'), hidden=h.fit(rows,'hidden'),
                  rule=hard, contrast=sparse(xs,deltas,True))
    if latent is not None:
        if (len(latent)!=len(xs) or any(len(row)!=32 or any(type(i) is not int or
                abs(i)>127 for i in row) for row in latent)):
            raise ValueError('projection shape or value')
        z = np.asarray(latent,dtype=float)
        z -= z.mean(axis=0)
        # Auxiliary similarity graph. Never retain the rows or require them at inference.
        z /= np.maximum(1.,np.linalg.norm(z,axis=1,keepdims=True))
        gram = z@z.T
        np.fill_diagonal(gram,0.)
        logits = np.asarray(deltas)
        centered = logits-logits.mean()
        filtered = centered + (gram@centered)/np.maximum(1.,np.abs(gram).sum(axis=1))
        models['latent'] = sparse(xs,filtered.tolist(),True)
    return models


def ticket(source, task, xs, deltas, controls, latent=None):
    _points(controls)
    if set(xs)&set(controls):
        raise ValueError('control leakage')
    if not all(type(v) is str and v for v in (task,source)):
        raise ValueError('invalid identity')
    models = propose(xs,deltas,latent)
    return dict(source=source,task=task,inputs=digest([xs,deltas,latent]),
                questions=list(controls),models=models,
                predictions={k:[infer(m,x) for x in controls] for k,m in models.items()})


def review(proposal, receipt, marks):
    """Delayed trusted binary labels. Caller stores the receipt outside the ticket."""
    if digest(proposal)!=receipt:
        raise ValueError('proposal changed')
    keys = proposal['questions']
    _points(keys)
    if (type(marks) is not dict or set(marks)!=set(keys)
            or any(type(y) is not int or y not in (0,1) for y in marks.values())):
        raise ValueError('invalid feedback')
    if set(proposal['predictions'])!=set(proposal['models']):
        raise ValueError('missing prediction')
    result = []
    for method,head in proposal['models'].items():
        answers = [infer(head,x) for x in keys]
        if answers!=proposal['predictions'][method]:
            raise ValueError('different calculation')
        hits = sum(y==marks[x] for x,y in zip(keys,answers,strict=True))
        result.append(dict(task=proposal['task'],source=proposal['source'],method=method,
            cell=deepcopy(head),hits=hits,total=len(keys),receipt=receipt,
            evidence=digest(marks)))
    return sorted(result,key=lambda r:(-r['hits'],size(r['cell']),r['method']))


def size(cell):
    return sum(v!=0 for v in cell['weights'])+int(cell['bias']!=0)


def select(groups, policy='select', method=None):
    """Replay immutable offers in host order. Earlier incumbents win ties."""
    if policy not in ('select','first','last','strict'):
        raise ValueError('selection policy')
    active,seen,controls = {},set(),{}
    for group in groups:
        if not group:
            raise ValueError('empty review')
        first = group[0]
        task = first['task']
        key = (task,first['source'])
        if key in seen or controls.setdefault(task,first['evidence'])!=first['evidence']:
            raise ValueError('duplicate offer or changing controls')
        seen.add(key)
        for row in group:
            if (not h.valid(row['cell']) or type(row['hits']) is not int
                    or type(row['total']) is not int or not 0<=row['hits']<=row['total']
                    or row['total']<1 or any(row[k]!=first[k] for k in
                    ('source','task','receipt','evidence','total'))):
                raise ValueError('inconsistent review')
        options = [r for r in group if method is None or r['method']==method]
        if not options:
            continue
        best = min(options,key=lambda r:(-r['hits'],size(r['cell']),r['method']))
        if policy=='strict' and 4*best['hits']<3*best['total']:
            continue
        old = active.get(task)
        if old is not None and best['total']!=old['total']:
            raise ValueError('changed panel size')
        if old is None or policy=='last' or (policy!='first' and best['hits']>old['hits']):
            active[task] = deepcopy(best)
    return active


def detach(active):
    """Remove origins, decisions and feedback. Keep only executable parameters."""
    result = {}
    for task,row in active.items():
        if task!=row['task'] or not h.valid(row['cell']):
            raise ValueError('invalid routing')
        result[task] = deepcopy(row['cell'])
    return result


def restore(raw, expected):
    """Only take an externally bound archive, never a self-asserted receipt."""
    if type(raw) is not bytes or sha256(raw).hexdigest()!=expected:
        raise ValueError('archive mismatch')
    offers = json.loads(raw)
    if type(offers) is not list:
        raise ValueError('bad archive')
    select(offers)
    return offers


def withdraw(offers, sources, policy='strict'):
    """Rebuild from remaining independently fitted offers. Do not edit the parents."""
    existing = {group[0]['source'] for group in offers}
    if not isinstance(sources, (list,tuple,set)) or not set(sources)<=existing:
        raise ValueError('unknown source')
    return select([group for group in offers if group[0]['source'] not in sources],policy)
