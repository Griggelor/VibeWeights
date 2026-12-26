"""BH1: effects of replacing a single private BB head after probation."""
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from time import monotonic

import numpy as np

from study11bd import BA, BB, ROOT, Case, references, softmax
from vibeweights.repair11bd import load, observe, outcome, PARENT, EXTENSION
from vibeweights.social11bh import competition

CONTROLS = ("single", "fixed", "random", "zero")
CANDIDATES = ("copy", "mutation", "cross", "link", "distill", "generator")
SEEDS = range(13101, 13105)


def cards(base, seed, stage):
    rng = np.random.default_rng([seed, stage])
    names = base[0].names
    counts = ([2, 10, 10, 10] + [0]*8, [0]*4 + [8]*4 + [0]*4,
              [0]*8 + [8]*4, [1, 2, 2, 3] + [3]*8, [8]*12)[stage]
    rows = []
    for j in np.repeat(np.arange(12), counts):
        slot = int(38 + j)
        target = names[slot]
        other = names[38 + (j + int(rng.integers(1, 12))) % 12]
        pairs = ((f"Passiv {other}", f"Aktiv {target}"),
                 (f"Abgehakt {other}", f"Offen {target}"),
                 ("Arbeitsblatt", target))
        if stage == 4:
            pairs = ((f"Zuvor {other}", f"Ab jetzt gilt {target}"),
                     (f"Verworfen wurde {other}", f"Untersuche {target}"),
                     ("Auftrag der neuen Schicht", f"Bitte prüfe {target}"))
        context, question = pairs[int(rng.integers(len(pairs)))]
        rows.append(Case(context, question, tuple(rng.uniform(-1, 1, 2)), slot))
    rng.shuffle(rows)
    return rows


@dataclass
class State:
    arm: str
    a: np.ndarray
    b: np.ndarray
    steps: int

    def active(self):
        return self.a, self.b + .3 * self.b @ self.a if self.arm == "link" else self.b

    def store(self):
        return json.dumps([PARENT, EXTENSION, self.arm, self.steps, self.a.tolist(), self.b.tolist()],
                          allow_nan=False, separators=(",", ":")).encode()


def restore(blob, digest):
    if hashlib.sha256(blob).hexdigest() != digest:
        raise ValueError("state revision")
    parent, lesson, arm, n, a, b = json.loads(blob)
    if ((parent, lesson) != (PARENT, EXTENSION) or arm not in CONTROLS + CANDIDATES
            or type(n) is not int or n < 64):
        raise ValueError("invalid state")
    matrices = np.asarray([a, b], dtype=float)
    if matrices.shape != (2, 50, 50) or not np.isfinite(matrices).all():
        raise ValueError("invalid weights")
    return State(arm, *matrices, n)


def _parents(batch):
    w = np.zeros((50, 50))
    mid = None
    for i, (x, label) in enumerate(batch):
        error = -softmax(6*x + w @ x)
        error[label] += 1
        w += .25 * np.outer(error, x)
        if i == 15:
            mid = w.copy()
    return mid, w


