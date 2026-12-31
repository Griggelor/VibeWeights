"""IN protocol on fresh starts. Keep machine-dependent CPU times separate."""
import json
from pathlib import Path
from random import Random
import sys
from time import process_time_ns

from vibeweights.specialists11gh import dot, pin, vector, wire
from vibeweights.transfer11gz import Space

if __package__:
    from . import query11iu as q, clock11in as clock
else:
    import query11iu as q
    import clock11in as clock

CLOCK = range(27168, 27180)
SOURCE = Path(__file__).resolve().parents[1]/'docs/evidence/pt11/source11is/iu.json'
ARMS = ('learned', 'if', 'error_ask', 'error_replay', 'hx', 'no_ask', 'no_replay')


def measure(arm, prep, lessons, beta, router, coef, pools, report, now=process_time_ns):
    if arm not in ARMS:
        raise ValueError('unknown timed procedure')
    for obj in vars(Space).values():
        if hasattr(obj, 'cache_clear'):
            obj.cache_clear()
    start = now()

    def expired():
        return now()-start >= clock.BUDGET_NS

    if arm == 'hx':
        rows, tried, done = clock.direct(prep, lessons, beta, 'hx', expired, router)
        route = 9
    else:
        states, _ = q.lab.learn(prep, lessons, beta, expired)
        rows = {s.word: s.bank for s in states}
        route = tried = done = 0
        if arm != 'if':
            options = q.offers(states, prep[0][3], pools)
            action, offer = q.iu.choose(options, coef, arm)
            if action != 'wait':
                s = offer.state
                route = (1 if action == 'ask' else 5)+q.W.index(s.word)
                if not expired():
                    if action == 'ask':
                        tried = 1
                        row, _, _ = q.ask(s, offer.question, report)
                    else:
                        bill = q.lab.invoice(prep, beta, router)(s, expired)
                        tried = int(bill.work > 0)
                        row = bill.rows[-1] if bill.rows is not None else None
                    if row is not None and not expired():
                        rows[s.word] = row
                        done = 1
    elapsed = now()-start
    if not 0 <= done <= tried <= (4 if route == 9 else int(route != 0)):
        raise ArithmeticError('impossible timing record')
    return q.ht.lab.t.Head.build(rows), elapsed, route, tried, done


def run():
    data = json.loads(SOURCE.read_bytes())
    coef = tuple(vector(tuple(r), q.iu.WIDTH) for r in data['coefficients'])
    if data['schema'] != 'vw-query-1' or len(coef) != 2 or data['price'] != q.iu.PRICE:
        raise ValueError('invalid calibration')
    beta, router = q.ht.lab.coefficients(), q.lab.hx.train()
    samples = []
    for seed in CLOCK:
        family = q.lab.FAMILIES[seed % 2]
        prep = q.ht.prepare(seed, family)
        tasks = prep[0][-1]
        pools, _ = q.reserve(seed, prep)
        for world in q.lab.WORLDS:
            goal, _, lessons = q.lab.stream(seed, family, world, prep)
            target = [int(dot(goal[w], x) < 0) for w, x in tasks]
            for arm in Random(f'iu-clock-{seed}-{world}').sample(ARMS, len(ARMS)):
                head, cpu, route, tried, done = measure(
                    arm, prep, lessons, beta, router, coef, pools, q.teacher(goal))
                matches = (a == b for a, b in zip(head.solve(tasks), target, strict=True))
                samples.append([seed, world, arm, cpu, route, tried, done,
                                format(q.ht.bits(matches), '024x')])
    return dict(schema='vw-query-clock-1', budget=clock.BUDGET_NS,
                calibration=pin(wire(coef)), rows=samples)


if __name__ == '__main__':
    if sys.argv[1:]:
        raise SystemExit('no arguments expected')
    print(wire(run()).decode())
