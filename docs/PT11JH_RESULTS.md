# PT11JH · 45 Paaraufgaben in zehn gemeinsame Ausgänge einarbeiten

[Plan](PT11JH_PLAN.md) · [Lineare Abbildung](../src/vibeweights/stack11jh.py) · [Versuch](../scripts/stack11jh.py) · [Tests](../tests/test_stack11jh.py) · [UCI](evidence/pt11/judge11jc/jh.json) · [MNIST](evidence/pt11/judge11jc/jh_mnist.json) · [Nachrechner](evidence/pt11/judge11jc/verify_jh.py)

**Die zweistufige lineare Rechnung lässt sich mit identischen Ausgabewerten in einen eigenen Kopf überführen.** Über alle MNIST-Lagen sinkt die Größe der gepackten Köpfe gegenüber der bisherigen Paarabstimmung um 69,09 %. Im gemischten Fall erreicht der neue Kopf 5.307 von 6.000 Ziffernentscheidungen, die bisherige Abstimmung 5.490. Die Stimmenmehrheit ist eine andere, nichtlineare Entscheidung. Der Verlust entsteht beim Wechsel der Entscheidungsregel. Das Einrechnen der zweiten linearen Stufe selbst verändert keine der geprüften Punktzahlen.

## JH.1–8 · Wo das zusätzliche Wissen entsteht

Acht lokale UCI-Schulen 27600–27607 und acht MNIST-Schulen 27608–27615. Die ersten 64 Beispiele pro Klasse dienen den beiden Gebern, neun dem Empfänger wie in JC. Für die spätere gemeinsame Abbildung werden 20 weitere Anwendungen pro Ziffer getrennt gehalten. Pro Schule und Lage liegen die 200 eigenen Vorhersagen des Hauptverfahrens vor, bevor der Versuch die richtigen Klassen übergibt. Die vollständige Zielziffer liefert mehr Information als die bloße Richtigkeit einer Antwort. Alle kontrollierten Neubildungen nutzen dieselbe Teilung.

Aus den 45 Paarantworten entsteht eine Matrix mit je einer Zeile pro Aufgabe. Die gelernte Quellenbewertung ist die von JC ohne lokalen Summanden. Die Abstimmung und ihre Nachprüfung mit allen 29 eigenen Beispielen pro Ziffer verwenden die ursprünglichen Richtungen. Für die lineare Kombination werden die Richtungen erst auf dieselbe Betragssumme normiert. Die Paarzentrierung geht in den konstanten Term jeder Zeile ein. Die 45 gerichteten Abstände auf den neuen Anwendungen dienen gemeinsam als Eingabe für die Regression auf zehn Indikatoren. Sie darf alle Paare zur Vorhersage jeder Klasse heranziehen.

## JH.9–13 · Wie die Zwischenstufe entfällt

Sei B die Matrix der 45 Zeilen inklusive Konstante, x ein um eine Eins ergänzter Bildvektor und z = Bx. Für die 200 neuen Beispiele enthält s die Summe ihrer z-Vektoren. Die Regression auf z nach Abzug des Mittelwerts und Skalierung liefert ganzzahlig gerundete Koeffizienten C. Die auswertbare Stufe berechnet C(200z − s). Die direkte Matrix lautet 200CB, mit Abzug von Cs in ihrer konstanten Spalte. Die Summe wird vor der Übergabe mit beliebig großen Ganzzahlen gebildet. Vor der Anwendung im festen 64-Bit-Format werden die Betragsgrenzen geprüft. Die Gleichheit bezieht sich auf die gerundete Abbildung.

Ein neuer Prozess erhält nur die zehn Endzeilen je kompaktem Kopf und die Eingaben, keine Paarbank, Geber, Lernbilder oder Projektimporte. Alle zehn Werte jeder Anwendung werden mit der gestuften Berechnung verglichen. Nach dem Entzug des ersten Gebers werden die verbliebene Gewichtung und die letzte Regression erneut angepasst. Nach vollständigem Entzug ergibt der Neuaufbau für alle Lagen genau die eigene Paarbasis mit der zweiten Stufe. Hierfür hält die Lernseite weiter die beteiligten Zeilen und die 200 Anwendungen bereit. Der isolierte Kopf allein ermöglicht diesen Widerruf nicht.

