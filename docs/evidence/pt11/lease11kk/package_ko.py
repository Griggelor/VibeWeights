"""One reproducible portable test kit for local projection and withdrawal trials."""
from hashlib import sha256
import json
from pathlib import Path
import runpy
import sys

KH = runpy.run_path(str(Path(__file__).resolve().parents[1]/'utility11jy'/'package_kh.py'))
KC = KH['KC']
HERE = 'docs/evidence/pt11/lease11kk'
EXTRA = (
    'scripts/unequal11kf.py', 'src/vibeweights/unequal11kf.py', 'tests/test_unequal11kf.py',
    'scripts/transfer11kn.py', 'src/vibeweights/transfer11kn.py', 'tests/test_transfer11kn.py',
    'src/vibeweights/retire11km.py', 'tests/test_retire11km.py',
    'scripts/live11ko.py', 'tests/test_live11ko.py', 'tests/test_guard11ko.py',
    'src/vibeweights/projection11kq.py', 'tests/test_projection11kq.py',
    f'{HERE}/demo_ko.py', 'docs/PT11KO_RESULTS.md', 'docs/PT11KQ_PLAN.md'
)
GUIDE = """# VibeWeights · Lokales Lernen und Geberentzug

Python 3.12 mit NumPy 2.3.5 und ein Dateisystem mit Hardlinks sind erforderlich. Das Archiv vollständig in einen neuen Ordner entpacken. Falls NumPy fehlt, in einer eigenen Python-Umgebung einmal `python -m pip install -r requirements.txt` ausführen. Die folgenden Tests laufen offline.

Unter Windows `Test.cmd` starten. Ohne Eingabepause oder unter Linux `python -I -B -W error selftest.py` verwenden. Der Lauf prüft die Dateiinhalte und die Programmpfade einschließlich verzögerter Rückmeldungen, einer neuen Geberversion und eines vollständigen Entzugs. Das Beispiel lässt sich einzeln starten.

```text
python -I -B -W error docs/evidence/pt11/lease11kk/demo_ko.py
python -I -B -W error scripts/live11ko.py --help
python -I -B -W error scripts/transfer11kn.py --help
```

Die KO-Demo erzeugt nur temporäre künstliche Unterrichtsdaten. Erwartet werden 64 von 72 richtigen Antworten bei 24 Zusatzprüfungen. Nach dem Entzug bleibt ein mit dem vollständigen lokalen Unterricht identischer Kopf. Das Beispiel ist gezielt für die Funktionsprüfung konstruiert. Die neuen realen Sprachaufgaben belegen keinen allgemeinen Vorteil des Reglers.

Für eigene Versuche das Kapitel „Ausführen“ in docs/PT11KO_RESULTS.md lesen. Nur vertrauenswürdige Gewichtspakete verwenden. Der Endstand enthält lokale Klassenbezeichnungen. Alte Dateien werden durch einen späteren Entzug nicht gelöscht. KN prüft ungleich große Quellen in einer getrennten Versuchslinie. Das KQ-Modul wird im Selbsttest mit geprüften Rechenbeispielen ausgeführt. Die bisherigen Versuche bleiben im selben Paket enthalten. Keine Verbindung zur aktiven Population.

[Messungen, Nachbau und Grenzen im Projekt](https://github.com/Griggelor/VibeWeights/blob/research/pt11bo-inquiry/docs/COURSE11KK.md)

---

"""


def contents():
    files = KH['contents']()
    del files['manifest.json']
    for name in EXTRA:
        files[name] = (KC['ROOT']/name).read_bytes().replace(b'\r\n', b'\n')
    files['README.md'] = GUIDE.encode()+files['README.md']
    modules = sorted(Path(p).stem for p in files if p.startswith('tests/test_'))
    check = KC['CHECK'].split('suite = unittest.')[0]
    check += f'suites = [unittest.defaultTestLoader.loadTestsFromName(m) for m in {modules!r}]\n'
    check += """if any(not suite.countTestCases() for suite in suites):
    raise SystemExit('Leeres Testmodul')
result = unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite(suites))
if not result.wasSuccessful() or result.skipped or result.testsRun < 160:
    raise SystemExit(1)
"""
    files['selftest.py'] = check.encode()
    manifest = {k:sha256(data).hexdigest() for k,data in files.items()}
    files['manifest.json'] = json.dumps(manifest, sort_keys=True, indent=2).encode()+b'\n'
    return files


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('usage: package_ko.py OUTPUT.zip')
    KC['package'](Path(sys.argv[1]), build=contents,
                  checks=('selftest.py', 'demo.py', KH['WHERE']+'/demo_kh.py', HERE+'/demo_ko.py'))
