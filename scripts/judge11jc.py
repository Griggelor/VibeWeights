"""Paired, frozen comparisons. No test label enters a learner."""
from io import BytesIO
from pathlib import Path
import json
import sys
import numpy as np
from vibeweights import judge11jc as jc
from vibeweights.specialists11gh import pin, wire
if __package__:
    from . import orient11ja as previous
else:
    import orient11ja as previous

ink = previous.ink
lab = previous.lab
HERE = ink.ARCHIVE / 'judge11jc'
FIT = 'a046ba912e5aed705e0a89ed54d7e2eea1fdeb1b3a61798aa484ab95c9fe68d5'


def frozen():
    raw = (ink.ARCHIVE / 'source11is/ja.json').read_bytes()
    if pin(raw) != FIT:
        raise ValueError('changed JA model')
    return tuple(json.loads(raw)['beta'])


def images(path, lo, hi):
    if path is None:
        return ink.load(None)
    raw = Path(path).read_bytes()
    if pin(raw) != ink.MNIST:
        raise ValueError('different AV data')
    if type(lo) is not int or type(hi) is not int or not 300 <= lo < hi:
        raise ValueError('outside reserved panels')
    with np.load(BytesIO(raw), allow_pickle=False) as data:
        x, y, exam, labels = (data[k].astype(np.int64)
                              for k in ('trainx', 'trainy', 't10kx', 't10ky'))
    selected = sorted(i for k in range(10) for i in np.flatnonzero(labels == k)[lo:hi])
    if len(selected) != (hi-lo)*10:
        raise ValueError('incomplete test panel')
    return x.reshape(-1,196), y, exam[selected].reshape(-1,196), labels[selected]


def score(truth, ballots, broken, rows, rare=None):
    """First arm vs each paired alternative. Class reversal breaks ties the other way."""
    marks = []
    baseline = lab.vote(ballots[0])[0] == truth
    for votes, weights in zip(ballots, rows, strict=True):
        pred = lab.vote(votes)[0]
        right = pred == truth
        # Lexicographic pair order is not mirrored by reversing the columns.
        # Build the opposite ordering explicitly instead.
        rev = [lab.PAIRS.index((9-b,9-a)) for a,b in lab.PAIRS]
        reverse = 9-lab.vote(1-votes[:,rev])[0]
        marks.append((*ink.results(truth, votes, broken), int(sum(reverse == truth)),
                      int(np.count_nonzero(baseline & ~right)), int(np.count_nonzero(right & ~baseline)),
                      sum(not any(w) for w in weights),
                      None if rare is None else int(np.count_nonzero(right & (truth == rare)))))
    return marks


def school(seed, data, beta):
    x, y, exam, truth = data
    ids, _, prepared = previous.school(seed, x, y, 1000 if len(y) == 60000 else 0)
    origins = [item[0] for item in prepared]
    own = [lab.ridge(first + visits) for _,first,visits,_ in prepared]
    cache = {}
    for mode in range(4):
        broken, layers = [], []
        for j, (_, first, visits, _) in enumerate(prepared):
            offers, changed = previous.perturb(seed, j, mode, prepared)
            key = (j,offers)
            if key not in cache:
                record = previous.capture(own[j], first + visits, offers)
                output = jc.comparison(record, beta)
                if output[0] != record.combine(record.weights(beta),False) or output[1] != record.compile(beta):
                    raise ArithmeticError('JA compatibility')
                cache[key] = output
                if mode == 0:
                    if jc.comparison(previous.capture(own[j],first + visits,offers[::-1]),beta) != output:
                        raise ArithmeticError('order changed answers')
                    if set(jc.comparison(record.without('1').without('0'),beta)) != {output[-1]}:
                        raise ArithmeticError('stale local knowledge')
            if changed:
                broken.append(j)
            layers.append(cache[key])
        if mode == 0:
            clean = layers
        if any(layer != clean[j] for j, layer in enumerate(layers) if j not in broken):
            raise ArithmeticError('changed unaffected pair')
        heads = tuple(zip(*layers, strict=True))
        votes = ink.deploy(heads, origins, exam)
        yield seed, mode, pin(wire(ids)), pin(wire(heads)), score(truth,votes,broken,heads)


def run(path=None):
    beta = frozen()
    panels = [(27552,300,400),(27560,400,500)] if path is not None else [(27552,0,0)]
    rows = []
    for start, lo, hi in panels:
        data = images(path,lo,hi)
        for seed in range(start,start+8):
            rows.extend(school(seed,data,beta))
    return dict(schema='vw-judge-1', published=0, fit=FIT, panels=panels, arms=jc.ARMS,
                dataset='uci' if path is None else 'mnist',size=len(data[3]),rows=rows)


if __name__ == '__main__':
    if len(sys.argv)>2:
        raise SystemExit('usage: judge11jc.py [digits.npz]')
    print(wire(run(*sys.argv[1:])).decode())
