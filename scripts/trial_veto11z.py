"""A retrospective constraint on the learned correction at fixed shared weights."""
from time import perf_counter
import numpy as np
from host11z import bank
from lineage11z import main, compare, protected, require, digest, memory_kib
from trial_dream11v import exams
from trial_retention11x import course, develop, signature
from trial_share11z import prepare
from vibeweights.share11z import cue_features, pair_success


def candidates(router, pool, cue):
    x, y = cue
    loss = np.array([np.mean((m.predict(x)-y)**2) for m in pool])
    z = (cue_features(cue)-router['mean'])/router['scale']
    scores = router['intercept'] + z @ router['weights']
    possible = loss <= np.min(loss)+.005
    return dict(shared=int(np.argmin(loss)), repair=int(np.argmax(scores)),
                veto=int(np.argmax(np.where(possible, scores, -np.inf))))


def run(seed, folder):
    start = perf_counter()
    with protected(seed, folder) as (live, spec, _, _, proof):
        models, norm, _ = bank(seed, live, spec)
        parent = models[-1]
        before = digest(parent.state())
        data = course(seed, norm)
        original = develop(seed, parent, data)
        shared, info, routers, _ = prepare(seed, norm, *original)
        cp = develop(seed, parent, data, stop=3)
        resumed = develop(seed, parent, data, checkpoint=cp)
        require(signature(original) == signature(resumed), 'restart')
        revised = develop(seed, parent, data, checkpoint=cp, omit=4)
        fresh = develop(seed, parent, data, omit=4)
        a, b = prepare(seed, norm, *revised), prepare(seed, norm, *fresh)
        require(signature(revised) == signature(fresh) != signature(original) and a[1] == b[1]
                and all(np.array_equal(a[2]['active'][k], b[2]['active'][k])
                        for k in a[2]['active']), 'withdrawal')
        proof.update(restart=True, withdrawal=True)
        scores = {}
        for w, cue, tests in exams('z/'+str(seed), norm, live.pupil.meanings):
            choices = candidates(routers['active'], shared, cue)
            for kind, (x, y) in tests.items():
                if kind == 'wording':
                    continue
                panel = np.array([pair_success(m, x, y) for m in shared])
                # This upper bound cannot affect any choice.
                best = int(np.argmax(panel.sum(axis=1)))
                scores[w+'/'+kind] = {m: [j, np.packbits(panel[j]).tobytes().hex()]
                                      for m, j in dict(choices, oracle=best).items()}
        require(before == digest(parent.state()), 'prior changed')
    return dict(seed=seed, proof=proof, weight_bytes=info['parameter_bytes'], scores=scores), dict(
        seconds=perf_counter()-start, peak_kib=memory_kib())


def contrasts(rows):
    def score(row, mode):
        return sum(int(row['scores'][w+'/separate'][mode][1], 16).bit_count()
                   for w in ('floor', 'mirror'))
    return {f'veto-{m}': compare(rows, lambda r: score(r, 'veto')-score(r, m))
            for m in ('repair', 'shared', 'oracle')}


if __name__ == '__main__':
    main(run, contrasts)
