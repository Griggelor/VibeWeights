"""One offline archive, including the previous live lessons."""
from contextlib import chdir
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

from confirm62 import HERE,ROOT,blind,g,q,tasks
import planen
import package60

NAME = 'VibeWeights-PT12N62.zip'


def build():
    with tempfile.TemporaryDirectory() as work, chdir(work):
        package60.build()
        with zipfile.ZipFile(package60.NAME) as z:
            files = {path:z.read(path) for path in z.namelist()}
    files['Anleitung-N60.txt'] = files.pop('Anleitung.txt')
    files['Start.cmd'] = files['Start.cmd'].replace(b'wege.py',b'planen.py')
    if files['Start.cmd'].count(b'planen.py')!=2:
        raise ValueError('bad launcher')
    for name in ('planen.py','vorschlag.py','Anleitung.txt'):
        files[name] = (HERE/name).read_text('utf8').encode()
    # Ship the exact two planning functions without the grading harness.
    src = Path(q.__file__).read_text('utf8')
    logic = src[src.index('def request('):src.index('def audit(')]
    files['fragen.py'] = ('from vibeweights import growth12 as g,sprout12 as z\n\n'+logic).encode()
    bank = json.loads((HERE/'result.json').read_bytes())['bank']
    files['Planung.json'] = planen.pack(bank)
    body = dict(selector=json.loads((ROOT/'selector.json').read_bytes())['new']['long'],tasks=[])
    titles = []
    for i,(tr,extra,lines,judge,_) in enumerate(tasks()):
        body['tasks'].append([tr,extra,lines,{x:judge(x) for x in tr+extra}])
        titles.append(f"{i+1} | {' '.join(blind.NAMES)} | {blind.RULES[i]}")
    files['Obst.txt'] = ('\n'.join(titles)+'\n').encode()
    files['Obstkurs.json'] = g.encode(dict(data=body,checksum=g.digest(body)))
    with zipfile.ZipFile(NAME,'w') as archive:
        for name,data in files.items():
            entry = zipfile.ZipInfo(name)
            entry.create_system = 3
            archive.writestr(entry,data)


def verify():
    with tempfile.TemporaryDirectory() as work:
        root = Path(work)/'Schüler übt'
        with zipfile.ZipFile(NAME) as z:
            z.extractall(root)
        def run(*cmds,fail=False):
            p = subprocess.run([sys.executable,'-I','-S','-B','-X','utf8','planen.py'],
                input='\n'.join([*cmds,'ende'])+'\n',cwd=root,capture_output=True,encoding='utf8',timeout=200)
            if p.returncode!=int(fail) or p.stderr:
                raise ValueError(p.stderr[-500:])
            return p.stdout
        out = run('test 9 111111','test 3 2','wege','korrektur 6','alt','ende','ende',
                  *[f'demo {i}' for i in range(1,9)])
        if (out.count('Beide Lernwege wiederhergestellt.')!=8 or out.count('Ungültige Eingabe')!=2
                or 'Urteil 5 berichtigt' not in out or 'Zurück zur Planung' not in out
                or 'abweichende Frage' not in out or 'Zurück bei den Lernwegen' not in out):
            raise ValueError(out[-1000:])
        path = root/'Planung.json'
        bank = planen.unpack(path.read_bytes())
        cmds,expected = [],[]
        for i,(a,b) in enumerate(bank,1):
            for j in range(64):
                x = format(j,'06b')
                cmds.append(f'test {i} {x}')
                expected.append(f'Gemeinsam {g.infer(a,x)} | gewichtet {g.infer(b,x)}')
        for f in root.rglob('*'):
            if f.is_file() and f.relative_to(root).as_posix() not in (
                    'planen.py','Planung.json','Obst.txt','vibeweights/growth12.py',
                    'vibeweights/__init__.py','vibeweights/head12.py'):
                f.unlink()
        out = run('demo 1',*cmds)
        actual = [v for v in out.splitlines() if v.startswith('Gemeinsam ')]
        if actual!=expected or len(actual)!=512 or 'Optionaler Unterricht fehlt' not in out:
            raise ValueError('detached output changed')
        path.write_bytes(path.read_bytes()[:-1])
        if 'ungültig' not in run(fail=True):
            raise ValueError('corrupt bank accepted')
    print(NAME,Path(NAME).stat().st_size,sha256(Path(NAME).read_bytes()).hexdigest())


if __name__=='__main__':
    build()
    verify()
