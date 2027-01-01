"""Build and smoke-test the portable PT12N observer on the detached models."""
from hashlib import sha256
from pathlib import Path
import json
import specialize
import private_lesson as pl
import subprocess
import sys
import tempfile
import zipfile

from vibeweights import growth12 as g, head12 as h
HERE = Path(__file__).resolve().parent
NAME = 'VibeWeights-PT12N.zip'


def utf8(p):
    return Path(p).read_text('utf8').encode()


def snapshots():
    chain = json.loads((HERE/'continuity.json').read_bytes())['stages']
    joint = json.loads((HERE/'followup.json').read_bytes())['trace']
    final = json.loads((HERE/'specialize.json').read_bytes())[0]['conflict/12']
    return {'teilen':{'t'+str(i):row['child'] for i,row in enumerate(final)}} | {
            'wachstum '+str(n):stage for n,stage in enumerate(chain,1)} | {
            'gemeinsam':{k:v['head'] for k,v in joint.items()}}


def create():
    def sparse(w):
        return [(i,v) for i,v in enumerate(w) if v]
    basis = g.encode([[sparse(w) for w in g._basis(pl.POINTS)[0]],
                      [sparse(c['weights']+[c['bias']]) for c in specialize.forks(pl.POINTS)[0]]])
    portable = utf8(HERE/'private_lesson.py').replace(b'BASIS_HASH',sha256(basis).hexdigest().encode())
    paths = g.encode(snapshots())

    raw = (HERE/'ledger.json').read_bytes()
    source = utf8(HERE/'lab.py').replace(b'ARCHIVE_HASH',sha256(raw).hexdigest().encode())
    source = source.replace(b'LEARNING_HASH',sha256(paths).hexdigest().encode())
    start = """@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
  python -I -S -B -X utf8 lab.py
) else (
  py -3 -I -S -B -X utf8 lab.py
)
pause
"""
    files = {'Basis.json':basis,'private_lesson.py':portable,'Lernwege.json':paths,'ledger.json':raw, 'student.json':(HERE/'student.json').read_bytes(),
             'lab.py':source,'Anleitung.txt':utf8(HERE/'Anleitung.txt'),
             'vibeweights/__init__.py':b'', 'vibeweights/growth12.py':utf8(g.__file__),
             'vibeweights/head12.py':utf8(h.__file__),
             'Start.cmd':start.replace('\n','\r\n').encode(), 'LICENSE':utf8(HERE.parents[3]/'LICENSE')}
    with zipfile.ZipFile(NAME,'w') as archive:
        for name,data in files.items():
            entry = zipfile.ZipInfo(name)
            entry.create_system = 3
            archive.writestr(entry,data)


def check():
    with tempfile.TemporaryDirectory() as work:
        root = Path(work)/'Schüler ohne Wirt'
        with zipfile.ZipFile(NAME) as z:
            z.extractall(root)
        def run(lines,valid=True):
            proc = subprocess.run([sys.executable,'-I','-S','-B','-X','utf8','lab.py'],cwd=root,
                input='\n'.join(lines)+'\n\n',encoding='utf8',capture_output=True,timeout=30)
            if (proc.returncode==0)!=valid:
                raise RuntimeError(proc.stderr[:500])
            return proc.stdout.splitlines()
        out = run(['stufe 0','010110','stufe 1','stufe 2','stufe 3','stufe 4',
                   'ohne qwen','ohne phi','ohne granite','ohne gemma','alle','status'])
        states = [s for s in out if s.startswith('Köpfe')]
        if len(states)!=12 or states[0]!=states[-1] or states[0]!=states[5] or states[1]!=states[9]:
            raise ValueError('incorrect restoration')
        for mode,cells in dict(alle=json.loads((root/'student.json').read_bytes()),**snapshots()).items():
            actual = run([mode,'status']+[f'{i:06b}' for i in range(64)])[-512:]
            expected = [{None:'offen',0:'nein',1:'ja'}[g.infer(cells.get('t'+str(t)),f'{i:06b}')]
                        for i in range(64) for t in range(8)]
            if [line.split()[-1] for line in actual]!=expected:
                raise ValueError('bad console output')
        basis = json.loads((root/'Basis.json').read_bytes())
        replies = {}
        def target(x):
            return int(x[4] if x[2]=='1' else x[0])
        def judge(x):
            if x in replies:
                raise ValueError('repeated input')
            replies[x] = str(target(x))
            return target(x)
        _,count,fork = pl.learn(basis,judge)
        if not fork or count>=64:
            raise ValueError('no specialization')
        out = run(['lernen',*replies.values(),'speichern','speichern'])
        if not any('existiert bereits' in v for v in out):
            raise ValueError('overwrite')
        answers = run(['laden','lernen','',*pl.POINTS])
        own = [int(v.endswith(' ja')) for v in answers if v.startswith('8  Meine Regel')]
        if own!=list(map(target,pl.POINTS)):
            raise ValueError('wrong new rule')
        print('Private lesson',count,'feedback bits,',64-count,'unseen inputs')
        (root/'MeinKopf.json').write_bytes(b'{}')
        if not any('Dateifehler' in v for v in run(['laden'])):
            raise ValueError('corrupt local weights')
        paths = root/'Lernwege.json'
        old = paths.read_bytes()
        paths.write_bytes(old+b' ')
        run([],False)
        paths.write_bytes(old)
        with (root/'ledger.json').open('ab') as stream:
            stream.write(b' ')
        run([],False)
    print(NAME,Path(NAME).stat().st_size,sha256(Path(NAME).read_bytes()).hexdigest())


if __name__=='__main__':
    create()
    check()
