# PT11AV · Quellen, Aufbau und Wiederaufnahme

23. Dezember 2026 · [Ergebnisse](PT11AV_RESULTS.md) · [Plan vor dem Lauf](PT11AV_COURSE.md) · [Fortsetzung](PT11AV_MORE.md) · [Geprüfter Code](https://github.com/Griggelor/VibeWeights/commit/0a84ab585cc8d4d278ddd18422ec5b502c39c659) · [Messdaten](evidence/pt11/ground11av/)

## Gesicherter Stand

Das private Archiv `VibeWeights-PT11AV-Lernstand.zip` umfasst 162.632.118 Bytes. Der SHA-256-Wert ist `c069506353e6ebb0f9fa9706f96721827fb30d8fda03f76deb7ced1f83b54323`. Es enthält die 16 Endstände, benötigte Eltern aus PT11AU, Wörterbuch, aufbereitete Eingaben, Dateiprüfsummen und Quellenhinweise. Die Software liegt im Projekt. Die Originalvorlesungen und vollständigen Untertitel bleiben außerhalb des Archivs.

| Gruppe | Verzeichnis | Endung des Namens nach der Liniennummer |
|---|---|---|
| Hauptlauf, freie Wahl | run | free-32768 |
| Hauptlauf, feste Folge | run | cycle-32768 |
| Freie Fortsetzung mit Fehlerprüfung | extra | credit-40960 |
| Freie Fortsetzung ohne zusätzliche Fehlerprüfung | extra | regular-40960 |

Jeder Stand besitzt ein Paar aus JSON und NPZ. Zur Liniennummer 16521, 16522, 17521 oder 17522 gehört in dieser Reihenfolge der Index 0, 1, 2 oder 3. Beide Fortsetzungen starten am freien Endstand. Die vorläufigen Übungsstände des separaten Versuchs mit vier unbekannten Funktionen werden verworfen.

## Prüfen und weiterlernen

Im vollständigen Projekt mit Python 3.12 und NumPy 2.3.5 auf x86-64 verwenden. Der entpackte Ordner enthält unmittelbar die Unterverzeichnisse run und extra. Für einen genauen Vergleich in Bash die gleichen Einstellungen wie im [Prüflauf](../.github/workflows/pt11av-check.yml) verwenden. Andere numerische Bibliotheken oder CPU-Pfade können die bitgenaue Wiederholung beeinflussen.

```bash
export PYTHONPATH=src:scripts PYTHONUTF8=1
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
ROOT="/pfad/zum/entpackten/Lernordner"
python tests/audit11av.py
python scripts/verify11av.py "$ROOT"
```

Die [Prüfung](../scripts/verify11av.py) lädt für alle Linien die Referenzen und Gewichte, stellt die Eingangsmerkmale wieder her, berechnet die Prüfantworten und vergleicht den Zustand nach 32 weiteren Schritten auf einer Kopie. Nur die verstrichene Zeit und die Dateigröße bleiben beim Vergleich der Berichte außen vor.

Die folgende Fortsetzung bis Block 41.024 wurde an der entpackten Kopie geprüft. Ein noch freier Ausgabeordner verhindert Verwechslungen mit späteren Ständen. Vorhandene Gewichtsdateien werden nicht überschrieben.

```bash
python scripts/continue11av.py "$ROOT" 0 credit weiter-16521 \
  --resume "$ROOT/extra/16521-credit-40960.json" --steps 64
```

Für die andere Strategie an beiden Stellen regular einsetzen. Für die Wiederaufnahme einer Hauptlinie stattdessen den Befehl für den ursprünglichen Unterricht verwenden.

```bash
python scripts/ground11av.py "$ROOT" 0 free weiter-hauptlauf \
  --resume "$ROOT/run/16521-free-32768.json" --steps 64
```

Eine komplette Neuberechnung der freien ersten Linie und der Fortsetzung mit Fehlerprüfung funktioniert mit den gespeicherten Eingaben. Dazu einen leeren Arbeitsordner nutzen, damit die Originale unangetastet bleiben.

```bash
set -e
R="$(mktemp -d)"
cp "$ROOT"/{material.npz,vocab.json,digits.npz,clips.npz,aligned.json} "$R/"
cp -r "$ROOT"/{pupil-0,more} "$R/"
python scripts/verify11av.py "$R" --replay-one
```

Die [unabhängige Berechnung](https://github.com/Griggelor/VibeWeights/actions/runs/51384010017) stellte zusätzlich die Leser aus den früheren PT11AU-Zwischenständen her. Die Actions-Artefakte für diesen Abruf haben eine begrenzte Lebensdauer. Die lokalen Schritte benötigen keinen erneuten Download.

## Verfahren und Grenzen

- [Unterricht](../scripts/boards11av.py) und [Fortsetzung](../scripts/continue11av.py) halten die mathematischen Zielfunktionen auf der Lehrerseite. Jede Beschreibung bezieht sich auf vier geordnete Eingabefelder. Die passende Funktion darf einzelne Felder ignorieren. Eine gleichverteilte Zahlenquelle vermeidet eine feste Zuordnung zwischen Zahlenbereich und Aufgabe.
- [Handschrift und Sprache](../src/vibeweights/ground11av.py) nutzen einen kleinen neuronalen Ziffernleser mit 96 verdeckten Einheiten und Adam sowie Wortmerkmale und Folgen von drei Buchstaben für die deutschen Hinweise. Beim Lesen dient eine gespeicherte Kopie als Vergleich zum laufenden Leser. Die Auswahl berücksichtigt ihre Fehler vor der Auflösung späterer Leseübungen. Für die Rechnungen sind nur die Ziffern 1 bis 9 zugelassen. Die Position und Zuschnitte der vier Bilder sind vorgegeben.
- [Rechnung](../scripts/ground11av.py) greift zunächst auf die 40 Gewichtsvektoren der jeweiligen Linie aus PT11AU zurück. Der Schüler sucht erst nach einem Weg, dessen Ergebnisse zu allen aufgelösten Beispielen passen. Andernfalls kann er einen weiteren Vektor durch Ausgleichsrechnung in den 47 vorgegebenen Merkmalen bilden. Die Korrektur der Eingabezahlen entfällt in den vier neuen Angeboten. Dort erfolgt eine iterative Gewichtung nach dem verbleibenden Fehler. Die Bestätigung an einem weiteren Block und die Gruppierung nach Angebot sind Hilfen des Versuchs. Die Zahl neuer Vektoren hat keine vorgegebene Obergrenze.
- [Vorlesung](../scripts/sources11av.py) verwendet 24 Wörter auf jeder Seite des Fundorts, sofern vorhanden. Die Zeit bezieht sich auf den Beginn des Untertitelabschnitts. Bildgitter aus neun Sekunden werden zusammen mit den Aktivierungen des früheren Kopfes für Bildänderungen verarbeitet. Der Sprachanteil hat zwei Ansichten, Worthäufigkeiten und eine Mischung früherer Leseraktivierungen. Die Gewichte der drei Ansichten hängen von ihren Fehlern vor Aufnahme eines neuen Ausschnitts ab. Wiederholungen derselben Szene zählen dabei nur einmal. Die Zuordnung vergleicht Ähnlichkeiten mit gespeicherten Unterrichtsausschnitten. Die verdeckte Textkontrolle entfernt die Zielwörter sowohl im Unterrichtsspeicher als auch im Prüfhinweis.
- Die Antwort zählt bei absoluter Toleranz 0,0001 und relativer Toleranz 0,000001. Bei mehrdeutiger maximaler Sprachähnlichkeit enthält sich die Auswahl. Fehlende Antworten gelten als Misserfolg. Im Hauptbericht sind alle Zähler über dieselben vier Linien zusammengefasst. Für die Gleichgewichtung pro Begriff zuerst die Trefferquote innerhalb jedes Begriffs und dann deren arithmetisches Mittel bilden.

## Material

[MNIST](https://www.tensorflow.org/datasets/catalog/mnist) von LeCun, Cortes und Burges, [Bezugsquelle](https://storage.googleapis.com/cvdf-datasets/mnist/). 60.000 Trainings- und 10.000 Testbilder. Aus 28 × 28 Pixeln wurden durch Mittelung von je vier Pixeln 14 × 14. Es gibt getrennte Bestände für Ziffernbilder und eine zusätzliche Trennung der Vierergruppen nach Zahlenwerten.

MIT OpenCourseWare, Gilbert Strang, [18.06 Linear Algebra, Spring 2010](https://ocw.mit.edu/courses/18-06-linear-algebra-spring-2010/resources/lecture-videos/). Bearbeitete Materialien unter [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). [Aufbereitung](https://github.com/Griggelor/VibeWeights/actions/runs/51381607603) mit Prüfsummenabgleich der Untertitel aus PT11AU. Neun Unterrichts- und sechs Prüfvorlesungen ergaben nutzbare Szenen. Vollständige Quellen der übernommenen Gewichte und der übrigen Merkmale aus MIT OCW und KTH stehen im [Vorgängerprotokoll](COURSE11AU.md). [Filme](evidence/pt11/ground11av/video.json) und [Zeitpunkte, Begriffe und Prüfsummen](evidence/pt11/ground11av/aligned.json) ermöglichen die Zuordnung jedes Ausschnitts.
