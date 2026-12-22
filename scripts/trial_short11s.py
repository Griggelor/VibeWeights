"""Changing the number of examples, learning rate and optimizer history separately."""
from time import perf_counter

from host11s import bank, batch, clone, _reference
from lineage11r import SEEDS, compare, main, memory_kib, protected, require
from materials11r import ORDER, rows
from panels11s import HELD, WORLDS, assess, classic, score, teach, tests

ARMS = ('repeat', 'vary', 'slow_repeat', 'slow_vary', 'carry')


def exam(net, checks, old):
    result = assess(net, checks, old)
    return [result[k] for k in ('conflict', 'common', 'old')]


def study(seed, w, parent, norm, checks, old, interruption, held):
    # First batch and historical check match PT11R exactly.
    data = [batch(rows(f'r/{seed}/{w}/train' if i == 0 else f's/{seed}/{w}/new/{i}',
                       w, 'train', 16), norm) for i in range(10)]
    previous = batch(rows(f'r/{seed}/{w}/shift', w, 'shift', 128), norm)
    out = {}
    for mode in ARMS:
        net = clone(parent, reset=mode != 'carry')
        lr = .0005 if mode.startswith('slow') else .004
        repeated = mode.endswith('repeat')
        result = dict(confirmed=32 if repeated else 256)
        for i in range(8):
            teach(net, data[0 if repeated else i], lr)
            if i in (0, 3):
                result[str(i+1)] = exam(net, checks, old)
        result['8'] = assess(net, checks, old)
        if w in ('reverse', 'floor'):
            result['unseen'] = score(net, held['double' if w == 'reverse' else 'mirror'])
            if mode == 'repeat':
                from host11s import hits
                actual = [int(hits(n, previous).reshape(-1, 2).all(axis=1).sum())
                          for n in (parent, net)]
                ref = _reference()[SEEDS.index(seed)]['arms']['pair']['unseen'][w+'_warm']
                require(actual == ref, 'PT11R short update not reproduced')
                result['historical'] = actual
        # Identical interruption and re-entry for all branches.
        for other in interruption:
            teach(net, other, .004)
        result['pause'] = exam(net, checks, old)
        for new in data[8:]:
            teach(net, new, .0005)
        result['return'] = exam(net, checks, old)
        out[mode] = result
    return dict(start=assess(parent, checks, old), arms=out)


def run(seed, folder):
    t = perf_counter()
    with protected(seed, folder) as (live, spec, past, history, proof):
        models, norm, lessons = bank(seed, live, spec)
        parent = models[-1]
        saved = parent.state()
        old = classic(seed, norm)
        interruption = [batch(rows(f's/{seed}/pause/{i}', 'classic', 'train', 16), norm)
                        for i in range(4)]
        panels = {w: tests(seed, w, norm, live.pupil.meanings) for w in WORLDS+HELD+('anchor',)}
        before = {w: score(parent, panels[w]) for w in HELD+('anchor',)}
        anchor = max(i for i, w in enumerate(ORDER) if w == 'anchor')
        before['recalled_anchor'] = score(models[anchor], panels['anchor'])
        work = perf_counter()
        worlds = {w: study(seed, w, parent, norm, panels[w], old, interruption, panels)
                  for w in WORLDS}
        require(saved == parent.state(), 'parent changed')
    return dict(seed=seed, proof=proof, lessons=lessons, worlds=worlds, held=before), dict(
        setup=work-t, study=perf_counter()-work, peak_kib=memory_kib())


def contrasts(rows):
    def total(r, mode):
        return sum(r['worlds'][w]['arms'][mode]['8'][k] for w in WORLDS[:2]
                   for k in ('conflict', 'common'))
    return {a+'-'+b: compare(rows, lambda r: total(r, a)-total(r, b)) for a, b in
            [('vary', 'repeat'), ('slow_vary', 'slow_repeat'), ('slow_repeat', 'repeat'),
             ('slow_vary', 'vary'), ('carry', 'vary')]}


if __name__ == '__main__':
    main(run, contrasts)
