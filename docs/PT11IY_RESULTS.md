# PT11IY · Übertragung auf echte Handschrift

[Plan](PT11IY_PLAN.md) · [Kopf](../src/vibeweights/ink11iy.py) · [Versuch](../scripts/ink11iy.py) · [Tests](../tests/test_ink11iy.py) · [UCI](evidence/pt11/source11is/iy.json) · [MNIST](evidence/pt11/source11is/iy_mnist.json) · [Nachrechner](evidence/pt11/source11is/verify_iy.py) · [Folgeversuch JA und JB](PT11JA_RESULTS.md)

**Die Quellenbewertung aus dem Zahlenversuch schützt vor vertauschten Zuordnungen.** Bei 45 betroffenen Paaren erreicht sie auf MNIST 5.940 gegenüber 4.343 richtigen Ziffern bei festen Anteilen. Das einfache Umdrehen einer mehrheitlich falschen Richtung vor derselben Auswahl erreicht 6.068. Ohne Störung erreicht die einfache Kombination separat gelernter Ridge-Gewichte sogar 6.696. Der vorab verlangte Sieg gegen alle Kontrollen bleibt in allen sechs Bedingungen aus.

## IY.1–5 · Welche Erfahrung eingebracht wird

Die Kalibrierung aus [IS](PT11IS_RESULTS.md) bleibt unverändert. Wir nehmen lokal die mit scikit-learn 1.8.0 ausgelieferte Fassung von UCI Optical Recognition of Handwritten Digits mit 64 Eingängen. Davon dienen die ersten 1.100 zum Lernen, die letzten 697 zum Prüfen. Es ist eine eigene Teilung des ursprünglichen Testbestands ohne Garantie getrennter Schreiber. Auf GitHub liefert die AV-Aufbereitung 196 Eingänge pro MNIST-Bild. Unterricht kommt ausschließlich aus dem offiziellen Trainingsbestand. Die Prüfung umfasst die ersten 100 Bilder je Ziffer der offiziellen Testfolge. Die Eingabedateien sind an Prüfsummen gebunden.

Je Datensatz verändern acht Zufallsstarts 27520–27527 die Unterrichtsauswahl. Die Prüfbilder bleiben identisch. Jede Schule nutzt 730 Bilder, darunter 320 je Geber und 90 beim Empfänger. Jedes Bild seiner Klasse taucht in neun Paaraufgaben auf. Pro Paar liefern sechs eigene Anfangsbilder die Zentrierung. Auf zwölf weiteren lokalen Kontakten folgen binäre Richtigkeitsmeldungen. Das sind 540 Kontakte je Schule zusätzlich zu 270 Verwendungsvorgängen der Anfangsbilder. Ein Geber lernt pro Paar aus 64 Beispielen. In 0, 15 oder 45 der 45 Paare dreht der Versuchsleiter je eine zufällig gewählte Geberzeile um. Die Störung ist künstlich. Die richtigen Ziffern, die Paarstruktur und das Rückmeldeverfahren sind vorgegeben.

Alle 45 Zeilen stimmen für jedes Prüfbeispiel ab. Bei Gleichstand gewinnt die kleinere Ziffer. Das richtige Paar wird vor einer Entscheidung nicht verraten. Die Gesamtsummen über acht Schulen bezeichnen wiederholte Anwendungen auf 697 bzw. 1.000 verschiedenen Prüfbildern.

## IY.6–7 und IY.10 · Richtige vollständige Ziffern

