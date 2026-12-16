"""Research-only factor-space streaming: no ambient dense delta construction."""
import json
import numpy as np


def pair(a, b):
    a, b = np.asarray(a), np.asarray(b)
    if a.ndim != 2 or b.ndim != 2 or a.shape[1] != b.shape[1] or a.shape[1] < 1:
        raise ValueError("incompatible factor pair")
    if min(a.shape[0], b.shape[0]) < 1 or a.dtype.kind not in "iuf" or b.dtype.kind not in "iuf":
        raise ValueError("invalid factor dtype or dimension")
    a, b = a.astype(np.float64, copy=True), b.astype(np.float64, copy=True)
    if not np.isfinite(a).all() or not np.isfinite(b).all():
        raise ValueError("nonfinite factor")
    return a, b


def compact_svd(a, b, cap=None):
    """SVD of A B^T via QR of factors and an SVD of their small core."""
    qa, ra = np.linalg.qr(a, mode="reduced")
    qb, rb = np.linalg.qr(b, mode="reduced")
    u, s, vh = np.linalg.svd(ra @ rb.T, full_matrices=False)
    k = len(s) if cap is None else min(cap, len(s))
    return qa @ u[:, :k], s[:k].copy(), qb @ vh[:k, :].T


def difference(a, b):
    return np.concatenate((a[0], b[0]), axis=1), np.concatenate((a[1], -b[1]), axis=1)


def relative_factor_error(original, approx):
    _, s, _ = compact_svd(*original)
    _, e, _ = compact_svd(*difference(original, approx))
    n, err = np.linalg.norm(s), np.linalg.norm(e)
    return float(err / n) if n else float(err)


def update_sketch(old, incoming, cap):
    merged = incoming if old is None else np.concatenate((old, incoming), axis=1)
    q, r = np.linalg.qr(merged, mode="reduced")
    u, s, _ = np.linalg.svd(r, full_matrices=False)
    k = min(cap, len(s))
    basis = q @ u[:, :k]
    return basis, basis * s[:k]


class FactorStream:
    """Fixed upper ranks, actual ranks may grow from small incoming factors.

    Input is an exact factorized delta, NOT an arbitrary rounded native tensor.
    State retains sketches, shared bases, states and optional residual factors.
    """
    def __init__(self, rank, sketch_rank, residual_rank=0, input_rank_limit=16):
        for v in (rank, sketch_rank, residual_rank, input_rank_limit):
            if type(v) is not int:
                raise ValueError("ranks must be integers")
        if not 1 <= rank <= sketch_rank <= 16 or not 0 <= residual_rank <= 16 or not 1 <= input_rank_limit <= 16:
            raise ValueError("invalid bounded research rank")
        self.rank, self.sketch_rank, self.residual_rank = rank, sketch_rank, residual_rank
        self.input_rank_limit = input_rank_limit
        self.shape = self.sketches = self.bases = None
        self.states, self.residuals = [], []

    def add(self, a, b):
        a,b = pair(a,b)
        shape = (a.shape[0],b.shape[0])
        if a.shape[1] > self.input_rank_limit or min(shape) < max(self.sketch_rank,self.residual_rank):
            raise ValueError("input rank/shape exceeds contract")
        if self.shape is not None and self.shape != shape:
            raise ValueError("incompatible shape")
        with np.errstate(over="raise",invalid="raise"):
            l,s,r = compact_svd(a,b)
            sketches, bases = [], []
            for j,incoming in enumerate((l*s,r*s)):
                full, factor = update_sketch(None if self.sketches is None else self.sketches[j],
                                             incoming,self.sketch_rank)
                sketches.append(factor)
                bases.append(full[:, :self.rank].copy())
            u,v = bases
            states, residuals = [], []
            for i,c_old in enumerate(self.states):
                if self.residual_rank:
                    old = self.reconstruct(i)
                    c = (u.T @ old[0]) @ (v.T @ old[1]).T
                    resid = compact_svd(*difference(old,(u@c,v)),self.residual_rank)
                else:
                    c = (u.T@self.bases[0]) @ c_old @ (self.bases[1].T@v)
                    resid = None
                states.append(c)
                residuals.append(resid)
            c = (u.T@a) @ (v.T@b).T
            states.append(c)
            residuals.append(compact_svd(*difference((a,b),(u@c,v)),self.residual_rank)
                             if self.residual_rank else None)
        arrays = sketches+bases+states+[x for e in residuals if e is not None for x in e]
        if not all(np.isfinite(x).all() for x in arrays):
            raise ValueError("nonfinite state")
        self.shape,self.sketches,self.bases = shape,tuple(sketches),tuple(bases)
        self.states,self.residuals = states,residuals

    def reconstruct(self,task):
        if type(task) is not int or not 0 <= task < len(self.states):
            raise IndexError("unknown task")
        u,v=self.bases
        a,b=u@self.states[task],v.copy()
        e=self.residuals[task]
        if e is not None:
            l,s,r=e
            a,b=np.concatenate((a,l*s),axis=1),np.concatenate((b,r),axis=1)
        return a,b

    def state_bytes(self):
        if self.shape is None:
            return 0
        return sum(x.nbytes for x in list(self.sketches)+list(self.bases)+self.states+
                   [a for e in self.residuals if e is not None for a in e])


