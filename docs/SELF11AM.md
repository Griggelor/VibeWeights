# PT11AM · Kann ein Schüler lernen, wie er sich selbst unterrichtet?

23. Dezember 2026 · [Plan](PT11AM_PLAN.md) · [Ergebnisse](PT11AM_RESULTS.md) · [Wiederholung](COURSE11AM.md)

## Was wir dem Schüler vorgeben und was er selbst erwirbt

Wir geben bestätigte Beobachtungen, einen Lernalgorithmus, einen Raum möglicher Übungen und eine Rückmeldung über die Folgen. Welche Fälle er zusammenbringt, wie stark er sie mischt und ob er dafür schwierige oder leichte Fälle bevorzugt, soll aus seinen Erfahrungen entstehen. Der Prüfer stellt keine optimalen Unterrichtsfolgen bereit. Der Versuchsaufbau setzt dem Schüler noch deutliche Grenzen. Er kann die Form des Unterrichts innerhalb dieses Raums verändern. Die Erfindung einer völlig neuen Übungsform, eines Lernziels oder eines neuen Sensors wäre eine weitere Fähigkeit.

Das Modell besteht hier aus einem neuronalen Schüler und lokalen Lernverfahren für Übungserzeugung, Selbstbeobachtung und Entscheidungen. Wir testen diese zunächst getrennt. Es gibt noch keinen dauerhaft selbstlernenden Gesamtprozess. Die Experimente lesen und verändern keine Gewichte des Weltbildkerns.

## Eine Methode weitergeben

Der [Erzeuger](../src/vibeweights/lesson11am.py) sieht zwei verschiedene bestätigte Beispiele derselben Klasse. Er bekommt die Fehler und Abstände der beiden Vorhersagen, ihre Übereinstimmung, zwei Fehlentscheidungsindikatoren, die Distanz im Merkmalsraum, die bisherige Verwendung des ersten Beispiels und einen konstanten Eingang. Sechs nichtlineare Einheiten erzeugen eine Auswahlpriorität und ein Mischgewicht zwischen null und einer Hälfte. Eine zufällige Komponente hält weitere Kandidaten erreichbar. Die 24 ausgewählten Paare ergeben einen Übungsschritt. Gemischt werden Eingabemerkmale. Selbst ein plausibler Zwischenwert kann physikalisch unmöglich sein. Daraus entsteht kein neuer Tatsachenbeleg.

**Erfahrung gewinnen.** Auf Rumpfsignalen untersucht der Schüler in 16 Runden jeweils vier zufällige Änderungen der 72 Parameter in beide Richtungen. Die acht Kopien beginnen je Runde identisch, haben dieselben Zufallsfolgen und üben sechs Schritte. Die Unterschiede ihres Verlusts auf zurückgehaltenen Quelldaten liefern zusammen die Änderungsrichtung. Die aktualisierte Methode übt dann sechs Schritte im laufenden Schüler. Nach je vier Runden startet ein neuer Schüler mit der bisher erlernten Methode. Je Methode fallen 48 Grundschritte, 768 Erkundungsschritte und 96 weitere Schritte an. Die Suche optimiert den kurzfristigen Erfolg auf der Quelle. Ob eine Methode nach anderem Unterricht noch hilft, ist eine offene Prüfung.

**Weitergabe.** Zwei Prozesse trennen Erwerb und Anwendung. Die einzige Übergabedatei enthält die 72 Parameter und für die Kontrolle deren 72 Startwerte. Keine Quellbeispiele, Bezeichner, Trainingszustände, Optimierermomente oder Wahrnehmungsgewichte. Die zweite Instanz hat 72 Grundschritte über Bilder, Arm- und Beinsignale erhalten. Jede ihrer Kopien übt ein Fach 32 Schritte. Es folgen abwechselnd je acht Schritte in den beiden anderen Fächern, auf allen Kopien mit denselben Beispielen. Das Prüfkriterium ist die mittlere Kreuzentropie des geübten Fachs danach. Weniger ist besser. Die Prüfung umfasst jeweils 192 ungesehene Beispiele. Gemessen wird auch sofort und in den übrigen Fächern. Alle Prüfungen finden nach der Erzeugung der Zustände statt.

Die Vergleiche verwenden den unveränderten Erzeuger vom Start, zufällige Wiederholung und eine Auswahl nach hohem Fehler ohne Mischung. Die Anzahl der Aktualisierungen ist gleich. Die Rechenarbeit zur Auswahl und insbesondere der vorgelagerte Erwerb sind zusätzliche Kosten. Der [Zusatzlauf](../scripts/repeat11am.py) liest die unveränderten vier Methoden aus der Evidenz und verwendet acht weitere Empfänger pro Methode. Die [Auslasskontrolle](../scripts/pause11am.py) lässt die 32 Übungsschritte ganz weg. Beide Kontrollen wurden nach dem Hauptlauf ergänzt. Alle sehen dieselbe Datenaufteilung. Weder weitere unabhängige Methoden noch neue Prüfpersonen kommen damit hinzu.

## Das eigene Verhalten vorhersagen

Der [Schüler mit veränderlichen Wegen](../src/vibeweights/self11am.py) verwendet je Fach 32 von 96 Zeilen. Während 36 Vorgängen teilen sich jeweils zwei Fächer alle Zeilen und ein Fach liegt getrennt. Alle zwölf Vorgänge wechseln die Wege. Anschließend kommen zweimal zwölf Vorgänge mit zuvor unbekannten Überschneidungen von einem Viertel, der Hälfte und drei Vierteln. Die bereits trainierten Zeilen und ihre Optimierer bleiben erhalten.

