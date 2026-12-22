"""Recompute the question policy and every branch after withdrawing a pair."""
import json
from time import perf_counter

from host11s import clone, batch
from host11t import bank
from inquiry11t import empty, lesson, programs
from lineage11t import compare, digest, encode, main, memory_kib, protected, require
from materials11r import rows
from trial_questions11t import BLOCKS, exams, score, update
from vibeweights.course11r import Model
from vibeweights.development11t import decide

MODES = ('adaptive', 'no_grow', 'no_return')


def save(ctx, net, journal, trail, banned):
    body = encode([ctx, net.state(), journal, trail, sorted(banned)])
    return body, digest(body)


def load(ctx, checkpoint):
    body, signature = checkpoint
    require(digest(body) == signature, 'damaged checkpoint')
    origin, net, journal, trail, banned = json.loads(body)
    require(ctx == origin, 'wrong line or policy')
    journal['records'] = [(tuple(x), tuple(y), flag) for x, y, flag in journal['records']]
    return Model.restore(net), journal, trail, set(map(tuple, banned))


def materials(seed, norm):
    # Already-confirmed classic material, disjoint slices per step.
    xy = batch(rows(f'r/{seed}/19', 'classic', 'train', 512), norm)
    steps = []
    for j in range(BLOCKS):
        memory = tuple(v[48*j:48*j+16] for v in xy)
        interruption = tuple(v[48*j+16:48*j+48] for v in xy)
        feedback = tuple(batch(rows(f't/{seed}/future/{j}/{w}', w, 'stream', 16), norm)
                         for w in ('floor', 'classic'))
        steps.append((memory, interruption, feedback))
    return steps


def study(seed, models, methods, norm, origin, steps, mode, start=None, omit=False, stop=BLOCKS):
    ctx = ['pt11t', seed, origin, mode]
    if start:
        net, journal, trail, banned = load(ctx, start)
    else:
        net, journal, trail, banned = clone(models[-1], reset=True), empty(), [], set()
        initial, _, _ = lesson(seed, 'floor', 0, 'diverse', models, net, methods, norm, journal)
        update(net, initial)
    require(not omit or len(trail) <= 1, 'checkpoint already used withdrawn evidence')
    for j in range(len(trail), stop):
        data, stats, receipt = lesson(seed, 'floor', j+1, 'diverse', models, net, methods,
                                      norm, journal, banned, omit and j == 1)
        net, record = decide(mode, net, models, data, *steps[j], [seed, j, 70])
        record.update(width=net.width, paid=stats['paid'], receipt=receipt, feedback=64)
        trail.append(record)
    require(net.width == models[-1].width+4*sum(r['action'] == 'grow' for r in trail),
            'incorrect width')
    require(not banned.intersection(x for x, _, _ in journal['records']), 'reused withdrawn label')
    return net, trail, save(ctx, net, journal, trail, banned)


def verify(args, trail, original):
    def replay(**kw):
        return study(*args, 'adaptive', **kw)
    first = replay(stop=1)[2]
    require(replay(start=first)[2] == original, 'restart drift')
    _, after, corrected = replay(start=first, omit=True)
    require(corrected == replay(omit=True)[2] != original, 'withdrawal drift')
    require(sum(r['paid'] for r in after) == BLOCKS*32-2, 'missing retraction')
    return dict(restart=True, withdrawal=True,
                regenerated=sum(a['receipt'] != b['receipt'] for a, b in zip(after[2:], trail[2:])),
                changes=sum(a['action'] != b['action'] for a, b in zip(after, trail)),
                growth_changes=sum((a['action'] == 'grow') != (b['action'] == 'grow')
                                   for a, b in zip(after, trail)))


def run(seed, folder):
    costs, result = {}, {}
    with protected(seed, folder) as (live, spec, past, history, proof):
        models, norm, lessons = bank(seed, live, spec)
        before = [m.state() for m in models]
        steps = materials(seed, norm)
        origin = digest([proof['parent'], lessons, spec])
        args = seed, models, programs(live, spec), norm, origin, steps
        checks = exams(seed, 'floor', norm, live.pupil.meanings)
        for mode in MODES:
            t = perf_counter()
            net, trail, final = study(*args, mode)
            costs[mode] = perf_counter()-t
            if mode == 'adaptive':
                t = perf_counter()
                proof.update(verify(args, trail, final))
                costs['rebuild'] = perf_counter()-t
            result[mode] = dict(actions=[r['action'] for r in trail], width=net.width,
                                **{k: sum(r[k] for r in trail) for k in
                                   ('work', 'slots', 'updates', 'paid', 'feedback', 'branches',
                                    'new_gain', 'old_gain')}, **score(net, checks))
        require(before == [m.state() for m in models], 'archive changed')
        costs['peak_kib'] = memory_kib()
    return dict(seed=seed, lessons=lessons, proof=proof, arms=result), costs


def contrasts(rows):
    def total(r, m):
        return sum(r['arms'][m][k] for k in ('separate', 'old'))
    return {'adaptive-'+m: compare(rows, lambda r: total(r, 'adaptive')-total(r, m))
            for m in MODES[1:]}


if __name__ == '__main__':
    main(run, contrasts)
