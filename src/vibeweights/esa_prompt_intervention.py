"""Prospective paired instruction ablation on the original failed source.
Not a new held test, training material, or a source qualification.
"""
import numpy as np
from .esa_public_cohort import manifest

EDITS={
    "recall-a":("; if unknown, say Unknown.","."),
    "recall-b":("; say Unknown if unknown.","."),
    "apply-a":(" If unknown, say Unknown.",""),
    "apply-b":(" Reply Unknown if the rule is unknown.",""),
    "unknown":(" If unknown, answer Unknown.",""),
    "scope":(" Answer Unknown if unknown.",""),
}
IDS=tuple(EDITS)

def paired_rows():
    by={r["id"]:r for r in manifest("capsule")["payload"]["held"]}
    pairs=[]
    for id in IDS:
        original=by[id].copy();suffix,replacement=EDITS[id]
        if not original["prompt"].endswith(suffix):
            raise ValueError("unexpected original prompt suffix")
        variant=dict(original,prompt=original["prompt"][:-len(suffix)]+replacement)
        pairs.append(dict(id=id,original=original,ablation=variant))
    if len({r[arm]["prompt"] for r in pairs for arm in ("original","ablation")})!=2*len(IDS):
        raise ValueError("distinct fixed prompt pairs required")
    return pairs

def feature_metrics(x,y,left,right):
    x,y,a,b=[np.asarray(v,dtype=np.float64) for v in (x,y,left,right)]
    if (x.ndim!=1 or y.shape!=x.shape or a.ndim!=2 or b.ndim!=2
        or b.shape[0]!=x.size or a.shape[1]!=b.shape[1] or b.shape[1]!=4
        or not all(np.isfinite(v).all() for v in (x,y,a,b))):
        raise ValueError("matched finite actual native inputs and factor matrices")
    q,s,_=np.linalg.svd(b,full_matrices=False)
    if s[-1]<=s[0]*1e-8:raise ValueError("nondegenerate original basis")
    def describe(v):
        n=float(np.linalg.norm(v))
        if not n:raise ValueError("nonzero native activation")
        return dict(input_norm=n,basis_energy_fraction=float(np.linalg.norm(q.T@v)**2/n**2),
                    intended_residual_norm=float(np.linalg.norm(a@(b.T@v))))
    u,v=describe(x),describe(y)
    return dict(original=u,ablation=v,
        input_cosine=float(np.dot(x,y)/(u["input_norm"]*v["input_norm"])),
        input_difference_relative=float(np.linalg.norm(y-x)/u["input_norm"]),
        intended_residual_difference_norm=float(np.linalg.norm(a@(b.T@(y-x)))),
        actual_native_input_identity=bool(np.array_equal(x,y)))
