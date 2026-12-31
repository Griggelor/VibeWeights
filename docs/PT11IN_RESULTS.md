# PT11IN · Zusätzliche Rechnung unter einem CPU-Zeitlimit

[Vorabplan](PT11HY_PLAN.md) · [Plan der Gegenprobe](PT11IJ_REPEAT_PLAN.md) · [Messprogramm](../scripts/clock11in.py) · [Tests](../tests/test_clock11in.py) · [Erstlauf](evidence/pt11/effort11hy/clock_first.json) · [Gegenprobe](evidence/pt11/effort11hy/clock.json) · [Koeffizienten](evidence/pt11/effort11hy/ij.json)

**Die Nachrechnung bringt unter dieser Frist keinen Vorsprung.** In der Gegenprobe erreichen IJ und die günstige Auswahl je 1.428 vollständige Dreieraufträge. IJ nutzt sechs von 56 begonnenen Zusatzrechnungen. Die einfache Fehlerregel erreicht 1.430 Dreieraufträge.

## Messgrenze

Die Projektvorgabe verlangt einen Vergleich unter gleichem Zeitbudget. Der Aufbau setzt die Grenze je Verfahren und Folge bei 100 ms CPU-Zeit im Python-Prozess. Jede Folge enthält 40 Kontakte auf vier Tätigkeiten. Pro Verfahren gibt es zwölf Starts mit je acht Verläufen, insgesamt 96 Folgen, 2.304 Dreieraufträge und 2.304 Einzelaufträge. Die Reihenfolge der Verfahren wird je Folge reproduzierbar gemischt. Der Simulator bestimmt die Folgen der tatsächlich gewählten binären Antworten. Eine fehlende Rückmeldung liefert keinen Zielwert.

Vor jedem Lauf werden die zwischengespeicherten Schätzungen der Richtungsräume geleert. Bezahlte Vorbereitung, Lernen der gemeinsamen Koeffizienten und Aufbau der simulierten Aufgaben liegen vor dem Messfenster. Es umfasst die jeweilige Grundlehre, Zuteilung, Nachrechnung und Auswahl der Gewichtszeilen. Verpacken und Lösen der Prüfaufgaben folgen danach. Gemessen wurde unter Linux x86-64 auf einem virtuellen AMD EPYC 9V74 mit Python 3.12.16 und NumPy 2.3.5. Die Ergebnisse sind abhängig von Hardware, Laufzeitumgebung und Last.

Der Grundweg wird stets abgeschlossen. Ab 100 ms beginnt keine weitere freiwillige Rechnung. Ein begonnener Schritt kann die Grenze überschreiten. Seine verspätete Zeile verfällt und die bereits gültige Grundzeile bleibt erhalten. Früher rechtzeitig angenommene Zeilen bleiben nutzbar. Es gibt keine harte Echtzeitgarantie. „Begonnen“ und „Genutzt“ zählen zusätzliche Berechnungen je Tätigkeit. „Frist“ zählt Folgen, die mindestens 100 ms verbrauchten. Alle Zeitangaben sind Millisekunden je Folge.

## Erster Lauf

Auf den Starts 25376–25387 fällt die Rotation mit der Familie zusammen. Die periodische Vergabe reserviert bei ungleichen Gewichten immer Betrieb und Diagnose, bei dünn besetzten Gewichten immer Einsatz und Wartung. Die festen HT- und HX-Wege bezahlen dabei auch die günstige Mischung und die jeweils andere Endauswahl. Der ursprüngliche IJ-Unterricht bevorzugt kleine Musterkennungen. Deshalb bleibt dieser Lauf getrennt erhalten.

| Verfahren | Begonnen | Genutzt | Dreier | Einzel | Median | Mittel | Maximum | Frist |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| IJ | 108 | 32 | 1.390 | 1.942 | 105,41 | 95,32 | 154,10 | 76 |
| Projektion | 0 | 0 | 1.137 | 1.835 | 1,36 | 2,04 | 15,87 | 0 |
| IF | 0 | 0 | 1.399 | 1.937 | 5,33 | 6,68 | 24,03 | 0 |
| Günstige Auswahl | 0 | 0 | 1.394 | 1.941 | 5,10 | 6,70 | 60,69 | 0 |
| Periodisch | 89 | 25 | 1.398 | 1.946 | 102,57 | 86,94 | 161,04 | 64 |
| Fehlerquote | 103 | 28 | 1.404 | 1.947 | 103,59 | 93,23 | 199,73 | 75 |
| HL erweitert | 270 | 174 | 1.107 | 1.764 | 117,09 | 121,88 | 185,48 | 96 |
| HT | 147 | 51 | 1.146 | 1.840 | 104,53 | 110,48 | 251,33 | 96 |
| HX | 147 | 51 | 1.138 | 1.832 | 103,97 | 109,25 | 166,87 | 96 |
| IJ bis vier Tätigkeiten | 108 | 30 | 1.400 | 1.942 | 103,04 | 95,30 | 137,28 | 78 |

