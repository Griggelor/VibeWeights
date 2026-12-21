"""One thousand lessons, matched interventions, and host-verified snapshots."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import partial
import json
from pathlib import Path
import random
import re
from time import perf_counter

from lineage11n import parent
from trial_rates07 import SUBJECTS, examples
from trial_development11m import preserve
from vibeweights.continuation11n import ARMS, VERSION, Pupil, advance
from vibeweights.curriculum11n import items, vocabulary, words
from vibeweights.meaning11m import evidence
from vibeweights.school10 import digest, encode, require

PAIRS = ("active-linked", "active-random", "active-flat", "active-blind",
         "linked-subject", "linked-mixed")
SEEDS = range(1701, 1717)


def key(row):
    text = row[0]
    nums = re.findall(r"\d+", text)
    return digest([words(text), nums[0], nums[1], nums[-1]])


def materials(seed):
    school = [sorted(items(seed, i, "school", 250), key=key) for i in range(4)]
    offers = [items(seed, i, "offer", 100) for i in range(4)]
    # Select the same hundred repeats before changing the schedule.
    main = [row for family in school for i, row in enumerate(family) if i % 10 != 9]
    repeats = [row for family in school for row in family[9::10]]
    require(len(set(r[0] for r in main+repeats)) == 1000, "duplicate teaching text")
    plans = {}
    for mode in ("linked", "subject", "mixed"):
        rows, anchors = main[:], repeats[:]
        if mode == "linked":
            rows.sort(key=key)
            anchors.sort(key=key)
        elif mode == "mixed":
            r = random.Random(f"order/{seed}")
            r.shuffle(rows)
            r.shuffle(anchors)
        plans[mode] = [(rows[i*9:i*9+9]+[anchor], [group[i] for group in offers])
                       for i, anchor in enumerate(anchors)]
    bag = digest(sorted(main+repeats+repeats))
    for plan in plans.values():
        require(digest(sorted(r for core, _ in plan for r in core+core[-1:])) == bag, "unequal lessons")
    return plans, bag


def grounding(seed):
    return {f"lesson/{i}": evidence("Depot", w, 10, 4, 2, sign, 0)
            for i, (w, sign) in enumerate(vocabulary(seed).items())}


def evidence_error(groups, meanings):
    word = words(groups[4][0][0][0])[0]
    return evidence("Depot", word, 10, 4, 2, -meanings[word], 0)


def panel(seed, planned):
    data = [items(seed, k, "exam", 64 if k < 4 else 128) for k in range(5)]
    def signature(text):
        nums = list(map(int, re.findall(r"\d+", text)))
        if "Lieferplan" in text:
            nums = [*nums[:2], nums[-1]]
        return tuple(nums)
    seen = {signature(text) for ordinary, offers in planned for text, *_ in ordinary+offers}
    require(not seen.intersection(signature(row[0]) for group in data for row in group),
            "numeric overlap")
    return data


def assess(pupil, data, previous):
    output, hits = [], []
    for family, tasks in enumerate(data):
        a, b = [0]*4, [0]*4
        joint, normal, flags = 0, 0, []
        for text, y, z in tasks:
            result = pupil.forecast(text)
            require(result is not None, "lost grounding")
            learned, neural = result
            first, second = [int(p >= .5) for p in learned]
            a[2*y+first] += 1
            b[2*z+second] += 1
            correct = (first, second) == (y, z)
            flags.append(correct)
            joint += correct
            normal += tuple(int(p >= .5) for p in neural) == (y, z)
        lost = sum(was and not now for was, now in zip(previous[family], flags)) if previous else 0
        output.append(dict(a=a, b=b, joint=joint, neural=normal, lost=lost))
        hits.append(flags)
    return output, hits


def verify_old(ancestor, base, seed, before):
    require(digest(base) == ancestor.pupil.base, "base changed")
    for s, expected in zip(SUBJECTS, before, strict=True):
        signals = [x for x, _ in examples(s, "pt11m-v1-old", 256, seed)]
        require(ancestor.pupil.retained(s, signals) == expected, "altered old prediction")
    return sum(map(len, before))


def revoke(ancestor, identity, seed, history, saved, phase, folder):
    # Rebuild from the pre-phase checkpoint without the second ordinary answer.
    # A separate pupil starts before lesson 1, with no imported PT11N history.
    amended = Pupil.restore(ancestor, identity, "active", *saved)
    groups = history[phase]
    advance(amended, groups, evidence_error(groups, amended.meanings), omit=1)
    fresh = Pupil(ancestor, identity, "active", grounding(seed))
    for i, groups in enumerate(history[:phase+1]):
        advance(fresh, groups, evidence_error(groups, fresh.meanings), omit=1 if i == phase else None)
    require(amended.save() == fresh.save() and fresh.used == (phase+1)*275-1, "revision failed")
    if folder:
        (folder/f"{seed}-revised-{phase}.json").write_text(amended.save()[0], encoding="utf-8")
    return amended.save()[1]


def memory_kib():
    try:
        import resource
        return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    except ImportError:
        return None


def study(seed, arm, base, ancestor, groups, before, active, folder):
    identity = digest([VERSION, seed, arm, ancestor.receipt, groups])
    live = Pupil(ancestor, identity, arm, grounding(seed))
    phases, checkpoints, resources = [], [], []
    random_help = random.Random(f"choice/{seed}")
    for i, group in enumerate(groups):
        start = live.save()
        forced = None
        if arm in ("blind", "flat"):
            forced = active[i]["choices"]
        elif arm == "random":
            forced = "".join(str(random_help.randint(1, 4)) for _ in group)
        conflict = evidence_error(group, live.meanings)
        t = perf_counter()
        choices = advance(live, group, conflict, forced=forced)
        training = perf_counter()-t
        require(live.used == 275*(i+1) and live.meanings == vocabulary(seed), "lost teaching")
        first = group[0][0][0][0]
        unknown = first.replace(words(first)[0], "unbekannt")
        require(words(unknown) and live.forecast(unknown) is None, "unsafe answer")
        require(live.projection == ancestor.pupil.projection, "projection changed")
        saved = live.save()
        if folder:
            (folder/f"{seed}-{arm}-{i}.json").write_text(saved[0], encoding="utf-8")
        t = perf_counter()
        live = Pupil.restore(ancestor, identity, arm, *saved)
        restart = perf_counter()-t
        stats = [s.stats() for s in live.methods]
        totals = {k: sum(s[k] for s in stats) for k in stats[0]}
        require(totals["searched"] == 2*(live.used//32)*48, "search cost")
        record = dict(n=(i+1)*250, old=verify_old(ancestor, base, seed-60, before),
                      receipt=saved[1], restart=True, facts=len(live.meanings),
                      asked=25-choices.count("0"), choices=choices, **totals,
                      delayed=live.timeline[-1]["deferred"], unknown=True,
                      units=sum(h.stats()["units"] for h in live.heads),
                      bytes=len(saved[0].encode()))
        if arm == "active":
            record["revision"] = revoke(ancestor, identity, seed, groups, start, i, folder)
            require(record["revision"] != saved[1], "unchanged revision")
            record["withdrawal"] = True
        checkpoints.append(saved)
        phases.append(record)
        resources.append(dict(learn_s=round(training, 6), restore_s=round(restart, 6),
                              peak_kib=memory_kib()))
    return phases, checkpoints, identity, resources


def one(seed, cache=None, folder=None):
    base, ancestor = parent(seed-60, cache)
    before = preserve(base, seed-60)
    original = ancestor.save()
    plans, bag = materials(seed)
    arms, states, timing = {}, {}, {}
    for arm in ARMS:
        plan = plans.get(arm, plans["linked"])
        groups = [plan[i:i+25] for i in range(0, 100, 25)]
        phases, saved, identity, stats = study(seed, arm, base, ancestor, groups, before,
                                              arms.get("active", {}).get("phases"), folder)
        arms[arm] = dict(phases=phases, stream=identity)
        states[arm] = (saved, identity)
        timing[arm] = stats
    # Open the panel only after teaching, revisions and all interventions are frozen.
    data = panel(seed, plans["linked"])
    for arm, (saved, identity) in states.items():
        previous = None
        for record, snapshot in zip(arms[arm]["phases"], saved, strict=True):
            frozen = Pupil.restore(ancestor, identity, arm, *snapshot)
            record["exam"], previous = assess(frozen, data, previous)
            require(frozen.save() == snapshot, "exam changed learner")
    require(original == ancestor.save() and before == preserve(base, seed-60), "parent changed")
    row = dict(seed=seed, base=digest(base), parent=ancestor.receipt, bag=bag,
               exam=digest(data), arms=arms)
    return row, timing


def report(rows):
    require([r["seed"] for r in rows] == list(SEEDS), "incomplete trial")
    comparisons = {}
    for pair in PAIRS:
        a, b = pair.split("-")
        def score(row, arm):
            return row["arms"][arm]["phases"][-1]["exam"][4]["joint"]
        values = [score(row, a)-score(row, b) for row in rows]
        delta, wins = sum(values), sum(v > 0 for v in values)
        comparisons[pair] = dict(delta=delta, wins=wins, passed=delta > 0 and wins >= 9)
    return dict(protocol=VERSION, rows=rows, comparisons=comparisons,
                grade_one=False, autonomous_release=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--parents", type=Path)
    parser.add_argument("--archive", type=Path)
    parser.add_argument("--timing", type=Path)
    args = parser.parse_args()
    if args.archive:
        args.archive.mkdir(parents=True, exist_ok=False)
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        results = list(pool.map(partial(one, cache=args.parents, folder=args.archive), SEEDS))
    if args.timing:
        args.timing.write_text(encode([dict(seed=r["seed"], timing=t) for r, t in results])+"\n",
                               encoding="utf-8")
    print(encode(report([r for r, _ in results])))
