# PT11CC bis CE · Wie weit reichen zwölf Paarbeispiele?

**Eine gezielte Neuzuordnung ganzer Klassen ist in diesen kleinen Netzen möglich.** Für jede gewünschte Zuordnung erhielten wir zwölf konkrete Paare. Weitere 60 Beobachtungen ohne neue Zielwerte halfen, die für den Eingriff relevanten Richtungen zu bestimmen. In der letzten Prüfung gelangen 303.829 von 307.200 Abrufen, rund 98,90 %. Ohne Zusatzbeobachtungen waren es 266.630 oder 86,79 %. Bei ausdrücklicher Vorgabe blieben 307.198 von 307.200 Antworten richtig.

Das sind gepaarte Prüfungen auf 20 synthetischen Welten mit jeweils zwei Eingabedarstellungen. Die großen Nenner entstehen aus wiederholten Abfragen derselben Modelle. Die zusätzliche Beobachtung verbesserte die Abrufbilanz in **allen 40 Modellvergleichen**. Ob diese Idee in freien Sprachmodellen trägt, ist offen.

[Ausgangspunkt BZ und CA](PT11BZ_RESULTS.md) · [Nachbau](COURSE11BX.md) · [Implementierung des Eingriffs](../src/vibeweights/subspace11ca.py) · [Einordnung zu Cale](CALE_TRANSFER.md)

## Die Aufgabe

96 Objekte besitzen jeweils eine von vier bekannten Eigenschaften. Das Netz verwendet die Eigenschaft als Startwert für zwei Rechenschritte. Ein explizit gegebener Wert hat Vorrang. Nach dem Lernen soll sich die Zuordnung aller Objekte einer Klasse ändern, etwa rot gegen blau bei unverändertem grün und gelb. Der Datengenerator kontrolliert die Klassen. Das Netz sieht kodierte Positionen.

Die Methode misst, wie sich Aktivierungen vor der Nichtlinearität bei wechselndem Objekt verändern. Drei Hauptrichtungen beschreiben den größten Teil der Variation. Bei der Ermittlung des Korrekturbetrags werden Aktivierungsänderungen durch Rechenschritte und explizite Angaben ausgeblendet. Aus den Paaren lernt eine kleine lineare Ausgleichsrechnung die Abbildung der alten auf die gewünschten Koordinaten. Die Korrektur wird in Eingangsgewichte und Bias geschrieben. Sie braucht keine externe Antworttabelle bei der späteren Anwendung. Die Koordinatenzahl drei und die Auswahl der Vergleichssituationen stammen aus dem Versuchsdesign. Ergebnisse aus dem Modell selbst sind die erlernten Gewichte, beobachteten Richtungen und die konkrete geschätzte Abbildung.

Jede der 24 möglichen Neuzuordnungen startet von einer unveränderten Kopie. Vier davon sind zyklische Drehungen einschließlich der Identität. Die anderen 20 bilden die Hauptprüfung. Sechs dieser 20 vertauschen genau zwei Eigenschaften. Bei ihnen kann man die Wirkung auf betroffene und unbetroffene Werte getrennt messen. Der Vergleich mit der besten globalen Drehung kennt die richtige Zielzuordnung und die Klassenhäufigkeit der Prüfung. Er ist eine optimistische Obergrenze für diese einfache Strategie.

## CC · Zwölf Objekte reichen allein nicht zuverlässig

[Plan](PT11CC_PLAN.md) · [Versuch](../scripts/permutations11cc.py) · [Einzelwerte](evidence/pt11/permutations11cc/permutations.json)

Zwölf Objekte zur Bestimmung der Richtungen und zwölf Paare zur Festlegung der Änderung. Die 84 übrigen Objekte sind nur für den Eingriff neu. Das Grundnetz hat alle 96 gelernt. Beide Reihen verfehlen die 90-Prozent-Schwelle.

| Ergebnis | Reihe 41800 | Reihe 91800 |
|---|---:|---:|
| Abruf nach nichtzyklischer Zuordnung / 268.800 | 223.825 (83,27 %) | 213.083 (79,27 %) |
| Beste pauschale Drehung | 50 % | 50 % |
| Schlechteste nichtzyklische Zuordnung / 13.440 | 9.846 | 9.469 |
| Geänderte Werte beim Zweiertausch / 40.320 | 31.300 | 29.031 |
| Unberührte Werte beim Zweiertausch / 40.320 | 40.310 | 40.290 |
| Ausdrückliche Vorgabe / 268.800 | 268.800 | 268.800 |

Bei der Identitätsabbildung änderte sich keine Antwort. Alle 24 Zuordnungen sind pro Start als vier aufeinanderfolgende Zielziffern hinterlegt. Beispielsweise bedeutet 1023 den Tausch der Werte 0 und 1.

## CD · Mehr Beobachtungen oder mehr Unterricht?

[Plan](PT11CD_PLAN.md) · [Versuch](../scripts/support11cd.py) · [Einzelwerte](evidence/pt11/support11cd/support.json)

Bei gleichem Grundnetz und denselben 24 Prüfobjekten variiert nur, welche der 72 anderen Objekte für die Richtungen und welche für die neue Zuordnung dienen. Zwölf ausgewählte Objekte sind stets enthalten. Die ausgewogene Auswahl nutzt hier noch die bekannte Klassenverteilung und den Versuchsaufbau. Je Reihe zehn frische Modelle mit 76.800 Abrufen pro Variante.

