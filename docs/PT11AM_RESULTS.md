# PT11AM · Kann VibeWeights lernen, sich bessere Übungen zu stellen?

23. Dezember 2026 · [Vorab festgelegter Messplan](PT11AM_PLAN.md) · [Selbstlernen](SELF11AM.md) · [Aufbau und Wiederholung](COURSE11AM.md) · [Ergebnisse als JSON](evidence/pt11/experience11am/summary.json) · [Roadmap](ACTIVE_ROADMAP.md)

**Eine gelernte Übungsmethode lässt sich in diesem Versuch weitergeben.** Ein zweiter Schüler bekommt nur die Erzeugungsparameter. Nach Unterricht in anderen Fächern erinnert er sich im Mittel etwas besser als mit den Startwerten des Erzeugers oder mit zufälliger Wiederholung. Die Methode bremst das Vergessen. Sie stellt den Ausgangsstand noch nicht wieder her. Die beiden anderen Hauptziele bleiben offen. Die eigene Erfahrung reicht bislang weder für zuverlässige Vorhersagen nach einem Umbau noch für eine bessere Wahl des Prüfaufwands.

## 1 · Aus eigenen Lernfolgen Übungen erzeugen

Die vier Erzeuger lernten aus den Übungsfolgen auf Rumpfsignalen. Neue Schüler verwendeten die Methode für andere Tätigkeiten, Arm- und Beinsignale und Bilder. Sie erhielten keine Beispiele oder Wahrnehmungsgewichte der Vorgänger. Im Hauptversuch zählen vier Schüler mit je drei geübten Fächern. Niedrigere mittlere Kreuzentropie ist besser. Der Ausgangswert ist 0,67065.

| Verfahren | Sofort | Nach 16 weiteren Schritten | Siege der gelernten Methode im späteren Vergleich |
| --- | ---: | ---: | ---: |
| Gelernte Übungserzeugung | 0,61317 | **0,71660** | – |
| Gleicher Erzeuger mit Startwerten | 0,61156 | 0,72182 | 6/12 |
| Zufällige Wiederholung | **0,59450** | 0,73987 | 8/12 |
| Schwierige Beispiele | 0,62007 | 0,72124 | 5/12 |
| Keine Übung, nachträglich geprüft | 0,67065 | 0,78591 | 8/12 |

Das Kriterium für den mittleren späteren Verlust ist erfüllt. Der Vorteil gegenüber der ungelernten Methode konzentriert sich im Hauptversuch auf den Arm (0,43725 gegenüber 0,48526). Bei Bildern (1,02411 gegenüber 1,01263) und Bein (0,68844 gegenüber 0,66756) liegt die gelernte Methode zurück. Auch in den **beiden jeweils anderen Fächern** liegt sie im Mittel leicht zurück (0,63440 gegenüber 0,62994). Eine allgemeine Verbesserung des gesamten Schülers ist damit offen.

**Nachträgliche Stabilitätsprüfung.** Vier eingefrorene Methoden, je acht zusätzliche Schüler mit anderen Startwerten und Reihenfolgen, dieselben Daten. Vor der Übung 0,69678. Später 0,73717 mit gelernter Methode, 0,74390 mit Startwerten, 0,76527 mit zufälliger Wiederholung, 0,77456 bei Auswahl schwieriger Fälle und 0,78220 ohne Übung. Die gelernte Methode gewinnt 53/96 Vergleiche gegen ihre Startwerte und 58/96 gegen Zufall. Direkt nach der Übung liegt Zufall erneut vorne. Diese 96 Vergleiche teilen vier Methoden und dieselben Prüfbeispiele. Sie sind kein unabhängiger Nachweis für neue Domänen.

Für jede übertragene Methode waren 912 vorgelagerte Lernschritte nötig. Die Übungsform ist begrenzt auf Auswahl und Mischung bestätigter Beispiele. Die Erfahrung stammt aus den Folgen eigener Versuche. Offene Erfindung neuer Lehrformen, längerfristiges eigenständiges Lernen und die Verbindung mit dem Selbstmodell stehen aus.

## 2 · Das eigene Verhalten nach einem Umbau vorhersagen

