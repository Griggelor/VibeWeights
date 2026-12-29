# PT11GZ, HD, HH, HL und HP · Was der Empfänger über einen Geber lernt

[Vorabplan](PT11GZ_PLAN.md) · [Plan der Nachprüfung](PT11GZ_REPEAT_PLAN.md) · [Lernverfahren](../src/vibeweights/transfer11gz.py) · [Erster Versuch](../scripts/transfer11gz.py) · [Zweiter Versuch](../scripts/shift11hl.py) · [Tabellen nachrechnen](evidence/pt11/transfer11gz/compare_gz.py)

**Das größte Ergebnis betrifft das Erkennen eines Regelwechsels pro Tätigkeit.** Bei zwei unangekündigt umgekehrten Regeln löst der Empfänger 1.222 von 2.304 vollständigen Aufträgen. Die stärkste Kontrolle löst 638. In der Nachprüfung mit weniger eindeutigen Wechseln ist das Ergebnis von der gewählten Darstellung abhängig. Die Entscheidung, ob sich ein Kauf lohnt, bleibt schwieriger als die Gewichtung eines bereits gekauften Beitrags.

## Woraus die neue Gewichtung entsteht

Der Projektinitiator hat eigenständiges Lernen und selektive Assimilation als Ziel gesetzt. ChatGPT hat die Vergleichswege und die möglichen Richtungen des Labors vorgegeben. Der Empfänger führt selbst binäre Entscheidungen aus. Erfolg oder Misserfolg legt bei zwei Alternativen die beobachtete Richtung fest. Der Empfänger lernt das Gewicht jeder noch plausiblen Richtung für eine Tätigkeit aus seinen eigenen Beobachtungen und den bezahlten Zeilen. Daraus bildet er eine einzige lokale Gewichtszeile. Die Anwendung läuft mit dem bisherigen GM-Kopf im frischen Prozess ohne Geber, Hypothesen oder Unterrichtsdaten.

Im ersten Versuch bestehen alle möglichen Richtungen aus neun Vorzeichen. Der Entscheidungsspielraum umfasst damit 512 Richtungen pro Tätigkeit. Das Wissen um diese Form ist ein erheblicher Vorteil. Ein Geber ist ein Hinweis. Für jede Richtung zählen auf den gemeinsam belegten Achsen die Übereinstimmungen mit dem Vorzeichen der gekauften Zeile. Bei k Übereinstimmungen von n hat der Hinweis das relative Gewicht

```text
8 · 4^k · (2/5)^n + 2 · 4^(n−k) · (2/5)^n + 5
```

Die drei Terme erlauben Nähe, Gegenrichtung und fehlende Beziehung. Die vorgegebenen Faktoren 8, 2 und 5 sind Annahmen. Die Rechnung verwendet ganzzahlige gemeinsame Nenner. Pro Geber werden die Gewichte multipliziert. Unter den Richtungen mit den wenigsten Fehlern auf eigenen Beispielen bildet der Empfänger die gewichtete Summe. Die lokale Kontrolle erhält denselben Raum ohne fremde Hinweise. Bei unterschiedlich belegten Richtungen tragen fehlende Achsen beider Seiten keine Vorzeicheninformation bei. Die Anzahl Kandidaten ist konfigurierbar. Vollständiges Aufzählen skaliert exponentiell mit der Zahl binärer Achsen.

## GZ · Fremde Gewichte und entgangene Eigenlehre

96 neue Starts 24640–24735 mit je vier Tätigkeiten. Eine hat zu Beginn keine Beobachtungen, die anderen zwei, vier und acht. Die beiden GM-Geber lernen separat aus je 792 Beispielen. Zehn Gelegenheiten für den Empfänger. Der Übernahmeweg kauft acht Gewichtszeilen und zwei eigene Beispiele nach dem bisherigen GP-Verfahren. Anschließend kommen bei allen Wegen vier eigene Beispiele je Tätigkeit hinzu. Die Prüfung umfasst 24 disjunkte Einzelaufgaben und 24 weitere Aufträge zu je drei Entscheidungen pro Start. Nur drei richtige Entscheidungen zusammen lösen einen Auftrag.

Die fünf Lagen teilen je Start dieselben Zielregeln und Aufgaben. Bei gemeinsamem Fehler haben beide Geber dasselbe Fach umgekehrt. Bei Teilfehlern kippt pro Geber und Tätigkeit jede Achse mit Wahrscheinlichkeit 1/5. Bei gemischter Eignung passen je Geber zwei zufällig gewählte Fächer, andere sind unabhängig. Alle Angaben sind vollständige Dreieraufträge von je 2.304.

