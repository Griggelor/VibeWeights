"""Build and validate a reproducible offline KC kit before publishing the archive."""
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import zipfile

ROOT = Path(__file__).resolve().parents[4]
SOURCES = (
    'scripts/transfer11jv.py', 'scripts/intent11jo.py', 'scripts/banking11js.py',
    'scripts/revision11kc.py', 'src/vibeweights/__init__.py',
    'src/vibeweights/assignment11js.py', 'src/vibeweights/intent11jo.py',
    'src/vibeweights/portable11jo.py', 'src/vibeweights/transfer11jv.py',
    'src/vibeweights/deploy11jv.py', 'src/vibeweights/revision11kc.py',
    'tests/test_transfer11jv.py', 'tests/test_intent11jo.py',
    'tests/test_assignment11js.py', 'tests/test_revision11kc.py',
)
CHECK = """from hashlib import sha256
import json
import os
from pathlib import Path
import sys
import unittest

root = Path(__file__).resolve().parent
for name, digest in json.loads((root/'manifest.json').read_bytes()).items():
    if sha256((root/name).read_bytes()).hexdigest() != digest:
        raise SystemExit('Abweichende Datei: '+name)
for key in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS'):
    os.environ[key] = '1'
sys.path[:0] = [str(root/x) for x in ('.', 'src', 'scripts', 'tests')]
suite = unittest.defaultTestLoader.loadTestsFromNames(
    ['test_transfer11jv', 'test_intent11jo', 'test_assignment11js', 'test_revision11kc'])
result = unittest.TextTestRunner(verbosity=2).run(suite)
if not result.wasSuccessful() or result.skipped or result.testsRun != 41:
    raise SystemExit(1)
"""

INTRO = """# VibeWeights · Geber einzeln ändern und zurücknehmen

PT11KC erweitert den lokalen JV-Versuch. Der Empfänger lernt selbst und nimmt von zwei getrennten Schulen Gewichte auf. Jede Schule kann ihre aktuellen Gewichte ersetzen. Ein Entzug entfernt ihren Beitrag aus dem nächsten Stand. Spätere Änderungen der anderen Schule bleiben erhalten.

## Start

Das ZIP in einen neuen Ordner entpacken. Python 3.12 und NumPy 2.3.5 werden vorausgesetzt. Bei Bedarf in einer eigenen Python-Umgebung mit `python -m pip install -r requirements.txt` vorbereiten. Dies erfordert normalerweise Zugang zu einem Paketserver. Die folgenden Schritte laufen offline. Das Dateisystem für neue Lernstände muss Hardlinks unterstützen.

1. Im entpackten Ordner unter Windows `Test.cmd` oder auf allen Systemen `python -I -B selftest.py` ausführen. Erwartet werden 41 bestandene Tests ohne Auslassungen. Der Selbsttest verwendet temporäre Ordner.
2. Mit `python -I -B demo.py` die Demo starten. Sie nennt ihren neuen Arbeitsordner, der zur Einsicht erhalten bleibt. Erwartet werden Rot und Blau sowie zum Schluss OK.
3. Der Ordner examples enthält sechs synthetische Eingabedateien. Mit `python -I -B scripts/revision11kc.py --help` die Revisionsbefehle und mit `python -I -B scripts/transfer11jv.py --help` Unterricht, Export und Einsatz ansehen.

## Was die Demo prüft

Die Dateien s0 bis s10 enthalten elf aufeinanderfolgende KC-Revisionen. A und B kommen einzeln hinzu. Ein zweiter Import desselben A-Pakets unter anderem Namen scheitert. A lernt weiter, anschließend der Empfänger. Erst A, dann B werden entzogen. Ohne beide entsteht exakt derselbe JV-Empfänger wie bei einer reinen lokalen Neuschulung. Beide Geber werden wieder aufgenommen. Danach kehren der Eigenunterricht und A einzeln zu früheren Versionen zurück. Die Dateien vor und nach der Rückkehr enthalten dieselben wirksamen Gewichte. Die Änderungshistorie bleibt unterscheidbar.

`status` liefert je Linie einen Token für den nächsten Schritt. Nur die erste Aufnahme verwendet `new`. Bereits verwendete Inhalte derselben Linie erfordern zusätzlich `--restore`. Für eigene Versuche neue Ausgabepfade wählen. Änderungen überschreiben keine vorhandenen Dateien.

## Grenzen

Nur eigene, vertrauenswürdige Pakete mit derselben Bedeutung aller Klassen verwenden. Ein gleich großer unpassender Kopf kann Antworten verschlechtern. Der Export enthält anonyme Gewichtszeilen. Er garantiert weder Vertraulichkeit noch Herkunft. Der Entzug löscht frühere Pakete, Revisionen und Einsatzordner nicht. Das Werkzeug erkennt exakt gleiche Inhalte, keine Verwandtschaft ähnlicher Gewichte. Es gibt keinen Kontakt zur aktiven Population.

[Anleitung, Ergebnisse und Grenzen](https://github.com/Griggelor/VibeWeights/blob/research/pt11bo-inquiry/docs/PT11KC_RESULTS.md)
"""

