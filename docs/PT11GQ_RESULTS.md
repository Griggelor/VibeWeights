# PT11GQ · Welcher späte Kauf lohnt noch?

[Vorabplan](PT11GQ_PLAN.md) · [Plan der Nachprüfung](PT11GQ_REPEAT_PLAN.md) · [Wertschätzung und Optimierung](../src/vibeweights/value11gq.py) · [Versuch](../scripts/value11gq.py) · [Hauptlauf](evidence/pt11/selection11gp/value11gq.json) · [Wiederholung](evidence/pt11/selection11gp/repeat11gq.json) · [Nachrechnung](evidence/pt11/selection11gp/verify_gq.py)

**Ein Teil der Verbesserung kommt vom Sparen.** Der Empfänger erreicht gegen den festen [GG-Plan](PT11GG_RESULTS.md) +76 und +399 Nettopunkte. Gegen die gleiche flexible Auswahl ohne gelernte Korrektur kippt der Vorsprung von +217 auf −135. Eine generelle Überlegenheit des Lernkopfs ist damit offen.

## Unterricht

Je Start bilden 16 FK-Arbeitskopien fünf Gruppen mit 1, 1, 2, 4 und 8 Mitgliedern. Die Erstkäufe sind bindend. Nach den ersten Nutzungen kann der Empfänger mit der neuen FY-Prognose die restlichen Mittel neu aufteilen oder sparen. Der Entwickler hat vier Unterrichtswege und die zwölf Merkmale vorgegeben. Der Kopf lernt den zusätzlichen Ertrag einer einzelnen Frage gegenüber der weiter verfügbaren freien Antwort. Nur den tatsächlich ausgeführten Weg bewerten. Dazu zählen auch Ausfälle, seltene Schlüssel und wiederholte Nutzungen.

Aus 240 Gruppen der Starts 880–927 gingen zufällig 64 an den festen Plan, 72 an die aktualisierte Prognose, 54 an die mittlere Nachfrage und 50 an den Verzicht auf alle späteren Käufe. Der Versuch hält vor der Ziehung fest, welche Wege dieselbe Frage kaufen. Der beobachtete Fehler gegenüber der anfänglichen Ertragsschätzung wird durch die Gesamtwahrscheinlichkeit der ausgeführten Handlung geteilt. Verzicht korrigiert den Vergleich in Gegenrichtung. Ein anderer Kauf liefert keine Korrektur für diesen Vorschlag. Die 2.671 so gebildeten Zeilen enthalten auch Nullbeiträge und sind innerhalb einer Gruppe abhängig.

Eine lineare Regression mit Regularisierung 32 korrigiert die auf mittlerer Nachfrage beruhende Rechnung. Ein ganzzahliger Optimierer maximiert den korrigierten Ertrag abzüglich Preis mit höchstens einem Kauf je offener Frage. Gleichstand bei geringerem Einsatz gewinnt. Alle Kombinationen der angebotenen Aktionen sind zugelassen, auch wenn sie in keinem ursprünglichen Plan gemeinsam vorkamen. Im Versuch können nur die drei Planer Aktionen vorschlagen. Der Optimierer nimmt beliebig viele Vorschläge an. Die Zusammenstellung setzt additive Wirkungen voraus.

## Prüfung auf getrennten Starts

Netto zählt jede richtige Anwendung einen Punkt, jede falsche kostet vier und jeder Einsatz seinen Preis. Offene Antworten zählen null. Die beiden Spalten mit Sieg und Niederlage zählen aus Sicht des gelernten Verfahrens ganze Starts. Für das Hauptziel muss zusätzlich der Vorsprung nach Abzug der beiden besten Startdifferenzen positiv bleiben.

