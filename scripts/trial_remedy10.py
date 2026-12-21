"""PT10F/I. Paired tutoring and longitudinal tests on the PT10 learner."""
from collections import Counter
from dataclasses import asdict
import argparse
import json
from pathlib import Path
import sys
import tempfile
import time

from trial_curriculum10 import COURSES, calibrate, lessons
from trial_rates07 import SUBJECTS, TAUGHT, examples, pretrain
from trial_school10 import learn, probability, teach, verify
from vibeweights.school10 import Lesson, Proposal, School, digest, require

SEEDS = tuple(range(211, 227))
ARMS = ("cycle", "new", "direct11", "sparse_error", "remedy")
FOLLOW = ("old_only", "spaced")
CHECKS = ("before", "after", "old_only24", "old_only96", "spaced24", "spaced96")
N = 256
VERSION = "pt10fi-v1"


def material(seed, phase, n, stamp, token):
    def blocks(split):
        result = []
        for s in TAUGHT:
            source = f"{VERSION}-{phase}-{n}-{split}-{s}"
            rows = examples(s, source, 8, seed)
            result.append(Lesson(s,split,source,tuple((tuple(x),y) for x,y in rows)))
        return tuple(result)
    return Proposal(stamp,token,n,blocks("teach"),blocks("probe"))


def train(root, seed, start, arm, origin):
    """Continue only a journal with an identical start, strategy and source."""
    follow = arm in FOLLOW
    phase = "follow" if follow else "tutor"
    source = digest([VERSION, seed, phase])
    limit = 96 if follow else 24
    budget = 1536 if follow else 384 if arm in ("cycle","new") else 528
    path = root/f"{seed}-{origin}-{arm}.db"
    settings = dict(course=[VERSION, phase, origin], subjects=TAUGHT, initial=start,
                    strategy=arm, seed=seed, budget=budget, limit=limit)
    saved = {}
    milestones = (24,96) if follow else (24,)
    for end in milestones:
        with School(path, **settings) as school:
            n, stamp, _, _ = school.snapshot()
            while n < end:
                p = material(seed, phase, n, stamp, source)
                stamp = school.confirm(p, current_source=lambda: source, authorized=digest(asdict(p)),
                                       verify=verify, step=learn, probability=probability)
                n += 1
            # A fully completed journal may be reopened for reproduction.
            row = school.db.execute("SELECT stamp,model FROM lessons10 WHERE n=?", (end,)).fetchone()
        with School(path, **settings) as restored:
            require(restored.db.execute("SELECT stamp,model FROM lessons10 WHERE n=?",
                                        (end,)).fetchone() == row, "checkpoint changed")
            saved[end] = json.loads(row[1])
            require(saved[end]["heads"]["omitted"] == start["heads"]["omitted"],
                    "omitted head changed")
            events = restored.history()
    require(len(events) == limit and events[-1]["spent"] == budget, "wrong final budget")
    work = {k:sum(r["cost"][k] for r in events) for k in events[0]["cost"]}
    work["units"] = events[-1]["spent"]
    selected = Counter(r["selected"] for r in events)
    return saved, work, selected


def freeze(root, seed):
    start, _, _ = teach(root/f"base-{seed}.db", pretrain(seed), seed, "direct11")
    before = digest(start)
    branches, costs, choices = {}, {}, {}
    for arm in ARMS:
        saved, costs[arm], choices[arm] = train(root,seed,start,arm,"base")
        states = dict(before=start, after=saved[24])
        for method in FOLLOW:
            future, work, counts = train(root,seed,saved[24],method,arm)
            require(costs.setdefault(method,work) == work and
                    choices.setdefault(method,counts) == counts, "unequal follow-up")
            for n,m in future.items():
                states[f"{method}{n}"] = m
        branches[arm] = states
    require(digest(start) == before, "paired start changed")
    return branches, costs, choices


def exam(seed, split, course):
    """Generate only in the evaluator, after both follow-up branches close."""
    return {s:examples(s,f"{VERSION}-exam-{split}-{course}",N,seed) for s in SUBJECTS}


