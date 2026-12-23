# PT11AQ · Wann lohnt sich zusätzliches Nachdenken?

23. Dezember 2026 · [Vorhaben vor dem Lauf](PT11AQ_PLAN.md) · [Aufbau und Wiederaufnahme](COURSE11AQ.md) · [Nachrechnung](evidence/pt11/depth11aq/summary.json) · [Dory als Gast](DORY2_ASSESSMENT.md) · [Roadmap](ACTIVE_ROADMAP.md)

**Der Nutzen weiterer Schritte hängt von der Aufgabe ab.** Bei der Videovorhersage verbessert der vierte Durchlauf alle vier Schüler gegenüber dem schnellen Pfad und gegenüber einem separat für einen Schritt trainierten Modell. Bei der Sensorvorhersage verliert der vierte Durchlauf in allen vier Linien. Die Aufteilung der Rechenzeit und die Verdichtung im Traum erreichen ihre vorab festgelegten Ziele in keinem der beiden Medien. Der frühere Zustand wurde daher bei keinem Schüler ersetzt.

| Vorab geprüfte Frage | Sensoren | Video |
| --- | ---: | ---: |
| Vier Schritte besser als beide Ein-Schritt-Vergleiche | 0 von 4 | 4 von 4 |
| Dasselbe auf der reservierten Tätigkeit bzw. Kamera | 0 von 4 | 4 von 4 |
| Gelernte Stoppentscheidung besser als beide Kostenkontrollen | 1 von 4 | 0 von 4 |
| Schneller Pfad nach Traum besser als vor dem Traum, mit vertauschtem Lehrer und nach echter Wiederholung | 1 von 4 | 0 von 4 |

Gezählt werden Linien, die alle Vergleiche der jeweiligen Zeile gewinnen. Für einen Hinweis in einem Medium müssen mindestens drei Linien und der Mittelwert gewinnen. Die vier Linien teilen ihre Ereignisse. Eine Verbesserung über beide Medien ist nicht nachgewiesen. NVIDIA-Gewichte waren an diesen Versuchen nicht beteiligt.

## 1 · Weiterlernen mit den vier früheren Spezialisten

Für die Sensoraufgabe liegen je Schüler 336 Lernfälle, 168 Entwicklungsfälle und 196 Prüffälle vor. Die Mehreingangsfrage von 16521 und die Einzelfrage von 17521 betreffen den linken Arm. 16522 und 17522 schließen aus dem Rumpf auf das rechte beziehungsweise linke Bein. Die Skala ist der mittlere quadratische Fehler in den 32 Beobachtungskoordinaten. Kleinere Werte sind besser.

| Linie | Alter Spezialist | Nur einfach trainiert | Gemischt, ein Schritt | Gemischt, vier Schritte | Nach Traum, ein Schritt | Nach Wiederholung echter Antworten |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 16521 | 0,10521 | 0,05755 | 0,05632 | 0,05833 | 0,05788 | 0,05594 |
| 16522 | 0,13256 | 0,03763 | 0,03737 | 0,03790 | 0,03726 | 0,03842 |
| 17521 | 0,14342 | 0,05390 | 0,05335 | 0,05462 | 0,05415 | 0,05238 |
| 17522 | 0,08579 | 0,04553 | 0,04319 | 0,04688 | 0,04550 | 0,04203 |
| Mittel | 0,11675 | 0,04865 | **0,04756** | 0,04943 | 0,04870 | **0,04719** |

**Was bringt die zusätzliche Verarbeitung?** Bei gleicher Zahl von Aktualisierungen verbessert gemischtes Training den schnellen Pfad bei allen vier Linien im Mittel um 2,25 %. Der Vergleich mit gleicher Zahl von Besuchen des rekurrenten Blocks und mehr einfachen Updates erreicht 0,05374. Hier profitieren drei von vier vom gemischten Training. Weder Vergleich gleicht die gesamte Laufzeit an. Der alte Spezialist hatte die 336 neuen Lernfälle noch nie gesehen. Sein Abstand zum neuen Zustand ist kein isolierter Vorteil der Rekurrenz.