| Objekte für Richtungen | Paare für die Änderung | Ab 51800 | Ab 101800 |
|---:|---:|---:|---:|
| 12 | 12 | 84,38 % | 83,21 % |
| **72** | **12** | **98,78 %** | **98,30 %** |
| 12 | 72 | 81,67 % | 80,89 % |
| 72 | 72 | 99,00 % | 98,46 % |
| 72 | 12 mit zufälliger Zielreihenfolge | 22,52 % | 24,89 % |

Die 60 zusätzlichen Beobachtungen bei denselben zwölf Paaren bringen 14,41 und 15,08 Prozentpunkte. Alle 20 Starts verbessern sich. Die Erweiterung auf 72 zugeordnete Paare bringt bei der besseren Richtungsbestimmung weitere 0,21 und 0,17 Punkte. Bei nur zwölf Objekten für die Schätzung der Richtungen verschlechtert die größere Zahl von Paaren alle 20 Starts. Der Mechanismus ist offen. Der zweite Arm erfüllt die vorab gesetzten Kriterien beider Reihen. Auf den ausdrücklichen Angaben verlor er insgesamt einen Treffer. Die zusätzliche Kalibrierung ist Arbeit am bereits trainierten Spender und ersetzt kein Grundtraining.

## CE · Zufällige Zusatzbeobachtungen und verteilte Eingaben

[Plan](PT11CE_PLAN.md) · [Versuch](../scripts/robust11ce.py) · [Daten](evidence/pt11/robust11ce/robust.json) · [Tests](../tests/test_robust11ce.py)

Die zwölf Anker sind weiterhin je drei bekannte Beispiele pro Klasse. Nach ihrer Auswahl werden die verbleibenden Kennungen durchgemischt. Die ersten 60 dienen ohne Blick auf die Verteilung oder zurückgehaltenen Vorgaben als Zusatzbeobachtungen, die anderen 24 ausschließlich zur Bewertung der Anpassung. Zur Bestimmung der geschützten Änderungen dienen nur die zwölf Anker. Die unabhängige Gegenrechnung rekonstruierte die Ziehung aller 20 Welten. Eine instrumentierte Ausführung bestätigte die 12 bzw. 72 Aktivierungsvektoren zur Richtungsbestimmung und durchgehend zwölf Paare pro Abbildung.

Im zweiten Arm mischt eine vor dem Lernen gezogene orthogonale Matrix alle 108 Eingabemerkmale. Das beseitigt die direkte Zuordnung eines Objekts zu einer einzigen Eingangszeile, erhält aber die vollständige Information. Das Modell und der Eingriff drehen die Daten nicht zurück. Übungen, Anfangsgewichte und Prüfaufträge sind je Welt gepaart. Die Fälle mit Angabe bleiben durch den Aufgabengenerator als solche erkennbar. Sie verlangen keine selbständige Interpretation natürlicher Sprache.

| Reihe und Eingabe | Nur zwölf / 76.800 | Mit 60 weiteren / 76.800 | Zufällige Zielreihenfolge | Beste Drehung | Vorgabe korrekt / 76.800 |
|---|---:|---:|---:|---:|---:|
| 61800, einzeln | 63.285 | 76.042 (99,01 %) | 14.480 | 39.424 | 76.800 |
| 61800, gemischt | 70.329 | 76.248 (99,28 %) | 14.183 | 39.424 | 76.800 |
| 111800, einzeln | 64.844 | 75.316 (98,07 %) | 23.779 | 39.744 | 76.800 |
| 111800, gemischt | 68.172 | 76.223 (99,25 %) | 22.384 | 39.744 | 76.798 |

Alle vier Kombinationen erfüllen sämtliche Kriterien. Die schwächste einzelne Abrufbilanz im Hauptarm liegt bei 7.197 von 7.680 Fällen pro Modell. Die Negativkontrolle permutiert die Partner. Einige zufällige Partner haben weiterhin die richtige Klasse, daher ist dies keine Garantie durchgehend falscher Ziele.

| Zweiertausch mit 60 weiteren Beobachtungen | Geänderte Werte richtig / 11.520 | Unberührte Werte richtig / 11.520 |
|---|---:|---:|
| 61800, einzeln | 11.402 | 11.516 |
| 61800, gemischt | 11.371 | 11.520 |
| 111800, einzeln | 11.249 | 11.491 |
| 111800, gemischt | 11.422 | 11.492 |

Bei sechs einzelnen Vertauschungen blieben **61 Fehler auf 46.080 unberührten Werten**. Diese Teilprüfung ist in den Hauptzahlen enthalten. Eine Garantie für geschützte Inhalte folgt daraus nicht. Alle 51.200 zusätzlichen Antworten ohne Objektkennung stimmten. Die neutrale Identitätsabbildung änderte keine Entscheidung. Die Ausgangsmodelle lösten alle zugehörigen Abruf- und Widerspruchsfälle.

**Entscheidung.** Als nächsten Nachweis eine einzelne Zuordnung innerhalb derselben Klasse ändern und gleichartige Nachbarn erhalten. Die gepaarten Eingriffe sind einzeln, die Welt ist klein, die Klassenzahl ist vorgegeben. Die 60 zusätzlichen Beobachtungen stammen aus schon bekannten Eingaben. Kumulatives Umlernen, Löschung, freie Sprache und ein vom Wissen unabhängiges Denkmodell bleiben offen.
