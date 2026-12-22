"""Paired long-pause return, with independent confirmation and misleading feedback."""
import json
from time import perf_counter
import numpy as np
from lineage11ab import compare, digest, encode, main, memory_kib, protected, require
from trial_method11w import prepare, train, sample
from trial_collision11y import labels
from vibeweights.switch11ab import select, vote, decide, replay

WORLDS = ('floor', 'mirror')
MODES = ('context', 'error', 'confirm')
EPISODES = 16


def run(seed, folder):
    t = perf_counter()
    with protected(seed, folder) as (live, _, _, _, proof):
        base = train(seed, prepare(seed, live.open.model), 'binary')[1]
        before = digest(base.state())
        results = {}
        registrations = []
        pause_states = []
        for changed in (False, True):
            for misleading in (False, True):
                results[f'{int(changed)}{int(misleading)}'] = {
                    mode: dict(correct=0, application=0, switches=0, false_switches=0,
                               missed_switches=0, familiar_second=0, answers=0)
                    for mode in MODES}
        for i in range(EPISODES):
            # Prior familiarity is genuine: these cases and responses were seen
            # before the same intervening pause in all four paired worlds.
            prior_world = (seed+i) % 2
            familiar = np.asarray(sample(f'ab/switch/{seed}/{i}/old', 'train', 32), float)
            fresh = np.asarray(sample(f'ab/switch/{seed}/{i}/new', 'probe', 32), float)
            exam = np.asarray(sample(f'ab/switch/{seed}/{i}/exam', 'boundary', 64), float)
            fp, npred, ep = [np.clip(base.predict(x)[:, :2], 0, 1) for x in (familiar, fresh, exam)]
            old_y = labels(familiar, WORLDS[prior_world])[:, 0]
            # The return context is archived while 128 other lessons update four
            # other contexts. One genuine binary teacher answer per lesson.
            memory = {'return': ((fp-old_y[:, None])**2).sum(axis=0).tolist()}
            pause_x = np.asarray(sample(f'ab/switch/{seed}/{i}/pause', 'train', 128), float)
            pause_p = np.clip(base.predict(pause_x)[:, :2], 0, 1)
            pause_y = [labels(pause_x, w)[:, 0] for w in WORLDS]
            for j in range(128):
                context = 'other' + str(j % 4)
                world = (j % 4 + seed) % 2
                losses = memory.setdefault(context, [0., 0.])
                for k in (0, 1):
                    losses[k] += float((pause_p[j, k] - pause_y[world][j])**2)
            prior = int(np.argmin(memory['return']))
            pause_states.append(digest(memory))
            # One fresh question always; after contradiction ask a previously
            # observed but distinct case. Otherwise another fresh case is used.
            q1 = select(npred, prior)
            for changed in (False, True):
                world = prior_world ^ changed
                ny = labels(fresh, WORLDS[world])[:, 0]
                fy = labels(familiar, WORLDS[world])[:, 0]
                ey = labels(exam, WORLDS[world])[:, 0]
                for misleading in (False, True):
                    y1 = int(ny[q1]) ^ int(misleading)
                    familiar_second = vote(npred[q1], y1, prior) == 1-prior
                    if familiar_second:
                        q2 = select(fp, prior); p2, y2 = fp[q2], fy[q2]
                    else:
                        q2 = select(npred, prior, [q1]); p2, y2 = npred[q2], ny[q2]
                    p = np.asarray([npred[q1], p2]); y = np.asarray([y1, y2])
                    # Confirming evidence is a different case, independent of
                    # the deliberately corrupted first response.
                    state = replay(prior, p, y)
                    checkpoint = json.loads(encode(replay(prior, p[:1], y[:1])))
                    require(state == replay(prior, p[1:], y[1:], state=checkpoint), 'restart')
                    removed = replay(prior, p, y, omit=0)
                    rebuilt = replay(prior, p[1:], y[1:])
                    require(removed == rebuilt, 'withdrawal')
                    key = f'{int(changed)}{int(misleading)}'
                    registrations.append([i, key, q1, int(familiar_second), q2])
                    for mode in MODES:
                        pick = decide(prior, p, y, mode)
                        r = results[key][mode]
                        r['correct'] += int(pick == world)
                        r['application'] += int(((ep[:, pick] >= .5) == ey).sum())
                        r['switches'] += int(pick != prior)
                        r['false_switches'] += int(pick != prior and pick != world)
                        r['missed_switches'] += int(pick == prior and pick != world)
                        r['familiar_second'] += int(familiar_second)
                        r['answers'] += 2
        require(before == digest(base.state()), 'student changed')
        proof.update(restart=True, withdrawal=True)
    return dict(seed=seed, results=results, registration=digest(registrations), episodes=EPISODES,
                pause_lessons=128, pause_answers=128, pause_state=digest(pause_states), initial_answers=32, proof=proof), dict(seconds=perf_counter()-t, peak_kib=memory_kib())


def contrasts(rows):
    return {f'{key}/{metric}/{a}-{b}': compare(rows, lambda r:
            r['results'][key][a][metric]-r['results'][key][b][metric])
            for key in ('00', '10', '01', '11') for metric in ('correct', 'application')
            for a, b in (('confirm', 'context'), ('confirm', 'error'))}


if __name__ == '__main__':
    main(run, contrasts)
