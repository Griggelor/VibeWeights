# PT11IS und IT · Welche Gewichte behält der Empfänger?

[Versuchsplan](PT11IS_PLAN.md) · [Lernkopf](../src/vibeweights/source11is.py) · [Versuch](../scripts/source11is.py) · [Tests](../tests/test_source11is.py) · [Rohdaten](evidence/pt11/source11is/is.json) · [Nachrechner](evidence/pt11/source11is/verify_is.py) · [Auswertung](evidence/pt11/source11is/summarize.py)

**In acht der zwölf Bedingungen löst der gelernte Kopf mehr vollständige Aufträge und gewinnt mehr Starts als er verliert, jeweils gegen alle zehn Kontrollen.** Bei 23 Eingängen mit vielen kleinen Beträgen schlägt die Kombination derselben Quellenauswahl mit der älteren IF-Korrektur den Hauptkandidaten in allen vier Fällen. Höherer Unterrichtsaufwand löst das Problem nicht.

## IS.1–6 · Woher das Urteil kommt

Ein Geber überträgt pro Tätigkeit eine aus seinen Beispielen gebildete Zeile. Der Empfänger sieht die Zeilen, die eigenen Anfangsbelege, die Eingabe und später die Richtigkeit seiner ausgeführten binären Antwort. Er erhält weder die Beispiele der Geber noch die Kennung einer Störung. Vor der Auskunft protokolliert er die Vollentscheidung, jede Einzelstimme und die Entscheidung ohne den jeweiligen Beitrag. Die Richtigkeit der gewählten Antwort identifiziert hier das Zielbit. Bei fehlender Folge entfällt dieses Signal. Das lässt sich nicht ohne Weiteres auf Handlungen übertragen, die ihre Umwelt verändern.

1. In 256 Schulen mit vier Tätigkeiten und je acht Zusatzfragen zu **der früheren Regel** fallen 8.192 bezahlte Folgen an. Sie liefern je zwei Zielwerte. Jede richtige Geberstimme zählt +1.000, jede falsche −1.000. Hinzu kommen 500 mal die Differenz der Richtigkeit mit und ohne sie. Aus 16 Merkmalen der bisherigen eigenen Erfahrung, der Richtungen und der wechselseitigen Bestätigung lernt eine regularisierte Regression den erwarteten Beitrag. Gewichte sind auf 0 bis 1.000 begrenzt. Die normierte eigene Anfangszeile hat den Faktor 250.
2. Auf 256 anderen Schulen liefern 8.192 weitere Handlungen für die **jetzt gültige Regel** die Ziele für die Anpassung. Sechs Richtungen einschließlich Projektion, neuer Belege und bisheriger Fehler werden mit 24 Merkmalen zum Verlauf kombiniert. Die 144 Koeffizienten entstehen gemeinsam. Ein getrennter Kontrollfit nutzt dieselben Ziele mit festen Geberfaktoren. Die Kosten der vorherigen Quellenkalibrierung fallen nur für die gelernte Auswahl an.
3. Die beiden Schätzungen entstehen ausschließlich bei neun Eingängen mit gleichverteilten Beträgen. Für alle Prüfungen bleiben sie fest. Der Versuch führt während der Kontakte die feste Vollantwort aus. [IX](PT11IX_RESULTS.md) untersucht separat, was geschieht, wenn bereits die Entscheidung vom veränderten Kopf kommt.

## IS.7–9 und IT.1–3 · Paare statt Auswahl des besten Laufs

Die Startbereiche 26008–26263, 26264–26519 und 26520–26583 sind disjunkt. 64 Prüfstarts erscheinen in allen zwölf Bedingungen. Je Start gibt es 24 vollständige Dreier, 24 aktuelle Einzelaufgaben einschließlich sechs seltener und 24 Rückfragen zur früheren Regel. Jede Tabellenzelle zählt richtige Dreier aus 1.536. Pro Feld steht der passende vor dem teilweise fremden Fall. Bei letzterem stammt jeweils eine zufällig positionierte Quelle in zwei der vier Tätigkeiten aus einer anderen Regel. Stabile, umgekehrte, neu gezogene, achsenweise geänderte, wiederkehrende und schleichende Regeln sowie Rauschen und fehlende Folgen gehen zu gleichen Teilen ein.

