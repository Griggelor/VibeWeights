"""Reproducible longitudinal PT11M experiment. Exam code never enters the learner."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
from functools import partial
from pathlib import Path
import tempfile

from preschool_course11 import freeze
from trial_rates07 import SUBJECTS, examples, rng
from trial_school10 import probability
from vibeweights.development11m import ARMS, VERSION, Course
from vibeweights.meaning11m import evidence, question
from vibeweights.school10 import digest, encode, require

SEEDS = range(1601, 1617)
WORDS = ("daxelt", "wirbelt", "flirrt", "kippt", "saust", "flitzt", "quellt", "gleitet",
         "tupft", "schwebt", "wabert", "rollt")
DOMAINS = ("Obst", "Wasser", "Geld", "Lager", "Obst", "Wasser", "Lager", "Geld")


def vocabulary(seed):
    changes = [(-1, 1), (1, -1), (1, 0), (0, -1), (-2, 2), (2, -2),
               (0, 1), (-1, 0), (2, 1), (-1, -2), (-3, 3), (3, -3)]
    rng(VERSION, seed, "lexicon").shuffle(changes)
    return dict(zip(WORDS, changes, strict=True))


def task(random, domain, verbs, source):
    a, b = random.randint(22, 38), random.randint(22, 38)
    steps = [(v, random.randint(1, 3)) for v in verbs]
    x, y = a, b
    for v, n in steps:
        for _ in range(n):
            x += source[v][0]
            y += source[v][1]
    return [question(domain, a, b, steps), [int(x+y == a+b), int(x > y)]], (x, y)


def materials(seed):
    teacher = vocabulary(seed)
    random = rng(VERSION, seed, "school")
    seen = set()
    blocks = []
    for i, domain in enumerate(DOMAINS):
        stop = min(5+i, len(WORDS))
        facts = [evidence(domain, v, 30, 25, random.randint(1, 3), *teacher[v])
                 for v in WORDS[0 if not i else stop-1:stop]]
        groups = [WORDS[:stop:2], WORDS[1:stop:2]]

        def unique(group, length):
            while True:
                result, _ = task(random, domain, random.sample(group, length), teacher)
                if result[0] not in seen:
                    seen.add(result[0])
                    return result

        # A is a single worked example, B is a composition. No cross-group
        # combination occurs in any lesson, including either optional answer.
        offers = {"a": unique(WORDS[:stop], 1), "b": unique(random.choice(groups), 2)}
        rows = [unique(random.choice(groups), 1 if k % 3 == 0 else 2) for k in range(16)]
        blocks.append(dict(source=f"teacher/{seed}/{i}", facts=facts, offers=offers, rows=rows))
    return blocks


def exam(seed):
    r = rng(VERSION, seed, "held-out")
    source = vocabulary(seed)
    seen = set()
    while len(seen) < 128:
        pair = [r.choice(WORDS[::2]), r.choice(WORDS[1::2])]
        r.shuffle(pair)
        item, amounts = task(r, "Energie", pair, source)
        if item[0] not in seen:
            seen.add(item[0])
            yield item, amounts


def assess(pupil, items):
    scores = [0, 0, 0]
    exact = 0
    hits = []
    for (text, labels), amounts in items:
        exact += pupil.words.predict(text) == amounts
        prediction = pupil.forecast(text)
        valid = [prediction is not None and (prediction[i] >= .5) == y
                 for i, y in enumerate(labels)]
        hits.append(int(all(valid)))
        for j, value in enumerate([*valid, hits[-1]]):
            scores[j] += value
    unknown = pupil.words.predict(question("Energie", 4, 5, [("unbelegt", 3)])) is None
    return dict(a=scores[0], b=scores[1], joint=scores[2], exact=exact, unknown=unknown), hits


def preserve(base, seed):
    return [[int(probability(base, s, x) >= .5)
             for x, _ in examples(s, VERSION+"-old", 256, seed)] for s in SUBJECTS]


def study(base, school, mode, blocks, forced=None, resume=False):
    live = Course(base, school, mode)
    states = []
    for i, block in enumerate(blocks):
        live.commit(block, parent=live.receipt, approved=digest(block),
                    forced=forced[i] if forced else None)
        if resume and i == 3:
            live = Course.restore(base, school, mode, live.save(), live.receipt)
        states.append(deepcopy(live.pupil))
    return live, states


def revision(base, course, blocks, n, field):
    revised = course.withdraw(base, blocks[n]["source"], field, 0, parent=course.receipt)
    amended = deepcopy(blocks)
    del amended[n][field][0]
    independent, _ = study(base, course.school, course.pupil.mode, amended)
    require(revised.save() == independent.save() and revised.receipt != course.receipt and
            revised.history[:n] == course.history[:n], "failed to rebuild")
    return revised


def one(seed, folder=None):
    with tempfile.TemporaryDirectory() as root:
        base = freeze(Path(root), seed)[0]["spaced96"]
    stamp, before = digest(base), preserve(base, seed)
    school = f"{VERSION}/{seed}"
    blocks = materials(seed)
    runs, states, choices = {}, {}, None
    for mode in ARMS:
        controls = choices if mode in ("linear", "blind") else None
        runs[mode], states[mode] = study(base, school, mode, blocks, controls, resume=True)
        if mode == "long":
            choices = [item["choice"] for item in runs[mode].history]
        require([item["stream"] for item in runs[mode].history] ==
                [digest(b["rows"]) for b in blocks], "different follow-up lessons")
    long = runs["long"]
    straight, _ = study(base, school, "long", blocks)
    require(long.save() == straight.save(), "restart changed course")
    revisions = [revision(base, long, blocks, 0, "facts"), revision(base, long, blocks, 6, "rows")]
    require(revisions[0].pupil.words.signature(WORDS[0]) is None and
            long.pupil.words.signature(WORDS[0]) is not None, "withdrawn word survived")

    # Open the exam only after all choices, shadow trajectories and repairs are frozen.
    items = list(exam(seed))
    if folder:
        (folder/f"{seed}-exam.json").write_text(encode([base, items]), encoding="utf-8")
    arms = {}
    for mode, course in runs.items():
        record = course.history
        previous = [0]*len(items)
        for block, pupil in zip(record, states[mode], strict=True):
            result, hits = assess(pupil, items)
            block["transfer"] = result["joint"]
            block["lost"] = sum(a > b for a, b in zip(previous, hits, strict=True))
            block["gained"] = sum(a < b for a, b in zip(previous, hits, strict=True))
            previous = hits
        require(result["exact"] == 128 and result["unknown"], "semantic reference failed")
        for s, expected in zip(SUBJECTS, before, strict=True):
            signals = [x for x, _ in examples(s, VERSION+"-old", 256, seed)]
            require(course.pupil.retained(s, signals) == expected, "integrated old answer changed")
        saved = course.save()
        if folder:
            (folder/f"{seed}-{mode}.json").write_text(saved, encoding="utf-8")
        arms[mode] = dict(blocks=record, exam=result, receipt=course.receipt,
                          storage=len(saved.encode()))
    require(stamp == digest(base) and before == preserve(base, seed), "core or old skill changed")
    return dict(seed=seed, base=stamp, old=sum(map(len, before)), restart=True, arms=arms,
                withdrawals=[True, True], revisions=[x.receipt for x in revisions],
                changed=[sum(a["choice"] != b["choice"] for a, b in zip(long.history, x.history))
                         for x in revisions])


def report(rows):
    require([r["seed"] for r in rows] == list(SEEDS), "incomplete trial")
    comparisons = {}
    for name in ARMS[1:]:
        differences = [r["arms"]["long"]["exam"]["joint"]-r["arms"][name]["exam"]["joint"]
                       for r in rows]
        delta = sum(differences)
        wins = sum(d > 0 for d in differences)
        comparisons[name] = dict(delta=delta, wins=wins, passed=delta > 0 and wins >= 9)
    return dict(protocol=VERSION, rows=rows, comparisons=comparisons, autonomous_release=False,
                grade_one=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--journal-dir", type=Path)
    args = parser.parse_args()
    if args.journal_dir:
        args.journal_dir.mkdir(parents=True, exist_ok=True)
        require(not any(args.journal_dir.iterdir()), "use an empty directory")
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        print(encode(report(list(pool.map(partial(one, folder=args.journal_dir), SEEDS)))))
