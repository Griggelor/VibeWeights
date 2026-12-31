"""One process, alternating order, synthetic long courses with and without a hole."""
import gc
import platform
import sys
from time import perf_counter_ns, process_time_ns

from vibeweights.online11je import Online
from vibeweights.refresh11jk import Refresh
from vibeweights.specialists11gh import pin, wire

if __package__:
    from . import refresh11jk as lab, clock11je as je
else:
    import refresh11jk as lab
    import clock11je as je

LENGTHS = (32, 64, 128)
MODES = ('if', 'gate_if', 'double', 'learned', 'full', 'je_if')


def exercise(data, gap, params, policy, mode, lengths=LENGTHS):
    word, own, sources, steps = data
    model, beta = params
    if mode == 'je_if':
        actor = Online(word, own, sources, model, 'if', beta)
    else:
        actor = Refresh(word, own, sources, model, 'learned' if mode == 'full' else mode,
                        beta, policy, reuse=mode != 'full')
    pending, rows, results = {}, [], []
    wall = cpu = work = ratings = 0

    def close(i):
        ticket = pending.pop(i)
        target = steps[i][1]
        actor.settle(ticket, None if target is None else target == ticket.choice.answer)

    for end in lengths:
        t, c = perf_counter_ns(), process_time_ns()
        for i in range(len(rows), end):
            ticket, row, cost = actor.act(steps[i][0])
            pending[i] = ticket
            rows.append((row, ticket.choice.answer))
            work += cost.projected
            if mode != 'je_if':
                ratings += cost.ratings
            if i or not gap:
                close(i)
        cpu += process_time_ns()-c
        wall += perf_counter_ns()-t
        results.append(dict(n=end, projected=work, ratings=ratings, trace=pin(wire(rows)),
                            wall_ns=wall, cpu_ns=cpu, retained=je.retained(actor),
                            checkpoint=len(actor.pack())))
    if gap:
        close(0)
    return results, pin(wire(actor.weights()))


def measure():
    params = lab.settings()
    policy = lab.fit(params)['policy']
    groups = []
    for seed in (26912, 26913):
        data = je.course(seed)
        for gap in (False, True):
            for mode in MODES:
                exercise(data, gap, params, policy, mode, (12,))
            runs = []
            for shift in range(3):
                run = {}
                order = MODES[shift*2:]+MODES[:shift*2]
                for mode in order:
                    gc.collect()
                    run[mode] = exercise(data, gap, params, policy, mode)
                for pair in (('learned', 'full'), ('if', 'je_if')):
                    if len({(tuple(r['trace'] for r in run[k][0]), run[k][1]) for k in pair}) != 1:
                        raise ArithmeticError('different weights with or without reuse')
                runs.append(run)
            groups.append((seed, gap, runs))
    return dict(schema='vw-refresh-clock-1', published=0, policy=policy,
                python=platform.python_version(), machine=platform.machine(),
                system=platform.system(), groups=groups)


if __name__ == '__main__':
    if sys.argv[1:]:
        raise SystemExit('no arguments expected')
    print(wire(measure()).decode())
