"""Held-out transfer, two one-variable interventions, and longer continuations."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path
import re
from time import perf_counter

from trial_curriculum11n import (advance, assess, digest, encode, evidence_error, grounding,
                                items, key, materials, memory_kib, parent, preserve, require,
                                verify_old, vocabulary, words)
from vibeweights.alignment11n import pupil_class

MODES = ("prefix", "suffix", "binding", "masked")
SEEDS = range(1721, 1737)


def truth(text, meanings):
    a, b, c, d, e, f, g = map(int, re.findall(r"\d+", text))
    first, second = [meanings[w] for w in words(text)]
    middle = a + c*first if a >= b else a
    final = f + e*second if middle >= d else f
    return int(final >= g), final


def probes(seed):
    meanings = vocabulary(seed)
    threshold, cause = [], []
    seen = set()
    for text, y, _ in items(seed, 4, "exam", 2048):
        predicted, final = truth(text, meanings)
        require(predicted == y, "oracle mismatch")
        if len(threshold) < 64 and 2 <= final < 23:
            # Both versions are newly constructed, independently of learner output.
            cut = text.rsplit("mindestens ", 1)[0]+"mindestens "
            s, t = [cut+str(k)+" Einheiten." for k in (final, final+1)]
            if s not in seen and t not in seen:
                threshold.append(((s, 1), (t, 0)))
                seen.update([s, t])
        if len(cause) < 64:
            first = words(text)[0]
            other = next(k for k in meanings if meanings[k] != meanings[first])
            alt = text.replace(first, other, 1)
            new, _ = truth(alt, meanings)
            if new != y and alt not in seen and text not in seen:
                cause.append(((text, y), (alt, new)))
                seen.update([text, alt])
        if len(cause) == len(threshold) == 64:
            break
    require(len(cause) == len(threshold) == 64, "insufficient paired cases")
    for pair in threshold + cause:
        require(all(truth(t, meanings)[0] == y for t, y in pair), "bad intervention")
    return threshold, cause


def pairs(pupil, data):
    changes = wins = 0
    for (a, y), (b, z) in data:
        p = int(pupil.forecast(a)[0][0] >= .5)
        q = int(pupil.forecast(b)[0][0] >= .5)
        changes += p != q
        wins += (p, q) == (y, z)
    return dict(changed=changes, correct=wins)


def extend(seed, initial):
    used = {r[0] for rows, _ in initial for r in rows}
    extra = []
    for family in range(4):
        rows = [r for r in items(seed, family, "school", 1500) if r[0] not in used]
        require(len(rows) >= 1000, "missing fresh lessons")
        extra.extend(rows[:1000])
    extra.sort(key=key)
    require(len(used | {r[0] for r in extra}) == 5000, "repeated lesson")
    # No new answers from the offered panels in this fixed-repeat cost probe.
    return initial + [(extra[i:i+10], initial[(i//10) % 100][1]) for i in range(0, 4000, 10)]


def train(name, seed, ancestor, base, plan, before, archive):
    cls = pupil_class(name)
    arm = "blind" if name == "masked" else "linked"
    identity = digest(["transfer11n", name, seed, plan[:100]])
    live = cls(ancestor, identity, arm, grounding(seed))
    records = []
    elapsed = 0.
    for j in range(0, len(plan), 25):
        group = plan[j:j+25]
        error = evidence_error(group, live.meanings)
        t = perf_counter()
        choices = advance(live, group, error, forced="0"*25 if arm == "blind" else None)
        elapsed += perf_counter()-t
        require(choices == "0"*25 and live.used == (j+25)*11, "changed instruction")
        saved = live.save()
        live = cls.restore(ancestor, identity, arm, *saved)
        require(verify_old(ancestor, base, seed-80, before) == 1024, "regression")
        if (j+25) % 100 == 0:
            if archive:
                (archive/f"{seed}-{name}-{(j+25)*10}.json").write_text(saved[0], encoding="utf-8")
            records.append((saved, elapsed, memory_kib()))
    return records, identity, arm


def run(seed, cache=None, archive=None):
    base, ancestor = parent(seed-80, cache)
    before = preserve(base, seed-80)
    plan = materials(seed)[0]["linked"]
    long = extend(seed, plan) if seed < 1723 else plan
    series = {name: train(name, seed, ancestor, base, long if name == "binding" else plan,
                          before, archive) for name in MODES}
    tasks = items(seed, 4, "exam", 128)
    cuts, causes = probes(seed)
    results, costs = {}, {}
    for name, (records, identity, arm) in series.items():
        results[name], costs[name] = [], []
        for saved, elapsed, peak in records:
            pupil = pupil_class(name).restore(ancestor, identity, arm, *saved)
            scores = assess(pupil, [tasks], None)[0][0]
            searched = sum(m.searched for m in pupil.methods)
            require(searched == 96*(pupil.used//32), "different search effort")
            results[name].append(dict(n=pupil.used//11*10, receipt=saved[1], bytes=len(saved[0]),
                                      searched=searched, exam=scores, threshold=pairs(pupil, cuts),
                                      cause=pairs(pupil, causes)))
            costs[name].append(dict(train_s=round(elapsed, 6), peak_kib=peak))
            require(pupil.save() == saved, "evaluation changed checkpoint")
    require(digest(base) == ancestor.pupil.base, "base changed")
    return dict(seed=seed, parent=ancestor.receipt, tasks=digest([tasks, cuts, causes]),
                arms=results), dict(seed=seed, times=costs)


def report(rows):
    require([r["seed"] for r in rows] == list(SEEDS), "incomplete trial")
    comparisons = {}
    for pair in ("suffix-prefix", "binding-prefix", "binding-suffix", "binding-masked"):
        a, b = pair.split("-")
        ds = [r["arms"][a][0]["exam"]["joint"]-r["arms"][b][0]["exam"]["joint"] for r in rows]
        wins = sum(d > 0 for d in ds)
        comparisons[pair] = dict(delta=sum(ds), wins=wins, passed=sum(ds) > 0 and wins >= 9)
    return dict(protocol="pt11n-transfer-v1", rows=rows, comparisons=comparisons,
                grade_one=False, autonomous_release=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--parents", type=Path)
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--timing", type=Path)
    parser.add_argument("--archive", type=Path)
    args = parser.parse_args()
    if args.archive:
        args.archive.mkdir(parents=True, exist_ok=False)
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        results = list(pool.map(partial(run, cache=args.parents, archive=args.archive), SEEDS))
    if args.timing:
        args.timing.write_text(encode([t for _, t in results])+"\n", encoding="utf-8")
    print(encode(report([r for r, _ in results])))
