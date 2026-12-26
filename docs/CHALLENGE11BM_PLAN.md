# PT11BM · Unabhängige Probe der Rückfragewahl

Vor der ersten Wertung festgelegt. Die Entwicklung erhält den Ablauf erst nach Festlegung ihrer Auswahlregel. Die Prüffrage lautet, ob eine einzige Regel auf anderen Lückenpaaren auch nach häufigeren Änderungen weniger Auskünfte braucht als einfachere Regeln. Gegenhypothese ist ein Vorteil nur bei der vertrauten Aufteilung oder auf Kosten der stabilen Folgen.

## Aufbau

Je acht neue Sitzungen in fünf Bedingungen. Jede Sitzung mischt Fahrt und Versand in drei Abschnitten zu je 24 Aufgaben pro Fach. Anders als bei BL sieht man den Zeitpunkt des Halts oder die Freigrenze. Es fehlen Tempo und Beobachtungszeit bzw. Warenwert und Porto. Der Lernende erhält den strukturierten Aufgabentext und anschließend ausschließlich die tatsächlich erfragten Auskünfte als Text. Keine Übergabe von Abschnitt, Sollwert, Restkosten oder nicht erfragten Feldern. Ein gemeinsamer Zustand pro Sitzung, kein Zurücksetzen an Abschnittsgrenzen.

Je Fach und Abschnitt acht positive Fälle, die immer zwei Angaben brauchen. Sonst genügt entweder eine Nullangabe zur Fahrt oder beim Versand das Erreichen der Freigrenze bzw. kostenloses Porto. Pro Fach und Sitzung bestimmt die Startrichtung, welche Frage bei 87,5 % der potenziell einzügigen Fälle hilft. Richtungen beider Fächer sind entgegengesetzt. Die sichtbaren Werte stammen abschnittsweise aus getrennten Restklassen modulo drei. Innerhalb eines Abschnitts dürfen Werte wiederkehren. Die verdeckte Schwelle liegt bei 35 oder 65 Prozent des Fachbereichs. Jede Seite kommt zwölfmal je Fach und Abschnitt vor.

| Bedingung | Wann kehrt die bevorzugte Frage um? |
|---|---|
| stabil | Nie |
| Wechsel | Im zweiten Abschnitt, danach zurück |
| Kontext | Oberhalb der verdeckten Schwelle |
| Kombination | Oberhalb der Schwelle, zusätzlich im mittleren Abschnitt |
| Zufall | Unabhängige Münzwürfe anstelle einer bevorzugten Frage |

Gleiche sichtbare Reihenfolgen und gepaarte Zufallsfolgen. Der erste Abschnitt ist für stabil und Wechsel sowie für Kontext und Kombination jeweils identisch. Bei gleichem Start müssen die Entscheidungen bis einschließlich der ersten Frage des zweiten Abschnitts übereinstimmen. Sonst abbrechen und Ursache klären.

## Auswertung

Vergleich mit der festen BC-Wahl, BL, BL ohne Abwertung alter Erfahrungen, derselben kumulativen Zählung getrennt bei der vorgegebenen **Mitte** des Wertebereichs und einem Wechsel nach erfolgloser Erstfrage je Lückenpaar. Pro Verfahren 5.760 vollständige Textdialoge über die Dialogklasse. Keine HTTP-, Neustart- oder Sprachprüfung in dieser Messung. Fehler, vorzeitige Ergebnisse, falscher Adressat, zusätzliche oder fehlende Lernpunkte und unvollständige Dialoge brechen den Lauf ab. Keine Aussonderung schwieriger Fälle.

Primär zählt die Summe **aller** Auskünfte einschließlich Anlauf über die vier strukturierten Bedingungen. Vorteil in dieser Mischung nur bei weniger Auskünften als jede einzelne Kontrolle und gegenüber dem insgesamt stärksten Vergleich bei mindestens sechs der acht gepaarten Startwerte. Zusätzlich Kosten je Bedingung, Abschnitt, Fach und Startwert ausweisen. Die stärkere Aussage eines durchgängigen Vorteils verlangt weniger Auskünfte als jede Kontrolle in jeder strukturierten Bedingung. Die Zufallsbedingung separat berichten, ein dortiger Rang ist kein Erfolgsnachweis. Keine Gleichsetzung mit Rechenzeit oder einem Lernfortschritt der Grundgewichte.

Der [Versuch](../scripts/challenge11bm.py) lässt sich mit `PYTHONPATH=src:scripts OPENBLAS_NUM_THREADS=1 python scripts/challenge11bm.py` ausführen. JSON auf der Standardausgabe. Kein Netz oder externer Lehrer.
