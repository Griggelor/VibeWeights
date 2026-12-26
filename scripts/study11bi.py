"""A miniature controlled test of token-level contrast on German radio messages."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import random
import shutil
import subprocess
import sys
import tempfile
import time

import numpy as np
from vibeweights.language11bi import encode, generate, words

SEEDS = range(15101, 15105)
ARMS = ("review", "epic", "shuffled", "repeat")
NAMES = "nera piko tavi miro sela luma riko vira bela tino kina seno".split()
FLAGS = ("rot", "blau", "grün", "gelb")
ROUTE = dict(zip(FLAGS, ("nord", "ost", "süd", "west"), strict=True))


def corpus(seed, stress=False):
    rng = random.Random(seed)
    train, adapt, exam = [], [], []
    for i, name in enumerate(NAMES):
        for j in range(6):
            held = (j == i % 4 or (j == 4 and i % 3 == 1) or (j == 5 and i % 3 == 2))
            flag = FLAGS[j] if j < 4 else ("unbekannt" if j == 5 or i % 2 else FLAGS[i % 4])
            weather = "sturm" if j == 4 else "ruhig"
            old = rng.choice([f for f in FLAGS if f != flag])
            if stress:
                old = f"{old} {old}"
            archive = f"Zuvor Flagge {old}"
            current = f"Schiff {name} Flagge {flag} Wetter {weather}"
            reason = weather if weather == "sturm" else flag
            choice = {"sturm": "sperre", "unbekannt": "offen", **ROUTE}[reason]
            target = [choice, "für", name, ",", "grund", ":", reason, ".", "<end>"]
            if held:
                exam.append(([f"Früher {old}", f"{weather} gemeldet für {name} mit Flagge {flag}"], target))
            else:
                train.append((["Zuvor keine Meldung", current], target))
                adapt.append([archive, current])
    return train, adapt, exam


def prob(z):
    p = np.exp(z-z.max(axis=-1, keepdims=True))
    return p/p.sum(axis=-1, keepdims=True)


def fit(initial, x, prev, targets, steps):
    """Exact full-batch cross entropy gradient, normalized per predecessor."""
    w = initial.copy()
    groups = [(k, x[prev == k], targets[prev == k]) for k in np.unique(prev)]
    for _ in range(steps):
        for k, a, y in groups:
            w[k] += .35 * (a.T @ (y - prob(a @ w[k]))) / len(a)
    return w


def lesson(train, seed, steps=180):
    vocab = ["<other>"] + sorted({t for turns, _ in train for s in turns for t in words(s)})
    out = sorted({t for _, target in train for t in target})
    dim = 3*len(vocab)+1
    w = np.random.default_rng(seed).normal(0, .002, (len(out)+1, dim, len(out)))
    x, prev, goal = [], [], []
    for turns, target in train:
        last = len(out)
        vec = encode(vocab, turns)
        for token in target:
            x.append(vec)
            prev.append(last)
            last = out.index(token)
            goal.append(last)
    return vocab, out, fit(w, np.array(x), np.array(prev), np.eye(len(out))[goal], steps)


def contrast(p, q):
    return np.clip(np.log(q) - np.log(p), -1., 1.)


def boost(q, delta):
    adjustment = np.where(q >= .1*q.max(axis=-1, keepdims=True), delta, 0.)
    scaled = q*np.exp(adjustment)
    return np.where((adjustment == 0).all(axis=-1, keepdims=True), q,
                    scaled/scaled.sum(axis=-1, keepdims=True))


def trace(model, requests):
    """Collect frozen greedy rollouts before any adaptation, with no labels."""
    vocab, output, w = model
    x, prev, distributions, ids = [], [], [], []
    for i, turns in enumerate(requests):
        direct = np.array(encode(vocab, turns))
        check = np.array(encode(vocab, turns, True))
        last = len(output)
        for pos in range(12):
            p, q, r = [prob(vec @ w[last]) for vec in (direct, check, direct)]
            if not np.array_equal(p, r):
                raise ValueError("nonrepeatable prediction")
            x.append(direct)
            prev.append(last)
            ids.append((i, pos))
            distributions.append((p, q, r))
            last = int(p.argmax())
            if output[last] == "<end>":
                break
    return np.array(x), np.array(prev), np.array(distributions).transpose(1, 0, 2), ids


def targets(distributions, ids):
    p, q, repeated = distributions
    delta = contrast(p, q)
    other = np.empty_like(delta)
    for pos in sorted({j for _, j in ids}):
        rows = [k for k, (_, j) in enumerate(ids) if j == pos]
        if len(rows) < 2:
            raise ValueError("cannot swap unique position")
        other[rows] = np.roll(delta[rows], 1, axis=0)
    return dict(review=q, epic=boost(q, delta), shuffled=boost(q, other), repeat=repeated)


def diagnostic(output, train, distributions, ids):
    p, q, _ = distributions
    diverged = set()
    counts = Counter(dict(repaired=0, damaged=0, aligned=0))
    for (i, j), a, b in zip(ids, p.argmax(1), q.argmax(1), strict=True):
        if i in diverged:
            continue
        target = train[i][1][j]
        counts["aligned"] += 1
        counts["repaired"] += int(output[a] != target and output[b] == target)
        counts["damaged"] += int(output[a] == target and output[b] != target)
        if output[a] != target:
            diverged.add(i)
    return dict(counts)


def score(exam, rows):
    counts = Counter({k: 0 for k in ("exact", "content", "first", "ship", "reason", "form", "normal",
                                       "exception", "abstain", "false_abstain", "ended")})
    for (_, target), y in zip(exam, rows, strict=True):
        first = y[0] if y else ""
        counts["first"] += int(first == target[0])
        counts["ship"] += int(y[2:3] == target[2:3])
        counts["reason"] += int(y[6:7] == target[6:7])
        counts["content"] += int(first == target[0] and y[2:3] == target[2:3] and y[6:7] == target[6:7])
        counts["ended"] += int(y[-1:] == ["<end>"])
        counts["false_abstain"] += int(first == "offen" and target[0] != "offen")
        counts["form"] += int(len(y) == 9 and y[1] == "für" and y[3:6] == [",", "grund", ":"]
                              and y[-2:] == [".", "<end>"])
        group = {"offen": "abstain", "sperre": "exception"}.get(target[0], "normal")
        counts[group] += int(y == target)
        counts["exact"] += int(y == target)
    return dict(counts)


def nearest(train, turns):
    """Pure retrieval of one complete demonstration by lexical overlap."""
    query = set(words(turns[-1]))
    return max(train, key=lambda pair: len(query & set(words(pair[0][-1]))))[1]


def isolated(model, variants, requests):
    vocab, output, _ = model
    names = list(variants)
    order = names + ["frozen", "epic"]
    payload = dict(vocab=vocab, output=output, requests=requests,
                   weights=[variants[k].tolist() for k in names],
                   order=[names.index(k) for k in order])
    with tempfile.TemporaryDirectory() as name:
        script = Path(__file__).resolve().parents[1] / "src/vibeweights/language11bi.py"
        shutil.copyfile(script, Path(name) / script.name)
        proc = subprocess.run([sys.executable, "-I", "-S", "-B", "-X", "utf8", script.name],
                              cwd=name, input=json.dumps(payload, allow_nan=False),
                              capture_output=True, timeout=30, text=True, env={})
        if proc.returncode:
            raise RuntimeError(proc.stderr[:500])
        rows = json.loads(proc.stdout)
    predictions = {}
    for key, batch in zip(order, rows, strict=True):
        if key in predictions and predictions[key] != batch:
            raise ValueError("unstable weight swap")
        predictions[key] = batch
    return predictions


def trial(seed, stress):
    train, adapt, exam = corpus(seed, stress)
    if {tuple(y) for _, y in train} & {tuple(y) for _, y in exam}:
        raise ValueError("answer leakage")
    vocab, output, frozen = model = lesson(train, seed)
    x, prev, distributions, ids = trace(model, adapt)
    pre = diagnostic(output, train, distributions, ids)
    goals = targets(distributions, ids)
    if not np.array_equal(boost(goals["review"], contrast(goals["review"], goals["review"])),
                          goals["review"]):
        raise ValueError("nonneutral contrast")
    states = dict(initial=lesson(train, seed, 0)[2], frozen=frozen)
    for name in ARMS:
        states[name] = fit(frozen, x, prev, goals[name], 40)
    requests = [turns for turns, _ in exam]
    rows = isolated(model, states, requests)
    # Verify the scalar worker against the actual parent in this process.
    if rows["frozen"] != [generate(model, t) for t in requests]:
        raise ValueError("restart")
    memory = [nearest(train, t) for t in requests]
    rows["retrieval"] = memory
    rows["checked_frozen"] = [generate(model, t, check=True) for t in requests]
    rows["cooperation"] = [generate((vocab, output, states["epic"]), t, memory=m)
                           for t, m in zip(requests, memory, strict=True)]
    metrics = {k: score(exam, batch) for k, batch in rows.items()}
    difference = {k: sum(a != b for a, b in zip(rows["frozen"], batch, strict=True))
                  for k, batch in rows.items()}
    p, q, _ = distributions
    return dict(seed=seed, diagnostic=pre, tokens=len(ids), full_vocab=len(output),
                parameters=frozen.size, shape=list(frozen.shape), max_delta=float(abs(q-p).max()),
                target_changes=int(np.any(goals["epic"] != q, axis=1).sum()),
                changes=difference, scores=metrics,
                weight_change={k: float(np.linalg.norm(v-frozen)) for k, v in states.items()},
                digest=hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest(),
                example=dict(request=requests[0], target=exam[0][1],
                             frozen=rows["frozen"][0], epic=rows["epic"][0]))


def clears(row):
    scores = row["scores"]
    controls = [scores[k] for k in ("frozen", "review", "shuffled", "repeat")]
    return (row["diagnostic"]["repaired"] > 0
            and scores["epic"]["exact"] >= 2 + max(c["exact"] for c in controls)
            and all(scores["epic"][k] >= max(c[k] for c in controls)
                    for k in ("exception", "abstain")))


def run():
    start = time.monotonic()
    primary = [trial(seed, False) for seed in SEEDS]
    stress = [trial(seed, True) for seed in SEEDS]
    if time.monotonic() - start > 120:
        raise TimeoutError("BI1 CPU pilot")
    return dict(primary=primary, exploratory=stress, advance=all(map(clears, primary)),
                release=False, isolated=True, examples=52, exam=20, pretrain_steps=180,
                updates_per_arm=40, shared_forwards_per_token=3, retrieval_in_worker=False)


if __name__ == "__main__":
    print(json.dumps(run(), allow_nan=False, separators=(",", ":")))
