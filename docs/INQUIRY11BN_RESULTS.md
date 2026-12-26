# PT11BN · Was bringen zwölf Rückfragen?

**Die Auswahl findet mehr falsche Bildvoten, schützt aber die vertrauten Stimmen nicht ausreichend.** Gegenüber Zufallsfragen sinkt die Zahl geschädigter Ziffern bei der leichteren Störung von 17 auf 3 und bei der stärkeren von 30 auf 17. Gegenüber dem bisherigen Paarwächter gehen 55 und 77 zusätzliche richtige Antworten auf vertrauten Stimmen verloren. Damit ist das [vorab festgelegte Ziel](INQUIRY11BN_PLAN.md) verfehlt. Das Verfahren bleibt ein Laborversuch.

Je Stärke gibt es 270 Versuche mit jeweils zwei betroffenen Ziffern. Als geschädigt zählt jede dieser 540 Einzelklassen, wenn nach dem Lernen weniger ihrer 20 neuen Prüfaufnahmen stimmen als zuvor. „Alt“ umfasst 500 Prüfaufnahmen der fünf vertrauten Stimmen pro Versuch. Gewinne und Verluste stehen getrennt, jeweils relativ zum Modell vor der Anpassung. Dieselben Prüfaufnahmen kommen in mehreren Versuchen vor.

| Tausch | Verfahren | Fragen | Bildvotum falsch | Schritte | Neu gewonnen / verloren | Klassen geschädigt neu / alt | Alt gewonnen / verloren |
|---|---|---:|---:|---:|---:|---:|---:|
| 20 % | BM-Wächter | 0 | – | 152 | 3013 / 108 | 21 / 61 | 245 / 315 |
| 20 % | BM mit Unterdrückung | 0 | – | 181 | 4118 / 87 | 15 / 68 | 302 / 453 |
| 20 % | Zufall | 3156 | 831 | 160 | 3138 / 107 | 17 / 62 | 252 / 320 |
| 20 % | Gezielt | 3156 | 2346 | 172 | 3746 / 66 | 3 / 54 | 298 / 370 |
| 40 % | BM-Wächter | 0 | – | 127 | 2376 / 108 | 32 / 58 | 215 / 265 |
| 40 % | BM mit Unterdrückung | 0 | – | 158 | 3451 / 96 | 24 / 60 | 291 / 371 |
| 40 % | Zufall | 3048 | 1202 | 136 | 2563 / 106 | 30 / 63 | 233 / 284 |
| 40 % | Gezielt | 3048 | 2844 | 157 | 3283 / 95 | 17 / 54 | 268 / 342 |

Die Prozentangaben beziehen sich auf die kleinere Belegung des jeweiligen Ziffernpaares je Teilmenge. Tatsächlich wechselten 8 bis 12 bzw. 16 bis 24 der 300 Bilder. „Bildvotum falsch“ bedeutet, dass die vermutete Bildziffer von der gesprochenen Ziffer abwich. Das kann auch ein Lesefehler sein. Ein korrigiertes Votum kann vor der Auskunft zu unsicher für das Lernen gewesen sein.

**Kosten und Grenzen.** Der Paarwächter sperrte vorab 7 bzw. 16 Versuche. Jede andere Runde kostete zwölf simulierte Auskünfte. Von den gezielten Fragen betrafen 1060 bzw. 1016 die Auswahl der Schrittweite. Insgesamt 1092 bzw. 1164 Auskünfte entfielen auf Runden ohne Modelländerung. Bei der fünften neuen Stimme führten selbst 526 von 528 korrigierte Bildvoten unter der stärkeren Störung zu keinem Lernschritt. Die Messung erfasst weder reale Antwortzeit noch fehlerhafte Auskünfte. Es gibt je Fall eine feste Zufallsziehung. Echte synchron beobachtete Bilder und Töne fehlen.

**Ohne Tausch** gewann der gezielt fragende Schüler netto 90 richtige Antworten auf 1200 neuen Aufnahmen, pro Stimme +29, +19, +29, +13, 0 und 0. Für 72 Auskünfte fand er acht falsche Bildvoten. Zufall und Wächter erzielten jeweils +89. Alle drei verloren neun alte Antworten und gewannen sieben hinzu. Die Unterdrückung erreichte +112 bei 13 alten Verlusten und sieben Gewinnen. Die nächste Prüfung sollte klären, ob sich vor der Anfrage erkennen lässt, welche Lektionen eine Änderung erlauben, und ob eine strengere Prüfung der alten Stimmen die Zusatzverluste verhindert.

## Nachbau und Kontrolle

Ab Projektwurzel mit [BM-Daten und Pocket](COURSE11BM.md), Python 3.12.16 und NumPy 2.3.5. Die beiden BM-Befehle nur für noch nicht erzeugte Eingaben ausführen. Für wiederholte Läufe einen frischen Pfad mit `--out` angeben.

```bash
export PYTHONPATH=src:scripts OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python scripts/pocket11bm.py --data data --out tmp/bm/pocket --examples
python scripts/voices11bm.py
python -m unittest discover -s tests -p test_inquiry11bn.py -v
python scripts/inquiry11bn.py
```

Die Datei `tmp/bn/inquiry.json` enthält 2184 Zeilen mit der Spaltenfolge aus `columns`. Die beiden Ziffern i und j sind ohne Tausch −1. Die letzten fünf Verlustzähler vor den Unsicherheitswerten folgen der Stimmenreihenfolge aus BM ohne die jeweils neue Stimme. Die Unsicherheitsschwelle beträgt 0,9 für alle 700 Prüfaufnahmen zusammen. Sechs isolierte Prozesse luden pro Stimme je ein Ausgangsmodell und 364 Versuchsergebnisse neu. Sämtliche 2190 Vorhersagematrizen stimmten vor und nach dem Laden exakt überein. Je Prozess wurden nur die beiden BM-Pythonmodule, Gewichtsdatei und Testeingaben bereitgestellt. Kein Persönlichkeitsprofil, keine Auskunft und kein Bildsensor waren beim erneuten Hören nötig.

Alle fünf eigenen Tests bestanden, einschließlich der Gegenprobe mit abweichender Auskunft und des Nullbudgets mit aktivem BM-Lernschritt. Beim Aufbau dieses Tests blockierte zuerst der BM-Wächter, weil die synthetische Stimme eine ganze Klasse verwechselte. Der Test variiert deshalb jede zweite Aufnahme dieser Klasse und prüft das vollständige Veto separat. Zwei vollständige Läufe (38,95 und 32,72 Sekunden, zweiter mit `PYTHONHASHSEED=123` und zusätzlicher Kontrolle auf doppelte Versuche) ergaben bytegleiche JSON-Dateien.
