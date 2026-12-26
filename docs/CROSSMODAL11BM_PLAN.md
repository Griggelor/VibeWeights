# PT11BM · Vorabplan für Lernen über zwei Sinne

Grundlage ist das eingefrorene Pocket-Modell. Die erste Sensorstudie hat bereits Summen für sämtliche 500 Tonfälle gesehen. Vor neuen Teilmessungen trennen wir pro Ziffer die **numerischen** Aufnahmeindizes 30–49 der Stimme s=2 ab (200 Prüfaufnahmen). Indizes 0–29 dienen dem Lernen (300 Aufnahmen). Eine kleine Vorprobe benutzt nur 0–9 zum Lernen und 10–14 zur Prüfung. s=1 bleibt eine Erhaltungsprüfung mit 250 Fällen. Die Indizes bezeichnen Dateinummern, keine belegte zeitliche Reihenfolge. Die 500 Fälle gehören zu einer einzelnen Stimme.

## Hypothese und Kosten

Die internen Bildentscheidungen eines einfachen Systems können Fehler seines Hörers reduzieren. Der Versuch simuliert die gemeinsame Beobachtung einer Ziffer künstlich. Der Generator kennt für jeden der 300 Töne das Etikett und sortiert die 60.000 Trainingsbilder nach ihren Etiketten. Er zieht je Ton ein passendes Bild ohne Wiederholung innerhalb eines Durchlaufs und mischt die Reihenfolge der Paare. Das liefert praktisch beaufsichtigte Information über die Paarung. Die Gewichte des Bildlesers kennen Trainingsbilder gegebenenfalls bereits. Der Bildleser sieht keine Prüfaufnahmen. Weder Originaletiketten noch Klassenfolge oder Dateinamen gelangen in den regulären Lernaufruf. Die Auswertung und die ausdrücklich getrennte Unterrichtskontrolle dürfen die Etiketten verwenden.

## Festgelegtes Verfahren

Der unveränderte Hörer erzeugt 80 tanh-Merkmale. Nur seine letzte affine Schicht wird auf einer Kopie durch 40 Schritte Vollbatch-Kreuzentropie mit Schrittweite 0,25 und quadratischer Bindung (Gradient 0,05 mal Abweichung vom Start) aktualisiert. Die Ziele sind die eigenen Bildentscheidungen mit Softmax ≥0,95. Zusätzlich prüft eine lokale Sperre mindestens 50 % verwendbare Paare und mindestens 60 % Übereinstimmung von Hörer und Bildleser auf diesen Paaren. Andernfalls bleiben die Ausgangsgewichte unverändert. Dies prüft nur grobe Störungen. Die ungesicherte Variante bleibt als Gegenprobe sichtbar.

Vergleiche bei denselben Tonfällen und Startgewichten für acht vorab festgelegte Paarungsseeds 1101–1108.

- Unverändert bzw. Rücknahme des Updates.
- Nur Ton mit den eigenen sicheren Hörentscheidungen, gleicher Schwelle und Optimierung.
- Passende Bilder mit Sperre. Zusätzlich zufällig permutierte und um eine Klasse verschobene Bilder mit und ohne Sperre.
- Direkte Etiketten für alle 300 Töne als Vergleich mit vollständiger Information. Das ist keine mathematische Obergrenze.

Die Ausgabe muss nach einem Neustart ohne Bildleser, Pocket, Altgewichte, Lernfälle und Etiketten aus einem eigenständigen Hörermodell reproduzierbar sein. Prüfvektoren werden nur bei Inferenz übergeben. Erfasst werden richtige, verlorene und neue Treffer, Fehler mit Softmax ≥0,9, Updategröße, Zahl verwendeter Paare, Sperren, Laufzeit und Dateigröße.

## Entscheidung

Positives lokales Signal nur bei mindestens sechs von acht Läufen mit jeweils mindestens vier zusätzlichen Treffern gegenüber unverändert, besser als nur Ton und zufällige Paarung ohne Sperre, höchstens zwei verlorenen bisherigen Treffern auf s=1 und exaktem Neustart. Alle absichtlich gestörten Paarungen müssen mit Sperre zurückgewiesen werden. Negative Befunde und fehlende Übertragbarkeit bleiben sichtbar. Kein automatischer Wechsel im Studio oder in Pocket.
