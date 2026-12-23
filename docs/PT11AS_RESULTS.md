# PT11AS · Was lernt ein Schüler aus seiner nächsten eigenen Frage?

23. Dezember 2026 · [Vorhaben vor der ersten Antwort](https://github.com/Griggelor/VibeWeights/blob/b2948747e3aeca828e46a1220e9dde288aa229b0/docs/PT11AS_PLAN.md) · [Durchführung](COURSE11AS.md) · [Protokolle und Zustände](evidence/pt11/experience11as/) · [Roadmap](ACTIVE_ROADMAP.md)

**Der wichtigste Befund ist eine Trennung von Methode und aktuellem Wissen.** Die Schüler lernten vier zusammengesetzte Verarbeitungswege aus Beispielen. Auf neuen, vollständig beschriebenen Operationen lösten sie nach weiteren Erfahrungen alle 2.048 Fälle. Mit ihren selbst erworbenen, teilweise überholten Übergängen machten sie 91 Fehler in 3.072 zusätzlichen Aufgaben. Tauschten wir ausschließlich die Übergänge gegen korrekte aus, verschwanden alle 91 Fehler.

Damit haben wir einen überprüfbaren Ansatz für Selbstkontrolle. Ein Schüler kann eine richtige Methode auf ein veraltetes Weltbild anwenden und seiner Antwort trotzdem sehr sicher sein. Eine direkte Verbindung zu Dorys inneren Zuständen ist mit diesem Lauf nicht begründet. Für die nächste Runde hat das Erkennen eigener Wissenslücken Vorrang.

## 1 · Wie sich die vier Schüler entwickelt haben

[Geschützte Verläufe](https://github.com/Griggelor/VibeWeights/actions/runs/51345311664) · Einzelzustände [16521](evidence/pt11/experience11as/line16521.json), [16522](evidence/pt11/experience11as/line16522.json), [17521](evidence/pt11/experience11as/line17521.json) und [17522](evidence/pt11/experience11as/line17522.json)

Jeder Schüler erlebt 48 wechselnde Regelwelten mit je 24 eigenen Entscheidungen. Er erhält vier Anfangsbeobachtungen je Welt. Das Angebot zum Selbsterkunden ändert sich mit der Situation. In den ersten acht Welten kann er zusätzlich einen Gast befragen. Alle 4.608 Entscheidungen zusammen ergeben 735 Versuche mit offenen Übergängen, 2.647 Prüfungen bereits bekannter Vorhersagen, 43 Gastfragen und 1.183 ausgelassene Beobachtungen. Die Regel für Erkundung und Belohnung ist vorgegeben. Die Schüler lernen eine eigene Bewertung des Ertrags aus ihren bisherigen Erlebnissen. Von 3.425 gewählten Beobachtungen oder Fragen werden 3.415 bestätigt. Zehn Gastvorschläge werden verworfen. Die 768 Anfangsbelege zählen separat.

In jeder dritten Welt ändern sich nach zwölf Gelegenheiten zwei Zuordnungen. Der Schüler erhält kein Änderungssignal. Unmittelbar vor den möglichen Wechseln ergeben sich 42.938 richtige, 70 unbeantwortete und keine falsch beantworteten Fälle. Nach weiteren Erlebnissen und Neustart ohne Gast ergeben sich folgende Werte.

| Linie | Eigene Versuche | Kontrollen | Gast | Auslassen | Erkannte Änderungen | Ketten richtig von 10.752 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 16521 | 188 | 654 | 7 | 303 | 29/32 | 10.540 |
| 16522 | 182 | 570 | 12 | 388 | 20/32 | 9.971 |
| 17521 | 188 | 742 | 8 | 214 | 30/32 | 10.578 |
| 17522 | 177 | 681 | 16 | 278 | 31/32 | 10.677 |

Über alle vier Linien bleiben in stabilen Welten 28.672 von 28.672 Antworten richtig. In den geänderten Welten sind es 13.094 von 14.336, also 91,34 %. Am Ende enthält sich kein Schüler mehr. Bei 110 der 128 geänderten Übergänge wurde das alte Wissen revidiert. **Die verbliebenen 18 überholten Einzelwerte führen zu 1.242 falschen Antworten.** Die vielen Ketten sind verschiedene Anwendungen weniger Übergänge und keine unabhängigen Wiederholungen.

## 2 · Der Wert der ersten Frage

Alle Varianten beginnen auf Kopien desselben Zustands vor dem ersten selbst gewählten Schritt. Gezählt werden richtige Antworten auf 224 neue Ketten je Welt und Linie. Bei dieser frühen Prüfung enthielten sich die Schüler in allen übrigen Fällen. Der Gast ist nur in den ersten acht Welten verfügbar. Die rechte Spalte stellt genau diese gemeinsamen Bedingungen gegenüber.

| Eine Gelegenheit | Alle 48 Welten, 43.008 Fälle | Erste acht Welten, 7.168 Fälle |
| --- | ---: | ---: |
| Keine Rückmeldung | 3.310 | 437 |
| Zufällige offene Zeile direkt erfragen | 6.493 | 879 |
| Freie Entscheidung | 6.629 | 1.036 |
| Gezielt erreichbaren Versuch machen | 6.878 | 1.095 |
| Gezielte Frage an Dory mit Prüfung | entfällt | 1.009 |
| Dieselbe gezielte Frage direkt beantworten | 8.172 | 1.341 |

Die freie Wahl liegt in drei von vier Linien vor einer zufälligen direkten Frage. In allen vier Linien bleibt sie hinter dem gezielten eigenen Versuch. Die direkte Instanz kann jede offene Zeile erreichen. Sie besitzt damit einen Vorteil gegenüber den jeweils zwei zugänglichen Startpunkten. Die freie Entscheidung kann auch eine Überprüfung oder Pause sein. Ein nachgewiesener Vorteil gegenüber allen einfachen Alternativen fehlt.

**Was der Gast tatsächlich leistete.** Die [64 Rohantworten](evidence/pt11/experience11as/guest.json) stammen aus [einem eigenen Dory-Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/51343983140). Die gesuchte Zeile fehlt immer. Aus drei anderen Abbildungen einer Permutation ergibt sich genau eine Lösung. Dory trifft alle 32. Bei nur zwei Hinweisen bleiben zwei Möglichkeiten. Hier trifft es 14 von 32. Alle 64 jeweils wahrscheinlichsten Folgetoken liegen unter den vier angebotenen Buchstaben. Der Versuch ändert Aufgabe und Formulierung gegenüber PT11AR. Ein Zuwachs an Modellfähigkeit lässt sich daraus nicht ableiten.

Die realen 64 Auswertungen mit vier Schleifen umfassen 2.368 Eingabetoken und 280,66 Sekunden Inferenz inklusive Fehlschlägen. Höchster Prozessspeicher rund 7,9 GiB. Die 43 im freien Verlauf gewählten Anfragen entsprechen bei Einzelabrechnung 190,67 Sekunden der aufgezeichneten Laufzeiten. Sie kamen aus derselben vorberechneten Tabelle und werden nicht nochmals als tatsächliche Rechnung addiert. Davon betrafen 26 eindeutige Fragen und 17 unvollständig bestimmbare. Die simulierte Welt prüfte sämtliche Antworten. Die bloße Gastantwort war nie schreibberechtigt.

## 3 · Welche Fähigkeit hat sich übertragen?

[Methodenlerner](../src/vibeweights/method11as.py) · [Getrennte Anwendung](../scripts/apply11as.py)

Aus jeweils 48 Demonstrationen mit fünf Symbolen und wechselnden Regeln lernten alle vier Linien die Folgen (1,0,1), (2,0), (2,1,0,2) und (0,2,2,1,0). Diese stehen für die Auswahl von drei angebotenen Operationen. Die Reihenfolge und Länge erhält der Lerner nicht. Er darf Operationen mehrfach anwenden oder auslassen. Nach jedem Aufbau wurden nur die erlernten Gewichte für die Anwendung geladen.

| Ausführung | Erste Übertragung | Neue Fälle nach weiterer Erfahrung |
| --- | ---: | ---: |
| Immer alle drei Operationen einmal in Eingabereihenfolge | 388/2.048 | 367/2.048 |
| Richtigen Weg rückwärts anwenden | 968/2.048 | 961/2.048 |
| Gelernter Weg | 2.048/2.048 | 2.048/2.048 |
| Gelernter Weg mit neuen Rollennamen und Symbolnummern | 2.048/2.048 | 2.048/2.048 |
| Korrekte fest vorgegebene Folge | 2.048/2.048 | 2.048/2.048 |

Die neuen Fälle haben sieben Zustände und nicht bijektive Abbildungen. Die Umbenennung ist eine Gegenprüfung derselben Fälle. Der Decoder für Rollen ist vorgegeben. Die Umkehrkontrolle profitiert unter anderem von einem symmetrischen Weg. Die Methodengewichte blieben während der weiteren Erfahrungen getrennt erhalten. Das belegt regelunabhängige Anwendung innerhalb einer bereitgestellten Rechenform. Es belegt keine freie Erfindung einer neuen Rechenoperation oder Entwicklung von Sprachverständnis.

**Ergänzende Anwendung auf selbst erworbenes Wissen.** Ein neuer Prozess erhielt die Gewichte ohne frühere Antworten und verband die beiden Operatoren einer Welt mit dem ersten Operator der Nachbarwelt. 2.981 von 3.072 Antworten waren richtig, 91 falsch. Die 91 Fehler entfielen auf die vier Linien mit 10, 63, 14 und 4 Fehlern. Mit derselben erlernten Ausführung und aktualisierten Übergangswerten waren alle 3.072 richtig. Diese Gegenprobe wurde nach dem Versuchsplan ergänzt.

## 4 · Kann ein erlebter Widerspruch die nächste Frage lenken?

[Getrennter Prüfplan vor den neuen Welten](https://github.com/Griggelor/VibeWeights/blob/71d31a42a39454372c48f30ab2439009d481a697/docs/PT11AS_FOLLOWUP.md) · [Berechnung](../scripts/revisit11as.py)

Die vier Schüler übernehmen ihre Fragenbewertung und erleben jeweils 48 weitere Welten ohne Gast. Aus ihren vorherigen vollständigen Prognosen schätzen sie, wie ungewöhnlich zwei Eingänge mit demselben Ausgang sind. Sie können bei einem solchen Konflikt die ältere der beiden Zuordnungen nachprüfen. Die Vergleichsidee haben wir bereitgestellt. Sie funktioniert hier, weil die wahren Zuordnungen Permutationen sind.

Vor der Zusatzfrage lagen 582 der 43.008 Antworten falsch. Die Regel meldete sechs Schüler-Welt-Paare. Je eine bestätigte Beobachtung korrigierte alle 582 Folgefehler. **In jedem dieser sechs Fälle war dieselbe Zeile zugleich die älteste der gesamten Welt.** Die einfache Altersregel erreichte an denselben Zeitpunkten dasselbe Ergebnis. Die zufällige Zeilenwahl hinterließ im Erwartungswert 509,25 Fehler. Die Gegenprobe entscheidet somit nicht, wie zuverlässig eine reine Altersregel die richtigen sechs Welten selbst finden würde. Sind beide vertauschten Zuordnungen noch unbekannt geblieben, kann die alte Welt vollständig konsistent wirken.

Eine weitere, nachträgliche Kontrolle setzt die gelernte Fragenbewertung zurück. Bei identischen angebotenen Startzuständen und Erkundungszeitpunkten nutzte die fortgeführte Bewertung 3.266 statt 3.616 Beobachtungen, also 9,68 % weniger. Vor Zusatzfragen blieben 582 statt 639 Fehler. Die Fehlerpaare je Linie waren 105 gegenüber 245, 100 gegenüber 0, 195 gegenüber 195 und 182 gegenüber 199. Das sind zwei Siege, eine Niederlage und ein Gleichstand. Die Ersparnis ist interessant, der Vorteil in der Treffsicherheit nicht einheitlich.

## 5 · Was bleibt nach dem Träumen?

Ein gemeinsamer Decoder mit zwölf Werten je Welt versucht die Einzelköpfe zusammenzuführen. Bei 48 Welten umfasst die Kopie 960 trainierbare Zahlen gegenüber 1.536 in den getrennten Übergangsschichten. Diese Zählung lässt Herkunftsprotokolle, Methoden und Kontrollzustände außen vor. Keine Quelle wird entfernt. Verglichen wird die wahrscheinlichste Antwort ohne Enthaltung auf je 21.504 alten und neuen Ketten.

| Kopie | Alte Fälle vor weiterer Erfahrung | Alte Fälle danach | Neue Fälle danach |
| --- | ---: | ---: | ---: |
| Pause | 20.889 | 15.205 | 20.877 |
| Eigene Zweischrittvorschläge im Traum | 20.889 | 14.545 | 20.877 |
| Zwischen Welten vertauschter Lehrer | 6.018 | 6.244 | 20.877 |
| Bestätigte Einzelbeobachtungen wiederholen | 20.889 | 18.831 | 20.877 |

Bei gleichem Bestand echter Erfahrungen und je 42.240 zusätzlichen Beispielpräsentationen für die drei aktiven Varianten hält die echte Wiederholung 87,57 % der alten Fälle richtig. Der Traum erreicht 67,64 %, die Pause 70,71 %. In zwei Linien liegt der Traum vor der Pause, in zwei dahinter. Mit der Sicherheitsschwelle von 90 % ergeben sich beim Traum nach der Erweiterung auf alten Fällen 6.899 sichere Treffer, 1.012 sichere Fehler und 13.593 Enthaltungen. Gerade der Unterschied zwischen alter und neuer Leistung spricht gegen eine automatische Ersetzung der Spezialisten. Die Übertragung in einen gemeinsamen Decoder bleibt ein privater Versuch.

## 6 · Wann lohnt sich mehr Rechenzeit vor einer Bewegung?

[Videolauf](https://github.com/Griggelor/VibeWeights/actions/runs/51348288963) · [Vorabentscheidungen](evidence/pt11/experience11as/order.json) · [Ergebnisse je Person und Ereignis](evidence/pt11/experience11as/video.json)

Der erste Downloadversuch scheiterte vor der Auswertung am Zeitlimit der beiden größten Videoarchive. Der erneute Lauf mit längerer Übertragungszeit und Fortsetzungsfunktion verwendete dieselben Prüfsummen und dieselbe Auswertung. Alle vier Videonetze reproduzierten den Endstand der gewählten PT11AR-Traumkopien nach weiteren Erfahrungen.

Die Wahlregel lernt aus 2.528 Fenstern von acht Personen. 2.346 Entwicklungsfenster wurden separat erfasst. Zur Prüfung dienen 2.660 Fenster aus 216 ganzen Aufnahmen der übrigen neun Personen. Jedes Verfahren mit Vertiefung erhält genau 665 teure Aufrufe je Linie, also 2.660 rekurrente Schritte. Die erste Spalte benötigt keine Vertiefung. Kleinerer mittlerer quadratischer Fehler ist besser.

| Gruppe | Nur Fortschreibung | Jedes vierte Fenster | Sichtbare Bewegung | Gelernte Entscheidung |
| --- | ---: | ---: | ---: | ---: |
| Alle 2.660 Fenster | 0,009508 | 0,008729 | **0,006855** | 0,007327 |
| Alle 23 markierten Wechsel | 0,082860 | 0,071972 | **0,052112** | 0,065090 |
| 5 Anläufe | 0,094895 | 0,093838 | 0,093102 | 0,093102 |
| 7 Pausen | 0,111270 | 0,094816 | 0,036459 | 0,068501 |
| 11 Richtungswechsel | 0,059311 | 0,047495 | 0,043440 | 0,050187 |
| Zusätzliche Aufnahme mit 21 Fenstern | **0,003483** | 0,004274 | 0,004775 | 0,004232 |

Die gelernte Auswahl liegt gegenüber der periodischen Vertiefung in allen vier Linien vorn, im Mittel um 16,07 %. Ihr Fehler übersteigt den der einfachen Bewegungsschwelle um 6,88 %. Die einfache Schwelle gewinnt in jeder Linie und beim Mittel über die Linien bei jeder der neun Prüfpersonen. Sie fordert in 13 von 23 markierten Fällen zusätzliche Rechnung an. Die gelernte Wahl tut dies je nach Linie in 7 bis 10 Fällen. Die Messung belegt keinen zuverlässigen Vorlauf für konkrete Handlungen. Die Kriterien erfassen Änderungen im Bild und die Teilgruppen sind sehr klein.

Die gelernte Auswahl benötigte je Linie 6,7 bis 6,8 Millisekunden für alle 2.660 vorbereiteten Fenster. Dazu kamen rund 13 Millisekunden für die 665 zusammengefasst verarbeiteten Eingaben und Netzaufrufe. Das sind Stapelmessungen ohne Videodekodierung und Merkmalsaufbereitung. Auf der zusätzlichen OpenCV-Aufnahme gewann die reine Fortschreibung. Hier fehlten markierte Wechsel. Die feste Quote zwang jede andere Strategie zu fünf Vertiefungen. Eine spätere Strategie sollte ungenutzte Rechenzeit behalten dürfen.

## 7 · Was bleibt erhalten?

Alle 34.816 früheren Textvergleiche und die [vier geschützten Zustände](evidence/pt11/experience11as/core.json) stimmen mit PT11AR überein. Das Register des Testschülers lässt sich entfernen und die früheren Aufgaben bleiben unverändert erreichbar. Beim Entzug aller Belege einer ausgewählten Zeile wird diese gleichverteilt. Alle anderen Zeilen bleiben unverändert. Neustart mit und ohne Zwischenstände liefert dieselben Verläufe. Weder Gastparameter noch gemeinsame Traumgewichte sind in den Weltbildkern gelangt.

[Zusammenfassung der Messwerte](evidence/pt11/experience11as/summary.json) · [Fortsetzung aus den gespeicherten Zuständen](COURSE11AS.md) · [PT11AT als nächster Vorschlag](ACTIVE_ROADMAP.md)

**Empfehlung.** Zuerst eine eigene Vorhersage des Schülers über die Verlässlichkeit seines Wissens lernen lassen. Dafür muss er auch Erfahrungen sammeln, bei denen alle bisherigen Aussagen zusammenpassen und dennoch veraltet sind. Der Gast bleibt eine abschaltbare Quelle. Die getrennten Spezialisten bleiben die Referenz, bis eine gemeinsame Kopie beim nachträglichen Lernen auch ihre früheren Kompetenzen verlässlich hält.
