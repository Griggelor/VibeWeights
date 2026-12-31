"""Extend the reproducible KU source kit. No original text or images are packaged."""
import ast
from hashlib import sha256
import json
from pathlib import Path
import runpy
import sys

KU = runpy.run_path(str(Path(__file__).resolve().parents[1]/'lease11kk'/'package_ku.py'))
KC, HERE = KU['KC'], KU['HERE']
STUDIES = ('peers11kx', 'query11kz', 'sparse11la')
EXTRA = (
    *(f'src/vibeweights/{name}.py' for name in STUDIES),
    *(f'scripts/{name}.py' for name in (*STUDIES, 'select11lb')),
    *(f'tests/test_{name}.py' for name in (*STUDIES, 'select11lb')),
    f'{HERE}/kk.json', f'{HERE}/ks.json',
)

INTRO = """# VibeWeights · PT11LD · Lokales Testpaket

Das Archiv vollständig in einen neuen Ordner entpacken. Python 3.12, NumPy 2.3.5 und ein lokales Dateisystem mit Hardlinks verwenden. Gegebenenfalls einmal in einer eigenen Python-Umgebung `python -m pip install -r requirements.txt` ausführen. Für den Selbsttest ist anschließend kein Netzwerk nötig.

Unter Windows `Test.cmd` starten. Ohne Eingabepause oder unter Linux `python -I -B -W error selftest.py` ausführen. Der Test prüft die Dateiinhalte und die alten und neuen Testfälle. Er meldet die tatsächlich ausgeführte Anzahl und endet bei Erfolg mit OK. Fehler, ausgelassene Tests und unvollständige Testmodule führen zum Abbruch.

## LB mit eigenen lokalen Beispielen

Eine UTF-8-Datei mit einem JSON-Objekt wie `{"text":"blue sky","label":"A"}` je Zeile verwenden. Mit Geber mindestens zwei Klassen und je Klasse mindestens zwei verschiedene Beispiele bereitstellen. Die Anzahl darf zwischen Klassen abweichen. Ohne Geber gilt der lokale JV-Vertrag. Pro Versuch einen neuen Ausgabeordner wählen. Nur vertrauenswürdige JV-Gewichte verwenden. Ein Fehler kostet wahlweise so viel wie eine oder vier Reparaturen.

```text
python -I -B scripts/select11lb.py --help
python -I -B scripts/select11lb.py eigen.jsonl VersuchLB --lab --price 1 --source Geber.jv
python -I -B scripts/select11lb.py eigen.jsonl Eigenstand --lab --price 1
python -I -B src/vibeweights/deploy11jv.py Eigenstand fragen.jsonl
```

Die Fragendatei enthält nur das Feld text. Der zweite Lernlauf stellt den Eigenstand aus dem lokalen Unterricht wieder her. Frühere Dateien bleiben bestehen. Die Klassentabelle enthält die lokalen Bezeichnungen. Gewichte garantieren keine Anonymität.

## Versuchsgrenzen

KX prüft die gemeinsame Einschätzung von Quellen, KZ die Kosten einer zusätzlichen Prognose und LA die Zielkonkurrenz sowie selbständiges Weiterlernen. Der Selbsttest verwendet künstliche Beispiele und gespeicherte Messwerte. Für die vollständigen Wirkungsversuche werden zusätzlich die Originaldaten aus dem Forschungsprojekt benötigt. Originaltexte und Bildbestände sind nicht enthalten. Die aktive Population bleibt unverändert. Die folgenden älteren Anleitungen gelten jeweils für die dort genannten Werkzeuge. Die Beschränkung auf acht Klassen mit Geber betrifft KU.

---

"""

RUN = """
os.environ['PYTHONPATH'] = os.pathsep.join(str(root/x) for x in ('.', 'src', 'scripts', 'tests'))


def test_names(suite):
    for case in suite:
        if isinstance(case, unittest.TestSuite):
            yield from test_names(case)
        else:
            yield case.id()


suite = unittest.TestSuite()
for module, declared in expected.items():
    group = unittest.defaultTestLoader.loadTestsFromName(module)
    if (not declared or sorted(test_names(group)) != declared
            or Path(sys.modules[module].__file__).resolve() != root/'tests'/(module+'.py')):
        raise SystemExit('Abweichendes Testmodul ' + module)
    suite.addTest(group)
count = sum(map(len, expected.values()))
result = unittest.TextTestRunner(verbosity=2).run(suite)
if (not result.wasSuccessful() or result.skipped or result.expectedFailures
        or result.testsRun != count):
    raise SystemExit(1)
"""


def declarations(files):
    """Freeze test identities independently of unittest's runtime discovery."""
    result = {}
    for path in sorted(files):
        if not path.startswith('tests/test_'):
            continue
        module = Path(path).stem
        names = sorted(f'{module}.{cls.name}.{method.name}'
                       for cls in ast.parse(files[path]).body if isinstance(cls, ast.ClassDef)
                       for method in cls.body if isinstance(method, ast.FunctionDef)
                       and method.name.startswith('test'))
        if not names or len(set(names)) != len(names) or module in result:
            raise ValueError(f'empty or ambiguous test module {module}')
        result[module] = names
    return result


def contents():
    files = KU['contents']()
    del files['manifest.json']
    for path in EXTRA:
        files[path] = (KC['ROOT']/path).read_bytes().replace(b'\r\n', b'\n')
    files['README.md'] = INTRO.encode() + files['README.md']
    prefix = KC['CHECK'].split('suite = unittest.')[0]
    files['selftest.py'] = (prefix + f'expected = {declarations(files)!r}\n' + RUN).encode()
    manifest = {k:sha256(data).hexdigest() for k,data in files.items()}
    files['manifest.json'] = json.dumps(manifest, sort_keys=True, indent=2).encode()+b'\n'
    return files


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('usage: package_ld.py OUTPUT.zip')
    KC['package'](Path(sys.argv[1]), build=contents, checks=(
        'selftest.py', 'demo.py', KU['KH']['WHERE']+'/demo_kh.py',
        HERE+'/demo_ko.py', HERE+'/demo_ku.py'))
