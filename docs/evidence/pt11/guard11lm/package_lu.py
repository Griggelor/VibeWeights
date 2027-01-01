"""Reproducible LI kit extended with LM feedback, LO revisions and LP restart."""
from hashlib import sha256
import json
from pathlib import Path
import runpy
import sys

LR = runpy.run_path(str(Path(__file__).with_name('package_lr.py')))
KC, LD, KU, HERE = LR['KC'], LR['LD'], LR['KU'], LR['HERE']
DEMO = 'docs/evidence/pt11/guard11lm/demo_lu.py'
EXTRA = (DEMO, *(f'{folder}{module}.py' for module in ('ledger11ls','admit11lt')
                 for folder in ('src/vibeweights/', 'tests/test_')))

INTRO = """# VibeWeights · PT11LU · Lokaler Versuch

Entpacken, Python 3.12 und NumPy 2.3.5 verwenden. Bei Bedarf einmal `python -m pip install -r requirements.txt` in einer eigenen Umgebung ausführen. Für die vollständigen Tests ein lokales Dateisystem mit Hardlinks verwenden. Unter Windows `Test.cmd` starten, sonst `python -I -B -W error selftest.py`. Erwartet werden 291 bestandene Tests und drei integrierte Demos. Die Prüfungen laufen nach der Einrichtung offline.

Für die kurze Probe `python -I -B -W error docs/evidence/pt11/guard11lm/demo_lu.py` ausführen. Drei Richtungen bestehen die Eingangsprüfung. Zwei davon werden als getrennte Beiträge gespeichert. Nach Wiederaufnahme und zehn Lektionen sollen die Zahl der richtigen Antworten beim einzelnen Entfernen von drei auf zwei und auf eine fallen. Die Probe nutzt künstliche Eingaben.

LS speichert das Register mit der lokalen Spur, aktiven Gewichtsbeiträgen und Versionssperren. Für einen Wiederanlauf mit Einzelwiderruf das vollständige Register erhalten. Die nachstehende LR-Demo führt es nur im Arbeitsspeicher weiter. Der kompakte Schüler LP allein enthält keine Liste einzelner Beiträge. Die gelernte Fragenauswahl ist in beiden Formaten separat zu führen. Nur vertrauenswürdige eigene Zustände laden. Die Stände können Lehrinhalte offenlegen. Ein älterer Stand lässt sich weiterhin laden. Das Paket aktiviert keine Änderung am Weltbildkern oder an der Population und enthält keine Originaldatensätze.

---

"""

RUN_DEMO = f"""
subprocess.run([sys.executable, '-I', '-B', '-W', 'error', root/{DEMO!r}],
               cwd=root, check=True, timeout=60)
"""


def contents():
    files = LR['contents']()
    del files['manifest.json']
    for path in EXTRA:
        files[path] = (KC['ROOT']/path).read_bytes().replace(b'\r\n', b'\n')
    files['README.md'] = INTRO.encode() + files['README.md']
    prefix = KC['CHECK'].split('suite = unittest.')[0]
    modules = LD['declarations'](files)
    files['selftest.py'] = (prefix + f'expected = {modules!r}\n' + LD['RUN']
                            + LR['LI']['RUN_DEMO'] + LR['RUN_DEMO'] + RUN_DEMO).encode()
    manifest = {k:sha256(data).hexdigest() for k,data in files.items()}
    files['manifest.json'] = json.dumps(manifest, sort_keys=True, indent=2).encode()+b'\n'
    return files


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('usage: package_lu.py OUTPUT.zip')
    KC['package'](Path(sys.argv[1]), build=contents, checks=(
        'selftest.py', 'demo.py', KU['KH']['WHERE']+'/demo_kh.py',
        HERE+'/demo_ko.py', HERE+'/demo_ku.py'))