| Weg nach Fortbildung | Passend | Gemeinsamer Fehler | Teilfehler | Sachfremd | Gemischt |
|---|---:|---:|---:|---:|---:|
| Keine der zehn Gelegenheiten ausgeben, danach gleiche Fortbildung | 1.041 | 1.041 | 1.041 | 1.041 | 1.041 |
| Bisherige lokale GP-Wahl mit zehn Beispielen | 973 | 973 | 973 | 973 | 973 |
| GP2 aus demselben Einkauf | 1.680 | 1.394 | 1.167 | 685 | 1.137 |
| Einfaches Mittel | 1.547 | 762 | 1.165 | 579 | 1.013 |
| GH mit denselben Zeilen und Beispielen | 1.451 | 1.293 | 1.071 | 827 | 1.167 |
| Dieselbe lokale Erfahrung ohne die acht Zeilen | 1.067 | 1.051 | 1.112 | 1.102 | 1.092 |
| **GZ** | **2.187** | **2.154** | **1.648** | **1.078** | **1.682** |
| Starke lokale Kontrolle HD mit zehn Beispielen | 1.517 | 1.517 | 1.517 | 1.517 | 1.517 |

Vor der Fortbildung löst GZ 2.006, 1.650, 1.242, 661 und 1.329 Aufträge. Auf den Einzelaufgaben nach der Fortbildung sind es 2.260, 2.252, 2.030, 1.770 und 2.077 von je 2.304. Im anfangs unbeobachteten Fach allein 560, 555, 481, 384 und 492 von je 576. Die gleiche lokale Erfahrung ohne gekaufte Zeilen kann je Lage verschieden sein, weil die bisherigen Käufe die beiden bezahlten Fragen mitbestimmen.

Gegen GP2 gewinnt GZ 92, 96, 86, 78 und 92 Starts und verliert 1, 0, 5, 11 und 3. Auch hier löst GP2 je Lage 40, 37, 171, 189 und 149 Aufträge, die GZ verfehlt. Gegen dieselben eigenen Beobachtungen ohne Geber schafft GZ bei sachfremden Quellen 24 Aufträge weniger und verliert 46 gegenüber 36 gewonnenen Starts. Die aktive Eigenlehre erreicht in dieser Lage weitere 415 gegenüber dem Weg ohne die acht Zeilen. Darin stecken die Zahl eigener Beispiele und ihre Auswahl. Das Experiment identifiziert den Effekt der Zeilen bei festgehaltener Lehre, aber keine reine Wirkung der Unterrichtsmenge. In den übrigen vier Lagen besteht GZ die vorgesehenen Vergleiche.

## HD · Welche Frage als Nächstes?

Beim eigenen Unterricht gibt der Bedarf geteilt durch bisherige Beobachtungen plus fünf die Tätigkeit vor. Drei unbenutzte Eingaben stehen je bezahltem Schritt zur Wahl. HD sucht eine möglichst gleichmäßige Aufteilung der Stimmen nach ihrem aktuellen Gewicht. Die Kontrollen nehmen die erste Eingabe oder die Eingabe mit dem geringsten Abstand zur bisherigen Entscheidungsgrenze. Alle drei berechnen die späteren Gewichte gleich.

| Zehn eigene Fragen | Vor Fortbildung | Danach | Einzelaufgaben danach |
|---|---:|---:|---:|
| Erste Eingabe | 983 | 1.407 | 1.920 |
| Geringster Abstand | 1.020 | 1.487 | 1.958 |
| Gewichtete Meinungsverschiedenheit | 1.002 | 1.517 | 1.963 |

Nach der Fortbildung 48 zu 20 gewonnene bzw. verlorene Starts gegen die erste Eingabe. Gegen die Abstandsregel nur 33 zu 32 bei +30 Aufträgen. Damit ist das lokale Kriterium knapp erfüllt. Die lokalen Wege sind in allen fünf Lagen identisch und zählen nur einmal. Bei acht vorangegangenen Käufen führt dieselbe aktive Auswahl nach Fortbildung zu 2.187, 2.160, 1.665, 1.062 und 1.699 Aufträgen. Die Richtung der Änderung gegenüber GZ hängt von der Lage ab.

## HH · Lernen, ob weitere Käufe helfen

