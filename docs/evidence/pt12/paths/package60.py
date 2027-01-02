"""Reproducible offline lab including the older interactive lessons."""
from contextlib import chdir
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

import panel
import followup
import grow as e
import wege
from grow import s,z,g,ROOT
sys.path.insert(0,str(ROOT.parent/'choice'))
import package50

NAME = 'VibeWeights-PT12N60.zip'


def build():
    with tempfile.TemporaryDirectory() as work, chdir(work):
        package50.build()
        with zipfile.ZipFile(package50.NAME) as archive:
            files = {path:archive.read(path) for path in archive.namelist()}
    files['Anleitung-N50.txt'] = files.pop('Anleitung.txt')
    files['Start.cmd'] = files['Start.cmd'].replace(b'wahl.py',b'wege.py')
    if files['Start.cmd'].count(b'wege.py')!=2:
        raise ValueError('bad launcher')
    for name in ('wege.py','wachsen.py','Anleitung.txt'):
        files[name] = (ROOT/name).read_text('utf8').encode()
    for module in (s.p,z):
        path = Path(module.__file__)
        files['vibeweights/'+path.name] = path.read_text('utf8').encode()
    params = json.loads((ROOT/'selector.json').read_bytes())['new']['long']
    titles,bank,tasks = [],[],[]
    for name,source,iterator in [('new',panel,s.tasks('new')),('later',followup,e.follow())]:
        stored = json.loads((ROOT/('growth-'+name+'.json')).read_bytes())
        for i,(tr,extra,lines,judge,_) in enumerate(iterator):
            titles.append(f"{len(titles)+1} | {' '.join(source.NAMES)} | {source.RULES[i]}")
            labels = {x:judge(x) for x in tr+extra}
            tasks.append([tr,extra,lines,labels])
            obj = z.Growth(tr,extra,lines,params)
            for _ in range(8):
                token,x = obj.issue()
                obj.reply(token,labels[x])
            head = obj.contest().head
            if g.digest(head)!=stored['events'][i]['8']['ids']['growth']:
                raise ValueError('wrong initial head')
            bank.append([head,stored['models24'][i]])
    files['Aufgaben.txt'] = ('\n'.join(titles)+'\n').encode()
    files['Wege.json'] = wege.pack(bank)
    body = dict(selector=params,tasks=tasks)
    files['Kurs.json'] = g.encode(dict(data=body,checksum=g.digest(body)))
    with zipfile.ZipFile(NAME,'w') as archive:
        for name,data in files.items():
            entry = zipfile.ZipInfo(name)
            entry.create_system = 3
            archive.writestr(entry,data)


def verify():
    with tempfile.TemporaryDirectory() as work:
        root = Path(work)/'Schüler übt'
        with zipfile.ZipFile(NAME) as zf:
            zf.extractall(root)
        def run(*cmds,fail=False):
            proc = subprocess.run([sys.executable,'-I','-S','-B','-X','utf8','wege.py'],
                input='\n'.join([*cmds,'ende'])+'\n',cwd=root,capture_output=True,encoding='utf8',timeout=200)
            if proc.returncode!=int(fail) or proc.stderr:
                raise ValueError(proc.stderr[-500:])
            return proc.stdout
        out = run('test 21 000000','test 3 2','alt','ende','korrektur 6',
                  *[f'demo {i}' for i in range(1,21)])
        if (out.count('Lernlauf beendet.')!=21 or out.count('Ungültige Eingabe')!=2 or
                'Urteil 5 berichtigt' not in out or 'Zurück bei den Lernwegen' not in out
                or 'Mutation' not in out):
            raise ValueError(out[-1000:])
        path = root/'Wege.json'
        bank = wege.unpack(path.read_bytes())
        commands,expected = [],[]
        for i,(a,b) in enumerate(bank,1):
            for j in range(64):
                x = format(j,'06b')
                commands.append(f'test {i} {x}')
                expected.append(f'Nach 8 Urteilen {g.infer(a,x)} | nach 24 Urteilen {g.infer(b,x)}')
        for f in root.rglob('*'):
            if f.is_file() and f.relative_to(root).as_posix() not in (
                    'wege.py','Wege.json','Aufgaben.txt','vibeweights/growth12.py',
                    'vibeweights/__init__.py','vibeweights/head12.py'):
                f.unlink()
        out = run('demo 1',*commands)
        actual = [v for v in out.splitlines() if v.startswith('Nach 8 Urteilen')]
        if actual!=expected or len(actual)!=1280 or 'Optionaler Unterricht fehlt' not in out:
            raise ValueError('detached output changed')
        path.write_bytes(path.read_bytes()[:-1])
        if 'ungültig' not in run(fail=True):
            raise ValueError('invalid bank accepted')
    print(NAME,Path(NAME).stat().st_size,sha256(Path(NAME).read_bytes()).hexdigest())


if __name__=='__main__':
    build()
    verify()