Als Kontrollen dienen außerdem das direkte Addieren gerichteter Paarabstände, zwei unmittelbare lokale Zehnklassenregressionen sowie dieselbe zweite Stufe auf rein eigenen oder gleich gemittelten Paarzeilen. Ein direkter lokaler Kopf lernt mit 290, der andere mit 200 Bildern. Beim Falten fallen für den Hauptkandidaten pro Schule und Lage eine Regression auf 200 × 45 Eingabewerten und die Bildung von zehn neuen Zeilen an. Nach Entzug wird dieser Arbeitsschritt wiederholt. Im Einsatz reichen auf MNIST 1.970 statt 8.865 ganzzahlige Parameter einschließlich der Konstanten. Speicher für spätere Revisionen ist darin nicht enthalten.

## JH.14–15 · Richtige vollständige Ziffern

Jeweils links 5.576 Anwendungen auf den bekannten 697 UCI-Bildern und rechts 6.000 auf 750 MNIST-Bildern. Die offizielle MNIST-Testfolge liefert pro Klasse die Positionen 800–874. Damit gibt es keine Überschneidung mit JC, JD und JG bei den Testpositionen. Die früheren AV-Versuche verwendeten den Bestand bereits. Die acht Schulen variieren den Unterricht, nicht die Prüfmenge.

| Verfahren | Passend | Vertauscht | Fremdes Paar | Gemischt |
|---|---:|---:|---:|---:|
| Gelernte gemeinsame Abbildung | 4.917 / 5.332 | 4.917 / 5.328 | 4.924 / 5.276 | 4.933 / 5.307 |
| Paarabstimmung | 5.154 / 5.599 | 5.154 / 5.599 | 5.069 / 5.372 | 5.126 / 5.490 |
| Paarabstimmung mit neuer Bewertung | 5.155 / 5.599 | 5.155 / 5.599 | 5.072 / 5.388 | 5.130 / 5.503 |
| Abstände summiert | 5.009 / 5.417 | 5.011 / 5.421 | 4.950 / 5.289 | 5.000 / 5.372 |
| Lokal 29 je Klasse | 4.920 / 5.283 | 4.920 / 5.283 | 4.920 / 5.283 | 4.920 / 5.283 |
| Lokal 20 je Klasse | 4.875 / 5.163 | 4.875 / 5.163 | 4.875 / 5.163 | 4.875 / 5.163 |
| Nur eigene Paarbasis | 4.818 / 4.893 | 4.818 / 4.893 | 4.818 / 4.893 | 4.818 / 4.893 |
| Gleiches Gebermittel mit zweiter Stufe | 4.916 / 5.332 | 4.752 / 4.769 | 4.894 / 5.277 | 4.873 / 5.226 |
| Nach erstem Entzug | 4.896 / 5.247 | 4.896 / 5.247 | 4.861 / 5.233 | 4.890 / 5.256 |

Im gemischten MNIST-Feld verliert der Kandidat gegen beide Abstimmungen alle acht Schulen. Gegenüber dem gleich gemittelten Geberangebot mit zweiter Stufe gewinnt er 81 Ziffern und sieben Schulen, gegen den großen lokalen Kopf 24 Ziffern bei vier Siegen und vier Niederlagen. Die häufigsten Verwechslungen entfallen auf die Fünf mit 190 Fehlern unter 600 Anwendungen. Die Abstimmung endet 135 Mal im Gleichstand, die kompakte Regression keinmal. Eine bloße lineare Summe der gerichteten Abstände liegt 65 Treffer vor der gelernten Abbildung.

Alle 32 MNIST-Köpfe sind kleiner als die jeweilige bisherige Paarbank, zusammen 634.813 gegenüber 2.053.914 Byte im gleichen GM-Format. Die feste Summe benötigt zusammen nur 388.513 Byte. Auf UCI stehen 263.454 gegenüber 825.300 und 150.140 Byte. Die Dateigröße hängt auch von der Darstellung der ganzzahligen Koeffizienten ab. Eine Laufzeitbeschleunigung ist daraus nicht abgeleitet. Die nächste Prüfung sollte den Nutzen der Mehrheitsentscheidung bei knapperem Speicher bewahren.

Beide UCI-Durchläufe in 56,836 und 73,084 s ergaben dieselben 92.963 Byte. Der getrennte Rechner löst die Regression im jeweils anderen Raum und prüft zusätzlich die gerundeten Faktoren und die Stufenwerte. [GitHub](https://github.com/Griggelor/VibeWeights/actions/runs/52980032751/job/164036658377) benötigte 21,471 und 8,618 s. [Auswertung](evidence/pt11/judge11jc/report.py) und [Nachbau](COURSE11JC.md).
