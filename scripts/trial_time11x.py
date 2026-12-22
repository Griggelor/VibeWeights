"""Long wake/rehearsal course with equal total optimization and probe work."""
import json
from random import Random
from time import perf_counter

import numpy as np

from host11s import batch, clone, hits
from host11x import bank
from lineage11x import main, compare, protected, require, digest, encode, memory_kib
from panels11s import teach
from tasks11r import _sample, partition, pairs, truth
from vibeweights.course11r import Model
from vibeweights.time11x import ARMS, BLOCKS, BUDGET, allocation

WORLDS = ('classic', 'plus', 'floor', 'bounce')
# Classic returns after 48 blocks of intervening subjects. Floor/bounce are less common.
def schedule(seed):
    middle = ['plus']*24 + ['floor']*16 + ['bounce']*8
    Random(f'x/time/{seed}/order').shuffle(middle)
    return ['classic']*8 + middle + ['classic']*8


def draw(key, world, split, count):
    rng = Random(key)
    rows = []
    while len(rows) < count:
        x = _sample(rng)
        if partition(x) == split:
            rows.append((x, truth(x, world)))
    return rows


def course(seed, norm):
    result = []
    for i, world in enumerate(schedule(seed)):
        key = f'x/time/{seed}/{i}'
        result.append((batch(draw(key+'/wake', world, 'train', 16), norm),
                       batch(draw(key+'/probe', world, 'probe', 16), norm)))
    exams = {}
    for world in WORLDS:
        exams[world] = {
            'recall': batch(draw(f'x/time/{seed}/{world}/recall', world, 'stream', 32), norm),
            'transfer': batch([r for p in pairs(f'x/time/{seed}/{world}/shift', world, 'shift', 16) for r in p], norm)}
    return result, exams


def run_arm(seed, parent, data, exams, mode, checkpoint=None, omit=None, stop=None):
    if checkpoint is None:
        net = clone(parent)
        cursor, replay = 0, []
        before_return = facts_before_return = None
        begin, remaining, errors, allocations, losses = 0, BUDGET, [], [], []
    else:
        body, receipt = checkpoint
        require(digest(body) == receipt, 'corrupt time checkpoint')
        (origin, begin, state, remaining, errors, allocations, losses,
         cursor, replay, before_return, facts_before_return) = json.loads(body)
        require(origin == [seed, mode] and (omit is None or omit >= begin), 'stale time checkpoint')
        net = Model.restore(state)
    initial_step = parent.step
    for i in range(begin, BLOCKS if stop is None else stop):
        # Withdrawn evidence is absent from both wake and rehearsal memories.
        if i != omit:
            teach(net, data[i][0], lr=.002, pair=0.)
        n = allocation(mode, i, remaining, errors, seed)
        available = [j for j in range(i+1) if j != omit]
        if not available:
            n = 0
        for k in range(n):
            j = available[-1] if mode == 'repeat' else available[cursor % len(available)]
            cursor = (cursor+1) % len(available)
            replay.append(j)
            teach(net, data[j][0], lr=.002, pair=0.)
        remaining -= n
        allocations.append(n)
        # The same one probe evaluation per block is paid by all policies.
        loss = 1. - float(hits(net, data[i][1]).mean()) if i != omit else .5
        errors.append(loss)
        losses.append(loss)
        if i == 55:
            before_return = int(hits(net, exams['classic']['recall']).sum())
            facts_before_return = sum(int(hits(net, data[j][0]).sum()) for j in range(8))
    # Store pre-return diagnostic in checkpoint state too, without using it for decisions.
    if stop is not None:
        body = encode([[seed, mode], stop, net.state(), remaining, errors, allocations,
                       losses, cursor, replay, before_return, facts_before_return])
        return body, digest(body)
    require(remaining == 0 and sum(allocations) == BUDGET, 'rehearsal budget drift')
    require(net.step - initial_step == BLOCKS - (omit is not None) + BUDGET, 'update drift')
    scores = {w: {kind: int(hits(net, xy).sum()) for kind, xy in checks.items()}
              for w, checks in exams.items()}
    # Stop/restart is at block 32, so return diagnostic is always computed after restore.
    return dict(state=net.state(), replay=replay, allocations=allocations, probes=losses, scores=scores,
                delayed_return=before_return, taught_facts_before_return=facts_before_return,
                taught_facts_final=sum(int(hits(net, data[j][0]).sum()) for j in range(8)),
                updates=net.step-initial_step,
                selection_probes=BLOCKS-(omit is not None))


def run(seed, folder):
    t = perf_counter()
    with protected(seed, folder) as (live, spec, past, history, proof):
        models, norm, lessons = bank(seed, live, spec)
        before = [m.state() for m in models]
        data, exams = course(seed, norm)
        parent = models[-1]
        baseline = {w: {kind: int(hits(parent, xy).sum()) for kind, xy in checks.items()}
                    for w, checks in exams.items()}
        results, times = {}, {}
        for mode in ARMS:
            clock = perf_counter()
            results[mode] = run_arm(seed, parent, data, exams, mode)
            times[mode] = perf_counter()-clock
        require(results['repeat']['replay'] != results['uniform']['replay'], 'degenerate control')
        checkpoint = run_arm(seed, parent, data, exams, 'adaptive', stop=32)
        resumed = run_arm(seed, parent, data, exams, 'adaptive', checkpoint=checkpoint)
        require(resumed == results['adaptive'], 'restart mismatch')
        withdrawn = run_arm(seed, parent, data, exams, 'adaptive', checkpoint=checkpoint, omit=40)
        fresh = run_arm(seed, parent, data, exams, 'adaptive', omit=40)
        require(withdrawn == fresh and 40 not in withdrawn['replay'], 'withdrawal mismatch')
        require(before == [m.state() for m in models], 'parent drift')
        proof.update(restart=True, withdrawal=True)
        for result in results.values():
            result.pop('state')
        row = dict(seed=seed, proof=proof, lessons=lessons, baseline=baseline, arms=results,
                   course=dict(blocks=BLOCKS, schedule=schedule(seed), budget=BUDGET,
                               checkpoints=32, withdrawn_block=40,
                               withdrawal_changed=withdrawn['state'] != resumed['state']))
    return row, dict(peak_kib=memory_kib(), seconds=perf_counter()-t, arms=times)


def contrasts(rows):
    def total(row, arm, kind):
        return sum(row['arms'][arm]['scores'][w][kind] for w in WORLDS)
    result = {f'adaptive-{other}-{kind}': compare(rows, lambda r: total(r, 'adaptive', kind)-total(r, other, kind))
            for other in ARMS[1:] for kind in ('recall', 'transfer')}

    for kind in ('recall', 'transfer'):
        result['paced-uniform-'+kind] = compare(rows, lambda r:
            total(r, 'paced', kind)-total(r, 'uniform', kind))
    return result


if __name__ == '__main__':
    main(run, contrasts)
