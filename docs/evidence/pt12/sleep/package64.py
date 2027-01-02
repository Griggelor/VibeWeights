"""Reproducible private N64 lab with N63 included."""
from contextlib import chdir
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[3]/'src'), str(HERE.parent/'inquiry'),
                str(HERE.parent/'validation')]
import confirm64
import transfer64
import traum
import package63
from vibeweights.dream_cycle import Lesson

NAME = 'VibeWeights-PT12N64.zip'


def build():
    with tempfile.TemporaryDirectory() as work, chdir(work):
        package63.build()
        with zipfile.ZipFile(package63.NAME) as z:
            files = {path:z.read(path) for path in z.namelist()}
    files['Anleitung-N63.txt'] = files.pop('Anleitung.txt')
    files['Start.cmd'] = files['Start.cmd'].replace(b'einsicht.py', b'traum.py')
    if files['Start.cmd'].count(b'-I -S -B -X utf8 traum.py') != 2:
        raise ValueError('bad launcher')
    for name in ('traum.py','lernen64.py','Anleitung.txt'):
        files[name] = (HERE/name).read_text('utf8').encode()
    for module in ('dream_cycle','dream_search','dream_offline','dream_ops','dream_read','dream_revision'):
        path = f'vibeweights/{module}.py'
        files[path] = (HERE.parents[3]/'src'/path).read_text('utf8').encode()
    gap = json.loads((HERE/'gap.json').read_bytes())
    files['Erinnerung64.json'] = traum.pack({k:gap[k] for k in ('original','observed')})
    plan = json.loads((HERE/'offline6401.json').read_bytes())
    tasks = []
    for case, row in zip(transfer64.cases(), plan['rows'], strict=True):
        if row['key'] != case[0]:
            raise ValueError('task mismatch')
        heads = row['heads']
        tasks.append([case[2], heads['local'], heads['released16'], heads['released24']])
    files['Traeume.json'] = traum.pack(tasks)
    files['Referenz64.json'] = traum.pack(plan['learned'])
    bank = confirm64.c.memories()
    course = confirm64.worlds64.cases('learn')
    lessons = [(history.pool, history.rows) for history,_ in confirm64.archive(course)]
    files['Erfahrungen64.json'] = traum.pack(dict(bank=bank, lessons=lessons))
    demos = []
    for i, (_,_,title,pool,_,truth) in enumerate(course):
        lesson = Lesson(pool, bank, 6401+i)
        while (x := lesson.issue()) is not None:
            lesson.reply(x, truth(x))
        demos.append([title, (lesson.pool, lesson.rows)])
    files['Uebungen64.json'] = traum.pack(demos)
    with zipfile.ZipFile(NAME,'w') as archive:
        for name, data in files.items():
            entry = zipfile.ZipInfo(name)
            entry.create_system = 3
            archive.writestr(entry, data)


def verify():
    with tempfile.TemporaryDirectory() as work:
        root = Path(work)/'Schüler träumt'
        with zipfile.ZipFile(NAME) as z:
            z.extractall(root)
            if set(z.namelist()).intersection({'worlds64.py','transfer64.py','confirm64.py'}):
                raise ValueError('examiner included')

        def run(*cmds, fail=False):
            p = subprocess.run([sys.executable,'-I','-S','-B','-X','utf8','traum.py'],
                input='\n'.join([*cmds, 'ende'])+'\n', cwd=root, capture_output=True,
                encoding='utf8', timeout=240)
            if p.returncode != int(fail) or p.stderr:
                raise ValueError((p.returncode, p.stderr[-500:], p.stdout[-500:]))
            return p.stdout

        def snapshot():
            return {p:sha256(p.read_bytes()).digest() for p in root.rglob('*') if p.is_file()}

        before = snapshot()
        out = run('regeln','test 0 101010','test 25 101010','test 1 10101x','demo 0',
                  'alt','test 1 101010','ende','nacht','luecke','demo 1','demo 24')
        for label, count in [('Ungültige Eingabe',4), ('Zurück zu PT12N64.',1),
                             ('Acht Schalteraufgaben',1), ('\nGeneration ',6),
                             ('stimmen mit dem Referenzlauf überein',1),
                             ('N64A | Übungsaufgabe',2), ('000000, 111111',1), ('000100, 001000, 001100, 110011, 110111, 111011',1), ('| Kontrolle |',8)]:
            if out.count(label) != count:
                raise ValueError((label, out[-1200:]))
        if snapshot() != before:
            raise ValueError('lab changed files')
        for name in ('Erfahrungen64.json','Referenz64.json','Uebungen64.json'):
            path = root/name
            raw = path.read_bytes()
            path.write_bytes(raw[:-2])
            cmd = 'demo 1' if name == 'Uebungen64.json' else 'nacht'
            if 'Übung nicht verfügbar' not in run(cmd):
                raise ValueError('damaged lesson accepted')
            path.write_bytes(raw)
        # Keep only serving code. Test every prediction with no course or learner.
        for path in before:
            if path.relative_to(root).as_posix() not in {
                'traum.py','Traeume.json','vibeweights/__init__.py','vibeweights/dream_read.py'}:
                path.unlink()
        rows = json.loads((HERE/'offline6401.json').read_bytes())['rows']
        outputs = run(*(f'test {i+1} {x:06b}' for i in range(24) for x in range(64)))
        answers = [s for s in outputs.splitlines() if s.startswith('Lokal nach 24')]
        expected = []
        for row in rows:
            for x in range(64):
                a,b,c = (f'{row["heads"][name]:064b}'[63-x]
                         for name in ('local','released16','released24'))
                expected.append(f'Lokal nach 24 → {a} | Traum nach 16 → {b} | Auswahl nach 24 → {c}')
        if answers != expected:
            raise ValueError('isolated serving mismatch')
        path = root/'Traeume.json'
        path.write_bytes(path.read_bytes()[:-1])
        if 'ungültig' not in run(fail=True):
            raise ValueError('damaged bank accepted')


if __name__ == '__main__':
    build()
    verify()
    print(NAME, sha256(Path(NAME).read_bytes()).hexdigest())
