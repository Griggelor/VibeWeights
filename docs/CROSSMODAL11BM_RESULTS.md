# PT11BM · Was der Hörer aus Bildentscheidungen übernimmt

**Der Hörer lernte die neue Stimme besser, verlor aber zu viele vorher richtige Antworten.** Damit scheitert die [vorab festgelegte Gesamtprüfung](CROSSMODAL11BM_PLAN.md) in allen acht Durchläufen. Die Bildentscheidung gibt hier eine brauchbare Unterrichtsinformation. Die Studie zeigt keinen Erwerb ohne Aufsicht. Das Verfahren kennt die Zuordnung zwischen Bild und Ton durch eine künstliche Paarung anhand richtiger Etiketten.

## Versuchsaufbau

Eine Vorprobe mit 100 Lernpaaren und 50 weiteren Fällen innerhalb des späteren Lernteils ergab 45 → 49 Treffer, bei 89 geeigneten Paaren. Die Entwicklungsprobe änderte die vorab festgelegte Lernregel nicht. Die Hauptmessung verwendete pro Ziffer die numerischen Aufnahmeindizes 0–29 der Stimme s=2 für das Lernen und 30–49 für die Prüfung. Keine identischen Merkmalszeilen überschnitten sich. Die zusätzliche Erhaltungsprüfung umfasste 250 Aufnahmen bekannter Stimmen aus s=1. Die [Sensorstudie](SENSOR11BM_RESULTS.md) hatte für diese Datensätze bereits Gesamtergebnisse gemessen.

Der Generator nutzt alle 60.000 Bildetiketten zum Aufbau des Auswahlbestands, die 300 Tonetiketten zur Paarung und die Klassen für die balancierte Aufteilung. Er zieht je Lauf 300 Bilder ohne Zurücklegen. Die Trainingsbilder können dem Bildleser bereits bekannt sein. Das Kind sieht nur die gemischten Merkmalszeilen und Bildpixel. Die Information, dass beide dasselbe meinen, kommt von außen. Beim direkten Unterricht gelangen die 300 Tonetiketten ohne Umweg zum Hörer. Der Vergleich isoliert die Kosten des indirekten Wegs und belegt keine Einsparung an Etiketten.

Die acht Seeds variieren Bildauswahl und Reihenfolge bei denselben Tonfällen. Sie stehen für eine einzige neue Stimme. Die 80 Merkmale aus dem bestehenden Hörer bleiben gleich. Geändert werden 800 Ausgangsgewichte und zehn Biaswerte. Eigene Bildentscheidungen mit Softmax ab 0,95 liefern in den gepaarten Durchläufen 259–277 Lernziele. Die Sperre fordert mindestens die Hälfte geeignete Paare und bei diesen mindestens 60 % Übereinstimmung der beiden Sinne vor dem Update. Eine solche Sperre kann plausible Fehlzuordnungen übersehen und hilfreiche neue Informationen bei starkem Widerspruch verwerfen.

## Ergebnisse auf den zurückgehaltenen Aufnahmen

| Unterricht | Neue Stimme, richtig von 200 | Bekannte Stimmen, richtig von 250 |
|---|---:|---:|
| Unverändert und nach Rücknahme | 177 | 248 |
| Nur Ton mit eigenen sicheren Zielen | 176 | 249 |
| Passende Bilder | 194–196 | 246 |
| Zufällige Paarung ohne Sperre | 84–130 | 188–202 |
| Um eine Ziffer versetzt ohne Sperre | 2 | 64–71 |
| Beide Störungen mit Sperre | 177 | 248 |
| Direkte Etiketten | 195 | 246 |
| Explorativ halbierte Gewichtsdifferenz | 189 | 249 |

Passende Bilder ergaben in Reihenfolge der Seeds 195, 196, 195, 195, 195, 196, 194 und 195 Treffer. Jeweils 19–21 neue richtige Antworten standen zwei verlorenen gegenüber. Die Zahl der Fehler mit Softmax ab 0,9 sank von sieben auf ein bis zwei. Bei den bekannten Stimmen gingen vier früher richtige Antworten verloren, während zwei Antworten neu gelangen. Die vorab erlaubten höchstens zwei **verlorenen** Antworten sind damit überschritten. Der Nettoverlust von zwei verdeckt diesen Unterschied. Auch der direkte Unterricht verlor vier. Sämtliche 16 groben Paarungsstörungen lösten die Sperre aus und ergaben unveränderte Modellbytes.

