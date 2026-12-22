"""Twelve endogenous blocks, width-matched controls and causal withdrawal."""
import json
from time import perf_counter

from host11s import bank, batch, clone
from lineage11r import compare, digest, encode, main, memory_kib, protected, require
from materials11r import rows
from panels11s import assess, classic, tests
from trial_questions11s import confirm, feedback, observe, select
from vibeweights.course11r import Model, widen
from vibeweights.development11s import candidate, choices, decide, intervals, loss
from vibeweights.invent11s import Selector

MODES = ('adaptive', 'small', 'full', 'even', 'budget')
BLOCKS = 12


def save(context, net, history, selector, trail):
    blob = encode([context, net.state(), history, selector.state(), trail])
    return blob, digest(blob)


def load(saved, context):
    blob, receipt = saved
    require(digest(blob) == receipt, 'changed learning journal')
    origin, model, records, selector, trail = json.loads(blob)
    require(origin == context, 'wrong parent or policy')
    return (Model.restore(model), [(tuple(x), ok) for x, ok in records],
            Selector.restore(selector), trail)


def study(seed, models, norm, origin, mode, count=0, start=None, omit=False, stop=BLOCKS):
    ctx = [seed, origin, mode, count]
    if start:
        net, history, selector, trail = load(start, ctx)
    else:
        net, history, selector, trail = clone(models[-1], reset=True), [], Selector('gain'), []
        if mode == 'full' and count:
            net = widen(net, [seed, 0, 40], 4*count)
    schedule = intervals(count, BLOCKS) if mode == 'even' else set()
    banned = set()
    require(not omit or len(trail) <= 1, 'dirty checkpoint')
    # Eight previously confirmed Classic cases per block. Reproduce the
    # original batch size to preserve the original sampling quotas and order.
    memory = batch(rows(f'r/{seed}/19', 'classic', 'train', 512), norm)
    for j in range(len(trail), stop):
        key = f's/{seed}/development/{j}'
        selected, features, costs = select(key, 'floor', history, net, models, norm, selector,
                                            banned=banned)
        if omit and j == 1:
            # Drop both answers and their selection features before confirmation.
            banned.update(selected.pop(0))
            features.pop(0)
        confirmed = confirm(selected, 'floor')
        require(not any(x in banned for x, _ in confirmed), 'withdrawn pair reused')
        data = observe(net, history, confirmed, norm)
        old = tuple(v[8*j:8*j+8] for v in memory)
        actions = choices(mode, j, schedule)
        options = {}
        work = 0
        for action in actions:
            options[action], units = candidate(net, models, action, data, old, [seed, j, 40])
            work += units
        check = feedback(seed, 'floor', j+100, norm)
        chosen = decide(options, check)
        winner = options[chosen]
        gain = loss(net, check)-loss(winner, check)
        selector.feedback(features, gain)
        net = winner
        trail.append(dict(action=chosen, width=net.width, work=work, paid=len(confirmed),
                          attempts=costs['attempts'], branches=len(options),
                          receipt=digest(confirmed), gain=gain))
    require(net.width == 32+4*(count if mode == 'full' else
                              sum(r['action'] == 'grow' for r in trail)), 'unexpected width')
    return net, trail, save(ctx, net, history, selector, trail)


def verify(seed, models, norm, origin, final, trail):
    def run(**kwargs):
        return study(seed, models, norm, origin, 'adaptive', **kwargs)
    first = run(stop=1)[2]
    restored = run(start=first)[2]
    require(restored == final, 'restart drift')
    _, after, corrected = run(start=first, omit=True)
    require(corrected == run(omit=True)[2] != final, 'withdrawal drift')
    require(sum(r['paid'] for r in after) == BLOCKS*32-2, 'missing retraction')
    return dict(restart=True, withdrawal=True,
                regenerated=sum(a['receipt'] != b['receipt'] for a, b in zip(after[2:], trail[2:])),
                changes=sum(a['action'] != b['action'] for a, b in zip(after, trail)),
                growth_changes=sum((a['action'] == 'grow') != (b['action'] == 'grow')
                                   for a, b in zip(after, trail)))


def run(seed, folder):
    costs, result = {}, {}
    with protected(seed, folder) as (live, spec, past, history, proof):
        models, norm, lessons = bank(seed, live, spec)
        parent = [m.state() for m in models]
        origin = digest([proof['parent'], lessons])
        count = 0
        candidates = {}
        for mode in MODES:
            t = perf_counter()
            net, trail, final = study(seed, models, norm, origin, mode, count if mode in
                                      ('full', 'even') else 0)
            costs[mode] = perf_counter()-t
            if mode == 'adaptive':
                count = (net.width-32)//4
                t = perf_counter()
                proof.update(verify(seed, models, norm, origin, final, trail))
                costs['rebuild'] = perf_counter()-t
            if mode in ('full', 'even'):
                require(net.width == 32+4*count, 'wrong control width')
            candidates[mode] = net
            result[mode] = dict(actions=[r['action'] for r in trail], width=net.width,
                                **{k: sum(r[k] for r in trail)
                                   for k in ('work', 'attempts', 'paid', 'branches')})
        checks = tests(seed, 'floor', norm, live.pupil.meanings)
        old = classic(seed, norm)
        for mode, net in candidates.items():
            result[mode].update(assess(net, checks, old))
        require(parent == [m.state() for m in models], 'archive changed')
        costs['peak_kib'] = memory_kib()
    return dict(seed=seed, lessons=lessons, proof=proof, arms=result), costs


def contrasts(rows):
    def total(r, mode):
        return sum(r['arms'][mode][k] for k in ('conflict', 'common'))
    return {'adaptive-'+mode: compare(rows, lambda r: total(r, 'adaptive')-total(r, mode))
            for mode in MODES[1:]}


if __name__ == '__main__':
    main(run, contrasts)
