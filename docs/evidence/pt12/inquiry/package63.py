"""Reproducible N63 lab with N62 and its predecessors."""
from contextlib import chdir
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

from study63 import HERE,PARAMS,fresh63,g,tasks
from vibeweights import inquiry12
import einsicht
import package62

NAME = 'VibeWeights-PT12N63.zip'


def build():
    with tempfile.TemporaryDirectory() as work, chdir(work):
        package62.build()
        with zipfile.ZipFile(package62.NAME) as z:
            files = {path:z.read(path) for path in z.namelist()}
    files['Anleitung-N62.txt'] = files.pop('Anleitung.txt')
    files['Start.cmd'] = files['Start.cmd'].replace(b'planen.py',b'einsicht.py')
    if files['Start.cmd'].count(b'-I -S -B -X utf8 einsicht.py')!=2:
        raise ValueError('bad launcher')
    for name in ('einsicht.py','lernen63.py','Anleitung.txt'):
        files[name] = (HERE/name).read_text('utf8').encode()
    files['vibeweights/inquiry12.py'] = Path(inquiry12.__file__).read_text('utf8').encode()
    bank = json.loads((HERE/'result.json').read_bytes())['bank']
    files['Auswahl.json'] = einsicht.pack(bank)
    body = dict(selector=PARAMS,tasks=[])
    titles = []
    for i,(tr,extra,lines,judge,_) in enumerate(tasks()):
        body['tasks'].append([tr,extra,lines,{x:judge(x) for x in tr+extra}])
        titles.append(f"{i+1} | {' '.join(fresh63.NAMES)} | {fresh63.RULES[i]}")
    files['Schalter.txt'] = ('\n'.join(titles)+'\n').encode()
    files['Schalterkurs.json'] = g.encode(dict(data=body,checksum=g.digest(body)))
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
            p = subprocess.run([sys.executable,'-I','-S','-B','-X','utf8','einsicht.py'],
                input='\n'.join([*cmds,'ende'])+'\n',cwd=root,capture_output=True,encoding='utf8',timeout=200)
            if p.returncode!=int(fail) or p.stderr:
                raise ValueError((p.returncode,p.stderr[-500:],p.stdout[-500:]))
            return p.stdout

        out = run('regeln','test 0 111111','test 3 2','obst','test 1 101010','ende',
                  *[f'demo {i}' for i in range(1,9)])
        if (out.count('Beide Köpfe und Auswahl wiederhergestellt.')!=8
                or out.count('erwarteter Nutzen')!=160 or out.count('Kontrolle ')!=32
                or out.count('Ungültige Eingabe')!=2 or 'Gemeinsam ' not in out
                or 'Zurück zu den Schaltern.' not in out or 'PT12N63' not in out):
            raise ValueError(out[-1000:])
        rows = json.loads((HERE/'result.json').read_bytes())['rows']
        sections = out.split('Beide Köpfe und Auswahl wiederhergestellt.')[:-1]
        for section,row,task in zip(sections,rows,tasks(),strict=True):
            check = row['checks']['63']
            lesson = row['lessons']['63']
            judge = task[3]
            expected = [f'{t:2}  {x} → {judge(x)} | erwarteter Nutzen {gain:.6f}'
                        for t,(x,gain) in enumerate(zip(lesson[:20],check['gains'][:20],strict=True),1)]
            if [line for line in section.splitlines() if 'erwarteter Nutzen' in line]!=expected:
                raise ValueError('lesson changed')
            checks = [line for line in section.splitlines() if line.startswith('Kontrolle ')]
            errors = [0,0]
            for x,line in zip(lesson[20:],checks,strict=True):
                if not line.startswith(f'Kontrolle {x} → {judge(x)} | '):
                    raise ValueError('control changed')
                for k,field in enumerate(line.split(' | ')[1:]):
                    errors[k] += int(field.split()[-1])!=judge(x)
            if errors!=check['losses'] or int(errors[1]<errors[0])!=check['chosen']:
                raise ValueError('control errors changed')
        path = root/'Auswahl.json'
        bank = einsicht.unpack(path.read_bytes())
        cmds,expected = [],[]
        for i,(a,b,j) in enumerate(bank,1):
            title = 'mit Quellen' if j else 'lokal'
            for n in range(64):
                x = format(n,'06b')
                cmds.append(f'test {i} {x}')
                value = g.infer((a,b)[j],x)
                expected.append(f'Lokal {g.infer(a,x)} | mit Quellen {g.infer(b,x)} | Auswahl {title} → {value}')
        original = path.read_bytes()
        bank[0][2] ^= 1
        path.write_bytes(einsicht.pack(bank))
        if 'Abweichende Köpfe oder Auswahl' not in run('demo 1'):
            raise ValueError('changed selection accepted')
        path.write_bytes(original)
        course = root/'Schalterkurs.json'
        course.write_bytes(course.read_bytes()[:-1])
        if 'Optionaler Unterricht fehlt' not in run('demo 1'):
            raise ValueError('corrupt lesson accepted')
        for f in root.rglob('*'):
            if f.is_file() and f.relative_to(root).as_posix() not in (
                    'einsicht.py','Auswahl.json','Schalter.txt','vibeweights/growth12.py',
                    'vibeweights/__init__.py','vibeweights/head12.py'):
                f.unlink()
        out = run('demo 1',*cmds)
        actual = [v for v in out.splitlines() if v.startswith('Lokal ')]
        if actual!=expected or len(actual)!=512 or 'Optionaler Unterricht fehlt' not in out:
            raise ValueError('detached output changed')
        invalid = [path.read_bytes()[:-1]]
        for j in (True,2,-1):
            bank[0][2] = j
            invalid.append(einsicht.pack(bank))
        for raw in invalid:
            path.write_bytes(raw)
            if 'ungültig' not in run(fail=True):
                raise ValueError('invalid bank accepted')
    print(NAME,Path(NAME).stat().st_size,sha256(Path(NAME).read_bytes()).hexdigest())


if __name__=='__main__':
    build()
    verify()
