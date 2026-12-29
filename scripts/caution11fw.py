"""A higher release threshold on the original FS purchases, with no new calls."""
from random import Random

from vibeweights.caution11fw import decisions
from vibeweights.sources11fs import calibrate
from vibeweights.assess11fa import encode

if __package__:
    from . import sources11fs as fs
else:
    import sources11fs as fs

SEEDS = range(640, 672)
EXTRA = ('strict','disputed')


def guarded(inputs, names, history):
    model = calibrate(history['value'], names)
    scores = fs.batch(inputs, names, history)
    for arm in EXTRA:
        scores[arm] = [0,0,0,0,0,0]
    checked = [0,0,0,0,0,0]
    for offer, truth, uses, paid, reply in history['value'][-1]:
        estimate = model(offer)
        base = estimate.margin(reply) >= 0
        pair = decisions(estimate, offer, reply)
        if not base and any(pair):
            raise ArithmeticError('new approval')
        for score, yes in zip((checked, scores['strict'], scores['disputed']), (base, *pair)):
            score[int(not truth) if yes else 2] += uses
            if paid:
                score[3] += offer.price
                score[4] += 1
                score[5] += reply is None
    if checked != scores['value'] or any(scores[k][3:] != checked[3:] for k in EXTRA):
        raise ArithmeticError('different purchases or actions')
    return scores


def summarize(series):
    result = fs.summarize(series)
    result['fs_passed'] = result.pop('passed')
    totals = result['totals']
    net = result['net']
    for k in EXTRA:
        totals[k] = [sum(col) for col in zip(*(row[k] for row in series))]
        right, wrong, _, price, *_ = totals[k]
        net[k] = right - 4*wrong - price
    diff = {}
    for arm in fs.ARMS + ('disputed',):
        delta = []
        for row in series:
            p, q = row['strict'], row[arm]
            delta.append(p[0]-q[0] - 4*(p[1]-q[1]) - p[3]+q[3])
        diff[arm] = [sum(delta),sum(sorted(delta)[:-2]),sum(d>0 for d in delta),
                     sum(d<0 for d in delta),min(delta),max(delta)]
    result['strict_differences'] = diff
    result['passed'] = (totals['strict'][1] < totals['value'][1]
                        and totals['strict'][1] <= totals['conflict'][1]
                        and net['strict'] >= net['value']
                        and all(net['strict'] > net[k] for k in fs.ARMS[1:5]))
    return result


def run(seeds=SEEDS):
    history = {s:{'value':[], 'conflict':[]} for s in ('fixed', 'rename')}
    series = {s:[] for s in history}
    quality, identity = Random('fw-quality'), Random('fw-identity')
    weak = epoch = 0
    rows = []
    for seed in seeds:
        weak ^= quality.random() < .23
        epoch += int(identity.random() < .16)
        inputs, cases = fs.examples(seed,weak)
        frozen = {p.pack() for p,*_ in inputs}
        for s in series:
            second = f'new{epoch}' if s=='rename' and epoch else 'second'
            series[s].append(guarded(inputs, ('first',second), history[s]))
        if any(p.pack() not in frozen for p,*_ in inputs):
            raise ArithmeticError('changed council')
        rows.append([seed,weak,epoch,cases])
    summary = {k:summarize(v) for k,v in series.items()}
    return dict(schema='vw-fw-1', published=0, rows=rows, series=series, summary=summary,
                passed=all(v['passed'] for v in summary.values()))


if __name__ == '__main__':
    print(encode(run()).decode())
