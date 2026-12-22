"""Blind diagnosis under a common cue, with a delayed audit and joint routing."""
from collections import Counter
import json
from random import Random
from time import perf_counter

import numpy as np

from tasks11q import _candidate, _partition, batch, truth
from trial_neural11q import (compare, dataset, digest, encode, inputs, joint, main, memory_kib,
                            panel, protected, require, specialists)
from vibeweights.curiosity11q import Value
from vibeweights.diagnosis11q import Archive, family

CAUSES = dict(error='classic', plus='plus', reverse='reverse', bounce='bounce', stable='classic')
EXPECTED = dict(error='local', plus='recall', reverse='turn', bounce='expand', stable='local')
MODES = ('value', 'disagree', 'offered', 'random', 'repeat', 'verify', 'skip')


def stream(seed):
    rng = Random(f'{seed}/events')
    blocks = []
    for cycle in range(4):
        for _ in range(10000):
            x = _candidate(rng)
            if (_partition(x) == 'train' and truth(x, 'classic') == (0, 1)
                    and all(truth(x, w) == (1, 1) for w in ('plus', 'reverse', 'bounce'))):
                break
        else:
            raise RuntimeError('missing common cue')
        order = list(CAUSES)
        rng.shuffle(order)
        for cause in order:
            index = len(blocks)
            key = f'{seed}/episode/{index}'
            w = CAUSES[cause]
            blocks.append((key, cause, (x, (int(cause != 'stable'), 1)),
                           batch(key+'/feedback', w, 'probe', 16),
                           batch(key+'/exam', w, 'near', 64)))
    return blocks


def lesson(archive, estimator, mode, event, revoke=False):
    key, cause, cue, feedback, _ = event
    if revoke:
        cue = None
    def merit(choice):
        return sum(archive.votes(x)[choice] == y for x, y in feedback)/len(feedback)
    confirmed, stats = [], Counter()
    pending = []
    for j in range(0 if mode == 'skip' else 3):
        before = archive.choose(cue, confirmed)
        x, f, count, attempts = archive.question(cue, confirmed, mode, f'{key}/{j}',
                                                  estimator, lambda v: _partition(v) == 'train')
        forecast = estimator.estimate(f)
        require(_partition(x) == 'train', 'split leak')
        reply = truth(x, CAUSES[cause])
        confirmed.append((x, reply))
        after = archive.choose(cue, confirmed)
        gain = merit(after)-merit(before)
        stats.update(paid=1, inspected=count, attempts=attempts, unused=count-1,
                     predictions=count*len(archive.rules), rejected=max(0, attempts-count),
                     gain=gain, predicted=forecast, squared=(gain-forecast)**2)
        pending.append((f, gain))
    # No feedback reaches the policy while it can still ask about this event.
    for f, gain in pending:
        estimator.observe(f, gain)
    return (cue, confirmed), stats


def replay(archive, events, removed, state=None):
    value = Value.restore(json.loads(state)) if state else Value()
    records = []
    for event in events:
        record, _ = lesson(archive, value, 'value', event, event[0] == removed)
        records.append(record)
    return records, encode(value.state())


def control(archive, events, records, state, final):
    # The first cue of the second block is removed, including all its downstream
    # effects on candidate invention, labels and future gain estimates.
    original, same = replay(archive, events[5:], None, state)
    require(same == final and original == records[5:], 'question restart drift')
    removed = events[5][0]
    revised, end = replay(archive, events[5:], removed, state)
    fresh, expected = replay(archive, events, removed)
    require(end == expected != final and revised == fresh[5:] and revised != original,
            'dependent replies survived withdrawal')
    return dict(rebuilt=45, restart=True, withdrawal=True, history=digest(records),
                amended=digest(fresh))


