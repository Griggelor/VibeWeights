# PT11BF1 · Drei Fächer auf eingefrorener BB-Basis

**Keine Übernahme.** Die Addition bewahrt im Pilotversuch mehr frühe Treffer als sequenzielles Training, erreicht aber in Summe genau gleich viele korrekte Endausgaben. Weder Mittelung noch Addition erfüllen das [Vorabkriterium](RETENTION11BF_PLAN.md) für mehr richtige Antworten bei jedem Start und jeder Reihenfolge.

| Arm | Richtige Endausgaben | Verlorene BB-Treffer | Verlorene Treffer seit jeweiligem Fachabschluss | Unverändert ausgegebene Rechenwerte |
|---|---:|---:|---:|---:|
| BB ohne Adapter | 759 | 0 | entfällt | 1056 |
| Gemeinsam verschränkt | 783 | 3 | entfällt | 1062 |
| Sequenziell | 786 | 1 | 8 | 1060 |
| Separate Experten, Wahrscheinlichkeitsmittel | 768 | 0 | 10 | 1056 |
| Matrixmittel | 768 | 0 | 10 | 1056 |
| Matrixsumme | 786 | 0 | 4 | 1062 |

Pro Arm 1152 Wertungen. Die vier Starts verwenden je 96 Prüfungen in drei Reihenfolgen erneut. Das sind keine 1152 unabhängigen Aufgaben. Der letzte Verlustvergleich umfasst nur die beiden früher abgeschlossenen Fächer. Beim verschränkten Training schließen alle Fächer im letzten Abschnitt ab. Nicht mitgerechnet sind dort fehlende Zwischenvergleiche. Eine korrekt gerenderte Zahl kann vom falschen Experten stammen. Auf Routen ohne Rechenwert fehlt der Ausgabenachweis. Die direkt aufgerufenen zwölf Experten lösen alle Prüfungen in der Toleranz, ihre Gewichte bleiben eingefroren.

Der Unterschied zwischen Erhalt des Elternstands und Erhalt des Neuerwerbs zeigt sich bei Start 12103 und Reihenfolge 1, 2, 0. Die Matrixsumme verliert keinen BB-Treffer, aber drei seit dem jeweiligen Fachabschluss erreichte Treffer. Die Zahl der korrekten Endausgaben beträgt 65 von 96, gegenüber 61 bei BB. Der einzelne Befund erlaubt keine Verallgemeinerung.

## Nachbau und Grenzen

```bash
PYTHONPATH=src:scripts OPENBLAS_NUM_THREADS=1 python scripts/study11bf.py
PYTHONPATH=src:scripts OPENBLAS_NUM_THREADS=1 python -m unittest discover -s tests -p test_retention11bf.py -v
```

Der lokale CPU-Lauf dauerte 7,67 s einschließlich Prozessstart. Sechs unabhängige Testfälle im selben Arbeitspaket bestanden in 2,13 s, darunter eine dichte Referenzrechnung zur Rangprojektion und ein Gegenbeispiel zur Gleichsetzung von Wahrscheinlichkeits- und Matrixmittel. Die Endkandidaten liefen aus den gespeicherten Faktoren in einem isolierten Prozess ohne NumPy oder Sollwerte. Vergleich mit der dichten Rechnung für alle erzwungenen Routen und deren Werte einschließlich Entzug und Wiederherstellung. Die JSON-Ausgabe wurde im Prüfprozess bewertet. Kein Studio-Test dieses Versuchs.

Der gemeinsame Adapter und beide Matrixkombinationen erreichen Rang 12, die drei Einzeladapter jeweils Rang 4. Pro Endmodell 9600 Byte reine Faktorwerte, ohne Objektverwaltung und gemeinsame Basis. Je Start tatsächlich 672 Updates durch Wiederverwendung der Fachkopien für alle Ordnungen und Kombinationen. Die Effekte gelten für beaufsichtigte Auswahl unter 50 Routen auf synthetischen BD-Fragetypen. Die Namen der Fächer bezeichnen disjunkte Gruppen vorhandener Messungen. Kein Nachweis neuer Rechenkompetenz, autonomer Fachbildung oder gleicher Laufzeit der Verfahren.
