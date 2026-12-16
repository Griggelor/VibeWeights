"""Research-only shared byte-ceiling comparison and bounded scatter sketches."""
from itertools import permutations
import json
import numpy as np
from .esa_reference import StreamingSubspace, _rank_factors, _restore, relative_error


class SketchSubspace(StreamingSubspace):
    """Truncated streaming factors for left/right scatter; no dense scatter."""
    def __init__(self, rank, residual="none", residual_rank=0, sketch_rank=None):
        super().__init__(rank, "scatter", residual, residual_rank)
        self.sketch_rank = rank if sketch_rank is None else sketch_rank
        if type(self.sketch_rank) is not int or self.sketch_rank < rank:
            raise ValueError("sketch rank must be at least shared rank")

    def add(self, delta):
        raw = np.asarray(delta)
        if raw.ndim != 2 or raw.dtype.kind not in "iuf":
            raise ValueError("expected real matrix")
        x = raw.astype(np.float64, copy=True)
        if not np.isfinite(x).all() or min(x.shape) < max(self.sketch_rank, self.residual_rank):
            raise ValueError("nonfinite matrix or invalid rank")
        if self.u is not None and x.shape != (self.u.shape[0], self.v.shape[0]):
            raise ValueError("incompatible shape")
        with np.errstate(over="raise", invalid="raise"):
            l, s, rh = _rank_factors(x, min(x.shape))
            incoming = (l * s, rh.T * s)
            bases, factors = [], []
            for j, a in enumerate(incoming):
                combined = a if self.accum is None else np.concatenate((self.accum[j], a), axis=1)
                b, sb, _ = _rank_factors(combined, self.sketch_rank)
                bases.append(b[:, :self.rank].copy())
                factors.append(b * sb)
            u, v = bases
            states, residuals = [], []
            for i, old in enumerate(self.states):
                if self.residual == "rescue":
                    approximation = self.reconstruct(i)
                    c = u.T @ approximation @ v
                    e = _rank_factors(approximation - u @ c @ v.T, self.residual_rank)
                else:
                    c = (u.T @ self.u) @ old @ (self.v.T @ v)
                    e = self.residuals[i]
                states.append(c)
                residuals.append(e)
            c = u.T @ x @ v
            states.append(c)
            residuals.append(None if self.residual == "none" else
                             _rank_factors(x - u @ c @ v.T, self.residual_rank))
        arrays = factors + bases + states + [a for e in residuals if e is not None for a in e]
        if not all(np.isfinite(a).all() for a in arrays):
            raise ValueError("nonfinite state")
        self.accum, self.u, self.v = tuple(factors), u, v
        self.states, self.residuals = states, residuals


def cohorts():
    # Fixed independent generator; no search using evaluation scores.
    rng = np.random.default_rng(20261216)
    u, _ = np.linalg.qr(rng.standard_normal((8, 8)))
    v, _ = np.linalg.qr(rng.standard_normal((12, 8)))
    def d(i, j):
        return np.outer(u[:, i], v[:, j])
    x = 2 * d(0, 0)
    return {
        "cancel_rotated": [x, -x, d(1, 1)],
        "nonorthogonal_drift": [d(0, 0), 2 * np.outer(u[:, 0]+u[:, 1], v[:, 0]+v[:, 2]),
                                3 * np.outer(u[:, 0]-u[:, 2], v[:, 0]+v[:, 1])],
        "mixed_rotated": [3*d(0, 0)+2*d(1, 1)+d(2, 2), 4*d(2, 2), 4*d(1, 1)],
        "shared_family_12": [u[:, :3] @ rng.standard_normal((3, 3)) @ v[:, :3].T
                             for _ in range(12)],
    }


def orders(n):
    if n == 3:
        return list(permutations(range(n)))
    rng = np.random.default_rng(20261217)
    out = [tuple(range(n)), tuple(reversed(range(n)))]
    while len(out) < 6:
        order = tuple(int(i) for i in rng.permutation(n))
        if order not in out:
            out.append(order)
    return out


BUDGETS = (1024, 2048, 4096, 8192)


