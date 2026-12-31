"""Paired feedback study on the final disjoint JZ author panel."""
import sys
import numpy as np
from vibeweights import pair11kg as lab

if __package__:
    from . import assess11kd as previous
else:
    import assess11kd as previous

study, jo = previous.study, previous.jo


def evaluate(model, initial, extra, offers, exam, gold):
    exports, cases = [], {}
    own = lab.rebuild(model, initial, extra, [])
    baseline = lab.predict(exam, own)[0] == gold
    cutoffs = None
    for name, sources in offers.items():
        banks, truth = zip(*sources, strict=True)
        choice = lab.learn(model, initial, extra, banks)
        if cutoffs is not None and cutoffs != choice.cutoffs:
            raise ArithmeticError('source affected the local fit')
        cutoffs = choice.cutoffs
        scores = {}
        for policy in [*lab.ACTIONS, 'halfsplit', 'oracle', *choice.selected]:
            if policy == 'oracle':
                updates = [(b, ids, 2*(ids >= 0)) for b, ids in zip(banks, truth, strict=True)]
            else:
                updates = choice.contributions(policy)
            scores[policy], head = study.measure(own, updates, truth[:len(updates)], exam, gold, baseline)
            if policy == 'kg':
                if not np.array_equal(head, choice.head()):
                    raise ArithmeticError('different selected deployment')
                exports.append(head)
        survivors = []
        for i, update in enumerate(choice.contributions('separate')):
            score, alone = study.measure(own, [update], [truth[i]], exam, gold, baseline)
            if not np.array_equal(alone, lab.rebuild(model, initial, extra, [banks[i]])):
                raise ArithmeticError('withdrawn source affected survivor')
            survivors.append(score)
            exports.append(alone)
        if not np.array_equal(own, choice.head('own')):
            raise ArithmeticError('full withdrawal changed the local model')
        exports.append(own)
        cases[name] = dict(effects=choice.effects, order=choice.order, selected=choice.selected,
                           scores=scores, first=survivors[0], single=survivors[1])
    jo.isolated(exports, exam)
    return dict(cutoff=cutoffs, cases=cases)


def run(folder):
    model = previous.load(previous.ARCHIVE/'kd_fit.json')
    groups, bank, manifest = study.data.schools(folder)
    if jo.digest(jo.wire(manifest)+b'\n') != previous.DATA:
        raise ValueError('different author panels')
    exam = study.data.questions(groups, 9)
    far = study.teach(bank)
    schools = []
    for seed in range(27868, 27876):
        start, extra, draw = study.data.lesson(groups, seed, prefix='kg')
        teachers = [study.teach(start[side::2]) for side in range(2)]
        for side in (0, 1):
            offered = {mode: [study.offer(seed, side, i, mode, teachers[side][i],
                                          teachers[1-side][i], far[i], prefix='kg')
                              for i in range(2)] for mode in study.MODES}
            questions = exam[side::2].reshape(-1, exam.shape[-1])
            gold = np.repeat(np.arange(len(exam)//2), exam.shape[1])
            result = evaluate(model, start[side::2, 20:], extra[side::2], offered, questions, gold)
            schools.append(dict(seed=seed, draw=draw, side=side, **result))
    return dict(schema='vw-pair-1', published=0, data=previous.DATA, fit=previous.FIT, schools=schools)


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('usage: pair11kg.py INPUT_DIRECTORY')
    print(jo.wire(run(sys.argv[1])).decode())
