# PT11BO · Alte Antworten trotz neuer Spezialisten erhalten

[Vorabplan](HEARING11BO_PLAN.md) · [Einzelwerte und Summen](evidence/pt11/inquiry11bo/hearing.json) · [Kalibrierung](../src/vibeweights/hearing11bo.py) · [Versuch](../scripts/hearing11bo.py)

**Das strenge Ziel ist in beiden Reihen verfehlt.** Die individuelle Schwelle erhält 86,9 und 84,4 Prozent des neuen Nettozuwachses der privilegierten Stimmwahl. In jeder Reihe gehen zwei ursprünglich richtige alte Antworten verloren. Mit der festen Schwelle 0,5 sind es eine und zwei. Beide Verfahren bestehen in beiden Reihen die bisherige BN-Regel, die höchstens ein Viertel der alten Verluste der fortlaufenden Anpassung zulässt. Kein Wechsel im Studio.

## Was die Zahlen messen

Je Startversatz alle 20 Aufteilungen derselben sechs Personen. Pro Linie 300 alte und 600 neue Prüftöne, gemischt ohne Stimmkennung außer bei der privilegierten Kontrolle. Die insgesamt 6.000 alten und 12.000 neuen Entscheidungen je Reihe nutzen Aufnahmen mehrfach. Die neuen Starts prüfen die Empfindlichkeit gegenüber Training und Auslosung. Es gibt keine neuen Personen oder unabhängigen Aufnahmen. Die Ziffern bestimmen die künstliche Bild-Ton-Zuordnung und beantworten die simulierten Fragen.

Je Linie wird nur eine Gruppe trainiert. Die Aufnahme erfolgt wie in BN. Danach variiert allein die Zuständigkeit. Für jeden aufgenommenen Kopf messen fünf lineare Neuronen jeweils 50 alte Reservetöne, die beim Anpassen des jeweiligen Neurons fehlten. Jedes Neuron lernt aus den übrigen 200 alten und denselben 200 neuen Tönen. Das größte dieser 250 Ergebnisse, mindestens null, wird vom Bias des ursprünglichen Neurons abgezogen. Die Wahl verwendet keine Prüfantworten. Die Reserve wurde schon bei der Aufnahme genutzt. Fünf zusätzliche Anpassungen pro aufgenommenem Kopf kosten Rechenzeit, die gespeicherte Größe bleibt bei 5.164 zusätzlichen Byte je Kopf.

| Versatz | Variante | Neue Treffer | Neu gewonnen / verloren | Netto neu | Alte Treffer | Alt gewonnen / verloren |
|---:|---|---:|---:|---:|---:|---:|
| 300 | Basis | 9.051 | 0 / 0 | 0 | 5.859 | 0 / 0 |
| 300 | Letzter Ausgang | 9.695 | 1.043 / 399 | +644 | 5.807 | 45 / 97 |
| 300 | Fortlaufend | 9.411 | 514 / 154 | +360 | 5.873 | 26 / 12 |
| 300 | Stimmkennung | 10.452 | 1.463 / 62 | +1.401 | 5.859 | 0 / 0 |
| 300 | Gruppe | 10.354 | 1.448 / 145 | +1.303 | 5.856 | 2 / 5 |
| 300 | Fest 0,5 | 10.187 | 1.235 / 99 | +1.136 | 5.858 | 0 / 1 |
| 300 | Kalibriert | 10.268 | 1.334 / 117 | +1.217 | 5.858 | 1 / 2 |
| 400 | Basis | 9.093 | 0 / 0 | 0 | 5.875 | 0 / 0 |
| 400 | Letzter Ausgang | 9.775 | 1.023 / 341 | +682 | 5.834 | 38 / 79 |
| 400 | Fortlaufend | 9.389 | 366 / 70 | +296 | 5.881 | 14 / 8 |
| 400 | Stimmkennung | 10.294 | 1.280 / 79 | +1.201 | 5.875 | 0 / 0 |
| 400 | Gruppe | 10.176 | 1.281 / 198 | +1.083 | 5.872 | 3 / 6 |
| 400 | Fest 0,5 | 10.075 | 1.130 / 148 | +982 | 5.873 | 0 / 2 |
| 400 | Kalibriert | 10.107 | 1.185 / 171 | +1.014 | 5.875 | 2 / 2 |

