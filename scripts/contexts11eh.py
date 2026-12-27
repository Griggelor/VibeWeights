"""PT11EH. Resolve aliases in a learned setting and audit every intervention."""
import argparse
from collections import Counter
from dataclasses import replace
from hashlib import sha256
from itertools import combinations
from pathlib import Path

import coverage11ef4 as cover
import worlds11eh as data
from vibeweights.world11eh import School, Router

du, ef = cover.du, cover.ef
SCOPE = du.dh.SCOPE
LABELS = ('stage', 'club')


def labelled(groups):
    return tuple((t, label) for label, group in zip(LABELS, groups, strict=True) for t in group)


def school(extra=()):
    router = Router.fit(labelled(data.TRAIN)+tuple(extra))
    book = School(SCOPE, router, data.TERMS, data.CUES, ('a', 'b'))
    for label, bindings in zip(LABELS, data.BINDINGS, strict=True):
        for cue in data.CUES:
            book = book.record(SCOPE, label, 'a', cue, 1, bindings[cue])
    return book


def write(book, path):
    raw = book.pack()
    path.write_bytes(raw)
    return sha256(raw).hexdigest()


def read(root):
    return School.load(root/'worlds.bin', sha256(school().pack()).hexdigest())


def revisions(book, root):
    def lookup(b, label, cue):
        row = b.matrix(label).row(cue)
        return tuple(t for t, n in zip(b.terms, row, strict=True) if n)
    damaged = book
    for i, world in enumerate(LABELS):
        cue = book.cues[i]
        damaged = damaged.record(SCOPE, world, 'b', cue, 1, data.BINDINGS[1-i][cue])
    for i, world in enumerate(LABELS):
        for cue in book.cues:
            expected = () if cue == book.cues[i] else (data.BINDINGS[i][cue],)
            if lookup(damaged, world, cue) != expected:
                raise ArithmeticError('conflict escaped its row')
    # Two bad primary revisions in addition to two independent contradictions.
    restored, clean = damaged, book
    for i, world in enumerate(LABELS):
        cue = book.cues[i+2]
        restored = restored.record(SCOPE, world, 'a', cue, 2, data.BINDINGS[1-i][cue])
        if lookup(restored, world, cue) == lookup(book, world, cue):
            raise ArithmeticError('fault was not visible')
    # Intervening intentional update of a different row must survive the repair.
    later = (SCOPE, LABELS[0], 'a', book.cues[-1], 2, book.terms[0])
    clean = clean.record(*later)
    restored = restored.record(*later)
    if clean.matrix(LABELS[0]) == book.matrix(LABELS[0]):
        raise ArithmeticError('intervention was inert')
    path = root/'interrupted.eh'
    restored = School.load(path, write(restored, path))
    for i, world in enumerate(LABELS):
        restored = restored.record(SCOPE, world, 'b', book.cues[i], 2, None)
        cue = book.cues[i+2]
        restored = restored.record(SCOPE, world, 'a', cue, 3, data.BINDINGS[i][cue])
    if restored.history == clean.history or any(
            restored.matrix(w) != clean.matrix(w) for w in LABELS):
        raise ArithmeticError('restoration mismatch')
    return dict(blocked=2, corrected=2, preserved=1, rows=2*len(book.cues),
                digest=sha256(restored.pack()).hexdigest())


def cases(groups, neutral):
    return labelled(groups)+tuple((t, None) for t in neutral)


def choose(router, text, arm):
    if arm == 'none':
        return None
    if arm == 'first':
        return LABELS[0]
    world = router.route(text, 1 if arm == 'one' else 2)[0]
    if arm == 'invert' and world is not None:
        return LABELS[1-LABELS.index(world)]
    return world


def decisions(router, trials, arm):
    answers = tuple(choose(router, text, arm) for text, _ in trials)
    totals, right, wrong = du.lab.score([v for _, v in trials], answers)
    return dict(totals, pin=du.lab.digest(answers)), right, wrong


def host(root, book, trials, arm, *, axis=None):
    base = ef.recipient(root)
    counts = du.counts(root)
    totals, pins = Counter(), []
    for text, expected in trials:
        chosen = axis.route(text)[0] if axis else choose(book.router, text, arm)
        if arm in ('two', 'one'):
            model = book.bind(base.model, SCOPE, text, 1 if arm == 'one' else 2)
        else:
            model = ef.AliasHead(base.model, book.matrix(chosen))
        reader = replace(base, model=model)
        for cue in book.cues:
            gold = data.BINDINGS[LABELS.index(expected)][cue] if expected else None
            pairs = ([(gold, other) for other in book.terms if other != gold]
                     if gold else combinations(book.terms, 2))
            for x, y in pairs:
                for forward in (True, False):
                    row, pin = cover.probe(reader, counts, x, y, cue, gold, forward)
                    totals.update(row)
                    pins.append(pin)
    return dict(totals, invocations=len(pins)*12, pin=du.lab.digest(pins))


def study(root):
    book = read(root)
    trials = cases(data.RESERVE, data.OPEN)
    arms = {}
    for arm in ('two', 'one', 'first', 'invert', 'none'):
        score = decisions(book.router, trials, arm)[0]
        arms[arm] = dict(context=score, host=host(root, book, trials, arm))
    def wins(level):
        main = arms['two'][level]
        return not (main['false'] or main['wrong']) and all(
            main['right'] > arms[k][level]['right'] and main['cost'] < arms[k][level]['cost']
            for k in ('none', 'first'))
    return dict(schema='vw-eh-1', published=0, sha=sha256(book.pack()).hexdigest(),
                arms=arms, success=wins('context') and wins('host'),
                revisions=revisions(book, root))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('fit', 'run', 'replay'))
    parser.add_argument('--out', required=True, type=Path)
    args = parser.parse_args()
    if args.stage == 'fit':
        print(write(school(), args.out/'worlds.bin'))
    else:
        du.lab.emit(args.out/'worlds.json', study(args.out), args.stage == 'replay')
