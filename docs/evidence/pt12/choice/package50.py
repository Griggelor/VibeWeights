"""Build two detached banks in one offline lab and exercise the real console."""
from hashlib import sha256
import json
from contextlib import chdir
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'arena'))
import package42
sys.path.insert(0,str(ROOT))
import compare as t
import wahl

NAME = 'VibeWeights-PT12N50.zip'
g = t.g


def build():
    with tempfile.TemporaryDirectory() as work, chdir(work):
        package42.build()
        with zipfile.ZipFile(package42.NAME) as z:
            files = {path:z.read(path) for path in z.namelist()}
    files['Anleitung-N42.txt'] = files.pop('Anleitung.txt')
    files['Start.cmd'] = files['Start.cmd'].replace(b'duell.py',b'wahl.py')
    if files['Start.cmd'].count(b'wahl.py')!=2:
        raise ValueError('launcher')
    def include(p):
        return Path(p).read_text('utf8').encode()
    for name in ('wahl.py','unterricht.py','fresh_judge.py','confirm_judge.py','Anleitung.txt'):
        files[name] = include(ROOT/name)
    for mod in (g,g.h,t.c):
        files['vibeweights/'+Path(mod.__file__).name] = include(mod.__file__)
    titles,bank,alternate,packets = [],[],[],[]
    for name in ('fresh','confirm'):
        course = __import__(name)
        (tr,extra,_),hosts,_ = t.panel(name)
        data = json.loads((ROOT/(name+'-follow.json')).read_bytes())
        bank.extend(data['models'])
        alternate.extend(data['audited'])
        for i,rule in enumerate(course.RULES):
            titles.append(f"{len(titles)+1} | {' '.join(course.NAMES)} | {rule}")
            lines = [hosts[k]['deltas'][24*i:24*i+24] for k in t.HOSTS]
            packets.append(dict(tr=tr,extra=extra,signals=lines))
    files['Regeln.txt'] = ('\n'.join(titles)+'\n').encode()
    files['Schueler.json'] = wahl.pack(bank)
    files['Nachpruefung.json'] = wahl.pack(alternate)
    files['Messungen.json'] = g.encode(dict(data=packets,checksum=g.digest(packets)))
    with zipfile.ZipFile(NAME,'w') as archive:
        for name,data in files.items():
            entry = zipfile.ZipInfo(name)
            entry.create_system = 3
            archive.writestr(entry,data)


def verify():
    with tempfile.TemporaryDirectory() as work:
        root = Path(work)/'Schüler ohne Quelle'
        with zipfile.ZipFile(NAME) as z:
            z.extractall(root)
        def run(*lines,fail=False):
            p = subprocess.run([sys.executable,'-I','-S','-B','-X','utf8','wahl.py'],cwd=root,
                input='\n'.join([*lines,'ende'])+'\n',encoding='utf8',capture_output=True,timeout=150)
            if p.returncode!=int(fail) or p.stderr:
                raise ValueError(p.stderr[-500:])
            return p.stdout
        expected = []
        commands = []
        for name in ('fresh','confirm'):
            d = json.loads((ROOT/(name+'-follow.json')).read_bytes())
            for i,(w,v) in enumerate(zip(d['models'],d['audited'],strict=True)):
                for j in range(64):
                    x = format(j,'06b')
                    commands.append(f"test {i+1+8*int(name=='confirm')} {x}")
                    expected.append(f"Schüler {g.infer(w,x)} | Nachprüfung {g.infer(v,x)}")
        msg = 'Gelernter Kopf für diese Sitzung aktiv.'
        demo = run(*[f'demo {i}' for i in range(1,17)])
        if demo.count(msg)!=16 or demo.count('Messwerte')!=64:
            raise ValueError(demo[-800:])
        out = run('lernen 1','abbruch','lernen 1',*['0']*8,'original','test 0 101010',
                  'test 9 11','rechenlabor','demo doppelt','test 150 140','ende')
        if any(snip not in out for snip in ('Abgebrochen',msg,'Ursprüngliche','Ungültige Eingabe',
                                              'Vorschlag 21005','Zurück im Wirtslabor')):
            raise ValueError(out[-1200:])
        for f in ('Messungen.json','unterricht.py','fresh_judge.py','confirm_judge.py',
                  'vibeweights/choice12.py','teacher.py','lesson.py'):
            (root/f).unlink()
        out = run('demo 1',*commands)
        actual = [v for v in out.splitlines() if v.startswith('Schüler ')]
        if actual!=expected or len(actual)!=1024 or 'Optionaler Unterricht fehlt' not in out:
            raise ValueError('detachment changed predictions')
        path = root/'Schueler.json'
        path.write_bytes(path.read_bytes()[:-1])
        if 'ungültig' not in run(fail=True):
            raise ValueError('invalid bank accepted')
    print(NAME,Path(NAME).stat().st_size,sha256(Path(NAME).read_bytes()).hexdigest())


if __name__=='__main__':
    build()
    verify()
