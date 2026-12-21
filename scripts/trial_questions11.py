"""PT11B. Can choosing the next eight observations repair the switch?"""
from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import tempfile

from preschool_course11 import freeze
from trial_gate10 import run as readiness
from trial_preschool11 import ROOT, SEEDS, WORLDS, lesson, mark, panel
from trial_rates07 import examples, rng
from trial_school10 import learn, probability
from vibeweights.preschool11 import Answer, answer
from vibeweights.readiness10 import TOKENS
from vibeweights.school10 import digest, encode, require

VERSION = "pt11b-v1"
ARMS = ("unchanged", "random", "uncertain")
PAIRS = 128
COST = dict(forwards=768, updates=192)


def choose(model, pool, arm):
    """The selector sees unlabeled inputs only. Both arms pay for all scores."""
    require(arm in ARMS[1:] and len(pool) == len(set(pool)) == 32, "invalid pool")
    margins = [abs(probability(model, "switch", x)-.5) for x in pool]
    indices = range(32)
    if arm == "uncertain":
        indices = sorted(indices, key=margins.__getitem__)
    return sorted(indices[:8])


def tutor(start, seed, inventory):
    before = digest(start)
    models = {k:deepcopy(start) for k in ARMS}
    costs = {k:Counter() for k in ARMS[1:]}
    r = rng(VERSION, "teach", seed)
    receipts = []
    for _ in range(24):
        pool = [tuple(r.uniform(-1, 1) for _ in range(3))+(1.,) for _ in range(32)]
        require(not inventory.intersection(pool), "repeated pool")
        inventory.update(pool)
        selection = {k:choose(models[k], pool, k) for k in costs}
        receipts.append(selection)
        for k, indices in selection.items():
            costs[k]["forwards"] += len(pool)
            for i in indices:
                x = pool[i]
                a, b, c, _ = x
                label = int(5*a - 7*b + 3*c > 0)
                learn(models[k], "switch", (x, label))
                costs[k]["updates"] += 1
    require(all(cost == COST for cost in costs.values()), "unequal budget")
    require(before == digest(start) == digest(models["unchanged"]), "origin changed")
    for model in models.values():
        for name, head in start["heads"].items():
            require(name == "switch" or head == model["heads"][name], "unrelated head changed")
    return models, digest(receipts)


def exam(seed):
    """Alternate the question between the occluded object and a distractor."""
    r = rng(VERSION, "new-exam", seed)
    for pair in range(PAIRS):
        names = ["Pia", "Otto", "Ben"]
        r.shuffle(names)
        a,b,c = names
        p,q,t = [r.randint(3, 7) for _ in names]
        # a -> Zora -> b, b -> Zora. The question changes the physical target.
        asked = b if pair % 2 == 0 else "Zora"
        x = tuple(r.uniform(-1,1) for _ in range(3))
        j = r.randrange(3)
        for sign in (-1, 1):
            signal = tuple(sign*v for v in x)
            text = (f"Anfang: {b} {q}, {c} {t}, {a} {p}. {a} liegt unter dem Tuch. "
                    f"{a} heißt jetzt Zora. Zora und {b} tauschen Schilder. "
                    f"Schalter {','.join(map(str,signal))}: {asked} {TOKENS[j]} {c}. "
                    f"Wie hieß {asked} zuerst? Wie viele Kugeln enthält {asked}? "
                    f"Enthält {asked} mehr Kugeln als {c}?")
            yield signal, text, (a, p) if asked == b else (b, q), j, t


def expected(signal, target, verb, peer, roles):
    a,b,c = signal
    opened = 7*b < 5*a + 3*c
    name, count = target
    if opened:
        role = roles[verb]
        count += 1 if role == "plus" else -1
        peer += int(role == "transfer")
    return Answer(name, opened, count, count > peer)


def prepare(root, seed):
    models, _, inventory = freeze(root, seed)
    for fresh in (False, True):
        inventory.update(signal+(1.,) for _,signal,_ in panel(seed, fresh))
    arms, receipt = tutor(models["spaced96"], seed, inventory)
    return arms, receipt, inventory


def assess(seed, frozen, books):
    models, receipt, signals = frozen
    inventory = signals.copy()
    stamp = digest(models)
    stats = {k:Counter() for k in ARMS}
    old = examples("omitted", VERSION+"-omitted", 256, seed)
    for k, model in models.items():
        stats[k]["omitted"] = sum((probability(model,"omitted",x)>=.5) == bool(y) for x,y in old)
    for signal, text, target, verb, peer in exam(seed):
        x = signal+(1.,)
        require(x not in inventory, "signal reused")
        inventory.add(x)
        for i, roles in enumerate(WORLDS):
            want = expected(signal, target, verb, peer, roles)
            for k, model in models.items():
                def switch(features):
                    require(features == signal, "misread switch")
                    return probability(model, "switch", features+(1.,)) >= .5
                got = answer(books[i], f"room-{i}", text, switch)
                mark(stats[k], got, want)
    require(stamp == digest(models), "evaluation changed checkpoint")
    for row in stats.values():
        require(row["total"] == row["identity"] == 2*PAIRS*len(books) and
                row["complete"] == row["switch"], "unexpected coverage or language fault")
    return stats, receipt


def decision(paired, totals):
    require(set(paired) == set(totals) == set(ARMS), "missing control")
    size = 2*PAIRS*len(WORLDS)
    for k in ARMS:
        require(totals[k]["total"] == size*len(SEEDS) and
                all(type(h) is int and 0 <= h <= size for h in paired[k]) and
                totals[k]["complete"] == sum(paired[k]) and
                0 <= totals[k]["omitted"] <= 256*len(SEEDS), "incomplete assessment")
    comparisons = {}
    for k in ARMS[:2]:
        diffs = [a-b for a,b in zip(paired["uncertain"], paired[k], strict=True)]
        require(len(diffs) == len(SEEDS), "incomplete starts")
        wins = sum(d>0 for d in diffs)
        comparisons[k] = dict(delta=sum(diffs), wins=wins, ties=diffs.count(0),
                              passes=sum(diffs)>0 and wins>=9)
    loss = totals["unchanged"]["omitted"]-totals["uncertain"]["omitted"]
    retained = 100*loss <= 2*256*len(SEEDS)
    return dict(comparisons=comparisons, retained=retained, autonomous_release=False,
                advantage=retained and all(c["passes"] for c in comparisons.values()))


def run(root):
    gate = readiness(ROOT/"docs/evidence/pt10")
    parent = json.loads((ROOT/"docs/evidence/pt11/preschool11.json").read_text(encoding="utf-8"))
    require(parent["pt10"] == digest(gate) and gate["controlled_pilot_eligible"] and
            parent["seeds"] == list(SEEDS), "wrong PT10 origin")
    books = [lesson(i, roles)["taught"] for i,roles in enumerate(WORLDS)]
    frozen = [prepare(root, seed) for seed in SEEDS]
    totals = {k:Counter() for k in ARMS}
    paired, receipts = {k:[] for k in ARMS}, []
    for seed, states in zip(SEEDS, frozen, strict=True):
        stats, receipt = assess(seed, states, books)
        receipts.append(receipt)
        for k, row in stats.items():
            totals[k].update(row)
            paired[k].append(row["complete"])
    return dict(protocol=VERSION, seeds=SEEDS, parent=digest(parent), cost_per_active_arm=COST,
                selections=receipts, totals=totals, hits_by_seed=paired, decision=decision(paired, totals))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        print(encode(run(Path(tmp))))
