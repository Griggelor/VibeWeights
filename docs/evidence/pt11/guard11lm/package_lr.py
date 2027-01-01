"""Reproducible LI kit extended with LM feedback, LO revisions and LP restart."""
from hashlib import sha256
import json
from pathlib import Path
import runpy
import sys

LI = runpy.run_path(str(Path(__file__).resolve().parents[1]/'peer11kx'/'package_li.py'))
KC, LD, KU, HERE = LI['KC'], LI['LD'], LI['KU'], LI['HERE']
DEMO = 'docs/evidence/pt11/guard11lm/demo_lr.py'
STUDIES = ('retention11lm', 'upgrades11lo', 'compact11lp')
EXTRA = (DEMO, 'scripts/compact11lp.py',
         *(f'{folder}{module}.py' for module in STUDIES
           for folder in ('src/vibeweights/', 'tests/test_')))

INTRO = """# VibeWeights · PT11LR · Zwei Upgrades einzeln zurücknehmen

Das ZIP vollständig in einen neuen Ordner entpacken. Python 3.12, NumPy 2.3.5 und ein lokales Dateisystem mit Hardlinks verwenden. Falls NumPy fehlt, einmal in einer eigenen Python-Umgebung `python -m pip install -r requirements.txt` ausführen. Die folgenden Prüfungen laufen dann offline.

## Schnellprobe

Im entpackten Ordner ausführen.

```text
python -I -B -W error docs/evidence/pt11/guard11lm/demo_lr.py
```

Zwei künstliche Quellen liefern je eine Gewichtsrichtung. Ein neuer Prozess stellt den kompakten Lernstand (LP) wieder her. Die getrennte Auswahl (LM) lernt aus einer aufgelösten Lektion. Bei einer anderen Signalstärke prüft die Demo dieselben Gewichte mit und ohne diese Rückmeldung. In diesem konstruierten Fall steigt die Trefferzahl von einem auf drei.

Danach lernt der Schüler zehn Lektionen ohne die Geber weiter. Das Register (LO) verfolgt parallel den lokalen Unterricht und die Beiträge. Mit beiden Upgrades löst der Schüler drei von drei Aufgaben. Nach Entzug von A bleiben zwei richtige Antworten, nach Entzug von B eine. Die Demo prüft beide Ergebnisse gegen vollständige Neulehre und muss mit OK enden. Diese Funktionsprobe belegt keinen allgemeinen Nutzen.

## Vollständiger Selbsttest

Unter Windows `Test.cmd` starten. Ohne Eingabepause oder unter Linux `python -I -B -W error selftest.py` ausführen. Der Selbsttest prüft die Dateiinhalte, die Testfälle und die Demos LI und LR. Die tatsächlich ausgeführte Testzahl wird angezeigt. Bei einer Abweichung, einem ausgelassenen Test oder einem Fehler bricht das Programm ab. Maßgeblich ist das abschließende OK der LR-Demo.

## Was für den Einzelwiderruf erhalten bleiben muss

Der LP-Lernstand enthält die lokale und die kombinierte Spur. Für den gezielten Widerruf bleibt das Register der Einzelbeiträge getrennt im Arbeitsspeicher. Ein LP-Paket allein erlaubt den vollständigen Rückbau auf den lokalen Stand. Das Register und die gelernte Auswahl sind darin nicht enthalten. Frühere Kopien bleiben wirksam. Aus Spurdifferenzen lassen sich Beiträge ableiten.

Nur vertrauenswürdige lokale Daten mit übereinstimmenden Merkmalen und Klassen verwenden. Die Prüfsummen erkennen Änderungen, sie beglaubigen keine Herkunft. Das Paket enthält keine fremden Originaltexte oder Bilder und ändert die aktive Population nicht. Weiter unten folgen ältere Anleitungen. Deren Testzahlen gelten jeweils für die frühere Fassung.

---

"""

RUN_DEMO = f"""
subprocess.run([sys.executable, '-I', '-B', '-W', 'error', root/{DEMO!r}],
               cwd=root, check=True, timeout=60)
"""


def contents():
    files = LI['contents']()
    del files['manifest.json']
    for path in EXTRA:
        files[path] = (KC['ROOT']/path).read_bytes().replace(b'\r\n', b'\n')
    files['README.md'] = INTRO.encode() + files['README.md']
    prefix = KC['CHECK'].split('suite = unittest.')[0]
    modules = LD['declarations'](files)
    files['selftest.py'] = (prefix + f'expected = {modules!r}\n' + LD['RUN']
                            + LI['RUN_DEMO'] + RUN_DEMO).encode()
    manifest = {k:sha256(data).hexdigest() for k,data in files.items()}
    files['manifest.json'] = json.dumps(manifest, sort_keys=True, indent=2).encode()+b'\n'
    return files


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('usage: package_lr.py OUTPUT.zip')
    KC['package'](Path(sys.argv[1]), build=contents, checks=(
        'selftest.py', 'demo.py', KU['KH']['WHERE']+'/demo_kh.py',
        HERE+'/demo_ko.py', HERE+'/demo_ku.py'))
