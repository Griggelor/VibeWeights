# PT11AM Konkurrierende Beobachtungen

## Vorab festgelegte Prüfung

Die Wahl soll nur zusätzliche Beobachtung anfordern, deren erwarteter Nutzen ihren Preis übersteigt. Der Vergleich besteht nur, wenn der gesamte bezahlte Nutzen die beste feste verfügbare Strategie übertrifft. Die Ergebnisse sind getrennt nach Szenen und Aufnahmearten auszuweisen. Das Verfahren ist ein Versuch und kein Nachweis vor seiner Auswertung.

## Natürliche Verdeckung in MOT16

Für jede Person beginnt die erste geeignete natürliche Verdeckung mit einem bekannten Anker und einer älteren Position. Das Versuchsprotokoll verwendet die bestehenden Lehrerannotationen zur Auswahl der Episode und zur Bewertung. Die Suchentscheidung sieht weder diese Annotationen noch den Zeitpunkt der Rückkehr. Ab dem verdeckten Bild wird jedes annotierte Bild bis zum Ende der Spur bewertet, auch bei späterer Verdeckung. Ein Bild wird für dieselbe Person nur einmal gezählt. Die Methoden erhalten die gleichen öffentlichen Detektionen und dieselbe Frist des jeweiligen Bilds. Es gibt keine Aktualisierung des Ankers.

Wenn die bisherige Methode sich enthält, darf die Regionalsuche um die vorhergesagte Position angefordert werden. Die Auswahl hängt nur von Enthaltung und vergangener Zeit ab. Für jede Prüfszene werden die mittleren Folgen aus den sechs anderen Szenen geschätzt. Ein Treffer zählt plus eins, eine Fremdzuordnung minus eins. Fehlversuch und Enthaltung zählen null. Jeder zusätzlich berechnete Regionsdeskriptor kostet 0,001. Bei nicht positivem geschätztem Zusatznutzen wird verzichtet. Gemeldet werden Treffer, Fremdzuordnungen, Fehlversuche, Enthaltungen, Suchläufe, Deskriptoren und Nutzen für gelernte Wahl, bisherigen Weg und feste Suche. Die Gegenrechnung aller Optionen erzeugt zusätzliche Rechenarbeit. Die berichteten Kosten betreffen die jeweils gewählte Strategie. Die Referenz benötigt keine Zukunftskenntnis und keine Zielbox zur Wahl.

## Gepaarte natürliche IXMAS-Aufnahmen

Beide Kameras zeigen dieselbe Handlung derselben Aufnahme. Es werden keine künstlichen Blockaden eingeführt. Die erste Kamera ist immer die Ausgangsbeobachtung. Ein auf anderen Personen kalibriertes Verfahren entscheidet anhand des Abstands der ersten Scores, ob es Kamera fünf abruft. Bei Abruf werden beide Scores addiert. Die Entscheidung erfolgt vor dem Auslesen der zweiten Kamera. Der Zugriff auf Kamera fünf kostet 0,08 und jede richtige oder falsche Antwort zählt plus beziehungsweise minus eins.

Die Vergleiche verwenden alle dieselben Prüfszenen. Kamera eins und Kamera fünf sind getrennte feste Einzelquellen. Die feste Doppelkamera zahlt den Zusatzpreis. Die Lehrerreferenz liest beide und wählt nach Kenntnis der Lösung die richtige Antwort unter den zwei Einzelquellen und der Kombination, sofern vorhanden. Sie ist eine nachträgliche obere Schranke und keine verfügbare Strategie. Kameraabrufe werden pro Strategie tatsächlich ausgeführt und gezählt. Die Prüfung umfasst alle natürlichen Paare, auch wenn keine Kamera sinnvoll hilft.

Die Szene allein und nicht die Lösungsmarke bestimmt die Wahl. Trainingspersonen, Kalibrierpersonen und Prüfpersonen sind getrennt. Der zusätzliche Rechenaufwand für die getrennte Auswertung der Gegenverfahren gehört nicht zum gewählten Ablauf. Die festen Kosten sind Versuchsannahmen und keine Zeitmessung. Das Ergebnis gilt nur für die gewählten Daten, Merkmale und Preise.

## Aufruf

`PYTHONPATH=src:scripts OPENBLAS_NUM_THREADS=1 python scripts/track11am.py mot.zip`

`PYTHONPATH=src:scripts OPENBLAS_NUM_THREADS=1 python scripts/questions11am.py views.zip`

`PYTHONPATH=src:scripts OPENBLAS_NUM_THREADS=1 python -m unittest discover -s tests -p test_observation11am.py`
