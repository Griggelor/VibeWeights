# PT11HY, IF und IJ · Wann lohnt sich zusätzliche Rechnung?

[Vorabplan](PT11HY_PLAN.md) · [Korrekturplan](PT11IJ_REPEAT_PLAN.md) · [Lernkopf](../src/vibeweights/effort11hy.py) · [Versuch](../scripts/effort11hy.py) · [Gegenprobe](../scripts/sample11ij.py) · [Tests](../tests/test_effort11hy.py) · [Zeitmessung IN](PT11IN_RESULTS.md)

**Die einfache Mischung IF bleibt die stärkste Kontrolle über alle acht Verläufe zusammen.** Die korrigierte Wahl IJ löst auf denselben Aufgaben 48 Dreier mehr als ihre erste Fassung und verbraucht 41,9 % weniger zusätzliche Schritte. Gegen IF fehlen immer noch 98 Dreier. Bereits das Rauschen allein erklärt rechnerisch 96 der 98. Unter exakter Umkehr wäre dagegen die volle Rechnung HX besonders wertvoll. Dort fordert IJ sie zu selten an.

## Was entsteht aus den eigenen Entscheidungen?

HY bindet jeden beobachteten Ausgang an die einzige offene Entscheidung. Fehlende Folgen erhöhen den Ausfallzähler. Sie liefern keine Zielwerte. Die eigene binäre Entscheidung und die Auskunft richtig oder falsch bestimmen das gesuchte Bit eindeutig. Damit lassen sich vor der Entscheidung abgegebene Alternativprognosen bewerten. Dieser Schluss gilt für den binären Simulator. Reaktionen einer Umwelt auf andere tatsächlich gewählte Handlungen können davon abweichen.

IF kombiniert den Anfangsstand, seine fortgesetzte Projektion, die umgekehrte Startzeile, deren fortgesetzte Projektion, eine neu beginnende Korrektur und die letzten vier beobachteten Richtungen. Startgewichte 4, 8, 1, 1, 1, 1. Eine richtige Prognose verdreifacht ihre Masse vor der Normierung. Ein gleichmäßig verteilter Anteil von 1/64 verhindert dauerhaft ausgeschiedene Wege. Diese Konstruktion stammt von ChatGPT. Der Lernende bestimmt die Massen aus seiner Erfahrung.

IJ lernt auf 128 Starts die Differenz der Erfolge von IF, HL erweitert, HT und HX zur Projektion. Je Tätigkeit acht weitere bezahlte Anwendungen, insgesamt 4.096. Die vier Regressionen erhalten 20 Merkmale aus Kontakthäufigkeit, Ausfällen, längeren und jüngsten Fehlern. Das Netz erfährt weder den Namen des Verlaufs noch die Prüfantworten. Es ordnet den geschätzten Zusatzgewinn gegenüber dem besseren günstigen Weg nach aktuellem Bedarf. Nur für höchstens zwei Tätigkeiten mit positivem Zusatzgewinn wird die ältere Folge neu durchlaufen. Alle fünf Wege stehen im Lernversuch fest. Die Begrenzung ist ein Versuchsparameter.

**Nachrechnung.** Eine erste Fassung prüfte nur die entstandene Projektion. Verschiedene Vorgeschichten können dieselbe Projektion und gegensätzliche spätere HL-Antworten liefern. Die Nachrechnung prüft jetzt auch Tätigkeit, eigene Startbeispiele, Quellen und Fusionsgewichte. Ein Auftrag akzeptiert nur die Rechnung für seinen konkreten Zustand. Der Wiederanlauf kostet einen Aufbau und einen Übergang je beobachtetem Kontakt. Dies ist ein Maß für Zusatzarbeit. Die Grundlehre, die Kosten der einzelnen Algorithmen und die Lernphase stecken darin nicht. Die [Zeitprüfung](PT11IN_RESULTS.md) misst den gesamten Lernabschnitt gesondert.

## Fehler in der Fragenauswahl und neue Prüfung

Die erste Serie verwendete die ersten acht freien Muster der sortierten Liste. Die Zahl der positiven Werte pro Achse betrug 2.075, 1.977, 2.025, 2.007, 1.895, 1.822, 1.565, 407 und **0**. Der Review zeigte damit einen einseitigen Unterricht trotz sauberer Trennung der Prüfaufgaben. [Erstdaten](evidence/pt11/effort11hy/hy.json) und der ursprüngliche Versuch bleiben reproduzierbar. Nach Veröffentlichung des Korrekturplans mischt die zweite Lehre die freien Muster je Start und Tätigkeit. Die entsprechenden Werte sind 2.083, 1.998, 1.966, 2.047, 2.020, 2.060, 2.016, 1.987 und **2.044**. Auch die alte Regel wurde in der [neuen Prüfung](evidence/pt11/effort11hy/ij.json) mitgeführt.

