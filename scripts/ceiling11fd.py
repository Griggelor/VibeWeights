"""Reproduce the local PT11FD controls or audit every eligible pivot after the fact."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

if __package__:
    from . import pivot11fd as fd
else:
    import pivot11fd as fd


def enumerate_choices(root, front):
    fd.absent(front, root/'exam.json', root/'part.json', root/'full.json')
    public, plan = fd.checked(root)
    teacher = fd.read(root, 'teacher')
    fd.prefix(public['pool'], lambda i,q: fd.verify_answer(public['paid'][i], fd.reply(teacher,q)))
    rows = {}
    for budget in fd.ek.LIMITS:
        rows[budget] = []
        # The first snapshot is the no-bonus reference. No outcome is used
        # to select a threshold or to tune the pre-registered native policy.
        choices = [{}] + [{word:limit} for word,limit in sorted(plan['threshold'].items())]
        for bonus in choices:
            raw, audit = fd.teach(public, teacher, bonus, budget, 0)
            path = root/(audit['model']+'.el')
            if not path.exists():
                with path.open('xb') as f:
                    f.write(raw)
            if path.read_bytes() != raw:
                raise ArithmeticError('changed recipient')
            rows[budget].append(audit)
    fd.write(root,'alternatives',rows)


def evaluate_choices(root, front):
    fd.absent(front, *(root/(k+'.json') for k in ('public','teacher','plan','part','full','hint','pool')))
    exam = fd.read(root,'exam')
    result = {}
    for budget, rows in fd.read(root,'alternatives').items():
        if (len({r['fifth'] for r in rows}) != len(rows)
                or len({(r['calls'],r['sent'],r['received']) for r in rows}) != 1
                or rows[0][budget] > fd.ek.LIMITS[budget]):
            raise ArithmeticError('expected distinct pivots at a matched price')
        scores = []
        for r in rows:
            pin = r['model']
            recipient = fd.ek.Council.unpack((root/(pin+'.el')).read_bytes(),pin)
            scores.append(fd.ek.assessment(recipient,exam))
        base = scores[0]['cost']
        extras = scores[1:]
        result[budget] = dict(reference=base, alternatives=len(extras),
            better=sum(s['cost'] < base for s in extras), same=sum(s['cost'] == base for s in extras),
            worse=sum(s['cost'] > base for s in extras), costs=Counter(s['cost'] for s in extras),
            unsafe=sum(bool(s['wrong'] or s['false'] or s['old_missed']) for s in extras),
            same_model=sum(r['model'] == rows[0]['model'] for r in rows[1:]),
            bits=rows[0]['bits'], calls=rows[0]['calls'], pin=fd.digest([rows,scores]))
    return result


def reproduce(work, audit):
    out, front = work/'out', work/'detached'

    def stage(name, repeat=False):
        script = Path(__file__) if name.startswith('audit-') else Path(fd.__file__)
        env = dict(os.environ, PYTHONHASHSEED='122' if repeat else '0')
        return subprocess.check_output([sys.executable,'-W','error',str(script),name,
            '--out',str(out),'--front',str(front)], env=env, timeout=300)

    stage('split')
    for panel in fd.PANELS:
        (work/panel).mkdir()
        for k in ('teacher.json','exam.json'):
            (out/panel/k).rename(work/panel/k)
    stage('plan')
    for panel in fd.PANELS:
        (work/panel/'teacher.json').rename(out/panel/'teacher.json')
    stage('audit-train' if audit else 'train')
    for panel in fd.PANELS:
        for k in ('teacher.json','public.json','plan.json'):
            (out/panel/k).rename(work/panel/k)
        (work/panel/'exam.json').rename(out/panel/'exam.json')
    assess = 'audit-run' if audit else 'run'
    raw = stage(assess)
    if stage(assess, True) != raw or set(json.loads(raw)['panels']) != set(fd.PANELS):
        raise ArithmeticError('failed restart')
    return raw


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('local','ceiling','audit-train','audit-run'))
    parser.add_argument('--out',type=Path)
    parser.add_argument('--front',type=Path)
    args = parser.parse_args()
    if args.stage in ('local','ceiling'):
        with TemporaryDirectory() as work:
            sys.stdout.buffer.write(reproduce(Path(work), args.stage == 'ceiling'))
    elif args.stage == 'audit-train':
        for panel in fd.PANELS:
            enumerate_choices(args.out/panel,args.front)
    else:
        results = {p:evaluate_choices(args.out/p,args.front) for p in fd.PANELS}
        print(fd.ek.packed(dict(schema='vw-fd-ceiling-1', start=0, panels=results)).decode())
