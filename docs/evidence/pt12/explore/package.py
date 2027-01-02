"""Portable equal-reserve student with no exercise labels and no remote code."""
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

import reserve
import study as s
import judge
from vibeweights import explore12 as e

ROOT = Path(__file__).resolve().parent
NAME = 'VibeWeights-PT12N15.zip'


def utf8(p):
    return Path(p).read_text('utf8').encode()


def build():
    run = reserve.train(s.read(),priority=False)
    bank = run['banks'][-1]
    if len(bank)!=10:
        raise ValueError('check documentation')
    write(bank,NAME,'PT12N15','Anleitung.txt')
    return list(s.OLD)+[r['task'] for r in run['events'] if r['status']=='learned']


def write(bank,destination,version,manual):
    start = """@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
  python -I -S -B -X utf8 labor.py
) else (
  py -3 -I -S -B -X utf8 labor.py
)
pause
"""
    files = {'labor.py':utf8(ROOT/'labor.py').replace(b'PT12N15',version.encode()),'Anleitung.txt':utf8(ROOT/manual),
             'vibeweights/__init__.py':b'', 'vibeweights/explore12.py':utf8(e.__file__),
             'vibeweights/splice12.py':utf8(e.splice12.__file__),
             'Start.cmd':start.replace('\n','\r\n').encode(),'LICENSE':utf8(ROOT.parents[3]/'LICENSE'),
             'student.json':e.encode(bank)+b'\n'}
    with zipfile.ZipFile(destination,'w') as archive:
        for name,data in files.items():
            entry = zipfile.ZipInfo(name)
            entry.create_system = 3
            archive.writestr(entry,data)



def test(tasks):
    with tempfile.TemporaryDirectory() as work:
        root = Path(work)/'Schüler ohne Wirt'
        with zipfile.ZipFile(NAME) as z:
            z.extractall(root)
        def run(lines):
            proc = subprocess.run([sys.executable,'-I','-S','-B','-X','utf8','labor.py'],cwd=root,
                input='\n'.join(lines+['ende'])+'\n',encoding='utf8',capture_output=True,timeout=30,check=True)
            return proc.stdout
        queries = [(f"{i} {x[0]} {x[1]}",judge.answer(k,x)) for i,k in enumerate(tasks,1)
                   for x in judge.exam(k)]
        out = run([q for q,_ in queries])
        actual = [v.split('Ergebnis ')[1] for v in out.splitlines() if v.startswith('> Ergebnis ')]
        if len(queries)!=360 or actual!=[y for _,y in queries]:
            raise ValueError('wrong exported capability')
        path = root/'MeineModelle.json'
        lesson = ['lernen zahl','17','23','16']
        out = run(['lernen wort','abbruch',*lesson,'nein','speichern','11 8 6'])
        if path.exists() or 'Unbekannter Kopf' not in out or 'Nicht übernommen' not in out:
            raise ValueError('veto bypassed')
        out = run([*lesson,'ja','ja','speichern','speichern','11 8 6'])
        if 'bleibt unverändert' not in out or 'Ergebnis 50' not in out:
            raise ValueError('new lesson not persisted')
        out = run(['laden','laden','11 8 6','12 8 6','8 apfel birne','9 apfel birne'])
        if not all(x in out for x in ('Ergebnis 50','Unbekannter Kopf','Ergebnis ab','Ergebnis lefpa')):
            raise ValueError('restoration mismatch')
        path.write_text('[["number","sum",[true]]]')
        if 'ungültig' not in run(['laden']):
            raise ValueError('invalid model')
        out = run(['suche zahl','5','suche wort','ab'])
        if 'Passender Kopf 1 ' not in out or 'Passender Kopf 8 ' not in out:
            raise ValueError('wrong interactive route')
    print(NAME,Path(NAME).stat().st_size,sha256(Path(NAME).read_bytes()).hexdigest())


if __name__=='__main__':
    test(build())