**Explorative Folgeprobe.** Erst nach der Auswertung wurde die Differenz zwischen neuen und alten Ausgangsparametern halbiert. Bei allen Seeds gewann das Modell zwölf neue Antworten ohne Verlust auf der neuen Stimme. Drei hoch bewertete Fehlentscheidungen blieben. Auf bekannten Stimmen gewann es zwei und verlor eine richtige Antwort. Das ist eine Hypothese für fremde Prüfmaterialien. Die ursprüngliche Entscheidung bleibt bestehen.

## Nachbau und Grenzen

Nach [Pocket-Export](POCKET11BM.md) mit denselben lokalen AY-Daten ab Projektwurzel ausführen. Die Ergebnisdatei darf noch nicht existieren.

```sh
export PYTHONPATH=src:scripts OPENBLAS_NUM_THREADS=1
python -m unittest discover -s tests -p test_crossmodal11bm.py -v
python scripts/crossmodal11bm.py --data data --model tmp/bm/pocket/model.vwp --out tmp/bm/crossmodal.json
```

Die JSON-Ausgabe enthält alle Vergleiche je Seed, die explorative Hälfte unter `half`, L2-Abstände, Sperren, Fallzahlen und Laufzeiten. `passed=false` kennzeichnet das verfehlte Primärkriterium. Ein erfolgreicher Programmlauf kann ein negatives Studienergebnis liefern.

```python
from vibeweights.pocket11bm import Pocket
from vibeweights import crossmodal11bm as cm

pocket = Pocket.load("tmp/bm/pocket/model.vwp")
# audio und images haben je N Zeilen mit 480 bzw. 196 Merkmalen.
ear, info = cm.adapt(pocket, audio, images)
if not info["blocked"]:
    record = cm.encode(ear)
    restored = cm.decode(record)
    probabilities = restored.scores(new_audio)
```

Der einzelne Hörerkandidat umfasst 23.116 Byte inklusive Prüfsumme, gepackter 4-Bit-Eingangsschicht und neuem FP32-Ausgang. Der ältere Ausgang wird nicht mitgespeichert. Dieses eigene Format prüft Beschädigungen, keine Herkunft. Es wird nicht automatisch in Pocket geladen. Die Rücknahme nutzt eine getrennte Kopie des ursprünglichen Hörers. Das Exportformat verlangt die exakte Darstellbarkeit der festen AY-Eingangsschicht. Der Lauf verglich jeweils die gesamte Wahrscheinlichkeitsmatrix für 450 Prüfvektoren vor und nach einem neuen isolierten Python-Prozess. Der temporäre Ordner enthielt nur den jeweiligen Hörer, sensor11bm.py und crossmodal11bm.py. Prüfvektoren wurden ohne Etiketten über stdin übergeben. Weder Bildleser noch Lernbeispiele oder Pocket waren erforderlich.

Python 3.12.16, NumPy 2.3.5, AMD EPYC 9V74, ein OpenBLAS-Thread. Das gepaarte Update einschließlich beider Sensorentscheidungen benötigte im Median 5,78 ms (4,94–8,35 ms, acht Läufe), ohne Paarbildung und Neustart. Die L2-Differenz der Parameter lag zwischen 1,066 und 1,104. Die primäre Messung dauerte 9,63 s. Die Wiederholung mit Halbierung dauerte 10,55 s und enthielt 66 Neustarts, alle mit identischen Ausgaben. Alle nichtzeitlichen Primärwerte blieben gleich. Vier datensatzfreie Tests bestanden in 0,059 s. Vor einer Übernahme fehlen eine unabhängige Bestätigung mit weiteren Stimmen und ein Versuch mit natürlich gemeinsam beobachteten Bildern und Tönen.
