"""One self-tested KC+KH kit, including a fixed, portable KD estimator."""
from hashlib import sha256
import json
from pathlib import Path
import runpy
import sys

KC = runpy.run_path(str(Path(__file__).with_name('package_kc.py')))
WHERE = 'docs/evidence/pt11/utility11jy'
EXTRA = (
    'scripts/feedback11kh.py', 'scripts/assess11kd.py', 'scripts/utility11jy.py',
    'scripts/home11jz.py', 'scripts/teach11kd.py', 'scripts/partial11ju.py',
    'src/vibeweights/pair11kg.py', 'src/vibeweights/outcome11kd.py',
    'src/vibeweights/utility11jy.py', 'src/vibeweights/partial11ju.py',
    'src/vibeweights/confirm11jx.py', f'{WHERE}/demo_kh.py', f'{WHERE}/kd_fit.json',
    'tests/test_feedback11kh.py', 'tests/test_pair11kg.py', 'tests/test_assess11kd.py',
    'tests/test_outcome11kd.py', 'tests/test_utility11jy.py',
)
GUIDE = """# VibeWeights · Lernen mit späteren eigenen Rückmeldungen

Dieses Paket enthält KH und den bisherigen KC-Versuch im selben Ordner. Python 3.12 mit NumPy 2.3.5 und ein Dateisystem mit Hardlinks verwenden. Unter Windows vollständig entpacken und Test.cmd starten. Ohne Eingabepause prüft `python -I -B -W error selftest.py` dieselben Dateien. Der Selbsttest enthält den Ablauf von KH.

## Was KH prüft

`python -I -B -W error docs/evidence/pt11/utility11jy/demo_kh.py` erstellt vorübergehend vier künstliche Klassen, zwei anonyme Geber und zwei zeitlich getrennte eigene Lerndateien. Erwartet werden vier richtige Antworten mit beiden Gebern, zwei mit A, drei mit B und eine ohne Geber. Das Beispiel prüft den Programmweg. Auf den getrennten echten Anfragen hat KG die beste einfache Referenz verfehlt.

Mit `python -I -B scripts/feedback11kh.py --help` die Optionen ansehen. Jede Zeile der beiden Lerndateien enthält ein JSON-Objekt mit text und label wie in examples/own.jsonl. Für KH pro Datei eine gerade und für alle Klassen gleiche Anzahl verschiedener Beispiele verwenden. Die kleinen KC-Beispiele unten sind nur für KC ausgelegt. Bei jeder Wiederholung einen freien Ausgabeordner angeben.

```text
python -I -B scripts/feedback11kh.py alt.jsonl neu.jsonl Versuch1 --lab --source A.jv --source B.jv
python -I -B scripts/feedback11kh.py alt.jsonl neu.jsonl Versuch2 --lab --source B.jv
python -I -B scripts/feedback11kh.py alt.jsonl neu.jsonl Versuch3 --lab
python -I -B src/vibeweights/deploy11jv.py Versuch1 fragen.jsonl
```

Die Quellen bestehen aus anonymen JV-Gewichten gleicher Klassenzahl. Die Berechnung verwendet die mitgelieferten KD-Gewichte und beide zeitlich getrennten lokalen Lerndateien. Ein Entzug berechnet einen neuen Stand ganz ohne den entzogenen Geber. Frühere Dateien bleiben erhalten. Nur eigene vertrauenswürdige Pakete verwenden. Keine automatische Teilnahme der aktiven Population.

[Messungen und Grenzen](https://github.com/Griggelor/VibeWeights/blob/research/pt11bo-inquiry/docs/PT11KH_RESULTS.md)

---

"""


def contents():
    files = KC['contents']()
    del files['manifest.json']
    for name in EXTRA:
        files[name] = (KC['ROOT']/name).read_bytes().replace(b'\r\n', b'\n')
    files['README.md'] = GUIDE.encode()+files['README.md'].replace(b'41 bestandene Tests', b'alle Tests')
    modules = [Path(p).stem for p in (*KC['SOURCES'], *EXTRA) if p.startswith('tests/')]
    check = KC['CHECK'].split('suite = unittest.')[0]
    check += f'suites = [unittest.defaultTestLoader.loadTestsFromName(m) for m in {modules!r}]\n'
    check += """if any(not suite.countTestCases() for suite in suites):
    raise SystemExit('Leeres Testmodul')
result = unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite(suites))
if not result.wasSuccessful() or result.skipped or result.testsRun < 100:
    raise SystemExit(1)
"""
    files['selftest.py'] = check.encode()
    manifest = {k:sha256(data).hexdigest() for k, data in files.items()}
    files['manifest.json'] = json.dumps(manifest, sort_keys=True, indent=2).encode()+b'\n'
    return files


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('usage: package_kh.py OUTPUT.zip')
    KC['package'](Path(sys.argv[1]), build=contents,
                  checks=('selftest.py', 'demo.py', f'{WHERE}/demo_kh.py'))
