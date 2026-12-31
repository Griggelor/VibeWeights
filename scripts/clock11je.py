"""One-process length study. Wall/CPU clocks and retained Python objects are noncanonical."""
import gc
import platform
from random import Random
import sys
from time import perf_counter_ns, process_time_ns

from vibeweights.online11je import Online
from vibeweights.specialists11gh import pin, wire

if __package__:
    from . import online11je as je
else:
    import online11je as je

LENGTHS = (32, 96, 192)
CASES = (('if', 'now', False), ('if', 'now', True),
         ('if', 'blocks', True), ('if', 'hole', False),
         ('gate_if', 'now', False), ('gate_if', 'now', True),
         ('gate_if', 'blocks', True), ('gate_if', 'hole', False))


def course(seed):
    w = je.lab.W[0]
    own, sources, _, start, *_ = je.lab.make(seed, w, 23, 'tail', False, True)
    occupied = set(Random(f'is-slots-{seed}-{w}').sample(range(2**23), 512))
    draws = Random(f'je-long-{seed}').sample(range(2**23), 512)
    points = [tuple(2*(v>>i&1)-1 for i in range(23)) for v in draws if v not in occupied]
    steps = []
    for i, x in enumerate(points[:LENGTHS[-1]]):
        value = je.lab.sign(x, start) ^ int(i >= 80) ^ int(i % 19 == 11)
        steps.append((x, None if i % 13 == 7 else value))
    if len(steps) != LENGTHS[-1]:
        raise ArithmeticError('short stress course')
    return w, own, sources, steps


def retained(obj):
    """Transitive object size once per identity. Exclude classes, functions and modules."""
    seen = set()

    def visit(value):
        if id(value) in seen:
            return 0
        seen.add(id(value))
        size = sys.getsizeof(value)
        if isinstance(value, dict):
            return size+sum(visit(k)+visit(v) for k, v in value.items())
        if isinstance(value, (tuple, list, set)):
            return size+sum(map(visit, value))
        if hasattr(value, '__dict__'):
            size += visit(vars(value))
        return size+sum(visit(getattr(value, slot)) for slot in getattr(type(value), '__slots__', ()))

    return visit(obj)


def exercise(data, case, model, beta, reuse, lengths=LENGTHS):
    word, own, sources, steps = data
    arm, mode, offered = case
    actor = Online(word, own, sources if offered else (), model, arm, beta, reuse=reuse)
    pending = {}
    rows, records = [], []
    sums = [0]*5

    def close(j):
        ticket = pending.pop(j)
        value = steps[j][1]
        actor.settle(ticket, None if value is None else value == ticket.choice.answer)

    wall, cpu, begin = 0, 0, 0
    for end in lengths:
        t, c = perf_counter_ns(), process_time_ns()
        for i in range(begin, end):
            if offered and mode == 'blocks' and i in (43, 117):
                actor.remove('a' if i == 43 else 'b')
            ticket, weights, work = actor.act(steps[i][0])
            rows.append((weights, ticket.choice.answer))
            pending[i] = ticket
            for j, field in enumerate((work.visible, work.known, work.suffix, work.projected, work.reset)):
                sums[j] += field
            if mode == 'now' or (mode == 'hole' and i):
                close(i)
            elif mode == 'blocks':
                if i % 3 == 2:
                    close(i)
                    close(i-1)
                elif i and i % 3 == 0:
                    close(i-3)
        cpu += process_time_ns()-c
        wall += perf_counter_ns()-t
        records.append(dict(n=end, cost=sums.copy(), trace=pin(wire(rows)), wall_ns=wall,
                            cpu_ns=cpu, retained=retained(actor), checkpoint=len(actor.pack())))
        begin = end
    for i in sorted(pending, reverse=True):
        close(i)
    return records, pin(wire(actor.weights()))


def measure():
    model, beta = je.previous.calibration(), je.lab.old.ht.lab.coefficients()
    report = []
    for seed, case in enumerate(CASES, 26776):
        data = course(seed)
        runs = []
        for reuse in (True, False):
            exercise(data, case, model, beta, reuse, (12,))
        for k in range(3):
            run = {}
            for reuse in (bool((k+seed) % 2), not bool((k+seed) % 2)):
                gc.collect()
                run['incremental' if reuse else 'full'] = exercise(data, case, model, beta, reuse)
            runs.append(run)
        traces = {(tuple(item['trace'] for item in rows), final)
                  for run in runs for rows, final in run.values()}
        if len(traces) != 1:
            raise ArithmeticError('different weights with or without reuse')
        report.append((seed, case, runs))
    return dict(schema='vw-online-clock-1', published=0, python=platform.python_version(),
                system=platform.system(), machine=platform.machine(), groups=report)


if __name__ == '__main__':
    if sys.argv[1:]:
        raise SystemExit('no arguments expected')
    print(wire(measure()).decode())
