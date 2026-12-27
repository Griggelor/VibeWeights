# PT11EV bis EV3 · Lohnende Fragen bei unzuverlässigem Unterricht

[EV-Plan](PT11EV_PLAN.md) · [EV2-Plan](PT11EV2_PLAN.md) · [EV3-Plan](PT11EV3_PLAN.md) · [Auswahl](../src/vibeweights/value11ev.py) · [Unterricht](../scripts/value11ev.py) · [Qualitätswechsel](../scripts/restore11ev2.py) · [Unabhängige Rechnung](../scripts/counter11ev.py) · [Nachbau](COURSE11EV.md)

**Entscheidung.** Die nachträglich berichtigte Erfahrung mit Lehrenden hilft bei der Fragewahl. Die genauere Optimierung der geschätzten Werte brachte keinen messbaren Vorsprung. Bei wechselnder Qualität kann die eigene Auswahl eine inzwischen gute Quelle dauerhaft ausschließen. Keine der getesteten Varianten eignet sich als alleinige Entscheidungsregel. Ein Einbruch beider Quellen ist das wichtigste Gegenbeispiel.

## EV · Was weiß der Lernende?

Vier bekannte Welten, je zwei neue Zuordnungen pro Runde. Pro Angebot sind Thema, Anfrageart, offene Nachfrage, Lehrerkennung und Preis sichtbar. Die richtige Zuordnung und Zuverlässigkeit sind verborgen. 16 Starts 120–135, 20 Runden zu sechs Einheiten. Die Preise eins bis vier sind dimensionslose Versuchskosten. Je Start ist eine zufällig gewählte Quelle mit Wahrscheinlichkeit 1/32 falsch, die andere mit 3/8. Die vierte Kontrollgruppe hat zwei stets korrekte Quellen. Für jede gekaufte Zuordnung wird die wirkliche, gegebenenfalls falsche Auskunft als Unterricht im EL-Rat gebucht. Das ursprüngliche Wissen umfasst vier Anker.

Nach der Wahl werden 32 Anwendungen je Runde einschließlich offener Fragen sichtbar. 25 Prozent der Bewertungen entfallen zufällig. Bei einem weiteren Achtel aller Käufe mit Verwendung erscheint die erste Bewertung vertauscht und wird zwei Runden später berichtigt. Eine Zuordnung gibt höchstens eine Stimme, unabhängig von der Anzahl ihrer Anwendungen. Eine Korrektur ersetzt das frühere Urteil. Bei null Nutzungen gibt es keine Stimme. Zum Halbzeitpunkt werden Rat, Nachfrage und Bewertung aus ihren Bytes rekonstruiert.

Für die folgenden zehn Runden entstehen separat je 32 neue Prüfungen. Die Prüfung rekonstruiert den Kaufverlauf ohne Prüfzugriff, prüft die Modellfolge und ruft danach die passende Rolle ab. Die Prüfung verwendet neue Anfragen zu den jeweiligen Zuordnungen derselben Runde. Erst [EZ](PT11EZ_RESULTS.md) untersucht die spätere Wiederverwendung des gesamten erlernten Bestands. Die numerische Ereignisprüfung läuft für den jeweils ersten Start. Pro korrekter Anwendung gibt es einen Punkt, pro falscher vier Punkte Abzug und bei Enthaltung null. Die absolute Punktzahl ist mit dem fehlerfreien Unterricht in ET nicht vergleichbar.

## EV · Abrechnung über je 320 Prüfungen

Die gemeinsame Schätzung multipliziert die ET-Themenwahrscheinlichkeit mit dem geglätteten Anteil der Anfrageart und dem erwarteten Ertrag. Jüngere Nutzung der Anfrageart wiegt je Runde doppelt so viel wie die vorherige. Bei b beanstandeten und g bestätigten Zuordnungen schätzt das Verfahren die Fehlerwahrscheinlichkeit als (b + 0,5) / (b + g + 5). Unter der gewählten Bewertung ist der erwartete Ertrag eins abzüglich des Fünffachen dieses Risikos. Das Verfahren kann Mittel übrig lassen. Die Optimierung betrachtet ganze Fragen und alle erreichbaren Ausgabensummen. Die gleich informierte Alternative nimmt zuerst den höchsten erwarteten Wert pro Preis.