## Nachprüfung auf zwölf neuen Starts

Auf 25996–26007 beginnt die Rotation je Familie dreimal mit jedem Paar. Der neue IJ-Unterricht mischt die freien Muster vor der Auswahl. Die festen HT- und HX-Wege lernen die Projektion und rechnen anschließend ihre eigenen Stimmen aus der bezahlten Folge nach. Die zusätzliche IF-Mischung entfällt. HL aktualisiert direkt den erweiterten Richtungsraum. HT und HX prüfen die Frist nach dem Aufbau, nach jedem vollständigen Kontakt und vor und nach der Endauswahl. Eine HL-Aktualisierung ist ein zusammenhängender Rechenschritt. Die adaptive Wahl bezahlt die vollständige Nachrechnung aller drei Alternativen je angeforderter Tätigkeit. Bei IJ und den zugehörigen Kontrollen kann die Grundzeile aus Projektion oder IF stammen. Die festen aufwendigen Verfahren verwenden bei Fristablauf die Projektion. Die letzte Tabellenzeile hebt nur die Grenze von zwei Tätigkeiten auf.

| Verfahren | Begonnen | Genutzt | Dreier | Einzel | Median | Mittel | Maximum | Frist |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| IJ | 56 | 6 | 1.428 | 1.921 | 101,79 | 71,43 | 249,22 | 50 |
| Projektion | 0 | 0 | 1.217 | 1.843 | 1,90 | 4,19 | 49,79 | 0 |
| IF | 0 | 0 | 1.415 | 1.923 | 10,91 | 15,34 | 110,21 | 1 |
| Günstige Auswahl | 0 | 0 | 1.428 | 1.920 | 10,17 | 13,27 | 56,09 | 0 |
| Periodisch | 32 | 5 | 1.428 | 1.920 | 18,87 | 49,28 | 243,65 | 27 |
| Fehlerquote | 43 | 6 | 1.430 | 1.921 | 26,92 | 56,69 | 251,63 | 37 |
| HL erweitert | 199 | 104 | 1.187 | 1.822 | 128,08 | 141,58 | 310,07 | 95 |
| HT | 105 | 9 | 1.227 | 1.845 | 106,65 | 115,13 | 247,11 | 96 |
| HX | 108 | 12 | 1.226 | 1.841 | 106,87 | 113,15 | 230,45 | 96 |
| IJ bis vier Tätigkeiten | 59 | 8 | 1.427 | 1.920 | 100,20 | 68,55 | 209,85 | 51 |

IJ bringt gegenüber der günstigen Auswahl über alle acht Verläufe zusammen bei einem Start mehr und bei einem weniger Dreieraufträge. Die übrigen zehn sind gleichauf. Gegen die Fehlerquote verliert IJ zwei Starts und gewinnt keinen. Ein zusätzlicher richtiger Einzelauftrag gegenüber der günstigen Auswahl rechtfertigt keine Aktivierung. Schon die IF-Grundlehre allein überschritt einmal die Frist. Die zwei Messungen verwenden unterschiedliche Starts, Lernfragen und Rechenwege. Ihre Differenz isoliert keine einzelne Verbesserung.

## Nachbau und Grenzen

```bash
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1
python -B -W error -m unittest test_clock11in test_effort11hy
python -B -W error scripts/clock11in.py > /tmp/clock-repeat.json
python -B -W error docs/evidence/pt11/effort11hy/audit_in.py
```

Der [Nachrechner](evidence/pt11/effort11hy/audit_in.py) verwendet Projektcode. Er prüft die gespeicherte Gegenprobe und berechnet die Ergebnisse aus den protokollierten Anzahlen rechtzeitig angenommener Zeilen neu. Dazu führt er auch die spezialisierten Verfahren mit dem vollständigen Lernweg ohne Uhr aus. Eine CPU-Dauer oder die tatsächliche Einhaltung des Zeitpunkts lässt sich daraus allein nicht beweisen. Die Grenztests erzwingen den Fristablauf beim letzten Kontakt und bei der Rückgabe. Eine weitere Gegenprobe entfernt Prüfaufgaben und Simulationswahrheiten aus dem vorbereiteten Zustand. Die eigenen bezahlten Beobachtungen bleiben erhalten.

Die 23 Tests bestanden in 7,844 s ohne Warnungen oder Auslassungen. Der neue CPU-Vergleich dauerte einschließlich Vorbereitung und Auswertung 116,595 s verstrichene Zeit. Beim Nachbau sind andere Laufzeiten und damit andere genutzte Zeilen und Treffer zu erwarten. Der separat archivierte Erstlauf umfasst ebenfalls 960 Messwerte. Das aktuelle Skript erzeugt ausschließlich die Gegenprobe.