def birth(arm, sources, seed):
    if arm not in CONTROLS + CANDIDATES:
        raise ValueError("unknown arm")
    (mid_a, a), (mid_b, b) = sources
    rng = np.random.default_rng(seed)
    noise = rng.normal(size=b.shape)
    noise *= np.linalg.norm(b) / np.linalg.norm(noise)
    if arm == "random":
        child = noise
    elif arm in ("zero", "distill"):
        child = np.zeros_like(b)
    elif arm == "copy":
        child = a
    elif arm == "mutation":
        child = b + .15 * noise
    elif arm == "cross":
        child = np.where((rng.permutation(len(b)) < len(b)//2)[:, None], a, b)
    elif arm == "generator":
        child = mid_b * (np.sum(a * mid_a) / np.sum(mid_a**2))
    else:
        child = b
    return State(arm, a.copy(), child.copy(), 64)


def update(state, x, label, teacher=None):
    if state.steps < 96 and teacher is None:
        raise ValueError("missing probation reference")
    # Constant proposal and connection costs, even if a proposal is masked.
    parent = state.a @ x
    z = x + .3 * parent
    child_input = z if state.arm == "link" else x
    pa = 6*x + parent
    pb = 6*x + state.b @ child_input
    gap_a = np.diff(np.sort(pa)[-2:])[0]
    gap_b = np.diff(np.sort(pb)[-2:])[0]
    use_b = state.arm != "single" and (state.steps < 96 or gap_b > gap_a)
    error = -softmax(pb if use_b else pa)
    error[label] += 1
    if state.steps < 96:
        donor = softmax(6*x + teacher @ x)
        if state.arm == "distill":
            error[label] -= .5
            error += .5 * donor
    if use_b:
        state.b += .25 * np.outer(error, child_input)
    else:
        state.a += .25 * np.outer(error, x)
    state.steps += 1
    return int(use_b)


def _train(samples, sources, seed, arm):
    state = birth(arm, sources, seed)
    supported = sum(update(state, x, y, sources[1][1]) for x, y in samples[2])
    free = sum(update(state, x, y) for x, y in samples[3])
    if state.steps != 128 or supported != (0 if arm == "single" else 32):
        raise ValueError("training budget")
    blob = state.store()
    digest = hashlib.sha256(blob).hexdigest()
    back = restore(blob, digest)
    if back.store() != blob:
        raise ValueError("resume")
    # Destructive continuation only on disposable copies.
    for candidate in (back, state):
        update(candidate, *samples[3][0])
    if back.store() != state.store():
        raise ValueError("lost learning state")
    return restore(blob, digest), free


def _restart(rows, groups):
    with tempfile.TemporaryDirectory() as name:
        work = Path(name)
        for path in [BA, BB] + [ROOT / "src/vibeweights" / f for f in
                               ("child11ba.py", "compiler11bb.py", "repair11bd.py", "social11bh.py")]:
            shutil.copyfile(path, work / path.name)
        request = dict(requests=[r.request() for r in rows],
                       models=[[w.tolist() for w in pair] for pair in groups])
        proc = subprocess.run([sys.executable, "-I", "-S", "-B", "-X", "utf8", "social11bh.py"],
                              cwd=work, input=json.dumps(request, allow_nan=False),
                              capture_output=True, text=True, timeout=30, env={})
        if proc.returncode:
            raise RuntimeError(proc.stderr[:1000])
        return list(zip(*json.loads(proc.stdout), strict=True))


def _trial(seed):
    base = load(BA, BB)
    samples = [[(np.array(observe(*base, r.request()[0])), r.slot)
                for r in cards(base, seed, stage)] for stage in range(4)]
    sources = tuple(_parents(batch) for batch in samples[:2])
    lines = [_train(samples, sources, seed, arm) for arm in CONTROLS + CANDIDATES]
    rows = cards(base, seed, 4)
    refs = references(rows)
    x = np.array([observe(*base, r.request()[0]) for r in rows])
    rare = {i for i, row in enumerate(rows) if row.slot == 38}
    new = {i for i, row in enumerate(rows) if row.slot >= 46}
    direct = sum(abs(outcome(*base, row.slot, row.args) - target) < .03
                 for row, target in zip(rows, refs, strict=True))
    if direct != len(rows):
        raise ValueError("unavailable expert")

    def hits(results):
        return {i for i, (row, (_, slot, answer), ref) in
                enumerate(zip(rows, results, refs, strict=True))
                if slot == row.slot and answer is not None and abs(answer - ref) < .03}

    groups = [s.active() if s.arm != "single" else (s.a,) for s, _ in lines]
    link = next(s for s, _ in lines if s.arm == "link")
    # Intervene on the wire alone, then remove each head in fresh processes.
    full = _restart(rows, groups + [(link.a, link.b), (np.zeros_like(link.a),)])
    no_b = _restart(rows, [(s.a,) for s, _ in lines])
    no_a = _restart(rows, [(s.b,) for s, _ in lines])
    restored = _restart(rows, groups[::-1])[::-1]
    if full[:-2] != restored:
        raise ValueError("failed restoration")
    baseline = hits(full[-1])
    arms = {}
    for (state, free), active, first, second in zip(lines, restored, no_b, no_a, strict=True):
        logits, chosen = competition(x, state.active(), state.arm != "single")
        slots = logits.argmax(axis=1)
        for i, (index, slot, answer) in enumerate(active):
            if (index != int(chosen[i]) or slot != slots[i]
                    or outcome(*base, slot, rows[i].args) != answer):
                raise ValueError("restart proposals")
        good, parent, child = hits(active), hits(first), hits(second)
        arms[state.arm] = dict(free=free, chosen=int(chosen.sum()), correct=len(good),
                               new=len(good & new), rare=len(good & rare),
                               changed=sum(z[1] != p[1] for z, p in zip(active, first, strict=True)),
                               gain=len(good - parent), harm=len(parent - good),
                               rare_gain=len((good - parent) & rare),
                               rare_harm=len((parent - good) & rare),
                               lost_bb=len(baseline - good))
        if state.arm != "single":
            arms[state.arm].update(without_a=len(child), rare_without_a=len(child & rare))
        if state.arm == "link":
            cut = hits(full[-2])
            arms[state.arm].update(wire_gain=len(good - cut), wire_harm=len(cut - good))
    return dict(seed=seed, direct=direct, bb=len(baseline), arms=arms)


def _clears(t, key):
    a = t["arms"]
    m = a[key]
    return (m["correct"] >= 2 + max(a[k]["correct"] for k in CONTROLS)
            and m["gain"] - m["harm"] >= 2 and m["rare"] >= a["fixed"]["rare"])


def run():
    start = monotonic()
    trials = [_trial(seed) for seed in SEEDS]
    if monotonic() - start > 120:
        raise TimeoutError("BH1 CPU budget")
    return dict(trials=trials, release=False, train=128, steps_free=32, test=96, rare=8,
                state_floats=5000, isolated=True,
                continue_arm={k: all(_clears(t, k) for t in trials) for k in CANDIDATES})


if __name__ == "__main__":
    print(json.dumps(run(), allow_nan=False, separators=(",", ":")))
