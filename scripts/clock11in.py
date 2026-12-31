"""Measure learning CPU time after common setup, apart from deterministic tests."""
import json
from pathlib import Path
from random import Random
from time import process_time_ns
import sys

from vibeweights.choice11ht import Activity, fuse, project
from vibeweights.specialists11gh import dot, normalized, pin, vector, wire
from vibeweights.transfer11gz import Decision, Space

if __package__:
    from . import effort11hy as lab
else:
    import effort11hy as lab

BUDGET_NS = 100_000_000
CLOCK = range(25996, 26008)
SOURCE = Path(__file__).resolve().parents[1]/'docs/evidence/pt11/effort11hy/ij.json'


def fixed(initial, sources, history, beta, arm, router, expired):
    """Reuse the paid binary outcomes, without the bank or the other final vote."""
    if arm == 'hl':
        return lab.ht.hl.LARGE.update(initial, history, sources)[0].row
    model = Activity(initial, sources, beta, lab.ht.lab.SPACE, lab.ht.hl.LARGE)
    if expired():
        return None
    events = []
    for x, y in history:
        ticket = model.issue(x)
        bit = ticket.decision.answer
        ok = bit == int(y < 0)
        model.settle(ticket, ok)
        if expired():
            return None
        if arm == 'hx':
            events.append(lab.ht.bits((*ticket.votes, bit, ok)))
    if expired():
        return None
    if arm == 'ht':
        return model.router.compile(model.panel)
    return router.compile(model.panel, events)


def direct(prepared, lessons, beta, arm, expired, router=None):
    """Projection is compulsory. A missed deadline prevents further optional work."""
    if arm not in ('project', 'hl', 'ht', 'hx') or (arm == 'hx' and router is None):
        raise ValueError('invalid fixed route')
    _, _, initial, sources, _, _ = prepared
    rows, histories = {}, {}
    late = False
    for w in lab.W:
        row = normalized(fuse(initial[w], sources[w], beta))
        taught = []
        for x, label in lessons[w]:
            choice = Decision(x, int(dot(row, x) < 0))
            if label is not None:
                record = choice.observe(choice.answer == label)
                row = project(row, record)
                taught.append(record)
            late |= expired()
        rows[w], histories[w] = row, tuple(taught)
    used = attempted = 0
    if arm != 'project' and not late:
        for w in sorted(lab.W):
            if expired():
                break
            attempted += 1
            candidate = fixed(initial[w], sources[w], histories[w], beta, arm, router, expired)
            if candidate is None or expired():
                break
            rows[w] = candidate
            used += 1
    return rows, attempted, used


def timed(arm, prepared, lessons, beta, router, coef, seed):
    # Clear all cached directional estimates before starting a fresh clock.
    for obj in vars(Space).values():
        if hasattr(obj, 'cache_clear'):
            obj.cache_clear()
    start = process_time_ns()

    def expired():
        return process_time_ns()-start >= BUDGET_NS

    if arm in ('hl', 'ht', 'hx', 'project'):
        rows, attempted, completed = direct(prepared, lessons, beta, arm, expired, router)
    else:
        states, _ = lab.learn(prepared, lessons, beta, expired)
        policy, limit = lab.limits(arm)
        # Within each family reserve both rotating pairs equally often.
        rows, log = lab.effort.apply(states, prepared[0][3], coef, policy, limit,
                                     lab.invoice(prepared, beta, router), seed//2, expired)
        attempted = sum(t[3] > 0 for t in log)
        completed = sum(t[2] > 1 for t in log)
    used_ns = process_time_ns()-start
    if not 0 <= completed <= attempted <= lab.limits(arm)[1]:
        raise ArithmeticError('unaccounted clock effort')
    return lab.ht.lab.t.Head.build(rows), used_ns, attempted, completed


def coefficients(source):
    raw = json.loads(source.read_bytes())['coefficients']
    if type(raw) is not list or len(raw) != 4 or any(type(r) is not list for r in raw):
        raise ValueError('invalid IJ calibration')
    return tuple(vector(tuple(a), lab.effort.WIDTH) for a in raw)


def run(source=SOURCE):
    coef = coefficients(source)
    beta, router = lab.ht.lab.coefficients(), lab.hx.train()
    samples = []
    for seed in CLOCK:
        family = lab.FAMILIES[seed % 2]
        prepared = lab.ht.prepare(seed, family)
        tasks = prepared[0][-1]
        for world in lab.WORLDS:
            goal, _, lessons = lab.stream(seed, family, world, prepared)
            target = [int(dot(goal[w], x) < 0) for w, x in tasks]
            for arm in Random(f'in-{seed}-{world}').sample(lab.ARMS, len(lab.ARMS)):
                head, cpu, tried, done = timed(arm, prepared, lessons, beta, router, coef, seed)
                answer = head.solve(tasks)
                hits = [a == b for a, b in zip(target, answer, strict=True)]
                jobs = sum(all(hits[i:i+3]) for i in range(24, 96, 3))
                samples.append([seed, world, arm, cpu, tried, done, jobs, sum(hits[:24])])
    return dict(schema='vw-clock-2', budget=BUDGET_NS, calibration=pin(wire(coef)), rows=samples)


if __name__ == '__main__':
    if sys.argv[1:]:
        raise SystemExit('no arguments expected')
    print(wire(run()).decode())
