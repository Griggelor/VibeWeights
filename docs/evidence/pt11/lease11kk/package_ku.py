"""One portable choice and withdrawal kit with a frozen, verified KR history."""
from hashlib import sha256
import json
from pathlib import Path
import runpy
import sys

KO = runpy.run_path(str(Path(__file__).with_name('package_ko.py')))
KC, KH, HERE = KO['KC'], KO['KH'], KO['HERE']
EXTRA = (
    'scripts/schools11kk.py', 'scripts/window11kl.py', 'scripts/project11kq.py',
    'scripts/strategy11kr.py', 'scripts/pools11ks.py', 'scripts/holdout11ks.py',
    'src/vibeweights/strategy11kr.py', 'scripts/select11ku.py',
    'tests/test_strategy11kr.py', 'tests/test_holdout11ks.py', 'tests/test_select11ku.py',
    f'{HERE}/demo_ku.py', f'{HERE}/kr.json',
)
INTRO = """# VibeWeights · Auswahl fremder Gewichte und selbständiges Weiterlernen

**Voraussetzungen** sind Python 3.12, NumPy 2.3.5 und ein lokales Dateisystem mit Hardlinks. Das ZIP vollständig in einen neuen Ordner entpacken. Falls erforderlich, in einer eigenen Python-Umgebung einmal `python -m pip install -r requirements.txt` ausführen. Die eigentlichen Versuche laufen offline.

Unter Windows `Test.cmd` starten. Ohne Eingabepause oder unter Linux `python -I -B -W error selftest.py` verwenden. Das prüft Dateiinhalte und führt die automatischen Tests aus. Der Selbsttest enthält die KU-Demo. Die beiden jüngsten Experimente lassen sich separat starten.

```text
python -I -B -W error docs/evidence/pt11/lease11kk/demo_ku.py
python -I -B -W error docs/evidence/pt11/lease11kk/demo_ko.py
python -I -B -W error scripts/select11ku.py --help
```

KU bestimmt die Mischung aus den lokalen Beispielen, einem anonymen Geber und den früheren Erfahrungen der KR-Schulen. Bei Preis 4 kostet ein neu verursachter Fehler so viel wie vier Reparaturen. Das Beispiel prüft Übernahme, Verzicht und vollständigen Entzug. KO prüft den Zeitpunkt späterer Rückmeldungen. Die künstlichen Beispiele sind Funktionsprüfungen. Kein Verfahren hat eine allgemeine Überlegenheit belegt.

## Mit eigenen Beispielen

Für KU enthält jede Zeile der lokalen UTF-8-Datei ein JSON-Objekt wie `{"text":"blue sky","label":"A"}`. Mit Geber acht lokale Klassen, pro Klasse gleich viele verschiedene Eingaben in gerader Zahl. Auf den Versuchsaufgaben wurden zwei bis 24 Beispiele pro Klasse geprüft. Ausschließlich vertrauenswürdige JV-Gewichte verwenden. Ein explizit gewähltes Labor und ein neuer Zielordner pro Aufruf sind erforderlich.

```text
python -I -B scripts/select11ku.py eigen.jsonl Versuch1 --lab --price 1 --source Geber.jv
python -I -B scripts/select11ku.py eigen.jsonl Versuch4 --lab --price 4 --source Geber.jv
python -I -B scripts/select11ku.py eigen.jsonl Entzogen --lab --price 4
python -I -B src/vibeweights/deploy11jv.py Entzogen fragen.jsonl
```

In fragen.jsonl nur das Feld text verwenden. Die Auswahl ist für unbekannte Aufgaben experimentell. Ein erneuter Lauf ohne Geber erzeugt einen rein lokalen Stand. Frühere Dateien bleiben erhalten. Die lokale Klassentabelle enthält Namen. Gewichte gewährleisten keine Anonymität. Der Selbsttest und die Demos verändern die aktive Population nicht.

[Versuch und Nachbau](https://github.com/Griggelor/VibeWeights/blob/research/pt11bo-inquiry/docs/PT11KU_RESULTS.md) · [Messungen und Grenzen](https://github.com/Griggelor/VibeWeights/blob/research/pt11bo-inquiry/docs/PT11KS_RESULTS.md)

---

"""


def contents():
    files = KO['contents']()
    del files['manifest.json']
    for name in EXTRA:
        files[name] = (KC['ROOT']/name).read_bytes().replace(b'\r\n', b'\n')
    files['README.md'] = INTRO.encode()+files['README.md']
    modules = sorted(Path(p).stem for p in files if p.startswith('tests/test_'))
    check = KC['CHECK'].split('suite = unittest.')[0]
    check += f'suites = [unittest.defaultTestLoader.loadTestsFromName(m) for m in {modules!r}]\n'
    check += """if any(not suite.countTestCases() for suite in suites):
    raise SystemExit('Leeres Testmodul')
result = unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite(suites))
if not result.wasSuccessful() or result.skipped or result.testsRun != 186:
    raise SystemExit(1)
"""
    files['selftest.py'] = check.encode()
    manifest = {k:sha256(data).hexdigest() for k,data in files.items()}
    files['manifest.json'] = json.dumps(manifest, sort_keys=True, indent=2).encode()+b'\n'
    return files


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('usage: package_ku.py OUTPUT.zip')
    KC['package'](Path(sys.argv[1]), build=contents, checks=(
        'selftest.py','demo.py',KH['WHERE']+'/demo_kh.py',HERE+'/demo_ko.py',HERE+'/demo_ku.py'))
