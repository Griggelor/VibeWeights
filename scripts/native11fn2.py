"""Frozen FN choices and matched FJ controls on three separate EK groups."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter

if __package__:
    from . import value11fn as fn
else:
    import value11fn as fn

fj, fd, ek = fn.fj, fn.fd, fn.ek
PANELS = ('markt','atelier','hafen')
ARCHIVE = Path(__file__).resolve().parents[1]/'docs/evidence/pt11/feedback11fk'
PIN = '72f90ddce9bf1f6f9f7e92e7ef9c1be127b042205e58de0195e1359b4d9cb87d'
PLAN = '4ef4de59100fc25e1ef087b20a20872fc9eb44aa6cc4b21775b5f83aa7b05e5b'
LOCAL = 'd1ef444a471454a775daf13c438e95660847eabeb2c7cf540351a1c1f4a13623'


def pinned(raw, expected):
    if sha256(raw).hexdigest() != expected:
        raise ValueError('unrecognized evidence')
    return json.loads(raw)


def history():
    data = pinned((ARCHIVE/'value11fn.json').read_bytes(),PIN)
    if not data['eligible'] or data['native_read']:
        raise ValueError('FN gate failed')
    return {b:[[r['features'],r['subset']['right']-r['none']['right']]
               for p in data['history'] for r in [p['budgets'][b]]] for b in ek.LIMITS}


def split(out, front):
    out.mkdir()
    for name in PANELS:
        root = out/name
        sources = {p.name:sha256(p.read_bytes()).hexdigest()
                   for p in Path(__file__).parent.glob(name+'_*.json')}
        if len(sources) != 3:
            raise ValueError('incomplete sources')
        fd.prepare(root,name,front)
        fd.write(root,'sources',sources)


def freeze(out, front):
    past = history()
    decisions = {}
    for p in PANELS:
        root = out/p
        fd.freeze(root,front)
        public,plan = fd.checked(root)
        row = fn.freeze(public,past)
        decisions[p] = dict(row, sources=fd.read(root,'sources'),
                            part=len(plan['part']), active=bool(plan['threshold']))
    return dict(schema='vw-fn2-plan-1', history=PIN, panels=decisions)


def check(out, native):
    plan = pinned((out/'choices.json').read_bytes(),PLAN)
    for p,row in plan['panels'].items():
        public,selection = fd.checked(out/p)
        if row['plan'] != fd.digest(selection) or row['public'] != fd.digest(public):
            raise ValueError('different panel')
    if native:
        evidence = pinned((ARCHIVE/'local11fn2.json').read_bytes(),LOCAL)
        if evidence['choices'] != plan or not any(r['active'] for r in plan['panels'].values()):
            raise ValueError('no matched controls')
    return plan


def extract(out,front,mode,reader=None):
    if mode not in ('part','full'):
        raise ValueError('unknown read')
    choices = check(out,True)
    for p in PANELS:
        fd.absent(out/p/'exam.json',out/p/'teacher.json')
    for p in PANELS:
        if choices['panels'][p]['active']:
            start = perf_counter()
            fd.extract(out/p,front,mode,reader)
            print('FN2TIME',mode,p,perf_counter()-start,file=sys.stderr,flush=True)


def train(out,front,native):
    fd.absent(front)
    choices = check(out,native)
    for p in PANELS:
        root = out/p
        fd.absent(root/'exam.json')
        public,plan = fd.checked(root)
        use = native and choices['panels'][p]['active']
        arms,_ = fj.methods(root,plan,use)
        fd.write(root,'forecast',fj.forecasts(public,plan,arms))
        fj.train(root,front,use)


def outcome(choices,panels):
    summary = {}
    for b in ek.LIMITS:
        totals = dict(none=0,subset=0,permuted=0,chosen=0,oracle=0)
        safe, count = True,0
        for p in PANELS:
            row = choices['panels'][p]['budgets'][b]
            key = row['decision']['action']
            arms = panels[p]['budgets'][b]['arms']
            base = arms['none']
            selected = arms[key]
            count += key == 'subset'
            for name in ('none','permuted','subset'):
                totals[name] += arms.get(name,base)['right']
            totals['chosen'] += selected['right']
            totals['oracle'] += max(base['right'],arms.get('subset',base)['right'])
            safe &= not any(selected[k] for k in ('wrong','false','old_missed'))
        passed = safe and 0 < count < 3 and all(totals['chosen'] > totals[k]
                                                for k in ('none','subset','permuted'))
        summary[b] = dict(totals,queries=count,safe=safe,passes=passed)
    return summary


def report(out,front,native):
    choices = pinned((out/'choices.json').read_bytes(),PLAN)
    panels = {p:fj.assess(out/p,front) for p in PANELS}
    data = dict(schema='vw-fn2-1',choices=choices,panels=panels,native_read=False,published=0)
    local = json.loads(ek.packed(data))
    for p,panel in local['panels'].items():
        entry = choices['panels'][p]
        if panel['plan'] != entry['plan'] or ('reads' in panel) != (native and entry['active']):
            raise ValueError('invalid execution')
        if 'reads' in panel:
            del panel['reads']
            panel['forecast'] = fd.read(out/p,'receipts')['local_forecast']
            for row in panel['budgets'].values():
                del row['passes']
                for k in fd.NATIVE:
                    del row['arms'][k]
    if native:
        pinned(ek.packed(local)+b'\n',LOCAL)
        summary = outcome(choices,panels)
        data.update(native_read=True,local_sha256=LOCAL,summary=summary,
                    passes=all(r['passes'] for r in summary.values()))
    return data


def reproduce(work,plan_only):
    out,front = work/'fn',work/'detached'

    def stage(task):
        return subprocess.check_output([sys.executable,'-B','-W','error',__file__,task,
                                        '--out',str(out),'--front',str(front)],timeout=120)
    stage('split')
    for p in PANELS:
        (work/p).mkdir()
        for name in ('exam.json','teacher.json'):
            (out/p/name).rename(work/p/name)
    raw = stage('plan')
    if plan_only:
        return raw
    pinned(raw,PLAN)
    for p in PANELS:
        (work/p/'teacher.json').rename(out/p/'teacher.json')
    stage('train')
    for p in PANELS:
        for name in ('public','teacher','forecast','plan'):
            (out/p/(name+'.json')).rename(work/p/(name+'.json'))
        (work/p/'exam.json').rename(out/p/'exam.json')
    return stage('run')


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('preflight','local','split','plan','verify',
                                          'part','full','train','run'))
    parser.add_argument('--out',type=Path,default=Path('fn'))
    parser.add_argument('--front',type=Path,default=Path('detached'))
    parser.add_argument('--native',action='store_true')
    a = parser.parse_args()
    if a.stage in ('local','preflight'):
        with TemporaryDirectory() as work:
            sys.stdout.buffer.write(reproduce(Path(work),a.stage=='preflight'))
    elif a.stage == 'split':
        split(a.out,a.front)
    elif a.stage == 'plan':
        decisions = freeze(a.out,a.front)
        ek.save(a.out/'choices.json',decisions)
        sys.stdout.buffer.write(ek.packed(decisions)+b'\n')
    elif a.stage == 'verify':
        check(a.out,True)
    elif a.stage in ('part','full'):
        if not a.native:
            parser.error('extraction requires --native')
        extract(a.out,a.front,a.stage)
    elif a.stage == 'train':
        train(a.out,a.front,a.native)
    else:
        sys.stdout.buffer.write(ek.packed(report(a.out,a.front,a.native))+b'\n')


if __name__ == '__main__':
    main()