Die ersten zwei Käufe betreffen dieselbe Tätigkeit mit den meisten eigenen Beispielen. Nur diese beiden Gewichtszeilen sind bei der Entscheidung verfügbar. Merkmale sind Treffer beider Zeilen auf den acht eigenen Beispielen, gleiche Antworten, gleichgerichtete Achsen und Wechselwirkungen. Eine Kontrolle kauft weiter, wenn mindestens zwölf von 16 Antworten passen.

Im Unterricht 24512–24639 wurde je Start und Lage genau ein Weg zufällig gewählt. 327-mal sechs weitere Zeilen kaufen und die letzten zwei Einheiten für eigene Beispiele nutzen, 313-mal acht eigene Beispiele nehmen. Danach jeweils 24 eigene Einzelentscheidungen. Die Regressionsziele verwenden den um zwölf zentrierten und verdoppelten Trefferwert mit umgekehrtem Vorzeichen bei Verzicht. Wegen der gleichen Zuteilungswahrscheinlichkeit schätzt der Erwartungswert die Erfolgsdifferenz. Eine lineare Regression mit Regularisierung 32 wird vor der Prüfung eingefroren. Die Aufgabe bleibt schwierig, weil die Beurteilung einer bereits bekannten Tätigkeit auf drei andere übertragen werden muss.

| Lage | Weitere sechs gekauft von 96 | Immer weiter | Stopp nach zwei | Feste Zustimmung | Gelernt |
|---|---:|---:|---:|---:|---:|
| Passend | 95 | 2.187 | 1.473 | 2.140 | 2.173 |
| Gemeinsamer Fehler | 96 | 2.160 | 1.469 | 2.001 | 2.160 |
| Teilfehler | 67 | 1.665 | 1.449 | 1.556 | 1.568 |
| Sachfremd | 42 | 1.062 | 1.363 | 1.333 | 1.233 |
| Gemischt | 65 | 1.699 | 1.442 | 1.526 | 1.587 |

Gelernt 8.721 von 11.520 gegenüber 8.773 bei vollständigem Kauf. Pro Start über die fünf Lagen zusammengefasst 31 Siege und 38 Niederlagen. Die gelernte Auswahl liegt 165 vor der festen Zustimmung und 1.136 vor zehn aktiven eigenen Lektionen. Bei sachfremdem Wissen gewinnt sie durch das Aussortieren zwar 171 Aufträge gegenüber vollständigem Kauf, verliert aber 284 gegenüber eigener Lehre. Das Gesamtziel ist verfehlt. Die Daten stützen keine Übernahme aller Tätigkeiten allein aufgrund eines vertrauenswürdigen Fachs.

## HL · Welche Erfahrung ist nach einem Wechsel noch gültig?

96 neue Starts 24736–24831. Auf die zehn Gelegenheiten nach HH in der passenden Lage folgen acht eigene Beobachtungen je Tätigkeit. Zwei zufällige Tätigkeiten kehren ihre Regel nach zwei, vier oder sechs Beobachtungen um oder alle bleiben stabil. Nur der Versuchsleiter kennt den Zeitpunkt und die betroffenen Tätigkeiten. Aus vorhandenen Antworten und späterer Rückmeldung wird je Tätigkeit geprüft, ob ein Neustart seit einer der neuen Beobachtungen besser passt.

Der Vergleich verwendet den relativen Gewichtsanteil der Richtungen mit den wenigsten Fehlern, abgeschwächt um den Faktor 32 je unvermeidlichem Fehler. Die fortlaufende Erklärung erhält siebenmal so viel Anfangsgewicht wie alle Wechselzeitpunkte zusammen. Für einen Wechsel zählen der bisherige Verlauf mit Gebern und die jüngeren Beobachtungen ohne Geber getrennt. Nur bei strikt höherer Bewertung wird der frühere Beitrag für diese Tätigkeit aus der aktuellen Entscheidung genommen. Das ist eine programmierte Modellwahl mit gelerntem Zustand. Die Faktoren sind keine nachgewiesenen Häufigkeiten realer Wechsel.

| Weg | Stabil | Zwei Regeln umgekehrt | Einzelaufgaben auf geänderten Tätigkeiten | Auf unveränderten Tätigkeiten |
|---|---:|---:|---:|---:|
| Unverändert behalten | 2.054 | 46 | 47 | 1.095 |
| Fortlaufend mit Gebern | 2.241 | 561 | 420 | 1.146 |
| Fortlaufend lokal | 1.547 | 536 | 477 | 1.017 |
| Letzte vier lokal | 742 | 638 | 697 | 770 |
| **Je Tätigkeit anpassen** | **2.241** | **1.222** | **752** | **1.146** |

