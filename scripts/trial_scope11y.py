"""PT11Y point 4: independent, registered scope tests and neural transfer."""
import json
import random
from time import perf_counter
import numpy as np
from lineage11y import main, compare, protected, require, digest, encode, memory_kib
from tasks11r import partition, _sample
from trial_relations11v import observed
from vibeweights.invariance11x import candidates, projection, train
from vibeweights.scope11y import LAWS, transform, features, retract

WORLDS = ('floor', 'mirror', 'anchor', 'raised')
MODES = ('local', 'global_reject', 'global_accept', 'mean', 'raw')
STEPS, WARM, QUERIES = 96, 24, 64


def labels(x, world):
    result = []
    for row in x:
        active = int(row[0] >= row[1])
        if world == 'anchor':
            value = row[2] + active * row[3] * row[4]
            result.append((int(value >= 14), active))
        else:
            r = row.copy()
            if world == 'raised':
                r[5] += 5
            result.append((int(observed(r, 'floor' if world == 'raised' else world) >= row[6]), active))
    return np.asarray(result, dtype=float)


def distribution(rows):
    # Separate means for source/gate and boundary to challenge the location
    # heuristic; source and gate move together and labels are recomputed.
    x = np.asarray(rows, dtype=float).copy()
    x[:, :2] += 20
    x[:, 5] += 6
    return x


def run(seed, folder):
    started = perf_counter()
    with protected(seed, folder) as (_, _, _, _, proof):
        def pool(part, n):
            rng = random.Random(f'y/scope/{seed}/{part}')
            rows, seen = [], set()
            while len(rows) < n:
                row = tuple(map(int, distribution([_sample(rng)])[0]))
                if row not in seen and partition(row) == part:
                    rows.append(row)
                    seen.add(row)
            return np.asarray(rows, dtype=float)
        x = pool('train', 1024)
        probe, exam = pool('probe', QUERIES), pool('shift', 192)
        rng = np.random.default_rng([seed, 1144])
        schedule = np.asarray([rng.integers(0, len(x), 64) for _ in range(STEPS)])
        direction = candidates(x)[0]
        registrations, journal, scores = {}, [], {}
        # Freeze every question and baseline prediction before any simulator reply.
        for wi, world in enumerate(WORLDS):
            warm, _, mapping = train(seed+wi, x, labels(x, world), np.eye(7), schedule, WARM)
            for law in LAWS:
                changed = transform(probe, law)
                pred = [(warm.predict(z @ mapping[0]+mapping[1]) >= .5).astype(int).tolist() for z in (probe, changed)]
                registrations[f'{world}/{law}'] = digest([probe.tolist(), changed.tolist(), pred])
        for world in WORLDS:
            for law in LAWS:
                a, b = labels(probe, world), labels(transform(probe, law), world)
                journal.extend((world, law, tuple(v), tuple(w)) for v, w in zip(a, b))
        scoped = retract(journal)
        globally = all(scoped.values())
        trials = {f'{w}/{l}': dict(accepted=scoped[w, l],
                  contradictions=sum(a != b for ww, ll, a, b in journal if (ww, ll) == (w, l)),
                  registration=registrations[f'{w}/{l}']) for w in WORLDS for l in LAWS}
        timings = {}
        for wi, world in enumerate(WORLDS):
            scores[world] = {}
            for mode in MODES:
                start = perf_counter()
                accepted = ([l for l in LAWS if scoped[world, l]] if mode == 'local' else
                            list(LAWS) if mode == 'global_accept' or (mode == 'global_reject' and globally) else [])
                tx = features(x, accepted)
                mat = projection(direction) if mode == 'mean' else np.eye(7)
                net, folded, _ = train(seed+wi, tx, labels(x, world), mat, schedule, STEPS)
                scores[world][mode] = {}
                for kind, xx in [('ordinary', exam), ('translation', transform(exam, 'translation', 31)),
                                 ('scale', transform(exam, 'scale', 3))]:
                    ok = np.all((folded.predict(features(xx, accepted)) >= .5) == labels(xx, world), axis=1)
                    scores[world][mode][kind] = dict(rows=int(ok.sum()), total=len(ok))
                timings[f'{world}/{mode}'] = perf_counter()-start
                if world == 'floor' and mode == 'local':
                    warm, _, _ = train(seed+wi, tx, labels(x, world), mat, schedule, WARM)
                    resumed, _, _ = train(seed+wi, tx, labels(x, world), mat, schedule, STEPS, json.loads(encode(warm.state())))
                    require(digest(resumed.state()) == digest(net.state()), 'restart drift')
                    # Remove all evidence supporting Floor hypotheses and retrain
                    # all dependent parameters; compare with the raw trajectory.
                    revised = retract([j for j in journal if j[0] != world])
                    require(all((world, l) not in revised for l in LAWS), 'withdrawal scope')
                    replay, _, _ = train(seed+wi, x, labels(x, world), np.eye(7), schedule, STEPS)
                    proof.update(restart=True)
                if world == 'floor' and mode == 'raw':
                    require(digest(replay.state()) == digest(net.state()), 'withdrawal drift')
                    proof.update(withdrawal=True)
        costs = dict(seconds=perf_counter()-started, peak_kib=memory_kib(), mode_seconds=timings,
                     training_rows=len(x), query_pairs=len(WORLDS)*len(LAWS)*QUERIES,
                     query_labels=2*len(WORLDS)*len(LAWS)*QUERIES, steps_per_model=STEPS,
                     parameters=sum(a.size for a in net.params.values()))
    return dict(seed=seed, proof=proof, hypotheses=trials, scores=scores,
                mean_direction=direction.tolist(), input_means=x.mean(axis=0).tolist()), costs


def contrasts(rows):
    def total(r, mode):
        return sum(r['scores'][w][mode][law]['rows'] for w in WORLDS for law in LAWS)
    return {f'local-{m}': compare(rows, lambda r: total(r, 'local')-total(r, m))
            for m in MODES if m != 'local'}


if __name__ == '__main__':
    main(run, contrasts)
