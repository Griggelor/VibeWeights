# PT11AF · Ein zusätzlicher Wahrnehmungskanal

22. Dezember 2026 · [Versuchsbericht](PT11AF_RESULTS.md) · [Roadmap](ACTIVE_ROADMAP.md) · [Messdaten](evidence/pt11/recall11af/)

**Der erste Projektor kann aus beschrifteten Bildfolgen Messwerte lernen und sie einem privaten VibeWeights-Schüler übergeben.** Ein zweiter, eigenständig nutzbarer Zugang liest Bild- und Videodateien und trainiert lokale Projektionen. Die Anbindung an den Schüler wurde mit einer künstlichen Farbanzeige geprüft. Für natürliche Bilder, Texte und beliebige Handlungsabläufe fehlt noch der Nachweis.

## Kann der Schüler aus einem Video lernen?

[Zusatzversuch](../scripts/visual_transfer.py) auf acht separaten PT11AE-Linien, je die ersten vier beider Gruppen. Pro Linie acht Aufgaben auf jeweils neu gestarteten Kopien. Jede Kopie erhält dieselben 156 fest vorgegebenen Antworten. Erst das Unterrichtsmaterial ändert sich. Alle drei Varianten werden anschließend anhand derselben 128 neuen Anwendungen pro Aufgabe mit intakter Bildfolge geprüft. Die Wahl der Lösung stammt aus der jeweiligen Unterrichtsstunde. Das ist eine Untersuchung unter Aufsicht.

| Quelle während des Unterrichts | Richtige Anwendungen von 8.192 | Aufnahmen von 64 |
|:--|--:|--:|
| Drei ursprüngliche Messwerte | 6.645 | 64 |
| Drei projizierte RGB-Bilder je Fall | 6.642 | 64 |
| Nur das mittlere Bild | 4.382 | 56 |

Die sieben bisherigen strukturierten Eingabewerte bleiben bestehen. Die drei weiteren Messgrößen bestimmen getrennt die Änderung des roten, grünen und blauen Kanals um eine zufällige Mitte. Jede Folge enthält drei Bilder mit je acht mal acht Pixeln. Ein eigener Projektor pro Linie lernt auf 128 separaten Kalibrierfolgen, die drei kontinuierlichen Messwerte aus den mittleren Kanalfarben und ihrer zeitlichen Differenz zu schätzen. Abweichungen außerhalb des Bereichs von −3 bis +3 sind bei der Darstellung abgeschnitten. Bei der Einzelbildkontrolle entfällt die Veränderung. Alle späteren Ausgänge werden aus dem jeweiligen Eingang neu berechnet. Die Kalibrierung erhält keine Antwort auf die eigentliche Lernaufgabe. Diese Antworten bekommt der Schüler erst im normalen, bezahlten Unterricht.

Damit funktioniert der Übertragungsweg in diesem künstlichen Aufbau. Die Messwerte stecken absichtlich in den Bildänderungen. Es fehlen eine natürliche Bildwelt und eine Prüfung, ob der Schüler aus frei beobachteten Videos selbständig belastbare Begriffe oder Ursachen ableiten kann. Der [zweite Versuch](../scripts/bridge11af.py) ersetzt die Messwerte erst beim Anwenden auf allen 32 neuen Linien nach dem langen Kurs. Die [Ergebnisse](PT11AF_RESULTS.md) trennen diese beiden Fragen.

## Lokale Lehrdateien

[Dateizugang](../src/vibeweights/vision_media.py) und [Kommandozeile](../scripts/visual_lesson.py) für kleine, eigene Lehrsätze. Aus dem Projektverzeichnis mit Python 3.12, NumPy, Pillow und für Videos FFmpeg im Suchpfad. Unter Windows in PowerShell vor den Python-Aufrufen `$env:PYTHONPATH = "src"` setzen. Unter Bash gilt `export PYTHONPATH=src`.

Eine JSON-Liste beschreibt die Dateien und ihre beaufsichtigten Zielvektoren. Im folgenden Formatbeispiel stehen zwei Ausgabespalten für linke bzw. rechte Bewegung. Für sinnvolle Tests mehr Beispiele und unabhängige Quellen verwenden. Die angegebenen Mediendateien sind Platzhalter.

```json
[
  {"file":"links.mp4","start_ms":500,"duration_ms":2000,"target":[1,0]},
  {"file":"rechts.mp4","start_ms":0,"duration_ms":2000,"target":[0,1]}
]
```

```bash
python scripts/visual_lesson.py train lektion.json sicht.npz
python scripts/visual_lesson.py project sicht.npz neuer_clip.mp4 --start-ms 250 --duration-ms 2000
```

