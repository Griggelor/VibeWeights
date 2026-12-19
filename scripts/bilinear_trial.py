"""Synthetic sparse matrix completion, sequential correction and cold replay."""
import argparse
import hashlib
import json
from dataclasses import asdict
from pathlib import Path
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from vibeweights.bilinear_expert import BilinearExpert

SIZE = 6
SEEDS = (11, 23, 37, 53, 71)
CELLS = [(i, j) for i in range(SIZE) for j in range(SIZE)]
TRAIN = [(i, j) for i, j in CELLS if (j-i) % SIZE not in (0, 1)]
HELD = [p for p in CELLS if p not in TRAIN]


def task(family):
    # Private to the simulator. No sign vector or target is passed to the predictor.
    a, b = {"one": ((1, -1, 1, 1, -1, -1), (-1, -1, 1, -1, 1, 1)),
            "two": ((-1, 1, 1, -1, 1, -1), (1, -1, -1, 1, 1, -1)),
            "exception": ((1, -1, 1, 1, -1, -1), (-1, -1, 1, -1, 1, 1))}[family]
    return {(i, j): a[i]*b[j]*(-1 if family == "exception" and i < 3 and j < 3 else 1)
            for i, j in CELLS}


def fit(model, samples, steps, local=None):
    history = []
    for k in range(steps):
        loss = model.step(samples, local_room=local)
        if k in (0, 1, 4, 9, 19, 39, 79, 159, steps-1):
            history.append([k+1, loss])
    return history


def train():
    states, traces = {}, {}
    for family in ("one", "two", "exception"):
        truth = task(family)
        examples = [(i, j, truth[i, j]) for i, j in TRAIN]
        for seed in SEEDS:
            label = f"{family}-{seed}"
            parent = BilinearExpert.create(SIZE, seed)
            stages = {"parent": asdict(parent), "clone": asdict(parent)}
            traces[label] = {"initial": fit(parent, examples, 240)}
            stages["learned"] = asdict(parent)
            # Update the same previously seen four cells, never the two held cells.
            changed = [(i, j, -y) for i, j, y in examples if i == 0]
            for arm, local in (("shared", None), ("local", 0)):
                candidate = BilinearExpert(**asdict(parent))
                traces[label][arm] = fit(candidate, changed, 40, local)
                stages[arm] = asdict(candidate)
                if arm == "local":
                    candidate.withdraw(0)
                    stages["withdrawn"] = asdict(candidate)
            states[label] = stages
    return states, traces


def predict(states):
    outputs = {}
    for key, stages in states.items():
        outputs[key] = {}
        for stage, weights in stages.items():
            learner = BilinearExpert(**weights)
            outputs[key][stage] = [learner.predict(i, j) for i, j in CELLS + [(6, 0), (0, 6)]]
    return outputs


def evaluate(outputs):
    summaries = {}
    for key, stages in outputs.items():
        truth = task(key.split("-")[0])
        if stages["parent"] != stages["clone"]:
            raise ValueError("clone drift")
        before = dict(zip(CELLS, stages["learned"]))
        per_stage = {}
        for name, answers in stages.items():
            observed = dict(zip(CELLS, answers))
            correct = {}
            for pair in CELLS:
                y = truth[pair]
                if pair[0] == 0:
                    if name in ("local", "shared"):
                        y = -y
                    if name == "withdrawn":
                        y = 0
                correct[pair] = observed[pair] == y
            per_stage[name] = dict(train=sum(correct[p] for p in TRAIN),
                                   new_pairs=sum(correct[p] for p in HELD),
                                   changed_new=sum(correct[p] for p in HELD if p[0] == 0),
                                   other=sum(correct[p] for p in CELLS if p[0] != 0),
                                   other_flips=sum(observed[p] != before[p] for p in CELLS if p[0] != 0),
                                   unknown=sum(v == 0 for v in answers[-2:]))
        summaries[key] = per_stage
    return summaries


def dump(path, obj):
    path.write_text(json.dumps(obj, indent=2, allow_nan=False, sort_keys=True) + "\n", encoding="utf-8")


def execute(folder):
    folder.mkdir(exist_ok=False)
    states, traces = train()
    weights = folder / "weights.json"
    dump(weights, states)
    raw = subprocess.check_output([sys.executable, str(Path(__file__).resolve()), "--predict", str(weights)])
    replay = json.loads(raw)
    if predict(states) != replay:
        raise ValueError("cold mismatch")
    report = dict(contract="bilinear-01", seeds=SEEDS, training=TRAIN, held=HELD,
                  cold_exact=True, weight_sha256=hashlib.sha256(weights.read_bytes()).hexdigest(),
                  traces=traces, predictions=replay, scores=evaluate(replay), admission=False)
    dump(folder / "report.json", report)
    return report


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument("--predict", type=Path)
    group.add_argument("--output", type=Path)
    args = p.parse_args()
    if args.predict:
        print(json.dumps(predict(json.loads(args.predict.read_text(encoding="utf-8")))))
    else:
        print(json.dumps(execute(args.output)["scores"], sort_keys=True))