DEMO = """import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import mkdtemp

root = Path(__file__).resolve().parent
examples = root/'examples'
out = Path(mkdtemp(prefix='VibeWeights-KC-'))
print('Arbeitsordner', out, flush=True)
for key in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS'):
    os.environ[key] = '1'


def execute(script, *args, expected=0):
    proc = subprocess.run([sys.executable, '-I', '-B', '-W', 'error', root/'scripts'/script, *args],
                          cwd=out, capture_output=True, timeout=120)
    if proc.returncode != expected:
        raise SystemExit(f'Fehler bei {script} {args[0]} mit Status {proc.returncode}')
    return proc.stdout


def jv(*args):
    return execute('transfer11jv.py', *args)


def kc(*args, expected=0):
    return execute('revision11kc.py', *args, expected=expected)


def token(state, line):
    return json.loads(kc('status', state))[line]['token']


def equal(left, right):
    if (out/left).read_bytes() != (out/right).read_bytes():
        raise SystemExit(f'Abweichung zwischen {left} und {right}')


for school in ('own', 'A', 'B', 'A2', 'updated'):
    jv('train', examples/(school+'.jsonl'), school+'.local')
    if school in ('A', 'B', 'A2'):
        jv('export', school+'.local', school+'.jv')
kc('init', 'own.local', 's0')
kc('put', 's0', 'A', 'new', 'A.jv', 's1', '--same-classes')
kc('put', 's1', 'B', 'new', 'B.jv', 's2', '--same-classes')
kc('put', 's2', 'copy', 'new', 'A.jv', 'blocked', '--same-classes', expected=3)
if (out/'blocked').exists():
    raise SystemExit('Kopie hat einen Zustand erzeugt')
print('A und B aufgenommen, Kopie abgewiesen.')
kc('put', 's2', 'A', token('s1', 'A'), 'A2.jv', 's3', '--same-classes')
kc('retrain', 's3', token('s0', 'local'), examples/'updated.jsonl', 's4')
for state in ('s2', 's3', 's4'):
    kc('compile', state, state+'.head')
if len({(out/(s+'.head')/'head.jo').read_bytes() for s in ('s2', 's3', 's4')}) != 3:
    raise SystemExit('Weiterlernen ohne Wirkung auf die Gewichte')
answers = jv('predict', 's4.head', examples/'queries.jsonl').decode('ascii').splitlines()
if [json.loads(row)['label'] for row in answers] != ['Rot', 'Blau']:
    raise SystemExit('Abweichende Antworten')
print('A und Empfaenger neu geschult.', *answers)
kc('drop', 's4', 'A', token('s3', 'A'), 's5')
kc('drop', 's5', 'B', token('s2', 'B'), 's6')
kc('snapshot', 's6', 'clean')
equal('clean', 'updated.local')
print('Beide Geber entzogen, Eigenstand exakt wiederhergestellt.')
kc('put', 's6', 'A', token('s6', 'A'), 'A2.jv', 's7', '--same-classes', '--restore')
kc('put', 's7', 'B', token('s6', 'B'), 'B.jv', 's8', '--same-classes', '--restore')
kc('retrain', 's8', token('s8', 'local'), examples/'own.jsonl', 's9', '--restore')
kc('put', 's9', 'A', token('s9', 'A'), 'A.jv', 's10', '--same-classes', '--restore')
for before, after in [('s4', 's8'), ('s3', 's9'), ('s2', 's10')]:
    for state in (before, after):
        kc('snapshot', state, state+'.jv')
    equal(before+'.jv', after+'.jv')
    if kc('status', before) == kc('status', after):
        raise SystemExit('Verlauf verloren')
print('Geber wieder aufgenommen, eigene und fremde Revisionen exakt zurueckgenommen.')
print('OK')
"""


