# PT11BU · Weniger empfindliche Stimmerkennung

**Die abgeschwächten Korrelationen verbessern den Zielgewinn gegenüber dem vollständigen BT-Filter. Alle sechs Vergleiche bleiben unter 80 %.** Dieser Befund führte zum [getrennten Kalibrierblock in BV](PT11BV_RESULTS.md). Der Grenzwert blieb dabei bestehen.

[Vorabplan](PT11BU_PLAN.md) · [Messdaten](evidence/pt11/shrink11bu/shrink.json) · [Versuch](../scripts/shrink11bu.py) · [Kontrolltests](../tests/test_shrink11bu.py)

Die geschätzten Kovarianzen zwischen verschiedenen Merkmalen erhalten halbes Gewicht. Jede einzelne Varianz bleibt erhalten. Das stabilisiert die Distanzberechnung gegenüber schwach belegten Richtungen. Die Anpassung verwendet wie BT 160 Lern- und 40 Kalibriertöne. Die alte BO-Grenze hatte alle 200 Merkmale schon gesehen. Es wurden weder zusätzliche Daten noch andere Perzentile verwendet.

| Reihe | Schritte | BO-Gewinn | Gewinn BU | Anteil | Verluste alt / weitere |
|---|---:|---:|---:|---:|---:|
| 27780 | 6 | 657 | 479 | 72,9 % | 1 / 3 |
| 27780 | 60 | 576 | 433 | 75,2 % | 1 / 0 |
| 47780 | 6 | 624 | 453 | 72,6 % | 0 / 5 |
| 47780 | 60 | 539 | 399 | 74,0 % | 0 / 2 |
| 57780 | 6 | 544 | 430 | 79,0 % | 2 / 2 |
| 57780 | 60 | 472 | 377 | 79,9 % | 2 / 1 |

Positive und negative Änderungen sind im JSON für alle fünf Arme getrennt. Der volle Modus enthält hier die abgeschwächten Korrelationen. Die ursprüngliche BT-Variante erreichte in den ersten vier Zellen 393, 367, 369 und 327 zusätzliche Treffer. Alle unbehandelten Kontrollen, Größen und Modellprüfsummen dieser vier Zellen stimmten mit BT überein. Je Zelle 4.000 Ziel-, 6.000 Alt- und 8.000 weitere Prüfungen. Die letzte Zelle verfehlt das Kriterium um einen Treffer. Keine Aufrundung und keine Optimierung auf diese Differenz.

Zusatzgewicht 3.821 Byte. Einmalige Anpassung im Median 3,57 ms Prozess-CPU, Vorhersage für 900 Fälle 6,09 ms. 120 isolierte Neustarts mit exakt übereinstimmenden Entscheidungen und Wahrscheinlichkeiten. Gesamtlauf 58,55 s. Die Wirkungs- und Kostenbeschränkungen aus [BT](PT11BT_RESULTS.md) gelten weiterhin. [Nachbau](COURSE11BP.md) mit `python scripts/shrink11bu.py --out tmp/bu/shrink.json` bei vorhandener BT-Referenz.
