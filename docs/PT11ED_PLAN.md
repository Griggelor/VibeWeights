# PT11ED · Auswahl nach Handlungskosten

Vorabfestlegung vor Sichtung der neuen Reserve. Die DU-Lehrmenge mit 48 maskierten Angeboten, DV-Reihenfolge, Starts 0 bis 31, sechs Anfangsantworten und zwölf weitere verschiedene Fragen bleiben gleich. Die Auswahl sieht nur maskierte Angebote und bereits erhaltene Antworten. Die vier Kontrollen sind DV-Festreihenfolge, Zufall, Unsicherheit und Vorschau. Die geschichtete DV-Kontrolle entfällt.

## Hypothese und Verfahren

Unsicherheit allein kann eine Frage bevorzugen, deren Antwort nur gesperrte Vorhersagen beeinflusst. Die neue Regel maximiert den negativen Abstand der beiden besten Rollenwerte der Frage plus die erwartete Kostenersparnis auf allen anderen freien Angeboten und allen bisherigen Antworten zusammen. Die Ersparnis ist eine Summe in Kostenpunkten mit Gewicht eins pro Fall. Gleichstand nach Rundung auf zwölf Stellen entscheidet der kleinste Index.

Die sechs möglichen Antworten werden wie in DV mit Softmax der dreifachen aktuellen Werte gewichtet. Für jede Antwort berechnet die DV-Vorschau die geänderten Rollenwerte. Sperre oder Abstand bis einschließlich 0,25 kostet eins. Sonst kostet eine falsche Antwort fünf und eine richtige null. Bei bestätigten Beispielen zählt die tatsächliche Abweichung vom erhaltenen Unterricht. Bei freien Angeboten schätzen wir die Fehlerwahrscheinlichkeit jeweils vor und nach dem simulierten Schritt durch eins minus den größten Softmax-Anteil des jeweiligen Stands. Das ist eine unkalibrierte Annahme. Höhere Sicherheit kann einen tatsächlichen Fehler verdecken. Gesperrte Fragen bleiben als Unterricht erlaubt. Drei getrennte Abtragungen ignorieren in der Auswahl jeweils die Sperren, den Zuschlag von vier für Fehler oder sämtliche bestätigten Beispiele. Der Leser bleibt unverändert.

## Entscheidung und Gegenproben

Primär zählen 24 neue ED-Formen. Erfolg verlangt niedrigere Gesamtkosten und höchstens gleich viele Fehler wie jede der vier Kontrollen bei korrekten Auskünften. Dieselbe Bedingung auf beiden alten Gruppen mit je zwölf Formen ist zusätzlich für einen übergreifenden Vorteil nötig. Keine Nachjustierung an Ergebnissen. Pro Form und Start zählt eine normalisierte Rollenentscheidung vor der Schlussregel. Namen und Verben dienen der Konsistenzprüfung. Die 32 Starts sind keine unabhängigen neuen Texte.

Separat vertauscht die Lehrfunktion bei der siebten Antwort beide Rollen. Alle elf weiteren Fragen werden unter dieser Fehlinformation neu gewählt. Danach prüfen wir Falschstand, Korrektur und Entfernung der siebten Antwort auf dieser Folge. Wiederaufnahme und Korrektur müssen bytegleich zum Neuaufbau mit richtiger siebter Antwort auf derselben Folge sein. Der Vergleich mit dem ungestörten Lauf erfasst zusätzlich Änderungen der Fragenauswahl. Wir zählen auch tatsächliche Entscheidungswechsel bei zuvor bestätigten Lektionen und Änderungen der Auswahl durch Abtragung. Die Wiederholung berechnet sämtliche Auswahlen und Modelle erneut.
