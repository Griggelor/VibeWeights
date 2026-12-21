"""Separate, balanced M4/M5 follow-up on new seeds. Run after the original trial."""
import argparse
from collections import Counter
from functools import partial
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import tempfile

from trial_development11m import (VERSION, WORDS, digest, encode, freeze, materials, preserve,
                                  require, revision, rng, study, task, vocabulary)
from trial_rates07 import SUBJECTS, examples


def balanced(seed):
    teacher = vocabulary(seed)
    stream = rng(VERSION, "balanced", seed)
    seen, counts, items = set(), Counter(), []
    for _ in range(50000):
        pair = [stream.choice(WORDS[::2]), stream.choice(WORDS[1::2])]
        stream.shuffle(pair)
        (text, labels), _ = task(stream, "Energie", pair, teacher)
        if counts[tuple(labels)] < 32 and text not in seen:
            items.append((text, labels))
            seen.add(text)
            counts[tuple(labels)] += 1
        if len(items) == 128:
            return items
    raise ValueError("unbalanced exam")


def score(course, items):
    matrix = [[0]*4, [0]*4]
    joint = 0
    for text, labels in items:
        answer = [int(p >= .5) for p in course.pupil.forecast(text)]
        joint += int(answer == labels)
        for cells, y, p in zip(matrix, labels, answer, strict=True):
            cells[2*y+p] += 1
    rules = [dict(selected=d.selected, rules=d.rules, used=dict(d.counts), searched=d.searched)
             for d in course.pupil.discovery]
    return dict(matrix=matrix, joint=joint, heads=rules, receipt=course.receipt)


def run(seed, depth=False):
    primary, control = ("deep", "flat") if depth else ("compose", "single")
    with tempfile.TemporaryDirectory() as root:
        base = freeze(Path(root), seed)[0]["spaced96"]
    stamp, before = digest(base), preserve(base, seed)
    blocks = materials(seed)
    courses = {k: study(base, f"balanced/{seed}", k, blocks, resume=True)[0]
               for k in (primary, control, "fixed")}
    changed = revision(base, courses[primary], blocks, 0, "facts")
    require(changed.pupil.words.signature(WORDS[0]) is None, "withdrawn evidence")
    items = balanced(seed)
    results = {}
    for mode, course in courses.items():
        require(all(b["choice"] == "a1" for b in course.history), "teaching differs")
        for s, expected in zip(SUBJECTS, before, strict=True):
            signals = [x for x, _ in examples(s, VERSION+"-old", 256, seed)]
            require(course.pupil.retained(s, signals) == expected, "regression")
        results[mode] = score(course, items)
    require(stamp == digest(base) and preserve(base, seed) == before, "base changed")
    return dict(seed=seed, base=stamp, tasks=digest(items), old=1024, withdrawal=changed.receipt,
                arms=results)


def report(rows, depth=False):
    primary, control = ("deep", "flat") if depth else ("compose", "single")
    protocol = "pt11m-depth-v1" if depth else "pt11m-discovery-v1"
    comparisons = {}
    for other in (control, "fixed"):
        diff = [r["arms"][primary]["joint"] - r["arms"][other]["joint"] for r in rows]
        wins = sum(d > 0 for d in diff)
        comparisons[other] = dict(delta=sum(diff), wins=wins, passed=sum(diff) > 0 and wins >= 9)
    return dict(protocol=protocol, rows=rows, comparisons=comparisons,
                autonomous_release=False, grade_one=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--depth", action="store_true")
    args = parser.parse_args()
    start = 1641 if args.depth else 1621
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        rows = list(pool.map(partial(run, depth=args.depth), range(start, start+16)))
        print(encode(report(rows, args.depth)))