| Weg | Netto 928–959 | Sieg / Niederlage | Netto 960–999 | Sieg / Niederlage |
|---|---:|---:|---:|---:|
| Gelernt | 86.275 | – | 115.102 | – |
| Fest | 86.199 | 20 / 12 | 114.703 | 26 / 14 |
| Aktualisiert | 85.662 | 24 / 8 | 114.672 | 25 / 13 |
| Mittlere Nachfrage | 85.972 | 22 / 9 | 114.886 | 23 / 16 |
| Spätere Käufe auslassen | 84.455 | 25 / 7 | 113.229 | 33 / 7 |
| Flexibel ohne Korrektur | 86.058 | 16 / 14 | 115.237 | 15 / 24 |
| Flexibel nach FY | 85.872 | 23 / 9 | 114.878 | 25 / 15 |
| Sofortnutzen | 85.763 | 22 / 10 | 114.341 | 24 / 16 |
| FK mit FY | 84.899 | 25 / 7 | 113.196 | 27 / 13 |
| Gleiche Ausgabe, alte Nachfrage | – | – | 114.878 | 18 / 18 |
| Gleiche Ausgabe, neue Nachfrage | – | – | 114.770 | 25 / 14 |

Im ersten Lauf bleiben gegenüber dem festen Plan ohne die zwei besten Starts +23 Punkte. Im zweiten Lauf sind es +268. Die beiden zusätzlichen Vergleichswege erhalten pro Gruppe den tatsächlich ausgegebenen zweiten Betrag. Der Vorteil der Auswahl beträgt dann +224 und +332, bereinigt +125 und +193. Gegen den ersten dieser beiden Wege fehlt die Mehrheit der Starts. Die unveränderten Gewichte bestehen somit nur die erste Gesamtprüfung.

| Lauf und Weg | Richtig | Falsch | Offen | Zuvor richtige verloren | Selten richtig / falsch | Bezahlt | Ausfälle | Änderungen ggü. fest |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Erstlauf gelernt | 105.866 | 4.251 | 217.563 | 6.244 | 8.538 / 416 | 2.587 | 534 | 523 |
| Erstlauf fest | 106.261 | 4.267 | 217.152 | 6.154 | 8.557 / 414 | 2.994 | 646 | 0 |
| Nachprüfung gelernt | 138.804 | 5.104 | 265.692 | 7.554 | 9.963 / 688 | 3.286 | 662 | 665 |
| Nachprüfung fest | 139.300 | 5.222 | 265.078 | 7.322 | 9.989 / 714 | 3.709 | 774 | 0 |
| Nachprüfung flexibel | 138.626 | 5.087 | 265.887 | 7.592 | 9.972 / 698 | 3.041 | 605 | 940 |

Bei einem Fehlerpreis von zwei bzw. acht beträgt der Nettovorteil gegenüber fest im Hauptlauf +44 bzw. +140, im zweiten Lauf +163 bzw. +871. Gegen flexibel ohne Korrektur sind es +127 und +397, dann −101 und −203. Für Gruppen mit 1, 2, 4 und 8 Aufgaben betragen die Abstände gegenüber fest +66, +9, −19, +20 und in der Nachprüfung +87, +27, +95, +190. Die beiden Einzelgruppen je Start sind zusammengefasst. Das sind Auswertungen derselben Entscheidungen ohne neue Optimierung.

## Gegenproben und Grenzen

Die [unabhängigen Tests](../tests/test_guard11gq.py) zeigen, weshalb ein Ertrag an seine konkrete Aufgabe gebunden sein muss. Negative und boolesche Positionen, verschobene Nutzungen mit gleicher Gesamtzahl, eine vertauschte Reihenfolge oder die Änderung des Starts bzw. der Welt konnten die Zuordnung verfälschen. Der Empfänger prüft jetzt die vollständige beobachtete Belegung und die ursprüngliche Zuordnung vor der Bewertung. Neue Läufe liefern dieselben Messdateien. Der externe Prüfer stellt die Regression mit rationaler Rechnung sowie Gebühren, Häufigkeiten und Vergleiche aus protokollierten Zeilen wieder her. Für die Erzeugung dieser Zeilen aus den FT- und FK-Vorarbeiten ist der vollständige [Nachbau](COURSE11GP.md) erforderlich. Keine Anwendung auf der aktiven Population.
