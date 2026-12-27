# PT11CW · Was erkennt der Empfänger an seinen eigenen Unsicherheiten?

**Acht gezielte Nachfragen fanden vier der acht Fehler in der neuen Liste. Die Änderung an acht Gewichtswerten korrigierte die vier Fälle, beschädigte aber einen weiteren.** Die Zahl unbegründeter Rückwärtsantworten stieg von 286 auf 306. Die ungeprüfte Übernahme scheidet aus. [CX](PT11CX_PLAN.md) untersucht das konkrete Gegenbeispiel.

[Plan vor der Auswertung](PT11CW_PLAN.md) · [Frageauswahl](../src/vibeweights/questions11cw.py) · [Gewichtsänderung](../src/vibeweights/revise11cw.py) · [Messprogramm](../scripts/review11cw.py) · [Einzelwerte und Neustart](evidence/pt11/review11cw/review.json) · [Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/52105150939)

## Aufbau

Nach Entzug der R2-Dateien wurde das [CT-Paket](PT11CT_RESULTS.md) über den aus dem vorigen Lauf bekannten Fingerabdruck gebunden. Der wiederholte CT–CV-Bericht war einschließlich der 40 Zählungen und aller Wortergebnisse bytegleich. Die Ausführung verwendet jetzt explizit tatsächlich ausgeführte Experten, damit auch bei auf null gewichteten Routen die Arbeitszählung stimmt.

Pro vorgegebenem Thema wählte VibeWeights zwei der acht Wörter mit dem geringsten absoluten Abstand zur eigenen Entscheidungsgrenze. Das sind keine geschätzten Wahrscheinlichkeiten. Die vorab festgelegten Antworten simulieren eine fehlerfreie Quelle. Die Auswahl kennt die Wortliste und ihre Themen, keine Pole oder Schlussziele. Für den Vergleich mit Zufall werden je Thema gleich viele Wörter gezogen. Weil jede Schlussaufgabe zwei verschiedene Themen benutzt, lassen sich die vier möglichen Kombinationen einer Prüfung exakt gewichten. Der Vergleichswert ist ein Erwartungswert und keine Bewertung der statistischen Signifikanz.

Für jede Überarbeitung erhält der Empfänger die 32 geschützten Fitwörter und genau acht Auskünfte. Bereits richtige Bewertungen bleiben auf ihrem alten Score. Falsch bewertete Wörter bekommen als Ziel den korrekten Pol mit dem Median der absoluten themeneigenen Ankerscores. Der kleinste euklidische Eingriff in die beteiligten Tokengewichte ergibt sich aus dem linearen Gleichungssystem der Tokenhäufigkeiten. Inkompatible Gleichungen und nach der FP32-Rundung verfehlte Vorgaben führen zur Ablehnung. Beide Durchgänge starten unabhängig mit dem Original. Die Gewichtsänderung braucht weder die Einbettung noch einen Rückruf beim Spender.

## Primäre Prüfung mit 32 weiteren Wörtern

| Variante | Worttreffer | Richtige von 768 zwingenden Rückwärtsschlüssen | Unbegründete von 2.304 offenen Rückwärtsfragen |
|---|---:|---:|---:|
| Unverändert | 24 | 386 | 286 |
| Acht unsichere Wörter zurückhalten | 20 und 8 Enthaltungen | 302 | 166 |
| Acht zufällige Auskünfte als genaue Einzelausnahme, Erwartungswert | 26 | 472,125 | 223,875 |
| Acht gezielte Auskünfte als genaue Einzelausnahme | 28 | 630 | 234 |
| Dieselben Auskünfte in eigenen Gewichten | 27 | 606 | 306 |

Gefragt wurde nach mammoth, oversized, sprinting, zippy, polar, blazing, rustling und muffled. Dass die gezielte Auskunft mehr Treffer erzielt, reicht nach unserem vorab festgelegten Kriterium nicht. 234 unbegründete Schlüsse liegen über dem Zufallsvergleich von 223,875. Auch der Vergleich mit einer einfachen Ausnahme geht für die Änderung der Gewichtsmatrix verloren. Die bei den 24 früheren Kontrollwörtern beobachtete Stabilität hat diesen Kollateralschaden innerhalb der neuen Liste nicht erfasst.

## Bekannte Liste und Übertragung

Auf den 32 bereits in CV gemessenen Wörtern fand die Auswahl drei Fehler gegenüber 1,75 bei Zufall. Sieben geänderte Gewichte erreichten wie die Einzelausnahmen 28 statt 25 Treffer, 584 statt 432 zwingend richtige und 184 statt 288 unbegründete Rückwärtsantworten. Keine der 24 alten CS-Entscheidungen und keine ungefragte CV-Entscheidung kippte. Auf der neuen CW-Liste erreichte dieses nur mit CV korrigierte Modell vor jeder dortigen Rückmeldung wieder 24 Treffer, 386 richtige und 286 unbegründete Rückwärtsantworten. Damit ist kein Nutzen auf weiteren Wörtern gezeigt.

Der ursprüngliche und beide bearbeiteten Zustände wurden nach einem weiteren Prozessstart auf allen 120 Wörtern anhand ihrer jeweiligen Ausgabeprüfsummen reproduziert. Das Experiment lässt den ursprünglichen Stand intakt. Auch bei acht Auskünften muss die Freigabe zusätzlich prüfen, ob der Vorschlag andere Entscheidungen verändert. Mehr richtige Einzelwörter garantieren keine zuverlässigeren Folgeschlüsse.
