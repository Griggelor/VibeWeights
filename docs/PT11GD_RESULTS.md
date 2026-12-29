# PT11GD · Welche Information fehlt dem Empfänger?

[Vorabplan](PT11GD_PLAN.md) · [Kopf](../src/vibeweights/local11gd.py) · [Versuch](../scripts/local11gd.py) · [Tests](../tests/test_local11gd.py) · [Gegenproben](../tests/test_guard11gd.py) · [Modell](evidence/pt11/choice11gc/model11gd.json) · [Messwerte](evidence/pt11/choice11gc/local11gd.json) · [Nachrechnung](evidence/pt11/choice11gc/verify_gd.py)

**Das Hauptziel ist verfehlt.** Nach 24 eigenen Rückfragen erzielt das gelernte Modell 1.893 Treffer, die GA-Tabelle 1.707. Eine direkte Deutung des Unterrichts erreicht 1.898. Sie ist die stärkste lokale Kontrolle für GE. Die fünf Treffer Unterschied sind klein. Gegen die direkte Regel gewinnt das Modell bei gleichbleibender Präferenz drei Starts und verliert fünf, bei zeitabhängiger Präferenz vier und fünf. Keine Aktivierung.

## Was verrät der Unterricht?

Der Projektinitiator gibt das Ziel eigenständigen Kompetenzerwerbs vor. ChatGPT hat den synthetischen FT-Versuch, die Merkmale und alle Regeln entworfen. Eine Besonderheit der Umgebung erklärt die starke direkte Kontrolle. Wenn eine Frage später dreimal nützt, betraf sie die häufigere Aussage. Schon ein einzelner Treffer verrät, dass die andere Aussage häufiger vorkommt. Null Treffer erlauben keinen Schluss über die Häufigkeit. Die Regel zählt diese Stimmen beim jeweiligen Wortpaar und fällt bei Stimmengleichheit auf die Tätigkeit zurück. Bei erneutem Gleichstand wählt sie die Prüfung. Das setzt Kenntnis der simulierten Häufigkeiten voraus.

| Welt | Eigene Fragen | FT-Wörter | GA-Tabelle | Tätigkeit | Mischung | Direkte Stimme | Gewicht | Gewicht und Anzahl | Gelernt |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Stabil | 4 | 795 | 755 | 772 | 773 | 884 | 867 | 867 | 876 |
| Stabil | 12 | 837 | 833 | 852 | 845 | 974 | 859 | 859 | 965 |
| Stabil | 24 | 871 | 874 | 913 | 906 | 987 | 880 | 880 | 986 |
| Zeitabhängig | 4 | 776 | 751 | 754 | 758 | 818 | 803 | 803 | 818 |
| Zeitabhängig | 12 | 785 | 773 | 768 | 780 | 886 | 822 | 822 | 877 |
| Zeitabhängig | 24 | 829 | 833 | 821 | 847 | 911 | 810 | 810 | 907 |

Je Zeile 64 gepaarte Starts mit je acht Prüfentscheidungen und 40 späteren Anwendungen. Alle Werte sind richtige Zusagen. Keine falschen Zusagen. Je Start nach der letzten eigenen Frage 48 Lehrkontakte und 16 Prüfkontakte je Arm. Mit dem gelernten Kopf bleiben am Ende in den beiden Welten 515 bzw. 582 mögliche Zusagen aus. 1.059 bzw. 1.071 Fälle erfordern Schweigen. Dieselben Prüfungen dienen allen drei Zwischenständen, ohne ihre Ergebnisse an den Empfänger zurückzugeben.

- **Eigenes Weiterlernen.** Der gelernte Kopf gewinnt im stabilen Fall erst 216 und dann 100 Treffer und verliert zugleich 127 und 79. Im zeitabhängigen Fall stehen 223 und 133 Gewinnen jeweils 164 und 103 Verluste gegenüber. Verschiedene Fragen decken disjunkte Anwendungen ab. Ein gleich hoher Gesamtertrag kann deshalb vollständig andere richtige Antworten bedeuten.
- **Streuung am Ende.** Gegen die GA-Tabelle gewinnt der gelernte Kopf 30 Starts und verliert 14 bei einer Differenz von −4 bis +12. Zeitabhängig sind es 30 Gewinne und 13 Verluste bei −6 bis +10. Gegen die direkte Stimme ändern sich nur 13 bzw. 14 der je 512 Entscheidungen. 19 neuen Treffern stehen 20 Verluste gegenüber, im zweiten Fall 18 gegen 22.
- **Fehlende Kombinationen.** Bei 132 nie beobachteten Paaren lauten die Trefferzahlen für Tabelle, direkte Stimme und gelernt im stabilen Fall 217, 239 und 240. Bei Zeitabhängigkeit sind es 196, 198 und 195. Für 75 einmal beobachtete Paare ergeben sich 104, 123 und 121 bzw. 100, 123 und 119. Die übrigen 305 Paare tragen den größten Teil des Vorsprungs gegenüber der Tabelle.

## Wie viel erklärt die Anzahl?

| Welt nach 24 eigenen Fragen | Informative Folgen | Gewicht | Gewicht und Anzahl | Gelernt |
|---|---:|---:|---:|---:|
| Stabil | 370 | 0,196593 | 0,196568 | 0,140032 |
| Zeitabhängig | 367 | 0,236600 | 0,235660 | 0,174451 |

