"""Independent specialist admission with a shared frozen BN founder."""
import argparse
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

import numpy as np

from hearing11bo import bn, reserve_threshold, samples, shifted
from vibeweights.capsule11bo import export_head, import_head
from vibeweights.population11bn import Population

PARTS = ("old", "prior", "third")


def founder(training, seed, rng):
    audio, labels = training
    donor = bn.Learner(480, 10, seed, 80)
    for _ in range(20):
        order = rng.permutation(len(labels))
        for start in range(0, len(labels), 64):
            idx = order[start:start+64]
            donor.learn(audio[idx], labels[idx])
    if donor.t != 300:
        raise AssertionError("unexpected founder budget")
    return Population(bn.unpack(bn.assimilate(donor.w))).encode()


def learn(root, eyes, reserve, lessons):
    """The learner receives no exam or material from the other branch."""
    group = Population.decode(root)
    if group.keys:
        raise ValueError("founder must not contain specialists")
    deployed = Population.decode(root)
    steps = []
    for audio, labels, images in lessons:
        calls = []

        def ask(j):
            if j in calls or j not in range(len(labels)) or len(calls) >= 12:
                raise RuntimeError("invalid request")
            calls.append(j)
            return int(labels[j])

        head, asked, _ = group.propose(eyes, audio, images, reserve, ask, admission="group")
        if tuple(calls) != asked:
            raise AssertionError("question ledger")
        if head is not None:
            group.add(head)
            deployed.add(shifted(head, reserve_threshold(audio[:200], reserve)))
        steps.append((asked, head is not None, deployed.encode()))
    return steps


def train_line(x, bank, eyes, old, seed, *, with_reserve=False):
    rng = np.random.default_rng(seed)
    newcomers = rng.permutation(sorted(set(range(6))-set(old))).tolist()
    reserve = rng.permutation(samples(x, old, 30, 40)[0])[:250]
    reserve.flags.writeable = False
    root = founder(samples(x, old, 0, 30), seed, rng)
    lessons = [bn.observations(samples(x, [v], 0, 30), bank, seed*10+i)
               for i, v in enumerate(newcomers)]
    for lesson in lessons:
        for array in lesson:
            array.flags.writeable = False
    first = learn(root, eyes, reserve, lessons[:2])
    sender = learn(root, eyes, reserve, lessons[2:])
    joint = learn(root, eyes, reserve, lessons)
    if first != joint[:2] or sender[0][0] != joint[2][0]:
        raise AssertionError("unpaired lessons or questions")
    receiver = Population.decode(first[-1][2])
    source = Population.decode(sender[0][2])
    control = Population.decode(joint[-1][2])
    imported = None
    joined = Population.decode(receiver.encode())
    if source.keys:
        key, = source.keys
        joined, imported = import_head(receiver, export_head(source, key))
        if imported != key:
            raise AssertionError("identity drift")
    undone = Population.decode(joined.encode())
    if imported is not None:
        undone.forget(imported)
    if undone.encode() != first[-1][2] or receiver.encode() != first[-1][2]:
        raise AssertionError("undo drift")
    row = dict(seed=seed, old=old, voices=newcomers,
               questions=[len(step[0]) for step in first+sender],
               admitted=[step[1] for step in first+sender], joint_third=joint[2][1],
               identical=joined.encode() == control.encode(),
               sha256=sha256(joined.encode()).hexdigest())
    result = row, receiver, joined, control, imported, rng
    if with_reserve:
        return (*result, np.vstack((reserve, lessons[0][0][200:], lessons[1][0][200:])))
    return result


def measure(before, after, order):
    masks = (order < 300, (order >= 300) & (order < 700), order >= 700)
    return {part: dict(correct=int((after & mask).sum()),
                       gained=int((after & ~before & mask).sum()),
                       lost=int((before & ~after & mask).sum()))
            for part, mask in zip(PARTS, masks, strict=True)}


def line(x, bank, eyes, old, seed):
    row, receiver, joined, control, key, rng = train_line(x, bank, eyes, old, seed)
    a, b = samples(x, old, 40, 50), samples(x, row["voices"], 30, 50)
    order = rng.permutation(900)
    test = np.vstack((a[0], b[0]))[order]
    gold = np.r_[a[1], b[1]][order]
    scores, choice = joined.predict(test)
    if not np.array_equal(bn.restart(joined.encode(), test), scores):
        raise AssertionError("restart drift")
    before = receiver.predict(test)[0].argmax(1) == gold
    after = scores.argmax(1) == gold
    joint = control.predict(test)[0].argmax(1) == gold
    # Keep both early voices separate. An encountered voice need not have
    # earned a specialist, so the former two voices are not all acquisitions.
    row["prior_by_voice"] = [
        dict(gained=int((mask & ~before & after).sum()), lost=int((mask & before & ~after).sum()))
        for mask in ((order >= 300) & (order < 500), (order >= 500) & (order < 700))]
    row.update(receiver=measure(before, before, order), transfer=measure(before, after, order),
               joint=measure(before, joint, order),
               activated=sum(key is not None and owner == key for owner in choice))
    return row


def summarize(rows):
    if {tuple(r["old"]) for r in rows} != set(combinations(range(6), 3)) or len(rows) != 20:
        raise ValueError("incomplete partitions")
    totals = {arm: {part: {field: sum(r[arm][part][field] for r in rows)
                           for field in ("correct", "gained", "lost")} for part in PARTS}
              for arm in ("receiver", "transfer", "joint")}
    t = totals["transfer"]
    passed = t["third"]["gained"] > t["third"]["lost"] and not (t["old"]["lost"] or t["prior"]["lost"])
    return dict(passed=passed, totals=totals, identical=sum(r["identical"] for r in rows),
                sent=sum(r["admitted"][2] for r in rows),
                questions=[sum(r["questions"][i] for r in rows) for i in range(3)],
                rows=rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, default=Path("data"))
    parser.add_argument("--model", type=Path, default=Path("tmp/bm/pocket/model.vwp"))
    parser.add_argument("--out", type=Path, default=Path("tmp/bo/siblings/siblings.json"))
    args = parser.parse_args()
    x, bank = bn.material(args.data)
    eyes = bn.Pocket.load(args.model)._sensors["digits"]
    rows = [line(x, bank, eyes, old, 27780+i) for i, old in enumerate(combinations(range(6), 3))]
    report = summarize(rows)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("x") as out:
        json.dump(report, out, separators=(",", ":"), allow_nan=False)
        out.write("\n")
    print({k: v for k, v in report.items() if k != "rows"})
