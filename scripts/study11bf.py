"""PT11BF1. Training and evaluation stay separate. No writes to BB."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from time import monotonic

import numpy as np

from audit11bc import _execute
from study11bd import BA, BB, cases, references
from vibeweights.access11bc import diagnose, display
from vibeweights.repair11bd import load, observe, outcome
from vibeweights.retention11bf import choose, combine, empty, teach

SEEDS = range(12101, 12105)
ORDERS = ((0, 1, 2), (1, 2, 0), (2, 0, 1))


def sections(seed, test):
    rows = cases(seed, 0, test) + cases(seed, 1, test)
    return tuple([r for r in rows if (r.slot - 38) % 3 == g] for g in range(3))


def _training(base, seed):
    return [[(np.array(observe(*base, r.request()[0])), r.slot) for r in rows]
            for rows in sections(seed, False)]


def _joint(samples, order):
    return [s for group in zip(*(samples[i] for i in order), strict=True) for s in group]


def _specialists(samples):
    return [teach(empty(), batch, 4) for batch in samples]


def donors(seed=12101):
    return tuple(a @ b for a, b in _specialists(_training(load(BA, BB), seed)))


class Exam:
    def __init__(self, base, seed):
        self.base = base
        self.rows = sum(sections(seed, True), [])
        self.x = np.array([observe(*base, r.request()[0]) for r in self.rows])
        self.ref = references(self.rows)

    def score(self, matrices):
        choices = choose(self.x, matrices)
        scores, hits = [], []
        for i, (r, ref, slot) in enumerate(zip(self.rows, self.ref, choices.tolist(), strict=True)):
            if i % 32 == 0:
                scores.append(dict(n=32, direct=0, found=0, activated=0, output=0, unavailable=0, correct=0))
                hits.append(set())
            direct = outcome(*self.base, r.slot, r.args)
            actual, value = _execute(*self.base, slot, r.args)
            rendered = display(value, "json") if value is not None else None
            layers = diagnose(direct=abs(direct-ref) < .03, found=slot == r.slot,
                              activated=None if actual is None else actual == r.slot,
                              value=value, rendered=rendered, style="json")
            scores[-1]["unavailable"] += int(actual is None)
            for key in ("direct", "found", "activated", "output"):
                scores[-1][key] += int(layers[key] is True)
            if layers["found"] and layers["activated"] and layers["output"] and abs(value-ref) < .03:
                scores[-1]["correct"] += 1
                hits[-1].add(i)
        return scores, hits


def evaluate(seed, matrix):
    return Exam(load(BA, BB), seed).score([matrix])[0]


def controls(seed):
    base = load(BA, BB)
    samples = _training(base, seed)
    exam = Exam(base, seed)
    a, b = teach(empty(), _joint(samples, ORDERS[0]), 12)
    return dict(cooperation=exam.score([u @ v for u, v in _specialists(samples)])[0],
                direct=exam.score([a @ b])[0])


def _restart(exam, models):
    with tempfile.TemporaryDirectory() as name:
        work = Path(name)
        src = Path(__file__).resolve().parents[1] / "src/vibeweights"
        for path in [BA, BB, *(src / f for f in ("child11ba.py", "compiler11bb.py",
                                                  "repair11bd.py", "retention11bf.py"))]:
            shutil.copyfile(path, work / path.name)
        request = dict(requests=[r.request() for r in exam.rows],
                       models=[[[a.tolist(), b.tolist()] for a, b in group] for group in models])
        proc = subprocess.run([sys.executable, "-I", "-S", "-B", "-X", "utf8", "retention11bf.py"],
                              cwd=work, input=json.dumps(request, allow_nan=False),
                              capture_output=True, text=True, timeout=30, env={})
        if proc.returncode:
            raise RuntimeError(proc.stderr[:750])
        replay = json.loads(proc.stdout)
    for group, actual in zip(models, zip(*replay, strict=True), strict=True):
        slots = choose(exam.x, [a @ b for a, b in group]).tolist()
        expected = [[slot, outcome(*exam.base, slot, row.args)]
                    for slot, row in zip(slots, exam.rows, strict=True)]
        if list(actual) != expected:
            raise ValueError("isolated factor replay")


def _compare(before, after):
    return dict(lost=len(before - after), gained=len(after - before))


def _snapshot(exam, factors, baseline, previous, first):
    matrices = [a @ b for a, b in factors]
    counts, hits = exam.score(matrices)
    for i, r in enumerate(counts):
        r.update(bb=_compare(baseline[i], hits[i]), previous=_compare(previous[i], hits[i]),
                 since_section=_compare(first[i], hits[i]) if i in first else None)
    return dict(rank=[int(np.linalg.matrix_rank(m)) for m in matrices],
                norm=[float(np.linalg.norm(m)) for m in matrices],
                params=sum(a.size+b.size for a, b in factors),
                correct=sum(map(len, hits)), lost=sum(r["bb"]["lost"] for r in counts),
                sections=counts), hits


def _trial(seed):
    base = load(BA, BB)
    samples = _training(base, seed)
    exam = Exam(base, seed)
    before, baseline = exam.score([np.zeros((50, 50))])
    specialists = _specialists(samples)
    trials = []
    replays = []
    for order in ORDERS:
        shared = empty()
        mixed = empty()
        schedule = _joint(samples, order)
        experts = []
        history, previous, first = {}, {}, {}
        for step, index in enumerate(order):
            shared = teach(shared, samples[index], 12)
            mixed = teach(mixed, schedule[32*step:32*(step+1)], 12)
            experts.append(specialists[index])
            models = dict(joint=[mixed], sequential=[shared], cooperation=experts,
                          mean=[combine(experts, True)], addition=[combine(experts, False)])
            for name, factors in models.items():
                anchor = first.setdefault(name, {})
                row, hits = _snapshot(exam, factors, baseline, previous.get(name, baseline), anchor)
                previous[name] = hits
                if name != "joint":
                    anchor[index] = hits[index]
                history.setdefault(name, []).append(row)
        if any(rows[-1]["params"] != 1200 for rows in history.values()):
            raise ValueError("parameter budget")
        replays.extend(models.values())
        trials.append(dict(order=list(order), arms=history))
    # Remove all adapters, then restore the first candidate in a clean process.
    _restart(exam, replays + [[empty()], replays[0]])
    return dict(seed=seed, bb=before, donors=[
        dict(rank=int(np.linalg.matrix_rank(a @ b)), norm=float(np.linalg.norm(a @ b)))
        for a, b in specialists], trials=trials)


def _clears(run, name):
    for trial in run["trials"]:
        rows = trial["arms"]
        controls_ = [rows[k][-1] for k in ("joint", "sequential")]
        target = rows[name][-1]
        bb = sum(r["correct"] for r in run["bb"])
        if (target["correct"] < 2 + max(bb, *(r["correct"] for r in controls_))
                or target["lost"] > min(r["lost"] for r in controls_)):
            return False
    return True


def run():
    start = monotonic()
    runs = [_trial(seed) for seed in SEEDS]
    if monotonic() - start > 120:
        raise TimeoutError("PT11BF1 CPU budget")
    return dict(seeds=runs, isolated=True, labels=96, updates_per_candidate=96,
                updates_computed_per_seed=7*96, test_per_stage=96, dtype="float64",
                end_params=1200, end_bytes=9600, max_rank=12, release=False,
                continue_merge={name: all(_clears(r, name) for r in runs)
                                for name in ("mean", "addition")})


if __name__ == "__main__":
    print(json.dumps(run(), allow_nan=False, separators=(",", ":")))
