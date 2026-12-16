"""Research-only FP64 subspace component probe; not a full SST implementation."""
from itertools import permutations
import json
import numpy as np


def _rank_factors(matrix, rank):
    u, s, vh = np.linalg.svd(matrix, full_matrices=False)
    return u[:, :rank].copy(), s[:rank].copy(), vh[:rank, :].copy()


def _restore(factors):
    u, s, vh = factors
    return (u * s) @ vh


class StreamingSubspace:
    """Fixed-rank diagnostic. No retained original task deltas or runtime hooks."""

    def __init__(self, rank, mode="sum", residual="none", residual_rank=0):
        if type(rank) is not int or rank < 1:
            raise ValueError("rank must be a positive integer")
        if mode not in ("sum", "scatter") or residual not in ("none", "arrival", "rescue"):
            raise ValueError("unknown mode")
        if type(residual_rank) is not int or residual_rank < 0:
            raise ValueError("invalid residual rank")
        if (residual == "none") != (residual_rank == 0):
            raise ValueError("residual policy and rank disagree")
        self.rank, self.mode = rank, mode
        self.residual, self.residual_rank = residual, residual_rank
        self.accum = None
        self.u = self.v = None
        self.states, self.residuals = [], []

    def add(self, delta):
        raw = np.asarray(delta)
        if raw.ndim != 2 or raw.dtype.kind not in "iuf":
            raise ValueError("expected real matrix")
        x = raw.astype(np.float64, copy=True)
        if not np.isfinite(x).all() or min(x.shape) < max(self.rank, self.residual_rank):
            raise ValueError("nonfinite matrix or invalid rank")
        if self.u is not None and x.shape != (self.u.shape[0], self.v.shape[0]):
            raise ValueError("incompatible shape")
        with np.errstate(over="raise", invalid="raise"):
            if self.mode == "sum":
                accum = (x if self.accum is None else self.accum[0] + x,)
                u, _, vh = _rank_factors(accum[0], self.rank)
                v = vh.T.copy()
            else:
                left, right = x @ x.T, x.T @ x
                if self.accum is not None:
                    left, right = self.accum[0] + left, self.accum[1] + right
                accum = (left, right)
                u = np.linalg.eigh(left)[1][:, -self.rank:].copy()
                v = np.linalg.eigh(right)[1][:, -self.rank:].copy()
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
        # Commit only after all computations complete.
        arrays = list(accum) + [u, v] + states
        arrays += [a for e in residuals if e is not None for a in e]
        if not all(np.isfinite(a).all() for a in arrays):
            raise ValueError("nonfinite state")
        self.accum, self.u, self.v = accum, u, v
        self.states, self.residuals = states, residuals

    def reconstruct(self, task):
        if type(task) is not int or not 0 <= task < len(self.states):
            raise IndexError("unknown task")
        z = self.u @ self.states[task] @ self.v.T
        e = self.residuals[task]
        return z if e is None else z + _restore(e)

    def state_bytes(self):
        if self.accum is None:
            return 0
        arrays = list(self.accum) + [self.u, self.v] + self.states
        arrays += [a for e in self.residuals if e is not None for a in e]
        return sum(a.nbytes for a in arrays)


def relative_error(original, approx):
    denominator = np.linalg.norm(original)
    numerator = np.linalg.norm(original - approx)
    return float(numerator / denominator) if denominator else float(numerator)


def cases():
    e11 = np.diag([1., 0., 0.])
    e22 = np.diag([0., 1., 0.])
    e33 = np.diag([0., 0., 1.])
    return {
        "cancellation": [2 * e11, -2 * e11, e22],
        "drift": [2 * e11, 3 * e22, 3 * e11],
        "mixed": [3 * e11 + 2 * e22 + e33, 4 * e33, 4 * e22],
    }


def run_report():
    arms = [("sum", "none"), ("scatter", "none"), ("sum", "arrival"),
            ("sum", "rescue"), ("scatter", "rescue")]
    rows = []
    for case, originals in cases().items():
        for order in permutations(range(len(originals))):
            for mode, policy in arms:
                tracker = StreamingSubspace(1, mode, policy, int(policy != "none"))
                steps = []
                for i, idx in enumerate(order):
                    tracker.add(originals[idx])
                    errors = [relative_error(originals[k], tracker.reconstruct(j))
                              for j, k in enumerate(order[:i + 1])]
                    steps.append({"errors": errors, "state_bytes": tracker.state_bytes()})
                rows.append({"case": case, "order": list(order),
                             "arm": mode + "_" + policy, "steps": steps})
            steps = []
            factors = []
            for i, idx in enumerate(order):
                factors.append(_rank_factors(originals[idx], 1))
                steps.append({
                    "errors": [relative_error(originals[k], _restore(factors[j]))
                               for j, k in enumerate(order[:i + 1])],
                    "state_bytes": sum(a.nbytes for f in factors for a in f),
                })
            rows.append({"case": case, "order": list(order),
                         "arm": "individual_svd", "steps": steps})
    summaries = []
    for case in cases():
        for arm in [m + "_" + p for m, p in arms] + ["individual_svd"]:
            final = [r["steps"][-1] for r in rows if r["case"] == case and r["arm"] == arm]
            errors = [e for step in final for e in step["errors"]]
            summaries.append({"case": case, "arm": arm, "mean_final_error": float(np.mean(errors)),
                              "max_final_error": max(errors),
                              "max_final_state_bytes": max(s["state_bytes"] for s in final)})
    return {"schema": "esa0.component.v1", "rank": 1, "residual_rank": 1,
            "dtype": "float64", "full_sst_replication": False, "native_semantic_evidence": False,
            "rows": rows, "summary": summaries}


if __name__ == "__main__":
    print(json.dumps(run_report(), sort_keys=True, indent=2, allow_nan=False))