96 Eingriffe mit jeweils zwei anderen Fächern. Kleinere Fehler und größere Trefferzahlen sind besser. Die erste Spalte misst den quadratischen Fehler der vorhergesagten Ausgabebewegung, multipliziert mit einer Million.

| Informationsquelle | Fehler × 10⁶ | Richtige Verlustrichtung | Brier-Wert für Klassenwechsel |
| --- | ---: | ---: | ---: |
| Aktueller Bauplan | 4,11 | 133/192 | 0,01898 |
| Alter Bauplan | 20,52 | 41/192 | 0,01977 |
| Ohne Bauplan | 8,88 | 130/192 | 0,01904 |
| Eigene Beobachtung | 11,46 | 121/192 | 0,01939 |

Das Erfahrungsmodell korrigiert viele Folgen der alten Mitteilung. Die neutrale Annahme ohne Bauplan bleibt genauer. 127 von 192 Messungen weichen um mehr als 0,25 von der mitgeteilten Kopplung ab. Das sind Hinweise auf mögliche Widersprüche, keine direkten Messungen von Gewichtsanteilen. Der Verlauf bleibt nach dem Neuladen und der Rücknahme der jeweils letzten Beobachtung exakt erhalten.

**Nachträgliche Aufteilung.** Beim ersten Eingriff je Fach nach jedem Umbau beträgt der Fehler der eigenen Schätzung 24,33 gegenüber 8,70 ohne Bauplan (48 Fälle). Bei den nächsten Eingriffen sinkt er auf 7,17 gegenüber 8,94 (144 Fälle). Die Richtung stimmt dann 102-mal gegenüber 104-mal. Ein möglicher Ansatz ist, die Gültigkeit alter Beobachtungen selbst einzuschätzen. Das Modell wusste bislang weder, wann die Wege umgebaut wurden, noch wie lange es seiner letzten Beobachtung trauen sollte.

## 3 · Zusätzliche Information bezahlen

| Vorgehen | Tatsächliche Wahl | Späterer Verlust bei durchgängig festem Vorgehen |
| --- | ---: | ---: |
| Direkt | 52 | **0,86471** |
| Kleine Probe | 33 | 0,86760 |
| Ausführliche Probe | 6 | 0,87681 |
| Rückfrage | 4 | 0,87780 |
| Verzicht | 1 | 0,92110 |

Die gelernte Wahl erreicht 0,87116. Eine nachträgliche Auswahl mit Kenntnis der Lösungen käme auf 0,85420. Die 96 Entscheidungen verbrauchen 1.390 Übungs-, 114 Probe- und 16 Antworteinheiten von 1.536 verfügbaren Einheiten. Einmal verzichtet der Schüler. Er nutzt alle fünf Möglichkeiten, schlägt den festen direkten Weg aber nicht. [Erwerbs- und Kontrollkosten](SELF11AM.md) werden getrennt gezählt. Der Versuch zeigt die Folgen einzelner Entscheidungen auf Kopien. Die gewählten Wege schreiben die gemeinsame Lernbiografie noch nicht fort.

## Weitere Prüfungen der sechs Roadmap-Punkte

**Fachwechsel.** 20 Hauptkurse mit jeweils 480 Fachblöcken. In der vorab gewählten Variante mit Zuteilung nach Fehler ergeben sich nach dem Grundunterricht bei der Benennung 549/768 Bild-, 644/768 Arm- und 607/768 Beintreffer. Die Beziehungsaufgaben verwenden vier künstliche Regeln mit ausgeglichenen Antwortklassen und anderen Klassenkombinationen in der Prüfung.

| Antworten im Ziel | 8 | 16 | 32 | 64 | 128 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Brückenfragen | 2.435 | **2.700** | 2.921 | 2.878 | 2.873 |
| Unsicherheit | 2.161 | 2.391 | 2.385 | 2.395 | 2.802 |
| Kombination | 2.251 | 2.225 | 2.616 | 2.668 | 2.965 |
| Kombination mit 16 zusätzlichen Quellantworten | 2.433 | 2.446 | 2.402 | 2.279 | 2.370 |

