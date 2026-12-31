"""PT11LA development study on KK/KL and optionally KS. Aggregate counts only."""
import argparse
from collections import Counter, defaultdict
from io import BytesIO
import json
from pathlib import Path
from random import Random
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np

from vibeweights import sparse11la as la
from vibeweights.portable11jo import pack, predict

if __package__:
    from . import project11kq as kq, pools11ks as ks
else:
    import project11kq as kq
    import pools11ks as ks

kl = kq.kl
TEACHERS = ('sparse', 'project', 'mutual')


def detached(students, lessons):
    """Continue in a fresh interpreter with neither teacher nor teaching responses."""
    data = BytesIO()
    np.savez(data, students=students, lessons=lessons)
    with TemporaryDirectory() as work:
        result = subprocess.run([sys.executable, '-I', '-B', '-W', 'error', la.__file__],
                                cwd=work, input=data.getvalue(), capture_output=True,
                                check=True, timeout=120)
    history = np.load(BytesIO(result.stdout), allow_pickle=False)
    if (history.shape != (10, *students.shape) or history.dtype != np.int64
            or int(history.min()) < -32768 or int(history.max()) > 32768):
        raise ValueError('incompatible student history')
    return np.concatenate((students[None], history))


def effects(out, base, gold):
    repair = int(((out == gold) & (base != gold)).sum())
    harm = int(((out != gold) & (base == gold)).sum())
    return dict(n=len(out), hits=int((out == gold).sum()), changed=int((out != base).sum()),
                repairs=repair, harms=harm, net=repair-harm, four=repair-4*harm)


class Ledger:
    def __init__(self):
        self.scores = defaultdict(Counter)
        self.margins = defaultdict(Counter)
        self.cost = Counter()
        self.sharing = defaultdict(Counter)

    def compare(self, phase, mode, school, answers, gold, main, base):
        for name, out in answers.items():
            self.scores[f'{phase}/{mode}/{name}'].update(effects(out, answers[base], gold))
            if name != main:
                self.margins[f'{phase}/{mode}/{main}-{name}'][school] += (
                    int((answers[main] == gold).sum()) - int((out == gold).sum()))

    def finish(self):
        comparisons = {}
        for key, schools in self.margins.items():
            values = sorted(schools.values())
            comparisons[key] = dict(net=sum(values), wins=sum(v > 0 for v in values),
                                    losses=sum(v < 0 for v in values), schools=len(values),
                                    drop_two=sum(values[:-2]) if len(values) > 2 else None)
        return dict(scores=dict(self.scores), schools=comparisons,
                    competition=dict(self.sharing), cost=self.cost)


def probes(own, rows, proposed, selected, batch, gold, local, joint, audit):
    """Ablate a whole canonical direction, once with frozen and once with open slots."""
    solo = []
    for j in range(len(rows)):
        fixed, rewon = la.remove(proposed, selected, j)
        single = np.zeros_like(proposed)
        single[:, j] = proposed[:, j]
        alone, removed, replaced = [
            predict(batch, la.compile_head(own, rows, weights))[0]
            for weights in (single, fixed, rewon)]
        solo.append(alone)
        changed = replaced != joint
        touched = (selected != rewon).any(axis=1)
        audit.update(rows=1, active_rows=int(selected[:, j].any()),
                     both_signs=int(np.count_nonzero(selected[:, j]) == 2),
                     new_edges=int(np.count_nonzero(rewon != fixed)),
                     newly_contested=int((rewon != fixed).any()),
                     drop_trials=len(gold), frozen_changes=int((joint != removed).sum()),
                     reallocation_changes=int((removed != replaced).sum()),
                     drop_changes=int(changed.sum()),
                     wins_by_untouched=int((changed & ~touched[replaced]).sum()),
                     drop_repairs=int(((joint != gold) & (replaced == gold)).sum()),
                     drop_harms=int(((joint == gold) & (replaced != gold)).sum()))
    individual = np.asarray(solo, dtype=np.int64).reshape(-1, len(gold))
    novel = (joint != local) & (individual != joint).all(axis=0)
    audit.update(joint_trials=len(gold), joint_changes=int((joint != local).sum()),
                 joint_new_winner=int(novel.sum()),
                 joint_only_change=int((novel & (individual == local).all(axis=0)).sum()),
                 joint_new_correct=int((novel & (joint == gold)).sum()),
                 joint_new_harm=int((novel & (local == gold)).sum()))


def direct(lessons, bank, own, batch, truth, audit):
    original, rows, controls, proposed, selected = la.project(lessons, bank)
    if not np.array_equal(own, original):
        raise ArithmeticError('different local reference')
    ids = kl.jy.ju.links(own, bank, 0)['mutual']
    mutual = kl.jy.compile_head(own, [(bank, ids, 2*(ids >= 0).astype(np.int64))])
    heads = dict(own=own, mutual=mutual, project=controls['project'][0],
                 single=controls['single'][0], proposed=la.compile_head(own, rows, proposed),
                 positive=la.compile_head(own, rows, selected.clip(min=0)),
                 sparse=la.compile_head(own, rows, selected))
    out = {k: predict(batch, h)[0] for k,h in heads.items()}
    audit.update(projections=1, direct_predictions=len(heads)*len(truth),
                 ablation_predictions=3*len(rows)*len(truth), dots=lessons.shape[0]*lessons.shape[1]*len(rows),
                 dense_edges=int(np.count_nonzero(controls['project'][1])),
                 proposed_edges=int(np.count_nonzero(proposed)),
                 positive_edges=int((selected > 0).sum()), negative_edges=int((selected < 0).sum()),
                 contested_slots=int(((proposed > 0).sum(axis=1) > 1).sum()
                                     + ((proposed < 0).sum(axis=1) > 1).sum()))
    probes(own, rows, proposed, selected, batch, truth, out['own'], out['sparse'], audit)
    return heads, out


