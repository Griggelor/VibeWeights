"""Measure the effect of replacing individual intent rows on disjoint local folds."""
from hashlib import sha256
from random import Random
import sys
import numpy as np

from vibeweights import utility11jy as lab
from vibeweights.portable11jo import predict

if __package__:
    from . import home11jz as data
else:
    import home11jz as data

jo = data.jo
MODES = dict(all=20, half=10, tenth=2, one=1, none=0, far=0, solo=1)


def stamp(*arrays):
    digest = sha256()
    for array in arrays:
        digest.update(array.astype('<i4').tobytes())
    return digest.hexdigest()


def teach(block):
    return [lab.ju.unit(lab.ju.ridge(block[:, start:start+10])) for start in (0, 10)]


def offer(seed, side, index, mode, native, other, far, prefix='jy'):
    order = Random(f'{prefix}-map-{seed}-{side}-{index}').sample(range(len(native)), len(native))
    rows = (far if mode == 'far' else other)[order].copy()
    if mode == 'solo':
        rows[:] = 0
    truth = np.full(len(rows), -1, dtype=np.int64)
    for slot, i in enumerate(order[:MODES[mode]]):
        rows[slot] = native[i]
        truth[i] = slot
    return rows, truth


def arms(prepared, record, oracle):
    own = prepared[0].own
    fixed = lab.ju.links(own, record.bank, 214748364)['learned']
    ids = record.ids
    def choice(scale, slots=ids):
        return record.bank, slots, np.where(slots >= 0, scale, 0).astype(np.int64)
    return dict(quarter=choice(1), half=choice(2), ju=choice(4), double=choice(8),
                split=choice(4*record.split), mutual=choice(4*record.mutual),
                fifth=choice(4, fixed), oracle=choice(4, oracle),
                single=choice(record.choose(mode='single')), group=choice(record.choose(mode='group')),
                jy=choice(record.choose()), jy2=choice(record.choose(2)), jy4=choice(record.choose(4)))


def measure(own, contributions, truth, exam, gold, baseline):
    head = lab.compile_head(own, contributions)
    answers, ties = predict(exam, head)
    correct = answers == gold
    active, right, possible = 0, 0, 0
    hist = [0]*4
    trace = [head, answers]
    for (_, ids, scales), actual in zip(contributions, truth, strict=True):
        active += int((scales > 0).sum())
        right += int(((scales > 0) & (ids == actual)).sum())
        possible += int((actual >= 0).sum())
        for i, level in enumerate(lab.LEVELS[1:]):
            hist[i] += int((scales == level).sum())
        trace.extend([ids, scales])
    return [int(correct.sum()), int((correct & ~baseline).sum()), int((baseline & ~correct).sum()),
            ties, active, right, possible, *hist, stamp(*trace)], head


def phase(lessons, offered, exam, gold):
    prepared = lab.prepare(lessons)
    local = prepared[0]
    own = local.own
    base = predict(exam, own)[0] == gold
    exports, cases = [], {}
    for mode, offers in offered.items():
        rows, oracle = zip(*offers, strict=True)
        records = [lab.estimate(prepared, bank) for bank in rows]
        choices = [arms(prepared, r, correct) for r, correct in zip(records, oracle, strict=True)]
        scores = {}
        for key in ['own', *choices[0]]:
            contrib = [] if key == 'own' else [a[key] for a in choices]
            scores[key], head = measure(own, contrib, oracle[:len(contrib)], exam, gold, base)
            if key == 'jy':
                if not np.array_equal(head, lab.compile_head(own, reversed(contrib))):
                    raise ArithmeticError('order changed transfer')
                exports.append(head)
        remaining = lab.estimate(prepared, rows[1])
        single, head = measure(own, [(remaining.bank, remaining.ids, remaining.choose())],
                               oracle[1:], exam, gold, base)
        if not np.array_equal(head, lab.compile_head(own, [choices[1]['jy']])):
            raise ArithmeticError('residual donor effect')
        exports.append(head)
        empty, head = measure(own, [], [], exam, gold, base)
        if not np.array_equal(head, own):
            raise ArithmeticError('withdrawal failed')
        exports.append(head)
        cases[mode] = dict(evidence=[stamp(r.ids, r.split, r.mutual, r.direct, r.pooled, r.counts)
                                     for r in records], observed=[r.observed for r in records],
                           scores=scores, single=single, none=empty)
    jo.isolated(exports, exam)
    return dict(cutoff=local.cutoff, cases=cases)


def run(folder):
    groups, bank, manifest = data.schools(folder)
    exam = data.questions(groups, 7)
    far = teach(bank)
    schools = []
    for seed in range(27852, 27860):
        start, extra, draw = data.lesson(groups, seed)
        teachers = [teach(start[side::2]) for side in range(2)]
        for side in (0, 1):
            offered = {mode: [offer(seed, side, i, mode, teachers[side][i], teachers[1-side][i],
                                    far[i]) for i in range(2)] for mode in MODES}
            questions = exam[side::2].reshape(-1, exam.shape[-1])
            gold = np.repeat(np.arange(len(exam)//2), exam.shape[1])
            local = start[side::2, 20:]
            updated = np.concatenate([local, extra[side::2]], axis=1)
            phases = [phase(x, offered, questions, gold) for x in (local, updated)]
            schools.append(dict(seed=seed, draw=draw, side=side, phases=phases))
    return dict(schema='vw-utility-1', published=0, data=jo.digest(jo.wire(manifest)+b'\n'),
                schools=schools)


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('usage: utility11jy.py INPUT_DIRECTORY')
    print(jo.wire(run(sys.argv[1])).decode())
