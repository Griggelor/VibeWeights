# PT11HB, HF, HJ, HN und HR · Welche Käufe lohnen sich im Sprachpfad?

[Vorabplan](PT11HB_PLAN.md) · [Lernregel](../src/vibeweights/classroom11hb.py) · [FT-Versuch](../scripts/classroom11hb.py) · [Messdaten](evidence/pt11/transfer11gz/classroom11hb.json) · [Nachrechnung](evidence/pt11/transfer11gz/verify_hb.py) · [Tests](../tests/test_classroom11hb.py) · [Gegenproben](../tests/test_guard11hb.py)

**Die flexible Wahl ohne neue Korrektur erreicht beide HB-Ziele. Der gelernte Zusatz verfehlt HF, HJ und HN in beiden Prüfungen.** Bei einem und bei zwei Quellenwechseln bringt die flexible Auswahl gegenüber reiner Eigenlehre 364 und 174 zusätzliche richtige Teilantworten. Die neue Regel wartet häufig, spart gegenüber dieser Auswahl aber insgesamt nur drei und vier Einheiten. Sie verliert dabei 71 und 125 Treffer. Die technische Rücknahme in HR gelingt. Der erhoffte allgemeine Lernvorteil bleibt aus. Keine Aktivierung.

## HB · Wechselnde Werkstätten

