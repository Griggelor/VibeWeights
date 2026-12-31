"""Recompute IX from the IS classroom and a closed-form availability schedule."""
from hashlib import sha256
import json
from math import sumprod
from pathlib import Path
from random import Random
import runpy

HERE = Path(__file__).resolve().parent
ref = runpy.run_path(str(HERE/'verify_is.py'))
W, wire, digest, bits, sign = (ref[k] for k in ('W', 'wire', 'digest', 'bits', 'sign'))


def history(seed, word, cell, fault, delayed, gates, motion):
    first, donors, visits, _, end, _, _, exam, _, extra, _ = ref['course'](
        seed, word, *cell, fault)
    steps = visits+tuple(ref['lessons'](extra, end))
    first_cut, second_cut = len(visits)//2, len(visits)+2
    cut = Random(f'ix-cut-{seed}-{word}').randrange(2)
    order = [j- j%3 + (3 if j%3 == 0 else 2) if delayed else j for j in range(len(steps))]
    live, base, saves, heads = [], [], [], []
    replayed = 0

    def weights(active, known):
        features = ref['evidence'](first, active, known)[0]
        credits = ref['credits'](gates, features)
        matrix = ref['transform'](first, active, known, credits)[0]
        return tuple(sumprod(row, motion) for row in matrix)

    active = donors
    for i, (x, _) in enumerate(steps):
        visible = tuple(steps[j] for j in range(i) if order[j] < i)
        replayed += len(visible)
        if i in (first_cut, second_cut):
            heads.append(weights(active, visible))
            active = (donors[1-cut],) if i == first_cut else ()
            named = [(('a', 'b')[1-cut], v) for v in active]
            entries = []
            for j in range(i):
                point, label = steps[j]
                state = 'pending'
                if order[j] < i:
                    state = 'missing' if label is None else (
                        'correct' if live[j] == (label < 0) else 'wrong')
                entries.append((format(j, '032x'), point, int(live[j]), state))
            raw = wire(('vw-live-1', word, first, named, gates, motion, entries))
            saves.append((i-len(visible), len(raw)))
        dynamic = weights(active, visible)
        static = ref['combine'](first, active, [1000]*len(active))
        live.append(sign(dynamic, x) < 0)
        base.append(sign(static, x) < 0)
    heads.append(weights((), steps))
    log = (cut, len(steps), bits(live), bits(base), bits(y is not None for _, y in steps),
           bits(y == -1 for _, y in steps), replayed, saves)
    return log, heads, exam, end


def trial(seed, cell, fault, delayed, gates, motion):
    records, weights, exam, goals = [], {}, {}, {}
    for w in W:
        entry, rows, tasks, target = history(seed, w, cell, fault, delayed, gates, motion)
        records.append(entry)
        weights[w], exam[w], goals[w] = rows, iter(tasks), target
    sequence = [w for w in W for _ in range(6)]
    sequence += [w for omit in W for _ in range(6) for w in W if w != omit]
    points = [(w, next(exam[w])) for w in sequence]
    actual = [int(sign(goals[w], x) < 0) for w, x in points]
    answers = [[int(sign(weights[w][i], x) < 0) for w, x in points] for i in range(3)]
    masks = [format(bits(v == t for v, t in zip(row, actual, strict=True)), '024x')
             for row in answers]
    marker = digest([sorted((w, weights[w][i]) for w in W) for i in range(3)])
    return (seed, records, masks, marker), answers


def verify():
    raw = (HERE/'is.json').read_bytes()
    source = json.loads(raw)
    if source['schema'] != 'vw-source-1':
        raise ValueError('unknown source format')
    gates, motion = source['gates'], source['motion']
    groups = []
    for cell in ((9, 'flat', False), (23, 'tail', False)):
        for fault in (False, True):
            for delayed in (False, True):
                results = [trial(i, cell, fault, delayed, gates, motion) for i in range(26584, 26648)]
                entries, answers = zip(*results, strict=True)
                groups.append([cell, fault, delayed, entries, digest(answers)])
    expected = dict(schema='vw-live-study-1', published=0,
                    base=sha256(raw).hexdigest(), groups=groups)
    if wire(expected)+b'\n' != (HERE/'ix.json').read_bytes():
        raise ValueError('different IX responses or evidence')


if __name__ == '__main__':
    verify()
    print('IX verified 512 courses and 28672 live actions')
