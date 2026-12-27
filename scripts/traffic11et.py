"""Chronological routing-only demand study. Extends the blinded EP evaluator."""
import argparse
import json
from pathlib import Path
from statistics import mean, pstdev

if __package__:
    from . import utility11ep as ep
else:
    import utility11ep as ep
from vibeweights.demand11eo import Workshop
from vibeweights.experts11el import Council
from vibeweights.traffic11et import Traffic


SEEDS = range(80, 96)
GROUPS = ('stable', 'shift', 'rotate', 'flat')
ARMS = Traffic.MODES+('credit','need','random')


def series(root, regime, seed, policy):
    if policy not in Traffic.MODES:
        return ep.train_one(root, regime, seed, policy)
    branch = ep.initial()
    monitor = Traffic(branch, policy)
    pins, trace = [], []
    for turn in range(ep.TURNS):
        if turn == ep.BURN:
            raw = branch.council.pack()
            branch = Workshop(Council.unpack(raw, ep.pin(raw)))
            saved = monitor.pack()
            monitor = Traffic.unpack(saved, ep.pin(saved), branch)
        branch, issued = ep.teach_epoch(branch, None, policy, seed, turn, traffic=monitor)
        trace.append(sorted(issued))
        # Retrospective requests. Only plain contexts cross the interface.
        visits = ('einsatz '+ep.ROOTS[w] for w, _ in ep.stream(seed, turn, regime, 5))
        if monitor.observe(branch, ep.SCOPE, turn, visits):
            raise ArithmeticError('unexpected unresolved context')
        if turn >= ep.BURN:
            raw = branch.council.pack()
            path = root/ep.pin(raw)
            if not path.exists():
                with path.open('xb') as f:
                    f.write(raw)
            pins.append(ep.pin(raw))
    raw = monitor.pack()
    row = dict(models=pins, choices=ep.pin(ep.encode(trace)), credit=ep.pin(raw),
               reviews={}, pending=0, credit_bytes=len(raw))
    return dict(row, binding=ep.pin(ep.encode([regime, seed, policy, row])))


def train(root):
    root.mkdir(exist_ok=False)
    data = {}
    for g in GROUPS:
        data[g] = {}
        for arm in ARMS:
            data[g][arm] = [series(root, g, i, arm) for i in SEEDS]
            print('trained', g, arm, flush=True)
    (root/'trained.json').write_bytes(ep.encode(data))


def assess(root, host):
    import coverage11ef4 as cover
    model = cover.ef.recipient(host).model
    data = json.loads((root/'trained.json').read_bytes())
    if set(data) != set(GROUPS) or any(set(g) != set(ARMS) for g in data.values()):
        raise ValueError('incomplete experiment')
    summary = {}
    for g in GROUPS:
        stats = {}
        for arm in ARMS:
            rows = [ep.evaluate_one(root, r, g, i, model, arm)
                    for i, r in zip(SEEDS, data[g][arm], strict=True)]
            values = [r['right'] for r in rows]
            safe = all(not (r['wrong'] or r['unexpected']) and r['old'] == 40 for r in rows)
            stats[arm] = dict(mean=mean(values), sd=pstdev(values), low=min(values),
                              high=max(values), safe=safe, runs=rows)
        summary[g] = dict(arms=stats)
        print(g, {a:stats[a]['mean'] for a in ARMS})
    averages = {a:mean(summary[g]['arms'][a]['mean'] for g in GROUPS if g != 'flat')
                for a in ARMS}
    passed = (all(summary[g]['arms']['periods']['safe'] for g in GROUPS) and
              all(averages['periods'] > averages[k] for k in ('latest','total','decay')))
    return dict(schema='vw-et-1', published=0, groups=summary, averages=averages,
                seeds=list(SEEDS), passed=passed, visits_per_monitor=ep.TURNS*32)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('stage', choices=('train','run','replay'))
    p.add_argument('--out', required=True, type=Path)
    p.add_argument('--host', type=Path)
    args = p.parse_args()
    if args.stage == 'train':
        train(args.out)
    else:
        raw = ep.encode(assess(args.out, args.host))+b'\n'
        dest = args.out/'traffic.json'
        if args.stage == 'run':
            with dest.open('xb') as f:
                f.write(raw)
        elif dest.read_bytes() != raw:
            raise ArithmeticError('changed evaluation')
        print(ep.pin(raw))
