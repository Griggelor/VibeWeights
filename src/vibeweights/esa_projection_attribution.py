"""FP64 projection reference, distinct from native BF16 kernel execution."""
import numpy as np
from .esa_rounding import bf16_encode,bf16_decode

def vector_metrics(reference,actual):
    a,b=[np.asarray(x,dtype=np.float64) for x in (reference,actual)]
    if a.ndim!=1 or not a.size or a.shape!=b.shape or not np.isfinite(a).all() or not np.isfinite(b).all():
        raise ValueError("matched finite vector required")
    na,nb,ne=(float(np.linalg.norm(x)) for x in (a,b,b-a))
    return dict(reference_norm=na,actual_norm=nb,error_norm=ne,
                relative_error=ne/na if na else None,
                cosine=float(np.dot(a,b)/(na*nb)) if na and nb else None,
                reference_nonzero=int(np.count_nonzero(a)),actual_nonzero=int(np.count_nonzero(b)))

def round_bf16(x):
    return bf16_decode(bf16_encode(np.asarray(x,dtype=np.float32))).astype(np.float64)

def reference_projection(parent,child,x,a,b,block=128):
    p,c=np.asarray(parent),np.asarray(child)
    x,a,b=[np.asarray(v,dtype=np.float64) for v in (x,a,b)]
    if p.dtype!=np.uint16 or c.dtype!=np.uint16 or p.ndim!=2 or p.shape!=c.shape or min(p.shape)<1:
        raise ValueError("matched BF16 material")
    if x.ndim!=1 or x.shape[0]!=p.shape[1] or a.ndim!=2 or b.ndim!=2 or a.shape[0]!=p.shape[0] or b.shape[0]!=p.shape[1] or not 1<=a.shape[1]==b.shape[1]<=16:
        raise ValueError("projection factors/input mismatch")
    if type(block) is not int or not 1<=block<=512 or not all(np.isfinite(v).all() for v in (x,a,b)):
        raise ValueError("invalid bounded reference")
    y=np.empty(p.shape[0]);q=np.empty_like(y);d=a@(b.T@x)
    for i in range(0,p.shape[0],block):
        sl=slice(i,i+block)
        w=bf16_decode(p[sl]).astype(np.float64)
        v=bf16_decode(c[sl]).astype(np.float64)
        if not np.isfinite(w).all() or not np.isfinite(v).all():raise ValueError("nonfinite stored weights")
        y[sl]=w@x
        q[sl]=(v-w)@x
    if not all(np.isfinite(v).all() for v in (y,d,q)):raise ValueError("nonfinite reference")
    return y,d,q

def attribution(parent,child,x,a,b,native_base,native_factor,native_merged,bias=None):
    y,d,q=reference_projection(parent,child,x,a,b)
    if bias is not None:
        bias=np.asarray(bias,dtype=np.float64)
        if bias.shape!=y.shape or not np.isfinite(bias).all():raise ValueError("bias shape")
        y=y+bias
    base,factor,merged=[np.asarray(v,dtype=np.float64) for v in (native_base,native_factor,native_merged)]
    if any(v.shape!=y.shape or not np.isfinite(v).all() for v in (base,factor,merged)):
        raise ValueError("native output coverage")
    rounded_base=round_bf16(y)
    ideal_factor=round_bf16(y+d)
    ideal_merged=round_bf16(y+q)
    direct_prediction=round_bf16(base+d)
    return dict(weight_rounding_effect=vector_metrics(d,q),
                ideal_factor_activation_rounding=vector_metrics(d,ideal_factor-rounded_base),
                ideal_merged_activation_rounding=vector_metrics(q,ideal_merged-rounded_base),
                direct_activation_rounding=vector_metrics(d,direct_prediction-base),
                native_factor_delta=vector_metrics(d,factor-base),
                native_merged_delta=vector_metrics(d,merged-base),
                native_base_vs_reference=vector_metrics(rounded_base,base),
                native_factor_vs_direct_prediction=vector_metrics(direct_prediction-base,factor-base),
                native_merged_vs_reference=vector_metrics(ideal_merged-rounded_base,merged-base),
                reference_rounding="FP64 linear algebra then FP32 then BF16; not exact real-to-BF16 oracle",
                base_reference_mismatches=int(np.count_nonzero(base!=rounded_base)),
                factor_prediction_mismatches=int(np.count_nonzero(factor!=direct_prediction)),
                merged_reference_mismatches=int(np.count_nonzero(merged!=ideal_merged)))
