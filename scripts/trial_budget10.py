"""PT10B: compare sparse selection with direct teaching at equal model work."""
from collections import Counter
import json
from pathlib import Path
import sys
import tempfile
import time

from trial_rates07 import SUBJECTS, examples, pretrain
from trial_school10 import SEEDS, teach, probability
from vibeweights.school10 import digest, require

CHEAP = ("sparse_margin", "sparse_error")
ARMS = ("cycle", "direct11", *CHEAP, "uncertain", "progress", "direct")


def evaluate(states, seed):
    tests = {s: examples(s, "budget10-exam", 128, seed) for s in SUBJECTS}
    return {arm: {s: sum((probability(m,s,x) >= .5) == y for x,y in rows)
                  for s,rows in tests.items()} for arm,m in states.items()}


def compare(pairs):
    differences = [sum(a.values())-sum(b.values()) for a,b in pairs]
    omitted = sum(a["omitted"]-b["omitted"] for a,b in pairs)
    wins = sum(d > 0 for d in differences)
    return dict(hit_delta=differences, omitted_delta=omitted, wins=wins,
                qualifies=sum(differences) > 0 and wins >= 5 and
                100*omitted >= -2*128*len(pairs))


def run():
    hits = {name: [] for name in ARMS}
    counts = {name: Counter() for name in ARMS}
    work = {}
    with tempfile.TemporaryDirectory() as tmp:
        for seed in SEEDS:
            start = pretrain(seed)
            token = digest(start)
            states = {}
            for name in ARMS:
                begin = time.perf_counter()
                path = Path(tmp)/f"{seed}-{name}.db"
                model, cost, _ = teach(path, start, seed, name)
                print(seed, name, round(time.perf_counter()-begin,4), file=sys.stderr)
                require(token == digest(start), "start changed")
                states[name] = model
                counts[name].update(cost.pop("allocation"))
                require(work.setdefault(name, cost) == cost, "work changed across starts")
            for name, result in evaluate(states, seed).items():
                hits[name].append(result)
    paired = {}
    for name in CHEAP:
        require(work[name]["units"] == work["direct11"]["units"] == 528, "budget mismatch")
        paired[name] = compare(list(zip(hits[name],hits["direct11"],strict=True)))
    return dict(protocol="PT10B", seeds=SEEDS, exam_per_subject=128,
                hits=hits, allocation=counts, work_per_seed=work, vs_direct11=paired)


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, separators=(",", ":"), allow_nan=False))