Bei Versatz 400 verdecken zwei neu richtige alte Antworten die beiden Verluste vollständig. Die Kalibrierung gewinnt gegenüber 0,5 auf neuen Stimmen 81 bzw. 32 Treffer. Sie schickt mehr alte Aufnahmen an Spezialisten. Jeweils 26 gegenüber 5 bzw. 8 bei fester Schwelle und 190 bzw. 187 ohne zusätzliche Schwelle. Die Schwellen liegen zwischen 0 und 0,742 bzw. 0 und 0,820, mit Median 0,223 bzw. 0,283. Bei neun bzw. sechs Köpfen bleibt die Schwelle null. Das Maximum der Reserve ist keine obere Schranke für künftige alte Töne.

**Später verlorene Fähigkeiten.** In beiden Reihen nutzen alle drei Gruppenvarianten in 16 von 20 Linien mindestens zwei Spezialisten. Auf früheren neuen Stimmen gehen gegenüber dem Stand unmittelbar nach dem jeweiligen Lernschritt 52 / 92 richtige Antworten bei der Gruppe, 36 / 58 bei 0,5 und 33 / 69 nach Kalibrierung verloren. Die spätere Konkurrenz bleibt ein eigenes Risiko.

**Fragebilanz.** Von 60 Kandidaten je Reihe wurden 47 bzw. 42 aufgenommen. Die gemeinsamen 582 bzw. 544 Auskünfte enthalten 18 bzw. 40 für verworfene Kandidaten. Höchstens zwölf je Begegnung. Die Basis braucht keine Auskünfte. Ein Fehler oder eine Auskunft kostet im einfachen Vergleich je einen Punkt. Bei vier Zusatzpunkten pro verlorenem alten Treffer kostet die Gruppe 2.392 / 2.520, die feste Schwelle 2.541 / 2.604 und die Kalibrierung 2.464 / 2.570. Die günstigste Gruppe verfehlt schon die BN-Schutzregel. Rechenzeit und Paarung sind im Preis unberücksichtigt.

## Nachvollziehen

Mit den [BN-Voraussetzungen](COURSE11BN.md) und freiem Ausgabepfad im Projektverzeichnis ausführen.

```sh
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -m unittest test_hearing11bo test_expert11bn
python scripts/hearing11bo.py --out tmp/bo/hearing/hearing.json
PYTHONHASHSEED=841 python scripts/hearing11bo.py --out tmp/bo/hearing/repeat.json
cmp tmp/bo/hearing/hearing.json tmp/bo/hearing/repeat.json
```

Lokal mit Python 3.12.16 und NumPy 2.3.5. Ein Vorlauf scheiterte vor der Auswertung am älteren BM-Trainingsbudget von 560 Schritten. Der BN-Ablauf mit 300 Schritten ist übernommen. Beide Kontrollvarianten der jeweils ersten Linie stimmten einschließlich Modellprüfsumme mit der BN-Implementierung überein. Sieben Tests bestanden in 0,227 Sekunden, keine übersprungen. Der erste vollständige Lauf mit zwei Arbeitern dauerte 22,224 Sekunden, die Wiederholung mit zusätzlicher Entnahmeprüfung 22,589 Sekunden. Bytegleiche Berichte. Alle Treffer, Gewinne und Verluste wurden aus den Einzelzeilen nachgerechnet.

Je Lauf 120 isolierte Neustarts der drei Gruppenvarianten mit vollständigem Vergleich der Ausgabewerte, zusätzlich vier BN-Kontrollstarts. Die Zwischenstände ließen sich durch Entfernen der jeweils neuen Köpfe wiederherstellen und alle Köpfe zusammen bis zur Basis entfernen. Im zweiten Lauf wurden außerdem 267 Einzelköpfe samt Basis aus den Modellständen entnommen, eigenständig dekodiert und in umgekehrter Schlüsselreihenfolge wieder eingesetzt. Alle Modellbytes stimmten danach überein. Keine Aussage zu anderen Prozessoren oder zur Reihenfolge beim Lernen.

**Folgerung.** Keine weitere Schwellenwahl auf diesen Prüffällen. Vor einer Übernahme unabhängige Stimmen und echte Paarungen beschaffen. Künftige Prüfungen sollten getrennt erfassen, wann eine andere Zuständigkeit die Antwort ändert und wann dabei ein richtiger Treffer verloren geht.
