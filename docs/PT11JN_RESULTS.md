# PT11JN · Weniger Bits für exakt dieselbe Abstimmung

[Plan](PT11JN_PLAN.md) · [Kopf](../src/vibeweights/compact11jn.py) · [Versuch](../scripts/compact11jn.py) · [Zeitmessung](../scripts/time11jn.py) · [Tests](../tests/test_compact11jn.py) · [Auswertung](evidence/pt11/transfer11ji/report_jn.py) · [Nachrechnung](evidence/pt11/transfer11ji/verify_jn.py)

**Alle 10.647.360 Stimmen bleiben gleich.** In 192 von 192 Vergleichen sind die gekürzten Köpfe kleiner als die bereits binär gepackten ursprünglichen Paarbanken. Auf Fashion-MNIST und KMNIST sinkt der Bedarf je nach Bank um 11,72 bis 13,55 %. Die beiden linearen Zehner benötigen weniger Platz und treffen andere Entscheidungen. Die selektive Rechnung kostet auf UCI mehr Zeit als beide direkten Paarpfade. Für dieses Labor ist daher die direkte Rechnung mit gekürzten Paargewichten vorzuziehen.

## JN.1–5 · Welche Entscheidung erhalten bleibt

Acht Schulen je Bestand, 27724–27731 auf [UCI](evidence/pt11/transfer11ji/jn.json) als Entwicklung, 27732–27739 auf [Fashion-MNIST](evidence/pt11/transfer11ji/jn_fashion.json) und 27740–27747 auf [KMNIST](evidence/pt11/transfer11ji/jn_kmnist.json). Extern je Klasse die Positionen 550 bis vor 700 nach Bereinigung. Pro Schule und Lage dieselben 697 bzw. 1.500 Prüfbilder. Die Summen beruhen auf abhängigen Wiederholungen.

Unterricht und Geberlagen wie in [JH](PT11JH_RESULTS.md). Je Klasse zweimal 32 getrennte Geberbilder, neun eigene, danach 20 zusätzliche. Die eingefrorene JA-Bewertung ohne lokalen Summanden liefert 45 Paarzeilen, einmal vor und einmal nach neuer Beurteilung anhand aller eigenen Bilder. Bei negativem Wert erhält die zweite Klasse eine Stimme, sonst die erste. Stimmengleichstand begünstigt die kleinere Klasse. Die Summe normierter Abstände und die anhand der letzten 200 Antworten gelernte Abbildung verwenden jeweils zehn Zeilen. Die neue Rechnung verändert keine dieser Lernregeln.

| Treffer im Mischfall | UCI von 5.576 | Fashion von 12.000 | KMNIST von 12.000 |
|---|---:|---:|---:|
| Abstimmung | 5.128 | 9.061 | 6.983 |
| Neu bewertete Abstimmung | 5.134 | 9.063 | 7.048 |
| Abstandssummen | 4.964 | 8.624 | 6.504 |
| Gelernte zehn Zeilen | 4.929 | 8.537 | 6.585 |

## JN.6–8 · Warum die Kürzung exakt ist

Der konstante Term enthält die Zentrierung aus der Lehrphase. Die Bildgewichte einer Paarzeile besitzen wegen des gemeinsamen Faktors sechs und der ganzzahligen Kombination der Quellen oft weitere gemeinsame Teiler. Sei g der größte gemeinsame Teiler der Bildgewichte, ersatzweise eins bei einer Nullrichtung. Für ganzzahlige Pixel ergibt das Skalarprodukt der durch g geteilten Bildgewichte einen ganzzahligen Wert z. Schreibe die Konstante als b = gq + r mit 0 ≤ r < g. Dann gilt gz + b ≥ 0 genau für z + q ≥ 0. Auch bei negativem b ist q abzurunden. Abschneiden zur Null kann eine Stimme ändern. Die Umrechnung erhält das Vorzeichen, die ursprüngliche Abstandsskala ist verloren.

Alle vier Köpfe erhalten denselben binären Rahmen. Sieben Bytes Kennung, Zeilenzahl und Dimension, 32 Bytes Prüfsumme, pro Zeile ein Byte Bitbreite, acht Bytes Konstante und die vorzeichenbehafteten Bildgewichte mit minimaler gemeinsamer Bitbreite. Auffüllen bis zur Bytegrenze je Zeile. Die Prüfsumme erkennt versehentliche Änderungen, sie beglaubigt keine Quelle. Größen pro Bestand über acht Schulen und vier Lagen, jeweils alle Köpfe zusammen.

| Gepackte Bytes | UCI | Fashion | KMNIST |
|---|---:|---:|---:|
| Abstimmung im alten GM-Format | 826.056 | 2.615.916 | 2.659.163 |
| Abstimmung binär | 371.424 | 1.037.787 | 1.029.208 |
| Dieselbe Abstimmung gekürzt | 313.352 | 897.218 | 904.528 |
| Neubewertung binär | 371.504 | 1.036.812 | 1.029.168 |
| Neubewertung gekürzt | 301.240 | 895.996 | 908.542 |
| Zehn Abstandssummen binär | 62.936 | 169.190 | 168.926 |
| Zehn gelernte Zeilen binär | 112.280 | 292.093 | 292.693 |

Damit spart die Kürzung zusätzlich zur binären Kodierung Platz. Nach dem Entpacken liegen die Gewichte wieder als 64-Bit-Ganzzahlen vor. Auf den externen Daten belegt die entpackte Bank 70.920 Bytes, der Zehner 15.760. Die Paketgrößen schließen die Lernseite, Arbeitsfelder und Laufzeitumgebung aus.

