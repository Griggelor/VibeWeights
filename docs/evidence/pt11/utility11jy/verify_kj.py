"""Recompute the KJ cross-validation and deploy only the selected strategies."""
from hashlib import sha256
from pathlib import Path
from random import Random
import runpy
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
KI = runpy.run_path(str(HERE/'verify_ki.py'))
KG, KD, JY, wire = (KI[key] for key in ('KG', 'KD', 'JY', 'wire'))
MODES = ('half', 'tenth', 'none')


def prepare(initial, extra):
    """Split by original time index, retaining class order within each column."""
    joint = np.concatenate([initial, extra], axis=1)
    folds = []
    for t in (0, 2, 4):
        offset = initial.shape[1]+t
        sample = np.delete(joint, (offset, offset+1), axis=1)
        full = KD['local_model'](sample)
        tests = extra[:, t:t+2].reshape(-1, extra.shape[-1])
        y = np.repeat(np.arange(len(extra)), 2)
        early = np.tile([t < 3, t+1 < 3], len(extra))
        before = KG['dot'](tests, full[1]).argmax(axis=1) == y
        folds.append((full, tests, y, early, before))
    return folds, KD['local_model'](joint)


def fold_table(model, fold, offers):
    local, x, y, early, baseline = fold
    # Truth is not needed for calibration. No source identities enter the table.
    options = [KG['options'](model, local, bank, np.full(len(bank), -1, dtype=np.int64))
               for bank, _ in offers]
    result = []
    for a, b in KG['PAIRS']:
        instructions = [options[0][KG['RULES'][a]], options[1][KG['RULES'][b]]]
        full = JY['measure'](local[1], x, y, baseline, instructions)[1:3]
        if early.all():
            partial = full
        elif early.any():
            partial = JY['measure'](local[1], x[early], y[early], baseline[early], instructions)[1:3]
        else:
            partial = [0, 0]
        result.append(full+partial)
    return result


def case(model, folds, updated, offers, exam, gold, reference):
    identities = [KG['identity'](bank) for bank, _ in offers]
    order = sorted(range(2), key=identities.__getitem__)
    if len(set(identities)) != 2 or order != reference['order']:
        raise ValueError('KJ source order mismatch')
    tables = [fold_table(model, fold, offers) for fold in folds]
    combined = np.sum(tables, axis=0).tolist()
    selection = KG['select'](combined, order)
    menus = [KG['options'](model, updated, *packet) for packet in offers]
    own = updated[1]
    baseline = KG['dot'](exam, own).argmax(axis=1) == gold

    def score(items):
        return JY['measure'](own, exam, gold, baseline, items)

    if score([]) != reference['scores']['own']:
        raise ValueError('KJ changed the final local model')
    for rule in ('quarter', 'half', 'kd', 'kd2', 'halfsplit', 'oracle'):
        if score([menu[rule] for menu in menus]) != reference['scores'][rule]:
            raise ValueError('KJ altered a KG control')
    scores = {}
    for name, pair in selection.items():
        items = [menu[KG['RULES'][action]] for menu, action in zip(menus, pair, strict=True)]
        scores[name] = score(items)
        if list(pair) == reference['selected'][name] and scores[name] != reference['scores'][name]:
            raise ValueError('KJ changed an identical action')
    left, right = selection['separate']
    return dict(order=order, folds=tables, selected=selection, scores=scores,
                first=score([menus[0][KG['RULES'][left]]]),
                single=score([menus[1][KG['RULES'][right]]]))


def expected(folder):
    archive = KI['bound'](HERE/'kg.json', KI['ARCHIVE'])
    model = KI['bound'](HERE/'kd_fit.json', KG['MODEL'])
    groups, _, manifest = JY['JZ']['build'](folder)
    if (wire(KI['bound'](HERE/'jz.json', KG['DATA'])) != wire(manifest)
            or archive['fit'] != KG['MODEL'] or archive['data'] != KG['DATA']):
        raise ValueError('KJ input lineage mismatch')
    schools = []
    for seed in range(27868, 27876):
        draws = [Random('kg-%d-%d' % (seed, k)).sample(range(len(g[0])), 32)
                 for k, g in enumerate(groups)]
        signature = sha256(wire(draws)).hexdigest()
        samples = np.array([group[0][ids] for group, ids in zip(groups, draws, strict=True)],
                           dtype=np.int64)
        teachers = [[KG['fit'](part) for part in np.split(samples[s::2, :20], 2, axis=1)]
                    for s in range(2)]
        for side in range(2):
            ref = archive['schools'][len(schools)]
            subset = groups[side::2]
            extra = np.array([g[1][:6] for g in subset], dtype=np.int64)
            folds, final = prepare(samples[side::2, 20:], extra)
            cutoffs = [f[0][2] for f in folds] + [final[2]]
            if ((seed, side, signature) != (ref['seed'], ref['side'], ref['draw'])
                    or cutoffs[-1] != ref['cutoff'][-1]):
                raise ValueError('KJ changed the sample or cutoff')
            exam = np.concatenate([g[4][:10] for g in subset]).astype(np.int64)
            truth = np.arange(200) // 10
            cases = {}
            for mode in MODES:
                offers = []
                count = JY['SIZES'][mode]
                for index in range(2):
                    order = Random('kg-map-%d-%d-%d' % (seed, side, index)).sample(range(20), 20)
                    bank = np.vstack([teachers[side][index][order[:count]],
                                      teachers[1-side][index][order[count:]]])
                    slots = np.full(20, -1, dtype=np.int64)
                    slots[order[:count]] = np.arange(count)
                    offers.append((bank, slots))
                cases[mode] = case(model, folds, final, offers, exam, truth, ref['cases'][mode])
            schools.append(dict(seed=seed, side=side, draw=signature, cutoff=cutoffs, cases=cases))
    return dict(schema='vw-refit-1', published=0, data=KG['DATA'], fit=KG['MODEL'],
                kg=KI['ARCHIVE'], schools=schools)


def verify(raw, result):
    if raw != wire(result)+b'\n':
        raise ValueError('KJ study, fold effects, selection or deployment mismatch')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('usage: verify_kj.py RECORD INPUTDIR')
    verify(Path(sys.argv[1]).read_bytes(), expected(sys.argv[2]))
    print('PT11KJ OK: 48 cases, 144 folds, 3600 paired trials')
