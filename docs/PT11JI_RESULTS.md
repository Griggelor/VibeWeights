# PT11JI · Eigene Erfahrung und wechselnde Geber

[Plan](PT11JI_PLAN.md) · [Regeln](../src/vibeweights/domain11ji.py) · [Schulen](../scripts/domain11ji.py) · [Auswertung](evidence/pt11/transfer11ji/report_ji.py) · [Nachrechnung](evidence/pt11/transfer11ji/verify_ji.py)

**Die Neubewertung lohnt sich. Die auf Ziffern gelernte Regel verliert im Mischfeld gegen eine einfache bedingte Kontrolle.** Den Eigenanteil je Aufgabe und Zeitpunkt neu schätzen. Die quadratisch nach beobachteter Güte gewichtete Unterrichtsmenge als weitere Referenz beibehalten.

## JI.1–8 · Vergleich auf zwei weiteren Domänen

[Quellen, Nachbau und Testgrenzen](COURSE11JI.md). UCI 27616–27623 ist Entwicklung. In der Bestätigung 27624–27631 auf [Fashion-MNIST](evidence/pt11/transfer11ji/ji_fashion.json), 27632–27639 auf [KMNIST](evidence/pt11/transfer11ji/ji_kmnist.json). Pro Schule 200 balancierte Testbilder je Klasse. Acht Schulen teilen dieselben 2.000 Bilder und variieren den Unterricht. Je Quelle 32 Beispiele pro Klasse, im Empfänger fünf oder 21. Die externen Lernbestände umfassen je 60.000 Bilder, die historischen JD-Auslosungen überspringen dann die ersten 1.000 je Klasse.

Ziel ist die Zehnklassenentscheidung aus 45 Paarstimmen. Die beiden jüngsten eigenen Antworten je Seite des Paars dienen zunächst zur Bewertung. Danach lernt die lokale Zeile aus allen Beispielen. Das gewichtete Geberurteil verwendet weiterhin das veröffentlichte JA-Modell. JD schätzt den eigenen Anteil mit 15 festen Koeffizienten aus 3.376 früheren Konflikten. Die einfache Mengenkontrolle zählt pro eigener Beobachtung eins und je verschiedener Quelle 64. Die Qualitätskontrolle multipliziert die 64 mit dem Quadrat des positiven Überschusses richtiger über falsche Antworten der Geberrichtung geteilt durch die Unterrichtsmenge, also mit dem Quadrat eines Anteils zwischen null und eins. Die Geberrichtung wurde bereits mit diesem Unterricht beurteilt. Diese Schätzung ist daher keine unabhängige Validierung.

| Eigene Bilder je Klasse | Eingänge | Fashion JD | Nur Geber | Lokal | KMNIST JD | Nur Geber | Lokal |
|---:|---|---:|---:|---:|---:|---:|---:|
| 5 | einer passend | 11.382 | 12.027 | 10.003 | 8.420 | 9.188 | 6.983 |
| 5 | beide passend | 11.639 | 12.222 | 10.003 | 8.799 | 9.535 | 6.983 |
| 5 | einer fremd, allein | 9.823 | 5.295 | 10.003 | 6.668 | 2.748 | 6.983 |
| 5 | beide fremd | 9.783 | 6.515 | 10.003 | 6.570 | 3.408 | 6.983 |
| 21 | einer passend | 12.117 | 12.027 | 11.819 | 9.196 | 9.188 | 8.590 |
| 21 | beide passend | 12.181 | 12.232 | 11.819 | 9.459 | 9.540 | 8.590 |
| 21 | einer fremd, allein | 11.642 | 5.451 | 11.819 | 8.308 | 2.828 | 8.590 |
| 21 | beide fremd | 11.564 | 6.791 | 11.819 | 8.161 | 3.673 | 8.590 |

## JI.9–16 · Mischung, Zeit und Rückkehr

| Mischfeld je 16.000 | Fashion | KMNIST |
|---|---:|---:|
| JD | 11.252 | 8.344 |
| Bisheriges JA | 11.123 | 8.179 |
| Nur Geber mit lokalem Rückfall | 10.818 | 7.954 |
| Fester Eigenanteil 25 / 50 / 75 Prozent | 11.147 / 11.092 / 10.879 | 8.166 / 8.132 / 7.854 |
| Lokal | 10.642 | 7.408 |
| Wahl aus vier Prognosen | 11.153 | 8.290 |
| Nur Mengen | 11.108 | 8.108 |
| Gewichtete Mengen | 11.369 | 8.374 |
| Zusätzlicher Verzicht aus JJ | 11.217 | 8.258 |

Gegen JA gewinnt JD sieben von acht bzw. alle acht Schulen. Ohne die zwei besten Schuldifferenzen bleiben 42 und 97 zusätzliche Treffer. Gegen gewichtete Mengen fehlen 117 und 30 Treffer, nach Kürzung 185 und 56. Auf [UCI](evidence/pt11/transfer11ji/ji.json) führt JD noch mit 5.039 gegenüber 4.931 der gewichteten Mengen. Bei seltenem Eigenunterricht erzielt JD auf Fashion 1.000 gegenüber 1.024 der Viererwahl. Auf KMNIST 794 gegenüber 724, dort erzielt JA 832. Die frühere Schwäche ist aufgabenspezifisch.

Im zeitlichen Versuch wachsen die eigenen Beobachtungen je Seite von fünf über 13 auf 21. Je Paar wechseln die Beiträge zweimal zwischen fremd und passend, bei neuen Stufen aus allen eigenen Daten neu geschätzt. Verglichen wird mit demselben aktuellen Geberurteil und dem zu Beginn festgehaltenen eigenen Anteil. Auf den beiden späteren Stufen zusammen erreicht JD auf Fashion 23.392 gegenüber 22.060 und auf KMNIST 17.034 gegenüber 15.117, jeweils von 32.000. In beiden Fällen acht gewonnene Schulen, nach Kürzung noch 738 und 1.280 zusätzliche Treffer. Die Stufen sind wiederholte Prüfungen. Die zeitliche Folge wird aus anwachsenden Präfixen rekonstruiert. Ein lernender Auslöser wird hier nicht geprüft.

Nach Entzug beider Quellen kehren alle Wege zur eigenen Zeile zurück. Kopie, Reihenfolge, fehlerfreie Paketwiederholung und Vergleich mit zentrierten Direktentscheidungen sind geprüft. [Tests](../tests/test_domain11ji.py) · [Gegenproben](../tests/test_verify11ji.py). UCI in 115,532 s, optimiert 84,770 s bytegleich. Die unabhängige Rechnung aus der früheren Referenz verwendet einen getrennten Lösungsweg. Keine Aktivierung.
