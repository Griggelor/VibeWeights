"""Diagnostic BF2. Explicit controls for null directions and donor removal."""
import json
from time import monotonic

import numpy as np

import study11bf as bf
from vibeweights.merge11bf2 import Change, frame, merge
from vibeweights.repair11bd import PARENT, EXTENSION, observe
from vibeweights.retention11bf import empty, teach, probabilities


def _factor(matrix):
    left, s, right = np.linalg.svd(matrix, full_matrices=False)
    pair = left[:, :12] * s[:12], right[:12]
    if not np.allclose(pair[0] @ pair[1], matrix, atol=1e-12, rtol=0):
        raise ValueError("rank budget")
    return pair


def _mutate(base, shared):
    texts, labels = [], []
    names = base[0].names
    for i in range(38, 50):
        for step in (1, 5):
            other = names[38 + (i - 38 + step) % 12]
            texts.append(f"Erledigt war {other}. Aktueller Versuch ist {names[i]}.")
            labels.append(i)
    x = np.array([observe(*base, text) for text in texts])

    def loss(plan):
        p = probabilities(6 * x + x @ shared.render(plan).T)
        return -np.mean(np.log(p[np.arange(len(x)), labels]))

    incumbent = np.full(3, 1 / 3)
    for step in (.1, .05):
        directions = np.eye(3) * step
        children = [incumbent + a - b for a in directions for b in directions if
                    not np.array_equal(a, b)]
        incumbent = min([incumbent, *children], key=loss)
    return shared.render(incumbent), incumbent.round(8).tolist()


def _permuted(changes, seed):
    rng = np.random.default_rng(seed)
    p, q = rng.permutation(50), rng.permutation(50)
    axes = tuple(tuple(labels[i] for i in order)
                 for labels, order in zip(changes[0].axes, (p, q), strict=True))
    other = [Change(d.base, axes, d.value[np.ix_(p, q)]) for d in changes]
    return other, np.ix_(np.argsort(p), np.argsort(q))


def _summary(exam, group):
    rows, hits = exam.score([a @ b for a, b in group])
    if any(r["direct"] != r["n"] for r in rows):
        raise ValueError("direct physics regression")
    return [len(h) for h in hits], set.union(*hits)


def _trial(seed):
    base = bf.load(bf.BA, bf.BB)
    samples = bf._training(base, seed)
    experts = bf._specialists(samples)
    axes = (tuple(base[0].names),) * 2
    changes = [Change((PARENT, EXTENSION), axes, a @ b) for a, b in experts]
    alternate, undo = _permuted(changes, seed)
    models = dict(bb=[empty()], direct=[teach(empty(), bf._joint(samples, (0, 1, 2)), 12)],
                  sequential=[teach(empty(), sum(samples, []), 12)], cooperation=experts)
    info = {}
    shifted = {}
    for compact in (False, True):
        for method in ("tsv", "uniform", "desa"):
            key = method + ("4" if compact else "16")
            result, record = merge(changes, method, compact)
            permuted, _ = merge(alternate, method, compact)
            shifted[key] = permuted[undo]
            info[key] = dict(record, relative_shift=round(float(
                np.linalg.norm(result - shifted[key]) / np.linalg.norm(result)), 12))
            models[key] = [_factor(result)]
    avg, info["mean"] = merge(changes, "mean")
    models["mean"] = [_factor(avg)]
    evolved, shares = _mutate(base, frame(changes, compact=True))
    models["mutation"] = [_factor(evolved)]
    info["mutation"] = dict(path="mutation", shares=shares, spectral=3, k=4)

    exam = bf.Exam(base, seed)
    _, original = _summary(exam, models["bb"])
    arms = {}
    later = []
    for key, group in models.items():
        scores, hits = _summary(exam, group)
        matrices = [a @ b for a, b in group]
        rank = sum(int(np.linalg.matrix_rank(m)) for m in matrices)
        params = sum(a.size + b.size for a, b in group)
        if key != "bb" and (params != 1200 or rank > 12):
            raise ValueError("unexpected adapter size")
        row = dict(by_section=scores, correct=len(hits), lost=len(original - hits),
                   rank=rank, norm=round(float(np.linalg.norm(matrices)), 8))
        if key in shifted:
            _, changed = exam.score([shifted[key]])
            info[key]["changed_hits"] = len(set.union(*changed) ^ hits)
        if key != "bb":
            continued = [teach(group[0], samples[0][:8], 4 if len(group) > 1 else 12), *group[1:]]
            later.append(continued)
            after, updated = _summary(exam, continued)
            row.update(after=after, delayed_lost=len(hits - updated), delayed_gain=len(updated - hits))
        arms[key] = row
    # Cooperation necessarily needs donors. Replay all other arms without them.
    bf._restart(exam, [g for g in [*models.values(), *later] if len(g) == 1])
    bf._restart(exam, [g for g in [*models.values(), *later] if len(g) > 1])
    return dict(seed=seed, arms=arms, paths=info, donors=[
        dict(rank=int(np.linalg.matrix_rank(d.value)), norm=round(float(np.linalg.norm(d.value)), 8))
        for d in changes])


def _eligible(t, key):
    a = t["arms"]
    candidate = a[key]
    trace = t["paths"][key]
    controls = [a[name] for name in ("direct", "sequential", "mean", "cooperation",
                                     "tsv4", "tsv16", "uniform4", "uniform16")]
    return (trace["relative_shift"] <= 1e-8 and trace["changed_hits"] == 0
            and candidate["correct"] >= 2 + max([a["bb"]["correct"]] + [c["correct"] for c in controls])
            and candidate["lost"] <= min(c["lost"] for c in controls)
            and min(candidate["by_section"]) >= max(min(c["by_section"]) for c in controls))


def run():
    start = monotonic()
    trials = [_trial(seed) for seed in range(12101, 12105)]
    if monotonic() - start > 120:
        raise TimeoutError("BF2 study budget")
    return dict(trials=trials, release=False, dtype="float64", isolated=True,
                updates=96, later_updates=8, extra_mutation_labels=24, end_params=1200,
                continue_desa={key: all(_eligible(t, key) for t in trials)
                               for key in ("desa4", "desa16")})


if __name__ == "__main__":
    print(json.dumps(run(), allow_nan=False, separators=(",", ":")))
