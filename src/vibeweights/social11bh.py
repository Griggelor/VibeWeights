"""Private BB heads. Whole-model cooperation is evaluated separately in BH2."""
if __name__ != "__main__":
    import numpy as np


def competition(x, weights, inner=True):
    """Both proposals are computed. A tied top-two gap leaves the parent active."""
    parent, child = weights
    if (x.ndim != 2 or x.shape[1] != 50 or parent.shape != (50, 50)
            or child.shape != (50, 50)):
        raise ValueError("head dimensions")
    p, c = (6 * x + x @ w.T for w in weights)
    if not np.isfinite(p).all() or not np.isfinite(c).all():
        raise ValueError("nonfinite scores")

    def gap(z):
        top = np.partition(z, -2, axis=1)
        return top[:, -1] - top[:, -2]

    chosen = (gap(c) > gap(p)) & bool(inner)
    return np.where(chosen[:, None], c, p), chosen


def predict(x, weights, inner: bool):
    return competition(x, weights, inner)[0]


def _worker():
    """Scalar restart. No teacher, examples, outcome table, or training libraries."""
    import json
    import math
    from pathlib import Path
    import sys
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

    def evaluate(x, args, pair):
        proposals = []
        for matrix in pair:
            logits = [6 * v + math.sumprod(row, x) for row, v in zip(matrix, x, strict=True)]
            top, second = sorted(logits, reverse=True)[:2]
            proposals.append((top - second, logits.index(top)))
        i = max(range(len(pair)), key=lambda j: proposals[j][0])
        slot = proposals[i][1]
        return [i, slot, outcome(*base, slot, args)]

    rows = []
    for text, args in data["requests"]:
        x = observe(*base, text)
        rows.append([evaluate(x, args, pair) for pair in data["models"]])
    json.dump(rows, sys.stdout, allow_nan=False)


if __name__ == "__main__":
    _worker()
