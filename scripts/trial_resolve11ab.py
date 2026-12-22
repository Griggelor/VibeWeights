"""A third question for conflicting return evidence, with paired controls."""
import json
from time import perf_counter
import numpy as np
from lineage11ab import compare, digest, encode, main, memory_kib, protected, require
from trial_method11w import prepare, train, sample
from trial_collision11y import labels
from vibeweights.switch11ab import decide
from vibeweights.resolve11ab import plan

WORLDS = ('floor', 'mirror')
ERRORS = ('none', 'first', 'second', 'third')
METHODS = ('adaptive', 'random', 'always', 'error')
EPISODES = 16


def run(seed, folder):
    start = perf_counter()
    with protected(seed, folder) as (live, _, _, _, proof):
        base = train(seed, prepare(seed, live.open.model), 'binary')[1]
        before = digest(base.state())
        results = {f'{c}/{e}': {m: dict(correct=0, application=0, switches=0,
                     false_switches=0, missed_switches=0, answers=0, third=0,
                     effective_corruptions=0) for m in METHODS}
                   for c in ('stable', 'changed') for e in ERRORS}
        registrations = []; withdrawals = []
        for i in range(EPISODES):
            prior_world = (seed+i) % 2
            old = np.asarray(sample(f'ab/switch/{seed}/{i}/old', 'train', 32), float)
            fresh = np.asarray(sample(f'ab/switch/{seed}/{i}/new', 'probe', 32), float)
            exam = np.asarray(sample(f'ab/switch/{seed}/{i}/exam', 'boundary', 64), float)
            pause = np.asarray(sample(f'ab/switch/{seed}/{i}/pause', 'train', 128), float)
            op, fp, ep, pp = [np.clip(base.predict(x)[:, :2], 0, 1) for x in (old, fresh, exam, pause)]
            oy = [labels(old, w)[:, 0] for w in WORLDS]
            fy = [labels(fresh, w)[:, 0] for w in WORLDS]
            ey = [labels(exam, w)[:, 0] for w in WORLDS]
            py = [labels(pause, w)[:, 0] for w in WORLDS]
            memory = {'return': ((op-oy[prior_world][:, None])**2).sum(axis=0).tolist()}
            for j in range(128):
                context = 'other'+str(j % 4); world = (j % 4 + seed) % 2
                losses = memory.setdefault(context, [0., 0.])
                for k in (0, 1): losses[k] += float((pp[j, k] - py[world][j])**2)
            prior = int(np.argmin(memory['return']))
            rng = np.random.default_rng([seed, 14127, i])
            random_index = int(rng.integers(32))
            for changed in (0, 1):
                world = prior_world ^ changed
                for error, pos in zip(ERRORS, (None, 0, 1, 2)):
                    arms = {m: plan(prior, fp, op, fy[world], oy[world], pos,
                                    policy=m, random_index=random_index)
                            for m in ('adaptive', 'random', 'always')}
                    # Error comparator observes the exact same questions and
                    # responses as adaptive, including its answer budget.
                    arms['error'] = dict(arms['adaptive'])
                    arms['error']['choice'] = decide(prior, arms['adaptive']['predictions'],
                                                    arms['adaptive']['answers'], 'error')
                    require(len(arms['adaptive']['journal']) == len(arms['random']['journal']), 'unequal adaptive budget')
                    clean = plan(prior, fp, op, fy[world], oy[world], None,
                                 policy='adaptive', random_index=random_index, omit_first=True)
                    rebuilt = plan(prior, fp.copy(), op.copy(), fy[world].copy(), oy[world].copy(), None,
                                   policy='adaptive', random_index=random_index, omit_first=True)
                    require(encode(clean) == encode(rebuilt), 'withdrawal/replanning')
                    checkpoint = json.loads(encode(arms['adaptive']['journal'][0]))
                    resumed = plan(prior, fp, op, fy[world], oy[world], pos,
                                   policy='adaptive', random_index=random_index, checkpoint=checkpoint)
                    require(encode(resumed) == encode(arms['adaptive']), 'restart')
                    withdrawals.append(clean['journal'])
                    registrations.append([i, changed, error, {m: a['journal'] for m,a in arms.items()}])
                    key = f'{"changed" if changed else "stable"}/{error}'
                    for mode, a in arms.items():
                        pick = a['choice']; n = len(a['journal']); r = results[key][mode]
                        r['correct'] += int(pick == world)
                        r['application'] += int(((ep[:, pick] >= .5) == ey[world]).sum())
                        r['switches'] += int(pick != prior)
                        r['false_switches'] += int(pick != prior and pick != world)
                        r['missed_switches'] += int(pick == prior and pick != world)
                        r['answers'] += n; r['third'] += int(n == 3)
                        r['effective_corruptions'] += int(pos is not None and pos < n)
        require(before == digest(base.state()), 'student changed')
        proof.update(restart=True, withdrawal=True, replanning=True)
    return dict(seed=seed, results=results, episodes=EPISODES, pause_lessons=128,
                registration=digest(registrations), withdrawal=digest(withdrawals), proof=proof), dict(seconds=perf_counter()-start, peak_kib=memory_kib())


def contrasts(rows):
    return {f'{c}/{e}/{metric}/adaptive-{b}': compare(rows, lambda r:
            r['results'][f'{c}/{e}']['adaptive'][metric]-r['results'][f'{c}/{e}'][b][metric])
            for c in ('stable', 'changed') for e in ERRORS for metric in ('correct', 'application')
            for b in ('random', 'always', 'error')}


if __name__ == '__main__':
    main(run, contrasts)
