# PT11AG · Kontrollierter Ablaufplanleser

Der isolierte Versuch liest ein Rasterbild mit NumPy und Pillow. Der Leser bekommt weder die Knotenliste noch die Kanten oder den erwarteten Weg des Generators. Er segmentiert gelbe Knoten und blaue Linien, erkennt Zeichen anhand von Vorlagen der Pillow-Standardschrift, ordnet rote Pfeilspitzen und rosa Zweigzeichen geometrisch zu und folgt den so gefundenen Beziehungen. Der Aufrufer gibt Startbuchstaben und Zweigentscheidungen vor. Bei fehlender oder widersprüchlicher Evidenz und bei Zyklen enthält sich die Antwort. Die Zeichen sind keine gelernten Sprachbegriffe und der Versuch aktualisiert keine VibeWeights-Gewichte.

Die kontrollierte Grammatik umfasst weiße Hintergründe, gelbe Rechtecke mit genau einem Großbuchstaben, blaue gerade Kanten, rote Pfeilspitzen und rosa Einzelzeichen `0` oder `1` neben Verzweigungen. Farben sind damit explizite Hilfen. Gleiche Buchstaben, mehrdeutige Markierungen, nicht angeschlossene Kanten und nicht lesbare Zeichen werden abgelehnt. Die Zuordnung setzt voraus, dass sich Kanten nicht überkreuzen und die Markierungen ihrer Kante räumlich am nächsten liegen. Beliebige Diagramme, Handschrift, Fotos, andere Schriften und Farbschemata sind nicht abgedeckt. Die Eingabe muss die kontrastreichen Farben pixelgenau enthalten, ein JPEG oder eine interpolierte Skalierung ist nicht vorgesehen.

## Erste Prüfung und Korrektur

Vorab festgelegt waren 24 neue Kombinationen aus drei Topologien, zwei ganzzahligen Skalierungen und verschiedenen Buchstaben sowie je acht Kontrollen mit entfernten Pfeilen, fehlenden oder widersprüchlichen Zweigzeichen. Ziel waren mindestens 21 von 24 richtigen nächsten Schritten und vollständigen Wegen und mindestens sieben von acht Enthaltungen je Kontrolle bei keiner aktivierten Kontrollantwort. Die Abschlussprüfung ergab **10 von 24** für beide Wegmaße und je **8 von 8 Enthaltungen** ohne aktivierte Antwort in allen drei Kontrollen. Das Ziel ist verfehlt. Bei acht Fällen verursachten eingeschlossene rosa Komponenten im skalierten Zweigzeichen eine falsche Segmentierung, bei sechs Fällen verwechselte die auf beliebige Breiten gestauchte Vorlage einen schmalen Buchstaben.

Die getrennt entwickelte Korrektur verlangt einheitliche ganzzahlige Vergrößerungen der Vorlage und filtert kleine eingeschlossene Farbkomponenten. Der ursprüngliche Leser bleibt mit `legacy=True` beziehungsweise `--original` abrufbar. Die Entwicklungstests verwenden andere Buchstabenkombinationen und umfassen beide Wege, drei Skalierungen und Kontrollen. Die Korrektur ist nach Sichtung der ersten Prüfung entstanden. Das erste Feld ist deshalb keine unabhängige Bestätigung der neuen Variante.

## Zweite Prüfung

Vor der Auswertung wurden 48 Fälle mit festem Seed 110207, je 16 Ketten, zusammengeführten Verzweigungen und Verzweigungen mit getrennten Enden, neuen Buchstabenfolgen, Skalierung 1, 2 und 3 und verschiedenen Verschiebungen festgelegt. Die Bedingungen `0` und `1` wechseln. Weitere je 16 Fälle entfernen Pfeile oder Zweigzeichen oder geben beiden ausgehenden Kanten dasselbe Zweigzeichen. Mindestziel sind 42 von 48 richtigen nächsten Schritten und vollständigen Wegen, mindestens 14 von 16 Enthaltungen in jeder Kontrolle und keine aktivierte Kontrollantwort.

Das zweite Feld erreichte **48 von 48** richtigen nächsten Schritten und vollständigen Wegen. Alle drei Kontrollen erreichten jeweils **16 von 16 Enthaltungen** und keine aktivierte Antwort. Die vorab gesetzten Schwellen sind damit innerhalb dieses Aufbaus erfüllt. Der erste Schritt ist in allen Fällen eine unbedingte Kante. Die Verzweigung wird erst auf dem weiteren Weg geprüft. Das nächste-Schritt-Maß ist daher leichter als das Gesamtwegmaß.

Auch diese Prüfung verwendet dieselbe künstliche Bildgrammatik und dieselbe feste Anordnung von maximal sechs Knoten. Die drei Topologien sind keine unabhängige Stichprobe beliebiger Graphen. Verschiebung und Skalierung ändern die Lage im Raster, nicht das relative Layout. Der Generator kennt die richtige Lösung zur Bewertung, übergibt sie aber nicht an den Leser. Die Kontrollantworten prüfen nur die beschriebenen Entstellungen und beweisen keine allgemeine Zuverlässigkeit.

```bash
PYTHONPATH=src:scripts OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python scripts/graphs11ag.py --original
PYTHONPATH=src:scripts OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python scripts/graphs11ag.py
PYTHONPATH=src:scripts OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -m unittest discover -s tests -p test_graph11ag.py -v
```

## Ergänzung mit einer Verzweigung am Start

Der [Zusatzversuch](../scripts/transfer11ag.py) nutzt 32 weitere Pläne. Er variiert die Länge der beiden Wege und ihre Zusammenführung und spiegelt die Lage der Knoten. Alle 32 Knoten- und Kantenmengen einschließlich Bedingungen stimmen mit der Vorlage überein. Für beide Eingaben sind je 64/64 nächste Schritte und Gesamtwege richtig. Dieser nachträgliche Versuch erweitert die Topologien innerhalb derselben kontrollierten Zeichensprache. [Messwerte](evidence/pt11/perception11ag/transfer.json).
