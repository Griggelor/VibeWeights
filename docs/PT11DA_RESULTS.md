# PT11DA · Acht gezielte Nachfragen

[Festlegung](PT11DA_PLAN.md) · [Neue Wortliste](../scripts/unseen11da.py) · [Code](../src/vibeweights/risk11da.py) · [Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/52111146323) · [Messdaten](evidence/pt11/context11cy/risk.json)

**Die neue Auswahl wird nicht zum Standard.** Sie untersucht exakt 614.656 Fragesätze mit zwei Nachfragen für jedes der vier Themen. Sie minimiert den erwarteten Schaden unter den angenommenen Fehlerwahrscheinlichkeiten. Auf der neuen Liste fand sie mit acht simulierten Auskünften nur eine erforderliche Korrektur. Das bisherige Verfahren nach kleinstem Abstand zur Entscheidungsgrenze erreichte mit demselben Budget alle zwingenden Schlüsse ohne unbegründete Aussagen.

| Verfahren auf der neuen Liste | Treffer von 768 | Verpasst | Unbegründet von 2.304 | Schaden |
|---|---:|---:|---:|---:|
| Unverändert | 674 | 94 | 94 | 470 |
| Gewählte Wörter zurückhalten | 274 | 494 | 14 | 550 |
| Exakter Erwartungswert bei Zufall | 697,125 | 70,875 | 70,875 | 354,375 |
| Auswahl nach Folgeschaden | 696 | 72 | 24 | 168 |
| Deren erste Auskunft absichtlich falsch | 628 | 140 | 44 | 316 |
| Bisherige Auswahl CW | 768 | 0 | 0 | 0 |

Jede unbegründete Aussage zählt vierfach. Die Auswahl nach Schaden verfehlte den vorher festgelegten Vergleich trotz Verbesserung gegenüber dem Ausgangspunkt. Auf der älteren Liste CV lag sie mit CW gleichauf bei 920, auf CW erreichte sie 864 gegenüber 1.074. Die Methoden sind damit abhängig von der Wortauswahl. Der Erfolg von CW auf der neuen Liste begründet keine allgemeine Überlegenheit.

Alle 32 neuen Wörter sind verschieden von 120 bisherigen Wörtern. Verwandte Formen wurden bewusst einbezogen. Die acht Fragen betrafen 16 verschiedene Kombinationen aus Token und Kopf. Drei kamen auch im Unterricht, zwei bei ungefragten Wörtern derselben Liste vor. Die geschützte Revision erreichte auf jeder Liste dieselben Wortentscheidungen wie die Einzelausnahmen und bewahrte die 32 Lehrwörter. Sie schützt hier nicht alle früheren Listen gleichzeitig. Die bisherige Version blieb im Speicher und auf der Platte unverändert. Entzug bedeutet hier Weiterverwendung der Elternversion. Es wurde keine dauerhafte Revision ausgerollt.

Die Auskünfte stammen aus den vorgegebenen Polen. Die 3.072 Aufträge je Liste sind abhängige Kombinationen. Keine unabhängigen Quellen und keine realen Schadenskosten. Eine zweite Rechnung prüfte auf synthetischen Beispielen die Auswahllogik und den Zufallserwartungswert durch vollständige Aufzählung. Der Neustart reproduzierte alle drei Studien aus den abgelösten CT-Gewichten.