Je Serie 32 Starts, zwei Regelfamilien, acht Verläufe, je 24 Einzel- und 24 Dreieraufträge, somit je 12.288. Ein Dreier verlangt alle drei Antworten. Die Prüfungen desselben Starts sind abhängig. In den letzten vier Spalten stehen nur Ergebnisse der neuen Prüfung. Selten umfasst 3.072 Einzelaufgaben zur Tätigkeit mit vier Kontakten. Weitere Tätigkeiten haben je zwölf.

| Verfahren | Dreier Erstserie | Dreier neu | Einzel neu | Selten | Zusatzschritte |
|---|---:|---:|---:|---:|---:|
| IJ mit sortierter Lehre | 7.399 | 7.156 | 10.340 | 2.539 | 8.817 |
| IJ gemischt | – | 7.204 | 10.301 | 2.514 | 5.125 |
| Projektion | 6.396 | 6.239 | 9.872 | 2.472 | 0 |
| IF | 7.519 | 7.302 | 10.379 | 2.567 | 0 |
| Nur günstige Wahl | 7.513 | 7.284 | 10.354 | 2.548 | 0 |
| Periodisch | 7.358 | 7.235 | 10.342 | 2.536 | 2.587 |
| Nach Fehlerquote | 7.434 | 7.248 | 10.333 | 2.537 | 3.678 |
| HL erweitert | 5.991 | 5.950 | 9.714 | 2.306 | 21.888 |
| HT | 7.125 | 6.859 | 10.156 | 2.406 | 21.888 |
| HX | 7.137 | 6.967 | 10.192 | 2.489 | 21.888 |
| IJ bis vier Tätigkeiten | 7.344 | 7.192 | 10.296 | 2.516 | 5.457 |

Der Erstlauf verwendet bei allen gelernten Kontrollen seine ursprüngliche Lehre. Der zweite verwendet die gemischte Lehre und führt die alte Prioritätsregel zusätzlich mit. Summiert je Start gewinnt die neue Regel gegen die alte 20 zu 12 und verliert gegen IF 11 zu 21. Auf den einzelnen Aufgaben sinkt das Ergebnis gegen die alte Regel um 39, davon 25 seltene. Bei IJ gegenüber IF ergeben sich 3.269 gegenüber 3.272 Einzelantworten auf 4.608 vom Wechsel betroffenen Aufgaben und 7.032 gegenüber 7.107 auf den übrigen 7.680. Vorübergehend gewechselte Tätigkeiten zählen hier als betroffen.

| Verlauf | IJ | IF | Fehlerquote | HX | Aufrufe IJ von 256 | Zusatzschritte |
|---|---:|---:|---:|---:|---:|---:|
| Stabil | 1.302 | 1.304 | 1.311 | 1.275 | 33 | 381 |
| Umkehr | 1.018 | 1.014 | 1.020 | 1.167 | 32 | 352 |
| Neue Richtung | 736 | 729 | 739 | 714 | 54 | 574 |
| Eine Achse | 860 | 861 | 859 | 784 | 44 | 476 |
| Rückkehr | 1.032 | 1.025 | 1.034 | 1.007 | 73 | 845 |
| Schleichend | 696 | 697 | 701 | 682 | 61 | 649 |
| Rauschen | 909 | 1.005 | 930 | 693 | 96 | 1.104 |
| Fehlende Folgen | 651 | 667 | 654 | 645 | 93 | 744 |

Das vorab definierte Kriterium gegen die fünf budgetierten Kontrollen erfüllt IJ in der Erstserie in keiner von 16 Lagen. Nach Korrektur gelingt es zweimal bei dünn besetzten Regeln, stabil und bei neuer Richtung. Dort schlagen durchgehendes HX bzw. HL das Verfahren trotzdem. Ohne Begrenzung der Aufrufe ist die gelernte Wahl insgesamt um zwölf Dreier schlechter als IJ. Keine Freigabe. Die exportierten IJ-Köpfe belegen 314 bis 740 Byte in der Gegenprobe. Die isolierte Anwendung benötigt die vier fertigen Zeilen. Die vollständige Lernhistorie für ein weiteres Lernen ist darin nicht enthalten.

[Unabhängige Nachrechnung HY](evidence/pt11/effort11hy/verify_hy.py) und [IJ](evidence/pt11/effort11hy/verify_ij.py) erzeugen die Messdateien neu, einschließlich exakter Regression, Kosten, Antwortmasken und Prüfsummen der isolierten Vorhersagen. [Auswertung](evidence/pt11/effort11hy/compare.py). Nächste Hypothese ist, über eine weitere selbst bezahlte Frage zwischen einer Umkehr und zufälligen Widersprüchen zu unterscheiden. Die Fehlerrate allein belegt keinen Bedarf für teure Nachrechnung.
