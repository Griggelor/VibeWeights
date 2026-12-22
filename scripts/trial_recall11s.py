"""Fresh matched intervention on archive access after PT11S main findings."""
from collections import Counter
from time import perf_counter

from host11s import bank, batch, clone
from lineage11r import compare, digest, main, memory_kib, protected, require
from materials11r import ORDER, rows
from panels11s import assess, classic, teach, tests
from trial_questions11s import confirm, feedback, observe, select
from vibeweights.development11s import OPTIONS, candidate, decide, loss
from vibeweights.invent11s import Selector

MODES = ('all', 'no_return', 'no_bounce', 'frozen')
SUBJECTS = ('floor', 'reverse')


def common(seed, w, models, norm):
    """The neutral questioner never receives the comparison arms' results."""
    net = clone(models[-1], reset=True)
    history, selector, transcript = [], Selector('gain'), []
    memory = batch(rows(f'r/{seed}/19', 'classic', 'train', 512), norm)
    costs = Counter()
    for j in range(12):
        chosen, features, cost = select(f'matched/{seed}/{w}/{j}', w, history, net, models,
                                        norm, selector)
        costs.update(cost)
        confirmed = confirm(chosen, w)
        data = observe(net, history, confirmed, norm)
        previous = clone(net)
        for _ in range(2):
            teach(net, data, lr=.001, pair=0.)
        check = feedback(f'matched/{seed}', w, j, norm)
        selector.feedback(features, loss(previous, check)-loss(net, check))
        old = tuple(v[8*j:8*j+8] for v in memory)
        transcript.append((data, old, check))
    require(len(history) == 384, 'unequal teaching budget')
    return transcript, dict(costs, transcript=digest(history))


def study(seed, models, mode, transcript):
    ids = [i for i, subject in enumerate(ORDER) if subject != 'bounce' or mode != 'no_bounce']
    archive = [models[i] for i in ids]
    net = clone(models[-1], reset=True)
    track = []
    work = 0
    for j, (data, old, check) in enumerate(transcript):
        if mode == 'frozen':
            k = min(ids, key=lambda i: loss(models[i], data))
            net = models[k]
            track.append(k)
            continue
        options = {}
        for a in OPTIONS:
            if a == 'return' and mode == 'no_return':
                a = 'gentle'
            options[a], units = candidate(net, archive, a, data, old, [seed, j, 41])
            work += units
        action = decide(options, check)
        net = options[action]
        if action == 'return':
            track.append(min(ids, key=lambda i: loss(models[i], data)))
        else:
            track.append(-1)
    return net, dict(work=work, track=track)


def run(seed, folder):
    costs, result = Counter(), {}
    with protected(seed, folder) as (live, spec, past, history, proof):
        models, norm, lessons = bank(seed, live, spec)
        parent = [m.state() for m in models]
        old = classic(f'matched/{seed}', norm)
        for w in SUBJECTS:
            t = perf_counter()
            transcript, recorded = common(seed, w, models, norm)
            costs['questioner'] += perf_counter()-t
            arms = {}
            for mode in MODES:
                t = perf_counter()
                net, counts = study(seed, models, mode, transcript)
                costs[mode] += perf_counter()-t
                arms[mode] = net, counts
            checks = tests(f'matched/{seed}', w, norm, live.pupil.meanings)
            results = {m: dict(**c, **assess(net, checks, old)) for m, (net, c) in arms.items()}
            result[w] = dict(arms=results, questions=recorded)
        require(parent == [m.state() for m in models], 'archive changed')
        costs['peak_kib'] = memory_kib()
    return dict(seed=seed, lessons=lessons, proof=proof, worlds=result), costs


def contrasts(rows):
    def total(r, w, mode):
        return sum(r['worlds'][w]['arms'][mode][k] for k in ('conflict', 'common'))
    return {w+'-all-'+m: compare(rows, lambda r: total(r, w, 'all')-total(r, w, m))
            for w in SUBJECTS for m in MODES[1:]}


if __name__ == '__main__':
    main(run, contrasts)