def contents():
    files = {path:(ROOT/path).read_bytes().replace(b'\r\n', b'\n') for path in SOURCES}
    files.update({'README.md':INTRO.encode(), 'demo.py':DEMO.encode(), 'selftest.py':CHECK.encode(),
                  'requirements.txt':b'numpy==2.3.5\n',
                  'Test.cmd':(b'@echo off\r\ncd /d "%~dp0"\r\npython -I -B -W error selftest.py\r\n'
                              b'set result=%errorlevel%\r\npause\r\nexit /b %result%\r\n')})
    own = [('blue cobalt', 'Blau'), ('red ruby', 'Rot')]
    first = [('red', 'Source-A'), ('blue', 'Source-Z')]
    examples = {'own':own, 'A':first, 'A2':first+[('red apple', 'Source-A')],
                'B':[('blue ocean', 'Class-1'), ('red rose', 'Class-2')],
                'updated':own+[('blue sky', 'Blau')], 'queries':[('red', None), ('blue', None)]}
    for name, pairs in examples.items():
        rows = [dict(text=x, label=y) if y else dict(text=x) for x, y in pairs]
        files[f'examples/{name}.jsonl'] = b''.join(json.dumps(row).encode()+b'\n' for row in rows)
    manifest = {k:sha256(data).hexdigest() for k, data in files.items()}
    files['manifest.json'] = json.dumps(manifest, sort_keys=True, indent=2).encode()+b'\n'
    return files


def package(output, *, build=contents, checks=("selftest.py", "demo.py")):
    if output.exists():
        raise FileExistsError('Freies Ausgabeziel erforderlich')
    files = build()
    with TemporaryDirectory(dir=output.resolve().parent) as staging:
        candidate = Path(staging)/'candidate.zip'
        with zipfile.ZipFile(candidate, 'x') as archive:
            for name, value in sorted(files.items()):
                info = zipfile.ZipInfo(name, (2026, 12, 31, 0, 0, 0))
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                archive.writestr(info, value)
        with TemporaryDirectory() as work:
            with zipfile.ZipFile(candidate) as archive:
                if archive.testzip() is not None or archive.namelist() != sorted(files):
                    raise ValueError('incomplete kit')
                archive.extractall(work)
            env = dict(os.environ, TMPDIR=work, TMP=work, TEMP=work, PYTHONUTF8='1')
            for script in checks:
                subprocess.run([sys.executable, '-I', '-B', '-W', 'error', script],
                               cwd=work, env=env, check=True, timeout=240)
        os.link(candidate, output)
    print(output.name, len(files), output.stat().st_size, sha256(output.read_bytes()).hexdigest())


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('usage: package_kc.py OUTPUT.zip')
    package(Path(sys.argv[1]))