def exams(archive, nets, events):
    result = []
    for _, _, _, _, rows in events:
        x, y = map(np.array, zip(*rows))
        counts = [sum(archive.votes(v)[i] == target for v, target in rows)
                  for i in range(len(archive.rules))]
        def evaluate(name, flip=False):
            values = x.copy()
            if flip:
                values[:, 3] *= -1
            return joint(nets[name].predict(inputs(values, 'internal')), y)
        scores = dict(local=evaluate('classic'), recall=evaluate('plus'),
                      turn=evaluate('classic', True), expand=evaluate('bounce'),
                      last=evaluate('cap'))
        result.append((counts, scores))
    return result


def review(archive, saved, cause):
    # This delayed teacher audit measures repair. It cannot change the policy,
    # its past choices, or earlier exam performance.
    first, replies, pick = json.loads(saved)
    cue = tuple(first[0]), tuple(first[1])
    confirmed = [(tuple(x), tuple(y)) for x, y in replies]
    require(archive.choose(cue, confirmed) == pick, 'pause drift')
    corrected = (cue[0], truth(cue[0], CAUSES[cause]))
    return archive.choose(corrected, confirmed)


def summarize(archive, events, records, tests, audited):
    results = {k: Counter() for k in CAUSES}
    for i, ((key, cause, cue, _, _), record, (table, neural)) in enumerate(zip(events, records, tests)):
        pick = archive.choose(*record)
        action = family(archive.rules[pick])
        later = audited[i]
        row = results[cause]
        row.update(joint=table[pick], diagnosed=int(action == EXPECTED[cause]),
                   missed=int(action == 'local' and cause not in ('error', 'stable')),
                   alarm=int(action != 'local' and cause in ('error', 'stable')),
                   after_audit=table[later], routed=neural[action], last=neural['last'],
                   fixed=neural['local'], paused=int(i+5 < len(events)),
                   paused_joint=table[pick] if i+5 < len(events) else 0,
                   paused_audit=table[later] if i+5 < len(events) else 0)
        for omit in ('local', 'recall', 'turn', 'expand'):
            row['no_'+omit] += table[archive.choose(*record, omit)]
    return results


def run(seed, folder):
    costs, arms = {}, {}
    with protected(seed, folder) as (live, spec, past, old, proof):
        model = live.open.model
        events = stream(seed)
        data = {w: dataset(rows, model.model['nodes'], spec)
                for w, rows in panel(seed, 'train', 768).items()}
        nets = specialists(seed, data)
        tests = exams(Archive(model, spec), nets, events)
        for mode in MODES:
            archive = Archive(model, spec)
            estimator = Value()
            records, stats = [], Counter()
            saved, audited = [], []
            elapsed = 0.
            for i, event in enumerate(events):
                if i >= 5:
                    audited.append(review(archive, saved[i-5], events[i-5][1]))
                start = perf_counter()
                record, charges = lesson(archive, estimator, mode, event)
                elapsed += perf_counter()-start
                saved.append(encode([*record, archive.choose(*record)]))
                records.append(record)
                stats.update(charges)
                if i == 4:
                    state = encode(estimator.state())
                    estimator = Value.restore(json.loads(state))
            for j in range(len(events)-5, len(events)):
                audited.append(review(archive, saved[j], events[j][1]))
            costs[mode] = elapsed
            require(stats['paid'] == (0 if mode == 'skip' else 60), 'teacher budget')
            expected = dict(verify=660, skip=0, repeat=60).get(mode, 960)
            require(stats['inspected'] == expected, 'search budget')
            if mode == 'value':
                proof.update(control(archive, events, records, state, encode(estimator.state())))
            result = summarize(archive, events, records, tests, audited)
            arms[mode] = dict(causes=result, costs={k: round(v, 6) for k, v in stats.items()})
        costs['peak_kib'] = memory_kib()
    return dict(seed=seed, proof=proof, arms=arms), costs


def contrasts(rows):
    def total(r, arm):
        return sum(v['joint'] for k, v in r['arms'][arm]['causes'].items() if k != 'stable')
    return {'value-'+b: compare(rows, lambda r: total(r, 'value')-total(r, b)) for b in MODES[1:]}


if __name__ == '__main__':
    main(run, contrasts)
