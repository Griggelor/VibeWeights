# PT11JD · Wie viel eigenes Wissen soll die Entscheidung tragen?

[Vorabplan](PT11JD_PLAN.md) · [Empfänger](../src/vibeweights/share11jd.py) · [Versuch](../scripts/share11jd.py) · [Tests](../tests/test_share11jd.py) · [UCI](evidence/pt11/judge11jc/jd.json) · [MNIST](evidence/pt11/judge11jc/jd_mnist.json) · [Nachrechner](evidence/pt11/judge11jc/verify_jd.py)

**Der gelernte lokale Anteil erfüllt im vorab bestimmten Mischversuch das Hauptkriterium.** Auf 2.000 MNIST-Prüfbildern mit acht verschiedenen Unterrichtsfolgen erreicht JD 13.552 von 16.000 richtigen Ziffern (84,70 %). Das bisherige JA erreicht 13.464 (84,15 %), die beste feste Mischung 13.291 (83,07 %). JD gewinnt gegen beide in sieben von acht Schulen. Das Ergebnis gilt für den simulierten Wechsel der Geberqualität und der eigenen Erfahrung innerhalb eines Ziffernkopfs. Es begründet keine pauschale Ablösung der einfacheren Verfahren.

## JD.1–8 · Entstehung der Gewichte

Pro Schule und Ziffer werden 93 Bilder ohne Zurücklegen gezogen. Zwei Geber besitzen jeweils 32. Die nächsten 21 stehen der eigenen Lehre zur Verfügung. Wenig Erfahrung nutzt davon nur fünf pro Klasse, viel Erfahrung alle 21. Die ersten drei setzen die Zentrierung. Zwei eigene Bilder je Ziffer bleiben zunächst zurück. Für jedes der 45 Paare liegen die beiden Prognosen für diese vier Anwendungen fest, bevor die Richtigkeit der eigenen Antwort eintrifft. Die beiden Richtungen werden erst nach diesem Block mit allen eigenen Beispielen neu bestimmt. Die übrigen acht Bilder pro Klasse dienen ausschließlich zusätzlichen Anwendungen beim Lernen der gemeinsamen Regel. Die Prüfung erhält aus ihnen keine Auskünfte.

Die fremden Beiträge werden zuerst nach der in JA erlernten Regel vorzeichenbehaftet gewichtet. Identische Zeilen erhalten zusammen nur eine Stimme. Das Herkunftsverzeichnis bleibt für den Entzug getrennt. Der Betrag der eigenen und der zusammengefassten fremden Richtung wird jeweils auf dieselbe Summe normiert. Fünf feste Mischungen dienen als Referenz. Die Wahl aus vier Auskünften nimmt die beste dieser Mischungen auf den vorübergehend zurückgehaltenen Beispielen und bei Gleichstand die kleinere lokale Beteiligung. Anschließend nutzt auch diese Kontrolle alle eigenen Beispiele. Die JA-Kontrolle addiert die eigene Zeile mit festem Gewicht zu den signiert gewichteten Gebern. Auch sie erhält die Kopienbehandlung.

Im UCI-Unterricht 27568–27575 entstehen 8 × 45 × 2 × 5 × 16 = 57.600 zusätzliche binäre Entscheidungen. Nur die 3.376 Fälle, in denen sich lokale und fremde Prognose widersprechen, liefern ein Ziel für die Beteiligung. Die binäre Richtigkeit der eigenen Handlung gibt an, welche Seite richtig lag. Bilder kommen in mehreren Aufgaben und Lagen vor. Es handelt sich nicht um 57.600 verschiedene Bilder.

## JD.9–14 · Entscheidung und Widerruf

Eine regularisierte Regression mit 15 Koeffizienten schätzt aus Erfahrungsumfang, den vier Auskünften, Richtungsähnlichkeit, Stärke und Streuung der Quellen sowie Wechselwirkungen den Anteil der eigenen Zeile. Nach Begrenzung auf 0 bis 1.000 bleibt die endgültige Ausgabe eine einzige Zeile je Paar. Optimiert wird der lokale Erfolg bei Widerspruch. Das ist nur eine Näherung für den besten Anteil in einer gewichteten Summe und für die Güte der letzten Mehrheitsentscheidung.

