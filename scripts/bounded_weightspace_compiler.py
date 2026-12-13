"""LGM0 research-only bounded tensor constructor; no executable LLM proposals.

The caller supplies immutable FP32 materials and an independently set
absolute Frobenius budget. Results are additive deltas, never live updates.
"""
import hashlib
import json
import math
import re
import numpy as np

CONTRACT='dev468-bounded-weightspace-compiler-v1'
MAX_ELEMENTS=4_194_304
MAX_RANK=64
def require(ok,msg):
    if not ok: raise ValueError(msg)
def tensor(x,ndim):
    require(isinstance(x,np.ndarray) and x.dtype==np.dtype('float32') and x.ndim==ndim
            and 0<x.size<=MAX_ELEMENTS and all(s>0 for s in x.shape) and np.isfinite(x).all(),
            'bounded finite FP32 tensor required')
    return x
def digest(x):
    x=tensor(x,x.ndim)
    return hashlib.sha256(b'float32\0'+json.dumps(list(x.shape),separators=(',',':')).encode()+b'\0'
                          +np.ascontiguousarray(x,dtype='<f4').tobytes()).hexdigest()
def norm(x): return float(np.linalg.norm(x.astype(np.float64).ravel()))
def unit(x):
    x=tensor(x,1).astype(np.float64);n=norm(x)
    require(n>0 and math.isfinite(n),'nonzero direction required');return x/n
def strength(x):
    require(type(x) in (float,int) and math.isfinite(x) and 0<x<=1,'strength must be in (0,1]')
    return float(x)
def compile_delta(plan,materials,budget):
    require(type(plan) is dict and type(materials) is dict and type(budget) in (float,int)
            and math.isfinite(budget) and budget>0,'explicit caller budget and structured data required')
    schemas={'attenuate-output':{'op','base','direction','strength'},
             'attenuate-input':{'op','base','direction','strength'},
             'outer-product':{'op','base','left','right','strength'},
             'truncate-delta':{'op','base','delta','rank','strength'}}
    op=plan.get('op')
    require(type(op) is str and op in schemas and set(plan)==schemas[op],'allowlisted operation with exact schema')
    s=strength(plan['strength']);used={}
    def get(name,ndim):
        key=plan[name]
        require(type(key) is str and re.fullmatch('[a-zA-Z0-9_.-]{1,80}',key) and key in materials,'known material ID required')
        x=tensor(materials[key],ndim);used[key]=digest(x);return x
    base=get('base',2);W=base.astype(np.float64)
    if op=='attenuate-output':
        u=unit(get('direction',1));require(len(u)==W.shape[0],'output direction ABI')
        delta=-s*np.outer(u,u@W);rank=1
    elif op=='attenuate-input':
        u=unit(get('direction',1));require(len(u)==W.shape[1],'input direction ABI')
        delta=-s*np.outer(W@u,u);rank=1
    elif op=='outer-product':
        u,v=unit(get('left',1)),unit(get('right',1))
        require((len(u),len(v))==W.shape,'outer product ABI')
        delta=(s*budget)*np.outer(u,v);rank=1
    else:
        d=get('delta',2);rank=plan['rank']
        require(d.shape==W.shape and type(rank) is int and 1<=rank<=min(MAX_RANK,*W.shape),'bounded delta rank ABI')
        U,S,V=np.linalg.svd(d.astype(np.float64),full_matrices=False)
        # At a degenerate truncation boundary, the retained space is not unique.
        require(rank==len(S) or S[rank-1]-S[rank]>1e-10*max(1.,S[0]),'ambiguous SVD rank boundary')
        delta=s*(U[:,:rank]*S[:rank])@V[:rank]
    require(np.isfinite(delta).all() and norm(delta)>0,'nonzero finite candidate')
    out=delta.astype(np.float32)
    # Float32 may round above an exact budget; fixed tiny downscale for this
    # representation effect only. Do not repair genuine over-budget proposals.
    if norm(out)>budget and norm(delta)<=budget*(1+1e-14):
        out=(delta*(1-2e-7)).astype(np.float32)
    n=norm(out)
    require(0<n<=budget and np.isfinite(out).all(),'actual FP32 delta exceeds caller budget or is zero')
    require(all(digest(materials[k])==v for k,v in used.items()),'immutable inputs')
    receipt=dict(contract=CONTRACT,operation=op,plan=dict(plan),input_sha256=used,
                 base_sha256=digest(base),delta_sha256=digest(out),shape=list(out.shape),
                 algebraic_rank_bound=rank,delta_frobenius=n,budget=float(budget),
                 material='additive-candidate-only',gradient_steps=0,live_write=False,admission=False)
    return np.ascontiguousarray(out),receipt

def contrast_direction(positive,negative):
    p=tensor(positive,2);n=tensor(negative,2)
    require(p.shape[1]==n.shape[1],'common activation coordinates')
    d=p.astype(np.float64).mean(axis=0)-n.astype(np.float64).mean(axis=0)
    require(norm(d)>0,'nonzero activation contrast')
    return (d/norm(d)).astype(np.float32)
