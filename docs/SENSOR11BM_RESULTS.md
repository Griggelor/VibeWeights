# PT11BM · Zwei Ziffernleser aus Spendergewichten

Beide Kandidaten erfüllen die [vorab festgelegten Kriterien](SENSOR11BM_PLAN.md). Die vier Parameterfelder je Leser belegen als VWS1-Dateien zusammen **31.142 Byte** gegenüber 473.376 Byte der aktiven FP64-Gewichte. Das sind 6,58 % der ursprünglichen Parameterbytes. Die Zahl der Verbindungen bleibt gleich. Der Versuch zeigt einen kompakten, getrennt nutzbaren Gewichtstransfer innerhalb derselben Netzarchitektur. Er belegt weder eine kleinere Rechenstruktur noch das Verständnis fremder Architekturen oder Sprachfähigkeit.

## Ablauf

Aus dem geprüften AY-Zustand 16521-free-8192 wird bei Handschrift der ältere Leser gewählt, wie durch Hand.read auf beiden Teilmengen bestätigt. Sprache verwendet ear ohne persönliche Beispiele. Beide Netze bestehen aus zwei affinen Abbildungen mit tanh dazwischen. Die Aktivierung und Ein-/Ausgabeformate sind vorgegeben. Der Compiler erhält ausschließlich die vier Gewichtsfelder. Je Zielneuron startet die Skala beim größten Absolutgewicht geteilt durch sieben. Acht Wechsel zwischen Runden und Skalenanpassung per kleinsten Quadraten minimieren lokal den Rekonstruktionsfehler. Bias und Skala bleiben FP32. Eine Prüfsumme schützt vor unbeabsichtigter Beschädigung, die Herkunft muss separat gesichert werden.

Auf den Entwicklungsmengen erkannte der Spender 1.940/2.000 Bilder und 248/250 Sprachaufnahmen. Der festgelegte 4-Bit-Leser erreichte 1.933 und 248, bei 1.979 und 250 gleichen Entscheidungen. Bei fester Maximalskala waren es 1.928 und 248 Treffer. Der Test auf unbekannter Stimme und den restlichen Bildern folgte separat. Die AY-Materialien wurden bereits in früheren Projektrunden ausgewertet.

## Validierung

Treffer beziehen sich auf die unabhängigen Datensatzetiketten, Gleichheit auf die Entscheidung des Spenders. Jede Spalte nennt Handschrift (8.000 Fälle) und Stimme (500 Fälle) in dieser Reihenfolge.

| Variante | Treffer | Gleichheit | Byte |
|---|---:|---:|---:|
| Original FP64 | 7833 / 433 | 8000 / 500 | 159056 / 314320 |
| 4 Bit feste Skala | 7782 / 431 | 7886 / 494 | 10779 / 20363 |
| **4 Bit optimiert** | **7798 / 432** | **7920 / 495** | **10779 / 20363** |
| 2 Bit optimiert | 6693 / 428 | 6719 / 474 | 5835 / 10563 |
| 8 Bit optimiert | 7834 / 433 | 7993 / 500 | 20667 / 39963 |
| 8 Bit halbe Breite | 6406 / 424 | 6428 / 482 | 10395 / 20043 |
| 4 Bit Klassen verschoben | 16 / 0 | 10 / 0 | 10779 / 20363 |

Der 4-Bit-Leser verlor 55 bisher richtige Bilder und gewann 20 hinzu. Bei der Stimme gingen drei richtige Antworten verloren und zwei kamen hinzu. Über der Schwelle von einschließlich 90 % Softmax lagen 46 Fehler unter 7.491 bzw. 24 unter 415 Entscheidungen. Beim Spender waren es 42 unter 7.541 bzw. 26 unter 416. Hohe Ausgabewerte garantieren keine korrekte Antwort.

Die optimierte Skala senkte den mittleren quadratischen Parameterfehler von 0,003493 auf 0,002957 und von 0,0001692 auf 0,0001373. Das ergab 16 und einen zusätzlichen Treffer gegenüber gleich großem einfachem Runden. Insbesondere ein Treffer auf einer einzigen fremden Stimme ist schwache Evidenz. Für hohe Übereinstimmung ist der größere 8-Bit-Leser interessanter. Die halbierte Breite spart ungefähr die Hälfte der Multiplikationen, verliert aber stark bei Bildern. Keine automatische Ablösung des Spenders.

## Kosten, Grenzen und Wiederholung

AMD EPYC 9V74, Python 3.12.16, NumPy 2.3.5, OpenBLAS mit einem Thread. Millisekunden je vollständigem Validierungsbatch bzw. Vorgang, Median [Minimum–Maximum] von neun Wiederholungen nach einem Warmlauf.

| Vorgang | Bilder | Sprache |
|---|---:|---:|
| Original | 15,77 [14,23–19,13] | 1,28 [1,13–1,62] |
| 4 Bit entpackt | 8,34 [7,45–12,32] | 0,65 [0,56–0,94] |
| Kompilieren | 0,98 [0,68–1,42] | 1,58 [1,13–6,46] |
| Entpacken | 0,072 [0,066–0,183] | 0,115 [0,087–1,426] |

Ausgeführt wird FP32 mit 79.528 und 157.160 Byte dichten Parametern, 19.776 und 39.200 Multiplikationen mit Akkumulation je Fall. Dateigröße und Prozessspeicher unterscheiden sich. Der Spitzenbedarf des Prozesses wurde nicht erfasst. Der Zeitvergleich umfasst auch die geringere Rechengenauigkeit. Ein isolierter Python-Neustart je Sensor brauchte einschließlich Eingabeübergabe und Auswertung 222 bzw. 141 ms. Nur Modul und Kandidat lagen im temporären Verzeichnis. Eingaben kamen ohne Etiketten über stdin. Alle 8.500 Entscheidungen blieben gleich. Das ist eine Trennung des Laufpfads, keine Betriebssystem-Sandbox. Die Zustandssiegel blieben unverändert.

Mit lokalen AY-Daten und neuen, noch nicht vorhandenen Ausgabeverzeichnissen ab Projektwurzel ausführen.

```sh
export PYTHONPATH=src:scripts OPENBLAS_NUM_THREADS=1
python -m unittest discover -s tests -p test_sensor11bm.py -v
python scripts/sensor11bm.py --data data --stage dev --out /tmp/pt11bm-dev
python scripts/sensor11bm.py --data data --stage validation --out /tmp/pt11bm-validation
```

Fünf datensatzfreie Einzeltests bestanden in 0,099 s, keine Auslassungen. Beide Versuche erzeugten je digits.vws, speech.vws und metrics.json und erfüllten die Kriterien. Zum Lesen dient vibeweights.sensor11bm.unpack(blob).scores(x). Erwartet werden Zeilen mit 196 Grauwerten eines 14×14-Bildes geteilt durch 255 oder den 480 Werten aus ear11ay.features. Die zehn Spalten entsprechen den Ziffern 0 bis 9. Die nächste Gegenprobe braucht unabhängige Stimmen und mehrere Spenderlinien.
