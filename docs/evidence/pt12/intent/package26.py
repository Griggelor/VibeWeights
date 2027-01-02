"""Portable vetted operators and executable dialogue. No grading code shipped."""
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

import panel
import reach
from vibeweights import clarify12 as c, intent12 as l, explore12 as e

ROOT = Path(__file__).resolve().parent
NAME = 'VibeWeights-PT12N26.zip'
ORDER = (0,1,8,9,13,12,7,3,2,10,5,6,4,14,16,17)


def utf8(p):
    return Path(p).read_text('utf8').encode()


def build():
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
    files = {'labor.py':utf8(ROOT/'labor26.py'),'Anleitung.txt':utf8(ROOT/'Anleitung.txt'),
             'vibeweights/__init__.py':b'', 'reach.py':utf8(ROOT/'reach.py'),
             'Start.cmd':start.replace('\n','\r\n').encode(),'LICENSE':utf8(ROOT.parents[3]/'LICENSE'),
             'student.json':(ROOT/'vetted.json').read_bytes()}
    for module in (c,l,e,e.splice12,l.language):
        path = Path(module.__file__)
        files['vibeweights/'+path.name] = utf8(path)
    with zipfile.ZipFile(NAME,'w') as archive:
        for name,data in files.items():
            entry = zipfile.ZipInfo(name)
            entry.create_system = 3
            archive.writestr(entry,data)


def verify():
    with tempfile.TemporaryDirectory() as work:
        root = Path(work)/'Schüler ohne Wirt'
        with zipfile.ZipFile(NAME) as z:
            z.extractall(root)
        def run(lines,expected=0):
            proc = subprocess.run([sys.executable,'-I','-S','-B','-X','utf8','labor.py'],cwd=root,
                input='\n'.join(lines+['ende'])+'\n',encoding='utf8',capture_output=True,timeout=30)
            if proc.returncode!=expected or proc.stderr:
                raise ValueError(proc.stderr[-500:])
            return proc.stdout
        def check(tasks,load):
            queries = [(f"{i} {x[0]} {x[1]}",panel.answer(k,x)) for i,k in enumerate(tasks,1)
                       for x in panel.exam(k)]
            out = run((['laden','laden'] if load else [])+[q for q,_ in queries])
            actual = [v.split('Ergebnis ')[1] for v in out.splitlines() if v.startswith('> Ergebnis ')]
            if len(queries)!=30*len(tasks) or actual!=[y for _,y in queries]:
                raise ValueError('wrong exported capability')
        check(ORDER,False)
        state = root/'student.json'
        student = l.load(state.read_bytes().strip())
        if len(student[0])!=len(ORDER):
            raise ValueError('unexpected count')
        for i in range(22):
            x = ('8','6') if panel.is_num(i) else ('apfel','birne')
            lines = ['frage '+' '.join(x)]
            def respond(p,y):
                bit = panel.answer(i,p)==y
                lines.append('ja' if bit else 'nein')
                return bit
            reach.dialogue(student,x,respond,limit=5,extra=1,target=True)
            out = run(lines)
            expected = (f'Vorschlag Kopf {ORDER.index(i)+1} ergibt {panel.answer(i,x)}\n'
                        if i in ORDER else 'Offen.')
            if expected not in out or 'Befehl nicht erkannt' in out:
                raise ValueError(f'wrong dialogue {i} {out}')
        out = run(['frage 8 6','abbruch','schnell 8 6','10','ja','14 8 6','16 apfel birne'])
        if not all(x in out for x in ('Abgebrochen','Vorschlag Kopf 2 ergibt 48','Ergebnis 54','Ergebnis enrib')):
            raise ValueError('manual example')
        lesson = ['lernen wort','apne','sond','haen']
        path = root/'MeineModelle.json'
        out = run([*lesson,'ja','nein','speichern','17 winter sommer'])
        if path.exists() or 'Unbekannter Kopf' not in out:
            raise ValueError('veto bypassed')
        out = run([*lesson,'ja','ja','speichern','speichern','17 winter sommer'])
        if not path.exists() or not all(x in out for x in ('feke','iner','Ergebnis wier','bleibt unverändert')):
            raise ValueError('lesson failed')
        check(ORDER+(11,),True)
        check(ORDER,False)
        state.write_bytes(state.read_bytes().replace(b'"version":1',b'"version":0'))
        if 'konnten nicht geladen' not in run([],1):
            raise ValueError('corruption undetected')
    print(NAME,Path(NAME).stat().st_size,sha256(Path(NAME).read_bytes()).hexdigest())


if __name__=='__main__':
    build()
    verify()
