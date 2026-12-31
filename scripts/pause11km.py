"""Replay decisions on independently checked pre-teaching answers from KL."""
from itertools import product
import json
from pathlib import Path
import sys

from vibeweights.retire11km import Gate, ARMS, score
if __package__:
    from . import window11kl as kl
else:
    import window11kl as kl

OFFERS = (*kl.MODES, 'fall', 'rise')
FIELDS = ('n', 'correct', 'repairs', 'harms', 'missed', 'avoided', 'checks', 'probes', 'uses')


def episode(stages, offer, rule, delay):
    gates = {arm: Gate(arm, 8) for arm in ARMS}
    arms = {arm: [[0]*len(FIELDS), []] for arm in gates}
    gold = [j for j in range(8) for _ in range(2)]
    for t in range(12):
        resolved = max(0, t-delay)
        stage = stages[resolved]
        mode = offer
        if mode in ('rise','fall'):
            mode = 'all' if (mode == 'rise') == (t >= 6) else 'none'
        case = stage['cases'][mode]
        actions = {name:g.decide(t,case['revision']) for name,g in gates.items()}
        start = 80 + 16*(t if resolved == 0 else int(t != resolved))
        a = stage['own'][1][start:start+16]
        b = case['scores'][rule][1][start:start+16]
        for name, g in gates.items():
            decision = actions[name]
            g.record(t,a,b if decision.check else None)
            if t >= delay:
                g.feedback(t-delay,gold)
            # Counterfactual audit sees labels. No audit result enters the gate.
            stats = score(decision,a,b,gold)
            totals, reasons = arms[name]
            reasons.append(decision.reason)
            for i, key in enumerate(FIELDS):
                totals[i] += stats[key]

    for name,g in gates.items():
        end = g.decide(12,None)
        for t in range(12-delay,12):
            g.feedback(t,gold)
        # All local teaching is now complete. Exclude this final exam from utility.
        g.record(12,stages[12]['own'][1])
        g.feedback(12,[j for j in range(8) for _ in range(10)])
        if end.check or end.use or end.reason != 'withdrawn':
            raise ArithmeticError('KM withdrawal failed')
        arms[name][1].append(end.reason)
    return dict(offer=offer,rule=rule,delay=delay,arms=arms)


def run(folder, expected=kl.KK):
    raw = (Path(folder)/'kl.json').read_bytes()
    source = json.loads(raw)
    if (source['schema'] != 'vw-window-1' or type(source['published']) is not int
            or source['published'] != 0 or source['data'] != expected
            or source['fit'] != kl.kd.FIT or raw != kl.jo.wire(source)+b'\n'):
        raise ValueError('incompatible KL archive')
    schools = []
    for school,(seed,side) in zip(source['schools'],product(range(28100,28108),(0,1)),strict=True):
        stages = school['stages']
        if (len(stages) != 13 or type(school['seed']) is not int or type(school['side']) is not int
                or school['seed'] != seed or school['side'] != side):
            raise ValueError('invalid school order')
        episodes = [episode(stages,*args) for args in product(OFFERS,kl.RULES,(0,2))]
        schools.append(dict(seed=seed,side=side,episodes=episodes))
    return dict(schema='vw-retire-1',published=0,kl=kl.jo.digest(raw),schools=schools)


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('usage: pause11km.py KL_DIRECTORY')
    print(kl.jo.wire(run(sys.argv[1])).decode())
