"""Research-only repeated versus deferred BF16 materialization, bounded tiles."""
import numpy as np
from .esa_rounding import bf16_encode,bf16_decode,digest

HISTORIES={
    "coherent":(1,)*32,
    "alternating":(1,-1)*16,
    "reversal":(1,)*16+(-1,)*16,
}
CHECKPOINTS=(1,4,8,16,32)

def compare(parent,a,b,signs,checkpoints=CHECKPOINTS,block=(128,1024)):
    p,a,b=map(np.asarray,(parent,a,b))
    if (p.ndim!=2 or p.dtype!=np.uint16 or min(p.shape)<1
        or a.dtype!=np.float32 or b.dtype!=np.float32 or a.ndim!=2 or b.ndim!=2
        or (a.shape[0],b.shape[0])!=p.shape or not 1<=a.shape[1]==b.shape[1]<=16
        or not np.isfinite(a).all() or not np.isfinite(b).all()):
        raise ValueError("finite compatible BF16 parent and FP32 factors required")
    if (type(signs) is not tuple or not 1<=len(signs)<=64 or any(type(s) is not int or s not in (-1,1) for s in signs)
        or type(checkpoints) is not tuple or not checkpoints or tuple(sorted(set(checkpoints)))!=checkpoints
        or any(type(k) is not int or not 1<=k<=len(signs) for k in checkpoints)
        or type(block) is not tuple or len(block)!=2 or any(type(k) is not int or not 1<=k<=2048 for k in block)):
        raise ValueError("bounded fixed history and checkpoints required")
    fields=("parent_sq","intended_sq","immediate_sq","deferred_sq","immediate_error_sq","deferred_error_sq")
    totals={k:{x:0. for x in fields} for k in checkpoints}
    counts={k:dict(coordinates=0,immediate_changed=0,deferred_changed=0,route_bit_mismatch=0,
                   immediate_parent_bit_mismatch=0,deferred_parent_bit_mismatch=0) for k in checkpoints}
    max_elements=0
    for i in range(0,p.shape[0],block[0]):
        for j in range(0,p.shape[1],block[1]):
            u,v=slice(i,i+block[0]),slice(j,j+block[1])
            base_bits=p[u,v];base=bf16_decode(base_bits)
            if not np.isfinite(base).all():raise ValueError("nonfinite parent")
            with np.errstate(over="raise",invalid="raise"):
                raw=a[u]@b[v].T
                if not np.isfinite(raw).all():raise ValueError("nonfinite delta")
                curr=base_bits.copy();net=0
                for step,s in enumerate(signs,1):
                    net+=s
                    curr=bf16_encode(bf16_decode(curr)+np.float32(s)*raw)
                    if step not in totals:continue
                    deferred=base_bits.copy() if net==0 else bf16_encode(base+np.float32(net)*raw)
                    base64=base.astype(np.float64);intended=net*raw.astype(np.float64)
                    di=bf16_decode(curr).astype(np.float64)-base64
                    dd=bf16_decode(deferred).astype(np.float64)-base64
                    for k,x in zip(fields,(base64,intended,di,dd,di-intended,dd-intended)):
                        totals[step][k]+=float(np.sum(x*x,dtype=np.float64))
                    c=counts[step]
                    for k,x in (("immediate_changed",di!=0),("deferred_changed",dd!=0),
                                ("route_bit_mismatch",curr!=deferred),("immediate_parent_bit_mismatch",curr!=base_bits),
                                ("deferred_parent_bit_mismatch",deferred!=base_bits)):
                        c[k]+=int(np.count_nonzero(x))
                    c["coordinates"]+=raw.size
                max_elements=max(max_elements,raw.size)
    rows=[]
    for k in checkpoints:
        norms={n.removesuffix("_sq")+"_norm":float(np.sqrt(v)) for n,v in totals[k].items()}
        target=norms["intended_norm"];parent_norm=norms["parent_norm"]
        rows.append(dict(step=k,net_coefficient=sum(signs[:k]),norms=norms,counts=counts[k],
            immediate_relative_error=norms["immediate_error_norm"]/target if target else None,
            deferred_relative_error=norms["deferred_error_norm"]/target if target else None,
            immediate_error_relative_parent=norms["immediate_error_norm"]/parent_norm if parent_norm else None,
            deferred_error_relative_parent=norms["deferred_error_norm"]/parent_norm if parent_norm else None))
    return dict(schema="esa1f.deferred.v1",shape=list(p.shape),parent_sha256=digest(p),
                left_sha256=digest(a),right_sha256=digest(b),signs=list(signs),rows=rows,
                block=list(block),max_block_elements=max_elements,
                intended_reference="sum of fixed block FP32 products in FP64",
                zero_net_policy="restore immutable original parent bits",
                semantic_evidence=False,admission=False)