Beim Anwenden derselben trainierten Gewichte steigt der Fehler von 0,04756 auf 0,04814, 0,04885 und 0,04943 für ein bis vier Durchläufe. Bei acht liegt er bei 0,05097. In 294 der 784 Einzelvergleiche gewinnt der vierte Durchlauf gegen den schnellen. Die mittlere Leistung jeder einzelnen Linie fällt. Ein gelerntes Tor hilft dagegen in allen vier Linien gegenüber der konstanten Schrittweite bei vier Durchläufen. Der Fehler sinkt von 0,05243 auf 0,04943.

**Kann der Schüler das vorab erkennen?** Die Entscheidung benötigt im Mittel 1,80 Durchläufe. Mit Schrittpreis erreicht sie 0,04839. Die eingabeunabhängige Zuteilung desselben Budgets erreicht 0,04820, die anhand von Entwicklungsfällen gewählte feste Tiefe 0,04776. Nur eine der vier Linien schlägt beide. Der Stoppmechanismus spart gegenüber pauschal vier Schritten Rechenwege, seine Fallauswahl ist noch nicht zuverlässig.

**Übertragung.** Auf bekannten Tätigkeiten anderer Personen erreicht der schnelle Pfad 0,03727 gegenüber 0,06743 für das Antwortmittel. Auf der zuvor reservierten Tätigkeit 18 liegt er mit 0,10927 hinter dem Antwortmittel mit 0,10461. Auch die einfache Fortschreibung des letzten Armzustands bleibt mit 0,03012 besser als beide Armspezialisten. Der frühere Verdacht einer überlegenen Bewegungsvorhersage bleibt damit offen.

**Ein möglicher Spezialfall.** Betrachtet man nur die 35 Armereignisse mit starker Veränderung, erreicht 16521 einen Fehler von 0,07875 und 17521 von 0,07525 gegenüber 0,08322 für das Fortschreiben. Bei den übrigen 161 Ereignissen erreicht Fortschreiben dagegen 0,01858 gegenüber durchschnittlich 0,05002 im schnellen Netz. Beide Linien teilen die Ereignisse. Die Gruppe wird anhand der späteren Abweichung vom Fortschreiben gebildet und enthält damit gerade dessen schwierige Fälle. Der Schüler hat die Gruppe nicht vorausgesagt. Ob er einen Wechsel rechtzeitig erkennen kann, braucht neue Daten und eine Entscheidung vor der Zielbeobachtung.

**Was geschieht beim Träumen?** Die richtige Zuordnung der Lehrerantworten hilft gegenüber einer Vertauschung mit 0,07403. Doch der schnellere Schüler wird nach dem Traum im Mittel schlechter als vor dem Traum. Nur 16522 übertrifft alle drei Vergleiche. Auch der tiefe Pfad der Traumkopie verschlechtert sich im Mittel von 0,04943 auf 0,05092. Im Training bleibt die tiefste Lehrerreferenz unverändert.

**Warum die Kopien wichtig sind.** Auf den 338 früher selbst angeforderten Beispielen der Linie 16521 steigt der Fehler im neu trainierten Zweig von 0,05769 auf 0,08233 und nach dem Traum auf 0,08637. Diese alten Beispiele sind keine unabhängige Prüfung. Sie machen einen Verlust im neuen Zweig sichtbar. Bei den anderen drei Linien sinkt der Fehler auf ihren früheren Antworten nach der Wachphase. Alle vier Originale bleiben abrufbar.

## 2 · Lohnt sich eine zunächst unergiebige Übung?

Bei 97 von 384 einzeln untersuchten Übungen wechselt nach vier weiteren Lernschritten das Vorzeichen des gemessenen Nutzens. 177 von 288 bei begrenztem Budget ausgelassenen Gelegenheiten hätten auf den separaten Gegenkopien einen späteren Vorteil gehabt. Der mittlere spätere Vorteil über alle 288 beträgt nur 0,000198. Diese Übungsfälle teilen sich Folgeschritte und Messungen. Aus der Anzahl folgt kein allgemeiner Nutzen jeder zusätzlichen Abfrage.

