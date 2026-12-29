# PT11FQ · Trägt die Zuordnung der Bewertungen?

[Festlegung vor der neuen Prüfung](PT11FQ_PLAN.md) · [Lernverlauf FK](PT11FK_RESULTS.md) · [Wiedergabe und Vergleich](../scripts/credit11fq.py) · [Tests](../tests/test_credit11fq.py) · [Daten](evidence/pt11/feedback11fk/credit11fq.json) · [Gegenrechnung](evidence/pt11/feedback11fk/verify_credit.py)

**Das Hauptziel ist verfehlt.** Bei üblicher Nachfrage schützt der gelernte Kopf vor mehr Fehlern als die gemeinsame Planung, hält dafür aber zu viele richtige Antworten zurück. Auch die gezielt gestörte Kontrolle ist im Mittel besser. Bei wechselnder Nachfrage dreht sich das Ergebnis. Dieser Wechsel ist dem Kopf während der Wahl unbekannt.

## Identischer Lernverlauf, drei verschiedene Köpfe

Die vorangegangene [Messung](evidence/pt11/feedback11fk/outcome11fk.json) ist vor der Folgeprüfung im [Commit 95284300](https://github.com/Griggelor/VibeWeights/commit/9528430013a83b67f81a7b9375ea8fafa9f83b14) festgeschrieben. Die Versuchsleitung hat die Gegenproben und die Aufgaben vorgegeben. Die 48 Gewichte je Kopf entstehen aus beobachteten Handlungen und ihren Bewertungen.

1. Alle Angebote für 768 Entscheidungen aus dem früheren Verlauf werden erneut aufgebaut. Beim Wiederaufbau gibt es keine neuen Antwortkäufe. Der Kopf muss vor jedem Start denselben Fingerabdruck liefern. Pro Wahl müssen Preis, Zahl eigener Fragen, gewählter Plan, Auswahlwahrscheinlichkeit, Zahl der Unterschiede und Vorgangskennung übereinstimmen. Fehlende, verzögerte und nicht erhobene Auskünfte behalten diesen Status. Auch der letzte Kopf stimmt überein. Eine zweite, direkte Berechnung aller 663 verwendeten Zeilen ergibt exakt dieselben Gewichte wie die fortlaufende Aufnahme.
2. Die erste Kontrolle verteilt die 396 bekannten Wahrheitswerte mit Zufallsstart 464 innerhalb der jeweiligen Handlung neu. Von 186 Bewertungen zum Beibehalten ändern sich 68, von 129 zur Kontrolle 18 und von 81 zum Neuunterricht 20. Insgesamt wechseln 106 Wahrheitswerte. Die Anteile richtiger Antworten je Handlung, frühere Käufe, spätere Nutzung, Schweigen und fehlende Beobachtungen bleiben gleich. Die Zuordnung zu den einzelnen Merkmalen ändert sich. Die Summe der nach Nutzung gewichteten Werte kann sich dabei ändern.
3. Die zweite Kontrolle verwendet die ursprünglichen Wahrheitswerte und setzt jedes Zeilengewicht auf eins. Die feste Regularisierung 16 bleibt stehen. Damit ändert sich auch das Gewicht des Unterrichts gegenüber der Regularisierung. Die Kontrollen haben keinen eigenen, von ihren Vorhersagen gesteuerten Lernverlauf. Gemessen wird, was sich bei derselben Aufzeichnung anders lernen lässt.
4. Die Prüfung umfasst 32 weitere Starts 464–495 mit je 16 Fällen. Alle drei Köpfe wählen für jeden Fall vor dem ersten Kontakt. Nur die beiden Grundpläne werden je Fall ausgeführt und nach Neustart der jeweiligen Modellkopie geprüft. Der Prüfablauf liest dafür die gespeicherten Bytes im selben Prozess neu ein. Die bereits festgelegte Wahl bestimmt die abzurechnende Kopie. Insgesamt 1.024 Ausführungen mit 6.026 simulierten Ausgabeeinheiten. Kein Rückfall wegen unterschiedlicher Ausgaben.

## Was ändert sich tatsächlich?

Je Verfahren 3.013 Ausgabeeinheiten für 512 Fälle mit 327.680 späteren Anwendungen pro Nachfragefolge. Die Vergleichsgruppe mit fester Aufteilung ist zugleich die Entscheidung des untrainierten FK-Kopfes vor Erkundung. Die letzten beiden Spalten zählen gegenüber FK den Wechsel der Planbezeichnung und eine tatsächlich abweichende Zahl richtiger oder falscher Anwendungen.

| Verfahren | Eigene Prüfungen / fehlende Antworten | Üblich richtig / falsch | Wechsel richtig / falsch | Andere Wahl | Andere Bilanz üblich / Wechsel |
|---|---:|---:|---:|---:|---:|
| FK | 1.124 / 316 | 120.787 / 2.753 | 85.018 / 2.838 | – | – |
| Feste Aufteilung | 1.024 / 311 | 120.849 / 2.956 | 85.092 / 3.244 | 164 | 130 / 132 |
| Gemeinsam | 767 / 308 | 122.200 / 2.936 | 85.941 / 3.262 | 348 | 178 / 171 |
| Vertauscht | 892 / 300 | 121.654 / 2.834 | 85.684 / 3.134 | 206 | 170 / 170 |
| Ungewichtet | 1.197 / 315 | 120.510 / 2.719 | 84.818 / 2.795 | 41 | 40 / 36 |

Die Köpfe wählen 164-mal, 254-mal bzw. 123-mal den gemeinsamen Plan. Sie kennen den späteren Bedarf nicht. Die 206 unterschiedlichen Entscheidungen gegenüber der Vertauschung belegen einen Einfluss der Zuordnung. Unter üblicher Nachfrage verliert FK gegenüber gemeinsamer Wahl 1.413 richtige Anwendungen und verhindert 183 Fehler. Bei wechselnder Nachfrage verliert er 923 richtige Anwendungen und verhindert 424 Fehler. Bei vier Punkten je Fehler genügt nur der zweite Tausch.

| Nachfrage und Fehlerpreis | FK | Aufteilung | Gemeinsam | Vertauscht | Ungewichtet |
|---|---:|---:|---:|---:|---:|
| Üblich 2 | 225,158 | 224,486 | 227,203 | 226,535 | 224,750 |
| Üblich 4 | 214,404 | 212,939 | 215,734 | 215,465 | 214,129 |
| Üblich 8 | 192,896 | 189,846 | 192,797 | 193,324 | 192,887 |
| Wechsel 2 | 154,965 | 153,523 | 155,111 | 155,109 | 154,742 |
| Wechsel 4 | 143,879 | 140,852 | 142,369 | 142,867 | 143,824 |
| Wechsel 8 | 121,707 | 115,508 | 116,885 | 118,383 | 121,988 |

Nettopunkte je 640 Nutzungen. Fehlerpreise zwei und acht ändern nur die Auswertung. Der Unterricht verwendet unverändert vier. Für den Hauptpreis zählt die folgende Gegenrechnung den Vorteil von FK je Start. Die beiden stärksten Startvorteile werden für jeden Vergleich separat entfernt.

| Vergleich | Üblich G / U / V | Abstand / ohne zwei | Wechsel G / U / V | Abstand / ohne zwei |
|---|---:|---:|---:|---:|
| Aufteilung | 23 / 3 / 6 | +750 / +373 | 23 / 4 / 5 | +1.550 / +1.058 |
| Gemeinsam | 7 / 4 / 21 | −681 / −904 | 19 / 4 / 9 | +773 / +329 |
| Vertauscht | 11 / 4 / 17 | −543 / −626 | 15 / 4 / 13 | +518 / +129 |
| Ungewichtet | 12 / 17 / 3 | +141 / +72 | 7 / 20 / 5 | +28 / −58 |

## Folgerung

Beide Prüfserien stützen einen Vorteil gegenüber fester Aufteilung. Gegenüber gemeinsamer Planung fällt das Ergebnis bei üblicher Nachfrage auseinander. Eine einzelne Vertauschung ist keine Verteilung zufälliger Kontrollen. Die teilweise erhaltene Information über Nachfrage und ausbleibende Antworten kann selbst nützlich sein. Aus diesem Versuch folgt weder ein genereller Schaden durch korrekte Rückmeldung noch ein verlässlicher Vorteil der inversen Gewichtung.

Für [FR](BACKLOG.md#nächste-arbeitspakete) muss die Entscheidung zeitlich näher an beobachtete Nutzungsänderungen rücken. Nur Informationen bis zum jeweiligen Kauf zulassen. Fachlich getrennte Schätzungen für die Aussicht auf eine Antwort, ihre Richtigkeit und die erwartete Nutzung gegen die direkte Schätzung prüfen. Vor einem größeren Expertenverbund seinen Zusatznutzen gegenüber einer einfachen Nachfragestatistik belegen.

Fünf Tests in 2,992 s. Die beiden Läufe mit Python-Hashstarts 10 und 122 dauerten 80,656 und 84,449 s. Je 127.468 Byte mit SHA-256 `8739d5a1504c1a0c3509fcc7ef5dad5f409080d105ed5ca6c97f3ffab1cccf28`. Der Archivprüfer erkennt 16 manipulierte Kopien. Er rekonstruiert die Vertauschung und die Kosten- und Nutzwertvergleiche. Merkmalsvektoren und neu geschätzte Köpfe erfordern den [vollständigen Nachbau](COURSE11FK.md). Keine Aktivierung.

## Ergänzende Diagnose nach Kenntnis der Ergebnisse

Die vorab gewählte Vertauschung kann zufällig günstig sein. Die [Nachrechnung](evidence/pt11/feedback11fk/sensitivity.py) prüft 256 Vertauschungen mit Zufallsstarts 464 bis 719 einschließlich der ursprünglichen. Gleiche Handlungen, Verwendungen und Ausfälle wie zuvor, jeweils neu geschätzte Köpfe. Die Wahl aller 258 Köpfe einschließlich des Originals und der ungewichteten Variante steht vor dem Laden der FQ-Prüfergebnisse fest. Die drei bereits gemessenen Varianten müssen die archivierten Kopfkennungen und alle 512 Wahlfolgen exakt treffen.

| Nachfrage | FK gesamt | Erste Vertauschung | Kleinster Wert / Median / größter Wert der 256 Kontrollen | FK besser / gleich / schlechter |
|---|---:|---:|---:|---:|
| Üblich | 109.775 | 110.318 | 109.002 / 109.868,5 / 110.501 | 105 / 0 / 151 |
| Wechsel | 73.666 | 73.148 | 70.984 / 72.922 / 74.041 | 219 / 0 / 37 |

Die erste Vertauschung lag bei üblicher Nachfrage deutlich über dem Median. Die größere Gegenprobe ändert die Richtung des Vergleichs zum Median bei keiner der beiden Nachfragefolgen. Alle 256 Varianten nutzen dieselbe begrenzte Beobachtungsgeschichte und dieselben Aufgaben. Die Zahlen sind keine 256 unabhängigen Wiederholungen und keine Schätzung einer allgemeinen Erfolgswahrscheinlichkeit. Die Vorabwertung bleibt unverändert. Zwei Durchläufe mit Hashstarts 10 und 122 in 60,572 und 60,903 s ergeben für die geordneten Nutzwertpaare SHA-256 `3b2a0e9af79a5fa8d220bd171b2f8ace796b632ef9fb6f5b3383ac46a5e12e7b`.
