"""Known-panel diagnosis of paired refitting. All reference decisions stay frozen."""
import json
import sys
import numpy as np
from vibeweights import refit11kj as lab

if __package__:
    from . import pair11kg as previous
else:
    import pair11kg as previous

study, jo, kg = previous.study, previous.jo, lab.kg
KG = '0021abb607a161ec19e6cdb0f313b227d87b824863de6b08bd6525d2a602f13d'
MODES = ('half', 'tenth', 'none')


def evaluate(model, initial, extra, offers, ref, exam, gold):
    exports, cases = [], {}
    own = lab.rebuild(model, initial, extra, [])
    baseline = kg.predict(exam, own)[0] == gold
    cutoffs = None
    for name, sources in offers.items():
        banks, truth = zip(*sources, strict=True)
        choice, trials = lab.learn(model, initial, extra, banks)
        old = ref['cases'][name]
        if (cutoffs is not None and cutoffs != choice.cutoffs
                or old['order'] != choice.order or ref['cutoff'][-1] != choice.cutoffs[-1]):
            raise ArithmeticError('different KG reference')
        cutoffs = choice.cutoffs
        scores = {}
        for policy in [*kg.ACTIONS, 'halfsplit', *choice.selected]:
            updates = choice.contributions(policy)
            score, head = study.measure(own, updates, truth[:len(updates)], exam, gold, baseline)
            if policy in choice.selected:
                scores[policy] = score
            elif score != old['scores'][policy]:
                raise ArithmeticError('different KG control')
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
        cases[name] = dict(folds=trials, order=choice.order, selected=choice.selected,
                           scores=scores, first=survivors[0], single=survivors[1])
    jo.isolated(exports, exam)
    return dict(cutoff=cutoffs, cases=cases)


def run(folder):
    kd = previous.previous
    raw = (kd.ARCHIVE/'kg.json').read_bytes()
    if jo.digest(raw) != KG:
        raise ValueError('unexpected KG archive')
    reference = json.loads(raw)
    model = kd.load(kd.ARCHIVE/'kd_fit.json')
    groups, _, manifest = study.data.schools(folder)
    if jo.digest(jo.wire(manifest)+b'\n') != kd.DATA:
        raise ValueError('different author panels')
    exam = study.data.questions(groups, 9)
    schools = []
    for seed in range(27868, 27876):
        start, extra, draw = study.data.lesson(groups, seed, prefix='kg')
        teachers = [study.teach(start[side::2]) for side in range(2)]
        for side in (0, 1):
            ref = reference['schools'][len(schools)]
            if (seed, draw, side) != (ref['seed'], ref['draw'], ref['side']):
                raise ArithmeticError('different reference school')
            offered = {mode: [study.offer(seed, side, i, mode, teachers[side][i],
                                          teachers[1-side][i], None, prefix='kg')
                              for i in range(2)] for mode in MODES}
            questions = exam[side::2].reshape(-1, exam.shape[-1])
            gold = np.repeat(np.arange(len(exam)//2), exam.shape[1])
            result = evaluate(model, start[side::2, 20:], extra[side::2], offered, ref, questions, gold)
            schools.append(dict(seed=seed, draw=draw, side=side, **result))
    return dict(schema='vw-refit-1', published=0, data=kd.DATA, fit=kd.FIT, kg=KG, schools=schools)


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('usage: refit11kj.py INPUT_DIRECTORY')
    print(jo.wire(run(sys.argv[1])).decode())
