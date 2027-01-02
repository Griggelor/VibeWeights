"""Reproducible, dependency-free lab including the older offline branches."""
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'scope'))
import package34
from vibeweights import arena12 as a

NAME = 'VibeWeights-PT12N42.zip'


def build():
    package34.build()
    with zipfile.ZipFile(package34.NAME) as z:
        files = {path:z.read(path) for path in z.namelist()}
    files['Anleitung-N34.txt'] = files.pop('Anleitung.txt')
    files['Start.cmd'] = files['Start.cmd'].replace(b'bereich.py',b'duell.py')
    if files['Start.cmd'].count(b'duell.py')!=2:
        raise ValueError('missing launcher')
    for name in ('Anleitung.txt','duell.py','lesson.py','tempo.py'):
        files[name] = package34.package26.utf8(ROOT/name)
    files['vibeweights/arena12.py'] = package34.package26.utf8(a.__file__)
    with zipfile.ZipFile(NAME,'w') as archive:
        for name,data in files.items():
            entry = zipfile.ZipInfo(name)
            entry.create_system = 3
            archive.writestr(entry,data)


def verify():
    with tempfile.TemporaryDirectory() as work:
        root = Path(work)/'Schüler mit zwei Ständen'
        with zipfile.ZipFile(NAME) as z:
            z.extractall(root)
        def run(*lines):
            p = subprocess.run([sys.executable,'-I','-S','-B','-X','utf8','duell.py'],cwd=root,
                input='\n'.join([*lines,'ende'])+'\n',encoding='utf8',capture_output=True,timeout=30)
            if p.returncode or p.stderr:
                raise ValueError(p.stderr[-500:])
            return p.stdout
        def need(out,*snippets):
            for snippet in snippets:
                if snippet not in out:
                    raise ValueError((snippet,out[-1200:]))
                out = out.partition(snippet)[2]
        need(run('demo doppelt','test 150 140','test 150 7','test 20 20','speichern 1',
                 'demo gemeinsam','test 150 140','speichern 1','speichern 2'),
             '2 Spezialisten','Vorschlag 21005','Vorschlag 1046','Vorschlag 400','Duell gespeichert',
             'Vorschlag 20993','bleibt unverändert','Duell gespeichert')
        path = root/'Duell-1.json'
        copy = path.read_bytes()
        for filename in ('lesson.py','teacher.py'):
            (root/filename).unlink()
        need(run('test 150 140','laden 1','test 150 140','laden 2','test 150 140','test 75 120',
                 'anfrage 150 141','demo doppelt','laden 1','test 4096 7','bereich','labor',
                 '2 125 7','ende','ende','test 150 140'),
             'Nur Grundwert 21000','Duell geladen','Vorschlag 21005','Duell geladen',
             'Vorschlag 20993','Vorschlag 9000','Nur zur Abfrage','Optionales Modul fehlt',
             'Nur Grundwert 28672','Ergebnis 875','Zurück im Rechenlabor','Vorschlag 21005')
        # Test the manual route with a separate, unseen teacher and an aborted request.
        prompts = ['neu','anfrage 151 141','abbruch','anfrage 151 141']
        student = a.Arena(a.e.seed()[1])
        def truth(p):
            x,y = p
            return x*y+8*(x>=70)
        for _ in range(4):
            p = a.choose(151,student.history,student.blocked)
            prompts.append(str(truth(p)))
            student.offer(p,truth(p))
        for token,p,value in student.propose(151):
            prompts.append('ja' if value==truth(p) else 'nein')
        need(run(*prompts,'test 151 3','speichern 3','laden 3','test 151 3'),
             'Abgebrochen','Anfrage 1','Vorschlag 461','Duell gespeichert','Duell geladen','Vorschlag 461')
        need(run('neu bedarf','anfrage 151 141','anfrage 151 143','anfrage 151 145',
                 'anfrage 151 147',*prompts[4:],'test 151 3'),
             'Nur Grundwert','Nur Grundwert','Nur Grundwert','Anfrage 4','Vorschlag 461')
        path.write_bytes(copy.replace(b'"weight":-4',b'"weight":-3'))
        need(run('laden 2','laden 1','test 150 140','laden ../2','test 150 140'),
             'Duell geladen','ungültig','Vorschlag 20993','ungültig','Vorschlag 20993')
    print(NAME,Path(NAME).stat().st_size,sha256(Path(NAME).read_bytes()).hexdigest())


if __name__=='__main__':
    build()
    verify()
