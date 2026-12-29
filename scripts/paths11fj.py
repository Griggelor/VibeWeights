"""Vergleiche vorab bewertete FD-Lernwege nach einem getrennten EL-Neustart."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from time import perf_counter
from tempfile import TemporaryDirectory

from vibeweights.paths11fj import FIXED, LOCAL, alternatives, comparison, eligible, predicted, probabilities
from vibeweights.world11eh import School
if __package__:
    from . import pivot11fd as fd
else:
    import pivot11fd as fd

ek = fd.ek
INPUTS = ('public', 'plan', 'forecast', 'teacher', 'part', 'full', 'hint', 'pool')


# Byte-identical local comparison required before enabling a W8 read.
LOCAL_DIGEST = '641789283a641b7277879805d18482ca3443262d74a246aff97541b5a9094d64'


def verify(raw):
    if sha256(raw).hexdigest() != LOCAL_DIGEST:
        raise ValueError('unrecognized local comparison')
    data = json.loads(raw)
    if not data['native_eligible'] or data['native_read'] or not eligible(
            data['panels'][p]['budgets']['bits']['comparison'] for p in fd.PANELS):
        raise ValueError('local comparison failed')
    return data


def continuation(public, name, bonus, budget, answer=None):
    """Same adaptive loop for the shadow and paid paths."""
    actor = fd.prefix(public['pool'], lambda i, q: public['paid'][i])
    zero = dict.fromkeys(actor.words, 0)
    if not bonus.keys() <= zero.keys():
        raise ValueError('unknown word')
    hints = zero | bonus
    if answer is None:
        contexts, chances = probabilities(actor)
    requests = []
    while budget == 'bits' or len(actor.log) < ek.LIMITS['calls']:
        left = ek.LIMITS['bits']-sum(fd.price(actor)) if budget == 'bits' else None
        values = zero if name == 'once' and requests else hints
        q = actor.next_question(remaining=left, hints=values)
        if q is None:
            break
        if q.kind != 'word':
            raise ValueError('unmatched tariff')
        requests.append(q.item)
        actor.answer(q, 'unknown' if answer is None else answer(q))
    sent, received = fd.price(actor)
    audit = dict(calls=len(actor.log), sent=sent, received=received, bits=sent+received)
    if answer is None:
        audit.update(estimate=predicted(contexts, chances, requests), forecast_path=fd.digest(requests))
        return audit
    school = School('inquiry', actor.router, ek.TERMS, ek.CUES, ('local',))
    for j, world in enumerate(actor.router.labels):
        for i, cue in enumerate(ek.CUES):
            school = school.record('inquiry', world, 'local', cue, 1, ek.TERMS[(i+j) % len(ek.TERMS)])
    raw = ek.Council.from_school(school).pack()
    audit.update(model=sha256(raw).hexdigest(), path=[fd.digest(w) for w in requests])
    return raw, audit


def forecasts(public, plan, arms):
    return dict(plan=fd.digest(plan), arms=fd.digest(arms), budgets={
        budget: {k: continuation(public, k, v, budget) for k, v in arms.items()}
        for budget in ek.LIMITS})


def freeze(root, front, evidence=None):
    fd.freeze(root, front)
    public, plan = fd.checked(root)
    forecast = forecasts(public, plan, alternatives(plan['local']))
    if evidence is None:
        fd.write(root, 'forecast', forecast)
    elif not plan['threshold'] or fd.digest(forecast) != evidence['panels'][root.name]['forecast']:
        raise ValueError('changed local selection')


def permit(out):
    plans = {p: fd.digest(fd.checked(out/p)[1]) for p in fd.PANELS}
    return ek.packed(dict(evidence=LOCAL_DIGEST, plans=plans))


def methods(root, plan, native):
    hints, traces = fd.controls(root, plan, native)
    if native and not traces:
        raise ValueError('missing native advice')
    return alternatives(plan['local']) | {k: hints[k] for k in fd.NATIVE if native}, traces


def extract(out, front, mode, reader=None):
    if (out/'eligible').read_bytes() != permit(out):
        raise ValueError('invalid native permit')
    for p in fd.PANELS:
        fd.absent(out/p/'exam.json', out/p/'teacher.json')
    for p in fd.PANELS:
        root = out/p
        start = perf_counter()
        fd.extract(root, front, mode, reader)
        print('FJTIME', mode, p, perf_counter()-start, file=sys.stderr, flush=True)
        if mode == 'full':
            public, plan = fd.checked(root)
            arms, _ = methods(root, plan, True)
            fd.write(root, 'forecast', forecasts(public, plan, arms))


def train(root, front, native=False):
    fd.absent(front, root/'exam.json')
    public, plan = fd.checked(root)
    arms, traces = methods(root, plan, native)
    forecast = fd.read(root, 'forecast')
    if ek.packed(forecast) != ek.packed(forecasts(public, plan, arms)):
        raise ValueError('changed forecast')
    local = dict(forecast, arms=fd.digest(alternatives(plan['local'])), budgets={
        b: {k: row[k] for k in LOCAL} for b, row in forecast['budgets'].items()})
    teacher = fd.read(root, 'teacher')
    fd.prefix(public['pool'], lambda i, q: fd.verify_answer(public['paid'][i], fd.reply(teacher, q)))
    rows = {}
    for budget in ek.LIMITS:
        rows[budget] = {}
        for name, bonus in arms.items():
            raw, row = continuation(public, name, bonus, budget, lambda q: fd.reply(teacher, q))
            path = root/(row['model']+'.el')
            if not path.exists():
                with path.open('xb') as f:
                    f.write(raw)
            if path.read_bytes() != raw:
                raise ArithmeticError('changed recipient')
            rows[budget][name] = row
    fd.write(root, 'receipts', dict(rows=rows, forecast=forecast, local_forecast=fd.digest(local), reads={
        k: {a:b for a,b in t.items() if a != 'pieces'} for k,t in traces.items()}))


def tuition(rows, forecasts_by_arm, budget, names=LOCAL):
    if set(rows) != set(names) or rows.keys() != forecasts_by_arm.keys():
        raise ValueError('incomplete arms')
    for row in (*rows.values(), *forecasts_by_arm.values()):
        if (any(type(row[k]) is not int or row[k] < 0 for k in ('sent','received','bits','calls'))
                or row['bits'] != row['sent'] + row['received']
                or row[budget] > ek.LIMITS[budget]
                or any(row[k] != rows['none'][k] for k in ('sent','received','calls'))):
            raise ArithmeticError('unequal or excessive tuition')
    for row in rows.values():
        if len(set(row['path'])) != len(row['path']) or len(row['path']) + fd.PREFIX != row['calls']:
            raise ValueError('invalid path')


def outcomes(recipient, exam):
    known = [(s, y) for s, y, kind in exam['reserve'] if kind == 'novel']
    return {i for i, (s, y) in enumerate(known)
            if recipient.ask('inquiry', s, ek.CUES[0], ek.TERMS[0], ek.TERMS[1]).expert == y}


def assess(root, front):
    fd.absent(front, *(root/(k+'.json') for k in INPUTS))
    exam, data = fd.read(root, 'exam'), fd.read(root, 'receipts')
    forecast = data['forecast']
    if set(data['rows']) != set(ek.LIMITS) or forecast['budgets'].keys() != ek.LIMITS.keys():
        raise ValueError('incomplete budgets')
    result = dict(plan=forecast['plan'], forecast=fd.digest(forecast), exam=fd.digest(exam), budgets={})
    names = LOCAL
    if data['reads']:
        names += fd.NATIVE
        result['reads'] = data['reads']
    for budget, rows in data['rows'].items():
        estimates = forecast['budgets'][budget]
        tuition(rows, estimates, budget, names)
        stats = {}
        for name in names:
            row = rows[name]
            pin = row['model']
            recipient = ek.Council.unpack((root/(pin+'.el')).read_bytes(), pin)
            score = ek.assessment(recipient, exam)
            solved = outcomes(recipient, exam)
            if (len(solved) != score['right'] or len(exam['old']) != 9
                    or sum(score[k] for k in ('right','wrong','missing')) != 36
                    or score['false'] + score['abstained'] != 15):
                raise ArithmeticError('incomplete assessment')
            if name == 'none':
                base = score
                reference = solved
            baseline = rows['none']
            positions = sum(a != b for a,b in zip(row['path'], baseline['path'], strict=True))
            different = len(set(row['path']) - set(baseline['path']))
            changed = score['pin'] != base['pin']
            effective = (positions >= 2 and different > 0 and pin != baseline['model'] and changed)
            safe = not any(score[k] for k in ('wrong','false','old_missed'))
            stats[name] = dict({k: v for k, v in score.items() if k != 'groups'},
                model=pin, path=fd.digest(row['path']), positions=positions, replaced=different,
                gained=len(solved-reference), lost=len(reference-solved), effective=effective,
                safe_gain=effective and safe and score['cost'] < base['cost'],
                estimate=estimates[name]['estimate'])
        result['budgets'][budget] = dict(
            price={k: rows['none'][k] for k in ('bits','sent','received','calls')},
            forecast_price={k: estimates['none'][k] for k in ('bits','sent','received','calls')},
            comparison=comparison(stats), arms=stats)
        if data['reads']:
            candidate = stats['subset']
            chosen = result['budgets'][budget]['comparison']['choice']
            result['budgets'][budget]['passes'] = (
                candidate['safe_gain'] and candidate['cost'] <= stats['full']['cost']
                and all(candidate['cost'] < stats[k]['cost'] for k in (*FIXED, chosen, 'permuted', 'uniform'))
                and data['reads']['part']['bytes_read'] < data['reads']['full']['bytes_read'])
    return result


def report(out, front):
    panels = {p: assess(out/p, front) for p in fd.PANELS}
    decision = eligible(d['budgets']['bits']['comparison'] for d in panels.values())
    native = (out/'eligible').exists()
    if any(('reads' in d) != native for d in panels.values()):
        raise ValueError('incomplete native comparison')
    result = dict(schema='vw-fj-1', published=0, limits=ek.LIMITS, panels=panels,
                  native_eligible=decision, native_read=native)
    if native:
        # Reconstruct the entire local comparison, including the individual
        # model and prediction hashes. The local forecast pin was checked
        # before the read, retain it separately from the extended forecast.
        local = json.loads(ek.packed(result))
        local['native_read'] = False
        for p, panel in local['panels'].items():
            del panel['reads']
            panel['forecast'] = fd.read(out/p, 'receipts')['local_forecast']
            for row in panel['budgets'].values():
                del row['passes']
                for k in fd.NATIVE:
                    del row['arms'][k]
        verify(ek.packed(local) + b'\n')
        result.update(local_sha256=LOCAL_DIGEST,
                      passes=all(d['budgets']['bits']['passes'] for d in panels.values()))
    return result


def reproduce(work):
    out, front = work/'out', work/'detached'

    def stage(name, seed=0):
        return subprocess.check_output([sys.executable, '-B', '-W', 'error', __file__, name,
            '--out', str(out), '--front', str(front)], timeout=180,
            env=dict(os.environ, PYTHONHASHSEED=str(seed)))

    stage('split')
    for p in fd.PANELS:
        (work/p).mkdir()
        for k in ('teacher.json','exam.json'):
            (out/p/k).rename(work/p/k)
    stage('plan')
    for p in fd.PANELS:
        (work/p/'teacher.json').rename(out/p/'teacher.json')
    stage('train', 33)
    for p in fd.PANELS:
        for k in ('public.json','teacher.json','plan.json','forecast.json'):
            (out/p/k).rename(work/p/k)
        (work/p/'exam.json').rename(out/p/'exam.json')
    raw = stage('run')
    if raw != stage('run', 122) or set(json.loads(raw)['panels']) != set(fd.PANELS):
        raise ArithmeticError('failed restart')
    return raw


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('local','verify','split','plan','part','full','train','run'))
    parser.add_argument('--out', type=Path)
    parser.add_argument('--front', type=Path)
    parser.add_argument('--native', action='store_true')
    parser.add_argument('--evidence', type=Path)
    args = parser.parse_args()
    if args.stage == 'verify':
        if not args.evidence:
            parser.error('specify --evidence')
        verify(args.evidence.read_bytes())
        return
    if args.stage == 'local':
        with TemporaryDirectory() as work:
            sys.stdout.buffer.write(reproduce(Path(work)))
        return
    if args.out is None or args.front is None:
        parser.error('specify --out and --front')
    if args.stage == 'run':
        print(ek.packed(report(args.out, args.front)).decode())
        return
    if args.stage in ('part','full'):
        if not args.native:
            parser.error('explicit --native required for extraction')
        extract(args.out, args.front, args.stage)
        return
    if args.stage == 'split':
        args.out.mkdir()
    evidence = verify(args.evidence.read_bytes()) if args.stage == 'plan' and args.evidence else None
    for panel in fd.PANELS:
        root = args.out/panel
        if args.stage == 'split':
            fd.prepare(root, panel, args.front)
        elif args.stage == 'plan':
            freeze(root, args.front, evidence)
        else:
            train(root, args.front, args.native)
    if evidence:
        with (args.out/'eligible').open('xb') as f:
            f.write(permit(args.out))


if __name__ == '__main__':
    main()
