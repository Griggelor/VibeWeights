"""Use the same random draws in two deployment settings. No new training."""
from random import Random

from vibeweights.assess11fa import encode
from vibeweights.retarget11gb import decide
if __package__:
    from . import reallocate11fy as fy
else:
    import reallocate11fy as fy

fr = fy.fr
ARMS = ('gated','simple','predict','periods','list')
VIEWS = ('reverse','retain')
STARTS = range(672,704)


def run(seeds=STARTS):
    models,predictors = fr.fit.load(),fy.load()
    starts = {v:[] for v in VIEWS}
    for seed in seeds:
        order = list(fr.KINDS)*4
        Random('FR-order-'+str(seed)).shuffle(order)
        for v in VIEWS:
            starts[v].append(dict(seed=seed,arms={a:[0]*len(fr.FIELDS) for a in ARMS},switches=0))
        for i,g in enumerate(fr.fa.TEACHING):
            parent,state,_ = fr.fa.history(g,seed)
            for k,profile in enumerate(fr.fa.PROFILES):
                j = 4*i+k
                arrival = Random(f'FY-new-{seed}-{j}').randint(6,14)
                paired = None
                for view in VIEWS:
                    _,stream = fr.stream(seed,j,order[j],reverse_role=view=='reverse')
                    trace = []
                    def choose(*args):
                        current.append(args[1].since>0)
                        return decide(*args)
                    current = []
                    rows,left = fy.episode(models,predictors,seed,g,profile,parent,state,stream,
                                           arrival,selector=choose,names=ARMS,trace=trace)
                    check = trace[0],trace[1][0],trace[1][1]['list'],left
                    if paired is not None and check!=paired:
                        raise ArithmeticError('mismatched initial purchase or list')
                    paired = check
                    switched, = current
                    source = 'predict' if switched else 'list'
                    if rows['gated']!=rows[source] or rows['simple']!=rows['periods' if switched else 'list']:
                        raise ArithmeticError('wrong serving path')
                    entry = starts[view][-1]
                    entry['switches'] += switched
                    for a,row in rows.items():
                        for m,n in enumerate(row):
                            entry['arms'][a][m] += n
    comparisons = {v:fr.comparisons(series,ARMS) for v,series in starts.items()}
    passed = all(d>0 and trim>0 and wins>losses for by_arm in comparisons.values()
                 for d,trim,wins,losses in by_arm.values())
    return dict(schema='vw-gb-1',published=0,forecast=fy.DIGEST,fields=fr.FIELDS,starts=starts,
                comparisons=comparisons,passed=passed)


if __name__ == '__main__':
    print(encode(run()).decode())
