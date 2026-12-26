"""Projected rank-one teaching on private copies of a frozen BB readout."""
if __name__ != "__main__":
    import numpy as np


def empty():
    return np.empty((50, 0)), np.empty((0, 50))


def probabilities(z):
    p = np.exp(z - z.max(axis=-1, keepdims=True))
    return p / p.sum(axis=-1, keepdims=True)


def teach(factors, samples, rank):
    """Truncate the small QR core, equivalent to a dense truncated SVD step."""
    if not 1 <= rank <= 50:
        raise ValueError("adapter rank")
    left, right = factors
    for x, target in samples:
        if not 0 <= target < 50 or x.shape != (50,) or not np.isfinite(x).all():
            raise ValueError("sample")
        delta = -probabilities(6*x + left @ (right @ x))
        delta[target] += 1.
        a, b = np.column_stack((left, .25*delta)), np.column_stack((right.T, x))
        if a.shape[1] <= rank:
            left, right = a, b.T
        else:
            q, r = np.linalg.qr(a)
            p, s = np.linalg.qr(b)
            u, d, vt = np.linalg.svd(r @ s.T, full_matrices=False)
            left = (q @ u[:, :rank]) * d[:rank]
            right = vt[:rank] @ p.T
    return left, right


def combine(experts, mean):
    """Store the exact matrix sum or mean at the aggregate rank budget."""
    left, right = zip(*experts, strict=True)
    return np.hstack(left) / (len(left) if mean else 1), np.vstack(right)


def choose(scores, matrices):
    if not matrices or any(w.shape != (50, 50) or not np.isfinite(w).all() for w in matrices):
        raise ValueError("adapter")
    logits = [6*scores + scores @ w.T for w in matrices]
    if not all(np.isfinite(z).all() for z in logits):
        raise ValueError("logits")
    if len(logits) == 1:
        return logits[0].argmax(axis=1)
    return np.mean([probabilities(z) for z in logits], axis=0).argmax(axis=1)


def _worker():
    """Standalone scalar replay from factors, without numpy, labels or training."""
    import json
    import math
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from repair11bd import load, observe, outcome

    def audit(event, args):
        if event.startswith(("socket.", "subprocess.", "os.system", "ctypes.", "import")):
            raise RuntimeError(event)
        if event == "open" and args[0] not in ("protected.json", "extension.json"):
            raise RuntimeError("unexpected input")

    sys.addaudithook(audit)
    base = load("protected.json", "extension.json")
    data = json.load(sys.stdin)

    def replay(x, factors):
        scores = [0.] * len(x)
        for left, right in factors:
            latent = [math.sumprod(row, x) for row in right]
            logits = [6*v + math.sumprod(row, latent) for row, v in zip(left, x, strict=True)]
            if len(factors) == 1:
                return max(range(len(x)), key=logits.__getitem__)
            high = max(logits)
            weights = [math.exp(v-high) for v in logits]
            norm = sum(weights)
            for i, weight in enumerate(weights):
                scores[i] += weight / norm
        return max(range(len(x)), key=scores.__getitem__)

    rows = []
    for text, args in data["requests"]:
        x = observe(*base, text)
        slots = [replay(x, factors) for factors in data["models"]]
        rows.append([(i, outcome(*base, i, args)) for i in slots])
    json.dump(rows, sys.stdout, allow_nan=False)


if __name__ == "__main__":
    _worker()