def evaluate(ledger, school, local, banks, exam=None, prior=None):
    if (local.shape != (8,26,2048) or tuple(banks) != kl.MODES
            or any(w.shape != (8,2048) for w in banks.values())
            or (exam is not None and exam.shape != (8,10,2048))):
        raise ValueError('incompatible schedule')
    gold = np.arange(8).repeat(2)
    teachers, exports, references = {}, [], []
    for t in range(12):
        n = 2+2*t
        lessons = local[:, :n]
        batch = local[:, n:n+2].reshape(-1,2048)
        own = kl.teach(lessons)
        references.append(own)
        clear, rows, _, _, selected = la.project(lessons, None)
        if rows.size or selected.size or pack(la.compile_head(clear, rows, selected)) != pack(own):
            raise ArithmeticError('failed clean rebuild')
        ledger.cost.update(clean_rebuilds=1)
        for mode, bank in banks.items():
            if prior is not None and (kl.jo.stamp(own) != prior[t]['own'][0]
                    or kl.jo.stamp(bank) != prior[t]['cases'][mode]['revision']):
                raise ValueError('incompatible KL revision')
            heads, answers = direct(lessons, bank, own, batch, gold, ledger.sharing[mode])
            ledger.compare('direct', mode, school, answers, gold, 'sparse', 'own')
            exports.append(heads['sparse'])
            if t == 0:
                teachers.update({(mode, k): heads[k] for k in TEACHERS})

    probe = exam if exam is not None else local[:, -2:]
    kl.jo.isolated(exports, probe.reshape(-1,2048))
    ledger.cost.update(portable_heads=len(exports), portable_predictions=len(exports)*probe.shape[1]*8)
    exports.clear()
    teachers.update({('local', 'self'): references[0], ('local', 'hard'): np.zeros_like(own)})
    students = np.stack([la.student(local[:, :6], teacher) for teacher in teachers.values()])
    order = list(teachers)
    del teachers
    history = detached(students, local[:, 6:])
    ledger.cost.update(receivers=1, students=len(students), updates=10*len(students),
                       teacher_responses=32*(len(students)-1),
                       student_bytes=len(pack(students[0])), restarts=1)
    retention = {}
    for step, group in enumerate(history):
        t = 2+step
        models = dict(zip(order, group, strict=True))
        exports.extend(group)
        checkpoints = []
        if t < 12:
            checkpoints.append(('later', local[:, 2+2*t:4+2*t], gold))
        if exam is not None and t in (2,12):
            checkpoints.append((f'fixed{t}', exam, np.arange(8).repeat(10)))
        for phase, questions, truth in checkpoints:
            batch = questions.reshape(-1,2048)
            own = references[t] if t < 12 else kl.teach(local)
            baseline = dict(own=predict(batch, own)[0])
            answers = {key: predict(batch, w)[0] for key,w in models.items()}
            ledger.cost.update(post_predictions=(len(answers)+1)*len(truth))
            for mode in kl.MODES:
                out = baseline | {k: answers['local',k] for k in ('self','hard')}
                out.update({k: answers[mode,k] for k in TEACHERS})
                ledger.compare(phase, mode, school, out, truth, 'sparse', 'self')
                if phase == 'later' and t in (2,11):
                    ledger.compare(f'later{t}', mode, school, out, truth, 'sparse', 'self')
                if phase == 'fixed2':
                    retention[mode] = (out['sparse'] == truth) & (out['self'] != truth)
                if phase == 'fixed12':
                    before = retention[mode]
                    ledger.sharing[mode].update(
                        initial_repairs=int(before.sum()),
                        still_correct=int((before & (out['sparse'] == truth)).sum()),
                        still_exclusive=int((before & (out['sparse'] == truth)
                                             & (out['self'] != truth)).sum()))
    kl.jo.isolated(exports, probe.reshape(-1,2048))
    ledger.cost.update(portable_heads=len(exports), portable_predictions=len(exports)*probe.shape[1]*8)


def run(folder, originals=None):
    raw = (Path(folder)/'kl.json').read_bytes()
    if kl.jo.digest(raw) != kq.KL:
        raise ValueError('different KL reference')
    prior = json.loads(raw)['schools']
    train, exam = kl.pools(folder)
    kk = Ledger()
    for j, examples in enumerate(train):
        seed = 28100+j
        for side, local, _, banks in kl.prepare(examples, seed):
            evaluate(kk, seed, local, banks, exam[j,side::2], prior[2*j+side]['stages'])
    result = dict(schema='vw-sparse-1', published=0, development=True,
                  kl=kq.KL, kk=kk.finish())
    if originals is not None:
        _, native, foreign = ks.build(originals)
        fresh = Ledger()
        for j in range(16):
            seed = 28300+j
            order = Random(f'ks-{seed}').sample(range(8),8)
            a, b = kl.teach(native[j,:,:10])[order], kl.teach(foreign[j])[order]
            banks = dict(all=a, half=np.vstack((a[:4],b[4:])), none=b)
            evaluate(fresh, seed, native[j,:,10:], banks)
        result['ks'] = fresh.finish()
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--originals', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    payload = kl.jo.wire(run(args.folder, args.originals)) + b'\n'
    args.output.parent.mkdir(exist_ok=True, parents=True)
    with args.output.open('xb') as out:
        out.write(payload)


if __name__ == '__main__':
    main()
