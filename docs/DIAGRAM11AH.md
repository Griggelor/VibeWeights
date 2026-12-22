# PT11AH · Kontrollierte Ablaufpläne

Dieser Versuch untersucht einen neuen, ausdrücklich begrenzten Rasterbild-Typ. Mintfarbene Knoten, violette Verbindungslinien, orange Pfeilmarkierungen und blaue Kästchen für die Bedingungen `0` und `1` bilden den Plan. Die Zeichen stammen aus einer eingebauten 5×7-Bitmap-Schrift. Systemfonts werden nicht benötigt. Jeder Plan enthält einen echten Entscheidungsknoten mit zwei unterschiedlich beschrifteten ausgehenden Kanten. Die Zweige können unterschiedlich lang sein, getrennt enden oder wieder zusammenlaufen. Positionen werden gespiegelt und Knotenbezeichnungen neu zugewiesen. Eine beschädigte Knoten- oder Bedingungsbeschriftung erzeugt ein unlesbares Kontrollbild.

Der Leser erhält nur das Bild, den Startnamen und die Entscheidung. Er sucht Farbkomponenten, liest die Zeichen über exakten Bitmap-Vergleich, ordnet Linien und Pfeilmarkierungen den Knoten zu und folgt anschließend dem erkannten Graphen. Unbekannte oder nicht eindeutig zuordenbare Zeichen und Komponenten führen zur Enthaltung. Die Szene und ihre Sollwerte sind ausschließlich Generator und Auswertung bekannt.

## Ausführen

Python mit NumPy und Pillow genügt, insbesondere Pillow 13.0.0. Die Entwicklungstests laufen im Projektverzeichnis.

```bash
PYTHONPATH=src:scripts python -m unittest discover -s tests -p test_diagram11ah.py -v
PYTHONPATH=src:scripts python scripts/diagram11ah.py
```

Das Skript gibt deterministisches JSON für acht Entwicklungspläne und zwei Entwicklungskontrollen aus. Das reservierte Messpanel kann getrennt wiederholt werden.

```bash
PYTHONPATH=src:scripts python scripts/diagram11ah.py --measure
```

Die Messung verwendet den festen Seed 110211, 48 separat generierte Pläne und 24 weitere Kontrollen (je zwölf mit unlesbarem Knoten bzw. unlesbarer Bedingung). Pro Plan wird eine festgelegte der beiden Entscheidungen ausgewertet. Das Vorabziel sind mindestens 39 von 48 vollständig richtige Pfade und null aktive Antworten bei den 24 unlesbaren Kontrollen. Entwicklungsdaten und Messpanel verwenden disjunkte Seedbereiche. Der neue Leser erfasste alle 48 Knoten- und Kantenmengen einschließlich Bedingungen und löste 48/48 erste Schritte und vollständige Wege. Er enthielt sich in 24/24 Kontrollfällen. Der alte Leser enthielt sich in allen 72 Fällen.

`scenes` zählt pro Leser korrekte Knotenmengen (`nodes`), Kantenmengen einschließlich Richtung und Bedingungen (`edges`), nächste Knoten (`next`) und vollständige Pfade (`path`), außerdem Enthaltungen und falsche aktive Pfade. `unreadable_controls` zählt Enthaltungen und aktive Antworten. Der Vergleichsleser ist die Standardvariante aus `graph11ag`. beide Leser bekommen dieselben Bilder und Anfragen. Da der ältere Leser auf andere feste Farben und eine andere Schrift ausgelegt ist, misst der Vergleich den Transfer auf diese kontrollierte neue Bildgrammatik und keine allgemeine Überlegenheit.

## Grenzen

Dies ist keine allgemeine Bilderkennung und kein OCR für reale Ablaufpläne. Erforderlich sind die exakten Farben, die spezifizierte Bitmap-Schrift und eine vergleichbare, unverdeckte Anordnung. Antialiasing, JPEG, Überschneidungen, beliebige Zoomstufen, andere Schriften oder weitere Symbolarten sind nicht abgedeckt. Die Richtung wird aus der Nähe der farbigen Pfeilmarkierung zum Zielknoten erschlossen. ihre geometrische Orientierung wird nicht unabhängig validiert. Auch das Fehlen einer Bedingung an einem einzelnen, ansonsten eindeutig ausgehenden Zweig ist nicht in allen Fällen erkennbar. Kontrollbilder erfassen nur die zwei definierten Arten unlesbarer Zeichen, keine Sicherheit gegen beliebige Beschädigung. Das kleine künstliche Panel erlaubt keine Aussage zur Leistung auf fremden Dokumenten.