Bei Wechsel gibt es 92 Startsiege und vier Niederlagen gegenüber der Kontrolle mit den letzten vier Beobachtungen. Sie löst dennoch 112 Aufträge, an denen die neue Regel scheitert. 168 von 192 umgekehrten Tätigkeiten wurden neu angesetzt. Die 192 übrigen und alle 384 im stabilen Vergleich liefen weiter. Bei Stabilität sind fortlaufendes und adaptives Lernen damit identisch. Nur beim Wechsel ist das strenge Ziel erreicht. Die Regel erkennt keine ihr vorgegebene Wechselmarke. Sie bewertet allerdings nur die Möglichkeiten, die der Versuchsaufbau vorsieht.

## HP · Der Geber eines Gebers fällt weg

96 weitere Starts 24832–24927. Die Zwischenstufe bezahlt acht Zeilen und zwei eigene Fragen, danach die sechzehn gemeinsamen Fortbildungsbeispiele. Ein zweiter Empfänger erhält eigene zwei und später vier zusätzliche Beispiele je Tätigkeit außerhalb der bisherigen Eingaben. Er erhält außerdem den verdichteten Zwischenkopf und den ersten Ursprungsgeber A direkt. Die direkte Kontrolle erhält stattdessen A und B. Die lokale Kontrolle hat nur die gleichen eigenen Beispiele. Hier wird die Herkunft geprüft. Die lokale Kontrolle darf das fehlende Importbudget nicht in zusätzliche Fragen umwandeln.

Der Verwaltungsstand ist ein gerichteter Graph bezahlter Abhängigkeiten und getrennter lokaler Beobachtungen. Im Versuch hat die Zwischenstufe Vorrang. Pro Tätigkeit entfällt eine nachrangige Zeile vollständig, falls sie bereits vertretene Herkunft enthält. Das kann eigenständige Anteile der nachrangigen Zeile verdrängen. Beim Entzug baut der Host die erreichbaren Gewichte ohne die entzogene Linie erneut auf. Die ursprüngliche Historie bleibt zur Prüfung erhalten. Der Vorgang ist weder eine physische Datenlöschung noch ein Rückgängigmachen bereits getroffener Entscheidungen.

| Weg nach zusätzlicher Lehre | Passend | Unterschiedliche Beträge |
|---|---:|---:|
| Nur die lokale Erfahrung des zweiten Empfängers | 873 | 809 |
| Direkte Übernahme A und B | 2.137 | 1.283 |
| Zwischenstufe und A ohne Herkunftsprüfung | 2.212 | 1.278 |
| Zwischenstufe mit Herkunftsprüfung | 1.990 | 1.119 |
| Gezielter Entzug A auf beiden Wegen | 1.906 | 1.078 |
| Gezielter Entzug B nur in der Zwischenstufe | 1.863 | 1.082 |
| Ganze Zwischenstufe entfernt, direktes A bleibt | 1.751 | 1.130 |

Beide Ursprungsquellen und die Zwischenstufe wurden in beiden Lernständen und Lagen einzeln entfernt. Alle 1.152 entstandenen Köpfe stimmen exakt mit einem getrennten Aufbau überein, dem die jeweils entfernte Quelle fehlt. Die eigenen Beobachtungen bleiben dabei identisch. Die Reihenfolge der Lehrfragen in einer vollständig anderen Vorgeschichte ist damit nicht überprüft. Die technische Prüfung besteht. Ein allgemeiner Nutzen der Herkunftsregel ist widerlegt. Im ersten Fall bringt gezielter Entzug von B gegenüber dem vollständigen Entfernen der Zwischenstufe 112 zusätzliche Aufträge, im zweiten kostet er 48. Der direkte Weg ist in beiden Lagen stärker.

## Nachprüfung mit neuen Regeln

