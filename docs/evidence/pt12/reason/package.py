"""Ship only detached inference, optional teaching and one recorded lesson."""
import json
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

import experiment as e
import fresh
from vibeweights import practice12 as p, reason12 as r

HERE = e.HERE
NAME = 'VibeWeights-PT12K.zip'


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
    cells = dict(A=a,B=trial['trace'][-1]['cell'],vorher=before)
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
    files = {'Schueler.json':r.encode(dict(cells=cells,digest=r.fingerprint(cells))),
             'Unterricht.json':r.encode(lesson),'Start.cmd':start.replace('\n','\r\n').encode(),
             'vibeweights/__init__.py':b'','Anleitung.txt':utf8(HERE/'Anleitung.txt'),
             'console.py':utf8(HERE/'console.py'),'LICENSE':utf8(HERE.parents[3]/'LICENSE')}
    for m in (r,e.discover12,p):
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
        (dest/'Unterricht.json').unlink()
        cases = list(e.exams.cases())
        output = run([f'{op} {a} {b}' for _,op,a,b,_ in cases])[-len(cases):]
        for line,(_,op,_,_,gold) in zip(output,cases,strict=True):
            if line.split()[-1]!=gold or not line.startswith('A ' if op=='A' else 'Vorher '):
                raise ValueError('evaluation mismatch')
        # Separate tutor, absent from the archive. Demonstrate learning another operation.
        answers = []
        def check_guess(x,y,z):
            yes = int(x)+3*int(y)==int(z)
            answers.append('j' if yes else 'n')
            return yes
        p.practice(None,[],check_guess,budget=80)
        live = run(['lernen',*answers,'C 12050 99'])
        if live[-1]!='C 12347':
            raise ValueError('manual lesson mismatch')
        print(NAME,sha256(Path(NAME).read_bytes()).hexdigest(),len(cases),'independent answers',
              len(answers),'one-bit reviews for C')


if __name__=='__main__':
    create()
    check()
