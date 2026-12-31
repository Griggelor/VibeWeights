"""First home evaluation of the frozen assessor, with fixed-strength controls."""
import json
from pathlib import Path
import sys

import numpy as np

from vibeweights import outcome11kd as lab
if __package__:
    from . import utility11jy as study
else:
    import utility11jy as study

jy = lab.jy
jo = study.jo
ARCHIVE = Path(__file__).resolve().parents[1]/'docs/evidence/pt11/utility11jy'
FIT = 'c7923c29760ab23abc3470cf4a5d1caddf191fbb45cf3cbd036c2280c6302b90'
DATA = '2c65a50bf5d7efd4bad7b20d0d91f5027789e93f774e4620fc4cf2e0977b768b'


def load(path):
    raw = Path(path).read_bytes()
    if jo.digest(raw) != FIT:
        raise ValueError('unexpected KD weights')
    return lab.Assessor.restore(json.loads(raw))


def decide(model, local, bank, price=1, method='quadratic'):
    ids, _, features = lab.describe(local, bank)
    return bank, ids, model.choose(ids, features, price, method)


def choices(model, prepared, bank):
    local = prepared[0]
    ids, split, features = lab.describe(local, bank)
    def fixed(level):
        return bank, ids, np.where(ids >= 0, level, 0).astype(np.int64)
    def learned(price=1, method='quadratic'):
        return bank, ids, model.choose(ids, features, price, method)
    result = dict(kd=learned(), kd2=learned(2), kd4=learned(4),
                  linear=learned(method='linear'), constant=learned(method='constant'),
                  quarter=fixed(1), half=fixed(2), ju=fixed(4), double=fixed(8),
                  split=fixed(4*split), halfsplit=fixed(2*split))
    record = jy.estimate(prepared, bank)
    if not np.array_equal(record.ids, ids):
        raise ArithmeticError('different JY proposals')
    result['jy'] = bank, ids, record.choose()
    return result


def phase(model, lessons, offered, exam, gold):
    prepared = jy.prepare(lessons)
    own = prepared[0].own
    base = study.predict(exam, own)[0] == gold
    exports, cases = [], {}
    for mode, offers in offered.items():
        if len(offers) != 2:
            raise ValueError('study requires two sources per case')
        banks, truth = zip(*offers, strict=True)
        arms = [choices(model, prepared, bank) for bank in banks]
        for arm, bank, oracle in zip(arms, banks, truth, strict=True):
            arm['oracle'] = bank, oracle, 2*(oracle >= 0)
        scores = {}
        for key in ['own', *arms[0]]:
            contrib = [] if key == 'own' else [a[key] for a in arms]
            scores[key], head = study.measure(own, contrib, truth[:len(contrib)], exam, gold, base)
            if key == 'kd':
                if not np.array_equal(head, jy.compile_head(own, reversed(contrib))):
                    raise ArithmeticError('order changed transfer')
                exports.append(head)
        # Refit without held-out folds. Re-evaluate each remaining source in isolation.
        local = jy.Local.fit(lessons.copy())
        for i, bank in enumerate(banks):
            direct = decide(model, local, bank)
            score, head = study.measure(local.own, [direct], [truth[i]], exam, gold, base)
            if not np.array_equal(head, jy.compile_head(own, [arms[i]['kd']])):
                raise ArithmeticError('residual donor effect')
            exports.append(head)
            if i == 1:
                single = score
        empty, head = study.measure(local.own, [], [], exam, gold, base)
        if not np.array_equal(head, own):
            raise ArithmeticError('withdrawal failed')
        exports.append(head)
        cases[mode] = dict(scores=scores, single=single, none=empty)
    jo.isolated(exports, exam)
    return dict(cutoff=prepared[0].cutoff, cases=cases)


def run(folder):
    model = load(ARCHIVE/'kd_fit.json')
    groups, bank, manifest = study.data.schools(folder)
    if jo.digest(jo.wire(manifest)+b'\n') != DATA:
        raise ValueError('unexpected study data')
    exam = study.data.questions(groups, 8)
    far = study.teach(bank)
    schools = []
    for seed in range(27860, 27868):
        start, extra, draw = study.data.lesson(groups, seed, prefix='kd')
        teachers = [study.teach(start[side::2]) for side in range(2)]
        for side in (0, 1):
            offered = {mode: [study.offer(seed, side, i, mode, teachers[side][i],
                                          teachers[1-side][i], far[i], prefix='kd')
                              for i in range(2)] for mode in study.MODES}
            early = {name: offered[name] for name in ('half', 'none')}
            questions = exam[side::2].reshape(-1, exam.shape[-1])
            gold = np.repeat(np.arange(len(exam)//2), exam.shape[1])
            local = start[side::2, 20:]
            updated = np.concatenate([local, extra[side::2]], axis=1)
            phases = [phase(model, local, early, questions, gold),
                      phase(model, updated, offered, questions, gold)]
            schools.append(dict(seed=seed, draw=draw, side=side, phases=phases))
    return dict(schema='vw-assess-1', published=0, data=DATA, fit=FIT, schools=schools)


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('usage: assess11kd.py INPUT_DIRECTORY')
    print(jo.wire(run(sys.argv[1])).decode())
