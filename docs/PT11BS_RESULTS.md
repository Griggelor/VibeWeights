# PT11BS · Was bringt der Austausch über drei Generationen?

**Die Wahl des Partners hatte einen klaren Nutzen im Labor. Ein übertragbarer Vorteil der gelernten Erfahrung ist offen.** In der dritten Generation erreichte die Population 561 zusätzliche Treffer gegenüber zufälliger Partnerwahl. Gegenüber der festen Fortbildung blieben nur 25 von geforderten 120 zusätzlichen Treffern. Beim Übergang zu einem getrennten Schüler verschwand der kleine Vorsprung, sobald auch seine neuen Übungs- und Prüftöne getrennt waren.

[Versuchsplan und Zusatzkontrolle](PT11BS_PLAN.md) · [Daten](evidence/pt11/exchange11bs/exchange.json) · [Getrennte Blöcke](evidence/pt11/exchange11bs/separate.json) · [Entscheidung](../src/vibeweights/exchange11bs.py) · [Ablauf](../scripts/exchange11bs.py) · [Tests](../tests/test_exchange11bs.py)

## Welche Fähigkeit sich verbessert hat

Die drei Spender lernten unabhängig von einer gemeinsamen Basis. Jeder lieferte pro Generation einen halben und einen vollen Lernschritt. Ein Empfänger verglich die sechs Angebote mit seinen bisherigen Gewichten. Für jede Alternative zählte, wie sich die Leistung auf denselben privaten Kontrollaufgaben änderte. Er durfte bei positivem Saldo höchstens ein Angebot annehmen, auch als Ersatz eines früheren Partners. Mit Erfahrung verrechnete er den aktuellen Gewinn zusätzlich mit dem Mittel früherer Gewinne der jeweiligen Schrittstärke. Negative aktuelle Beiträge bleiben gesperrt. Die getrennte Prüfung wird im Labor simuliert. Die Studien verwenden keine Studio-Freigabe.

| Wahlverfahren | Generation 1 | Generation 2 | Generation 3 | Verlorene alte Treffer am Ende | Richtige Paare am Ende |
|---|---:|---:|---:|---:|---:|
| Mit Erfahrung | 9.903 | 10.593 | 10.878 | 6 | 9.843 |
| Nur aktuelle Prüfung | 9.903 | 10.571 | 10.835 | 5 | 9.768 |
| Immer voller Schritt | 9.901 | 10.572 | 10.853 | 6 | 9.797 |
| Zufälliger Partner | 9.606 | 10.056 | 10.317 | 6 | 8.792 |
| Ohne Austausch | 9.127 | 9.127 | 9.127 | 0 | 6.851 |

Je Generation 12.000 Einzelaufgaben auf drei neuen und 6.000 auf drei alten Stimmen über 20 Aufteilungen. Die Endaufgaben werden in jeder Generation erneut gemessen. Keine Prüfergebnisse gelangen in das Training. Die Lernenden mit Erfahrung nahmen 60 Angebote an. Am Ende waren noch 49 zusätzliche Köpfe aktiv. Gegenüber vollem Schritt kam der gesamte Vorsprung aus drei Aufteilungen (+2, +16 und +7). Die anderen 17 waren gleichauf. Der Zufallsarm durfte nur den gezogenen Partner annehmen, behielt aber die lokale Prüfung. Der Vergleich ohne Austausch friert den Empfänger ein, die Anbieter trainieren in der Messung trotzdem. Er zeigt keine Überlegenheit gegenüber ebenso teurem eigenem Lernen.

Bei 12.000 Paaren mussten jeweils zwei Ziffern verschiedener Stimmen richtig sein. Der beste einzeln verwendete Kopf pro Aufteilung einschließlich Basis und der letzten drei vollen Anbieterstände erreichte in Summe 8.682. Die Gruppe übertraf diesen Wert um 1.161 Paare. Eingaben nach Ziffern geordnet und um 37 Stellen versetzt. Die Ziffern sind dadurch stets verschieden. Es gibt keine gemeinsame Herleitung und keine Verschmelzung zu einem generativen Modell. Die Prüfung umfasst die aktiven Ausgänge und letzten vollen Anbieter, keine nachträgliche Suche über alle früheren Zwischenstände.

