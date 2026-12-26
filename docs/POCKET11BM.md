# PT11BM · Vier Dateien für den Offline-Betrieb

Pocket kombiniert die beiden [Ziffernleser](SENSOR11BM_RESULTS.md) mit 50 möglichen Textzuordnungen und zwölf ausdrücklich wählbaren Physikfunktionen. Alle Teile werden separat aufgerufen. Es gibt keine automatische Verkettung und kein Weiterlernen. Für den Betrieb genügen Python mit seiner Standardbibliothek und NumPy. Geprüft wurde Python 3.12.16 mit NumPy 2.3.5 unter Linux.

## Einmaliger Export aus dem Projekt

Voraussetzung ist der unveränderte [AY-Originalstand](COURSE11AY.md) unter `data/states/16521-free-8192.npz` sowie der Projektquellstand mit BA und BB. Das Zielverzeichnis muss neu sein. Die Zusatzoption `--examples` liest aus den AY-Testbeständen `digits.npz` und `speech.npz` je einen Fall zur Kontrolle. Ohne diese Option werden beide Bestände nicht benötigt.

```sh
export PYTHONPATH=src:scripts OPENBLAS_NUM_THREADS=1
python scripts/pocket11bm.py --data data --out tmp/bm/pocket --examples
python -m unittest discover -s tests -p test_pocket11bm.py -v
```

Der Export prüft die Dateikennung des AY-Archivs vor dem Öffnen als NPZ und danach das Zustandssiegel. Auch ein selbst neu verpackter Zustand kann wegen abweichender Archivbytes abgewiesen werden. BA und BB sind über die Kennungen ihres Compilers festgelegt. Persönliche Lernstände, Übungsdaten, Studio und Rückfragenverläufe werden nicht übernommen.

Nur diese vier Dateien zusammen in ein leeres Zielverzeichnis übertragen.

- `model.vwp` enthält die Gewichte und Fachkonventionen.
- `pocket11bm.py`, `compact11bm.py` und `sensor11bm.py` bilden die Laufzeit.

Die zusätzlich erzeugte `summary.json` enthält das Testergebnis. Sie ist für den Betrieb entbehrlich. Der Export ist eine gesonderte Betriebsart und ändert keinen Studio-Stand.

## Aufruf aus dem Zielverzeichnis

```sh
python pocket11bm.py model.vwp slots
python pocket11bm.py model.vwp route "Welche Chance hat der Zustand Null bei einer Z-Messung?"
python pocket11bm.py model.vwp calculate 40 0.5 0
python pocket11bm.py model.vwp digits < bild.json
python pocket11bm.py model.vwp speech < stimme.json
```

`route` liefert höchstens einen zu prüfenden Vorschlag. Bei `review` ist die Bedeutung zu bestätigen, bei `ask` bleibt eine Rückfrage nötig, bei `open` fehlt die Zuordnung. Der Abstand der beiden besten Wertungen ist keine Wahrscheinlichkeit. Nur für die Slots 38 bis 49 liefert `calculate` eine numerische Schätzung. Die Eingaben a und b liegen beide in [−1, 1]. Der erste Wert entspricht a·π. Bei `angles` steht b für b·π, bei `strength` für (1+b)/2. Die [Aufgabenbeschreibung](COURSE11BA.md) erläutert die Größen. Ergebnisse sind Näherungswerte und können den physikalischen Wertebereich leicht überschreiten.

Die letzten beiden Befehle erfordern eigene JSON-Dateien mit jeweils einer flachen Zahlenliste, höchstens 65.536 Byte. Für Handschrift sind dies 196 Graustufen eines 14×14-Bildes in Zeilenfolge mit heller Schrift auf dunklem Hintergrund und Werten von 0 bis 1. Für gesprochene englische Ziffern sind es die 480 AY-Merkmale aus `ear11ay.features` vor der Übergabe. Rohaufnahmen und Bilder müssen außerhalb von Pocket vorverarbeitet werden. Die Vorhersage erzwingt eine Ziffer, auch bei unbekannten Mustern. Der größte Softmax-Wert ist keine geprüfte Zuverlässigkeitsangabe.

```python
from pocket11bm import Pocket

model = Pocket.load("model.vwp")
print(model.slots())
print(model.route("Welche Chance hat der Zustand Null bei einer Z-Messung?"))
print(model.calculate(40, 0.5, 0))
# model.sense("digits", bildvektor)
# model.sense("speech", sprachvektor)
```

## Format und Nachweis

VWP11BM Version 1 legt nach acht Kopfbytes zwei VWS1-Segmente mit 10.779 und 20.363 Byte in fester Reihenfolge ab. Der Rest enthält den komprimierten BA/BB-Zustand. Die Laufzeit begrenzt die Dateigröße, prüft beide Sensoren gegen feste SHA-256-Werte und verifiziert die entpackten Sprach- und Rechengewichte. Diese Prüfungen setzen vertrauenswürdigen Laufzeitcode voraus.

Der geprüfte Export umfasste 174.119 Modellbytes und 15.007 Byte Python-Code ohne Interpreter und NumPy. Die SHA-256 des Modells war `ea66949e368ec685b1b6a1b3a37c03e70fdc018e39967d6595d1eab28d2fbc61`. Andere XZ-Versionen können eine andere Dateikennung erzeugen.

Vor der Ausgabe startete jeder CLI-Aufruf im eigenen Prozess in einem temporären Verzeichnis mit genau den vier Laufzeitdateien. Alle zwölf Slots waren sichtbar. Die Beispielfrage lieferte Slot 40 zur Prüfung. Mit 0 und 0 ergab die gesonderte Rechnung 1,00000322 bei Sollwert 1. Bild 2000 der t10k-Reihe und die erste Aufnahme der zurückgehaltenen Stimme wurden richtig erkannt. Die Testeingaben kamen über die Standardeingabe, ohne Etiketten. Der Test belegt den Betriebsweg, die Güte ist [getrennt ausgewertet](SENSOR11BM_RESULTS.md). Slot 37, NaN und eine zu kurze Bildliste wurden abgewiesen. Fünf einzelne Bitfehler in Kopf, Sensoren und komprimiertem Teil wurden in einer zusätzlichen Gegenprobe verworfen. Vier datensatzfreie Tests bestanden in 0,014 s. Der Neustart ist kein Betriebssystem-Sandbox-Test.
