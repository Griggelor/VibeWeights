"""PT11X point 4: unpaired proposals and pre-registered counterexamples."""
import json
from time import perf_counter
import numpy as np

from lineage11x import main, compare, protected, require, digest, encode, memory_kib
from tasks11r import partition, _translated
from tasks11t import guided
from trial_relations11v import sample, observed
from vibeweights.invariance11x import candidates, projection, register, train
from vibeweights.method11w import invariant

WORLDS = ('floor', 'mirror', 'anchor')
MODES = ('supplied', 'proposed', 'random', 'raw')
STEPS, WARM, QUERIES = 128, 32, 32


def labels(x, world):
    def one(row):
        active = int(row[0] >= row[1])
        if world == 'anchor':
            # Recompute after every intervention: anchor is fixed in world coordinates.
            final = row[2] + active * row[3] * row[4]
            return int(final >= 14), active
        return int(observed(row, world) >= row[6]), active
    return np.asarray([one(row) for row in x], dtype=float)


def run(seed, folder):
    clock = perf_counter()
    with protected(seed, folder) as (_, _, _, _, proof):
        x = np.asarray(sample(f'x/{seed}/learn', 'train', 1024), dtype=float)
        rng = np.random.default_rng([seed, 1104])
        schedule = np.asarray([rng.integers(0, len(x), 64) for _ in range(STEPS)])
        proposals = candidates(x)
        selected = proposals[0]
        random_direction = proposals[int(rng.integers(len(proposals)))]
        given = np.asarray([_translated(row, 5) for row in x])
        supplied, _ = invariant(x, given)
        query_x = np.asarray(sample(f'x/{seed}/queries', 'probe', 2048), dtype=float)
        # Independent examination partitions: no queried case is used in exams.
        exam = np.asarray(sample(f'x/{seed}/exam', 'shift', 256), dtype=float)
        boundaries = {}
        for w in ('floor', 'mirror'):
            pairs = guided(f'x/{seed}/{w}/exam', w, 'boundary', 64)
            boundaries[w] = np.asarray([r for pair in pairs for r in pair], dtype=float)
        anchor_pool = np.asarray(sample(f'x/{seed}/anchor/boundary', 'boundary', 1024), dtype=float)
        anchor_final = anchor_pool[:, 2] + (anchor_pool[:, 0] >= anchor_pool[:, 1])*anchor_pool[:, 3]*anchor_pool[:, 4]
        boundaries['anchor'] = anchor_pool[np.abs(anchor_final-14) <= 3][:128]
        require(len(boundaries['anchor']) == 128, 'insufficient anchor boundary cases')
        rows, tests, timings = {}, {}, {}
        for wi, world in enumerate(WORLDS):
            y = labels(x, world)
            baseline, _, mapping = train(seed+wi, x, y, np.eye(7), schedule, WARM)
            trials = {}
            pools = {}
            for name, direction in [('proposed', selected), ('random', random_direction)]:
                eligible = [row for row in query_x
                            if partition(tuple(int(v) for v in row + 5*direction)) == 'probe']
                require(len(eligible) >= 64, 'insufficient probe interventions')
                pools[name] = np.asarray(eligible[:64])
            registrations = {name: register(baseline, pools[name], direction, mapping, QUERIES)
                             for name, direction in [('proposed', selected), ('random', random_direction)]}
            for name, direction in [('proposed', selected), ('random', random_direction)]:
                ids, changed, pred0, pred1 = registrations[name]
                # Freeze both hypotheses, selected cases and predictions before teacher replies.
                registration = digest([direction.tolist(), pools[name][ids].tolist(), changed.tolist(), pred0.tolist(), pred1.tolist()])
                ya, yb = labels(pools[name][ids], world), labels(changed, world)
                mismatches = int(np.any(ya != yb, axis=1).sum())
                trials[name] = dict(direction=direction.tolist(), registration=registration,
                                    mismatches=mismatches, accepted=mismatches == 0,
                                    predictions_equal=int(np.all(pred0 == pred1, axis=1).sum()))
            tests[world] = trials
            rows[world] = {}
            for mode in MODES:
                start = perf_counter()
                if mode == 'supplied':
                    mat = supplied
                elif mode in trials and trials[mode]['accepted']:
                    mat = projection(selected if mode == 'proposed' else random_direction)
                else:
                    mat = np.eye(7)
                net, folded, _ = train(seed+wi, x, y, mat, schedule, STEPS)
                scores = {}
                for kind, base in [('ordinary', exam), ('boundary', boundaries[world])]:
                    for shift in (0, 31, -31):
                        xx = np.asarray([_translated(v, shift) for v in base])
                        ok = (folded.predict(xx) >= .5) == labels(xx, world)
                        both = np.all(ok, axis=1)
                        score = dict(rows=int(both.sum()), total=len(xx))
                        if kind == 'boundary' and world != 'anchor':
                            score['pairs'] = int(both.reshape(-1, 2).all(axis=1).sum())
                        scores[f'{kind}/{shift}'] = score
                rows[world][mode] = scores
                timings[f'{world}/{mode}'] = perf_counter()-start
                if world == 'floor' and mode == 'proposed':
                    warm, _, _ = train(seed+wi, x, y, mat, schedule, WARM)
                    checkpoint = json.loads(encode(warm.state()))
                    resumed, _, _ = train(seed+wi, x, y, mat, schedule, STEPS, checkpoint)
                    require(digest(resumed.state()) == digest(net.state()), 'restart drift')
                    # Removing the hypothesis removes all dependent learning: replay from scratch.
                    replay, _, _ = train(seed+wi, x, y, np.eye(7), schedule, STEPS)
                    proof.update(restart=True)
                if world == 'floor' and mode == 'raw':
                    require(digest(replay.state()) == digest(net.state()), 'withdrawal drift')
                    proof.update(withdrawal=True)
        costs = dict(seconds=perf_counter()-clock, peak_kib=memory_kib(), mode_seconds=timings,
                     training_rows=1024, intervention_pairs=QUERIES*2*len(WORLDS),
                     intervention_labels=QUERIES*4*len(WORLDS), steps_per_model=STEPS,
                     parameters=sum(a.size for a in net.params.values()))
    return dict(seed=seed, proof=proof, hypotheses=tests, scores=rows,
                candidate_count=len(proposals)), costs


def contrasts(rows):
    def total(r, mode):
        return sum(r['scores'][w][mode][f'ordinary/{s}']['rows'] for w in WORLDS for s in (31, -31))
    return {f'proposed-{m}': compare(rows, lambda r: total(r, 'proposed')-total(r, m))
            for m in ('raw', 'random', 'supplied')}


if __name__ == '__main__':
    main(run, contrasts)
