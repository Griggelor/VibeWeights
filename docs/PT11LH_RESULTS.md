# PT11LH · Verlustfreies Verdichten der Lernstatistiken

[Plan](PT11LH_PLAN.md) · [Wiederholung](https://github.com/Griggelor/VibeWeights/actions/runs/53039027260) · [Archiv](evidence/pt11/peer11kx/lh.json) · [Implementierung](../src/vibeweights/compact11lh.py)

In allen 16 Empfängern je Kohorte, bei allen drei Messzeitpunkten und beiden Spurenzahlen ist das kompakte komprimierte Archiv kleiner als die bereits komprimierte volle Darstellung. Alle 352 Lernstände, 2.816 Schülerköpfe, 352 Rückbauten und 576 zusätzlichen Speichertests stimmen mit der Referenz überein. Die Maske gestattet die Aufnahme später neu belegter Merkmale.

Mittlere Größe in Byte pro Empfänger, gerundet. Beide Varianten verwenden identische verlustfreie Kompression.

| Bestand | Beispiele | Lokal voll | Lokal kompakt | Acht Spuren voll | Acht Spuren kompakt |
|---|---:|---:|---:|---:|---:|
| KK | 48 | 301.060 | 262.358 | 591.393 | 521.594 |
| KK | 128 | 1.308.629 | 1.219.649 | 1.617.357 | 1.517.896 |
| KK | 208 | 2.492.262 | 2.373.559 | 2.809.323 | 2.685.242 |
| KS | 48 | 302.488 | 263.713 | 593.502 | 521.317 |
| KS | 128 | 1.302.685 | 1.213.816 | 1.613.050 | 1.512.235 |
| KS | 208 | 2.502.576 | 2.385.311 | 2.822.275 | 2.698.845 |

Der Gewinn reicht von 4,37 bis 12,86 Prozent. In KK steigt die Belegung von rund 968 auf 1.577 der 2.048 Merkmale. Wenn alle Merkmale vorkommen, kostet die Maske zusätzlichen Platz. Das ist durch einen Test belegt. Bei der Aktualisierung expandiert die Darstellung zur Sicherung der numerischen Reihenfolge. Speichermaximum und Rechenzeit können daher höher liegen.

LH ist für die nichtnegativen LE-Momente bestimmt. Die übernommenen LG-Richtungen können auch in lokal unbelegten Merkmalen Information enthalten. Deren Weglassen würde die neue Fähigkeit löschen. Die LI-Demo benutzt deshalb LH für die lokale Spur und behält LG vollständig.
