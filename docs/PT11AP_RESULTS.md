# PT11AP · Was bleibt von einer selbst gewählten Frage?

23. Dezember 2026 · [Vorhaben](PT11AP_PLAN.md) · [Festlegung nach Beobachtung](PT11AP_CONFIRM.md) · [Verfahren und Wiederaufnahme](COURSE11AP.md) · [Nachrechnung](evidence/pt11/exploration11ap/summary.json) · [Roadmap](ACTIVE_ROADMAP.md)

**Frühere Übung hilft bei derselben Frage. Die bisherige Rückmeldung kann zugleich weiteres Lernen hemmen.** In einer nachträglichen Gegenprobe war das Weiterlernen mit den vorhandenen Spezialisten bei allen 34 in beiden Hälften bearbeiteten Fragen besser als ein Neustart mit genau denselben späteren Beispielen. In der freien Wahl ließen die Schüler aber 1.563 von 2.880 Gelegenheiten aus. Ohne Auswertung der bisherigen Erträge waren es bei denselben Vorschlägen in einer simulierten Wahl nur 240. Keine der vier am häufigsten vorgeführten Anwendungen erfüllte alle Kriterien auf den zurückgehaltenen Aufnahmen.

## 1 · Wie sich die vier Schüler entwickelten

Jede Linie führt ihren überprüften PT11AO-Zustand fort. Für Vorhersagen aus fünf gleichzeitig aufgenommenen Sensoren dürfen eigene Spezialisten entstehen. Jeder erhält genau eine Aktualisierung pro abgefragter Antwort. Vorführungen sind vorher festgelegte Vorhersagen ohne Rückmeldung. Für den Schüler gibt es weder Tätigkeitsnamen noch ein vorgegebenes Soll für die Zahl der Fragen.

| Linie | Geübte Fragen | Antworten | Vorführungen | Ausgelassen | Am häufigsten vorgeführt |
| --- | ---: | ---: | ---: | ---: | --- |
| 16521 | 14 | 425 | 89 | 206 | Nächster Zustand des linken Arms aus Rumpf und beiden Armen |
| 16522 | 18 | 164 | 73 | 483 | Rechtes Bein aus dem Rumpf |
| 17521 | 24 | 251 | 62 | 407 | Nächster Zustand des linken Arms aus dem Arm selbst |
| 17522 | 19 | 207 | 46 | 467 | Linkes Bein aus dem Rumpf |

Die 75 Kombinationen zählen pro Linie. Eine gleiche Frage kann bei mehreren Schülern vorkommen. 1.047 Abfragen mit je einer Aktualisierung nutzten zusammen 2.690 Eingangsansichten. Bei 270 Vorführungen kamen 693 weitere Eingangsansichten hinzu. Die gemeinsame Vorverarbeitung aller Aufnahmen, Wiederholungen und Kontrollen verursachen zusätzliche Kosten.

**16521 verfolgte besonders beharrlich eine Frage.** Sie war bereits der erste zufällig erzeugte Vorschlag. Bei neutraler Wahl ohne bisherige Erträge entfielen 110 von 563 Abfragen auf sie. Im tatsächlichen Verlauf waren es 338 von 425. Im letzten Abschnitt waren es 90 Abfragen gegenüber 9 bei neutraler Wahl. Der frühe Vorschlag erklärt einen Teil der Häufung. Die Rückmeldung verstärkt sie erheblich. Die Frage von 17521 zum selben Arm entstand erst bei Gelegenheit 365 und kam ohne weitere Sensoren aus.

| Abschnitt der Linie 16521 | 1 | 2 | 3 | 4 | 5 | 6 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Neue Antworten für diese Frage | 19 | 19 | 45 | 83 | 82 | 90 |
| Insgesamt ausgelassene Gelegenheiten | 85 | 72 | 32 | 11 | 5 | 1 |
| Fehler des eingefrorenen Stands auf den späteren Prüffällen | 0,2061 | 0,1657 | 0,1395 | 0,1163 | 0,1031 | 0,0936 |

Die Ergebnisse jeder Zeile wurden erst nach dem Kurs auf den gespeicherten Zuständen ermittelt. Es gibt keine Rückmeldung aus der Prüfung. Die Familie möglicher Fragen, der Zufallsgenerator, die Bewertung früherer Fehler und die verfügbaren Handlungen stammen von uns. Hier lässt sich selbst gewählte Spezialisierung innerhalb dieser Umgebung untersuchen. Der Versuch misst weder Bewusstsein noch das freie Formulieren beliebiger Ziele.

[Entscheidungen und Zustandsnachweise](evidence/pt11/exploration11ap/life.json) · [Erste Linie im Detail](evidence/pt11/exploration11ap/events16521.json) · [Alle Lernverläufe](evidence/pt11/exploration11ap/trajectory.json)

