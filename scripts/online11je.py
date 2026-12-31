"""JE paired actors. Only the simulator owns the target and the report masks."""
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from random import Random
import sys

from vibeweights.online11je import Online, ARMS
from vibeweights.specialists11gh import pin, wire

if __package__:
    from . import live11ix as previous
else:
    import live11ix as previous

lab = previous.lab
PANELS = (range(26712, 26744), range(26744, 26776))
CELLS = tuple(product((9, 23), (False, True), (False, True), (1, 3), (0, 2)))


def material(seed, word, width, foreign):
    initial, sources, contacts, start, end, _, _, _, _, extra, _ = lab.make(
        seed, word, width, 'flat' if width == 9 else 'tail', False, foreign)
    n = len(contacts)
    steps = contacts+tuple((x, lab.sign(x, end)) for x in extra)
    # In IS noise leaves the rule stable. Missing uses the abrupt novel rule.
    truth = []
    for i, (x, report) in enumerate(steps):
        if i >= n:
            value = lab.sign(x, end)
        elif seed % 8 == 6:
            value = lab.sign(x, start)
        elif seed % 8 == 7:
            value = lab.sign(x, start if i < n//3 else end)
        else:
            value = report
        truth.append(value)
    bad = sum(y is not None and y != v for (_, y), v in zip(steps, truth, strict=True))
    lost = sum(y is None for _, y in steps)
    if bad != (n//4 if seed % 8 == 6 else 0) or lost != (n//4 if seed % 8 == 7 else 0):
        raise ArithmeticError('simulator disturbance mismatch')
    cut = Random(f'ix-cut-{seed}-{word}').randrange(2)
    return initial, sources, steps, previous.bits(truth), cut


def play(arm, word, data, delayed, early, late, model, beta):
    initial, sources, steps, _, cut = data
    n = len(steps)-4
    first, second = early*n//4, n+late
    live = Online(word, initial, sources, model, arm, beta)
    actors = [live]
    choices, success, weights, sizes = [], [False]*len(steps), [], []
    counts = [0]*5
    pending = [{}]

    def settle(index):
        for actor, tickets in zip(actors, pending, strict=True):
            ticket = tickets.pop(index)
            report = steps[index][1]
            right = None if report is None else report == ticket.choice.answer
            actor.settle(ticket, right)
            if actor is live:
                success[index] = right

    for i, (x, _) in enumerate(steps):
        if i in (first, second):
            key = ('a', 'b')[cut if i == first else 1-cut]
            for actor in actors:
                actor.remove(key)
            raw = actors[-1].pack()
            sizes.append((len(pending[0]), len(raw)))
            restored = Online.restore(raw, pin(raw))
            if restored.pending() != tuple(pending[-1].values()):
                raise ArithmeticError('lost pending action')
            if len(actors) == 1:
                actors.append(restored)
                pending.append(pending[0].copy())
            else:
                actors[1] = restored
        ticket, row, cost = live.act(x)
        pending[0][i] = ticket
        choices.append(ticket.choice.answer)
        weights.append(row)
        counts[0] += cost.visible
        counts[1] += cost.known
        counts[2] += cost.suffix
        counts[3] += cost.projected
        counts[4] += cost.reset
        if len(actors) == 2:
            other, check, work = actors[1].act(x)
            pending[1][i] = other
            if other.choice != ticket.choice or check != row or work != cost:
                raise ArithmeticError('changed trajectory after restart')
        if not delayed:
            settle(i)
        elif i % 3 == 2:
            settle(i)
            settle(i-1)
        elif i and i % 3 == 0:
            settle(i-3)
    for i in sorted(pending[0], reverse=True):
        settle(i)
    final = live.weights()
    if any(a.pending() for a in actors) or actors[1].weights() != final:
        raise ArithmeticError('changed end state')
    return (previous.bits(choices), previous.bits(bool(x) for x in success),
            counts, sizes, pin(wire([*weights, final])), final)


def trial(seed, cell, model, beta):
    width, foreign, delayed, early, late = cell
    words, costs, proofs, final = [], [], [], []
    for word in lab.W:
        data = material(seed, word, width, foreign)
        known = previous.bits(y is not None for _, y in data[2])
        rows = [play(a, word, data, delayed, early, late, model, beta) for a in ARMS]
        answers, success, counts, sizes, traces, last = zip(*rows, strict=True)
        words.append((len(data[2]), data[3], known, answers, success))
        if counts[2][:3] != counts[3][:3]:
            raise ArithmeticError('different information sets')
        costs.append((*counts[2], *counts[3][3:]))
        proofs.append((sizes, traces))
        final.append(last)
    return (seed, words, tuple(map(sum, zip(*costs, strict=True))), pin(wire(proofs)),
            sum(n for rows, _ in proofs for n, _ in rows[0]),
            sum(v for rows, _ in proofs for row in rows for _, v in row)), pin(wire(final))


def group(args):
    seeds, cell = args
    model = previous.calibration()
    beta = lab.old.ht.lab.coefficients()
    records, checks = zip(*(trial(s, cell, model, beta) for s in seeds), strict=True)
    return (cell, records), pin(wire(checks))


def run():
    panels = []
    with ProcessPoolExecutor(max_workers=2) as pool:
        for seeds in PANELS:
            groups, marks = zip(*pool.map(group, ((seeds, c) for c in CELLS)), strict=True)
            if any(len({v for (c, _), v in zip(groups, marks, strict=True) if c[0] == w}) != 1
                   for w in (9, 23)):
                raise ArithmeticError('changed final weights on identical evidence')
            panels.append(groups)
    return dict(schema='vw-online-1', published=0, calibration=previous.BASE,
                arms=ARMS, worlds=lab.old.WORLDS, panels=panels)


if __name__ == '__main__':
    if sys.argv[1:]:
        raise SystemExit('no arguments expected')
    print(wire(run()).decode())