| Verfahren zur Auswahl von 72 aus 144 Angeboten | Mittlerer Prüfungsfehler |
| --- | ---: |
| Bisheriger Vergleich mit dem Antwortmittel, an die Auswahl angepasst | **0,06081** |
| Geschätzter unmittelbarer Übungsnutzen | 0,06254 |
| Geschätzter Nutzen nach vier weiteren Schritten | 0,06211 |
| Selbst angepasste Mischung beider Schätzungen | 0,06255 |
| Eingabeunabhängige Reihenfolge | 0,06263 |

Die eigene Mischung gewinnt bei einer von vier Linien gegen alle Alternativen. Bei der Vorhersage des späteren Nutzens ist selbst die einfache Annahme von null Veränderung mit einem mittleren quadratischen Fehler von 0,00001800 besser als die Mischung mit 0,00002272. Ein wichtiger Unterschied zu PT11AP ist das gleiche Antwortbudget. Der frühere Vergleich führte dort zu vielen Auslassungen. Wenn lediglich die Reihenfolge der Auswahl bei gleicher Zahl von Antworten zählt, schneidet sein angepasstes Signal hier am besten ab. Die frühere Auslassungszahl allein beweist daher keine schlechtere Lehre.

## 3 · Was bei echten Videofolgen anders ist

Die Aufgabe ist eine Bewegungsvorhersage auf einem groben räumlichen Raster. 16 sichtbare Bilder bilden den Eingang. Der Schüler schätzt die mittlere Bewegungsstärke in den folgenden fünf Bildern für 32 Bildbereiche. Für diese neue Aufgabe entsteht ein privater Spezialist mit Zugang zu den aufbereiteten Bildern und dem bisherigen Bildweg. Das ist eine erste Prüfung zeitlicher Vorhersage. Sie liefert keine Aussage über das Erkennen der Absicht einer Person oder das sprachliche Erklären eines Films.

| Bestand | Ereignisse | Ausschnitte |
| --- | ---: | ---: |
| Training | 140 | 1.398 |
| Entwicklung | 33 | 428 |
| Prüfung | 78 | 1.050 |

Die Ausschnitte und Ansichten desselben Ereignisses zählen nicht als unabhängige Bestätigungen. Die zwei Prüfpersonen kommen beim Training und der Entwicklung nicht vor. Eine Kamera bleibt zusätzlich zurückgehalten. Bei ihr entstehen 210 der 1.050 Prüfausschnitte. Der Fehler wird in den skalierten Videokoordinaten berechnet.

| Vergleich | Fehler |
| --- | ---: |
| Nur ein Schritt trainiert, 320 Updates | 0,011033 |
| Gemischt trainiert, ein Schritt | 0,011097 |
| Zwei Schritte | 0,010798 |
| Drei Schritte | 0,010733 |
| Vier Schritte | 0,010738 |
| Acht Schritte außerhalb der Trainingsspanne | 0,010792 |
| Vier Schritte, konstante Korrekturstärke | 0,010674 |
| Gelernte Stoppentscheidung | 0,010789 |
| Schneller Pfad nach Traum | 0,010975 |
| Schneller Pfad mit vertauschten Lehrerantworten | 0,014089 |
| Schneller Pfad nach Wiederholung echter Antworten | 0,010443 |
| Nur ein Schritt trainiert, 1.040 Updates bei gleicher Zahl der Blockbesuche | 0,010339 |
| Letzte beobachtete Bewegung fortschreiben | 0,010680 |
| Direkter linearer Ausgang auf denselben Eingaben | **0,009638** |

