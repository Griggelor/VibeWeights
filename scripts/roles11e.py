"""PT11E. Anonymous switch-role calibration, then a separate held-out exam."""
from collections import Counter
from dataclasses import replace

import stories11d as stories
from stories11c import reference
from trial_preschool11 import WORLDS
from trial_rates07 import rng
from vibeweights.ambiguity11c import meanings, resolve
from vibeweights.role11e import (CODES, HEADS, ROUTES, Record, combine, histories,
                                infer, read, select)
from vibeweights.school10 import digest, require

ARMS = ("active", "random", "known", "swapped", "unknown", "withdrawn", "conflict")


def calibrate(world, pools, predict):
    """Teacher knows the assignment. Selection and fitting never see its key."""
    routes = {route:dict(known=(route,), swapped=(route[::-1],), unknown=ROUTES)
              for route in ROUTES}
    trace = {}
    for mode in ("active", "random"):
        picks = []
        for pool in pools:
            scores = [tuple(predict(o, x) for o in HEADS) for x in pool]
            indices = select(scores, mode)
            picks.append([(pool[i], scores[i]) for i in indices])
        trace[mode] = digest([[x for x,_ in group] for group in picks])
        for route in ROUTES:
            records = [Record(code, x, pair, stories.truth(owner, x[:3], world))
                       for code, owner, group in zip(CODES, route, picks, strict=True)
                       for x, pair in group]
            routes[route][mode] = infer(records)
            for code in CODES:
                require(infer([r for r in records if r.code != code]) == ROUTES,
                        "one-sided withdrawal left assignment active")
            if mode == "active":
                routes[route]["withdrawn"] = infer([])
                fault = replace(records[0], confirmed=not records[0].confirmed)
                routes[route]["conflict"] = infer(records + [fault])
                require(routes[route]["withdrawn"] == routes[route]["conflict"] == ROUTES,
                        "unsafe routing")
    return routes, trace


def mark(row, got, want):
    answers = (got.quantity, got.more)
    row.update(dict(total=1, identity=1, complete=answers == want,
                    any_wrong=any(a is not None and a != b for a,b in zip(answers,want)),
                    any_abstain=None in answers))
    for key, a, b in zip(("quantity", "more"), answers, want):
        for name, value in (("correct", a == b), ("wrong", a is not None and a != b),
                            ("abstain", a is None)):
            row[name] += value
            row[key+"_"+name] += value


def exam(seed, world, predict, books, blocked):
    """Reuse fixed pools and physical stories across both arbitrary codebooks."""
    require(world in ("near","far") and len(books) == len(WORLDS), "invalid context")
    r = rng("pt11e-anonymous", seed)
    pools = [[tuple(r.uniform(-1,1) for _ in range(3))+(1.,) for _ in range(32)]
             for _ in CODES]
    cases = stories.panel(f"pt11e-hidden-{seed}")
    signals = [x for group in pools for x in group]
    signals.extend(s+(1.,) for c in cases for s in c.signals)
    require(len(signals) == len(set(signals)) == 256 and not blocked.intersection(signals),
            "overlap in anonymous calibration or assessment")
    rules = [meanings(book, f"room-{i}") for i, book in enumerate(books)]
    require(all(len(group) == 1 for group in rules), "missing word evidence")
    routes, trace = calibrate(world, pools, predict)
    routing = {arm:Counter(correct=0, wrong=0, open=0) for arm in ARMS}
    totals = {arm:Counter() for arm in ARMS}
    for key, methods in routes.items():
        for arm, allowed in methods.items():
            routing[arm]["open" if len(allowed)==2 else "correct" if key in allowed else "wrong"] += 1
    for case in cases:
        scores = [tuple(predict(o, x+(1.,)) for o in HEADS) for x in case.signals]
        exact = tuple(stories.truth(o, x, world) for o,x in zip(case.owners, case.signals, strict=True))
        for key, methods in routes.items():
            text = case.text
            for code, owner in zip(CODES, key, strict=True):
                text = text.replace(f"Schalter {owner.upper()} ", f"Schalter {code} ")
            parsed, codes = read(text)
            require(parsed.signals == case.signals and parsed.target == case.identity and
                    tuple(key[CODES.index(code)] for code in codes) == case.owners, "reader fault")
            gates = histories(codes, scores)
            for i, roles in enumerate(WORLDS):
                want = reference(case, roles, exact)
                outcomes = {p:resolve(parsed, bits, rules[i]) for p,bits in gates.items()}
                # Independently reconstruct the two possible physical histories.
                targets = {}
                for p in ROUTES:
                    bits = tuple(pair[int((owner=="b") != (p!=key))] >= .5
                                 for owner,pair in zip(case.owners, scores, strict=True))
                    require(bits == gates[p], "routing mismatch")
                    targets[p] = reference(case, roles, bits)
                for arm, allowed in methods.items():
                    got = combine(outcomes, allowed)
                    left, right = targets[allowed[0]], targets[allowed[-1]]
                    expected = tuple(a if a==b else None for a,b in zip(left,right))
                    require((got.quantity, got.more) == expected, "not a consistent history")
                    mark(totals[arm], got, want)
    require(totals["unknown"] == totals["withdrawn"] == totals["conflict"], "stale responses")
    blocked.update(signals)
    costs = dict(forwards_per_strategy=128, answers_per_permutation=16, story_forwards=384)
    return dict(totals=totals, routing=routing, costs=costs, trace=trace)