| Eingänge und Beträge | Unterricht | IS | Ohne Auswahl | Fehler zählen | IF | Auswahl + IF |
|---|---|---:|---:|---:|---:|---:|
| 9 gleichverteilt | gleich | 875 / 804 | 861 / 708 | 849 / 778 | 828 / 741 | 827 / 769 |
| 9 viele kleine | gleich | 1.007 / 924 | 997 / 807 | 1.001 / 883 | 958 / 858 | 953 / 889 |
| 23 gleichverteilt | gleich | 750 / 692 | 736 / 601 | 720 / 641 | 723 / 634 | 733 / 684 |
| 23 gleichverteilt | skaliert | 893 / 853 | 868 / 730 | 864 / 795 | 877 / 792 | 883 / 841 |
| 23 viele kleine | gleich | 736 / 650 | 725 / 572 | 716 / 599 | 719 / 620 | 746 / 672 |
| 23 viele kleine | skaliert | 853 / 807 | 840 / 716 | 839 / 781 | 890 / 780 | 891 / 826 |

Gleicher Unterricht umfasst je Geber 64 Beispiele, sechs eigene Anfangsbelege und vier bzw. zwölf Kontakte je Tätigkeit. Skaliert sind es 164, 15 und zehn bzw. 31. Die Prüfungen bleiben gepaart. Die Summen sind deskriptiv. Es gibt keine 768 voneinander unabhängigen Schulen.

| Verfahren | Vollständige Dreier | Einzeln | Davon selten | Frühere Regel |
|---|---:|---:|---:|---:|
| IS | 9.844 | 15.141 | 3.543 | 14.342 |
| Feste Anteile | 9.161 | 14.807 | 3.479 | 14.150 |
| Fehler zählen | 9.466 | 14.971 | 3.519 | 14.342 |
| Erste Quelle weglassen | 8.824 | 14.617 | 3.467 | 13.818 |
| Eigenlehre | 5.706 | 12.686 | 2.970 | 12.914 |
| GP2 | 8.284 | 14.128 | 3.353 | 15.960 |
| IF | 9.420 | 14.747 | 3.541 | 14.430 |
| IP | 9.360 | 14.860 | 3.521 | 14.217 |
| IQ | 9.447 | 14.874 | 3.546 | 14.431 |
| Auswahl + IF | 9.714 | 14.954 | 3.561 | 14.596 |
| Mittel | 7.960 | 13.964 | 3.309 | 15.716 |
| Möglich | 18.432 | 18.432 | 4.608 | 18.432 |

Die 683 zusätzlichen Dreier gegen feste Anteile verteilen sich auf 87 bei passenden und 596 bei teils fremden Gebern. Auch bei gleichen Startbedingungen bleibt ein Zielkonflikt. GP2 behält 1.618 frühere Antworten mehr, die Auswahl mit IF löst 18 seltene Fälle mehr. Beim Rauschen kommt IS auf 1.262 Dreier gegenüber 1.467 bei GP2.

Der Empfänger setzt 179 von 768 fremden und keine von 5.376 ursprünglich passenden Zeilen vollständig auf null. Die mittleren Faktoren liegen bei 197,78 und 691,75. Nur vier passende Zeilen erreichen den vollen Faktor. Das Verfahren schwächt also auch sehr viele passende Beiträge ab. Eignung für die frühere Regel und Nutzen nach einem Wechsel sind verschieden.

## IT.4–6 · Entzug und Gegenprüfung

Nach vier zusätzlichen Auskünften je Tätigkeit werden beide Quellen nacheinander entfernt. Alle 6.144 Entzüge stimmen mit einem Neuaufbau aus den verbliebenen Quellen und bezahlten eigenen Beobachtungen überein. Nach dem ersten Entzug bleiben 9.495 Dreier, nach beiden 6.768. Ein direkter Vergleich mit 9.844 vermischt Entzug und Zusatzunterricht. Beim Einsatz lösen 9.984 isolierte Köpfe jeweils dieselben 120 binären Aufgaben wie vor dem Export. Die IS-Köpfe umfassen 426 bis 985 Byte. Die Information für späteres Umlernen verbleibt getrennt beim Empfänger.

Ein unabhängiger Nachrechner rekonstruiert auch die Fits mit ganzzahliger Rechnung. Er prüfte den Datensatz in 145,679 s. Die Versuche mit und ohne Optimierung benötigten 200,609 und 163,456 s. Ein Gegenbeispiel mit sich überschneidenden frei angegebenen Starts erreichte zunächst den Versuchsaufbau. Der Einstieg weist jetzt leere, doppelte, ungültige oder überlappende Angaben vor dem Fit zurück. Die Wiederholung nach der Korrektur dauerte 134,989 s und ergab identische 443.335 Byte. Zwei frühe Testerwartungen wurden berichtigt. Ein fehlendes Ziel liefert kein Vorzeichen und unterschiedliche Belege erzwingen keine andere Entscheidung. [Gemeinsamer Nachbau](COURSE11IS.md).
