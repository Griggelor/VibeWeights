"""Frozen PT06T evidence, isolated head copies and a live PT08 handoff."""
from dataclasses import replace
import json
from pathlib import Path
import tempfile

import torch

from trial_novel06t import novel_tasks
from trial_transfer06t import (Classroom, LIVE, clone, grounding, laboratory, pair, parse,
                               require, setup, snapshot, start)
from vibeweights.knowledge import KnowledgeLedger
from vibeweights.network06n import episode
from vibeweights.relearn06r import _assess
from vibeweights.revision08 import RevisionBook, Witness
from vibeweights.scope06s import assess


def schedule(order, begin, end):
    rows = [(i, n) for i in range(3) for n in range(begin, end)]
    if order == "cycle":
        return sorted(rows, key=lambda x: (x[1], x[0]))
    if order != "block":
        raise ValueError("order")
    return rows


def handoff(pop, sensor, tasks):
    e = Classroom(pop, sensor, LIVE, grounding(tasks))
    book = RevisionBook(KnowledgeLedger.on_connection(pop.db), "classroom", e)
    row = tasks[0]["local"][0]
    fact = replace(parse(row["fact"]), value="Anker")
    w = Witness("inventory", "independent", fact, 1)
    old = e.version()
    number = e.local(row["text"], fact.value, old)
    try:
        book.from_class(number, old, w, tick=1, until=5)
    except ValueError as exc:
        require("stale classroom" in str(exc), "wrong refusal")
    else:
        raise AssertionError("stale evidence")
    rid = book.from_class(number, e.version(), w, tick=1, until=5)
    key = (fact.world, (fact.kind,), fact.key)
    view = book.project(1)
    require(view.answer(*key) == fact.value, "missing local fact")
    e.withdraw(number, e.version())
    try:
        view.answer(*key)
    except ValueError as exc:
        require("stale projection" in str(exc), "wrong projection rejection")
    else:
        raise AssertionError("stale weight")
    require(book.project(2).answer(*key) is None and
            book.ledger.read(rid, book.access).status == "OBSERVED", "revived fact")
    return dict(imported=True, stale_rejected=True, retracted=True)


def calibrate(pop, sensor, tasks):
    routes, calls = [], 0
    for i, f in enumerate(tasks[:3]):
        visits = []
        for j, row in enumerate(f["check"] + f["change"]):
            line, target = pair(row, True)
            records, status, route = _assess(pop, sensor, LIVE, f"fit-{i}-{j}",
                                             line, assess(target), 0)
            require(status == "pending" and route, "ambiguous evidence")
            calls += sum(r["core_calls"] for r in records)
            visits.append(route)
        require(all(r == visits[0] for r in visits), "inconsistent evidence")
        routes.append(visits[0])
    return routes, calls


def run_arm(path, profiles, sensor, tasks, routes, initial, rate, order):
    checkpoints, previous, steps = [], 0, 0
    positions = [sensor.impulse(f["change"][0]["text"]).index(1.) for f in tasks]
    allowed = {f"{owner}>{peer}@{positions[i]}" for i, (owner, a, b) in enumerate(routes)
               for peer in (a, b)}
    for end in (1, 2, 4, 8):
        with laboratory(path, profiles, sensor) as pop:
            with pop.db:
                for i, n in schedule(order, previous, end):
                    owner, old, new = routes[i]
                    if n % 2:
                        old, new = new, old
                    for row in tasks[i]["change"]:
                        x = torch.tensor(sensor.impulse(row["text"]), dtype=torch.float32)
                        for peer, reward in ((old, -1.), (new, 1.)):
                            pop._update(LIVE, f"replay-{steps}", owner, peer, x, reward, rate)
                        steps += 1
            learned = snapshot(pop)
        with laboratory(path, profiles, sensor) as pop:
            require(snapshot(pop) == learned, "restart")
            require(all(learned[k] == initial[k] for k in ("activation", "reception")),
                    "unrelated head update")
            require(all(v == initial["invitation"][k] for k, v in learned["invitation"].items()
                        if k not in allowed), "unrelated invitation")
            hits, calls = {}, 0
            for i, f in enumerate(tasks):
                hits[f["kind"]] = 0
                for j, row in enumerate(f["held"]):
                    line, target = pair(row, i < 3 and end % 2 == 1)
                    result = episode(pop, sensor, LIVE, f"test-{end}-{i}-{j}", line, assess(target))
                    hits[f["kind"]] += int(result["verified"])
                    calls += result["core_calls"]
            require(snapshot(pop) == learned and hits[tasks[-1]["kind"]] == 4, "control loss")
            if rate == .2:
                require(sum(hits.values()) == 16, "reference failure")
            checkpoints.append(dict(round=end, steps=steps, correct=hits, calls=calls))
        previous = end
    return checkpoints


def run():
    tasks = novel_tasks()
    profiles, sensor = setup(tasks, False)
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        copies = {}
        with laboratory(root/"start.db", profiles, sensor) as pop:
            start(pop, sensor, tasks, 0)
            initial = snapshot(pop)
            routes, calls = calibrate(pop, sensor, tasks)
            require(initial == snapshot(pop), "selection changed heads")
            for rate in (.2, .02):
                for order in ("block", "cycle"):
                    copies[rate, order] = root/f"{rate}-{order}.db"
                    clone(pop.db, copies[rate, order])
            transfer = handoff(pop, sensor, tasks)
        results = {f"{rate}-{order}": run_arm(path, profiles, sensor, tasks, routes,
                                                initial, rate, order)
                   for (rate, order), path in copies.items()}
    return dict(arms=results, omitted=tasks[-1]["kind"], selection_calls=calls,
                handoff=transfer, distinct_training_cases=6, repeat_observations_per_arm=48)


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True))
