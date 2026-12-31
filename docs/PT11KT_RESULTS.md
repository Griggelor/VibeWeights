# PT11KT · Eine eigene Rückmeldung genügt hier noch nicht

**Die unmittelbare Rückmeldung verbessert die Wahl gegenüber derselben Ziehung ohne Lernen nicht.** Der Unterschied beträgt im Mittel −0,344 richtige Antworten auf 15.360 Anwendungen. Bei zwei Schritten Verzögerung sind es −0,375. Beide Ergebnisse sind klein. Gegen die einfachere feste halbe Beimischung fehlen rund 28 Treffer. Die vorab gesetzte Hürde ist verfehlt.

[Festlegung](https://github.com/Griggelor/VibeWeights/commit/2583db0c60d597fb211675c1f91961c0492b31b4) · [Plan](PT11KT_PLAN.md) · [Lernregel](evidence/pt11/lease11kk/choice_kt.py) · [Archiv](evidence/pt11/lease11kk/kt.json) · [Nachrechnung](evidence/pt11/lease11kk/verify_kt.py) · [Auswertung](evidence/pt11/lease11kk/report_kt.py) · [Tests](evidence/pt11/lease11kk/test_kt.py).

## KT.1 bis KT.4 · Was sich während der Folge ändert

Der Regler erhält aus [KS](PT11KS_RESULTS.md) die Empfehlungen der gelernten Wahl mit und ohne Geometriemerkmale sowie die Möglichkeit, lokal zu bleiben. Er wählt eine Methode und erfährt nur, wie viele der 16 ausgegebenen Antworten richtig waren. Er sieht weder die Einzelbilanz der Reparaturen und Schäden noch ungewählte Ergebnisse. Nur die gesonderte Kontrolle mit vollständiger Rückmeldung erhält jede abweichende Prognose. In der Wiedergabe liegen alle Antworten bereits vor. Eingesparte Vorgänge sind aus der Pfadwahl gezählt, keine Laufzeitmessung.

Für jeden der 16 Empfänger dieselbe Abfolge von zwölf Lektionen unter fünf Quellenverläufen und zwei Zeitfolgen des **Strategiefeedbacks**. Der lokale Kopf erhält wie in KS stets den bereits aufgelösten Unterricht vor der nächsten Lektion. Damit unterscheidet sich die langsame Uhr von [KM](PT11KM_RESULTS.md). Es sind weiterhin nur 3.072 verschiedene Aufgaben. Die 32 Ziehungen pro Verlauf bestimmen den Mittelwert, die 16 Schulen sind die Vergleichseinheiten.

## KT.5 · Vergleich bei gleichen Fragen

| Methode | Treffer sofort | Treffer verzögert | Zusätzliche Vorhersagen je Zeitlage |
|---|---:|---:|---:|
| Nur die gewählte Antwort lernen | 5.957,969 | 5.957,938 | 0 |
| Gleiche Zufallswahl ohne Lernen | 5.958,313 | 5.958,313 | 0 |
| Erfahrung über den Wechsel behalten | 5.958,094 | 5.958,156 | 0 |
| Alle unterschiedlichen Empfehlungen auflösen | 5.958,813 | 5.958,469 | 24.272 |
| Stimmenmehrheit | 5.931 | 5.931 | 0 |
| KS mit Geometrie | 6.008 | 6.008 | 0 |
| KS nur mit Unterrichtsmenge | 6.008 | 6.008 | 0 |
| KS ohne Merkmale bzw. feste Hälfte | 5.986 | 5.986 | 0 |
| Feste gegenseitige Zuordnung | 5.991 | 5.991 | 0 |
| Rein lokal | 5.895 | 5.895 | 0 |

Bei direkter Meldung 260,938 Reparaturen und 197,969 Schäden gegenüber lokal, bei später 260,594 und 197,656. Wird jeder Schaden vierfach gezählt, fällt der Saldo auf −530,938 und −530,031. Hier wurde die **für einfachen Fehlerpreis** gewählte Methode nachträglich strenger bewertet. Eine tatsächliche Wahl mit vierfachem Preis wurde in KS getrennt geprüft.

Gegen die Zufallswahl ohne Lernen fünf gewonnene und neun verlorene Schulen in beiden Zeitlagen. Nach Weglassen der beiden besten Schuldifferenzen bleiben −0,781 bzw. −0,719. Gegen die geometriegestützte Wahl vier Siege und zwölf Niederlagen in beiden Zeitlagen. Nach Weglassen der beiden besten Schulen bleiben −60,75 bzw. −60,781. Die [vollständige Tabelle](evidence/pt11/lease11kk/report_kt.py) gibt dieselben Größen für alle festen Wege und Kontrollen aus. Die Diagnose mit zusätzlicher Rückmeldung liefert weniger als einen zusätzlichen Treffer gegenüber dem Hauptverfahren. Eine Verbesserung durch den Informationsgewinn ist damit für diesen Ablauf nicht belastbar belegt.

## KT.6 · Fehler und Gegenprüfungen

Die erste Auswertung benannte die vollständige Zuordnung und die Kontrolle mit vollständiger Rückmeldung beide mit demselben Kurzschlüssel. Dadurch entstanden doppelt gezählte Treffer und fehlende Zusatzkosten in der Berichtstabelle. Die getrennten Rohdaten blieben korrekt. Die Auswertung trennt jetzt die Namen und prüft sowohl die gemeinsame lokale Basis als auch die Vollständigkeit der Kosten.

Zwei getrennte Implementierungen stimmen über 800 zusammengefasste Läufe mit 25.600 Verläufen und 307.200 Methodenwahlen in Pfadprüfsummen und Summen überein. Sieben wiederholbare Tests prüfen insbesondere die Auswirkungslosigkeit ungefragter Antworten, den Zeitpunkt jeder Meldung und alte Stimmen nach Wechsel. Die erste synthetische Auswertung lehnte eine unpassende Kombination des echten und des künstlichen KR-Archivs ab. Mit der richtigen Vorgängerdatei war sie bytegleich zur Gegenrechnung.

Die Trefferzahl allein enthält auch die Schwierigkeit der Lektion. Sie liefert wenig Auskunft über Unterschiede zwischen eng benachbarten Verfahren. Damit ist eine prüfbare Anschlussfrage, ob gezielte Vergleiche bei vorhergesagter Uneinigkeit mehr bringen als die hier auf jede Anfrage verteilte Erkundung. Die Simulation verändert weder Einsatzkopf noch aktive Population.
