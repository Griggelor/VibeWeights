"""PT09D / PT10. Matched lesson choices on the PT07 four-head learner."""
from collections import Counter
from contextlib import nullcontext
from dataclasses import asdict
import argparse
import json
import math
from pathlib import Path
import sys
import tempfile
import time

from trial_rates07 import SUBJECTS, TAUGHT, examples, forward, pretrain, step
from vibeweights.school10 import Lesson, Proposal, School, digest, require

COURSE = "pt10-1"
SEEDS = tuple(range(101, 109))
ARMS = ("cycle", "repeat", "random", "uncertain", "progress", "direct", "new")
ROUNDS = 24


def verify(subject, x):
    # Independently implemented algebra for the PT07 teacher. This checks
    # transcription and labels but cannot disprove a shared false premise.
    a, b, c, bias = x
    require(bias == 1 and subject in TAUGHT, "inadmissible lesson")
    return int({"old_a": 20*a+12*b-7*c+2,
                "old_b": -4*a+10*b+6*c-1,
                "new": -20*a+8*b+16*c-1}[subject] > 0)


def learn(model, subject, row):
    step(model, subject, row, .1, 1.)


def probability(model, subject, x):
    return forward(model, subject, x)[1]


def block(seed, n, split, subject):
    source = f"{COURSE}-{split}-{n}-{subject}"
    rows = examples(subject, source, 8, seed)
    return Lesson(subject, split, source, tuple((tuple(x), y) for x, y in rows))


def proposal(seed, n, parent, strategy, source):
    def index(s):
        return 0 if strategy == "repeat" and s == "new" else n
    return Proposal(parent, source, n,
                    tuple(block(seed, index(s), "teach", s) for s in TAUGHT),
                    tuple(block(seed, n, "probe", s) for s in TAUGHT))


def teach(path, start, seed, strategy):
    source = digest([COURSE, seed, "teacher-1"])
    settings = dict(course=COURSE, subjects=TAUGHT, initial=start, strategy=strategy,
                    seed=seed, budget=120*ROUNDS, limit=ROUNDS)
    # Reopen at a fixed boundary. No exercise or feedback from the final
    # evaluator is available in this routine.
    previous = None
    for end in (12, ROUNDS):
        with School(path, **settings) as school:
            if previous is not None:
                require(previous == school.snapshot(), "failed restart")
            while True:
                n, stamp, _, _ = school.snapshot()
                if n >= end:
                    break
                # Freeze admission before handing the menu to the scheduler.
                lesson = proposal(seed, n, stamp, strategy, source)
                admission = digest(asdict(lesson))
                school.confirm(lesson, current_source=lambda: source, verify=verify,
                               authorized=admission, step=learn, probability=probability)
            previous = school.snapshot()
    with School(path, **settings) as school:
        require(previous == school.snapshot(), "last checkpoint")
        events = school.history()
        _, stamp, model, spent = school.snapshot()
    require(model["heads"]["omitted"] == start["heads"]["omitted"], "omitted head changed")
    costs = {k: sum(event["cost"][k] for event in events) for k in events[0]["cost"]}
    allocation = Counter(event["selected"] for event in events)
    return model, dict(allocation=dict(allocation), units=spent, **costs), stamp


def examine(states, seed):
    # Construct only after all training AND delayed follow-up states are fixed.
    # No final example enters choice, admission or the delayed lesson schedule.
    result = {}
    for subject in SUBJECTS:
        held = examples(subject, "pt10-exam", 128, seed)
        prior = None
        scores = []
        for model in states:
            hits = [(probability(model, subject, x) >= .5) == bool(y) for x, y in held]
            require(len(hits) == 128, "exam coverage")
            if prior is None:
                prior = hits
            scores.append([sum(hits), sum(a and not b for a,b in zip(prior,hits)),
                           sum(b and not a for a,b in zip(prior,hits))])
        result[subject] = scores
    return result


def arm_trial(root, start, seed, strategy):
    from copy import deepcopy
    model, accounting, stamp = teach(root/f"{strategy}-{seed}.sqlite", start, seed, strategy)
    delayed = deepcopy(model)
    for n in range(8):
        s = TAUGHT[n % 3]
        for row in block(seed, n, "delay", s).rows:
            learn(delayed, s, row)
    scores = examine((start, model, delayed), seed)
    return {"scores": scores, "work": accounting, "checkpoint": stamp}


def report(trials):
    def mean(values):
        values = list(values)
        return math.fsum(values) / len(values)
    def score(row, phase):
        return mean(row["scores"][s][phase][0] / 128 for s in SUBJECTS)
    summary = {}
    for name, rows in trials.items():
        subjects = {}
        for s in SUBJECTS:
            subjects[s] = [[round(mean(r["scores"][s][phase][key]/128 for r in rows), 6)
                            for key in range(3)] for phase in range(3)]
        counts = Counter()
        for row in rows:
            counts.update(row["work"]["allocation"])
        summary[name] = dict(by_subject=subjects, selection=dict(counts),
                             macro=[round(mean(score(row,i) for row in rows), 6) for i in range(3)],
                             mean_worst=round(mean(min(row["scores"][s][1][0] for s in SUBJECTS)
                                                   /128 for row in rows), 6),
                             per_run={k:v for k,v in rows[0]["work"].items() if k != "allocation"})
    paired = {}
    for control in ARMS:
        if control == "progress":
            continue
        pairs = list(zip(trials["progress"], trials[control], strict=True))
        delta = [score(a, 1)-score(b, 1) for a,b in pairs]
        omission = mean((a["scores"]["omitted"][1][0]-b["scores"]["omitted"][1][0])/128
                        for a,b in pairs)
        paired[control] = dict(by_seed=delta, mean=mean(delta), omitted=omission,
                               wins=sum(d>0 for d in delta), ties=delta.count(0))
    advance = all(paired[x]["mean"] > 0 and paired[x]["omitted"] >= -.02
                  for x in ("cycle", "direct"))
    return {"means": summary, "progress_minus_control": paired,
            "broader_trial_criterion": advance}


def run(seeds=SEEDS, detail=False, journal_dir=None):
    trials = {name: [] for name in ARMS}
    if journal_dir is not None:
        Path(journal_dir).mkdir(parents=True, exist_ok=True)
    with (tempfile.TemporaryDirectory() if journal_dir is None else nullcontext(journal_dir)) as tmp:
        for seed in seeds:
            initial = pretrain(seed)
            prior = digest(initial)
            for name in ARMS:
                begin = time.perf_counter()
                row = arm_trial(Path(tmp), initial, seed, name)
                print(seed, name, round(time.perf_counter()-begin, 4), file=sys.stderr)
                trials[name].append(row)
                require(digest(initial) == prior, "contaminated paired start")
    result = dict(protocol=COURSE, seeds=seeds, rounds=ROUNDS, exam_per_subject=128,
                  phases=["before", "after", "delayed"], metrics=["correct", "lost", "gained"],
                  **report(trials))
    if detail:
        result["trials"] = trials
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--detail", action="store_true", help="include per-seed receipts")
    parser.add_argument("--journal-dir", type=Path, help="retain or resume trusted course databases")
    args = parser.parse_args()
    print(json.dumps(run(detail=args.detail, journal_dir=args.journal_dir), sort_keys=True, separators=(",", ":"), allow_nan=False))