def large_cohorts():
    rng=np.random.default_rng(20261218)
    m,n=3072,8192
    u=np.linalg.qr(rng.standard_normal((m,4)),mode="reduced")[0]
    v=np.linalg.qr(rng.standard_normal((n,4)),mode="reduced")[0]
    shared=[(u@rng.standard_normal((4,4)),v.copy()) for _ in range(12)]
    independent=[]
    for _ in range(6):
        a=np.linalg.qr(rng.standard_normal((m,4)),mode="reduced")[0]
        b=np.linalg.qr(rng.standard_normal((n,4)),mode="reduced")[0]
        independent.append((a@rng.standard_normal((4,4)),b))
    return {"shared_12":shared,"independent_6":independent}


def run_report():
    rows=[]
    for name,xs in large_cohorts().items():
        for order in (list(range(len(xs))),list(reversed(range(len(xs))))):
            for label,h,s in (("sketch4",4,0),("sketch8",8,0),("sketch8_rescue4",8,4)):
                t=FactorStream(4,h,s)
                steps=[]
                for i,k in enumerate(order):
                    t.add(*xs[k])
                    errors=[relative_factor_error(xs[j],t.reconstruct(a)) for a,j in enumerate(order[:i+1])]
                    steps.append({"errors":errors,"bytes":t.state_bytes()})
                rows.append({"cohort":name,"order":order,"arm":label,"steps":steps})
            saved=[]
            steps=[]
            for i,k in enumerate(order):
                saved.append(compact_svd(*xs[k],4))
                errors=[relative_factor_error(xs[j],(saved[a][0]*saved[a][1],saved[a][2]))
                        for a,j in enumerate(order[:i+1])]
                steps.append({"errors":errors,"bytes":sum(x.nbytes for e in saved for x in e)})
            rows.append({"cohort":name,"order":order,"arm":"individual4","steps":steps})
    summary=[]
    for cohort in ("shared_12","independent_6"):
        for arm in ("sketch4","sketch8","sketch8_rescue4","individual4"):
            group=[r for r in rows if r["cohort"]==cohort and r["arm"]==arm]
            errors=[e for r in group for e in r["steps"][-1]["errors"]]
            summary.append({"cohort":cohort,"arm":arm,"mean_final_error":float(np.mean(errors)),
                            "max_final_error":max(errors),"max_final_bytes":max(r["steps"][-1]["bytes"] for r in group),
                            "max_any_step_error":max(e for r in group for p in r["steps"] for e in p["errors"])})
    return {"schema":"esa0c.factor.v1","shape":[3072,8192],"synthetic":True,"native_semantic_evidence":False,
            "dtype":"float64","rows":rows,"summary":summary}


if __name__=="__main__":
    print(json.dumps(run_report(),sort_keys=True,allow_nan=False))
