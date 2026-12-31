# PT11JA und JB · Das eigene Wissen zur Prüfung der Geber nutzen

[Plan](PT11JA_PLAN.md) · [Lernregel](../src/vibeweights/orient11ja.py) · [Versuch](../scripts/orient11ja.py) · [Tests](../tests/test_orient11ja.py) · [UCI](evidence/pt11/source11is/ja.json) · [MNIST](evidence/pt11/source11is/ja_mnist.json) · [Nachrechner](evidence/pt11/source11is/verify_ja.py)

**Beim Empfänger ist die eigene Erfahrung als Prüfmaßstab wertvoll. Dieselbe lokale Gewichtszeile mit festem Gewicht zur Vorhersage zu addieren, kostet in diesem Versuch 295 bis 338 richtige Ziffern je 16.000 MNIST-Anwendungen.** Der vorab benannte Hauptkandidat erreicht das Erfolgskriterium in keiner Lage. Am besten schneidet die vorab geplante Variante ohne direkten lokalen Summanden ab. Ihre Spitzenstellung ist ein Befund aus dem Vergleich mehrerer Varianten. Vor einer Übernahme muss sie als fest ausgewählter Kandidat gegen weitere einfache Kontrollen bestehen.

## JA.1–4 · Was die Regel lernt

[IY](PT11IY_RESULTS.md) zeigte auf UCI einen Vorteil der unabhängig angepassten linearen Regressionen mit quadratischer Regularisierung. In JA entstehen pro Paar zwei Geberzeilen mit je 64 Beispielen und eine eigene mit 18. Die Empfängerseite erhält die Gebergewichte. Eigene Belege bilden weiterhin den gemeinsamen Koordinatenursprung. Bei 18 bekannten Antworten werden unter anderem Treffer, Übereinstimmung mit der lokalen Richtung, Übereinstimmung mit anderen Gebern und der Nutzen des Weglassens bewertet. Die lokale Zeile selbst ist auf diesen 18 Antworten angepasst. Sie ist hier keine unabhängige Kontrollstichprobe.

Die Kalibrierung entsteht ausschließlich im UCI-Unterrichtspool der ersten 1.100 Bilder. Je Schule und Ziffer werden 81 Bildpositionen ohne Zurücklegen gezogen. Nach den 73 Positionen aus IY bleiben acht weitere für die Bewertung. Für acht Schulen 27528–27535, 45 Paare, drei Lagen und je 16 zusätzliche Anwendungen sind es 17.280 eigene binäre Entscheidungen. Vor der Korrektur stehen die beiden Geberstimmen fest. Die Rückmeldung auf eine Handlung liefert dadurch zwei Zielwerte von −1.000 oder +1.000. Dieselben Bilder kommen in mehreren Paaren, Störungsfällen und teilweise in mehreren Schulen vor.

Aus diesen 34.560 Bewertungen lernt eine regularisierte Regression 17 gemeinsame Koeffizienten. Für einen Beitrag werden −1.000 bis +1.000 Einheiten zugelassen. Ein negatives Gewicht kehrt die Zuordnung um. Ein kleines Gewicht dämpft den Beitrag. Der Hauptkandidat addiert zu den so gewichteten normierten Geberzeilen die normierte lokale Zeile mit Faktor 1.000. Die Variante `no_local` lässt nur diese Addition weg. Eigene Daten, Zentrierung, lokale Regression und ihr Vergleich mit den Gebern bleiben erhalten. Daraus folgt keine Empfehlung, Eigenlehre wegzulassen.

## JA.5–9 und JB.1–2 · Vier Lagen und zehn Verfahren

Jeweils links UCI aus 5.576 und rechts MNIST aus 16.000 vollständigen Ziffernentscheidungen. Die Lagen verwenden entweder passende Beiträge, pro Paar einen Beitrag mit vertauschter Orientierung, einen Beitrag eines anderen Paars ohne gemeinsame Ziffer oder 15 Paare jeder dieser drei Arten. Die letzte Kombination gehört nicht zu den drei Kalibrierungslagen. Die Störungen erzeugt der Versuchsleiter und hält sie vor der Lernregel verborgen.