Je Vorgang lernt der Schüler zwei Schritte in einem Fach. **Vorher** schätzt ein auf den ersten 36 Vorgängen angepasster linearer Leser mit Ridge-Regularisierung für die beiden anderen Fächer drei Größen. Er schätzt die mittlere absolute Bewegung der Klassenwahrscheinlichkeiten, die Änderung der Kreuzentropie und die Wahrscheinlichkeit eines Klassenwechsels. Die Zielwerte des Trainings sind beobachtete Folgen auf dem Fortschrittsbestand. Die Prüfung nutzt eigene Beispiele. Für die Richtung zählt nur ein strikt richtiges Vorzeichen. Der Brier-Wert bewertet Vorhersagen zu Klassenwechseln, keine allgemeine Sicherheit des Selbstbildes.

Vier Informationslagen werden auf demselben Verlauf verglichen.

- Aktuell ist der tatsächliche Anteil gemeinsamer Zeilen bekannt.
- Veraltet bleibt der letzte mitgeteilte Stand vor dem Umbau erhalten.
- Verdeckt gilt für beide anderen Fächer eine konstante Schätzung von einem Drittel.
- Beobachtet beginnt der Schüler mit der letzten Mitteilung. Er ersetzt seine wirksame Schätzung nach jedem Eingriff durch das Verhältnis der beobachteten Ausgabebewegung im anderen und eigenen Fach, begrenzt auf eins. Beim nächsten Eingriff im gleichen Fach kann er das Ergebnis nutzen. Dieses Verhältnis ist ein unvollkommener Stellvertreter für gemeinsame Gewichte.

Im Protokoll bleiben Mitteilung und zeitlich geordnete Beobachtungen getrennt. Abweichungen größer als 0,25 markieren einen Konflikt zur Mitteilung. Diese nachträgliche Diagnose beeinflusst keine Auswahl. Die letzte Einschätzung lässt sich zurücknehmen. Jeder Eintrag wird gespeichert, geladen und auf einer Kopie zurückgenommen. Die frühere Aufzeichnung muss danach exakt wiederhergestellt sein. Das ist eine überprüfbare Einschätzung des eigenen Verhaltens. Sprachliche Selbstauskunft und Bewusstsein wurden nicht untersucht.

## Den Preis einer Prüfung lernen

Die [Entscheidungsversuche](../scripts/self11am.py) verzweigen vor jedem Eingriff vom gleichen Zustand. Eine Wahl besteht zwischen der Wiederholung eines Fachs und einer selbst zusammengestellten Übung aus schwierigen Beispielen eines zweiten Fachs. Diese Alternative entsteht durch eine feste Mischregel. Sie verwendet den separat getesteten Erzeuger noch nicht. Der spätere Unterricht im dritten Fach ist auf allen Kopien gleich.

| Entscheidung | Information | Verbleibende Übungsschritte |
| --- | --- | ---: |
| Direkt | Höherer bekannter Verlust | 16 |
| Kleine Probe | Ein Schritt je Alternative auf einer Kopie | 14 |
| Ausführliche Probe | Vier Schritte je Alternative | 8 |
| Rückfrage | Je zwei neue Antworten zur Fehlerabschätzung | 12 |
| Verzicht | Keine Alternative anwenden | 0 |

Jede Probe bewertet danach alle drei Fächer am Fortschrittsbestand. Die Rückfrage nutzt vier weitere Antworten ausschließlich zur Entscheidung. Von 96 Reservebeispielen pro Fach sind 80 für Abfragen und 16 für spätere Lernrückmeldung reserviert. Es gibt keine Überschneidung zwischen den beiden Teilmengen. Der Wert einer Alternative ist die Verlustsenkung gegenüber Verzicht nach vier weiteren Schritten im dritten Fach. Aus 36 früheren Situationen lernt der Schüler fünf Wertschätzungen aus Verlusten, Fach und erwarteter Kopplung. Der Wert des Verzichts ist null. Bei nicht positivem maximalem Erwartungswert verzichtet er.

In der Prüfung wird die gewählte Handlung zuerst ausgeführt. Danach werden alle Alternativen auf getrennten Kopien ausgewertet und die gewählte Kopie exakt nachgespielt. Erst dann kommen die Folgen in das Prüfprotokoll. Weder diese Prüfverluste noch die anderen Handlungen fließen in die nächste Entscheidung ein. Ein gemeinsamer Unterrichtsverlauf stellt vergleichbare Ausgangslagen her. Die Folgen einer eigenen, über viele Entscheidungen fortgeschriebenen Strategie sind noch unbekannt.

Pro Start fallen für das Erlernen der Wahl 36 × 64 = 2.304 Einheiten plus 720 Schritte Folgeunterricht an. Dazu kommen 48 Grundschritte und 120 Schritte auf dem gemeinsamen Verlauf über Erwerb und Prüfung. Die Gegenrechnung der fünf Alternativen kostet in den 24 Prüfsituationen pro Start weitere 1.536 Einheiten plus 480 Folgeschritte. Der ausgewählte Weg wird zusätzlich ausgeführt, einschließlich seiner vier Folgeschritte. Das Entscheidungsbudget umfasst sämtliche Proben und Antworten innerhalb einer Wahl. Es beschreibt weder die Gesamtkosten der Forschung noch Laufzeiten.
