"""Diagnose the preselected KG decisions, independently of the learner."""
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import runpy
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
KG = runpy.run_path(str(HERE/'verify_kg.py'))
JY, KD, wire = KG['JY'], KG['KD'], KG['wire']
ARCHIVE = '0021abb607a161ec19e6cdb0f313b227d87b824863de6b08bd6525d2a602f13d'


def bound(path, stamp):
    data = path.read_bytes()
    if sha256(data).hexdigest() != stamp:
        raise ValueError('KI source archive changed')
    return json.loads(data)


def diagnose(model, old, updated, offers, extra, exam, gold, record):
    # Reconstruct the selection experiment, but only apply the archived choice.
    check = KG['case'](model, old, updated, offers, extra, exam, gold)
    if wire(check) != wire(record):
        raise ValueError('KI selection does not reconstruct')
    pair = record['selected']['kg']
    lesson = record['effects'][5*pair[0]+pair[1]]

    def selected(local):
        selected_rows = []
        for (bank, truth), policy in zip(offers, pair, strict=True):
            ids, features = KD['inputs'](local, bank)
            if policy < 3:
                scale = policy * (ids >= 0)
            else:
                scale = KD['policies'](model, ids, features)[{3: 'kd2', 4: 'kd'}[policy]][1]
            selected_rows.append((bank, truth, (ids, scale)))
        return selected_rows

    def score(local, rows):
        baseline = KG['dot'](exam, local[1]).argmax(axis=1) == gold
        return JY['measure'](local[1], exam, gold, baseline, rows)

    initial = selected(old)
    current = selected(updated)
    counters = [0, 0, 0]
    for former, later in zip(initial, current, strict=True):
        for i, a, j, b in zip(*former[2], *later[2], strict=True):
            if a or b:
                counters[0] += int(i != j)
                counters[1] += int(a != b)
                counters[2] += int(i != j and a != b)
    final = score(updated, current)
    after = score(updated, [])
    if final != record['scores']['kg'] or after != record['scores']['own']:
        raise ValueError('KI final state not identical to KG')
    prior = score(old, initial)
    frozen = score(updated, initial)
    before = score(old, [])
    if not any(pair) and (prior[:4] != before[:4] or frozen[:4] != after[:4]
                          or final[:4] != after[:4] or any(counters)):
        raise ValueError('KI no-op altered a decision')
    return dict(pair=pair, lesson=lesson, old=prior, frozen=frozen, final=final,
                before=before, after=after, changed=counters)


def expected(folder):
    archive = bound(HERE/'kg.json', ARCHIVE)
    model = bound(HERE/'kd_fit.json', KG['MODEL'])
    groups, _, manifest = JY['JZ']['build'](folder)
    if (wire(bound(HERE/'jz.json', KG['DATA'])) != wire(manifest)
            or archive['fit'] != KG['MODEL'] or archive['data'] != KG['DATA']):
        raise ValueError('KI input lineage mismatch')
    schools = []
    for school in archive['schools']:
        seed, side = school['seed'], school['side']
        draws = [Random('kg-%d-%d' % (seed, k)).sample(range(len(g[0])), 32)
                 for k, g in enumerate(groups)]
        signature = sha256(wire(draws)).hexdigest()
        samples = np.stack([g[0][choice] for g, choice in zip(groups, draws, strict=True)])
        local = samples[side::2, 20:32].astype(np.int64)
        extra = np.array([g[1][:6] for g in groups[side::2]], dtype=np.int64)
        exam = np.concatenate([g[4][:10] for g in groups[side::2]]).astype(np.int64)
        truth = np.arange(200) // 10
        old = KD['local_model'](local)
        revised = KD['local_model'](np.column_stack([local, extra]))
        cutoffs = [old[2], revised[2]]
        if signature != school['draw'] or cutoffs != school['cutoff']:
            raise ValueError('KI training inputs differ')
        offers = {name: [] for name in ('half', 'tenth', 'none')}
        for index in (0, 1):
            order = Random('kg-map-%d-%d-%d' % (seed, side, index)).sample(range(20), 20)
            data = samples[:, 10*index:10*index+10].astype(np.int64)
            native = KG['fit'](data[side::2])[order]
            other = KG['fit'](data[1-side::2])[order]
            for mode in offers:
                length = JY['SIZES'][mode]
                bank = np.vstack([native[:length], other[length:]])
                slots = np.full(20, -1, dtype=np.int64)
                slots[order[:length]] = np.arange(length)
                offers[mode].append((bank, slots))
        cases = {mode: diagnose(model, old, revised, packets, extra, exam, truth, school['cases'][mode])
                 for mode, packets in offers.items()}
        schools.append(dict(seed=seed, side=side, draw=signature, cutoff=cutoffs, cases=cases))
    active = sum(any(c['pair']) for s in schools for c in s['cases'].values())
    if active != 12 or len(schools) != 16:
        raise ValueError('KI wrong scope')
    return dict(schema='vw-diagnosis-1', published=0, data=KG['DATA'], fit=KG['MODEL'],
                kg=ARCHIVE, schools=schools)


def verify(raw, result):
    if raw != wire(result)+b'\n':
        raise ValueError('KI diagnosis, decision or result changed')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('usage: verify_ki.py RECORD INPUTDIR')
    verify(Path(sys.argv[1]).read_bytes(), expected(sys.argv[2]))
    print('PT11KI OK: 48 cases, 12 selected pairs, 36 unchanged')
