"""Equal-budget inquiry and independently confirmed private exceptions."""
import json
from random import Random
from time import perf_counter
import numpy as np
from lineage11aa import compare, digest, encode, main, memory_kib, protected, require
from tasks11r import _sample, _translated, partition
from tasks11s import truth
from trial_method11w import prepare, train
from vibeweights.exceptions11aa import choose, confirm, mask, predict, propose

MODES = ('random', 'boundary')


def make(seed, part, n):
    rng = Random(seed); out = []; seen = set()
    while len(out) < n:
        raw = _sample(rng)
        if partition(raw) != part or raw in seen:
            continue
        seen.add(raw)
        # Host-only nuisance correlates with the exception's region, not its label.
        shift = rng.randrange(25, 51) if rng.random() < .20 else rng.randrange(0, 11)
        row = _translated(raw, shift)
        nuisance = int(row[0] >= 45)
        out.append(list(row) + [nuisance])
    return np.asarray(out, float)


def labels(x):
    result = []
    for row in x:
        v = tuple(map(int, row[:7])); floor, active = truth(v, 'floor')
        result.append(floor ^ int(active and v[0] >= 45))
    return np.asarray(result, int)


def base_predict(base, x):
    return (base.predict(x[:, :7])[:, 0] >= .5).astype(int)


def run(seed, folder):
    start = perf_counter()
    with protected(seed, folder) as (live, _, _, _, proof):
        base = train(seed, prepare(seed, live.open.model), 'binary')[1]
        before = encode(base.state())
        prefix = f'aa/exception/{seed}/'
        initial = make(prefix+'initial', 'train', 48)
        pool = make(prefix+'pool', 'probe', 512)
        validation = make(prefix+'confirmation', 'stream', 192)
        exam = make(prefix+'exam', 'shift', 512)
        # Same underlying cases, perturb only a spurious observable.
        reversed_exam = exam.copy(); reversed_exam[:, 7] = 1-exam[:, 7]
        common_y = labels(initial); common_b = base_predict(base, initial)
        tentative = propose(initial, common_b, common_y)
        init_digest = digest([initial.tolist(), common_y.tolist()])
        choices = {}
        for mode in MODES:
            rng = np.random.default_rng([seed, 802])
            ids = choose(pool, tentative if mode == 'boundary' else None, rng, 32)
            require(len(ids) == len(set(ids)) == 32, 'invalid questions')
            choices[mode] = ids
        # All registrations precede answers to the new questions.
        registrations = {m: digest(pool[ids].tolist()) for m, ids in choices.items()}
        eval_y, eval_b = labels(exam), base_predict(base, exam)
        exception = np.array([bool(int(r[0]) >= 45 and r[0] >= r[1]) for r in exam])
        results = {}
        for mode, ids in choices.items():
            asked = pool[ids]; answers = labels(asked)
            x = np.vstack((initial, asked)); y = np.concatenate((common_y, answers))
            b = base_predict(base, x)
            candidate = propose(x, b, y)
            # Select confirmations from a different partition, balanced by the
            # proposed rule's side using features only; labels arrive afterwards.
            vrng = np.random.default_rng([seed, 803])
            vi = choose(validation, candidate, vrng, 32)
            vx = validation[vi]; vy = labels(vx); vb = base_predict(base, vx)
            state = confirm(candidate, vx, vb, vy)
            restored = json.loads(encode(state))
            require(np.array_equal(predict(state, exam, eval_b), predict(restored, exam, eval_b)), 'restart')
            # Source withdrawal removes both its training and its confirmation;
            # recompute candidate, questions and confirmation from retained data.
            withdraw_candidate = propose(initial, common_b, common_y)
            wi = choose(validation, withdraw_candidate, np.random.default_rng([seed, 803]), 32)
            wx = validation[wi]
            withdrawn = confirm(withdraw_candidate, wx, base_predict(base, wx), labels(wx))
            clean_candidate = propose(initial.copy(), common_b.copy(), common_y.copy())
            ci = choose(validation.copy(), clean_candidate, np.random.default_rng([seed, 803]), 32)
            cx = validation[ci]
            clean = confirm(clean_candidate, cx, base_predict(base, cx), labels(cx))
            require(encode(withdrawn) == encode(clean), 'withdrawal')
            outcomes = {}
            for name, xx in [('correlated', exam), ('reversed', reversed_exam)]:
                pred = predict(state, xx, eval_b); ok = pred == eval_y; prior = eval_b == eval_y
                outcomes[name] = {k: dict(n=int(sel.sum()), baseline=int((prior & sel).sum()),
                    correct=int((ok & sel).sum()), gained=int((ok & ~prior & sel).sum()),
                    lost=int((~ok & prior & sel).sum())) for k, sel in
                    [('rare', exception), ('stable', ~exception)]}
            results[mode] = dict(registration=registrations[mode], confirmation_registration=digest(vx.tolist()),
                answers=112, initial_errors=int((common_b != common_y).sum()),
                tentative=tentative, candidate=candidate, admitted=state, outcomes=outcomes)
        require(encode(base.state()) == before, 'parent drift')
        proof.update(restart=True, withdrawal=True)
    return dict(seed=seed, initial=init_digest, results=results, proof=proof), dict(seconds=perf_counter()-start, peak_kib=memory_kib())


def contrasts(rows):
    out = {}
    for setting in ('correlated', 'reversed'):
        for kind in ('rare', 'stable'):
            out[setting+'/'+kind+'/boundary-random'] = compare(rows, lambda r:
                r['results']['boundary']['outcomes'][setting][kind]['correct'] -
                r['results']['random']['outcomes'][setting][kind]['correct'])
            for mode in MODES:
                out[setting+'/'+kind+'/'+mode+'-base'] = compare(rows, lambda r:
                    r['results'][mode]['outcomes'][setting][kind]['correct'] -
                    r['results'][mode]['outcomes'][setting][kind]['baseline'])
    return out


if __name__ == '__main__':
    main(run, contrasts)
