"""Reassess a source under an unannounced change, at the same EV cost."""
from argparse import ArgumentParser
import json
from pathlib import Path
from statistics import mean, pstdev

if __package__:
    from . import value11ev as ev
else:
    import value11ev as ev

SEEDS = range(160,176)
GROUPS = ('stable','swap','recover')
ARMS = ('ratio','joint','no_channel','decay','window')


NEW = (range(200,216), GROUPS + ('collapse',), ('ratio','decay','shared','separate'))
BASE = (SEEDS,GROUPS,ARMS)


def purchases(row):
    # Diagnostic only, after training and detached exam. Neither reliability
    # nor the point at which the teachers swap is exposed to the selector.
    seed = row['seed']
    former = ev.ep.source(seed,0,14).choice(ev.TEACHERS)
    other, = set(ev.TEACHERS) - {former}
    by_source = {t:[] for t in (former,other)}
    for turn, (_, keys) in enumerate(row['turns']):
        prices = ev.quotes(seed,turn)
        for t, counts in by_source.items():
            counts.append(sum(prices[tuple(k)][0]==t for k in keys))
    after = by_source[other][ev.ep.BURN:]
    return dict(former=by_source[former], other=by_source[other],
                wait=next((i for i,n in enumerate(after) if n),None))


def evaluate(root,host,adaptive=False):
    seeds, profiles, policies = NEW if adaptive else BASE
    import coverage11ef4 as cover
    model = cover.ef.recipient(host).model
    data = json.loads((root/'trained.json').read_bytes())
    if set(data)!=set(profiles) or any(set(g)!=set(policies) for g in data.values()):
        raise ValueError('incomplete controls')
    groups = {}
    for g in profiles:
        groups[g] = {}
        for arm in policies:
            runs = []
            for i, (seed, row) in enumerate(zip(seeds,data[g][arm],strict=True)):
                if row['turns'][:ev.ep.BURN] != data['stable'][arm][i]['turns'][:ev.ep.BURN]:
                    raise ArithmeticError('future change visible to training')
                r = ev.evaluate_one(root,g,arm,seed,row,model,event_seed=seeds.start)
                r.update(purchases(row))
                if sum(r['former']+r['other']) != r['early_bought']+r['bought']:
                    raise ArithmeticError('unassigned source')
                runs.append(r)
            stats = {k:mean(r[k] for r in runs) for k in
                     ('net','right','wrong','open','spent','bought','errors')}
            values = [r['net'] for r in runs]
            groups[g][arm] = dict(stats, sd=pstdev(values),low=min(values),high=max(values),
                                  missed=sum(r['wait'] is None for r in runs),runs=runs)
        print(g, {a:v['net'] for a,v in groups[g].items()}, flush=True)
    if adaptive:
        first = ('stable','swap')
        controls = ('ratio','decay')
        average = {a:mean(groups[g][a]['net'] for g in first) for a in policies}
        return dict(schema='vw-ev3-1',published=0,budget=ev.LIMIT,seeds=list(seeds),groups=groups,
                    mean=average, passed=average['shared']>max(average[a] for a in controls),
                    guard=all(groups[g]['shared']['net']>=max(groups[g][a]['net'] for a in controls)
                              for g in first))
    def gain(g):
        return groups[g]['decay']['net']-max(groups[g][a]['net'] for a in ('ratio','window'))
    return dict(schema='vw-ev2-1',published=0,budget=ev.LIMIT,seeds=list(SEEDS),groups=groups,
                wins_swap=gain('swap')>0,stable_guard=gain('stable')>=0)


if __name__ == '__main__':
    p = ArgumentParser(description=__doc__)
    p.add_argument('stage', choices=('train','run','replay'))
    p.add_argument('--out',required=True,type=Path)
    p.add_argument('--host',type=Path)
    p.add_argument('--adaptive', action='store_true',help='run the separate EV3 trial')
    args = p.parse_args()
    if args.stage=='train':
        ev.train(args.out,*(NEW if args.adaptive else BASE))
    else:
        raw = ev.ep.encode(evaluate(args.out,args.host,args.adaptive))+b'\n'
        path = args.out/'restore.json'
        if args.stage=='run':
            with path.open('xb') as f:
                f.write(raw)
        elif path.read_bytes()!=raw:
            raise ArithmeticError('changed evaluation')
        print(ev.ep.pin(raw))
