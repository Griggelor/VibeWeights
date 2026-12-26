"""Paired BN controls and cross-fitted deployment, one training per line."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

import numpy as np

import population11bn as bn
from vibeweights.expert11bn import Specialist
from vibeweights.hearing11bo import extract, reserve_threshold, shifted
from vibeweights.population11bn import Population, adapt
from vibeweights.sensor11bm import unpack

ARMS = ("group", "fixed", "calibrated")
OFFSETS = (300, 400)


def samples(x, voices, start, stop):
    block = x[list(voices), :, start:stop]
    labels = np.broadcast_to(np.arange(10)[None, :, None], block.shape[:3])
    return block.reshape(-1, 480), labels.ravel()


def fit(x, bank, eyes, old, newcomers, seed, rng):
    reserve = rng.permutation(samples(x, old, 30, 40)[0])[:250]
    audio, labels = samples(x, old, 0, 30)
    donor = bn.Learner(480, 10, seed, 80)
    for _ in range(20):
        order = rng.permutation(len(labels))
        for start in range(0, len(labels), 64):
            idx = order[start:start+64]
            donor.learn(audio[idx], labels[idx])
    if donor.t != 300:
        raise RuntimeError("unexpected training budget")
    base = unpack(bn.assimilate(donor.w))
    del donor, audio, labels
    groups = {name: Population(base) for name in ARMS}
    history, experts = [], {}
    sequential = last = base
    for i, voice in enumerate(newcomers):
        audio, labels, images = bn.observations(samples(x, [voice], 0, 30), bank, seed*10+i)
        calls = []

        def ask(j):
            if j in calls or j not in range(len(labels)) or len(calls) >= 12:
                raise RuntimeError("invalid teacher request")
            calls.append(j)
            return int(labels[j])

        head, asked, votes = groups["group"].propose(
            eyes, audio, images, reserve, ask, admission="group")
        if tuple(calls) != asked:
            raise AssertionError("question ledger")
        if votes is not None:
            sequential, _ = adapt(sequential, audio, votes, reserve)
        entry = dict(voice=voice, asked=len(calls), vetoed=votes is None, joined=head is not None)
        if head is not None:
            experts[voice] = last = head.expert
            entry["threshold"] = reserve_threshold(audio[:200], reserve)
            for name, expert in zip(ARMS, (head, shifted(head, 0.5),
                                          shifted(head, entry["threshold"])), strict=True):
                groups[name].add(expert)
        history.append((entry, {name: p.encode() for name, p in groups.items()}))
    return history, experts, dict(base=base, last=last, sequential=sequential)


def counts(prediction, prior, old):
    return {name: dict(correct=int((prediction & mask).sum()),
                       gained=int((prediction & ~prior & mask).sum()),
                       lost=int((~prediction & prior & mask).sum()))
            for name, mask in (("old", old), ("new", ~old))}


def evaluate(name, history, test, speaker, gold, is_old, controls, old, seed):
    snapshots = [snap[name] for _, snap in history]
    blob = snapshots[-1]
    population = Population.decode(blob)
    scores, choice = population.predict(test)
    if not np.array_equal(bn.restart(blob, test), scores):
        raise AssertionError("isolated restart drift")
    final = scores.argmax(1) == gold
    prior = controls["base"] == gold
    owners = np.array(choice, dtype=object)
    wrong = 0
    steps = []
    previous = Population(population.base)
    for (entry, _), snapshot in zip(history, snapshots, strict=True):
        current = Population.decode(snapshot)
        added = set(current.keys) - set(previous.keys)
        if len(added) != int(entry["joined"]):
            raise AssertionError("incorrect admission")
        key = next(iter(added), None)
        own = speaker == entry["voice"]
        wrong += int((owners[own] != key).sum())
        after = current.predict(test)[0].argmax(1) == gold
        steps.append(dict(voice=entry["voice"], asked=entry["asked"], joined=entry["joined"],
                          vetoed=entry["vetoed"], bytes=len(snapshot),
                          own_after=int(after[own].sum()), own_before=int(prior[own].sum()),
                          own_final=int(final[own].sum()), lost_later=int((own & after & ~final).sum())))
        if key is not None:
            population.forget(key)
            current.forget(key)
        if current.encode() != previous.encode():
            raise AssertionError("retraction drift")
        previous = Population.decode(snapshot)
    if population.encode() != Population(previous.base).encode():
        raise AssertionError("root bytes changed")
    if not np.array_equal(population.predict(test)[0].argmax(1), controls["base"]):
        raise AssertionError("base not recovered")
    # Recover every detached expert from the final file, including its
    # shifted gate. Reinsert into the recovered root in reverse key order.
    for key in reversed(previous.keys):
        expert = Specialist.decode(extract(previous, key))
        if population.add(expert) != key:
            raise AssertionError("specialist identity drift")
    if population.encode() != blob:
        raise AssertionError("reinsertion drift")
    results = {k: counts(v == gold, prior, is_old) for k, v in controls.items()}
    results["population"] = counts(final, prior, is_old)
    return dict(seed=seed, old=old, history=steps, results=results, wrong_new=wrong,
                wrong_old=sum(c is not None for c in owners[is_old]), heads=len(previous.keys),
                used=len(set(choice)-{None}), bytes=len(blob), sha256=sha256(blob).hexdigest())


def line(x, bank, eyes, old, seed):
    rng = np.random.default_rng(seed)
    newcomers = rng.permutation(sorted(set(range(6))-set(old))).tolist()
    history, experts, models = fit(x, bank, eyes, old, newcomers, seed, rng)
    # Only now construct the mixed held-out test.
    a, b = samples(x, old, 40, 50), samples(x, newcomers, 30, 50)
    order = rng.permutation(900)
    test = np.vstack((a[0], b[0]))[order]
    gold = np.r_[a[1], b[1]][order]
    speaker = np.repeat(old+tuple(newcomers), [100]*3+[200]*3)[order]
    controls = {k: m.scores(test).argmax(1) for k, m in models.items()}
    oracle = controls["base"].copy()
    for voice, expert in experts.items():
        own = speaker == voice
        oracle[own] = expert.scores(test).argmax(1)[own]
    controls["oracle"] = oracle
    rows = {name: evaluate(name, history, test, speaker, gold, order < 300, controls, old, seed)
            for name in ARMS}
    for step, (entry, _) in zip(rows["calibrated"]["history"], history, strict=True):
        step["threshold"] = entry.get("threshold")
    return rows


def trial(params):
    data, model, offset = params
    x, bank = bn.material(data)
    eyes = bn.Pocket.load(model)._sensors["digits"]
    rows = {name: [] for name in ARMS}
    for i, old in enumerate(combinations(range(6), 3)):
        seed = 27180 + offset + i
        result = line(x, bank, eyes, old, seed)
        if i == 0:
            for name, threshold in (("group", 0.), ("fixed", .5)):
                if result[name] != bn.run(x, bank, eyes, old, seed, "group", threshold):
                    raise AssertionError(f"BN control drift: {name}")
        for name in ARMS:
            rows[name].append(result[name])
    reports = {}
    for name in ARMS:
        summary = bn.aggregate(rows[name])
        lost = summary["totals"]["population"]["old"]["lost"]
        reports[name] = dict(**summary, passed_strict=summary["passed"] and lost == 0,
                             rows=rows[name])
    return reports


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, default=Path("data"))
    parser.add_argument("--model", type=Path, default=Path("tmp/bm/pocket/model.vwp"))
    parser.add_argument("--out", type=Path, default=Path("tmp/bo/hearing/hearing.json"))
    args = parser.parse_args()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(max_workers=2) as pool:
        results = dict(zip(OFFSETS, pool.map(trial, [(args.data, args.model, o) for o in OFFSETS]),
                           strict=True))
    with args.out.open("x") as out:
        json.dump(results, out, separators=(",", ":"), allow_nan=False)
        out.write("\n")
    for offset, arms in results.items():
        for name, report in arms.items():
            print(offset, name, report["passed_strict"], report["totals"]["population"])
