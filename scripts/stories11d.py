"""Dual-head preschool evaluation with synthetic near/far switch worlds."""
from collections import Counter
from dataclasses import asdict, dataclass

import stories11c as base
from trial_preschool11 import WORLDS
from vibeweights.ambiguity11c import decisions, meanings, resolve
from vibeweights.dual_story11d import parse
from vibeweights.school10 import require

N = base.N
ARMS = base.ARMS
ORDERS = ("aab", "bba", "aba", "bab", "baa", "abb")


@dataclass(frozen=True)
class Case(base.Case):
    owners: tuple


def panel(seed):
    """New random stream, names and balanced complementary switch orders."""
    cases = []
    for i, c in enumerate(base.panel(f"pt11d-dual-{seed}")):
        owners = tuple(ORDERS[i % len(ORDERS)])
        text = c.text
        identity = c.identity
        for old, new in zip(("Balu", "Kira", "Nils", "Elif"), ("Nora", "Tilo", "Kuno", "Mira")):
            text = text.replace(old, new)
            identity = identity.replace(old, new)
        parts = text.split("Schalter ")
        text = parts[0] + "".join(f"Schalter {o.upper()} {part}"
                                  for o, part in zip(owners, parts[1:], strict=True))
        cases.append(Case(text, c.signals, identity, c.initial, c.actions, c.target, c.other, owners))
    return cases


def truth(owner, signal, world):
    """Evaluator only. Use separate balance comparisons for each switch."""
    require(world in ("near", "far") and owner in ("a", "b"), "unknown world or head")
    x, y, z = signal
    if owner == "a":
        return 5*x + 3*z > 7*y
    if world == "near":
        return 5*x > 7*y + 2*z
    return 7*y + 3*z > 5*x


def _rules(i, book):
    full = meanings(book, f"room-{i}")
    reduced = meanings(book.withdraw("lesson-1"), f"room-{i}")
    require(len(full) == 1 and len(reduced) == 2, "wrong lesson")
    return full, reduced


def _inspect(case, probs, rules, world, totals=None):
    story = parse(case.text)
    require(story.owners == case.owners and story.signals == case.signals and
            story.target == case.identity, "text and metadata disagree")
    exact = tuple(truth(o, signal, world) for o, signal in zip(case.owners, case.signals, strict=True))
    hard, selective = decisions(probs, False), decisions(probs, True)
    require(hard == tuple(p >= .5 for p in probs) and
            selective == tuple(False if p <= .30 else True if p >= .70 else None for p in probs),
            "threshold fault")
    table = {(roles,bits):base.reference(case, roles, bits) for roles in WORLDS for bits in base.BITS}
    for i, (full, reduced) in enumerate(rules):
        roles = WORLDS[i]
        want = table[roles, exact]
        alternatives = [w for w in WORLDS if w[0] == roles[0]]
        answers = {}
        for arm, gates, withdrawn, oracle in (
                ("hard", hard, False, False), ("selective", selective, False, False),
                ("withdrawn", selective, True, False), ("oracle", exact, False, True),
                ("withdrawn_oracle", exact, True, True)):
            got = resolve(story, gates, reduced if withdrawn else full)
            expected = base.consensus(table, alternatives if withdrawn else [roles], gates)
            require(got.identity == case.identity and (got.quantity, got.more) == expected,
                    "unsupported answer or avoidable abstention")
            if totals is None:
                answers[arm] = asdict(got)
            else:
                base.score(totals[arm], got, want, oracle or hard == exact, gates.count(None))
        if totals is None:
            return dict(text=case.text, owners=story.owners, signals=story.signals, world=world,
                        probabilities=tuple(probs), exact_switches=exact, hard_switches=hard,
                        selective_switches=selective,
                        expected=dict(identity=case.identity, quantity=want[0], more=want[1]),
                        answers=answers)


def evaluate(cases, predictions, books, world):
    """Scores must follow the named events in text order. Reuse PT11C's counts."""
    require(len(cases) == len(predictions) == N and len(books) == len(WORLDS), "panel size")
    require(len({x for case in cases for x in case.signals}) == N*3, "repeated signal")
    rules = [_rules(i, book) for i, book in enumerate(books)]
    totals = {arm:Counter() for arm in ARMS}
    for i, (case, probs) in enumerate(zip(cases, predictions, strict=True)):
        require(case.owners == tuple(ORDERS[i % len(ORDERS)]), "wrong switch order")
        _inspect(case, probs, rules, world, totals)
    return totals


def trace(case, probs, book, world):
    """Expose one diagnostic after the predictions were frozen, word world 0 only."""
    return _inspect(case, probs, [_rules(0, book)], world)
