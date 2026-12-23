# PT11AU · Lernstand prüfen und weiterführen

23. Dezember 2026 · [Ergebnisse](PT11AU_RESULTS.md) · [Code](../scripts/campus11au.py) · [Lernverfahren](../src/vibeweights/campus11au.py) · [Prüfung](../scripts/verify11au.py)

## Gesicherter Stand

Der separate private Bestand `VibeWeights-PT11AU-Lernstand.zip` hat 157.781.811 Bytes und den SHA-256-Wert `e8a851f33f41664a507dd85da032a32721bf94eb31c6aed52e7101cf71a44532`. Er enthält Gewichte, Optimierer, Gedächtnis, Zufallszustände, Reihenfolge, Wiederholungen, Wörterbuch und numerische Daten. Der [geprüfte Projektstand](https://github.com/Griggelor/VibeWeights/commit/221fc0ba64338090dd909f02cce06eb0d725ddf9) enthält die Programme und Referenzwerte. Die Originalvideos und vollständigen Untertitel sind im Archiv nicht enthalten.

| Ordner | Linie | Freie Wahl | Feste Reihenfolge | Weitere Leser unter more |
|---|---:|---|---|---|
| pupil-0 | 16521 | free-16384 | cycle-16384 | further16521 |
| pupil-1 | 16522 | free-16384 | cycle-16384 | further16522 |
| pupil-2 | 17521 | free-16384 | cycle-16384 | further17521 |
| pupil-3 | 17522 | free-16384 | cycle-16384 | further17522 |

Im vollständigen Projektverzeichnis auf x86-64 mit Python 3.12 und NumPy 2.3.5 ausführen. In Bash den Pfad so setzen, dass `material.npz` direkt im gewählten Ordner liegt. Die Einstellungen entsprechen dem [Prüflauf](../.github/workflows/pt11au-check.yml). Andere numerische Bibliotheken oder CPU-Pfade können bei exakten Wiederholungen abweichen.

```bash
export PYTHONPATH=src:scripts PYTHONUTF8=1
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
ROOT="/pfad/zum/entpackten/Lernordner"
python scripts/verify11au.py "$ROOT" "$ROOT/more"
```

Die Prüfung vergleicht Eingaben, Wörterbücher, Zustände, bisherige Entscheidungen und nachgerechnete Prüfungen. Sie führt auf Kopien weitere 16 Schritte aus. Der ursprüngliche Lauf vergleicht zusätzlich die nächsten 16 Entscheidungen und Gewichte vor und nach dem Laden. Die Erweiterung prüft die Ergebnisse auf beiden Vorlesungsgruppen sowie den nachträglichen Einzelvergleich.

## Hauptlauf fortsetzen

Für eine Kopie der ersten Linie in einem neuen, noch nicht vorhandenen Ausgabeordner genügt folgender Aufruf. Die 64 zusätzlichen Blöcke wurden mit dem entpackten Archiv erprobt. Das Ergebnis bei Block 16.448 gehört nicht zur Hauptmessung.

```bash
python scripts/campus11au.py 16521 --mode free --data "$ROOT/material.npz" \
  --resume "$ROOT/pupil-0/free-16384.json" --folder weiter-16521 --steps 64
```

Für die anderen Schüler Ordner und Liniennummer gemeinsam wechseln. Für den festen Vergleich überall `cycle` einsetzen. Der Hauptlauf nimmt die ursprünglichen fünf Medienköpfe wieder auf. Die späteren Leser bleiben getrennt. Ihre [Gewichte und Verlaufsdaten](../scripts/later11au.py) lassen sich wie in der Prüfung laden. Beispiel für den ersten Algebra-Leser in Python aus dem Projektverzeichnis mit exportiertem ROOT.

```python
import json
import os
from pathlib import Path
from later11au import EVIDENCE, Readers, read
root = Path(os.environ["ROOT"])
ref = json.loads((EVIDENCE / "further16521.json").read_text())
meta, arrays = read(root / "more/further16521.npz", ref["token"])
reader = Readers.load("words0", arrays)
print(reader.n, reader.weights())
```

Dazu vorher in Bash `export ROOT` ausführen. Für zusätzlichen Unterricht bleiben die Wortnummern aus `vocab.json` fest. Die Methode `observe` erwartet einen mit `Bank.encode` kodierten Eingabeblock und die aufgelösten Lücken. Die 33 zusätzlichen Vorlesungen sind bereits vollständig verbraucht.

## Von Anfang an nachrechnen

Die großen Zwischenstände des ersten Laufs wurden zur Platzersparnis weggelassen. Für eine erneute Berechnung der späteren Gewichtung müssen sie erzeugt werden. Der folgende Ablauf verwendet das gespeicherte Material und erzeugt neue Ordner. Er setzt die ursprünglichen Gewichte auf der Festplatte keinem Schreibzugriff aus.

```bash
set -e
R="$(mktemp -d)"
cp "$ROOT"/{material.npz,later.npz,vocab.json} "$R/"
i=0
for seed in 16521 16522 17521 17522; do
  python scripts/campus11au.py "$seed" --data "$R/material.npz" --folder "$R/pupil-$i"
  i=$((i+1))
done
python scripts/later11au.py "$R" "$R/more"
python scripts/verify11au.py "$R" "$R/more"
```

Die [Materialgewinnung](https://github.com/Griggelor/VibeWeights/actions/runs/51366181968), [vier Hauptläufe](https://github.com/Griggelor/VibeWeights/actions/runs/51367832730), [Erweiterung](https://github.com/Griggelor/VibeWeights/actions/runs/51368316045) und [unabhängige Wiederholung der Leser](https://github.com/Griggelor/VibeWeights/actions/runs/51369219879) verwendeten zeitlich begrenzt verfügbare Actions-Artefakte. Die obigen lokalen Schritte funktionieren unabhängig von deren Aufbewahrungsfrist. Je Linie stehen die Prüfungen unter `line<seed>.json` und `further<seed>.json` in den [Messdaten](evidence/pt11/campus11au/). Der Vergleich zum einzeln weitertrainierten früheren Stand steht in `individual.json`, jeweils im letzten Eintrag der sechs Varianten.

## Unterrichtsquellen und Aufbereitung

- MIT OpenCourseWare, Gilbert Strang, [18.06 Linear Algebra, Spring 2010](https://ocw.mit.edu/courses/18-06-linear-algebra-spring-2010/resources/lecture-videos/), 34 Vorlesungen.
- MIT OpenCourseWare, Ana Bell, Eric Grimson und John Guttag, [6.0001 Introduction to Computer Science and Programming in Python, Fall 2016](https://ocw.mit.edu/courses/6-0001-introduction-to-computer-science-and-programming-in-python-fall-2016/resources/lecture-videos/), 12 Vorlesungen.
- MIT OpenCourseWare, Jonathan Gruber, [14.01SC Principles of Microeconomics, Fall 2011](https://ocw.mit.edu/courses/14-01sc-principles-of-microeconomics-fall-2011/resources/lecture-videos/), 26 Vorlesungen.
- Schuldt, Laptev und Caputo, 2004, [KTH Human Actions](https://www.csc.kth.se/cvap/actions/). 191 Aufnahmen von acht Personen im Unterricht und 216 von neun anderen Personen in der Prüfung. Die Personen waren bereits Gegenstand früherer Projektversuche.

Die bearbeiteten MIT-OCW-Materialien unterliegen [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Die Bewegungsmerkmale dienen nichtkommerzieller Forschung. Einzelne Quellen, Aufteilungen und Prüfsummen stehen im [ersten Verzeichnis](evidence/pt11/campus11au/sources.json) und der [Erweiterung](evidence/pt11/campus11au/later.json).

**Text.** 190.634 und 303.507 Wörter einschließlich der Prüftexte. Zuerst 22 Unterrichts- und sechs Prüfvorlesungen, später 33 und elf. Pro Fach 768 häufige Kontextwörter und 64 häufige Zielwörter ab sechs Buchstaben aus dem ersten Unterricht. Je sechs Wörter davor und danach, ohne Wiederholungen des Zielworts. Aus den Wortnummern entstehen Eingaben ohne Satzstruktur. Die späteren Vorlesungen erweitern das Wörterbuch nicht.

**Bild.** Bei sechs Unterrichts- und drei Prüfvorlesungen entstanden insgesamt 23.690 Einzelbilder im Sekundentakt. Aus acht aufeinanderfolgenden Differenzen in 16 Regionen wird eine deutliche Veränderung in den nächsten drei Sekunden vorhergesagt. Die Grenze ist das 75. Perzentil der Änderungsstärke im Unterricht. Bei KTH dienen 32 aufeinanderfolgende Differenzen mit Schrittweite vier und räumlichen sowie zeitlichen Merkmalen zur Zuordnung der Handlung. Jeder der fünf Medienbereiche besitzt ein eigenes kleines Netz mit 64 verdeckten Einheiten. Die [Aufbereitung](../scripts/material11au.py) trennt Prüfgruppen vor der Anpassung.

**Rechenwege.** [40 Lehrerfunktionen](../scripts/subjects11au.py) mit geordneten Zahlen, zwei Hinweisen und einer neuen Prüfformulierung je Funktion. Die Schüler lernen eine gewichtete Kombination vorgegebener Terme. Die Prüfung umfasst 256 neue Eingaben je Funktion und Linie sowie [fünf Kombinationen](../scripts/transfer11au.py) mit je 512 Fällen. [Frühere Regeln](../scripts/return11au.py) und [Wiederholung](../scripts/sleep11au.py) werden getrennt ausgewertet.