## 2 · Was hielt der Bestätigung stand?

Je Linie wurde die am häufigsten vorgeführte Frage gewählt, bevor wir ihre Treffgenauigkeit auf den gesperrten Aufnahmen kannten. Für alle Vergleiche lagen danach dieselben 360 Ereignispaare von zwei Personen vor. Kleinere mittlere quadratische Fehler in den 32 Zielkoordinaten sind besser. Die Angaben sind auf fünf Nachkommastellen gerundet.

| Linie | Direkter Spezialist | Bisheriges Antwortmittel | Zeitlich verschobene Antworten beim Lernen | Letzten Zielzustand fortschreiben | Bestätigt |
| --- | ---: | ---: | ---: | ---: | --- |
| 16521 | 0,09362 | 0,14367 | 0,17580 | **0,02766** | Nein |
| 16522 | 0,16220 | **0,11781** | 0,16512 | verdeckt | Nein |
| 17521 | 0,13925 | 0,14305 | 0,16278 | **0,02766** | Nein |
| 17522 | 0,13349 | **0,11562** | 0,14205 | verdeckt | Nein |

Bei 16521 liegt der Fehler 34,8 % unter dem Vergleich mit dem Antwortmittel. Das Fortschreiben des letzten Armzustands liegt jedoch bei beiden Personen deutlich vor dem Schüler. Das vollständige Netz mit drei Ansichten erreicht 0,09362. Bei gleicher Folge und verdeckten übrigen Eingängen erreicht der linke Arm allein 0,08699, Rumpf und rechter Arm zusammen 0,11090. Ein zusätzlicher Nutzen aller drei Ansichten ist nicht belegt.

Ordnen wir jedem Ziel eine zeitlich unpassende Vorhersage derselben Person und Tätigkeit zu, steigt der Fehler von 16521 von 0,09362 auf 0,09797. Die korrekte Zuordnung enthält damit ein kleines zeitliches Signal. Bei der Suche nach dem exakten Ereignis unter 60 Aufnahmen derselben Tätigkeit gewinnt der Schüler 10 von 360 Vergleichen, das Fortschreiben 23. Ein Verständnis der Bewegungsdynamik ist ungeklärt.

**Die Prüfaufgabe beeinflusst die Rangfolge.** Auf den vier bevorzugten Fragen schlagen alle vier freien Linien die zyklische Verteilung ihrer Abfragen. Über sämtliche Fragen gewinnen sie nur 25 von 75 Vergleichen mit dieser Verteilung. Im Mittel über die vier Linien und darin gleich gewichtet über die jeweiligen Fragen beträgt der Fehler 0,22568 gegenüber 0,19710 beim zyklischen Üben. Das einfache Antwortmittel erreicht sogar 0,13609. Nur zwei von 75 Spezialisten schlagen es direkt. Gleichzeitig schlagen 71 die Ausbildung mit falsch zugeordneten Antworten. Auswahl der Lieblingsfrage, Breite, Nutzen richtiger Paarungen und absoluter Vorhersagegewinn sind verschiedene Befunde.

[Bestätigung](evidence/pt11/exploration11ap/confirm.json) · [Vergleiche je Person und Tätigkeit](evidence/pt11/exploration11ap/control.json)

## 3 · Wie viel tragen frühere Erfahrungen und die Wahlstrategie bei?

Nach der Hälfte liefen vier Kopien mit denselben bis dahin bekannten Fragen, Mittelwerten und Erinnerungen weiter. Die Statistik der Wahl bewertet bisherige Erträge. Ein Zurücksetzen löscht diese Bewertung, während das Fragenangebot bestehen bleibt. Alle Varianten haben 360 weitere Gelegenheiten.

| Spezialisten | Wahlstatistik | Mittlere Zahl späterer Abfragen | Fehler auf allen Fragen | Fehler auf den vier bevorzugten Fragen |
| --- | --- | ---: | ---: | ---: |
| Behalten | Behalten | 170,00 | 0,22568 | **0,13214** |
| Behalten | Neu begonnen | 215,25 | **0,21668** | 0,13456 |
| Neu begonnen | Behalten | 108,50 | 0,25869 | 0,20330 |
| Neu begonnen | Neu begonnen | 134,00 | 0,23842 | 0,19162 |

In beiden Vergleichen verbessert das Behalten der Spezialisten den mittleren Fehler. Die bisherige Wahlstatistik hemmt im Mittel die Breite und begünstigt bei erhaltenen Spezialisten die bevorzugten Fragen leicht. Die veränderte Zahl der Abfragen gehört hier mit zum Effekt. Für den Gesamtvergleich zählt der rückblickend aus der freien Linie bestimmte Zielbestand. Bei bislang ungeübten Fragen gibt ein fehlender Spezialist den Nullvektor aus.