Im Folgenden steht die erste Zahl einer Zeile für die Anzahl eigener Bilder je Ziffer. Bei einer bzw. zwei fremden Quellen kommen deren Richtungen jeweils aus anderen Ziffernpaaren ohne gemeinsame Ziffer. Bei einer Kopie wird die erste Zeile ein zweites Mal angeboten. Die Ablation mit einer Quelle behält ebenfalls die erste. Bei fehlenden Quellen ergibt jede Variante exakt den lokalen Kopf. Im Mischversuch wechseln je Paar Unterrichtsmenge und eine der sieben Lagen nach einer vorab festgelegten zufälligen Anordnung. Eine geloste Ziffer erhält in allen ihren Paaren nur die kleine Erfahrung. Es ist kein zeitlicher Wechsel innerhalb desselben Paars.

**MNIST mit eingefrorener UCI-Kalibrierung.** Acht Schulen 27584–27591. Positionen 500–699 je Ziffer der offiziellen Testfolge. Es sind jeweils 16.000 Anwendungen, gepaart je Schule. Die Eingangsdatei, die frühere Quellenregel und die UCI-Schätzung sind vor der Auswertung über Prüfsummen gebunden.

| Eigene Bilder je Ziffer | JD | 0 % | 25 % | 50 % | 75 % | 100 % | Wahl aus vier | JA |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 5 · Passend | 14.035 | 14.372 | 14.229 | 13.692 | 12.794 | 11.747 | 14.311 | 13.921 |
| 5 · Vertauscht | 14.022 | 14.373 | 14.221 | 13.693 | 12.798 | 11.747 | 14.313 | 13.897 |
| 5 · Eine fremde | 13.318 | 13.820 | 13.766 | 13.340 | 12.611 | 11.747 | 13.738 | 13.256 |
| 5 · Beide fremd | 11.408 | 6.119 | 9.380 | 10.935 | 11.583 | 11.747 | 9.361 | 11.538 |
| 5 · Kopie | 13.769 | 14.150 | 14.093 | 13.587 | 12.741 | 11.747 | 14.066 | 13.397 |
| 5 · Eine Quelle | 13.769 | 14.150 | 14.093 | 13.587 | 12.741 | 11.747 | 14.066 | 13.397 |
| 5 · Keine Quelle | 11.747 | 11.747 | 11.747 | 11.747 | 11.747 | 11.747 | 11.747 | 11.747 |
| 21 · Passend | 14.416 | 14.364 | 14.415 | 14.372 | 14.182 | 13.882 | 14.371 | 14.410 |
| 21 · Vertauscht | 14.419 | 14.367 | 14.418 | 14.369 | 14.183 | 13.882 | 14.370 | 14.407 |
| 21 · Eine fremde | 14.189 | 13.981 | 14.182 | 14.233 | 14.116 | 13.882 | 13.999 | 14.222 |
| 21 · Beide fremd | 13.809 | 6.436 | 10.360 | 12.700 | 13.680 | 13.882 | 10.797 | 13.650 |
| 21 · Kopie | 14.345 | 14.150 | 14.313 | 14.333 | 14.179 | 13.882 | 14.180 | 14.315 |
| 21 · Eine Quelle | 14.345 | 14.150 | 14.313 | 14.333 | 14.179 | 13.882 | 14.180 | 14.315 |
| 21 · Keine Quelle | 13.882 | 13.882 | 13.882 | 13.882 | 13.882 | 13.882 | 13.882 | 13.882 |
| Gemischt | 13.552 | 12.229 | 13.053 | 13.291 | 13.003 | 12.480 | 13.169 | 13.464 |

Bei fünf eigenen Bildern steigt der mittlere Eigenanteil von 26,26 % bei passenden auf 72,64 % bei zwei fremden Quellen. Bei 21 steigt er von 33,76 auf 87,51 %. Mit wenig Erfahrung und passenden Gebern kostet die Einmischung 337 Treffer gegenüber der reinen Geberrichtung. Sind beide Geber fremd, gewinnt bei beiden Unterrichtsmengen die Eigenlehre. Bei 21 Beispielen und passenden Beiträgen beträgt der Vorsprung vor festen 25 % lediglich eine Antwort.

**UCI mit bekanntem Entwicklungsteil.** Acht Schulen 27576–27583 und je 697 dieselben Prüfbilder, zusammen 5.576 Anwendungen pro Lage.