## JN.9–11 · Selektive Nachrechnung

Jede Zeile verwendet die kleinste Zweierpotenz s, mit der alle nach unten gerundeten Quotienten in ein vorzeichenbehaftetes Byte passen. Der grobe Wert einschließlich exakter Konstante ist eine Untergrenze. Da alle Pixel ganzzahlig zwischen 0 und 255 liegen, ist der Fehler höchstens die Pixelsumme mal (s−1). Enthält das Intervall negative und nichtnegative Werte, rechnet der Empfänger genau dieses Paar nach. Die vollständigen gekürzten Gewichte bleiben im Paket. Die acht Bits beschreiben den groben Koeffizienten, die Matrixmultiplikation läuft in exakt darstellbarer doppelter Genauigkeit.

| Ursprüngliche Abstimmung | UCI | Fashion | KMNIST |
|---|---:|---:|---:|
| Nachgerechnete Stimmen | 50.573 | 72.757 | 90.417 |
| Anteil | 5,04 % | 3,37 % | 4,19 % |
| Abweichende Stimmen ohne Nachrechnung | 2.140 | 1.832 | 2.764 |
| Geänderte Klassen ohne Nachrechnung | 38 | 147 | 227 |

Allein mit dem Mittelpunkt des Intervalls steigt in dieser Bank die Trefferzahl sogar um drei, sechs und 19. Bei der neu bewerteten KMNIST-Bank sinkt sie um elf. Eine ähnliche Trefferquote garantiert keine identische Entscheidung. Mit Nachrechnung ist jede einzelne Stimme sowie jede daraus gebildete Klasse gleich.

## JN.12–15 · Zeit und Prüfung

Die [UCI-Messung](evidence/pt11/transfer11ji/jn_clock.json) verwendet im Mischfall nach einem Aufwärmdurchlauf 15 Anwendungen pro Schule und Verfahren in rotierender Reihenfolge auf bereits entpackten Köpfen. Linux x86-64, gemeldete CPU AMD EPYC 9V74, Python 3.12.16, NumPy 2.3.5, ein BLAS-Thread. Vollständiger Stapel mit 697 Bildern einschließlich Grenzprüfungen und zehn Ausgabewerten. Der selektive Weg berechnet zusätzlich die Vergleichsmaske für die grobe Wahl. Je 120 Messungen auf geteilter Hardware. Entpacken separat.

| Verfahren | Median in ms | Minimum bis Maximum in ms | Entpacken, Median in ms |
|---|---:|---:|---:|
| Direkte Abstimmung | 1,313 | 0,800–12,667 | 1,283 |
| Gekürzt direkt | 1,399 | 0,888–22,992 | 1,291 |
| Gekürzt selektiv | 5,515 | 2,364–24,140 | gleiches Paket |
| Abstandssumme | 0,313 | 0,211–3,753 | 0,238 |
| Gelernte zehn Zeilen | 0,253 | 0,180–15,898 | 0,283 |

In keiner der acht Schulen gewinnt die selektive Variante gegenüber einer direkten Paarrechnung. Für alle vier Geberlagen zusammen beträgt der Median der Aufbauzeit je Schule 0,994 Sekunden. Die komplette Zeitmessung dauerte 13,412 Sekunden. Keine Aussage zu dedizierter Integerhardware oder zum Zeitbedarf auf anderen Zielsystemen.

Die Referenz rekonstruiert aus den Bildern die Auswahl der Geber und die Gewichte mit der JH-Gegenrechnung. Sie löst die Regression im Stichprobenraum und erstellt einen eigenen Bitstrom. Neue Prozesse erhalten ausschließlich die binären Einsatzpakete, Eingaben und das Einsatzmodul. Das Prüfskript vergleicht alle Signale einschließlich exakter und grober Stimmen und der Nachrechnungsmaske. [Fashion-Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/52990600757/job/164071935723) und [KMNIST-Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/52990600757/job/164071935569).

```bash
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
p=docs/evidence/pt11/transfer11ji
python -B -W error -m unittest test_compact11jn test_stack11jh
python -B -O -W error -m unittest test_compact11jn test_stack11jh
python -B -W error scripts/compact11jn.py > /tmp/jn.json
cmp /tmp/jn.json "$p/jn.json"
python -B -I -W error "$p/verify_jn.py"
python -B -W error scripts/time11jn.py > /tmp/jn_clock.json
python -B -I -S -W error "$p/report_jn.py"
for source in fashion kmnist
do
  python -B -W error scripts/compact11jn.py "$source" > "/tmp/jn_$source.json"
  cmp "/tmp/jn_$source.json" "$p/jn_$source.json"
  python -B -I -W error "$p/verify_jn.py" "/tmp/jn_$source.json" "$source"
done
```

Die Schleife setzt beide Originalverzeichnisse voraus. Die Auswertung prüft die archivierte Uhr gegen die Modell- und Ergebnissummen. Neue Zeiten schwanken. Neun neue und neun benachbarte Tests ohne Auslassungen in 2,042 s, optimiert in 0,862 s. Der UCI-Lauf benötigte 9,281 s, der optimierte Prozess mit geändertem Hashstart 17,443 s für dieselben 51.225 Bytes. Unabhängige Nachrechnung in 5,413 s. Keine Änderung der aktiven Population. Nächste technische Frage ist, ob ein kompakterer nichtlinearer Kopf den Speicherabstand zu den zehn Zeilen verringern kann, ohne an der Entscheidungsgrenze Stimmen zu verlieren.
