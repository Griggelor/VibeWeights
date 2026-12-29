# PT11FN · Vor einer Auslese lokal weiterlernen oder Hinweise kaufen?

[Vorabplan](PT11FN_PLAN.md) · [Schätzer](../src/vibeweights/value11fn.py) · [Versuch](../scripts/value11fn.py) · [Tests](../tests/test_value11fn.py) · [Bericht](evidence/pt11/feedback11fk/value11fn.json) · [Gegenprüfung](evidence/pt11/feedback11fk/verify_value.py)

**Ergebnis.** Auf 24 neuen synthetischen Gruppen bringt die Wahl bei beiden Grenzen 19 Treffer mehr als lokaler Unterricht. Fünf Gruppen fordern Hinweise an, 19 lernen lokal weiter. Vier gewinnen insgesamt 19 Treffer, eine bleibt gleich. Die beiden Grenzen wählen dieselben fünf Gruppen. Die Messungen teilen sich Szenen und sind keine unabhängigen Wiederholungen. Die vorab festgelegten Bedingungen für eine separate Transferdiagnose [FN2](PT11FN2_PLAN.md) sind erfüllt. Keine Auslese realer Gewichte in FN und keine Aktivierung.

| Grenze und Handlung | Richtig von 864 | Neu / verloren gegenüber lokal | Gewinn / gleich / Verlust in Gruppen | Vektornutzbytes |
|---|---:|---:|---:|---:|
| 144 Bit lokal | 271 | 0 / 0 | 0 / 24 / 0 | 0 |
| Selektiv permutiert | 268 | 56 / 59 | 8 / 6 / 10 | 17.088 |
| Selektiv immer, falls möglich | 283 | 67 / 55 | 9 / 6 / 9 | 17.088 |
| Vorab gewählt | **290** | 33 / 14 | 4 / 20 / 0 | 3.584 |
| 12 Kontakte lokal | 264 | 0 / 0 | 0 / 24 / 0 | 0 |
| Selektiv permutiert | 259 | 52 / 57 | 7 / 7 / 10 | 17.088 |
| Selektiv immer, falls möglich | 272 | 62 / 54 | 8 / 7 / 9 | 17.088 |
| Vorab gewählt | **283** | 33 / 14 | 4 / 20 / 0 | 3.584 |

**Grenzen des Vorteils.** Die Wahl verpasst bei 144 Bit fünf positive Gruppen, bei zwölf Kontakten vier. Die 14 verlorenen Szenen werden durch andere Gewinne überkompensiert. Keine Garantie für einzelne Aufgaben. Auf den fünf gewählten Gruppen lösen die permutierten Hinweise bei 144 Bit 66 Szenen, die regulären 75 und lokaler Unterricht 56. Ein erheblicher Anteil des Gewinns ist also auch durch eine geänderte Reihenfolge erreichbar. Bei 17 von 24 Gruppen ändern permutierte Werte die bezahlte Folge, nur bei acht bzw. neun die Prüfantworten. Keine falsche Themenwahl, keine Fehlzusage auf 360 offenen Fällen und kein Verlust auf 216 alten Szenen je Arm und Grenze. Unter 144 Bit bezahlt jeder Arm 296 Kontakte und 2.560 + 888 Bit, bei zwölf Kontakten 288 und 2.496 + 864 Bit. Acht Gruppen erlauben bei 144 Bit eine dreizehnte Frage. Nutzbytes zählen 32 Werte zu je zwei Byte pro angeforderter Vektorzeile. Der Kontrollversuch berechnet alle Arme. Die Vektortabelle liegt im Lehrprozess bereit. Nutzbytes messen weder Dateizugriffe noch Spitzenbedarf.

