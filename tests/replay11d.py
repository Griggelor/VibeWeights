"""Optional D1 journal audit, starting at each recorded PT11A base.

PYTHONPATH=src python tests/replay11d.py --journal-dir /path/to/retained/run
"""
import argparse
from collections import Counter
from hashlib import sha256
import json
import math
from pathlib import Path
import random
import sys

from test_exchange_audit11d import infer, label, scalar_round, unit

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
try:
    from trial_rates07 import forward  # Production side of the final comparisons only.
finally:
    sys.path.pop(0)


ROLES = ("a", "b")
MODES = ("solo", "blind", "gated", "positive", "to_a", "to_b")


def check(ok, context):
    if not ok:
        raise ValueError(f"PT11D replay mismatch: {context}")


def encode(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(value):
    return sha256(encode(value).encode()).hexdigest()


def stream(key):
    return random.Random(int(sha256(key.encode()).hexdigest(), 16))


def starting_pair(base, seed):
    r = stream(f"init:{seed+10000}")
    # Discard the PT07 core and first three readouts. Biases draw no numbers.
    for _ in range(16+3*4):
        r.uniform(-.3, .3)
    b = [r.uniform(-.3, .3) for _ in range(4)] + [0.]
    return {"a":(base["heads"]["switch"], [0.]*4), "b":(b, [0.]*4)}


def material(seed):
    def signal(r):
        return tuple(r.uniform(-1,1) for _ in range(3)) + (1.,)
    train = stream(f"pt11d-v1:teach:{seed}")
    groups = [{owner:[signal(train) for _ in range(32)] for owner in ROLES} for _ in range(24)]
    exam = stream(f"pt11d-v1:assessment:same:{seed}")
    inputs = [signal(exam) for _ in range(512)]
    seen = {x for group in groups for pool in group.values() for x in pool}
    check(len(seen.union(inputs)) == 24*64+512, (seed,"overlap"))
    return groups, inputs


def checkpoint(data, mode, n, heads, history, inputs, stats):
    key = f"{mode}@{n}"
    where = (data["seed"],data["world"],key)
    base = data["origin"]
    run = data["runs"][mode]
    transcript, body, receipt = run["saved"][str(n)]
    check(transcript == encode(history) and digest(body) == receipt, where)
    record = json.loads(body)
    check(record[:4] == ["pt11d-binding-v1",digest(base),data["world"],n], where)
    parent = digest([run["origin"],history])
    correct = []
    for who, row in zip(ROLES, record[4], strict=True):
        check(row[:2] == [who,digest([parent,who])], (where,who,"lineage"))
        h,d = heads[who]
        state = data["models"][key][who]
        weights = state["heads"]["switch"]
        core = base["shared"]
        expected = [v + u*z for r,u in zip(core,unit(h),strict=True)
                    for v,z in zip(r,d,strict=True)]
        actual = [v for r in state["shared"] for v in r]
        check(weights == row[2], (where,who,"exported head"))
        delta = max(abs(a-b) for a,b in zip(h+d+expected, row[2]+row[3]+actual, strict=True))
        check(math.isfinite(delta) and delta < 1.e-10, (where,who,"weights",delta))
        stats["max_abs_error"] = max(stats["max_abs_error"],delta)
        hits = []
        for i,x in enumerate(inputs):
            independent = infer(core, heads[who], x)[1] >= .5
            observed = forward(state,"switch",x)[1] >= .5
            check(independent == observed, (where,who,"prediction",i))
            hits.append(independent == label(who,data["world"],x))
        correct.append(hits)
        stats["decisions"] += len(inputs)
    stats["paired_checkpoints"] += 1
    return sum(a and b for a,b in zip(*correct, strict=True))


def audit(folder):
    stats = Counter()
    both = {"near":Counter(), "far":Counter()}
    for seed in range(701,717):
        groups, inputs = material(seed)
        common = None
        for world in both:
            data = json.loads((folder/f"{seed}-{world}.json").read_text(encoding="utf-8"))
            base = data["origin"]
            check(data["seed"] == seed and data["world"] == world and
                  set(data["runs"]) == set(MODES) and (common is None or common == base),
                  (seed,world,"journal"))
            common = base
            start = starting_pair(base,seed)
            for mode in MODES:
                run = data["runs"][mode]
                context = (seed,world,mode)
                check(run["origin"] == digest(["pt11d-v1",seed,world,mode,start,groups,digest(base)])
                      and set(run["saved"]) == {"8","24"}, context)
                heads, history = start, []
                for n,(group, row) in enumerate(zip(groups, run["events"], strict=True),1):
                    heads,event = scalar_round(base["shared"],heads,group,mode,world)
                    check(encode(event) == encode(row), (context,n,"event"))
                    history.append(event)
                    stats["head_events"] += len(event)
                    stats["updates"] += sum(e["updates"] for e in event.values())
                    if n in (8,24):
                        both[world][f"{mode}@{n}"] += checkpoint(
                            data,mode,n,heads,history,inputs,stats)
                stats["trajectories"] += 1
    return dict(checks=stats, both_correct=both)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--journal-dir", type=Path, required=True)
    print(encode(audit(parser.parse_args().journal_dir)))