def score(model, data, name):
    graph, _ = lessons(name)
    home = calibrate("home",3)
    result = Counter({s:0 for s in SUBJECTS})
    result.update(dict(together=0, middle=0, final=0, masked=0))
    flags = []
    def classify(subject,x):
        return int(probability(model,subject,x) >= .5)
    for i in range(N):
        signals = {s:tuple(data[s][i][0][:3]) for s in graph.subjects}
        truth = tuple(data[s][i][1] for s in graph.subjects)
        a,b,c = truth
        mid = a ^ b if name == "sequence" else a & b
        bits, intermediate, output = graph.solve(signals,home,"home",classify)
        require(output is not None, "absent outcome")
        for s,got,want in zip(graph.subjects,bits,truth,strict=True):
            result[s] += got == want
        x,y = data["omitted"][i]
        omit = classify("omitted",x) == y
        together = bits == truth
        final = output == (mid ^ c)
        result["omitted"] += omit
        result["middle"] += intermediate == mid
        result["together"] += together
        result["final"] += final
        result["masked"] += final and not together
        flags.append((together,final,omit))
    return result, flags


def transitions(prior, now):
    counts = Counter()
    for left,right in zip(prior,now,strict=True):
        for metric,x,y in zip(("together","final","omitted"),left,right,strict=True):
            counts[metric+"_lost"] += x and not y
            counts[metric+"_gained"] += y and not x
    return counts


def evaluate(branches, seed, totals, changes, paired):
    for name in COURSES:
        repeated = exam(seed,"panel",name)
        unseen = exam(seed,"fresh",name)
        for arm,states in branches.items():
            frozen = digest(states)
            trace = {}
            rows = {}
            for phase in CHECKS:
                row, trace[phase] = score(states[phase],repeated,name)
                rows[phase] = row
                totals[arm][name].setdefault(phase,Counter()).update(row)
                if phase != "before":
                    ref = "before" if phase == "after" else "after"
                    delta = transitions(trace[ref],trace[phase])
                    changes[arm][name].setdefault(phase,Counter()).update(delta)
                if phase in ("old_only96","spaced96"):
                    fresh, _ = score(states[phase],unseen,name)
                    rows[phase+"_fresh"] = fresh
                    totals[arm][name].setdefault(phase+"_fresh",Counter()).update(fresh)
            for phase,r in rows.items():
                paired[arm].setdefault(phase,[]).append(r["together"])
            require(frozen == digest(states), "evaluation changed checkpoint")


def run(directory, seeds=SEEDS):
    directory.mkdir(parents=True,exist_ok=True)
    totals, changes = ({a:{c:{} for c in COURSES} for a in ARMS} for _ in range(2))
    paired = {a:{} for a in ARMS}
    allocations = {a:Counter() for a in (*ARMS,*FOLLOW)}
    work = {}
    for seed in seeds:
        begin = time.perf_counter()
        branches, cost, counts = freeze(directory,seed)
        print(seed,"train",round(time.perf_counter()-begin,4),file=sys.stderr)
        require(not work or work == cost, "work mismatch")
        work = cost
        for arm,count in counts.items():
            allocations[arm].update(count)
        evaluate(branches,seed,totals,changes,paired)
    # Store counts per seed across both courses in fixed seed order.
    by_seed = {}
    for arm,stages in paired.items():
        by_seed[arm] = {k:[v[i]+v[i+1] for i in range(0,len(v),2)] for k,v in stages.items()}
    return dict(protocol=VERSION, seeds=seeds, per_course_seed=N, totals=totals,
                changes=changes, together_by_seed=by_seed, work_per_seed=work,
                allocations=allocations)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--journal-dir", type=Path, help="retain or resume all trusted journals")
    args = parser.parse_args()
    if args.journal_dir:
        report = run(args.journal_dir)
    else:
        with tempfile.TemporaryDirectory() as tmp:
            report = run(Path(tmp))
    print(json.dumps(report,sort_keys=True,separators=(",",":"),allow_nan=False))
