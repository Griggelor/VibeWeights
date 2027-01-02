"""Known N63 case only. The historical analogy never enters Lesson as a hint."""
import json
import runpy
from unittest.mock import patch

import study64 as study
from vibeweights import dream_search as search

HERE = study.HERE
OLD = HERE.parent / 'inquiry'


def read(path):
    return json.loads(path.read_bytes())


def replay(pool, bank, seed, programs, actual):
    """Trace complete trial outputs on a second pass with only paid replies."""
    calls = []
    apply = search.apply

    def trace(op, a, b, rng):
        mask = apply(op, a, b, rng)
        calls.append((op, mask))
        return mask

    lesson = study.Lesson(pool, bank, seed, programs)
    with patch.object(search, 'apply', trace):
        for x, y in actual['paid']:
            if x != lesson.issue():
                raise ValueError('replay changed question')
            lesson.reply(x, y)
    night = lesson.dream
    if (lesson.issue() is not None or vars(lesson.result()) != actual['concept']
            or night.questions != tuple(actual['queries'][16:20])
            or len(calls) != actual['steps']):
        raise ValueError('replay changed decision')
    trials = []
    stream = iter(calls)
    for gene in programs:
        for _ in range(search.TRIALS):
            for op in gene:
                name, mask = next(stream)
                if name != op:
                    raise ValueError('instruction mismatch')
            trials.append(mask)
    if next(stream, None) or len(set(trials)) != actual['distinct']:
        raise ValueError('wrong trial boundaries')
    return trials, night.proposals


def historical(bank):
    row = read(OLD / 'reflection.json')['analogy']['rows'][4]
    if row['source'] != 4 or sorted(row['order']) != list(range(6)) or not row['accepted']:
        raise ValueError('wrong historical reference')
    source = read(HERE.parent / 'validation' / 'result.json')['result']['local']['rows'][3]['id']
    # Compose the recorded permutation directly on the verified N62 prediction.
    def renamed(x):
        index = int(''.join(x[j] for j in row['order']), 2)
        return (bank[source] >> index) & 1
    mask = sum(renamed(f'{i:06b}') << i for i in range(64))
    return source, mask, row


def run():
    teach, extra, exam = runpy.run_path(str(OLD / 'fresh63.py'))['split']()
    pool = teach + extra
    if len(pool) != 32 or len(exam) != 32 or len(set(pool + exam)) != 64:
        raise ValueError('invalid historical split')
    judge = runpy.run_path(str(OLD / 'judge63.py'))['truth']
    bank = study.c.memories()
    runs = []
    for seed in study.SEEDS:
        frozen = read(HERE / f'seed{seed}.json')
        if frozen['seed'] != seed or frozen['programs'] != frozen['history'][-1]['next']:
            raise ValueError('wrong frozen programs')
        programs = tuple(map(tuple, frozen['programs']))
        paid = []

        def observe(x):
            y = judge(4, x)
            paid.append((x, y))
            return y

        actual = study.episode(pool, observe, bank, seed, programs)
        if len(paid) != 24 or actual['queries'] != [x for x, _ in paid]:
            raise ValueError('wrong observed sample')
        actual['paid'] = paid
        runs.append((seed, programs, actual))

    # From here on no new learning or judge calls inside Lesson. The reference
    # and exam are opened after all three decisions, even for this known case.
    source, old, historical_row = historical(bank)
    names = ('awake', 'candidate', 'local', 'mask')
    export = [old] + [a['concept'][k] for _, _, a in runs for k in names]
    cold = iter(study.c.cold(export))
    reference = next(cold)
    truth = {x: judge(4, x) for x in pool + exam}

    def errors(out, points):
        return [x for x in points if out[int(x, 2)] != truth[x]]

    missing = errors(reference, pool + exam)
    if set(missing) != {x for x in truth if x[:2] + x[-2:] in ('0000', '1111')}:
        raise ValueError('unexpected historical gap')
    prior = read(OLD / 'result.json')['rows'][4]['lessons']['63']
    old_hits = 32 - len(errors(reference, exam))
    if (old_hits != historical_row['proposed_hits']
            or len(errors(reference, prior[20:])) != historical_row['checks'][1]):
        raise ValueError('N63 replay drift')
    baseline = dict(source=source, order=historical_row['order'], mask=old,
                    fit_errors=errors(reference, prior[:20]),
                    check_errors=errors(reference, prior[20:]),
                    exam_errors=errors(reference, exam), hits=old_hits)
    rows = []
    for seed, programs, actual in runs:
        trials, proposals = replay(pool, bank, seed, programs, actual)
        outputs = {k: next(cold) for k in names}
        concept = actual['concept']
        if outputs['mask'] != outputs['candidate' if concept['adopted'] else 'local']:
            raise ValueError('export disagrees with selection')
        xs = actual['queries']
        stages = dict(initial=xs[:16], active=xs[16:20], controls=xs[20:],
                      unasked=[x for x in pool if x not in xs])
        eligible = stages['active'] + stages['unasked']
        available_gaps = errors(reference, eligible)
        audit = dict(
            equivalent_trials=trials.count(old),
            equivalent_finalists=[p[2] for p in proposals if p[3] == old],
            nominated=concept['candidate'] == old,
            source_in_nominee=source in concept['sources'],
            gaps_by_phase={k: errors(reference, v) for k, v in stages.items()},
            eligible_gaps=available_gaps,
            nominee_errors_on_active=errors(outputs['candidate'], stages['active']),
            errors_on_observed_gaps=errors(outputs['mask'], errors(reference, xs)),
            exam_hits={k: 32-len(errors(out, exam)) for k, out in outputs.items()},
            exam_gaps_still_wrong=errors(outputs['mask'], baseline['exam_errors']),
            other_exam_errors=errors(outputs['mask'], [x for x in exam if x not in missing]))
        rows.append(dict(seed=seed, actual=actual, retrospective=audit))
        print(seed, audit)
    if next(cold, None) is not None:
        raise ValueError('extra predictions')
    return dict(n63=baseline, rows=rows)


if __name__ == '__main__':
    study.save(HERE / 'diagnose64.json', run())
