"""One offline kit retaining LD and adding the cumulative LE, LG and LH trials."""
from hashlib import sha256
import json
from pathlib import Path
import runpy
import sys

LD = runpy.run_path(str(Path(__file__).with_name('package_ld.py')))
KC, KU, HERE = LD['KC'], LD['KU'], LD['HERE']
DEMO = 'docs/evidence/pt11/peer11kx/demo_li.py'
STUDIES = ('cumulative11le', 'prior11lg', 'compact11lh')
EXTRA = (DEMO, *(f'{folder}{module}.py' for module in STUDIES
                 for folder in ('src/vibeweights/', 'scripts/', 'tests/test_')))
INTRO = """# VibeWeights · PT11LI · Was bleibt ohne Geber?

Das ZIP vollständig in einen neuen Ordner entpacken. Python 3.12 mit NumPy 2.3.5 und ein lokales Dateisystem mit Hardlinks verwenden. Gegebenenfalls einmal in einer eigenen Python-Umgebung `python -m pip install -r requirements.txt` ausführen. Die folgenden Aufgaben laufen offline.

**Kurze Demo** im entpackten Ordner starten.

```text
python -I -B -W error docs/evidence/pt11/peer11kx/demo_li.py
```

Drei Arten künstlicher Signale haben jeweils mehrere Erkennungsmerkmale. Einen Teil davon kennt nur der Geber. Der Schüler prüft die angebotenen Gewichte an eigenen Beispielen. Zwei Richtungen helfen und gehen einmalig in den Lernstand ein. Eine getrennte Rechnung bewahrt die ausschließlich lokalen Erfahrungen.

Nach dem Neustart erhält der Schüler zehn weitere Lektionen ohne den Geber. Vor und nach dieser Folge löst er alle drei Prüfaufgaben. Rein lokal löst er eine. Nach der Rücknahme müssen alle elf lokalen Zwischenstände dieselben Gewichte liefern wie eine vollständige Neuschulung. Bei Abweichung bricht die Demo ab. Die Signale sind für diese Funktionsprüfung konstruiert. Die Zahlen erlauben keine Aussage zur Wirkung auf echte Sprachaufgaben.

**Vollständiger Selbsttest** unter Windows mit `Test.cmd` oder ohne Eingabepause auf beiden Systemen mit `python -I -B -W error selftest.py`. Der Selbsttest prüft das Paket, führt alle bisherigen und neuen Testmodule aus und startet die kurze Demo. Er nennt die tatsächliche Testzahl. Am Ende muss OK stehen.

LE erhält die Statistik aller bisherigen Lektionen. LG ergänzt ausgewählte Gewichtsrichtungen. LH speichert die belegten Spalten der LE-Statistik und stellt sie verlustfrei wieder her. Diese Lernstände enthalten sensible Informationen. Wer beide Spuren vergleicht, kann die übernommenen Beiträge aus ihrer Differenz bestimmen. Die Rücknahme entfernt keine älteren Exporte. Eine Prüfsumme kann Änderungen erkennen. Sie garantiert keine vertrauenswürdige Herkunft. Nur eigene oder anderweitig vertrauenswürdige Lernstände laden. Das Paket enthält keine fremden Originaltexte oder Bilder und ändert die aktive Population nicht. Die folgenden Anleitungen betreffen die jeweils genannten älteren Werkzeuge.

---

"""

RUN_DEMO = """
import subprocess
subprocess.run([sys.executable, '-I', '-B', '-W', 'error', root/'docs/evidence/pt11/peer11kx/demo_li.py'],
               cwd=root, check=True, timeout=60)
"""


def contents():
    files = LD['contents']()
    del files['manifest.json']
    for path in EXTRA:
        files[path] = (KC['ROOT']/path).read_bytes().replace(b'\r\n', b'\n')
    files['README.md'] = INTRO.encode() + files['README.md']
    prefix = KC['CHECK'].split('suite = unittest.')[0]
    modules = LD['declarations'](files)
    files['selftest.py'] = (prefix + f'expected = {modules!r}\n' + LD['RUN'] + RUN_DEMO).encode()
    manifest = {k:sha256(data).hexdigest() for k,data in files.items()}
    files['manifest.json'] = json.dumps(manifest, sort_keys=True, indent=2).encode()+b'\n'
    return files


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('usage: package_li.py OUTPUT.zip')
    KC['package'](Path(sys.argv[1]), build=contents, checks=(
        'selftest.py', 'demo.py', KU['KH']['WHERE']+'/demo_kh.py',
        HERE+'/demo_ko.py', HERE+'/demo_ku.py'))