| Auswahl | Stabil | Wechsel der Anfrageart | Dazu Themenwechsel | Drei zusammen | Gleichverteilt, korrekt |
|---|---:|---:|---:|---:|---:|
| Gemeinsame Schätzung | 99,81 | 95,94 | 70,81 | 88,85 | 138,25 |
| Wert pro Preis | 110,13 | 103,25 | 82,81 | 98,73 | 139,44 |
| Nur letzte Themenrunde mit Quellenwissen | 109,00 | 105,63 | 84,81 | 99,81 | 136,50 |
| Ohne Quellenwissen | 12,69 | −19,31 | −9,88 | −5,50 | 137,94 |
| Ohne Unterscheidung der Anfrageart | 119,94 | 108,13 | 82,19 | 103,42 | 140,38 |
| ET-Themenbedarf | 8,94 | −17,13 | −9,94 | −6,04 | 114,31 |
| Letzte Themenrunde | 9,88 | −17,56 | −2,81 | −3,50 | 114,88 |
| EP-Ertrag | −5,50 | −19,06 | −21,63 | −15,40 | 110,25 |
| Offene Nachfrage | 3,44 | −6,75 | −42,63 | −15,31 | 110,94 |
| Zufall | 17,00 | 15,25 | −8,81 | 7,81 | 111,19 |
| Enthaltung | 0 | 0 | 0 | 0 | 0 |

Mittel über je 48 Hauptverläufe. Die Kosten beziehen sich auf höchstens 60 Einheiten in der Prüfhälfte. Die Spanne erfasst den kleinsten und größten Nettowert einer einzelnen Kombination von Start und Umgebung.

| Auswahl | Richtig | Falsch | Offen | Ausgaben | Spanne |
|---|---:|---:|---:|---:|---:|
| Gemeinsame Schätzung | 133,02 | 11,04 | 175,94 | 53,06 | −133 bis 171 |
| Wert pro Preis | 131,81 | 8,27 | 179,92 | 51,13 | −96 bis 174 |
| Letzte Runde mit Quellenwissen | 130,40 | 7,65 | 181,96 | 52,08 | −110 bis 171 |
| Ohne Quellenwissen | 169,42 | 43,73 | 106,85 | 58,27 | −254 bis 200 |
| Ohne Anfrageart | 126,33 | 5,73 | 187,94 | 52,10 | −25 bis 160 |
| Zufall | 96,15 | 22,08 | 201,77 | 58,75 | −137 bis 124 |

Die Hauptbedingung gegen alle fünf älteren Regeln und Enthaltung ist erfüllt. Der zunächst überraschende stärkste Arm enthält sich häufig. Seine Überlegenheit hängt an den angesetzten Fehlerkosten. Die gemeinsame Schätzung kommt nach dem Doppelwechsel in den ersten drei Prüfrunden auf zusammen 8,06 Punkte, in den letzten drei auf 31,44. Beim reinen Wechsel der Anfrageart 22,38 und 35,38. Die Standardabweichung des Gesamtwerts der gemeinsamen Schätzung reicht in den Hauptgruppen von 45,24 bis 75,61. Alle Werte pro Start, Kosten, gekauften Fehler, ungenutzten Mittel, Rückmeldungen, Zähler und Runden im [Bericht](evidence/pt11/selection11ev/value11ev.json). Ungenutzte Mittel ergeben sich durch Subtraktion der Ausgaben von 60.

### Unabhängige Gegenrechnung

Ein zweiter Entwickler rekonstruierte ohne Projektimporte alle 704 Trainings- und Prüfzeilen samt 14.080 Modellständen. Bei den 5.120 Optimierungen wurden jeweils alle 256 Teilmengen geprüft. Dazu kamen 1.280 Preisentscheidungen und 7.680 Basisentscheidungen. Die separate Rechnung bestätigt die Nettowerte. Sie prüft bei den numerischen Leserereignissen nur die Sollanzahlen und baut das Bewertungsjournal nicht nochmals byteweise nach.

Die gemeinsame Schätzung schlägt den Zufall im gepaarten Mittel der drei Hauptgruppen bei 16 von 16 Starts. Gegen die Preisregel stehen sieben Siege, acht Niederlagen und ein Gleichstand. Der Median der Differenz beträgt −0,33 Punkte, das Mittel −9,875. Wird jeweils nur die aktuelle Auswahl bei gleicher Vorgeschichte vertauscht, ändern sich auf der Optimierungshistorie 51 von 480 Entscheidungen. Die Punktesummen liegen bei 4.265 und 4.290. Auf der Preisregel-Historie ändern sich 53 Entscheidungen mit 4.717 und 4.739 Punkten. Die unterschiedlichen Erfahrungen im weiteren Verlauf tragen also erheblich zum Abstand bei. [Nachrechnung](evidence/pt11/selection11ev/counter11ev.json)

