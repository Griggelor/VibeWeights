# PT11BV · Getrennte Kalibrierung schützt fremde Stimmen

**Alle acht Entwicklungsvergleiche halten die vorab gesetzten Nutzen- und Verlustgrenzen ein.** Die Zusatzentscheidung erhält 88,3–91,5 % des Nettozuwachses und verliert pro Vergleich 1–12 vorher richtige Antworten auf den zwei weiteren Stimmen. Gegen die einfachere Grenzverschiebung besteht der strengere Vergleich sechsmal. Stufe 2 insgesamt bleibt offen. Der Zugangsschutz alleine macht übertragenes Wissen noch nicht besser oder günstiger als lokales Lernen.

[Vorabplan](PT11BV_PLAN.md) · [Messdaten](evidence/pt11/calibrate11bv/calibration.json) · [Versuch](../scripts/calibrate11bv.py) · [Tests](../tests/test_calibrate11bv.py) · [Nachbau](COURSE11BP.md)

## Wirkung des Eingriffs

Die drei Zusatzprüfungen erhielten je 40 Aufnahmen aus einem getrennten Block der Zielstimme. Die Indizes 20, 23, 26 und 29 wurden vor dem Lauf gleichmäßig über den Block verteilt gewählt. Sie ersetzen die Kalibrierung auf 16–19, die bereits zur Bildung der BO-Grenze dienten. Alle Gewichte des Hörers, Ausgänge und BO-Signale bleiben gleich. Geändert wird das Material für die Zusatzschwelle. Die Grenzwerte werden wie in BT und BU nach demselben Perzentil bestimmt. Die vollständig angepasste Variante verwendet die vorab halbierten Korrelationen aus BU.

In jeder Zelle steht der Nettozuwachs auf der Zielstimme über den eingefrorenen Empfänger, gefolgt von den Bruttoverlusten auf den zwei weiteren Stimmen. Die acht Zeilen verwenden je 20 überlappende Aufteilungen mit 4.000 Ziel- und 8.000 weiteren Prüfungen. Auf 6.000 alten Prüfungen verlor BV je Zeile höchstens zwei Treffer.

| Reihe | Schritte | BO | BU | BV | Einfache Schwelle mit getrenntem Block | Erhalt BV |
|---|---:|---:|---:|---:|---:|---:|
| 27780 | 6 | 657 / 101 | 479 / 3 | 580 / 12 | 592 / 55 | 88,3 % |
| 27780 | 60 | 576 / 78 | 433 / 0 | 513 / 4 | 528 / 42 | 89,1 % |
| 47780 | 6 | 624 / 87 | 453 / 5 | 566 / 7 | 570 / 48 | 90,7 % |
| 47780 | 60 | 539 / 68 | 399 / 2 | 485 / 4 | 494 / 35 | 90,0 % |
| 57780 | 6 | 544 / 117 | 430 / 2 | 486 / 5 | 478 / 41 | 89,3 % |
| 57780 | 60 | 472 / 121 | 377 / 1 | 424 / 2 | 427 / 46 | 89,8 % |
| 67780 | 6 | 685 / 58 | 506 / 0 | 625 / 1 | 619 / 18 | 91,2 % |
| 67780 | 60 | 566 / 64 | 422 / 0 | 518 / 2 | 524 / 19 | 91,5 % |

Die einfache Schwelle erreicht mehr Zieltreffer in sechs Zeilen. In vier davon verletzt sie gleichzeitig die Schutzgrenze von 40. In Reihe 47780 und 67780 bei 60 Schritten bleiben ihr neun und sechs zusätzliche Zieltreffer bei 31 bzw. 17 zusätzlichen Verlusten auf weiteren Stimmen. Eine automatische Wahl zwischen diesen Varianten ist aus den Ergebnissen nicht abzuleiten. Der Vorabvergleich verlangt den höheren oder gleichen Nettozuwachs bei weniger Verlusten, falls beide Kandidaten bestehen. Die Diagonalvariante erfüllt nur drei von acht Ziel- und Schutzprüfungen.

## Was offen bleibt

Mit dem getrennten Block ändert sich sowohl die Lage der Beispiele in der Aufnahmeserie als auch ihre vorherige Nutzung. Welche dieser Ursachen überwiegt, ist offen. Die ursprüngliche Gruppierung nach Stimme wird beim Aufbau vorausgesetzt. Den 40 Aufnahmen müssen bei der Kalibrierung keine Ziffernlabels mitgegeben werden. Die Auswahl der vier Aufnahmen je Klasse stammt aus der Versuchsanordnung. Der Empfänger erhält bei der Endprüfung keine Stimmenkennung.

Das Material kostet einmalig weitere 153.600 Byte FP64. Der aktive Zusatz bleibt 3.821 Byte über der VWP2-Datei mit 28.316 Byte. Anpassung im Median 4,05 ms Prozess-CPU, Inferenz mit vollständigem Schutz 6,91 ms pro 900 Fälle. Die Ausführung umfasst 160 neue Vergleiche und 40 zusätzliche BU-Referenzen mit isolierten Neustarts. Auf allen 200 Linien wurden fünf Vorhersagepfade in getrennten Prozessen gegen den Elternprozess geprüft. 108,35 s Gesamtlauf. Der Filter berechnet bei Bedarf die Basis erneut. Kein Nachweis einer Beschleunigung.

Der erste Lauf scheiterte vor Ausgabe an der Gegenprüfung einer aus JSON gelesenen Liste gegen ein gleiches Python-Tupel. Die Regression verwendet jetzt beide Darstellungen, vergleicht die Reihenfolge vollständig und verwirft veränderte Stimmen. Anschließend wurde die ganze Reihe wiederholt. Alle unveränderten Basen und BO-Ausgänge stimmen in Gewichtshash, Größe und Messwerten überein.

Die sechs Personen sind aus früheren Versuchen bekannt. Keine natürliche Bild-Ton-Zuordnung, keine unabhängigen neuen Stimmen und keine allgemeine Freigabe. Der [Folgeversuch BW](PT11BW_RESULTS.md) bindet das Verfahren bei gleicher Basis an die einzelnen Revisionen im Verbund. Der Vergleich mit lokal nachlernenden Kontrollen bei unterschiedlicher Basis und gleichem Schutz bleibt offen. Den Vergleich auf neuen Personen gesondert absichern.