Maximal 4.096 Treffer je Zelle. Der kombinierte Ansatz verliert beim festgelegten Budget von 16. Bei idealer Wahrnehmung läge die Kombination mit 2.919 vor 2.810 Brückentreffern. Ein vom Lehrer vorgegebener Vergleich unterschätzt hier die Schwierigkeit, mit unsicheren eigenen Wahrnehmungen umzugehen. Ohne Vorunterricht erreichen 11 von 16 Vergleichen einmal 75 %, zwei halten die Grenze bis über sämtliche späteren Budgets, Pausen und den Entzug (ab 32 bzw. 128 Antworten). Mit Vorunterricht erreichen neun die Grenze, einer hält sie ab 64 plus 16 Antworten. Kein gemeinsamer dauerhafter Erfolg, keine nachgewiesene Ersparnis.

**[Objektlage und Handlungen](OBJECT11AM.md).** 4.180 zeitlich abhängige Fenster, 119 mit mindestens 20 mm Bewegung und 3.731 außerhalb der Zielnähe. Für die Roboter 1, 3, 4 und 5 liegen die mittleren Positionsfehler der gewählten Modelle bei 15,87 / 55,71 / 26,92 / 9,42 mm. Bei der Ruheannahme sind es 3,62 / 4,25 / 11,29 / 4,46 mm. Drei Prüfungen scheitern, eine bleibt mangels positiver Zielfälle offen. Kontakt ist ein Kraftindikator. Es fehlt eine unabhängige Messung der tatsächlichen Lage und ein belegter Ortswechsel.

**[Zusätzliche Beobachtungen](OBSERVATION11AM.md).** Auf 88 Spuren mit 14.095 bewerteten Bildern fordert der Schüler 450 Suchen an. 4.613 richtige und 5.204 fremde Zuordnungen ergeben nach Kosten −620,394 gegenüber −661 ohne zusätzliche Suche und −768,509 mit fester Suche. Das relative Kriterium ist erfüllt. Der Nutzen bleibt negativ, und es gibt 14 zusätzliche Fremdzuordnungen gegenüber dem bisherigen Weg. Auf 77 gepaarten IXMAS-Aufnahmen fordert der Schüler die zweite Kamera nie an. Sein Nutzen beträgt 9 wie bei der ersten Kamera, gegenüber 7 bei der fünften, 16,84 mit beiden und 24,84 beim nachträglich auswählenden Lehrer. Die Kamerawahl scheitert.

**[Expansion und Verdichtung](SWITCH11AM.md).** 63 stabile und 28 revidierte Paare sind prüfbar. Alle 91 Kandidaten erzeugen Fehler. In den repräsentativen Fällen stehen rund 8.075 vorhergesagten Fehlern 7.937 tatsächliche gegenüber. Bei gezielter Widerlegung sind es 4.064 erwartete und 6.602 tatsächliche Fehler. Auf seltenen Fällen weichen 4.295 von 11.024 Ausgaben ab. PT11AL hatte auf denselben Fällen 3.194 Abweichungen. Alle 91 Kopien wurden zurückgesetzt. Alle alten Wege bleiben erhalten.

## Entscheidung

Eines der drei Hauptkriterien ist erfüllt. Bei den ergänzenden Prüfungen ist nur der relative Nutzen der Regionssuche höher als bei beiden festen Verfahren. Die Schutzprüfungen, Neustarts und Wiederholungen nach Entzug bestanden. Die neue Methode bleibt ein Forschungsbefund. Keine Übernahme in den Weltbildkern, keine Löschung von Experten und keine Versetzung zu PT12.

**Offen für die gemeinsame Planung.** Unter welchen Bedingungen darf ein Schüler nach einer Grundausbildung selbst eine Erfahrung auswählen, dafür eine Übung entwickeln, ihre Wirkung vorhersagen und sie nach späteren Folgen ändern? Besonders wichtig ist, ob der dabei entstehende Lerneffekt über einzelne Aufgaben hinaus erhalten bleibt. [Planungsstand](ACTIVE_ROADMAP.md) · [Messdaten](evidence/pt11/experience11am/) · [Journal](DEVELOPMENT_LOG.md)