- Pfade im Lehrplan sind relativ zur JSON-Datei. Einzelbilder als JPEG, PNG oder statisches WebP verwenden. Für ein Bild die Zeitangaben weglassen. Die Kennzeichnung für ein Einzelbild muss eine aus dem Bild belegbare Eigenschaft beschreiben.
- Bei MP4, MOV, WebM und MKV liest FFmpeg den ersten Videostrom, ohne Audio oder Untertitel. Pro Aufruf 125 bis 8.000 Millisekunden bei acht Abtastungen je Sekunde, höchstens 64 Bilder. Längere Videos in Zeitfenster teilen. Das sind Ressourcenentscheidungen dieses Dateizugangs.
- Seitenverhältnis erhalten, auf 96 mal 96 Pixel einpassen und schwarz auffüllen. Das Dateimodell nutzt ein Raster von zwölf mal zwölf und Zwischenphasen. Der kontrollierte Farbversuch weiter oben nutzt eine andere Projektion. Die Dateikommandozeile ändert keinen Weltbildzustand.
- Die neue NPZ-Datei enthält Gewichte, Versionskennung und Belege einschließlich Dateiprüfsummen, Zielvektoren und Zeitfenstern. Vorhandene Dateien bleiben geschützt. Die Ausgabe enthält unkalibrierte Werte und die Angabe `seen_file`. Diese erkennt bytegleiche Quellen auch bei einem anderen Ausschnitt. Umkodierte Kopien oder inhaltliche Duplikate erfordern eine zusätzliche Herkunftsprüfung. Eine Beobachtung ist noch keine bestätigte Aussage.
- Die Tests legen PNG- und JPEG-Dateien sowie MP4-Clips aus selbst erzeugten Motiven an. Sie prüfen Laden, Speichern, neue Dateien, Ausschnittwahl und gegenläufige Bewegung. Ausführung mit `python -m unittest discover -s tests -p test_vision_media.py -v`. Es wurden keine fremden Medien eingelesen oder hochgeladen.

## Bild- und Zeittests

Die isolierten Versuche verwenden NumPy-Arrays der Form `(T,H,W,3)` mit endlichen RGB-Werten von 0 bis 1. Ein Einzelbild hat T = 1. Der [Projektor](../src/vibeweights/vision11af.py) erhält je Frame einen Merkmalsvektor. Der Encoder ist austauschbar.

Der Standardencoder mittelt jedes Einzelbild auf ein räumliches Raster aus acht mal acht RGB-Zellen. Der Clipvektor enthält den Mittelwert dieser Bildvektoren und die vorzeichenbehaftete Differenz zwischen letztem und erstem Bild. Die Differenz ändert bei Zeitumkehr ihr Vorzeichen. Auch ein einzelnes Bild ist zulässig und hat eine Nulldifferenz. Optional ergänzt `phases=True` die Differenz der mittleren Bildvektoren der ersten und zweiten Hälfte der inneren Frames. Bei weniger als zwei inneren Frames ist diese Differenz null. `Projector(temporal=True)` behält ohne weitere Argumente das bisherige Verhalten. Ein austauschbarer Encoder kann stattdessen pro Frame einen anderen gleich großen Vektor liefern. Ein späterer eingefrorener Fotoencoder müsste diese Schnittstelle erfüllen und selbst die passende Vorverarbeitung sicherstellen.

Ein trainierbarer linearer Projektor bildet diese Merkmale mittels Ridge-Regression auf vom Aufrufer vorgegebene Zielvektoren ab. Bei den binären Aufgaben sind das zwei One-Hot-Klassen. Die Gewichte werden aus Trainingsbildern und Trainingszielen berechnet. Klassen, Aufgabenkennung und Generatorparameter werden nicht als Eingabemerkmale eingesetzt. Die Zielvektoren dienen ausschließlich als Trainingsaufsicht und sind keine gelernte gemeinsame semantische Sprache. Für jede der Aufgaben wird ein eigener Projektor trainiert. Seine Ausgabewerte sind unkalibrierte Scores.

## Reproduzierbarer Versuch

```bash
PYTHONPATH=src:scripts OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F python scripts/vision11af.py
PYTHONPATH=src:scripts OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F python -m unittest discover -s tests -p test_vision11af.py -v
```

Jede Aufgabe enthält 80 unabhängig erzeugte Trainingsszenen mit je zwei gegenläufigen Beispielen und 40 neue Testszenen mit je zwei Beispielen. Ein Paar teilt Hintergrund und Position. Bei Bildern wird Rot gegen Blau getauscht, bei den Pfeilen die Spitze gespiegelt und bei Videos dieselbe Bildfolge umgekehrt. Bei Videos liegen die horizontalen Verschiebungen der Testsequenzen in einem anderen Bereich als beim Training. Der Hintergrund und die vertikale Position werden neu gezogen. Die Negativkontrollen entfernen im Test die Farbe oder die Pfeilspitze. Die Videokontrolle verwendet nur zeitlich gemittelte Merkmale. Bei jeder Kontrolle sind die zwei Eingaben eines Paares für den Projektor gleich. Ausgewertet wird die größere der beiden Ausgaben.

| Prüfung | Richtige Beispiele | Paare mit entgegengesetzter Vorhersage |
| --- | ---: | ---: |
| Farbe | 80 von 80 | 40 von 40 |
| Farbe entfernt | 40 von 80 | 0 von 40 |
| Pfeilrichtung | 80 von 80 | 40 von 40 |
| Pfeilspitze entfernt | 40 von 80 | 0 von 40 |
| Zeitrichtung | 80 von 80 | 40 von 40 |
| Video nur gemittelt | 40 von 80 | 0 von 40 |

