"""Supervised PT11A. Closed German reader, persistent object IDs and evidence.

The caller supplies a learned switch, never a target or the exam world key.
The independent observation is trusted in this bounded experiment.
"""
from dataclasses import dataclass
import math
import re

from .readiness10 import (NAME, Evidence, Invalid, apply, matching, parse_counts,
                          parse_demo, parse_event)


@dataclass(frozen=True)
class Witness:
    origin: str
    world: str
    revision: int
    text: str


def admit(book, key, revision, observation, reports):
    """A pair of reports can corroborate but never override the observation."""
    if (type(revision) is not int or revision < 1 or len(reports) != 2 or
            any(not isinstance(w, Witness) or not isinstance(w.origin, str) or
                not w.origin.strip() or type(w.revision) is not int or
                w.revision != revision or w.world != book.world or
                w.text != observation for w in reports) or
            reports[0].origin == reports[1].origin):
        raise Invalid("unverified demonstration")
    return book.teach(book.world, key, observation)


@dataclass(frozen=True)
class Scene:
    initial: dict
    events: tuple
    signal: tuple
    target: str
    other: str


def read(text):
    """Resolve labels in chronological order, retaining the initial names as IDs."""
    if not isinstance(text, str):
        raise Invalid("expected text")
    m = re.fullmatch(
        rf'Anfang: ([^.]+)\. ({NAME}) liegt unter dem Tuch\. (.+)\. '
        rf'Wie hieß ({NAME}) zuerst\? Wie viele Kugeln enthält \4\? '
        rf'Enthält \4 mehr Kugeln als ({NAME})\?', text)
    if not m:
        raise Invalid("malformed story")
    initial = parse_counts(m[1])
    labels = {name: name for name in initial}
    hidden = m[2]
    if hidden not in labels:
        raise Invalid("unknown hidden object")
    events, signal = [], None
    used = set(labels)
    for line in m[3].split(". "):
        rename = re.fullmatch(rf'({NAME}) heißt jetzt ({NAME})', line)
        swap = re.fullmatch(rf'({NAME}) und ({NAME}) tauschen Schilder', line)
        if rename:
            a, b = rename.groups()
            if a not in labels or b in used:
                raise Invalid("invalid rename")
            labels[b] = labels.pop(a)
            used.add(b)
        elif swap:
            a, b = swap.groups()
            if a not in labels or b not in labels or a == b:
                raise Invalid("invalid swap")
            labels[a], labels[b] = labels[b], labels[a]
        else:
            gated = line.startswith("Schalter ")
            if gated:
                parts = line[9:].split(": ")
                if signal is not None or len(parts) != 2:
                    raise Invalid("invalid switch")
                try:
                    signal = tuple(float(x) for x in parts[0].split(","))
                except ValueError as exc:
                    raise Invalid("invalid signal") from exc
                if len(signal) != 3 or not all(math.isfinite(x) and abs(x) <= 1 for x in signal):
                    raise Invalid("signal outside range")
                line = parts[1]
            a, word, b = parse_event(line, labels)
            events.append((gated, (labels[a], word, labels[b])))
    if signal is None or m[4] not in labels or m[5] not in labels or m[4] == m[5]:
        raise Invalid("unresolved question")
    return Scene(initial, tuple(events), signal, labels[m[4]], labels[m[5]])


@dataclass(frozen=True)
class Answer:
    identity: str
    opened: bool
    quantity: int | None
    more: bool | None


def predict(scene, opened, hypotheses):
    """Only agree on each answer independently. Never filter by feasibility."""
    if type(opened) is not bool or not hypotheses:
        raise Invalid("missing decision or evidence")
    counts, relations = set(), set()
    for mapping in hypotheses:
        state = scene.initial
        for gated, event in scene.events:
            if not gated or opened:
                state = apply(state, event, mapping)
        counts.add(state[scene.target])
        relations.add(state[scene.target] > state[scene.other])
    return Answer(scene.target, opened, next(iter(counts)) if len(counts) == 1 else None,
                  next(iter(relations)) if len(relations) == 1 else None)


def answer(book: Evidence, world, text, switch):
    if book.world != world:
        raise Invalid("mixed worlds")
    scene = read(text)
    hypotheses = matching([parse_demo(t) for _, t in book.records])
    return predict(scene, switch(scene.signal), hypotheses)
