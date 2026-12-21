"""Reconstruct the PT10I pupil, add one head and journal the PT11A branches."""
from dataclasses import asdict
from pathlib import Path

from trial_rates07 import examples, pretrain, rng, WIDTH
from trial_remedy10 import train
from trial_school10 import learn, probability, teach, verify
from vibeweights.school10 import Lesson, Proposal, School, digest, require

SUBJECTS = ("old_a", "old_b", "switch")
VERSION = "pt11a-v1"
ROUNDS = 96


def pupil(root, seed):
    model, _, _ = teach(root/f"base-{seed}.db", pretrain(seed), seed, "direct11")
    remedied, _, _ = train(root, seed, model, "remedy", "base")
    previous, _, _ = train(root, seed, remedied[24], "spaced", "remedy")
    model = previous[96]
    model["heads"]["switch"] = [0.] * (WIDTH + 1)
    return model


def sample(seed, split, size):
    r = rng(VERSION, seed, split)
    rows = []
    while len(rows) < size:
        x = tuple(r.uniform(-1, 1) for _ in range(3))
        if 5*x[0] - 7*x[1] + 3*x[2] > 0:
            rows.extend([(x + (1.,), 1), (tuple(-v for v in x) + (1.,), 0)])
    r.shuffle(rows)
    return tuple(rows)


def check(subject, x):
    if subject != "switch":
        return verify(subject, x)
    a, b, c, bias = x
    require(bias == 1 and max(abs(a), abs(b), abs(c)) <= 1, "invalid observation")
    return int(5*a + 3*c > 7*b)


def material(seed, phase, n, parent, source):
    def block(subject, split):
        key = f"{VERSION}-{phase}-{n}-{split}-{subject}"
        rows = (sample(seed, key, 8) if subject == "switch" else
                tuple((tuple(x), y) for x, y in examples(subject, key, 8, seed)))
        return Lesson(subject, split, key, rows)
    return Proposal(parent, source, n,
                    *(tuple(block(s, split) for s in SUBJECTS) for split in ("teach", "probe")))


def course(root, seed, initial, strategy):
    phase = "first" if strategy == "cycle" else "later"
    source = digest([VERSION, seed, phase])
    settings = dict(course=source, subjects=SUBJECTS, initial=initial, strategy=strategy,
                    seed=seed, budget=ROUNDS*16, limit=ROUNDS)
    path = root/f"{VERSION}-{seed}-{strategy}.db"
    states, samples, inventory = {}, [], set()
    for end in (24, ROUNDS):
        with School(path, **settings) as school:
            n, stamp, _, _ = school.snapshot()
            while n < end:
                proposal = material(seed, phase, n, stamp, source)
                stamp = school.confirm(proposal, current_source=lambda: source,
                                       authorized=digest(asdict(proposal)), verify=check,
                                       step=learn, probability=probability)
                n += 1
            require(n == end, "use an empty PT11 journal directory")
            saved = school.snapshot()
        with School(path, **settings) as restored:
            require(restored.snapshot() == saved and saved[3] == end*16, "restart or budget")
            states[end] = restored.snapshot()[2]
            for s in ("omitted", "new"):
                require(states[end]["heads"][s] == initial["heads"][s], "inactive head changed")
            history = restored.history()
    for n, event in enumerate(history):
        proposal = material(seed, phase, n, "", source)
        for block in (proposal.menu[2], proposal.probes[2]):
            for x, _ in block.rows:
                require(x not in inventory, "duplicate signal")
                inventory.add(x)
        if event["selected"] == "switch":
            samples.extend(proposal.menu[2].rows)
    require(len(samples) == {"cycle":256, "old_only":0, "spaced":192}[strategy], "wrong dose")
    return states, samples, inventory


def freeze(root: Path, seed):
    start = pupil(root, seed)
    first, taught, inventory = course(root, seed, start, "cycle")
    states = dict(before=start, taught=first[96])
    seen = {"taught": taught}
    follow = None
    for strategy in ("old_only", "spaced"):
        later, rows, signals = course(root, seed, first[96], strategy)
        require(not inventory.intersection(signals), "signal reused across phases")
        require(follow is None or follow == signals, "different menus")
        follow = signals
        for end, model in later.items():
            states[strategy+str(end)] = model
        seen[strategy+"96"] = taught + rows
    # Both follow-up arms have the same menu.
    return states, seen, inventory | follow