def tensor_bytes(m, n, k, arm, r, s=0, h=0):
    """FP64 retained logical arrays, excluding allocator/workspace/base."""
    if arm == "individual_svd":
        return 8*k*r*(m+n+1)
    if arm.startswith("sum_"):
        common = m*n
    elif arm.startswith("scatter_"):
        common = m*m+n*n
    elif arm.startswith("sketch_"):
        common = (m+n)*h
    else:
        raise ValueError("unknown arm")
    return 8*(common+(m+n)*r+k*r*r+k*s*(m+n+1))


def configs(m, n, k, ceiling):
    for r in range(1, min(m, n)+1):
        for arm in ("individual_svd", "sum_none", "scatter_none", "sketch_none",
                    "sum_arrival", "sum_rescue", "scatter_rescue", "sketch_rescue"):
            for s in (range(1, min(m,n)+1) if arm.endswith(("arrival","rescue")) else (0,)):
                # One prospective sketch policy, not held-selected.
                h = min(2*r, min(m,n)) if arm.startswith("sketch_") else 0
                size = tensor_bytes(m,n,k,arm,r,s,h)
                if size <= ceiling:
                    yield arm,r,s,h,size


def evaluate(xs, order, arm, r, s, h):
    factors, tracker = [], None
    if arm != "individual_svd":
        mode, policy = arm.split("_", 1)
        tracker = (SketchSubspace(r, policy, s, h) if mode == "sketch"
                   else StreamingSubspace(r, mode, policy, s))
    steps = []
    for i, idx in enumerate(order):
        if tracker is None:
            factors.append(_rank_factors(xs[idx],r))
            error = [relative_error(xs[j],_restore(factors[a])) for a,j in enumerate(order[:i+1])]
            size = sum(t.nbytes for f in factors for t in f)
        else:
            tracker.add(xs[idx])
            error = [relative_error(xs[j],tracker.reconstruct(a)) for a,j in enumerate(order[:i+1])]
            size = tracker.state_bytes()
        steps.append({"errors":error,"bytes":size})
    return steps


def run_report():
    rows, summary = [], []
    for name,xs in cohorts().items():
        m,n = xs[0].shape
        for arm,r,s,h,size in configs(m,n,len(xs),max(BUDGETS)):
            per_order = []
            for order in orders(len(xs)):
                steps = evaluate(xs,order,arm,r,s,h)
                if steps[-1]["bytes"] != size or any(t["bytes"] > size for t in steps):
                    raise AssertionError("retained tensor byte accounting mismatch")
                per_order.append({"order":list(order),"steps":steps})
            errors = [e for x in per_order for e in x["steps"][-1]["errors"]]
            rows.append({"cohort":name,"arm":arm,"rank":r,"residual_rank":s,
                         "sketch_rank":h,"bytes":size,"orders":per_order,
                         "mean_final_error":float(np.mean(errors)),"max_final_error":max(errors),
                         "max_any_step_error":max(e for x in per_order for t in x["steps"] for e in t["errors"])})
        for budget in BUDGETS:
            for arm in ("individual_svd","sum_none","scatter_none","sketch_none",
                        "sum_arrival","sum_rescue","scatter_rescue","sketch_rescue"):
                feasible = [x for x in rows if x["cohort"]==name and x["arm"]==arm and x["bytes"]<=budget]
                # Descriptive retrospective envelope only; never a held selection rule.
                best = min(feasible,key=lambda x:(x["mean_final_error"],x["bytes"],x["rank"],x["residual_rank"])) if feasible else None
                summary.append({"cohort":name,"budget":budget,"arm":arm,
                                "feasible_configurations":len(feasible),
                                "best_diagnostic":None if best is None else
                                {k:best[k] for k in ("rank","residual_rank","sketch_rank","bytes","mean_final_error","max_final_error","max_any_step_error")}})
    return {"schema":"esa0b.budget.v1","budget_kind":"retained FP64 tensor byte ceiling",
            "selection":"retrospective numerical envelope; not an adoption or held selection",
            "native_semantic_evidence":False,"rows":rows,"summary":summary}


if __name__ == "__main__":
    print(json.dumps(run_report(),sort_keys=True,allow_nan=False))