Vier negative Proben trafen im ersten Entwurf durch. Zulässig waren ein Doppelkauf, eine Bewertung mit 999 statt drei Einsätzen und zwei neu gebundene Versuchszeilen mit erfundener Zuordnung oder negativem Zähler. Der korrigierte Eingang bindet jede Frage und jeden Anfrageplatz an genau einen Kauf pro Welt und Runde und gleicht die gesamte Nutzung ab. Die Auswertung wiederholt die Auswahl vor jeder Prüfung. Dieselben vier Proben scheitern jetzt wie gefordert. Die Ergebniswerte blieben gleich. Eine echte externe Herkunft der Bewertungen ist weiterhin Aufgabe des Hosts.

## EV2 · Kann eine Quelle zurückkehren?

16 neue Starts 160–175. Die Verläufe sind pro Verfahren und Start bis einschließlich Runde zehn identisch. Bei der Alterung sinkt das Gewicht alle drei Runden auf die Hälfte. Die Korrektur behält das Alter des Unterrichts. Die Fensterregel sieht die drei jüngsten tatsächlich bewerteten Unterrichtsrunden je Quelle. [Alle Verläufe](evidence/pt11/selection11ev/restore11ev2.json)

| Auswahl | Stabil | Tausch | Beide gut | Nach Tausch nie neu befragt | Käufe beim nun Besseren |
|---|---:|---:|---:|---:|---:|
| Wert pro Preis, alle Stimmen | 114,56 | −65,19 | 132,13 | 11/16 | 3,69 |
| Optimierung | 113,56 | −59,13 | 139,88 | 9/16 | 4,38 |
| Ohne Anfrageart | 111,13 | −91,00 | 109,50 | 15/16 | 0,63 |
| Alterung | 78,06 | 19,38 | 154,06 | 0/16 | 14,19 |
| Drei jüngste bewertete Runden | 96,00 | −19,81 | 115,63 | 11/16 | 4,81 |

Die Alterung erreicht die Hauptbedingung und verfehlt die Stabilitätsbedingung. Nach dem Wechsel wird der bessere Lehrer in allen 16 Verläufen spätestens in der sechsten Prüfrunde befragt. Der Wert der ersten drei Runden beträgt −15,81, der letzten drei +12,63. Über die zehn Runden liegen die Ergebnisse zwischen −90 und +172. Bei stabiler Qualität führt Alterung zu 19,75 statt 7,94 falschen Anwendungen. Auch bei positiven Mitteln bleibt ein früher Fehlkauf folgenreich.

## EV3 · Wechsel aus den Rückmeldungen erschließen

16 weitere Starts 200–215. Das Verfahren gewichtet die möglichen Anfänge des laufenden Abschnitts mit der Wahrscheinlichkeit der revidierten Beurteilungen. Vor jeder neuen Runde besteht eine vorher festgelegte Wechselwahrscheinlichkeit von fünf Prozent. Eine Variante schätzt den Zeitpunkt für alle Quellen gemeinsam, die andere getrennt. Auch bei einem gemeinsamen Wechsel bleiben die Fehlerwahrscheinlichkeiten der einzelnen Quellen verschieden. Der Preis ist eine mit der Dauer wachsende Nachrechnung. Die Tests vergleichen kurze Folgen mit allen möglichen Abschnittseinteilungen. [Alle Verläufe](evidence/pt11/selection11ev/restore11ev3.json)

| Auswahl | Stabil | Tausch | Mittel beider | Beide gut | Beide schlecht |
|---|---:|---:|---:|---:|---:|
| Bleibende Stimmen | 91,13 | −64,88 | 13,13 | 108,50 | −80,69 |
| Alterung | 40,31 | 36,63 | 38,47 | 167,75 | −113,56 |
| Gemeinsamer Wechsel | 75,13 | 3,75 | 39,44 | 137,88 | −94,19 |
| Getrennte Wechsel | 67,88 | 7,94 | 37,91 | 133,69 | −77,38 |

Das geplante Hauptmittel ist um 0,96875 Punkte höher als mit Alterung. Dieser kleine Abstand belegt keine robuste Überlegenheit. Die Zusatzbedingung wird in beiden Einzelgruppen verfehlt. Bei gemeinsam geschätztem Tausch reichen die Werte von −174 bis +130. Bei einem Start bleibt die nun bessere Quelle unbefragt, mit bleibenden Stimmen bei 14. Wenn beide unzuverlässig werden, verlieren alle Verfahren gegen Enthaltung. Selbst der beste Mittelwert enthält noch 33,94 falsche Antworten. Deshalb getrennt untersuchen, wie ein bereits erworbener Fehler wieder aus der Nutzung verschwindet. Keine der simulierten Bedingungen belegt allgemeines Sprachlernen.
