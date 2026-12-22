"""Controlled earned stopping after PT11AB, with paid questions and abstention."""
import json
from time import perf_counter
import numpy as np
from lineage11ac import compare, digest, encode, main, memory_kib, protected, require
from trial_method11w import prepare, train, sample
from trial_collision11y import labels
from vibeweights.stop11ac import initial, plan
from vibeweights.switch11ab import vote

WORLDS = ('floor', 'mirror')
ERRORS = ('none', 'first', 'second', 'third')
METHODS = ('learned', 'frozen', 'fixed4', 'fixed12', 'random4', 'random12')
EPISODES = 16


def run(seed, folder):
    start = perf_counter()
    with protected(seed, folder) as (live, _, _, _, proof):
        base = train(seed, prepare(seed, live.open.model), 'binary')[1]
        before = digest(base.state())
        results = {f'{c}/{e}': {m: dict(correct=0, wrong=0, abstained=0, application=0,
                   application_total=0, switches=0, unnecessary_switches=0, missed_changes=0,
                   answers=0, conflicts=0, effective_corruptions=0) for m in METHODS}
                   for c in ('stable', 'changed') for e in ERRORS}
        states = [initial() for _ in range(8)]
        cold = []
        records = []; withdrawals = []; withdrawn_states = {}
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
                world = (j % 4 + seed) % 2
                losses = memory.setdefault('other'+str(j % 4), [0., 0.])
                for k in (0, 1): losses[k] += float((pp[j,k]-py[world][j])**2)
            prior = int(np.argmin(memory['return']))
            # Independent episode streams, with a new random assignment of
            # conditions each round. No calibration indexed by the true condition.
            lanes = np.random.default_rng([seed, i, 151]).permutation(8).tolist()
            for changed in (0, 1):
                world = prior_world ^ changed
                for error, pos in zip(ERRORS, (None, 0, 1, 2)):
                    key = f'{"changed" if changed else "stable"}/{error}'
                    lane = lanes.pop()
                    for mode in METHODS:
                        state = states[lane] if mode == 'learned' else initial()
                        args = (prior, fp, fy[world], state)
                        a = plan(*args, policy='learned' if mode == 'frozen' else mode, corruption=pos, random_seed=seed+i)
                        if mode == 'learned':
                            states[lane] = a['state']
                            if not i:
                                cold.append([len(a['journal']), a['choice'] == world, a['choice'] is None])
                        pick = a['choice']; n = len(a['journal']); r = results[key][mode]
                        r['correct'] += int(pick is not None and pick == world)
                        r['wrong'] += int(pick is not None and pick != world)
                        r['abstained'] += int(pick is None)
                        if pick is not None:
                            r['application'] += int(((ep[:,pick] >= .5) == ey[world]).sum())
                            r['application_total'] += len(exam)
                        r['switches'] += int(pick is not None and pick != prior)
                        r['unnecessary_switches'] += int(not changed and pick is not None and pick != prior)
                        r['missed_changes'] += int(changed and pick == prior)
                        r['answers'] += n
                        vs = [vote(fp[j], y, prior) for j,y in a['journal']]
                        r['conflicts'] += int(0 in vs and 1 in vs)
                        r['effective_corruptions'] += int(pos is not None and pos < n)
                        if mode == 'learned':
                            resumed = plan(*args, policy=mode, corruption=pos, random_seed=seed+i,
                                           checkpoint=json.loads(encode(a['journal'][:1])))
                            require(encode(a) == encode(resumed), 'restart')
                            first = a['journal'][0][0]
                            clean = plan(*args, policy=mode, corruption=pos, random_seed=seed+i, omit=first)
                            rebuilt = plan(prior, fp.copy(), fy[world].copy(), json.loads(encode(state)),
                                           policy=mode, corruption=pos, random_seed=seed+i, omit=first)
                            require(encode(clean) == encode(rebuilt), 'withdrawal/replanning')
                            withdrawals.append(clean['journal'])
                            if i == 0:
                                withdrawn_states[lane] = clean['state']
                            elif i == 1:
                                # Replan the next episode with the changed learning state,
                                # then rebuild independently from the serialized state.
                                ws = withdrawn_states[lane]
                                later = plan(prior, fp, fy[world], ws, policy=mode, corruption=pos, random_seed=seed+i)
                                replay = plan(prior, fp.copy(), fy[world].copy(), json.loads(encode(ws)),
                                              policy=mode, corruption=pos, random_seed=seed+i)
                                require(encode(later) == encode(replay), 'downstream withdrawal')
                                withdrawals.append(later)
                        records.append([i, changed, error, mode, a['journal']])
        require(before == digest(base.state()), 'student changed')
        proof.update(restart=True, withdrawal=True, replanning=True)
    return dict(seed=seed, results=results, episodes=EPISODES, pause_lessons=128,
                cold=cold, registration=digest(records), withdrawal=digest(withdrawals), proof=proof), dict(seconds=perf_counter()-start, peak_kib=memory_kib())


def contrasts(rows):
    return {f'{c}/{e}/{metric}/learned-{b}': compare(rows, lambda r:
            (1 if metric in ('correct','application') else -1) *
            (r['results'][f'{c}/{e}']['learned'][metric]-r['results'][f'{c}/{e}'][b][metric]))
            for c in ('stable','changed') for e in ERRORS
            for metric in ('correct','wrong','abstained','application','answers','unnecessary_switches','missed_changes')
            for b in METHODS[1:]}

if __name__ == '__main__':
    main(run, contrasts)