| Verfahren | UCI 0 | UCI 15 | UCI 45 | MNIST 0 | MNIST 15 | MNIST 45 |
|---|---:|---:|---:|---:|---:|---:|
| IS | 4.902 | 4.893 | 4.904 | 6.068 | 6.033 | 5.940 |
| Feste Anteile | 4.896 | 4.641 | 4.166 | 6.095 | 5.510 | 4.343 |
| IF | 4.914 | 4.910 | 4.903 | 6.074 | 6.000 | 5.701 |
| Auswahl + IF | 4.917 | 4.908 | 4.919 | 6.042 | 5.997 | 5.933 |
| GP2 | 4.844 | 4.858 | 4.864 | 5.997 | 5.989 | 5.865 |
| Fehler zählen | 4.896 | 4.893 | 4.896 | 6.095 | 6.044 | 5.927 |
| Mittlere Richtung | 4.871 | 4.792 | 4.690 | 5.929 | 5.638 | 4.943 |
| Eigene Richtung | 4.756 | 4.756 | 4.756 | 5.274 | 5.274 | 5.274 |
| Ridge lokal | 4.968 | 4.968 | 4.968 | 5.805 | 5.805 | 5.805 |
| Ridge gemittelt | 5.134 | 5.035 | 4.882 | 6.696 | 6.290 | 5.442 |
| Umkehr vor IS | 4.902 | 4.902 | 4.902 | 6.068 | 6.068 | 6.068 |
| Nach erstem Entzug | 4.876 | 4.799 | 4.697 | 5.961 | 5.771 | 5.223 |
| Nach beiden Entzügen | 4.558 | 4.558 | 4.558 | 4.881 | 4.881 | 4.881 |
| Anwendungen | 5.576 | 5.576 | 5.576 | 8.000 | 8.000 | 8.000 |

Auf MNIST beträgt der Unterschied von IS gegenüber festen Anteilen −27, +523 und +1.597. Bei den gestörten Paarmengen gewinnt IS jeweils alle acht Schulen gegen diese Kontrolle, bei sauberen Beiträgen drei. Das Ridge-Mittel gewinnt gegen IS bei null und 15 gestörten Paaren jeweils alle acht Schulen. Bei 45 gewinnt IS alle acht gegen das Mittel und verliert alle acht gegen die Umkehr. Im sauberen Fall stimmen bei IS 67.777 von 72.000 relevanten Paarantworten gegenüber 67.805 bei festen Anteilen. Bei 15 Störungen liegen die unberührten Paare bei 45.102 gegenüber 45.129 von 48.000. Die Gleichstände bei der letzten Abstimmung steigen bei festen Anteilen von 200 auf 1.650, bei IS von 208 auf 263. Mit 45 Störungen entstehen bei IS 350 Fehlentscheidungen für die Fünf und 323 für die Acht. Die [Auswertung](evidence/pt11/source11is/digits.py) zeigt alle Klassen, Paarerfolge, Gleichstände und Schulvergleiche.

## IY.8–9 · Entzug und Überprüfung

Nach Wegnahme der ersten und anschließend der zweiten Quelle wird aus den verbliebenen Zeilen und den eigenen Erfahrungen neu gerechnet. Nach vollständigem Entzug bleibt die Entscheidung unabhängig vom Fehlerbild. Entfernen beider Quellen kostet bei sauberen MNIST-Beiträgen 1.187 Treffer gegenüber IS. Die lokale Regression allein ist dann eine stärkere Alternative. Der Export enthält für jede Zeile das Sechsfache der Gewichte und eine Konstante für die Zentrierung. Der isolierte Prozess verarbeitet die Bilder ohne Geber, Beispielgedächtnis oder installiertes Projekt. Der Versuch prüft die Schranke der Ganzzahlsumme und jede einzelne Paarstimme. Der separate Prüfer rekonstruiert unter anderem die Ridge-Anpassung über die jeweils andere Matrixdarstellung. Drei manipulierte lokale Nachweise wurden verworfen.

Lokal 58,004 und 55,089 s, unabhängige Prüfung 24,079 s. [GitHub mit MNIST](https://github.com/Griggelor/VibeWeights/actions/runs/52975956754/job/164023139272) benötigte 97,172 s für die Anwendung aller 13 Varianten und 44,496 s für den Gegenlauf. Nur Prüfsummen, Zählungen und Verwechslungsmatrizen gehen ins Archiv. [Nachbau](COURSE11IS.md).