## Hält die Vererbung einem strengeren Vergleich stand?

Die übertragenen 56 Byte enthalten zwei kumulierte Wirkungen, die Zahl der Beobachtungen pro Stärke und eine Formathülle. Weder Beispiele noch Spendergewichte gelangen über diesen Kanal zum neuen Schüler. In der ersten Reihe wurden die 120 privaten neuen Kontrollaufgaben jeder Generation von Vorgänger und Nachfolger wiederverwendet. Eine Gegenprüfung deckte diese Einschränkung und die Vermischung von mitgebrachtem und später selbst aufgebautem Wissen auf.

| Nachfolger in Generation 3 | Mit Startwissen | Identischer Algorithmus mit leerem Start | Nur aktuelle Prüfung |
|---|---:|---:|---:|
| Neue Gründung, gleiche neuen Kontrolltöne | 10.874 | 10.837 | 10.816 |
| Getrennte Lern- und Kontrollblöcke | 10.752 | 10.753 | 10.732 |

In der ersten Reihe trugen zwei Linien +15 und +22 bei. In der Zusatzprobe gab es 19 Gleichstände und einen Verlust. Die Zusatzprobe trennt alle Lehr- und Kontrolltöne der neuen Stimmen zwischen den Lernenden und auch die alten privaten Kontrollen. Die Lernmenge sinkt dabei gleichzeitig. Der Effekt der Überschneidung allein ist daher unbestimmt. Gleiche sechs Personen, alte Gründungsaufnahmen und Endprüfung. Keine unabhängige Bestätigung für die Vererbung einer besseren Lernstrategie. Der erste Vergleich und die Zusatzkontrolle bleiben getrennt.

## Aufwand und Grenzen

Pro Linie und Generation 31.392 angebotene Byte und höchstens eine übernommene Kapsel mit 5.232 Byte. Aktiver VWP2-Stand 23.152 Byte plus 5.164 je Kopf. Alle sechs Kandidaten und der laufende Empfänger werden auf 135 eigenen Beispielen bewertet, in der Zusatzprobe auf 75. In der normalen Reihe haben die Anbieter je 60 neue beschriftete Töne pro Generation, in der Zusatzprobe 30. Das Verfahren ist nur bei fester Verfügbarkeit dieser simulierten Rückmeldungen untersucht. Der ungenutzte Austausch könnte in der Praxis entfallen. Kein allgemeiner Effizienznachweis.

Median über 60 Schritte der Hauptreihe rund 40,34 ms Anbieter-CPU und 11,20 ms Empfänger-CPU für die Auswahl mit Erfahrung. Davon getrennt sind Gründung, Endprüfung und Neustart. Alle 160 abschließenden Inferenzneustarts der Hauptreihe und 80 der getrennten Reihe mit identischen Wahrscheinlichkeiten. Während der Gegenprüfung ließ sich die Reihenfolge der Platzeinträge vertauschen. Die Übergabe bindet jetzt diese Reihenfolge, die Gewichte und den Erfahrungsstand gemeinsam an eine Prüfsumme. Die Angebotsreihenfolge kommt weiter von der kontrollierten Versuchsanordnung. Keine Authentisierung fremder Partner. Nach der Korrektur gleiche Entscheidungen und Modellprüfsummen in allen ursprünglichen Armen.

Der Projektinitiator legte das Ziel der evolutionären Weitergabe fest. Die Schritte, Anbieterzahl, Form des Erfahrungswerts und Kostenprüfung sind von ChatGPT programmierte Versuchsbedingungen. Gelernt wurden die Ausgänge, Zugangssignale und Wirkungswerte. Die Population hat kein eigenes Lernverfahren erfunden. Ein unabhängiger Nachfolger mit neuen Aufgabenfamilien und unverändertem Budget bleibt der nächste Nachweis.

## Nachbau

Mit [AY-Material und den Umgebungsvariablen](COURSE11BP.md) in einem frischen Ausgabeverzeichnis.

```bash
python scripts/exchange11bs.py --out tmp/bs/exchange.json
python scripts/exchange11bs.py --separate --out tmp/bs/separate.json
python -m unittest discover -s tests -p test_exchange11bs.py
```