Ein zweiter Zeitversuch verwendet dieselben fünf Frames in umgekehrter Reihenfolge. Beide Varianten haben identische Endpunkte und dieselbe Frame-Menge. Training und Test verwenden getrennte Zufallszahlen und unterschiedliche Bereiche für horizontale Verschiebungen. Mit der optionalen Zwischenphasen-Differenz sind 80 von 80 Beispielen richtig und alle 40 Paare erhalten entgegengesetzte Vorhersagen. Nur mit den bisherigen Endpunkten sind 40 von 80 richtig und kein Paar erhält entgegengesetzte Vorhersagen.

Ein weiterer Versuch zeigt drei gleichartige Knoten mit zwei unabhängig gerichteten Kanten. Für jede der 80 Trainingsszenen und 40 neuen Testszenen werden alle vier Richtungskombinationen gezeigt. Eine vierdimensionale Zielklasse kodiert gemeinsam beide Richtungen. Zwei der vier Klassen ergeben eine durchgängige gerichtete Kette von einem äußeren Knoten zum anderen. Der Versuch prüft die gemeinsame Klassifikation einer festen kleinen Zeichnung, kein allgemeines Graphverständnis. Nach dem schwachen Ergebnis des Standardrasters wurde ein feineres Zwölf-mal-zwölf-Raster ausprobiert. Diese Auswahl erfolgte nach Sichtung der Ergebnisse und ist keine unabhängige Bestätigung.

| Ablaufplanprüfung | Beide Richtungen richtig | Erste Kante richtig | Zweite Kante richtig | Durchgängige Kette vollständig richtig |
| --- | ---: | ---: | ---: | ---: |
| Raster 12 mal 12 | 160 von 160 | 160 von 160 | 160 von 160 | 80 von 80 |
| Standardraster 8 mal 8 | 79 von 160 | 79 von 160 | 160 von 160 | 39 von 80 |
| Raster 12 mal 12, beide Spitzen entfernt | 40 von 160 | 80 von 160 | 80 von 160 | 19 von 80 |

### Was geschieht bei einer verschobenen Zeichnung?

Auf 64 weiteren Szenen mit je vier Kombinationen erreicht das unveränderte feinere Raster 256 von 256. Eine Verschiebung aller Motive um einen Pixel nach rechts lässt das Ergebnis gleich. Zwei Pixel nach rechts senken es auf **0 von 256**. Damit reicht das bloße Erhöhen der Auflösung für einen robusten Ablaufplanleser nicht aus.

Daraufhin wurde in einem gesonderten Versuch die Begrenzung des kontrastreichen Vordergrunds relativ zur mittleren Helligkeit ermittelt und vor der Projektion zentriert. Die Ausrichtung verwendet keine Knoten- oder Klassenbeschriftungen. Erneut andere 32 Szenen, jeweils vier Kombinationen. Alle Verschiebungen sind Varianten derselben Szenen.

| Horizontale Verschiebung | −2 | −1 | 0 | +1 | +2 | Ohne Pfeilspitzen |
|:--|--:|--:|--:|--:|--:|--:|
| Unverändert | 11 | 0 | 128 | 128 | 0 | 32 |
| Zentriert | 124 | 124 | 124 | 124 | 124 | 32 |

[Erster Verschiebungstest](evidence/pt11/recall11af/layout.py) · [Vergleich nach Ausrichtung](evidence/pt11/recall11af/alignment.py). Der Versuch betrifft die Position einer festen Zeichnung. Eine Normalisierung kann in anderen Aufgaben wichtige Lageinformation zerstören. Sie bleibt eine gesonderte Vergleichsvariante.

## Nächster Anschluss

Für Fotos und Lehrvideos sollen Regionen, Zeitabschnitte und ihre Herkunft gemeinsam erhalten bleiben. Ein eingefrorener visueller Encoder liefert zunächst zusätzliche Beobachtungen an einen privaten, lernbaren Projektor. Ein altes Expertennetz mit positionsabhängigen Eingaben darf dadurch keine verschobenen Merkmalsnummern erhalten. Bei Ablaufplänen sind die Beziehungen zwischen Beschriftung, Knoten und Kante eigene Prüfziele. Bei Videos soll der Schüler vor der Auflösung den nächsten Schritt vorhersagen und widersprechende Beobachtungen zur Rückfrage vorlegen. Neue Belege müssen sich einzeln entfernen lassen.

Bisher fehlen natürliche Szenen, verlässliche Texterkennung, neue Diagrammtopologien, wechselnde Bildraten, verdeckte Objekte und Kamerabewegungen. Auch die zeitliche Zusammenfassung verliert Details innerhalb einer Phase. Die Beispiele zeigen beaufsichtigtes Lernen im kontrollierten Aufbau. Die [Roadmap](ACTIVE_ROADMAP.md) führt den nächsten Schritt aus.
