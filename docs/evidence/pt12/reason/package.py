"""Ship only detached inference, optional teaching and one recorded lesson."""
import json
import struct
from hashlib import sha256
from pathlib import Path
from random import Random
import subprocess
import sys
import tempfile
import zipfile

import experiment as e
import fresh
from vibeweights import practice12 as p, reason12 as r, guard12 as g, compose12 as c, carry12

HERE = e.HERE
NAME = 'VibeWeights-PT12M.zip'


def utf8(path):
    return Path(path).read_text('utf8').encode()


def create():
    # A and B have different sources. The full switch experiment stays in the archive.
    host = e.read('base')
    a = e.whole(host['A']['whole'])
    samples = fresh.split(host['B']['step'],1)
    before = e.local(samples)
    experience = [(tuple(map(int,x)),int(y)) for x,y,_ in samples if y is not None]
    recorded = json.loads((HERE/'practice.json').read_bytes())
    trial = next(s['trial'] for s in recorded if (s['host'],s['op'],s['seed'],s['arm'])
                 ==('base','B',1,'active'))
    if trial['initial']!=before:
        raise ValueError('initial neuron mismatch')
    seed = 12060
    examples = [(*q,y) for q,y,_ in e.read('instruct')['B']['whole']]
    rows = Random(seed).sample(examples,96)[:8]
    def judge(a,b,y):
        return e.exams.third('B',a,b)==y
    child = g.compose(rows,judge,review=judge,focused=True,seed=seed)
    if child['status']!='accepted':
        raise ValueError('missing transfer')
    replay = dict(seed=seed, rows=rows, trace=r.fingerprint(child),
                  bits=[q['accepted'] for q in child['trace']+child['checks']])
    cells = dict(A=a,B=trial['trace'][-1]['cell'],vorher=before,D=child['cell'])
    lesson = dict(experience=experience,bits=[step['accepted'] for step in trial['trace']],
                  seed=1,trace=r.fingerprint(trial))
    start = """@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
  python -I -S -B -X utf8 console.py
) else (
  py -3 -I -S -B -X utf8 console.py
)
pause
"""
    sys.path.insert(0,str(HERE.parent/'guard'))
    import check_blocks
    packed = struct.pack('bbb',*check_blocks.run())
    cells['U'] = list(struct.unpack('bbb',packed))
    files = {'Uebertrag.bin':packed,'Schueler.json':r.encode(dict(cells={k:v for k,v in cells.items() if k!='U'},digest=r.fingerprint(cells))),
             'Transfer.json':r.encode(replay),'Unterricht.json':r.encode(lesson),'Start.cmd':start.replace('\n','\r\n').encode(),
             'vibeweights/__init__.py':b'','Anleitung.txt':utf8(HERE/'Anleitung.txt'),
             'console.py':utf8(HERE/'console.py'),'LICENSE':utf8(HERE.parents[3]/'LICENSE')}
    for m in (r,e.discover12,p,g,c,carry12):
        files['vibeweights/'+Path(m.__file__).name] = utf8(m.__file__)
    with zipfile.ZipFile(NAME,'w') as archive:
        for name,data in files.items():
            entry = zipfile.ZipInfo(name)
            entry.create_system = 3
            archive.writestr(entry,data)


def check():
    with tempfile.TemporaryDirectory() as root:
        dest = Path(root)/'Lernen ohne Wirt'
        with zipfile.ZipFile(NAME) as z:
            z.extractall(dest)
        def run(lines):
            p = subprocess.run([sys.executable,'-I','-S','-B','-X','utf8','console.py'],cwd=dest,
                input='\n'.join(lines)+'\n\n',encoding='utf8',capture_output=True,check=True,timeout=60)
            return p.stdout.splitlines()
        demo = run(['demo'])
        if not any('1350 → 234 → 42 → 8 → 7 → 6 → 1' in x for x in demo):
            raise ValueError('lesson mismatch')
        if not any('Gelernte Verknüpfung' in line for line in run(['transfer'])):
            raise ValueError('missing transfer trace')
        (dest/'Transfer.json').unlink()
        (dest/'Unterricht.json').unlink()
        cases = list(e.exams.cases())
        output = run([f'{op} {a} {b}' for _,op,a,b,_ in cases])[-len(cases):]
        for line,(_,op,_,_,gold) in zip(output,cases,strict=True):
            if line.split()[-1]!=gold or not line.startswith('A ' if op=='A' else 'Vorher '):
                raise ValueError('evaluation mismatch')
        task = [(a,b,y) for _,op,a,b,y in cases if op=='B']
        outputs = run([f'D {a} {b}' for a,b,y in task])[-len(task):]
        if outputs != ['D '+y for a,b,y in task]:
            raise ValueError('cold expression mismatch')
        triples = [(a,b,i) for a in range(10) for b in range(10) for i in range(2)]
        answers = run([f'U {a} {b} {i}' for a,b,i in triples])[-200:]
        if answers != ['U '+str((a+b+i)//10) for a,b,i in triples]:
            raise ValueError('bad detached carry')
        # Separate tutor, absent from the archive. Demonstrate learning another operation.
        answers = []
        def check_guess(x,y,z):
            yes = int(x)+3*int(y)==int(z)
            answers.append('j' if yes else 'n')
            return yes
        session = g.teach(None,[],check_guess,review=check_guess,budget=80)
        if session['status']!='accepted':
            raise ValueError('teaching failed')
        live = run(['lernen',*answers,'C 12050 99','j','j','j','C 12050 99'])
        if live[-2:]!=['C 12347','C 12347']:
            raise ValueError('manual lesson mismatch')
        # A failed second teaching attempt leaves the old session value untouched.
        failed = []
        def truncate(x,y,z):
            yes = int(x[-3:])+int(y[-3:])==int(z)
            failed.append('j' if yes else 'n')
            return yes
        refused = g.teach(session['cell'],[],truncate,review=truncate)
        if refused['status']=='accepted':
            raise ValueError('bad lesson accepted')
        live = run(['lernen',*answers,'lernen',*failed,'C 12050 99','j','j','j','C 1000000000000 1','n'])
        if not any('C 12347' in s for s in live) or 'Keine Ausgabe' not in live[-1]:
            raise ValueError('rollback or extrapolation failure')
        # Both one-digit admission probes have a zero. The first-use probe must not.
        special = []
        def short(x,y,z):
            yes = int(x)+int(y)+int(0<int(x)<10 and 0<int(y)<10)==int(z)
            special.append('j' if yes else 'n')
            return yes
        initial = g.teach(None,[],short,review=short)
        if initial['status']!='accepted' or g.extend(initial['cell'],1,set(),short):
            raise ValueError('bad boundary fixture')
        live = run(['lernen',*special[:-1],'C 2 3',special[-1]])
        if 'Keine Ausgabe' not in live[-1] or 'C 5' in live:
            raise ValueError('admission controls leaked into first-use review')
        print(NAME,sha256(Path(NAME).read_bytes()).hexdigest(),len(cases)+len(task),'whole answers, 200 carry decisions',
              len(answers),'one-bit reviews for C')


if __name__=='__main__':
    create()
    check()
