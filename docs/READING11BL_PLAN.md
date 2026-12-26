# PT11BL · BI1 · Sprachrollen vor der Rückfrage

## Vorbefund und Hypothese

Basis cdea7e46. Vor der Änderung reproduziert mit `PYTHONPATH=src:scripts python scripts/reading11bc.py`. Die geschlossene Grammatik löst keine der 27 freien Fachaufgaben. Der Leser BC löst 9, 8 und 5 von je 9. Im Fall C6 setzt er fälschlich den tatsächlichen Warenwert auf 50 Euro. Die Passage „unter 50 Euro Warenwert“ beschreibt hier einen Tarif. Aus dem konstruierten Frame folgt zwingend der falsche Direktwert null. B6 verliert die anaphorische Gebühr, C4 verwechselt zwei Geldrollen, C2 bindet Zeiten anhand der Nähe zu einem Halt und C1 erkennt nach casefold die Gleichförmigkeit nicht mehr. Selbst bei A6 und B3 verdeckt die reine Wertung „Rückfrage“ einen fehlenden Hinweis auf die gleichförmige Fahrt.

Hypothese für einen separaten, regelbasierten Leser. Lokale sprachliche Bindung von Beträgen und Zeiten mit einer Konsistenzprüfung über den gesamten Text beseitigt diese Fehler. Gegenhypothese ist eine scheinbare Verbesserung durch Worttreffer, die auf nahe Gegenbeispiele falsch antworten. Alle drei alten Autoren gelten ausdrücklich als Entwicklungsmaterial. Keine neuen Bestätigungstexte für Entwurf, Fehlerkorrektur oder Schwellenwahl verwenden.

## Prüfkriterien vor der Umsetzung

- Alle 27 alten Fachfälle mit richtiger Handlung, bei Ergebnissen absolute Toleranz 1e-8, bei Lücken zusätzlich richtiges Feld und richtige Quelle. Alle neun Fremdfälle ablehnen. Geschlossene Grammatik, alter Leser, geprüfter BB-Stand und BC-Politik bleiben als Vergleich erhalten.
- Neue eigene Gegenproben auf exakte Frames. Beträge und Reihenfolge tauschen, unterhalb, auf und oberhalb der Schwelle prüfen, fehlenden Kaufbetrag offen lassen. Stopp und Beobachtungsende unabhängig variieren. Achse, Vorzeichen und Fehlerquote einzeln ändern. Umschrift und Format sollen die Sachlage erhalten.
- Unbekannte Zielgröße, ungebundene Zahlen, ungültige Einheiten, widersprüchliche Angaben, nicht modellierte Vergleiche und mehrdeutige Korrekturen dürfen keine Direktzahl erzeugen. Keine Zuordnung über die letzte freie Stelle. Eine widerspruchsfreie doppelte Nennung derselben Tarifgrenze darf keinen Kauf erfinden.
- Schnittstelle `vibeweights.reading11bl.prose(raw)` liefert nach externer Formatabtrennung einen BC-Frame oder ValueError. Antworten und Rückfragen kommen unverändert von BC. Keine Trainingsänderung, externen Dienste, Satzschlüssel oder Sollantworten im Produktpfad.
- Primärnachweis auf unbekannten Texten und Entscheidung zur Studio-Nutzung separat nach Einfrieren des Lesers. Erfolg auf diesen Entwicklungsdaten allein erlaubt keine Freigabe und keinen Schluss auf allgemeines Sprachverständnis.