| Verfahren | Passend | Vertauscht | Fremdes Paar | Gemischt |
|---|---:|---:|---:|---:|
| JA mit lokaler Zeile | 5.127 / 13.113 | 5.125 / 13.094 | 5.043 / 12.505 | 5.101 / 12.956 |
| Nur positive Anteile | 5.127 / 13.113 | 5.066 / 12.596 | 5.045 / 12.538 | 5.078 / 12.807 |
| JA ohne direkte lokale Zeile | 5.193 / 13.438 | 5.192 / 13.432 | 5.061 / 12.810 | 5.144 / 13.251 |
| Erste Quelle entfernt | 5.068 / 12.652 | 5.041 / 12.421 | 4.933 / 11.914 | 4.996 / 12.355 |
| Bei Fehlermehrheit umkehren | 5.129 / 13.195 | 5.129 / 13.195 | 4.957 / 12.022 | 5.065 / 12.814 |
| Beobachtete Trefferbilanz | 5.128 / 13.132 | 5.128 / 13.132 | 5.031 / 12.482 | 5.099 / 12.955 |
| Nur positive Trefferbilanz | 5.128 / 13.132 | 5.067 / 12.622 | 5.039 / 12.561 | 5.075 / 12.833 |
| Gleiches Gewicht aller drei | 5.129 / 13.195 | 4.801 / 10.640 | 4.938 / 12.114 | 4.944 / 11.963 |
| Nur lokale Regression | 4.873 / 11.370 | 4.873 / 11.370 | 4.873 / 11.370 | 4.873 / 11.370 |
| IS auf gleichen Bildern | 4.887 / 11.847 | 4.866 / 11.532 | 4.834 / 11.386 | 4.859 / 11.617 |

Für UCI bleiben die 697 Prüfbilder aus IY bekannt, jetzt mit acht anderen Schulstarts 27536–27543. Das sind Entwicklungswerte. Für MNIST wird der archivierte UCI-Fit unverändert geladen. Die acht Schulen 27544–27551 ziehen Unterricht je Ziffer ab Trainingsposition 1.000. Überschneidungen des Unterrichts mit IY sind möglich. Die offiziellen MNIST-Testpositionen 100 bis 299 innerhalb jeder Ziffer sind von den für IY genutzten Positionen 0 bis 99 getrennt. Es sind **2.000 verschiedene Prüfbilder**, jeweils mit acht Unterrichtsauswahlen und vier Fehlerlagen. Ein direkter Leistungszuwachs zwischen den zwei Testteilen wäre deshalb nicht belastbar. Die IS-Zeile in dieser Tabelle verwendet dieselben Aufgaben wie JA.

## JA.10 und JB.3–4 · Kosten, Fehlerbild und Schlussfolgerung

Die Variante ohne direkte lokale Zeile erreicht auf MNIST 83,99 %, 83,95 %, 80,06 % und 82,82 %. Sie gewinnt gegen JA mit lokaler Zeile in 8, 8, 7 und 8 von acht Schulen. Gegen das gleichmäßige Dreiermittel gewinnt sie jedes Mal alle acht. Gegenüber dem Hauptkandidaten steigen aber die Gleichstände von 236 auf 304, 233 auf 302, 400 auf 943 und 303 auf 576. Im Fall des fremden Paares verfehlt sie 600 von 1.600 Anwendungen der Acht, bei der Eins nur 47. Die feste Auflösung eines Gleichstands zur kleineren Ziffer muss künftig als eigener Einfluss geprüft werden. Der [Klassenbericht](evidence/pt11/source11is/digits.py) wertet die Rohmatrizen aus.

Die Umkehr selbst wirkt. Gegen nur positive Gewichte gewinnt der Hauptkandidat in der vertauschten Lage 498 Treffer und verliert bei fremden Paaren 33. Gegen die rein empirische Trefferbilanz bleibt in der gemischten Lage genau ein Treffer Vorsprung. Es fehlt insbesondere die Kontrolle mit **einfachen Gebermitteln ebenfalls ohne direkte lokale Zeile**. Der Vorteil der besten Variante lässt sich bislang nicht allein dem erlernten Verfahren zuschreiben.

Neuschätzung nach Entzug und Vertauschung der Geber ergibt dieselben Zeilen wie der Neuaufbau. Nach Entfernung beider bleibt die lokale Regression. Das kostet gegenüber JA mit beiden Beiträgen 1.743, 1.724, 1.135 und 1.586 Treffer auf MNIST. Unberührte Paargewichte bleiben gleich. Die 45 fertigen Zeilen pro Verfahren laufen im isolierten Prozess auf Rohpixeln mit Konstante. Für MNIST umfasst ein Kopf 45 × 197 ganzzahlige Parameter einschließlich der Konstanten. Die ursprünglichen Geber werden beim Anwenden nicht geladen. Die Struktur der Paaraufgaben, die Kategorien und die Störungsarten sind vorgegeben. Aussagen zu freien Begriffen oder zur Zusammenführung großer Sprachmodelle wären verfrüht.

UCI lief in 21,777 und 22,462 s, die unabhängige Nachrechnung in 8,859 s. Zwei gezielte Änderungen an Nachweisen wurden verworfen. [GitHub auf MNIST](https://github.com/Griggelor/VibeWeights/actions/runs/52975956754/job/164023139619) benötigte 31,869 s zur Anwendung und 15,777 s zur Nachrechnung. Der Prüfer rekonstruiert die Kalibrierung auf UCI separat. Bei MNIST überprüft er den gebundenen UCI-Stand und rechnet die Testfälle aus den Bildern nach. [Gemeinsamer Nachbau](COURSE11IS.md).
