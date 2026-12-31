"""Reproducible, source-only JV test kit. Build and verify an extracted copy."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[4]
SOURCES = (
    'scripts/transfer11jv.py','scripts/intent11jo.py','scripts/banking11js.py',
    'src/vibeweights/__init__.py','src/vibeweights/assignment11js.py',
    'src/vibeweights/intent11jo.py','src/vibeweights/portable11jo.py',
    'src/vibeweights/transfer11jv.py','src/vibeweights/deploy11jv.py',
    'tests/test_transfer11jv.py','tests/test_intent11jo.py','tests/test_assignment11js.py',
)
CHECK = """from hashlib import sha256
import json
import os
from pathlib import Path
import sys
import unittest

root = Path(__file__).resolve().parent
for name, digest in json.loads((root/'manifest.json').read_bytes()).items():
    if sha256((root/name).read_bytes()).hexdigest()!=digest:
        raise SystemExit('Datei abweichend: '+name)
for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[key]='1'
sys.path[:0] = [str(root/x) for x in ('.','src','scripts','tests')]
suite = unittest.defaultTestLoader.loadTestsFromNames(
    ['test_transfer11jv','test_intent11jo','test_assignment11js'])
result = unittest.TextTestRunner(verbosity=2).run(suite)
if not result.wasSuccessful() or result.skipped or result.testsRun!=33:
    raise SystemExit(1)
"""
INTRO = """# VibeWeights · Lokales Versuchspaket PT11JV

Für Python 3.12 und NumPy 2.3.5. Entpacken, im Paketordner bei Bedarf eine eigene Python-Umgebung einrichten und mit `python -m pip install -r requirements.txt` vorbereiten. Dafür ist normalerweise ein Paketserver erforderlich. Training, Einsatz und Selbsttest laufen anschließend offline. Python und NumPy sind nicht enthalten. Das lokale Dateisystem muss Hardlinks unterstützen.

## Start

Unter Windows `Test.cmd` oder auf allen Systemen `python -I -B selftest.py` ausführen. Erwartet werden 33 bestandene Tests. Der Selbsttest verwendet nur synthetische Beispiele, legt neue temporäre Ordner an und verändert keine eigenen Lernstände.

## Beispiel für PowerShell

Der Ordner examples enthält eigene und fremde Unterrichtsbeispiele mit abweichenden Namen, ergänzten Eigenunterricht und Fragen. Für jeden Lauf einen neuen Arbeitsordner nutzen. Das Skript `demo.py` ruft alle Schritte nacheinander auf.

```powershell
python -B demo.py
python -B scripts/transfer11jv.py --help
```

Die Ausgabe nennt den neu angelegten Ordner und die Antworten Rot und Blau. Die letzte Kontrolle vergleicht den vollständig zurückgenommenen Empfänger mit einer Neuschulung ohne Geber. Der Demo-Ordner bleibt zur Einsicht erhalten. Die eigentlichen Gewichte liegen in head.jo. Die lokalen Klassennamen stehen getrennt in labels.json.

## Grenzen

Nur Quellen mit derselben Bedeutung aller Klassen verwenden. Ein gleich großer, aber unpassender Kopf kann die Vorhersagen verschlechtern. Der Export enthält Gewichte ohne Namen. Das ist keine Garantie für Vertraulichkeit. Der Widerruf entfernt einen Beitrag aus der nächsten Revision. Frühere Kopien bleiben weiterhin verwendbar. Die Merkmale sind für englische Begriffe ausgelegt. Das Paket enthält weder Trainingsbestände noch bereits geschulte Modelle. Es arbeitet getrennt von der aktiven Population.

[Anleitung und Ergebnisse im Projekt](https://github.com/Griggelor/VibeWeights/blob/research/pt11bo-inquiry/docs/PT11JV_RESULTS.md)
"""
DEMO = """from pathlib import Path
import subprocess
import sys
from tempfile import mkdtemp

root = Path(__file__).resolve().parent
out = Path(mkdtemp(prefix='VibeWeights-JV-'))
print(out,flush=True)
def run(*words):
    return subprocess.check_output([sys.executable,'-I','-B',root/'scripts/transfer11jv.py',*words],
                                   cwd=out,timeout=120).decode('ascii').strip()

examples = root/'examples'
run('train',examples/'own.jsonl','local')
run('train',examples/'teacher.jsonl','teacher')
key = run('export','teacher','offer')
run('add','local','offer','combined','--same-classes')
run('compile','combined','inference')
answers = run('predict','inference',examples/'queries.jsonl')
print(answers)
if answers.splitlines()!=['{"label":"Rot"}','{"label":"Blau"}']:
    raise SystemExit('Unerwartete Ausgabe')
run('retrain','combined',examples/'updated.jsonl','updated')
run('remove','updated',key,'without')
run('train',examples/'updated.jsonl','reference')
if (out/'without').read_bytes()!=(out/'reference').read_bytes():
    raise SystemExit('Abweichung nach Entzug')
print('OK')
"""


def package(output):
    files = {path:(ROOT/path).read_bytes().replace(b'\r\n',b'\n') for path in SOURCES}
    files.update({'README.md':INTRO.encode(),'demo.py':DEMO.encode(),'selftest.py':CHECK.encode(),
                  'requirements.txt':b'numpy==2.3.5\n',
                  'Test.cmd':b'@echo off\r\ncd /d "%~dp0"\r\npython -I -B selftest.py\r\nset result=%errorlevel%\r\npause\r\nexit /b %result%\r\n'})
    for name,pairs in {'own':[('blue cobalt','Blau'),('red ruby','Rot')],
                       'teacher':[('red','Source-A'),('blue','Source-Z')],
                       'updated':[('blue cobalt','Blau'),('red ruby','Rot'),('blue sky','Blau')],
                       'queries':[('red',None),('blue',None)]}.items():
        files[f'examples/{name}.jsonl'] = b''.join(json.dumps(dict(text=x,label=y) if y else dict(text=x)).encode()+b'\n'
                                                   for x,y in pairs)
    files['manifest.json'] = json.dumps({k:sha256(data).hexdigest() for k,data in files.items()},
                                        sort_keys=True,indent=2).encode()+b'\n'
    with zipfile.ZipFile(output,'x') as archive:
        for name,value in sorted(files.items()):
            info = zipfile.ZipInfo(name,(2026,12,31,0,0,0))
            info.create_system = 3
            info.external_attr = 0o100644<<16
            archive.writestr(info,value)
    with tempfile.TemporaryDirectory() as work:
        with zipfile.ZipFile(output) as archive:
            if archive.testzip() is not None or len(archive.namelist())!=len(files):
                raise ValueError('incomplete kit')
            archive.extractall(work)
        for script in ('selftest.py','demo.py'):
            cmd = [sys.executable,'-I','-B','-W','error',script]
            if script=='selftest.py':
                subprocess.run(cmd,cwd=work,check=True,timeout=180)
            else:
                import os
                env = dict(os.environ,TMPDIR=work,TMP=work,TEMP=work)
                subprocess.run(cmd,cwd=work,env=env,check=True,timeout=180)
    print(output.name,len(files),output.stat().st_size,sha256(output.read_bytes()).hexdigest())


if __name__=='__main__':
    package(Path(sys.argv[1]))
