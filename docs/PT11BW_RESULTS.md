# PT11BW · Wer übernimmt nach einem Veto?

**Ein zweiter geeigneter Kopf kann besser sein als der direkte Rückfall zur Basis.** Der geschützte Verbund bewahrte in den beiden Versuchsreihen 93,2 % und 93,3 % des BO-Zugewinns. Bei unbekannter Stimme B gingen nach dem Wechsel auf A2 sieben beziehungsweise zwei frühere Treffer verloren. BO verlor 144 beziehungsweise 63. Beide Reihen erfüllen die vorab gesetzten Kriterien. BO bleibt nach dem vollständigen Lernen auf den drei bekannten Stimmen insgesamt treffsicherer und ist schneller.

[Vorabplan](PT11BW_PLAN.md) · [Daten](evidence/pt11/team11bw/team.json) · [Inferenz](../src/vibeweights/team11bw.py) · [Ablauf](../scripts/team11bw.py) · [Tests](../tests/test_team11bw.py) · [Nachbau](COURSE11BP.md)

## Gleiche Ausgänge, unterschiedliche Zuständigkeit

Der Empfänger benutzt die identische, eingefrorene Basis. Jede Stimme hat einen Ausgang, eine lineare Zuständigkeit und optional eine zusätzliche Prüfung aus [BV](PT11BV_RESULTS.md). Ein Kopf kommt nur bei positivem ursprünglichem Signal und bestandener eigener Prüfung infrage. Der höchste verbleibende Wert entscheidet. Gibt es keinen geeigneten Spezialisten, gilt die Basis. Die Alternative mit unmittelbarem Rückfall betrachtet nur den ursprünglichen Gewinner. BO bezeichnet hier die unveränderte Auswahl aus der bestehenden Population. Für alle Arme wurden dieselben lokal beschrifteten Ziffernaufnahmen verwendet. Die absolute Leistung ist daher getrennt vom BP-Versuch mit Bildurteilen zu lesen.

| Entscheidung | Verluste auf unbekanntem B nach A2, Reihe 27780 / 77780 | Richtige nach Lernen von B, nur neue Stimmen | Verluste auf Gründerstimmen |
|---|---:|---:|---:|
| Eingefrorene Basis | 0 / 0 | 9.094 / 9.092 | 0 / 0 |
| BO ohne Zusatzprüfung | 144 / 63 | 10.868 / 10.830 | 2 / 2 |
| Einfache Zusatzschwelle pro Kopf | 64 / 32 | 10.699 / 10.702 | 1 / 1 |
| Distanzprüfung nur am ersten Gewinner | 7 / 2 | 10.709 / 10.666 | 1 / 1 |
| **Nächster geeigneter Kopf** | **7 / 2** | **10.747 / 10.713** | **1 / 1** |

Pro Reihe 20 Aufteilungen, 4.000 Wertungen auf B vor dessen Aufnahme, anschließend 12.000 Wertungen auf den drei neuen und 6.000 auf den alten Stimmen. Bruttoverluste gegen den Gründer. B wird in beiden Phasen auf denselben Aufgaben gemessen. Keine B-Prüfantwort dient dem Aufbau des B-Kopfs. Vor A2 waren es beim geschützten Verbund sieben und drei verlorene B-Treffer. Die Schutzeigenschaft bestand also schon mit A1. Die Mehrleistung lässt sich nicht allein dem Update zuschreiben.

- Bei 294 und 297 Umleitungen über beide Arten von Stimmen wurden gegenüber sofortigem Rückfall 41 und 49 Fehler korrigiert, zugleich drei und zwei richtige Antworten verschlechtert. Netto +38 und +47.
- Gegenüber der einfachen Zusatzschwelle bringt die Auswahl insgesamt +48 und +12. Gegenüber BO ohne Zusatzschutz kostet sie netto 120 und 117 richtige Antworten im Endverbund. Ein Vergleich allein nach dem letzten Stand würde den Schutzbedarf vor Aufnahme von B übersehen.
- Die acht BV-Vergleiche betrafen jeweils einen einzelnen Kopf nach innerer Veränderung. BW prüft drei Köpfe **auf gleicher Basis**. Ob mehrere auseinanderentwickelte Köpfe gemeinsam bestehen, bleibt offen.

## Rücknahme und Kosten

Der lokale Verbund speichert zu jedem aktiven Ausgang die an seine genaue Einzelrevision gebundene Prüfung. Weder ein abweichender Vorgänger noch eine fehlende oder beschädigte Prüfung werden akzeptiert. Auf den Versuchskopien wurde der Wechsel erzwungen. Nach dem Neustart wurde nur A2 samt Prüfung durch A1 und dessen Prüfung ersetzt. Sowohl im Schwellen- als auch im Distanzverfahren entsprach das Ergebnis für alle 40 Linien bytegenau dem unabhängigen Aufbau A1+C+B. Dieses Format ist ein Forschungsstand. Die gemeinsame Aufnahmeentscheidung im BP-Journal und dauerhafte Speicherung der Zusatzprüfung in einer einzigen Transaktion sind noch nicht integriert.

Im ersten Lauf deckte der isolierte Prozess die drei Zusatzvarianten ab. Nach unabhängiger Prüfung wurden auch die beiden Referenzen einbezogen und für die Rücknahme genau die übergebenen Bytes verwendet. Alle fünf Arme reproduzierten in 40 neuen Prozessen sämtliche Wahrscheinlichkeiten und Besitzer. Die übrigen Messwerte einschließlich Modellprüfsummen blieben gleich. Eine separate Gegenrechnung für zwei Linien verglich 7.200 Entscheidungen und Ziffern. Kein Unterschied. Der vollständige Lauf dauerte 41,20 s.

| Messgröße | BO | Einfache Zusatzschwelle | Distanz mit direktem Rückfall | Distanz mit nächstem Kopf |
|---|---:|---:|---:|---:|
| Modellbytes | 38.644 | 38.819 | 50.159 | 50.159 |
| Median Prozess-CPU pro 900 Fälle, Reihe 27780 | 3,93 ms | 20,16 ms | 27,43 ms | 21,98 ms |
| Median Prozess-CPU pro 900 Fälle, Reihe 77780 | 3,66 ms | 18,89 ms | 26,15 ms | 22,60 ms |

Die Referenzimplementierung berechnet getrennte Basis- und Einzelausgaben für die Kandidaten, teils mehrfach. Die Zahlen enthalten die Vorhersage, ohne Laden und Prozessstart. Für den zusätzlichen Schutz fallen außerdem je Stimme 40 getrennte Kalibriertöne an. Der Aufwand ist nur für diese CPU und die gewählte Stapelgröße gemessen. Als Nächstes sollen die Zulässigkeiten vor der Ausgabe bestimmt und die gemeinsame innere Darstellung nur einmal berechnet werden. Vor einer Übernahme müssen die Besitzer, Vorhersagen und Rücknahmen der Referenz erhalten bleiben. Externe Fähigkeiten, neue Personen und generative Kombinationen wurden hier nicht geprüft.
