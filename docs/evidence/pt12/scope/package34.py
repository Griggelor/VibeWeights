"""Reproducible offline lab with detachable teaching example and old student."""
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'intent'))
import package26
from vibeweights import scope12 as s

NAME = 'VibeWeights-PT12N34.zip'


def build():
    package26.build()
    with zipfile.ZipFile(package26.NAME) as z:
        files = {path:z.read(path) for path in z.namelist()}
    files['Anleitung-N26.txt'] = files.pop('Anleitung.txt')
    files['Start.cmd'] = files['Start.cmd'].replace(b'labor.py',b'bereich.py')
    for name in ('Anleitung.txt','bereich.py','teacher.py'):
        files[name] = package26.utf8(ROOT/name)
    files['vibeweights/scope12.py'] = package26.utf8(s.__file__)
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
        def run(*lines):
            p = subprocess.run([sys.executable,'-I','-S','-B','-X','utf8','bereich.py'],cwd=root,
                input='\n'.join([*lines,'ende'])+'\n',encoding='utf8',capture_output=True,timeout=30)
            if p.returncode or p.stderr:
                raise ValueError(p.stderr[-500:])
            return p.stdout
        def need(out,*snippets):
            if not all(snip in out for snip in snippets):
                raise ValueError(out[-1500:])
        path = root/'Spezialist.json'
        need(run('demo 50','lernen 128','abbruch','test 125 7','test 20 7','speichern','demo 100','speichern'),
             'Abgebrochen','Vorschlag 861','Vorschlag 140','Spezialist gespeichert','bleibt unverändert')
        raw = path.read_bytes()
        model = s.Model.load(raw,s.e.seed()[1])
        if model.expert!=s.Patch(0,'bulk',-1,50,4096):
            raise ValueError('demo drift')
        need(run('demo 2116','test 2300 2'),'Vorschlag 4600')
        (root/'teacher.py').unlink()
        need(run('test 125 7','laden','test 125 7','demo 50','test 5000 7','labor',
                 '2 125 7','16 apfel birne','ende','test 125 7'),
             'Nur Grundwert 875','Spezialist geladen','Vorschlag 861','Optionales Modul fehlt',
             'Nur Grundwert 35000','Ergebnis 875','Ergebnis enrib','Zurück im Bereichslabor')
        pairs = [(a,b) for a in range(1,4097) for b in (3,17)]
        result = run('laden',*[f'test {a} {b}' for a,b in pairs])
        actual = [int(line.split('Vorschlag ')[1]) for line in result.splitlines() if '| Vorschlag ' in line]
        if actual!=[(a-a//50)*b for a,b in pairs]:
            raise ValueError('threshold drift after removing teacher')
        # Human teaching path: answer all questions in a new branch, without demo module.
        prompts = []
        student = s.Apprentice(s.e.seed()[1])
        for limit in (32,128,512):
            def truth(x):
                a,b = x
                return a*b+(4 if b>=70 else 0)
            for _ in range(4):
                x = s.choose(limit,student.history,student.blocked)
                prompts.append(str(truth(x)))
                student.offer(x,truth(x))
            for token,x,y in student.propose(limit,bounded='cautious'):
                ok = truth(x)==y
                prompts.append('ja' if ok else 'nein')
                student.reply(token,ok)
        need(run('lernen 512',*prompts,'test 12 95','test 90 12'),
             'Vorschlag 1144','Vorschlag 1080')
        path.write_bytes(raw.replace(b'"weight":-1',b'"weight":-9'))
        need(run('laden','test 125 7'),'ungültig','Nur Grundwert 875')
    print(NAME,Path(NAME).stat().st_size,sha256(Path(NAME).read_bytes()).hexdigest())


if __name__=='__main__':
    build()
    verify()