**Was das positive Ergebnis trägt.** Vier Durchläufe senken gegenüber einem Durchlauf am selben Netz den Fehler um 3,23 %. Auf der zurückgehaltenen Kamera sinkt er von 0,017518 auf 0,017024. Auch dort reicht der Vorteil für alle vier Linien. Gegenüber dem separat trainierten einfachen Netz bei 320 Updates beträgt der Vorteil im Gesamtbestand 2,67 %. Der vierte Durchlauf gewinnt in 2.748 von 4.200 Einzelvergleichen. Drei Durchläufe sind im Mittel bereits geringfügig besser als vier. Die Rangfolge der Vergleiche mit dem direkten linearen Ausgang und mit der längeren einfachen Ausbildung begrenzt die Aussage. Eine grundsätzlich überlegene Architektur ist nicht nachgewiesen.

**Wechsel und ruhige Phasen.** In den 290 Ausschnitten mit stärkerer Abweichung vom letzten Zustand erreicht der vierte Durchlauf 0,024349 gegenüber 0,031020 für das Fortschreiben. Bei den übrigen 760 erreicht er 0,005545 gegenüber 0,002919. Die Einteilung verwendet wie bei den Sensoren das spätere Ziel. Ein brauchbarer Wechselmechanismus müsste die passende Methode ohne diese Information bestimmen.

**Kann das System selbst die Tiefe wählen?** Im Mittel werden 2,71 statt vier Schritte ausgeführt. Der Fehler steigt gegenüber vier Schritten um 0,47 %. Einschließlich der angesetzten Schrittkosten erreicht die gelernte Wahl 0,010926, eine zufällige Zuteilung bei gleicher Tiefenverteilung 0,010955 und der auf Entwicklungsdaten gewählte feste Vergleich 0,010874. Die gelernte Verteilung nutzt das Budget etwas besser als die zufällige Verteilung im Mittel. Sie übertrifft in keiner Linie beide Kontrollen. Die Kosten sind ein Versuchsmaß und keine gemessenen Sekunden.

**Bleibt die Verbesserung nach dem Traum?** In allen vier Linien verbessert sich der schnelle Videozweig nach 120 zusätzlichen Lernschritten mit den eigenen tieferen Vorhersagen. Das ergibt im Mittel 1,10 % weniger Fehler als vor dem Traum. Die Wiederholung der echten Antworten bringt 5,90 % und gewinnt in jeder Linie gegen den Traum. Die zusätzlichen Lehrerdurchläufe verursachen dabei selbst Rechenaufwand. Ob der Vorteil gegenüber dem Zustand vor dem Traum nach längerem Weiterlernen erhalten bleibt, wissen wir noch nicht.

## 4 · Was bleibt geschützt?

Alle 75 PT11AP-Spezialisten wurden auf je 720 früheren Gelegenheiten verglichen. Alle 54.000 Ausgaben stimmen überein, darunter 13.680 bei selten geübten Fragen. Auch die 34.816 Textvergleiche und die Nachweise für Kern, Herkunft sowie seltene und abhängige Wege sind unverändert. Neustart während des Trainings und Neuaufbau des gemischten Sensorzweigs ohne einen entzogenen Fall wurden geprüft. Wach- und Traumzweige lassen sich getrennt rekonstruieren. Keine automatische Zusammenlegung, keine Änderung des Weltbildkerns und kein PT12.

**Empfehlung.** Die Fähigkeit zur Korrektur behalten und den Schüler künftig auch die Ausgangsmethode wählen lassen. In dieser Runde konnte er zwischen Rechentiefen wählen. Die Entscheidung zwischen Fortschreiben, direkter Auslese und rekurrentem Netz traf er noch nicht. Eine Lehrerausgabe sollte sich gegenüber einfacheren Alternativen bewähren, bevor sie das eigene Netz unterrichtet. Der [Dory-Vorschlag](DORY2_ASSESSMENT.md) trennt einen abschaltbaren Gast von einer Gewichtsübernahme.

[Einzelmessungen](evidence/pt11/depth11aq/score.json) · [Schleifen und Zustände](evidence/pt11/depth11aq/run.json) · [Wahl](evidence/pt11/depth11aq/value.json) · [Gegenversuche](evidence/pt11/depth11aq/trial.json) · [Auslassungen](evidence/pt11/depth11aq/missed.json) · [Schutz](evidence/pt11/depth11aq/guard.json) · [Text und Kern](evidence/pt11/depth11aq/core.json)
