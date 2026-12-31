"""Interleaved live decisions, removal and out-of-order settlement in the IS lab."""
import json
from pathlib import Path
from random import Random
import sys

from vibeweights.live11ix import Live
from vibeweights.specialists11gh import pin, wire

if __package__:
    from . import source11is as lab
else:
    import source11is as lab

SOURCE = Path(__file__).resolve().parents[1]/'docs/evidence/pt11/source11is/is.json'
BASE = 'e9f43817662336d4ac95a7cf8880d4cc689e0b9d0e5cf07507e7e361ee78bbfa'
TEST = range(26584, 26648)
CELLS = ((9, 'flat', False), (23, 'tail', False))
bits = lab.old.ht.bits


def calibration():
    raw = SOURCE.read_bytes()
    if pin(raw) != BASE:
        raise ValueError('changed IS calibration')
    data = json.loads(raw)
    return lab.s.Model(tuple(data['gates']), tuple(data['motion']))


def play(word, item, model, delayed, cut, resume):
    first, sources, contacts, _, target, _, _, _, _, extra, _ = item
    steps = contacts+tuple((x, lab.sign(x, target)) for x in extra)
    n = len(contacts)
    pupil = Live(word, first, sources, model)
    pending, closed = {}, {}
    decisions, fixed, checkpoints, heads = [], [], [], []
    work = 0
    static = lab.s.Receiver(word, first, sources)

    def settle(index):
        ticket = pending.pop(index)
        label = steps[index][1]
        ok = None if label is None else ticket.choice.answer == label
        pupil.settle(ticket, ok)
        closed[index] = (ticket.choice.feature, label)

    def compare():
        observations = tuple(closed[j] for j in sorted(closed))
        fresh = lab.receive(word, first, sources, observations)[0].evidence()
        if pupil.evidence() != fresh or pupil.weights() != fresh.compile(model):
            raise ArithmeticError('stale comparison after removal')

    for i, (x, _) in enumerate(steps):
        if i in (n//2, n+2):
            heads.append(pupil.weights())
            key = ('a', 'b')[cut] if i == n//2 else sources[0][0]
            pupil.remove(key)
            sources = tuple(pair for pair in sources if pair[0] != key)
            static = lab.s.Receiver(word, first, sources)
            snapshot = pupil.pack()
            if resume:
                pupil = Live.restore(snapshot, pin(snapshot))
            if pupil.pending() != tuple(pending.values()):
                raise ArithmeticError('lost pending action')
            checkpoints.append((len(pending), len(snapshot)))
            compare()
        work += len(closed)
        ticket = pupil.issue(x)
        pending[i] = ticket
        decisions.append(ticket.choice.answer)
        fixed.append(static.ballot(x).chosen.answer)
        if not delayed:
            settle(i)
        elif i % 3 == 2:
            settle(i)
            settle(i-1)
        elif i and i % 3 == 0:
            settle(i-3)
    for index in sorted(pending, reverse=True):
        settle(index)
    if pupil.pending():
        raise ArithmeticError('open contact after finalization')
    compare()
    heads.append(pupil.weights())
    known = bits(label is not None for _, label in steps)
    actual = bits(label == 1 for _, label in steps)
    report = (cut, len(steps), bits(decisions), bits(fixed), known, actual, work, checkpoints)
    return report, tuple(heads)


def trial(seed, cell, fault, delayed, model):
    logs, plans, exams, goals = [], [{}, {}, {}], {}, {}
    for w in lab.W:
        item = lab.make(seed, w, *cell, fault)
        cut = Random(f'ix-cut-{seed}-{w}').randrange(2)
        live = play(w, item, model, delayed, cut, True)
        if live != play(w, item, model, delayed, cut, False):
            raise ArithmeticError('changed trajectory after restart')
        logs.append(live[0])
        for rows, v in zip(plans, live[1], strict=True):
            rows[w] = v
        exams[w], goals[w] = item[7], item[4]
    tasks = [(w, x) for w in lab.W for x in exams[w][:6]]
    pools = {w: iter(exams[w][6:]) for w in lab.W}
    tasks.extend((w, next(pools[w])) for leave in lab.W for _ in range(6) for w in lab.W if w != leave)
    heads = [lab.Head.build(rows) for rows in plans]
    answers = [h.solve(tasks) for h in heads]
    targets = [lab.sign(x, goals[w]) for w, x in tasks]
    masks = [format(bits(a == b for a, b in zip(row, targets, strict=True)), '024x')
             for row in answers]
    return (seed, logs, masks, pin(wire([h.weights for h in heads]))), lab.old.ht.gp.lab.job(
        heads, tasks), answers, plans[-1]


def run(tests=TEST):
    lab.old.ht.gp.gh.validate(tests, TEST)
    model = calibration()
    groups = []
    for cell in CELLS:
        final = {}
        for fault in (False, True):
            for delayed in (False, True):
                records, jobs, plans = [], [], []
                for i in tests:
                    row, job, forecasts, last = trial(i, cell, fault, delayed, model)
                    if final.setdefault(i, last) != last:
                        raise ArithmeticError('retained old source or arrival order')
                    records.append(row)
                    jobs.append(job)
                    plans.append(forecasts)
                actual, mark = lab.old.ht.gp.lab.restart(jobs)
                if wire(actual) != wire(plans):
                    raise ArithmeticError('changed isolated answers')
                groups.append((cell, fault, delayed, records, mark))
    return dict(schema='vw-live-study-1', published=0, base=BASE, groups=groups)


if __name__ == '__main__':
    if sys.argv[1:]:
        raise SystemExit('no arguments expected')
    print(wire(run()).decode())