Ausgang 538796a1, [Vorabstand](https://github.com/Griggelor/VibeWeights/commit/85d5ba68). 48 Unterrichtsgruppen mit FT-Starts 38512–39663, danach je 24 neue Gruppen mit 39664–40239 und 40240–40815. Je vier Empfänger durchlaufen sechs Perioden. Die Häufigkeiten der vier Tätigkeiten sind 1, 1, 2 und 4. In jeder Periode wird eine zuvor seltene Tätigkeit die häufigste. Die persönliche Grundpräferenz je Tätigkeit bleibt erhalten. Geänderte Situationen, Gegenstände und Urteile entstehen im synthetischen [FT-Labor](PT11FT_RESULTS.md).

Jeder Empfänger lernt zunächst aus sechs eigenen Fragen über drei Tätigkeiten. Eine bleibt offen. Der [GG2-Kopf](PT11GG2_RESULTS.md) wertet spätere eigene Fragen weiter aus. Pro Periode kommt ein neuer Geber mit 24 eigenen FT-Fragen hinzu oder das Angebot fehlt. Die [GO-Unterweisung](PT11GO_RESULTS.md) nutzt jeweils eine eigene Geberkennung ab 100000 + 3 × FT-Start. Jede Gruppe enthält gleichzeitig vier Lagen. Die Empfänger sehen diese Zuordnung nicht.

| Lage | Grundlage des Gebers | Urteil kommt an | Empfehlung gültig |
|---|---|---:|---:|
| Passend | Gemeinsame Grundpräferenz | 80 % | 80 % |
| Konflikt | Eine umgekehrte Tätigkeit | 40 % | 80 % |
| Unabhängig | Eigene Präferenz | 80 % | 40 % |
| Fehlend | Kein Angebot | 80 % | – |

Bei der Gegenfrage und ohne Angebot beträgt die Gültigkeit 60 %. Jede Lage gilt zunächst drei Perioden, dann wechselt sie zur nächsten Tabellenzeile, nach der letzten zur ersten. Im Transfer wird alle zwei Perioden gewechselt. Die Quellenfolgen beginnen bei 1292 und die Budgetfolgen bei 1000, jeweils mit eigenem HB-Zufallsstrom. Der Bedarf wechselt auch innerhalb derselben Lage. Ein Eingangssignal gilt pro Anwendungsfall für alle zugehörigen Teilantworten. Von 4.608 ausgeführten Anwendungsentscheidungen je Prüfweg erhalten 3.263 bzw. 3.275 ein Urteil. Die Gültigkeit bezieht sich auf die angebotene Richtung in der aktuellen Werkstatt. Die unterschiedlichen Lagen koppeln Eignung und Herkunft. Die Ursachen lassen sich hier weniger scharf trennen als in [GU](PT11GU_RESULTS.md).

| Weg | Ein Wechsel | Bezahlt | Selten | Zwei Wechsel | Bezahlt | Selten |
|---|---:|---:|---:|---:|---:|---:|
| Hauptweg mit Korrektur | 10.496 | 421 | 2.597 | 10.562 | 440 | 2.802 |
| Flexibel ohne Korrektur | 10.567 | 424 | 2.637 | 10.687 | 444 | 2.773 |
| Ohne Korrektur für Warten | 10.544 | 424 | 2.618 | 10.748 | 444 | 2.828 |
| Fehlendes als null | 10.528 | 412 | 2.599 | 10.661 | 434 | 2.808 |
| Festes Zweiperiodenfenster | 10.561 | 422 | 2.599 | 10.578 | 440 | 2.806 |
| Gleiche Aufteilung | 10.535 | 396 | 2.653 | 10.657 | 412 | 2.819 |
| Flexible Eigenlehre | 10.203 | 423 | 2.503 | 10.513 | 443 | 2.769 |
| Eigenlehre mit identischen Einzelpreisen | 10.449 | 421 | 2.574 | 10.430 | 440 | 2.754 |
| Unveränderter Anfang | 10.116 | 0 | 2.538 | 10.246 | 0 | 2.678 |
| Mittel bei denselben Übernahmen | 10.489 | 421 | 2.599 | 10.562 | 440 | 2.802 |
| Nach Entzug | 10.478 | 421 | 2.571 | 10.398 | 440 | 2.749 |

Treffer zählen einzelne richtige Antworten, mehrere je Anwendung sind möglich. Selten bedeutet genau eine Anfrage je Tätigkeit in dieser Periode. Keine Pflichtprobe. Die unveränderte flexible [GS-Regel](PT11GS_RESULTS.md) gewinnt gegen die Anfangsantwort in 19 Gruppen und verliert in 5, im Transfer 18 zu 5. Gegen flexible Eigenlehre 16 zu 8 und 15 zu 6. Bei jeder eigenen Kontrolle fehlen die fremden Vorschläge bereits bei der Wahl der Fragerichtung.

## HF · Warten und verdrängte Lehre

Für jedes Paar von Perioden erhält die Gruppe vier oder acht Einheiten, je nach Start abwechselnd. Im Unterricht bekommt jeder ein oder zwei. Das jeweils stärkste eigene und fremde [GS](PT11GS_RESULTS.md)-Gebot zum Einzelpreis wird vor der Ziehung festgehalten. Bei 408 von 576 Entscheidungen sind beide vorhanden. Aus den verfügbaren Wegen einschließlich Verzicht wird gleichverteilt gezogen. 223-mal wartet der Empfänger, 211-mal nimmt er eigene Lehre und 142-mal ein fremdes Angebot. Danach darf er den Rest flexibel ausgeben. 535 Einheiten werden früh verbraucht, 285 spät und 40 bleiben frei.

Das Ziel ist die Summe sichtbarer Treffer aus den 16 selbst ausgeführten Anwendungen des jeweiligen Fensters. Zwei Regressionen schätzen die zusätzliche Wirkung der eigenen Lektion gegenüber Warten und der fremden gegenüber dieser eigenen Lektion. Für einen Vergleich multipliziert der Empfänger den um 20 zentrierten Ertrag mit der Anzahl verfügbarer Wege und dem Vorzeichen der gezogenen Seite. Ein dritter Weg trägt null bei. Anschließend zieht er den ursprünglichen Gebotsunterschied ab. Die Zentrierung hebt sich im Erwartungswert auf. Die [GQ-Regression](PT11GQ_RESULTS.md) mit Regularisierung 32 erhält je zwölf Merkmale, darunter Preis, Nachfrage, bisherige Stärke, fremde Stärke, Gebote und frühere Rückmeldungen. Alle drei Gedächtnisvarianten lernen eigene Koeffizienten aus denselben Kontakten.

Zur frühen Wahl korrigiert die erste Regression beide Kandidaten einer Preisstufe, die zweite nur den fremden Kandidaten. Der Vergleich ohne Warten lässt die erste Korrektur weg, darf weiter verzichten und Mittel verschieben. Spät gilt die ursprüngliche GS-Bewertung. Die Übertragung der einzeln gelernten Erträge auf konkurrierende Gebote setzt additive Wirkung voraus. Gemeinsam verteilte Mittel können diese Annahme verletzen. Der Hauptweg verliert gegen die unberichtigte Wahl in 13 gegenüber 11 gewonnenen Gruppen und im Transfer in 12 gegenüber 10. Ohne Korrektur für Warten entstehen 48 bzw. 186 Treffer mehr.

**Nachträgliche Auswertung vermiedener Käufe.** Am jeweils ersten Termin eines Fensters gibt es keinen Altimport. In 150 bzw. 148 dieser Fälle sind auch die bisherigen bezahlten Eigenfragen identisch. Bei gleichem Zeitpunkt und gleicher Tätigkeit zählen Kontrollfrage und einfache Eigenfrage als dieselbe Frage, die doppelte Frage getrennt. Es werden nur wirklich beobachtete, unterschiedliche Wege auf denselben Aufgaben verglichen.

| Hauptweg wartet, flexible Regel kauft | Fälle | Fehlkäufe vermieden | Nützliche ausgelassen | Gerettet | Entgangen | Netto |
|---|---:|---:|---:|---:|---:|---:|
| Direktimport, ein Wechsel | 16 | 5 | 11 | 17 | 70 | −53 |
| Direktimport, zwei Wechsel | 13 | 7 | 6 | 30 | 34 | −4 |
| Kontrolle, ein Wechsel | 10 | 2 | 4 | 13 | 24 | −11 |
| Kontrolle, zwei Wechsel | 6 | 2 | 2 | 4 | 16 | −12 |

Die Zahlen messen die unmittelbare Wirkung im jeweiligen Empfänger. Eine anderweitige Nutzung des gesparten Geldes und spätere Lerneffekte zählen im Gesamtvergleich. Für den Hauptweg selbst bringen 33 von 71 aktuellen Übernahmen unmittelbar mehr Treffer als die persönliche Antwort nach derselben Lektion, 35 weniger, drei gleich viele. Netto +18 aus 156 gewonnenen und 138 entgangenen. Im Transfer 35 von 73 besser und 23 schlechter, netto +137 aus 219 und 82. Frühere Übernahmen können später weiterwirken.

## HJ · Eingang und Verlässlichkeit

Der Empfänger trennt je eigene Entscheidung die Richtung des Angebots und die Gegenrichtung. Er schätzt mit je einem positiven und negativen Vorbeispiel die Eingangsquote sowie die Gültigkeit unter tatsächlich eingegangenen Urteilen. Ohne Geber zählt nur der Eingang. Für die letzten beiden bereits bezahlten Perioden vergleicht er den quadratischen Vorhersagefehler aus jeweils vorangegangener kurzer und vollständiger Geschichte. Gleichstand behält die vollständige Geschichte. Am ersten Kauf des dritten Fensters kann die Auswahl erstmals eine frühe Korrektur verändern. Der feste Vergleich nutzt immer die letzten zwei Perioden.

| Mittlerer quadratischer Fehler nach Wechsel | Adaptiv | Fehlendes als null | Kurz |
|---|---:|---:|---:|
| 216 Prognosen nach einem Wechsel | 0,04538 | 0,06257 | 0,04318 |
| 288 Prognosen nach zwei möglichen Wechseln, ab dem ersten | 0,06714 | 0,06553 | 0,05307 |

Gemessen wird die auf Prozent gerundete Prognose der Gültigkeit einer Empfehlung, falls ein Angebot vorliegt. Das kurze Fenster ist jeweils genauer und erzielt 65 bzw. 16 Treffer mehr. Die adaptive Wahl verliert bei seltenen Fragen zwei und vier Treffer gegen das kurze Fenster. Sie schlägt die Kontrolle ohne Eingangssignal im ersten Durchlauf beim Schätzfehler, unterliegt jedoch bei der Zahl der Treffer in beiden Reihen.

## HN · Gemeinsame Mittel

Die [GY-Ausgabe](PT11GY_RESULTS.md) sieht nur eine Kennung und Paare aus Preis und Gebot. Die Kennung ist ein gekürzter, reproduzierbarer Hash des synthetischen Starts. Bei bekannter Startmenge lässt er sich zuordnen und bietet keine Anonymitätsgarantie. Die Zuteilung verwendet die Kennung nur zur Zuordnung der Werkstatt. Einfache Eigenfrage und Import kosten eine Einheit, Doppelfrage und Prüfung samt Kaufoption zwei, auch bei Ablehnung. Pro Empfänger und Periode wird höchstens eine Option bezahlt. Die Gruppe darf ungenutzte Mittel in die zweite Periode desselben Paares mitnehmen. Die Gleichverteilung reserviert stattdessen den persönlichen Rest. Die Gesamtrahmen betragen 424 und 444 Einheiten. Die persönliche Kontrolle mit gleichem Preis erhält für jeden Kauf exakt die gleiche Zahl eigener Fragen, auch im selben Zeitraum. Zusätzlich fallen je Prüfweg sechs eigene Vorfragen pro Empfänger, je 24 Fragen pro angebotenem Geber und acht Anwendungen je Werkstatt an. Das sind 576, 10.368 und 4.608 FT-Fragen mit je zwei Urteilen pro Reihe, die Geberausbildung als geteilte Vorarbeit. Eine Gebühreneinheit misst eine Gelegenheit, keine Laufzeit und keine einheitliche Zahl von Urteilen.

Gegen gleiche Verteilung beträgt der Abstand −39 und −95, nach Entfernen der zwei besten Gruppendifferenzen −102 und −145. Gegen flexible Ausgabe ohne Korrektur bereinigt −118 und −153. Gegen gleich bezahlte Eigenlehre bleiben +47 mit 11 zu 11 Gruppen und +132 mit 15 zu 9. Der Mittelvergleich ersetzt nur die importierte Koordinate durch den gleich gewichteten Durchschnitt mit dem aktuellen Eigenwert. Im ersten Test unterscheiden sich dadurch 14 Anwendungsentscheidungen, im Transfer keine. Das Gleichziehen im Transfer liefert kaum Information über die relative Qualität der Mischung.

## HR · Erhalt, Entzug und Grenzen

Der Hauptweg bewahrt 9.000 bzw. 9.127 zuvor richtige Teilantworten unverändert. Veränderte Entscheidungen verlieren 1.116 und 1.119 frühere Treffer und gewinnen 1.496 und 1.435 neue. Die zwei FT-Richtungen beantworten disjunkte Teilfragen. Die Gleichungen ergeben genau die Differenzen +380 bzw. +316 zum unveränderten Anfang. Im Transfer verfehlt der Hauptweg sämtliche zusätzlichen Lernziele erneut. Das einfache flexible Verfahren behält seinen Vorsprung gegen die beiden HB-Kontrollen.

Der letzte Kauf einer Gewichtszeile gilt bis zur Ersetzung oder bis zum Ende des Periodenpaars. Der persönliche Kopf lernt darunter weiter. In acht und sechs Fällen folgte bezahlte Eigenlehre bei bestehender Übernahme, einmal bzw. zweimal genau auf der belegten Koordinate. Nach Entfernung muss der Kopf dem getrennten Aufbau aus sämtlichen eigenen Fragen entsprechen. Diese Prüfung umfasst jede Werkstatt. Die Auswahl der bisherigen Fragen bleibt erhalten. Das Labor prüft eine widerrufbare Zeile und eine synthetische Sprachaufgabe. Es belegt keine allgemeine dauerhafte Assimilation.

## Prüfung und Nachbau

Lokal unter Python 3.12.16 mit NumPy 2.3.5 bestanden 25 bestehende Tests für GQ, GS, GU und GY in 7,04 s. Nach den Korrekturen liefen die 18 neuen HB-Tests gemeinsam mit sechs unabhängigen HA-Gegenproben regulär in 3,01 s und mit Optimierung in 3,18 s durch. Keine Auslassungen, Warnungen oder Abbrüche in diesen Tests. Die Messläufe vor und nach den Zuordnungsprüfungen lieferten dieselben 499.737 Bytes. Vier Läufe einschließlich unterschiedlicher Hash-Starts und Optimierung dauerten je 60 bis 120 s. Der letzte enthält zusätzlich die Sperre gegen Neuausstellung. Der Nachrechner wies bei gezielter Verfälschung unter anderem Änderungen von Regressionsgewicht, Tätigkeit, Import, Antwort, Trefferzahl, Prognose und Fensterwahl zurück.

Der Entwicklungsversuch mit unveränderter persönlicher Präferenz lieferte zunächst bei gespiegelter Werkstatt eine falsche Rollenbindung. Die Lehrfragen werden jetzt an die ursprüngliche Werkstatt gebunden, die Anwendungen an die aktuelle. Eine unabhängige Gegenprobe zeigte ferner, dass ein Empfänger aus einer anderen Werkstatt oder ohne Vorperiode eine Zahlung auslösen konnte. Nun werden Ausgangskennung, Vergleichsweg und Verlauf vor Angebot und Kauf geprüft. Auch eine erneute Ausstellung nach erfolgreicher Zahlung ist gesperrt. Die einmalige Verwendung gilt im laufenden Prozess. Die lokale Fortsetzung der Zahlungen wird gesondert geprüft.

Der Hauptlauf erzeugt 12.672 verdichtete Köpfe mit 101.376 Entscheidungen. Ein abgeschotteter Python-Prozess erhält nur den Anwendungscode, die gepackten Köpfe und Tätigkeiten. Ein zweiter prüft die 9.216 Hauptentscheidungen allein. Der Nachrechner rekonstruiert ohne Projektimporte alle sechs Regressionslösungen mit rationaler Rechnung, Quellen- und Nachfragewechsel, Voraussagen, Gebühren, Antwortfolgen, Vergleiche und die nachträgliche Auswertung. Für die Herkunft der Lehrmerkmale, die echten FT-Aufrufe und die Gebotswahl ist der erneute Hauptlauf erforderlich.

```bash
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
python -B -W error -m unittest test_classroom11hb test_guard11hb
python -B -W error scripts/classroom11hb.py > /tmp/classroom11hb.json
d=docs/evidence/pt11/transfer11gz
cmp /tmp/classroom11hb.json "$d/classroom11hb.json"
python -B -I -S -W error "$d/verify_hb.py"
python -B -O -I -S -W error "$d/verify_hb.py"
```

Nächste Prüfung wäre eine Schätzung des späteren Werts der nächsten freien Einheit aus tatsächlich gemeinsam verteilten Mitteln. Zuerst gegen flexible Ausgabe und ein festes kurzes Fenster prüfen. Für eine stärkere Aussage zum Entzug gezielt weitere bezahlte Eigenfragen auf bereits belegten Koordinaten untersuchen.
