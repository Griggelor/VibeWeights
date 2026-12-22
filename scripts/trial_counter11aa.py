"""Controlled conjunction and confirmation-intervention follow-up to 11AA."""
import json
from time import perf_counter
import numpy as np
from lineage11aa import compare, digest, encode, main, memory_kib, protected, require
from trial_method11w import prepare, train
from trial_exceptions11aa import base_predict, labels, make
from vibeweights.exceptions11aa import choose, propose
from vibeweights.counter11aa import fit, confirm, predict

INQUIRIES = ('random', 'boundary')
VARIANTS = ('single_natural', 'single_intervention', 'pair_natural', 'pair_intervention')


def features(base, x):
    # The frozen model's two decisions and auxiliary activation forecast are
    # anonymous inputs, not ground-truth labels or a host-selected rule.
    return np.column_stack((x, base.predict(x[:, :7]), base.auxiliary(x[:, :7])[:, 0]))


def run(seed, folder):
    start = perf_counter()
    with protected(seed, folder) as (live, _, _, _, proof):
        base = train(seed, prepare(seed, live.open.model), 'binary')[1]
        before = encode(base.state()); prefix = f'aa/exception/{seed}/'
        initial = make(prefix+'initial', 'train', 48)
        pool = make(prefix+'pool', 'probe', 512)
        validation = make(prefix+'confirmation', 'stream', 192)
        exam = make(prefix+'exam', 'shift', 512)
        reverse = exam.copy(); reverse[:, 7] = 1-exam[:, 7]
        iy = labels(initial); ib = base_predict(base, initial)
        original = propose(initial, ib, iy)
        choices = {m: choose(pool, original if m == 'boundary' else None,
                             np.random.default_rng([seed, 802]), 32) for m in INQUIRIES}
        registrations = {m: digest(pool[ids].tolist()) for m, ids in choices.items()}
        ey, eb = labels(exam), base_predict(base, exam)
        exceptional = np.array([r[0] >= 45 and r[0] >= r[1] for r in exam])
        results = {}
        for inquiry, ids in choices.items():
            x = np.vstack((initial, pool[ids])); y = np.concatenate((iy, labels(pool[ids])))
            b = base_predict(base, x); fx = features(base, x)
            candidates = {name: fit(fx, b, y, pair) for name, pair in [('single', False), ('pair', True)]}
            rows = {}
            for name, candidate in candidates.items():
                # Identical cases within each natural/intervention comparison;
                # selection depends only on the candidate and unlabeled input.
                vfeatures = features(base, validation)
                boundary = None if candidate is None else candidate['terms'][0]
                vi = choose(vfeatures, boundary, np.random.default_rng([seed, 803]), 32)
                vx = validation[vi].copy(); vy = labels(vx); vb = base_predict(base, vx)
                intervened = vx.copy()
                # Teacher independently assigns balanced nuisance values. Neither
                # its old value nor any answer enters this randomized assignment.
                assignment = np.tile([0., 1.], 16)
                np.random.default_rng([seed, 804]).shuffle(assignment)
                intervened[:, 7] = assignment
                require(np.array_equal(labels(intervened), vy), 'intervention changed answers')
                for condition, v in [('natural', vx), ('intervention', intervened)]:
                    state = confirm(candidate, features(base, v), vb, vy)
                    restored = json.loads(encode(state))
                    require(np.array_equal(predict(state, features(base, exam), eb), predict(restored, features(base, exam), eb)), 'restart')
                    outcomes = {}
                    for setting, xx in [('correlated', exam), ('reversed', reverse)]:
                        pp = predict(state, features(base, xx), eb); ok = pp == ey; prior = eb == ey
                        outcomes[setting] = {k: dict(n=int(sel.sum()), baseline=int((prior & sel).sum()),
                            correct=int((ok & sel).sum()), gained=int((ok & ~prior & sel).sum()),
                            lost=int((~ok & prior & sel).sum())) for k, sel in
                            [('rare', exceptional), ('stable', ~exceptional)]}
                    rows[name+'_'+condition] = dict(candidate=candidate, admitted=state, outcomes=outcomes,
                        confirmation_registration=digest(v.tolist()))
                # Removal of the 32 queried answers recomputes model and its
                # selected confirmation cases, including the intervention.
                wc = fit(features(base, initial), ib, iy, name == 'pair')
                wi = choose(vfeatures, None if wc is None else wc['terms'][0], np.random.default_rng([seed, 803]), 32)
                wx = validation[wi].copy(); wy = labels(wx); wb = base_predict(base, wx)
                for condition in ('natural', 'intervention'):
                    cv = wx.copy()
                    if condition == 'intervention': cv[:, 7] = assignment
                    withdrawn = confirm(wc, features(base, cv), wb, wy)
                    rebuilt = confirm(fit(features(base, initial.copy()), ib.copy(), iy.copy(), name == 'pair'), features(base, cv.copy()), wb.copy(), wy.copy())
                    require(encode(withdrawn) == encode(rebuilt), 'withdrawal')
            results[inquiry] = dict(answers=112, registration=registrations[inquiry], variants=rows)
        require(before == encode(base.state()), 'parent drift')
        proof.update(restart=True, withdrawal=True)
    return dict(seed=seed, results=results, proof=proof), dict(seconds=perf_counter()-start, peak_kib=memory_kib())


def contrasts(rows):
    out = {}
    for inquiry in INQUIRIES:
        for setting in ('correlated', 'reversed'):
            for category in ('rare', 'stable'):
                for a, b in [('pair_natural', 'single_natural'), ('single_intervention', 'single_natural'),
                             ('pair_intervention', 'pair_natural'), ('pair_intervention', 'single_natural')]:
                    key = '/'.join((inquiry, setting, category, a+'-'+b))
                    out[key] = compare(rows, lambda r: r['results'][inquiry]['variants'][a]['outcomes'][setting][category]['correct'] - r['results'][inquiry]['variants'][b]['outcomes'][setting][category]['correct'])
    return out


if __name__ == '__main__':
    main(run, contrasts)