[Vorabstand](https://github.com/Griggelor/VibeWeights/commit/310eeda6c139f04f221501ac61726ff09b34ef81) nach dem ersten Befund. Je 128 neue Starts 24928–25055 und 3.072 vollständige Aufträge pro Lage. Eine Familie hat ganzzahlige Beträge von eins bis sieben, die andere nur drei aktive Achsen. Genau null ergibt wie im GM-Kopf die Antwort null. Die Erweiterung fügt den vorhandenen 512 Richtungen alle 672 möglichen Richtungen mit drei aktiven Achsen hinzu. Keine Angabe der Aufgabenfamilie im Kopf. Dies ist eine manuell erweiterte Menge von Hypothesen.

| Nach der ersten Fortbildung | Ungleiche Beträge | Drei aktive Achsen |
|---|---:|---:|
| GP2 | 2.163 | 2.831 |
| GH | 1.897 | 2.508 |
| Mittel | 2.014 | 2.627 |
| Zehn zusätzliche aktive eigene Fragen | 1.344 | 1.202 |
| Gleiche Lehre ohne Beiträge | 1.177 | 1.116 |
| GZ | 1.550 | 1.202 |
| GZ erweitert | 1.647 | 1.881 |

Bei ungleichen Beträgen verliert GZ 613 Aufträge gegenüber GP2, bei drei aktiven Achsen 1.629. Die Erweiterung holt 97 und 679 davon auf. Das Ergebnis mahnt zur Vorsicht, wenn die möglichen Regeln des Versuchs im Voraus bekannt sind.

Nach den ersten Aufgaben folgen acht weitere eigene Beobachtungen je Tätigkeit. Zwei Zielrichtungen werden in den Wechselreihen durch unabhängige Ziehungen ersetzt. Bei den dünn belegten Regeln stimmen zwei der 256 Neuziehungen zufällig mit der alten Regel überein. Sie bleiben in der vorher festgelegten Auswertung der neu gezogenen Tätigkeiten. Der zweite Prüfblock hat ausschließlich frische Eingaben. Die Werte nach Fortbildung aus der ersten Tabelle sind deshalb keine direkten Vorherwerte der zweiten.

| Lage | Fortlaufend | Kurz | HL | Erweitert fortlaufend | Erweitert kurz | Erweitert HL |
|---|---:|---:|---:|---:|---:|---:|
| Ungleich, stabil | 1.607 | 900 | 1.558 | 1.607 | 925 | 1.586 |
| Ungleich, Wechsel | 882 | 851 | 1.007 | 872 | 872 | 966 |
| Drei Achsen, stabil | 1.183 | 992 | 1.147 | 2.844 | 1.023 | 2.844 |
| Drei Achsen, Wechsel | 809 | 998 | 901 | 1.311 | 1.044 | 1.469 |

Bei ungleichen Beträgen und Wechsel gewinnt HL 52 zu 22 Starts gegen fortlaufendes Lernen und 76 zu 37 gegen die kurze Rückschau. Bei stabilen Regeln werden aber 32 von 512 Tätigkeiten unnötig neu angesetzt, im erweiterten Raum 13. Mit drei aktiven Achsen und Wechsel liegt das ursprüngliche HL 97 hinter der kurzen Kontrolle. Im erweiterten Raum liegt es 158 über fortlaufendem Lernen und 425 über der kurzen Rückschau. Im stabilen Gegenversuch verbleibt Gleichstand mit fortlaufendem Lernen. Die Wahl der Darstellung beeinflusst damit auch die Fehlerkennung. Eine ungeeignete Menge von Richtungen kann wie ein Regelwechsel aussehen.

## Nachweis und Fortsetzung

- [Hauptdaten](evidence/pt11/transfer11gz/transfer11gz.json) und [unabhängiger Prüfer](evidence/pt11/transfer11gz/verify_gz.py). Die Kaufregression wird separat mit rationalen Zahlen gelöst. Die Richtungsmengen und alle Einzelfälle werden aus den Ausgangspositionen rekonstruiert.
- [Nachprüfung](evidence/pt11/transfer11gz/shift11hl.json) und [zweiter Prüfer](evidence/pt11/transfer11gz/verify_hl.py). Die aktive Teilmenge und Vorzeichen werden unabhängig aufgezählt. Alle Masken enthalten sechs Hexadezimalstellen für Einzelfälle und sechs für vollständige Dreier, jeweils niederwertigstes Bit zuerst. Die Reihenfolge der Wege steht in der Datei. Bei zwei Ständen je Weg stehen diese nebeneinander.
- [Grundtests](../tests/test_transfer11gz.py), [Gegenproben](../tests/test_guard11gz.py) und [Erweiterung](../tests/test_shift11hl.py). Die erste Form des Tests der ungleichen Richtungen verlangte immer eine ungerade Summe. Gerade Beträge sind ausdrücklich zugelassen. Die Prüfung kontrolliert nun die geplante Betragsgrenze und nur bei drei aktiven Vorzeichen die Parität.
- [Gesamtnachbau](COURSE11GZ.md). Die Entscheidung über ein ganzes Paket anhand einer Tätigkeit und die Annahme gleich großer Achsen sind für eine Freigabe ungeeignet. Weiter mit einer aufgabenbezogenen Auswahl zwischen Darstellungen und mit getrennter Bewertung des verbliebenen Beitrags jeder Linie.
