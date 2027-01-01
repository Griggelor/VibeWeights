"""Lossless for monotone, trusted judgements. Undo evidence, keep experience."""
import itertools
import json
from pathlib import Path
import sys
import numpy as np
from vibeweights import growth12 as g
import active
import stream
import study as s
import continuity

ROOT = Path(__file__).resolve().parent


def live_indices(teach,extra,labels):
    keys = tuple(teach)+tuple(extra)
    weights,votes,_ = active.library(tuple(teach),tuple(extra))
    live = np.arange(len(weights))
    for x,y in labels.items():
        if x not in keys or type(y) is not int or y not in (0,1):
            raise ValueError('bad constraint')
        live = live[votes[live,keys.index(x)]==2*y-1]
    if not len(live):
        raise ValueError('incompatible experience')
    return live


def pack(state,support):
    return dict(binding=state['binding'],labels=state['labels'],support=support)


def restore(data,receipt,teach,extra,omit=()):
    if g.sha256(data).hexdigest()!=receipt:
        raise ValueError('corrupt state')
    saved = json.loads(data)
    state = stream.begin(teach,extra)
    parts = saved['support']
    if (state['binding']!=saved['binding'] or not set(omit)<=parts.keys()
            or any(not k for k in parts)):
        raise ValueError('wrong basis or source')
    state['labels'] = saved['labels']
    live = live_indices(teach,extra,state['labels'])
    envelope = np.zeros(len(state['envelope']))
    kept = {}
    for name,row in parts.items():
        v = np.asarray(row,dtype=float)
        if (v.shape!=live.shape or not np.isfinite(v).all() or np.any(v<0)
                or np.any(v>1.000000001)):
            raise ValueError('invalid support')
        if name not in omit:
            kept[name] = row
            envelope[live] = np.maximum(envelope[live],v)
    state.update(envelope=envelope.tolist(),sources=list(kept))
    return state,live,kept


def select(state,teach,extra):
    name = '_read'
    while name in state['sources']:
        name += '_'
    return stream.advance(state,g.digest(state),teach,extra,name,None,None,budget=0)['child']


def extend(raw,receipt,teach,extra,name,deltas,judge):
    state,live,parts = restore(raw,receipt,teach,extra)
    new = stream.advance(state,g.digest(state),teach,extra,name,deltas,judge)
    remaining = live_indices(teach,extra,new['labels'])
    ix = np.searchsorted(live,remaining)
    reduced = {k:np.asarray(v)[ix].tolist() for k,v in parts.items()}
    reduced[name] = active.hints(tuple(teach),[deltas])[remaining].tolist()
    return pack(new,reduced),new['child']


def audit(hosts):
    teach,extra = s.TEACH,s.CHECK
    original = json.loads((ROOT/'continuity.json').read_bytes())
    sizes = [0]*4
    counts = [0]*4
    subsets = {'/'.join(keys):{} for n in range(5) for keys in itertools.combinations(hosts,n)}
    for i,task in enumerate(s.TASKS):
        seen = {}
        def judge(x):
            if x not in teach+extra or x in seen:
                raise ValueError('invalid query')
            seen[x] = s.exam.label(task,x)
            return seen[x]
        rows = {k:d['deltas'][24*i:24*(i+1)] for k,d in hosts.items()}
        state = pack(stream.begin(teach,extra),{})
        for j,(k,row) in enumerate(rows.items()):
            state,cell = extend(g.encode(state),g.digest(state),teach,extra,k,row,judge)
            if cell!=original['stages'][j][task] or state['labels']!=seen:
                raise ValueError('different learning path')
            sizes[j] += len(g.encode(state))
            counts[j] += len(state['support'][k])
        if seen!=original['transcript'][task]:
            raise ValueError('different transcripts')
        for label,models in subsets.items():
            kept = label.split('/') if label else []
            plain,_,parts = restore(g.encode(state),g.digest(state),teach,extra,rows.keys()-set(kept))
            head = select(plain,teach,extra)
            # Independent full-width replay with the exact same fixed local labels.
            ref = stream.begin(teach,extra)
            ref.update(labels=seen,envelope=active.hints(tuple(teach),[rows[k] for k in kept]).tolist())
            if head!=select(ref,teach,extra) or set(parts)!=set(kept):
                raise ValueError('withdrawal mismatch')
            models[task] = head
        for bad in [g.encode(state)+b' ', b'{}']:
            try:
                restore(bad,g.digest(state),teach,extra)
            except ValueError:
                continue
            raise ValueError('accepted modified state')
    return sizes,counts,subsets


def run():
    hosts = {k:s.read(k) for k in s.SOURCES}
    sizes,counts,subsets = audit(hosts)
    print('bytes',sizes,'survivors',counts)
    paths = {}
    for name in ['local','shift','four',*hosts]:
        stages = [{} for _ in hosts]
        bits = [0]*len(hosts)
        for i,t in enumerate(s.TASKS):
            rows = {k:d['deltas'][24*i:24*(i+1)] for k,d in hosts.items()}
            if name in rows:
                # Single model present from the first stage onwards.
                incoming = [(name,rows[name])]+[(k,None) for k in rows if k!=name]
            elif name=='four':
                incoming = rows.items()
            else:
                incoming = [(k,v[5:]+v[:5] if name=='shift' else None) for k,v in rows.items()]
            def ask(x):
                if x not in s.TEACH+s.CHECK:
                    raise ValueError('exam query')
                return s.exam.label(t,x)
            for j,state in enumerate(stream.replay(s.TEACH,s.CHECK,incoming,ask)):
                stages[j][t] = state['child']
                bits[j] += len(state['labels'])
        paths[name] = stages,bits
    all_stages = [stage for stages,_ in paths.values() for stage in stages]+list(subsets.values())
    cold = s.evaluate_later({g.digest(c):c for stage in all_stages for c in stage.values() if c})
    scores = {}
    for k,(stages,bits) in paths.items():
        scores[k] = [dict(**r,bits=b) for r,b in zip(continuity.score(stages,s.TEST,cold),bits,strict=True)]
        print(k,[r['right'] for r in scores[k]],bits)
    withdrawal = {k:continuity.score([stage],s.TEST,cold)[0]['right'] for k,stage in subsets.items()}
    print('fixed history',withdrawal)
    return dict(bytes=sizes,survivors=counts,scores=scores,fixed_history=withdrawal)


if __name__=='__main__':
    raw = g.encode(run())+b'\n'
    path = ROOT/'compact.json'
    if sys.argv[1:]==['--record']:
        path.write_bytes(raw)
    elif raw!=path.read_bytes():
        raise ValueError('different compact replay')