**Diagnose nach der Messung.** Die Rangwahl und der Zahlenwert müssen getrennt beurteilt werden. Die fünf positiven Prognosen summieren sich auf +3,2 bzw. +3,0 statt der beobachteten +19. Über alle 24 Gruppen beträgt der mittlere absolute Fehler 2,525 bzw. 2,250 Treffer. Eine pauschale Nullprognose hätte mit 2,333 bzw. 2,083 einen kleineren Fehler. Die Schätzung ist daher als Zahlenwert unzuverlässig. Zum Vergleich erreichen unter allen 42.504 möglichen Fünferauswahlen aus denselben Gruppen nur 292 bzw. 87 mindestens +19 Treffer. Dazu für jede Kombination fünf Differenzen selektiv minus lokal addieren. Das ist eine nachträgliche Beschreibung dieser Stichprobe. Die beiden Grenzen und die vorangegangene Entwicklung erlauben keinen allgemeinen Signifikanzschluss.

## Versuch

Der Generator zieht je Gruppe drei Themen mit eigenen Zufallswörtern, 21 Themenbegriffen und vier bis 15 wiederkehrenden Störwörtern. Pro Angebot erscheinen ein bis drei Störwörter. Ein latentes Thema erzeugt einen passenden oder zufällig gestörten Vektor und die Unterrichtsbedeutung. Gleiche Themen in neuen Kontexten messen hier das Wiederverwenden gelernter Wörter. Das Signal ist konstruiert und keine Evidenz für einen Sprachspender. Vorversuche auf separaten Starts 100 bis 110 zeigten, dass zu viele verschiedene Störwörter die beiden Preisgrenzen fast immer zusammenfallen lassen. Die Spanne wurde vor den Hauptläufen von 7–15 auf 4–15 erweitert.

Auf den 24 früheren Gruppen (113680–113703) erzielten lokal / selektiv / permutiert 293 / 282 / 287 bzw. 281 / 271 / 274 Treffer. Das Lernsignal ist die Differenz selektiv minus lokal nach Neustart auf früheren Prüfungen. Die Schätzung erhält nur diese Differenzen samt vier Merkmalen. Anteile gescheiterter Präfixfragen, FD-Kandidaten am Gesamtwortschatz, betroffener Angebote und absoluter Differenz der FJ-Abdeckung mit oder ohne lokalen Bonus (geteilt durch 36). Mittlerer Mehrwert der fünf geringsten Manhattan-Abstände, Gleichstand nach früherem Start. Nur positive Werte mit Kandidaten führen zur Abfrage. Keine Kalibrierung auf den neuen Gruppen (113704–113727).

Der Auswahlprozess erhält ausschließlich öffentliche Angebote, Startbeispiele, vier bezahlte Antworten und frühere Merkmale mit Ertrag. Der getrennte Lehrprozess prüft die Wahl erneut und führt sie zusätzlich zu den Kontrollen mit echter FJ-Fortsetzung aus. Nur FD-Teilmenge und Startanker gelangen in die EK-Prioritätsberechnung. Die Permutation folgt FD mit Start 11051. Der nächste Prozess erhält EL-Bytes, Prüffälle und Quittungen, keine Unterrichtsdaten oder Vektoren. Die Trennung setzt wie FJ vertrauenswürdige Prozesse voraus. Die ursprüngliche FJ-Zahl 38 gegenüber 46 ist auf anderen Daten entstanden und kein direkter Vergleichswert.

## Nachbau

Linux, Python 3.12.16, NumPy 2.3.5. Drei Tests bestanden in 2,127 s. Zwei Läufe nach [Plan](https://github.com/Griggelor/VibeWeights/commit/c0faf7a3) in 14,069 und 14,816 s ohne Warnungen, jeweils 215.808 Byte, SHA-256 `72f90ddce9bf1f6f9f7e92e7ef9c1be127b042205e58de0195e1359b4d9cb87d`. Der unabhängige Standardbibliotheksprüfer erkennt zwölf gezielte Änderungen unter `-O`. Er berechnet Preise, Nachbarn, Wahl und Bilanz aus den Quittungen erneut. Für die Entstehung der Merkmale und Modellbytes bleibt der vollständige Nachbau nötig. Windows und Strix Halo offen.

```bash
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
python -B -W error -m unittest test_value11fn
for i in 1 2; do
  PYTHONHASHSEED=$i python -B -W error scripts/value11fn.py > "fn$i.json"
  cmp "fn$i.json" docs/evidence/pt11/feedback11fk/value11fn.json
done
```
