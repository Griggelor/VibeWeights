# PT11EV bis EZ · Nachbau und Messgrenzen

[Ausgang 120ec81e](https://github.com/Griggelor/VibeWeights/commit/120ec81e15c7cdba40371b3c4e9f09f7f4a1093a) · [Code baab2b86](https://github.com/Griggelor/VibeWeights/commit/baab2b861412b55baa2513a799ebff19887e81c3) · [Tests und Studio](https://github.com/Griggelor/VibeWeights/actions/runs/52178457431) · [Archiv c35591ec](https://github.com/Griggelor/VibeWeights/commit/c35591ec2dd0e3141fc14cb40064802dee8b1a8a) · [Index](evidence/pt11/selection11ev/index.json)

Vom aktuellen Stand von `research/pt11bo-inquiry` ausführen. Der Code-Commit allein enthält die anschließend archivierten Berichte noch nicht. Der Archivprüfer und die absichtlichen Störungen brauchen nur die Python-Standardbibliothek. Für den Nachbau wurden Linux x86-64, Python 3.12.16, NumPy 2.3.5 und SQLite 3.55.0 verwendet. Alle Befehle beginnen im Stamm des Repositorys. Der Nachbau startet die Programme in mehreren Prozessen nacheinander. Er braucht weder Netzwerkzugang noch fremde Modellgewichte und verwendet ein eigenes temporäres Verzeichnis.

```sh
python -B -W error docs/evidence/pt11/selection11ev/verify.py
python -B -W error docs/evidence/pt11/selection11ev/fault_checks.py
python -B -W error docs/evidence/pt11/selection11ev/reproduce.py
```

Der [Prüfer](evidence/pt11/selection11ev/verify.py) kontrolliert zehn Berichte über Dateigröße, SHA-256 und inhaltliche Invarianten. Der [Fehlertest](evidence/pt11/selection11ev/fault_checks.py) verändert jeweils eine Kopie und aktualisiert die Prüfsumme. Alle zehn Störungen wurden auch bei abgeschalteten Python-Assertions erkannt. Diese Prüfungen setzen die Vertrauenswürdigkeit des Codes und des ursprünglichen Index voraus.

Der [Nachbau](evidence/pt11/selection11ev/reproduce.py) erzeugt den numerischen Leser neu und vergleicht seine 15 Eingabedateien vor und nach den Experimenten. Er verwendet den [Prozessstart aus EK](evidence/pt11/inquiry11ek/reproduce.py), ein Zeitlimit von 180 Sekunden je Teilprozess, einen BLAS-Thread und zwei Hash-Starts. Bei einer Abweichung bricht er ab. Neun lokale Berichte müssen bytegenau passen. Beim zehnten werden die 288 lokalen Verläufe feldweise verglichen. Der abschließende Lauf auf baab2b86 mit dem Archiv c35591ec dauerte 373,366 Sekunden. Alle neun lokalen Berichte, 288 Kontrollen und 15 unveränderten Eingabedateien wurden bestätigt. Der erste EZ-Bericht vor den drei nachträglichen Zeitkontrollen lässt sich aus dem vollständigen Ergebnis rekonstruieren.

| Gegenstand | Erzeuger | Archiv und zusätzliche Kontrolle |
|---|---|---|
| EV | [value11ev.py](../scripts/value11ev.py) | [704 Verläufe](evidence/pt11/selection11ev/value11ev.json) mit eigenem Wiederaufbau der Kaufentscheidungen |
| EV-Gegenrechnung | [counter11ev.py](../scripts/counter11ev.py) | [14.080 Entscheidungen](evidence/pt11/selection11ev/counter11ev.json), ohne Projektimporte |
| EV2 | [restore11ev2.py](../scripts/restore11ev2.py) | [240 Verläufe](evidence/pt11/selection11ev/restore11ev2.json), 16 neue Starts |
| EV3 | Gleiches Skript mit `--adaptive` | [256 Verläufe](evidence/pt11/selection11ev/restore11ev3.json) einschließlich gleichzeitigen Qualitätsverlusts |
| EW | [binding11ew.py](../scripts/binding11ew.py) | [248 Entscheidungen je Arm](evidence/pt11/selection11ev/binding11ew.json) einschließlich vertauschter Handlungen |
| EW2 | [contrast11ew2.py](../scripts/contrast11ew2.py) | [272 Herausforderungen je Arm](evidence/pt11/selection11ev/contrast11ew2.json), 248 frühere Aufgaben und 600 Diagnosen |
| EX | [registry11ex.py](../scripts/registry11ex.py) | [Verbund](evidence/pt11/selection11ev/registry11ex.json) mit Abbruch, Widerruf, Aufteilung und Quellenwechsel |
| EX2 | [cached11ex2.py](../scripts/cached11ex2.py) | [Drei Historienlängen](evidence/pt11/selection11ev/cached11ex2.json), bestätigte Treffer und erneute Prüfung |
| EY | [sparse11ey.py](../scripts/sparse11ey.py) | [448 Verläufe](evidence/pt11/selection11ev/sparse11ey.json) mit zwei getrennten R2-Aufträgen |
| EZ | [revisit11ez.py](../scripts/revisit11ez.py) | [1.024 Zweige](evidence/pt11/selection11ev/revisit11ez.json) aus 64 unveränderten EV3-Vorgeschichten |

### Getrennte native Auslese

Für eine Wiederholung mit Gewichten den [EY-Workflow](../.github/workflows/pt11ey-ask.yml) auf demselben Branch über `workflow_dispatch` ausführen. Er lädt die beiden festgelegten Dateien, prüft sie vollständig und entfernt sie vor dem Unterricht. Den SHA-256-Wert der Ausgabe `EYFILE` mit dem Index abgleichen. [Erste Reihenfolge](https://github.com/Griggelor/VibeWeights/actions/runs/52176083422) und [umgekehrte Reihenfolge](https://github.com/Griggelor/VibeWeights/actions/runs/52176576115) ergaben denselben Bericht. Rund 2,59 GB Download pro Auftrag. Keine Gewichte im Archiv. Die für die Auswahl gelesenen Bytes, der vollständige Prüfumfang und die Laufzeiten sind getrennte Größen.

### Regression und Grenzen

```sh
export PYTHONPATH=src:scripts PYTHONUTF8=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
python -W error -m unittest discover -s tests -p 'test_*11e[v-z]*.py'
python -m unittest discover -s tests -p 'test_*11*.py'
```

Für den Vollbestand die [CI-Umgebung](../.github/workflows/pt11bc-check.yml) einschließlich Pillow 13.0.0, imageio-ffmpeg 0.6.0 und des bereitgestellten FFmpeg verwenden. Die 91 neuen Tests bestanden separat in 9,293 Sekunden. Aus einer sauberen Kopie des lokalen Teilbestands mit 183 PT11-Testdateien liefen 957 Tests in 47,813 Sekunden. Der [Vollbestand auf GitHub](https://github.com/Griggelor/VibeWeights/actions/runs/52178457431/job/161349973188) umfasste 2.129 Tests in 127,183 Sekunden. Keine gemeldeten Auslassungen. Diese Zahlen sind überlappend. Fehlende ältere Eingabedateien in der ersten lokalen Kopie verursachten zunächst Fehler. Die Originaldateien wurden anhand der GitHub-Objektkennungen nachgeladen und die betroffenen Suiten erneut ausgeführt.

Der [Studio-Auftrag](https://github.com/Griggelor/VibeWeights/actions/runs/52178457431/job/161349972848) bestand einschließlich sieben und drei Tests der beiden Suiten, Übertragung eines Kopfes, Abstammung, Profilen, Browserprüfungen und Start. Der ältere Populationsversuch protokolliert weiterhin ein negatives Forschungsergebnis. Diese Zeile ist identisch mit der [vorherigen CI](https://github.com/Griggelor/VibeWeights/actions/runs/52170976210). Die verwendeten Actions melden die Umstellung von Node.js 20 auf 24. Keine Aktivierung der neuen Versuche in Studio.

Der [vorige Nachbau](COURSE11EP.md) bestätigte zusätzlich acht ältere lokale Berichte, 288 lokale Kontrollen und 15 unveränderte Eingabedateien. Keine Fremdgewichte im lokalen Lauf, keine neue Messung auf Strix Halo oder unter Windows. Zeiten auf gemeinsam genutzten CPUs dienen nur als Orientierung. Der getrennte EX2-Lauf im Index hat eigene Messwerte und dieselbe deterministische Ergebnisdatei wie die [dokumentierten Vergleichsläufe](PT11EX2_RESULTS.md).
