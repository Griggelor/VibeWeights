"""Decompose the registered KG choices. No model selection or new data."""
import json
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path[:0] = [str(ROOT/'src'), str(ROOT/'scripts')]
import pair11kg as kg

lab, study, jo = kg.lab, kg.study, kg.jo
ARCHIVE = '0021abb607a161ec19e6cdb0f313b227d87b824863de6b08bd6525d2a602f13d'
MODES = ('half', 'tenth', 'none')


def read_archive(raw):
    if jo.digest(raw) != ARCHIVE:
        raise ValueError('different KG record')
    doc = json.loads(raw)
    if (doc['schema'] != 'vw-pair-1' or doc['data'] != kg.previous.DATA
            or doc['fit'] != kg.previous.FIT or len(doc['schools']) != 16):
        raise ValueError('different KG provenance')
    return doc


def changes(old, new):
    total = np.zeros(3, dtype=np.int64)
    for (bank, ids, levels), (other, now, strengths) in zip(old, new, strict=True):
        if not np.array_equal(bank, other):
            raise ValueError('changed donor weights')
        active = (levels > 0) | (strengths > 0)
        remapped, rescaled = (ids != now) & active, levels != strengths
        total += [remapped.sum(), rescaled.sum(), (remapped & rescaled).sum()]
    return total.tolist()


def case(model, initial, extra, old, offers, ref, exam, gold):
    banks, truth = zip(*offers, strict=True)
    # Replay only the original lesson-based decisions as a consistency check.
    replay = lab.learn(model, initial, extra, banks)
    if (replay.order != ref['order'] or replay.effects != ref['effects']
            or replay.selected != ref['selected']):
        raise ArithmeticError('different KG lesson or choice')
    pair = ref['selected']['kg']
    lesson = ref['effects'][5*pair[0]+pair[1]]
    # In all three evaluations the indices come from the frozen KG archive.
    prior = [lab._rules(model, old, bank)[i] for bank, i in zip(banks, pair, strict=True)]
    revised = [menu[i] for menu, i in zip(replay.menus, pair, strict=True)]
    points = {}
    for key, local, contributions in [('before', old.own, []), ('after', replay.own, []),
                                      ('old', old.own, prior), ('frozen', replay.own, prior),
                                      ('final', replay.own, revised)]:
        base = lab.predict(exam, local)[0] == gold
        score, head = study.measure(local, contributions, truth[:len(contributions)], exam, gold, base)
        if score[0]-int(base.sum()) != score[1]-score[2]:
            raise ArithmeticError('unbalanced outcome')
        if not any(pair) and not np.array_equal(head, local):
            raise ArithmeticError('effect despite abstention')
        points[key] = score
    if points['after'] != ref['scores']['own'] or points['final'] != ref['scores']['kg']:
        raise ArithmeticError('different archived KG result')
    if points['old'][4:11] != points['frozen'][4:11]:
        raise ArithmeticError('frozen contributions changed')
    return dict(pair=pair, lesson=lesson, changed=changes(prior, revised), **points)


def run(folder):
    archive = read_archive((HERE/'kg.json').read_bytes())
    model = kg.previous.load(HERE/'kd_fit.json')
    groups, _, manifest = study.data.schools(folder)
    data = jo.wire(manifest)+b'\n'
    if data != (HERE/'jz.json').read_bytes() or jo.digest(data) != archive['data']:
        raise ValueError('different JZ input or partition')
    exam = study.data.questions(groups, 9)
    schools = []
    for seed in range(27868, 27876):
        start, extra, draw = study.data.lesson(groups, seed, prefix='kg')
        teachers = [study.teach(start[s::2]) for s in range(2)]
        for side in (0, 1):
            ref = archive['schools'][len(schools)]
            if (seed, side, draw) != (ref['seed'], ref['side'], ref['draw']):
                raise ValueError('different school')
            initial, later = start[side::2, 20:], extra[side::2]
            old = lab.jy.Local.fit(initial)
            updated = lab.jy.Local.fit(np.concatenate((initial, later), axis=1))
            cutoffs = [old.cutoff, updated.cutoff]
            if cutoffs != ref['cutoff']:
                raise ArithmeticError('different threshold')
            questions = exam[side::2].reshape(200, -1)
            gold = np.arange(200)//10
            cases = {}
            for mode in MODES:
                offers = [study.offer(seed, side, i, mode, teachers[side][i],
                                      teachers[1-side][i], None, prefix='kg') for i in range(2)]
                cases[mode] = case(model, initial, later, old, offers, ref['cases'][mode],
                                   questions, gold)
            schools.append(dict(seed=seed, side=side, draw=draw, cutoff=cutoffs, cases=cases))
    all_cases = [c for s in schools for c in s['cases'].values()]
    if (len(all_cases) != 48 or sum(any(c['pair']) for c in all_cases) != 12
            or sum(c['lesson'][0]-c['lesson'][1] for c in all_cases) != 58
            or sum(c['final'][0]-c['after'][0] for c in all_cases) != 1):
        raise ArithmeticError('unexpected KG controls')
    return dict(schema='vw-diagnosis-1', published=0, data=archive['data'],
                fit=archive['fit'], kg=ARCHIVE, schools=schools)


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('usage: diagnose_ki.py INPUT_DIRECTORY')
    print(jo.wire(run(sys.argv[1])).decode())