**Nachträgliche Kontrolle mit identischen Erfahrungen.** Wir spielten nur die tatsächlich abgefragten Beispiele der zweiten Hälfte in derselben Reihenfolge mit und ohne ältere Spezialisten ein. Von 39 schon zuvor geübten Fragen waren 37 mit Vorerfahrung besser. 34 wurden in beiden Hälften geübt. Bei diesen 34 sank der mittlere Fehler von 0,27583 nach Zurücksetzen auf 0,20991 mit Vorerfahrung. Für alle 34 war die Richtung gleich. Bei den übrigen fünf gab es keine neue Übung, drei profitierten vom Behalten. Die 36 erst später begonnenen Fragen waren mit und ohne früheren Stand identisch. Bei diesen Zahlen zählt jede Frage einmal. Die Fragen teilen Personen und Aufnahmen. Sie sind keine unabhängigen Wiederholungen.

[Vier Kopien je Schüler](evidence/pt11/exploration11ap/transfer.json) · [Identische spätere Abfragen](evidence/pt11/exploration11ap/isolate.json)

## 4 · Wo ist die Erfahrung nutzbar?

Wir haben denselben neuen linearen Ausgang auf jeweils denselben selbst beschafften Beispielen gelernt. Der vorherige Zustand bleibt dabei eingefroren. Für den Vergleich mit untrainierten Spezialisten wird die identische anfängliche Zufallsbelegung verwendet. Jede Zeile mittelt erst über die Fragen eines Schülers und dann über die vier Schüler.

| Eingabe des neuen Ausgangs | Fehler |
| --- | ---: |
| Aufbereitete Sensoreingaben direkt | **0,09610** |
| Zufällige Gewichte der vorgeschalteten Wahrnehmung | 0,09686 |
| Wahrnehmung nach Grundausbildung | 0,10603 |
| Wahrnehmung am Ende von PT11AO | 0,10929 |
| Innere Einheiten der Spezialisten vor ihrer ersten Aktualisierung | 0,10858 |
| Innere Einheiten der Spezialisten nach ihren Aktualisierungen | 0,10853 |

Bei 38 von 75 Fragen hilft die Anpassung der inneren Spezialistenmerkmale gegenüber derselben Initialisierung. Im Mittel beträgt der Vorteil nur 0,00004. Ein neu angepasster Ausgang kann bereits mit den anfänglichen Merkmalen viel erreichen. Das ist ein Befund über die Auslesbarkeit mit einem neuen Lerner. Welche einzelnen Gewichte welche Information speichern, bleibt offen. Der frühere PT11AO-Vorteil beim Erlernen neuer Klassen wiederholt sich für diese andere Art der Vorhersage nicht.

Bei 16521 allein verbessert ein neu gelernter Ausgang an den inneren Einheiten den Fehler von 0,09362 auf 0,05627, ein Ausgang an den ursprünglichen Eingabemerkmalen auf 0,03024. Reine Kalibrierung erreicht 0,09151. Langsameres Trainieren des Ausgangs liefert 0,13798 und ein eingefrorener Ausgang 0,16393. Die Stärke des neuen Lesers ist kein Nachweis einer spontan gezeigten Fähigkeit.

## 5 · Konsequenz für die nächste Runde

Alle vier Ausgangszustände, 2.880 Entscheidungen und die Übergänge der sechs Abschnitte ließen sich reproduzieren. Vier komprimierte Endstände wurden exportiert und wiederhergestellt. Für die spätere Nutzung steht ein [lokaler Export](../scripts/resume11ap.py) aus den nachgewiesenen Verläufen bereit. Die 8.704 Textprüfungen je Linie, die seltenen und abhängigen Wege, Kern und Herkunft stimmen mit dem bisherigen Stand überein. Der Neuaufbau nach Entzug einer Aufnahme blieb auch bei veränderten gesperrten Daten gleich. Kein Spezialist wurde gelöscht, zusammengelegt oder in den Weltbildkern übernommen.

**Empfehlung.** Erfahrungen behalten und die Rückmeldung selbst zum Gegenstand eigener Versuche machen. Der Schüler könnte beispielsweise die eigene Vorhersage mit einer einfachen selbst beschafften Alternative vergleichen und später überprüfen, welche Einschätzung tragfähig war. Ein erneuter Versuch sollte den Nutzen einer selbst gewählten Änderung auf späteren Ereignissen und bei gleicher Zahl von Antworten messen. [Vorschlag für PT11AQ](ACTIVE_ROADMAP.md).
