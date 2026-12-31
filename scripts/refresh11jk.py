"""Generate deterministic training and paired transfer records."""
import sys

from vibeweights.refresh11jk import ARMS, Refresh, learn
from vibeweights.specialists11gh import pin, wire

if __package__:
    from . import online11je as je
else:
    import online11je as je

TRAIN = range(26784, 26848)
CELLS = ((9, False, False), (23, False, False), (23, True, False), (23, True, True))
PANELS = (26848, 26880, 26944, 26976)
bits = je.previous.bits


def settings():
    return je.previous.calibration(), je.lab.old.ht.lab.coefficients()


def play(word, data, mode, params, arm, policy, *, reuse=True, restart=False):
    own, sources, steps, _, cut = data
    _, withdraw, delayed = mode
    n = len(steps)-4
    actor = Refresh(word, own, sources, params[0], arm, params[1], policy, reuse=reuse)
    answers, rows, costs, pending = [], [], [], {}
    rights = [False]*len(steps)

    def settle(index):
        t = pending.pop(index)
        report = steps[index][1]
        ok = None if report is None else t.choice.answer == report
        actor.settle(t, ok)
        rights[index] = bool(ok)

    for i, (x, _) in enumerate(steps):
        if withdraw and i in (3*n//4, n+2):
            actor.remove(('a', 'b')[cut if i < n else 1-cut])
        if restart:
            snapshot = actor.pack()
            actor = Refresh.restore(snapshot, pin(snapshot))
        ticket, row, cost = actor.act(x)
        answers.append(ticket.choice.answer)
        rows.append(row)
        costs.append(cost)
        pending[i] = ticket
        if not delayed:
            settle(i)
        elif i % 3 == 2:
            settle(i)
            settle(i-1)
        elif i and i % 3 == 0:
            settle(i-3)
    for i in sorted(pending, reverse=True):
        settle(i)
    rows.append(actor.weights())
    totals = tuple(sum(col) for col in zip(*costs, strict=True))[:4]
    contexts = tuple(c.context for c in costs)
    return bits(answers), bits(rights), totals, pin(wire((rows, costs))), contexts


def fit(params, seeds=TRAIN):
    table = [[0, 0, 0] for _ in range(6)]
    logs = []
    for seed in seeds:
        for word in je.lab.W:
            data = je.material(seed, word, 9, True)
            pair = [play(word, data, CELLS[0], params, a, (0,)*6) for a in ('gate_if', 'frozen')]
            logs.append(pair)
            for i, (_, report) in enumerate(data[2]):
                state = pair[0][-1][i]
                if state >= 0 and report is not None:
                    left, right = ((arm[1] >> i) & 1 for arm in pair)
                    table[state][2 if left == right else right] += 1
    counts = tuple(map(tuple, table))
    totals = [tuple(map(sum, zip(*(p[k][2] for p in logs), strict=True))) for k in range(2)]
    return dict(counts=counts, policy=learn(counts), work=totals, trace=pin(wire(logs)))


def trial(seed, mode, foreign, params, policy):
    words, costs, marks = [], [], []
    for word in je.lab.W:
        data = je.material(seed, word, mode[0], foreign)
        known = bits(y is not None for _, y in data[2])
        arms = [play(word, data, mode, params, a, policy) for a in ARMS]
        answers, rights, work, proofs, _ = zip(*arms, strict=True)
        words.append((len(data[2]), data[3], known, answers, rights))
        costs.append(work)
        marks.append(proofs)
    sums = [tuple(map(sum, zip(*group, strict=True))) for group in zip(*costs, strict=True)]
    return seed, words, sums, pin(wire(marks))


def run():
    params = settings()
    trained = fit(params)
    panels = []
    for start in PANELS:
        foreign = start < 26944
        for mode in CELLS if foreign else CELLS[1:2]:
            trials = [trial(i, mode, foreign, params, trained['policy']) for i in range(start, start+32)]
            panels.append((start, mode, trials))
    return dict(schema='vw-refresh-1', published=0, calibration=je.previous.BASE,
                arms=ARMS, trained=trained, panels=panels)


if __name__ == '__main__':
    if sys.argv[1:]:
        raise SystemExit('no arguments expected')
    print(wire(run()).decode())