Mittlere quadratische Fehler für die geschätzte Wahrscheinlichkeit, dass die Prüfung häufiger ist. Kleinere Werte sind besser. Jeder Vergleich benutzt dieselben informativen Folgen des bezahlten gelernten Arms. Die zusätzliche Stichprobengröße verringert den Fehler geringfügig und bringt keine weiteren Treffer. Mit dem vollständigen Merkmalsatz sinkt der Fehler gegenüber Gewicht allein bei 52 bzw. 57 der 64 Starts. Diese Auswertung gilt bedingt auf mindestens eine erfolgreiche Anwendung. Sie misst keinen separaten kausalen Effekt der Streuung. Auch das vollständige Modell erhält die von uns vorgegebene Deutung von einem oder drei Treffern als Merkmal.

## Was lernt das Modell?

128 separate Starts mit zwei Welten, je 24 eigenen Fragen und acht zufällig bezahlten Zielentscheidungen, zusammen 16.384 Kontakte. Die acht Zielentscheidungen werden mit den drei Unterrichtsständen kombiniert. Die 6.144 Regressionszeilen sind daher abhängig. Die Prüfung umfasst 64 weitere Starts. Eine Tätigkeit erhält je nach zufälliger Zuordnung schließlich zwei, vier, acht oder zehn Beobachtungen. Die Verteilung über „heute“ und „morgen“ wird unabhängig davon gewählt. In der zweiten Welt kehrt sich die bevorzugte Frage pro Tätigkeit mit Wahrscheinlichkeit ½ für „morgen“ um. In beiden Welten weicht ein einzelner Vorgang mit Wahrscheinlichkeit ⅛ von der Präferenz ab.

Die Tabelle nimmt bei bekannten Paaren den größeren mittleren Ertrag, bei unbekannten den der Tätigkeit. Unbeobachtete Aktionen zählen wie in FT als Mittelwert null. Die Mischung gewichtet den Paarunterschied mit der Zahl der Paarbeobachtungen und den Tätigkeitsunterschied mit zwei. Der FT-Wortkopf summiert die beiden signierten Wortgewichte.

Zwei Ridge-Regressionen mit Strafgewicht acht lernen die Ertragsdifferenz und die Richtung der häufigeren Aussage. Das Vorzeichen ist +1 für Prüfung und −1 für Freigabe. Für den beobachteten Ertrag \(r\) ist die erste Zielgröße \(s(2r-3)\). Bei fairer Zufallswahl ist ihr Erwartungswert die Ertragsdifferenz. Für die zweite Zielgröße zählt nur \(r>0\), dann gilt \(s(r-2)\). Die Vorhersage der Richtung wird aus dem Bereich von −1 bis +1 in eine Wahrscheinlichkeit umgerechnet und auf das zulässige Intervall begrenzt.

Drei verschachtelte Merkmalsgruppen nutzen das signierte Gewicht, zusätzlich Normierungen nach Beobachtungszahl und schließlich unter anderem mittlere Erträge, informative Stimmen, ihre Streuung und Paarbelege. Der Empfänger sieht nur die Folge der gewählten Frage. Das Modell speichert die 54 Koeffizienten mit sechs Nachkommastellen in 410 Byte. Die Anwendung lädt im isolierten Prozess allein acht Zellen je Kopf und sichtbare Hinweise. Eine weitere Wiederholung sieht ausschließlich den gelernten Kopf. Kein Spender, kein Unterrichtsverlauf oder Prüfergebnis. Die FT-Anwendung selbst läuft anschließend beim Host. Die fünf FH-Kontrollen in beiden Rollenbelegungen bleiben erhalten. Kern und aktive Population sind unverändert.

## Nachbau

Im Bericht steht je Zeile die Startnummer, Welt, Zahl eigener Fragen, je Arm die sechs Werte gemäß `fields`, die Anzahl informativer Prüffolgen, drei Summen quadratischer Fehler in Millionstel-Einheiten zum Quadrat und drei Gruppen mit null, einem oder mindestens zwei Paarbelegen. Jede Gruppe beginnt mit der Anzahl Fragen, gefolgt von den Treffern je Arm.

```sh
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F PYTHONHASHSEED=122
d=docs/evidence/pt11/choice11gc
python -B -W error -m unittest test_meaning11ft test_filter11ga test_partial11fz test_guard11fz test_local11gd test_guard11gd
python -B -W error scripts/local11gd.py --model | cmp "$d/model11gd.json" -
python -B -W error scripts/local11gd.py | cmp "$d/local11gd.json" -
python -I -B -W error "$d/verify_gd.py"
python -I -B -O -W error "$d/verify_gd.py"
```

Ein ganzzahliger Start als Gleitkommazahl bestand zunächst den Mengenvergleich und scheiterte erst bei der Auswahl der Arbeitskopie. Der Einstieg prüft nun Typ, Trennung und Eindeutigkeit. 30 Tests bestanden in 4,834 s ohne Warnungen, Auslassungen oder Abbrüche. Modell und Bericht blieben bei anderem Hashstart bytegleich. Die unabhängige Rechnung löst die Regressionen mit rationalen Zahlen und bestätigt 24.576 Prüfentscheidungen, Treffer, verlorene Anwendungen und beide Neustartprüfsummen mit und ohne Optimierung. Je eine manipulierte Kopie von Modell und Bericht wurde unter `-O` abgewiesen.