| Eigene Bilder je Ziffer | JD | 0 % | 25 % | 50 % | 75 % | 100 % | Wahl aus vier | JA |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 5 · Passend | 5.126 | 5.154 | 5.136 | 5.068 | 4.940 | 4.716 | 5.149 | 5.114 |
| 5 · Vertauscht | 5.125 | 5.154 | 5.137 | 5.068 | 4.940 | 4.716 | 5.149 | 5.114 |
| 5 · Eine fremde | 5.006 | 5.046 | 5.038 | 5.003 | 4.908 | 4.716 | 5.043 | 4.998 |
| 5 · Beide fremd | 4.633 | 2.560 | 3.765 | 4.407 | 4.703 | 4.716 | 3.636 | 4.613 |
| 5 · Kopie | 5.107 | 5.158 | 5.128 | 5.073 | 4.930 | 4.716 | 5.157 | 5.059 |
| 5 · Eine Quelle | 5.107 | 5.158 | 5.128 | 5.073 | 4.930 | 4.716 | 5.157 | 5.059 |
| 5 · Keine Quelle | 4.716 | 4.716 | 4.716 | 4.716 | 4.716 | 4.716 | 4.716 | 4.716 |
| 21 · Passend | 5.176 | 5.154 | 5.176 | 5.174 | 5.157 | 5.100 | 5.154 | 5.178 |
| 21 · Vertauscht | 5.176 | 5.154 | 5.175 | 5.174 | 5.158 | 5.100 | 5.154 | 5.179 |
| 21 · Eine fremde | 5.126 | 5.069 | 5.104 | 5.131 | 5.136 | 5.100 | 5.077 | 5.123 |
| 21 · Beide fremd | 5.096 | 2.704 | 4.027 | 4.750 | 5.021 | 5.100 | 4.068 | 4.996 |
| 21 · Kopie | 5.173 | 5.158 | 5.168 | 5.185 | 5.159 | 5.100 | 5.158 | 5.182 |
| 21 · Eine Quelle | 5.173 | 5.158 | 5.168 | 5.185 | 5.159 | 5.100 | 5.158 | 5.182 |
| 21 · Keine Quelle | 5.100 | 5.100 | 5.100 | 5.100 | 5.100 | 5.100 | 5.100 | 5.100 |
| Gemischt | 5.058 | 4.596 | 4.818 | 4.963 | 4.965 | 4.875 | 4.843 | 5.025 |

## JD.15–17 · Belastbarkeit und Gegenproben

Gegen JA gewinnt JD im gemischten MNIST-Feld 244 Entscheidungen und verliert 156. Nach Schule lauten die Differenzen −27, +29, +17, +24, +2, +11, +11 und +21. Nachträglich ohne die besten beiden Schulen bleibt ein Vorsprung von 35. Bei der selten unterrichteten Ziffer ergeben sich 1.376 von 1.600 gegenüber 1.371 bei JA und 1.394 bei der Wahl nach vier Antworten. Die seltene Ziffer variiert zwischen Schulen. Die Fünf verursacht insgesamt 514 Fehler von 1.600, die Eins nur 19. Mit Vorrang der höheren Ziffer bei Gleichstand erreichen JD und JA 13.614 und 13.492. Die [Auswertung](evidence/pt11/judge11jc/report.py) liefert zusätzlich alle Einzelbilanzen. Aussagekräftiger als ein Gesamtrang sind die unterschiedlichen Vorzeichen nach Geberlage.

**Fehler vor Übergabe.** Eine unabhängige Gegenprobe bei Start 27576, Paar 0 und fünf eigenen Bildern zeigte zwei scheinbare Konflikte bei fehlender Quelle. Die Nullzeile wurde als fremde Stimme für die erste Klasse gelesen. Der Regressionstest schlug zunächst mit 1 gegen 0 fehl. Jetzt übernimmt bei fehlender nutzbarer Richtung die lokale Prognose auch die Vergleichsstimme und es entsteht kein Konfliktziel. Entzug bei einer noch offenen Auskunft wird abgewiesen. Die betroffenen 24 UCI-Protokolle der beiden Ausfallgruppen und der Mischung ändern sich in den Diagnosen. Alle Gewichte der gemeinsamen Regel, Treffer und Anteile bleiben gleich. Der separate Prüfer musste den leeren Geberfall ebenfalls ausdrücklich behandeln. Der erste Gegenlauf scheiterte dort an der Dimension der leeren Summe.

Nach der Korrektur liefen beide UCI-Experimente mit verschiedenen Hashstarts in 181,525 und 179,789 s bytegleich durch. Der unabhängige Rechner löste die Schätzung aus den Konflikten mit ganzzahliger Rechnung und prüfte alle 120 Zustände in 75,767 s. [GitHub](https://github.com/Griggelor/VibeWeights/actions/runs/52980032751/job/164036658326) benötigte 59,126 und 19,053 s auf MNIST. [Nachbau](COURSE11JC.md).
