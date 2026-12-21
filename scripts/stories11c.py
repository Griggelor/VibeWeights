"""PT11C evaluator. Signal oracle and physical positions stay outside the reader."""
from collections import Counter
from dataclasses import dataclass
from itertools import product

from trial_preschool11 import WORLDS
from trial_rates07 import rng
from vibeweights.ambiguity11c import decisions, meanings, parse, resolve
from vibeweights.readiness10 import TOKENS
from vibeweights.school10 import require

N = 64
ARMS = ("hard", "selective", "withdrawn", "oracle", "withdrawn_oracle")
BITS = tuple(product((False, True), repeat=3))


@dataclass(frozen=True)
class Case:
    text: str
    signals: tuple
    identity: str
    initial: tuple
    actions: tuple
    target: int
    other: int


def panel(seed):
    r = rng("pt11c-stories-v1", seed)
    cases = []
    for k in range(N):
        signals = tuple(tuple(r.uniform(-1, 1) for _ in range(3)) for _ in range(3))
        names = ["Balu", "Kira", "Nils", "Elif"]
        r.shuffle(names)
        labels = names[:3]
        initial = tuple(r.randint(7, 11) for _ in labels)
        order = [0, 1, 2]
        r.shuffle(order)
        inventory = ", ".join(f"{names[j]} {initial[j]}" for j in order)
        lines = [f"Anfang: {inventory}", f"{labels[0]} liegt unter dem Tuch"]
        actions = []
        target = 0 if k % 2 == 0 else r.choice([1, 2])
        other, spare = r.sample([j for j in range(3) if j != target], 2)

        def event(a, b, slot=None):
            verb = r.randrange(3)
            actions.append((a, b, verb, slot))
            prefix = "" if slot is None else f"Schalter {','.join(map(str, signals[slot]))}: "
            lines.append(f"{prefix}{labels[a]} {TOKENS[verb]} {labels[b]}")

        event(other, target)
        event(target, spare, 0)
        lines.append(f"{labels[0]} heißt jetzt {names[3]}")
        labels[0] = names[3]
        event(spare, other)
        event(other, target, 1)
        lines.append(f"{labels[0]} und {labels[1]} tauschen Schilder")
        labels[0], labels[1] = labels[1], labels[0]
        event(target, other)
        event(spare, target, 2)
        event(other, spare)
        lines.append(f"Wie hieß {labels[target]} zuerst? Wie viele Kugeln enthält {labels[target]}? "
                     f"Enthält {labels[target]} mehr Kugeln als {labels[other]}?")
        cases.append(Case(". ".join(lines), signals, names[target], initial,
                          tuple(actions), target, other))
    return cases


def reference(case, roles, opened):
    """Independent balance equation by immutable physical position."""
    def balance(index):
        count = case.initial[index]
        for a, b, verb, slot in case.actions:
            if slot is not None and not opened[slot]:
                continue
            if a == index:
                count += 1 if roles[verb] == "plus" else -1
            if b == index and roles[verb] == "transfer":
                count += 1
        return count
    quantity = balance(case.target)
    return quantity, quantity > balance(case.other)


def consensus(table, roles, gates):
    # Test all eight assignments separately from the learner's expansion.
    rows = [table[world, bits] for world in roles for bits in BITS
            if all(g is None or g == b for g, b in zip(gates, bits, strict=True))]
    return tuple(values[0] if min(values) == max(values) else None for values in zip(*rows))


def score(row, got, want, switches, uncertain):
    """Two factual answers per story; report switch diagnostics separately.

    complete requires both answers (identity checked by evaluate). strict
    additionally requires that all *underlying hard* decisions were right,
    even if some were left open during reasoning. masked counts the remaining
    complete stories. uncertain counts switches left open per story-world.
    """
    answers = (got.quantity, got.more)
    complete = answers == want
    wrong = sum(a is not None and a != b for a,b in zip(answers, want))
    missing = answers.count(None)
    row.update(dict(total=1, identity=1, all_switches_correct=switches,
                    complete=complete, strict=complete and switches,
                    masked=complete and not switches, uncertain=uncertain,
                    wrong=wrong, correct=2-wrong-missing, abstain=missing,
                    any_wrong=wrong>0, any_abstain=missing>0))
    for key, a, b in zip(("quantity", "more"), answers, want):
        row[key+"_correct"] += a == b
        row[key+"_wrong"] += a is not None and a != b
        row[key+"_abstain"] += a is None


def evaluate(cases, predictions, books):
    require(len(cases) == len(predictions) == N and len(books) == len(WORLDS), "panel size")
    require(len({x for case in cases for x in case.signals}) == N*3, "repeated signal")
    rules = []
    for i, book in enumerate(books):
        full = meanings(book, f"room-{i}")
        reduced = meanings(book.withdraw("lesson-1"), f"room-{i}")
        require(len(full) == 1 and len(reduced) == 2, "wrong lesson")
        rules.append((full, reduced))
    totals = {arm:Counter() for arm in ARMS}
    for case, probs in zip(cases, predictions, strict=True):
        parsed = parse(case.text)
        require(parsed.signals == case.signals and parsed.target == case.identity, "reader fault")
        exact = tuple(5*a+3*c > 7*b for a,b,c in case.signals)
        hard = decisions(probs, False)
        selective = decisions(probs, True)
        require(hard == tuple(p >= .5 for p in probs) and
                selective == tuple(False if p <= .30 else True if p >= .70 else None for p in probs),
                "threshold fault")
        table = {(roles,bits):reference(case, roles, bits) for roles in WORLDS for bits in BITS}
        for i, roles in enumerate(WORLDS):
            want = table[roles, exact]
            alternatives = [w for w in WORLDS if w[0] == roles[0]]
            for arm, gates, reduced, oracle in (
                    ("hard", hard, False, False), ("selective", selective, False, False),
                    ("withdrawn", selective, True, False), ("oracle", exact, False, True),
                    ("withdrawn_oracle", exact, True, True)):
                got = resolve(parsed, gates, rules[i][int(reduced)])
                expected = consensus(table, alternatives if reduced else [roles], gates)
                require(got.identity == case.identity and (got.quantity, got.more) == expected,
                        "unsupported answer or avoidable abstention")
                score(totals[arm], got, want, oracle or hard == exact, gates.count(None))
    return totals
