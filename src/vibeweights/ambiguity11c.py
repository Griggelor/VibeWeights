"""PT11C. Three switches, with one consistent meaning per verb throughout."""
from dataclasses import dataclass
from itertools import product
from math import isfinite

from .preschool11 import read
from .readiness10 import Invalid, apply, matching, parse_demo


@dataclass(frozen=True)
class Story:
    initial: dict
    events: tuple
    signals: tuple
    target: str
    other: str


@dataclass(frozen=True)
class Result:
    identity: str
    quantity: int | None
    more: bool | None


def parse(text):
    """Use the PT11A reader three times, retaining one condition in each pass."""
    if not isinstance(text, str):
        raise Invalid("expected text")
    lines = text.split(". ")
    positions = [i for i, line in enumerate(lines) if line.startswith("Schalter ")]
    if len(positions) != 3:
        raise Invalid("expected three switches")
    plain = lines.copy()
    for i in positions:
        if lines[i].count(": ") != 1:
            raise Invalid("invalid condition")
        plain[i] = lines[i].split(": ")[1]

    signals, slots = [], {}
    for j, i in enumerate(positions):
        projected = plain.copy()
        projected[i] = lines[i]
        scene = read(". ".join(projected))
        actions = tuple(action for _, action in scene.events)
        if j and baseline != actions:
            raise Invalid("inconsistent projections")
        baseline = actions
        index = next(k for k, (gated, _) in enumerate(scene.events) if gated)
        slots[index] = j
        signals.append(scene.signal)
    if len(set(signals)) != 3 or len(slots) != 3:
        raise Invalid("repeated switch")
    events = tuple((slots.get(k), action) for k, action in enumerate(actions))
    return Story(scene.initial, events, tuple(signals), scene.target, scene.other)


def meanings(book, world):
    if book.world != world:
        raise Invalid("mixed worlds")
    rules = matching([parse_demo(text) for _, text in book.records])
    if not rules:
        raise Invalid("inconsistent evidence")
    return rules


def decisions(probabilities, selective):
    if len(probabilities) != 3 or not all(type(p) in (float, int) and isfinite(p)
                                          and 0 <= p <= 1 for p in probabilities):
        raise Invalid("invalid switch probabilities")
    return tuple(None if selective and .30 < p < .70 else p >= .5 for p in probabilities)


def resolve(story, gates, rules):
    """Retain a field exactly when all allowed histories agree on it."""
    if not rules or len(gates) != 3 or any(g is not None and type(g) is not bool for g in gates):
        raise Invalid("invalid hypotheses")
    alternatives = [(False, True) if g is None else (g,) for g in gates]
    counts, relations = set(), set()
    for opened in product(*alternatives):
        for mapping in rules:
            state = story.initial
            for index, event in story.events:
                if index is None or opened[index]:
                    state = apply(state, event, mapping)
            counts.add(state[story.target])
            relations.add(state[story.target] > state[story.other])
    return Result(story.target, next(iter(counts)) if len(counts) == 1 else None,
                  next(iter(relations)) if len(relations) == 1 else None)
