"""Fresh-world replication and disjoint-start diagnostic experiments."""
from itertools import product, islice
import json
import sys
import numpy as np
from life11as import target, labels, probabilities, Head, SEEDS, DEST, require, digest, encode
from repair11at import branch, Pool
from stream11at import routes_of, probes, execute, experiment
from study11at import DATA


def decoder(index):
    first = 96+48*index
    seed = 261211+index
    source = []
    for i in range(first, first+48):
        h = Head()
        for row, y in enumerate(target(i, True)):
            h.observe(row, y)
        source.append(h.probabilities())
    source = np.stack(source).reshape(48,2,4,4)
    origin = Pool(seed)
    origin.expand(24)
    for n in (45,55):
        origin.practice(0,source[:24],n,'replay')
    versions = {}
    for mode in ('raw','scale','ccf1','cycle','anchor','private'):
        state = origin.save()
        private = [origin.weights()]
        for start in (24,36):
            p, info = branch(seed,state,source[:start+12],start,mode)
            state = json.loads(encode(p.save()))
            private.append(p.weights()[start:])
        versions[mode] = np.vstack(private) if mode=='private' else p.weights()
    gold = labels(range(first,first+48), True)
    initial = probabilities(origin.weights()).argmax(-1)==gold[:24]
    results = {}
    for key, w in versions.items():
        hit = probabilities(w).argmax(-1)==gold
        results[key] = [int(hit[:24].sum()),int(hit[24:].sum()),int((initial & ~hit[:24]).sum())]
    return dict(first=first, seed=seed, initial=int(initial.sum()), arms=results)


def disjoint(seed):
    line = json.loads((DEST/f'line{seed}.json').read_text())
    routes = routes_of(line)
    actions = probes(routes)
    short = list(islice((p for n in range(1,len(max(actions,key=len))+1)
                         for p in product(range(3),repeat=n)),len(actions)))
    candidates = dict(direct=[(j,) for j in range(3)], original=routes,
                      generated=actions, enumerated=short)
    rng = np.random.default_rng([seed, 1712])
    logs = {k:[] for k in candidates}
    for _ in range(512):
        a = rng.integers(4, size=(3,4))
        a[:,1] = a[:,0]
        b = a.copy()
        op, x = rng.integers(3), rng.integers(4)
        b[op,x] = (b[op,x]+rng.integers(1,4)) % 4
        options, start = [a,b], int(rng.integers(4))
        tasks = [(p,x) for p in routes for x in range(4) if x != start]
        plans = {k:experiment(options, start, paths, tasks) for k,paths in candidates.items()}
        real = int(rng.integers(2))
        outputs = [[execute(m,p,x) for p,x in tasks] for m in options]
        for k, path in plans.items():
            idx = None if path is None else int(execute(a, path, start) != execute(options[real], path, start))
            pred = [outputs[idx][j] if idx is not None else (u if u==v else None)
                    for j,(u,v) in enumerate(zip(*outputs))]
            correct = sum(u==v for u,v in zip(pred,outputs[real]))
            logs[k].append([correct, pred.count(None), 12-correct-pred.count(None),
                            int(path is not None), len(path or ()), int(idx==1)])
    return dict(seed=seed, seal=digest(logs),
                arms={k:np.sum(v,axis=0).tolist() for k,v in logs.items()})


def main(write=False):
    data = dict(decoder=[decoder(i) for i in range(32)], methods=[disjoint(s) for s in SEEDS])
    path = DATA/'confirm.json'
    if write:
        with path.open('x') as out:
            out.write(encode(data)+'\n')
    else:
        require(json.loads(path.read_text()) == data,'replication changed')
    for section, rows in data.items():
        for k in rows[0]['arms']:
            print(section, k, np.sum([r['arms'][k] for r in rows],axis=0))
    diffs = np.array([np.subtract(r['arms']['ccf1'],r['arms']['scale']) for r in data['decoder']])
    print('joint wins', ((diffs[:,0]>0) & (diffs[:,1]>=0)).sum(),
          'old, new wins', (diffs>0).sum(0)[:2])


if __name__ == '__main__':
    main(sys.argv[1:] == ['--record'])
