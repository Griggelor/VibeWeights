"""Portable independent local/group depth-head material using the existing
evolution checkpoint transport. A snapshot pins material, not proof of
learning history, native competence, or production admission.
"""
import json
import math
import torch
from .environment import identifier
from .latent_local_depth import LatentDepthHead,core_pin,pin,require
from .latent_group_depth import GroupDepthHead
from .adaptive_latent import AdaptiveLatentExpert
from .evolution_checkpoint import write_checkpoint,read_checkpoint

CONTRACT='latent-depth-material-v1'
LIMIT=16*1024**2

def mapping(experts):
    xs=tuple(experts)
    require(1<=len(xs)<=64 and all(type(e) is AdaptiveLatentExpert for e in xs)
            and len({e.id for e in xs})==len(xs),'exact depth material owners')
    return {e.id:e for e in xs}

def snapshot(experts,private,group):
    es=mapping(experts)
    require(type(private) is dict and type(group) is dict and set(private)==set(group)==set(es),
        'exact depth material head set')
    rows={}
    for owner,e in sorted(es.items()):
        row={'core_sha256':core_pin(e)}
        for name,heads,cls in [('private',private,LatentDepthHead),('group',group,GroupDepthHead)]:
            h=heads[owner];require(type(h) is cls,'exact depth material head kind');h.assert_live(e)
            row[name]=dict(weights=h.weights.tolist(),revision=h.revision,sha256=h.sha256)
        rows[owner]=row
    return rows

def save(path,experts,private,group,*,session,scope,evidence_sha256):
    identifier(session);identifier(scope)
    require(type(evidence_sha256) is str and len(evidence_sha256)==64
        and all(c in '0123456789abcdef' for c in evidence_sha256),'exact external evidence pin')
    xs=tuple(experts);rows=snapshot(xs,private,group)
    meta=dict(contract=CONTRACT,session=session,scope=scope,evidence_sha256=evidence_sha256,
        state_sha256=pin(rows),core_pins={k:v['core_sha256'] for k,v in rows.items()},
        history_included=False,admission=False)
    raw=json.dumps(rows,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
    require(len(raw)<=LIMIT//2,'bounded depth material bytes')
    return write_checkpoint(path,{'depth-heads.json':raw},meta)

def load(path,experts,*,expected_sha256,session,scope,evidence_sha256):
    identifier(session);identifier(scope)
    xs=tuple(experts);es=mapping(xs)
    manifest,files=read_checkpoint(path,expected_sha256=expected_sha256,limit=LIMIT)
    m=manifest['metadata']
    require(set(files)=={'depth-heads.json'} and set(m)=={'contract','session','scope','evidence_sha256',
        'state_sha256','core_pins','history_included','admission'} and m['contract']==CONTRACT
        and m['session']==session and m['scope']==scope and m['evidence_sha256']==evidence_sha256
        and m['core_pins']=={k:core_pin(e) for k,e in es.items()}
        and m['history_included'] is False and m['admission'] is False,'exact depth material scope/core binding')
    try:rows=json.loads(files['depth-heads.json'])
    except (ValueError,TypeError) as exc:
        from .abi import ContractError
        raise ContractError('depth material payload') from exc
    require(type(rows) is dict and set(rows)==set(es) and pin(rows)==m['state_sha256'],'exact depth material state')
    private={};group={}
    for k,e in sorted(es.items()):
        row=rows[k]
        require(type(row) is dict and set(row)=={'core_sha256','private','group'}
            and row['core_sha256']==core_pin(e),'exact depth owner state')
        for name,heads,cls in [('private',private,LatentDepthHead),('group',group,GroupDepthHead)]:
            h=cls(e);v=row[name]
            require(type(v) is dict and set(v)=={'weights','revision','sha256'}
                and type(v['revision']) is int and v['revision']>=0
                and type(v['weights']) is list and len(v['weights'])==h.weights.numel()
                and all(type(a) in (int,float) and math.isfinite(a) for a in v['weights']),
                'bounded depth head snapshot')
            h.weights=torch.tensor(v['weights'],dtype=torch.float32)
            h.revision=v['revision'];h.sha256=v['sha256'];h.assert_live(e);heads[k]=h
    require(snapshot(xs,private,group)==rows,'exact independent restored depth material')
    return private,group,m
