# PT11BM · Eigene Schrittwahl bei sechs Stimmen

**Die Schrittwahl erfüllt das vorab gesetzte Lernziel. Sie erkennt jedoch eine gezielte Fehlpaarung nicht zuverlässig.** In fünf Durchgängen verbesserte sich der Hörer auf der jeweils neuen Stimme, einmal blieb er unverändert. Bei einem Tausch von 2 und 3 übernahm er einmal ein Update, das drei vorher richtige Antworten auf vertrauten Stimmen zerstörte. Keine automatische Übernahme.

[Vorabplan](VOICES11BM_PLAN.md) · [Vorversuch mit einer Stimme](CROSSMODAL11BM_RESULTS.md) · [Pocket](POCKET11BM.md)

## Hauptmessung

Jede Zeile fasst sechs getrennte Hörermodelle zusammen. Pro Durchgang gibt es 200 neue und 500 vertraute Prüfaufnahmen. Die vertrauten Aufnahmen werden über mehrere Durchgänge wiederverwendet. Eine Stimme im neuen Teil war jeweils für den gesamten Aufbau des betreffenden Spenders ausgeschlossen. Frühere Versuche mit diesem Datensatz und die Überschneidungen zwischen den Durchgängen schließen eine Interpretation als unabhängige Bevölkerungsstichprobe aus.

| Methode | Neu richtig / 1.200 | Neu netto | Alt richtig / 3.000 | Alt netto | Alt verloren | Alt gewonnen |
|---|---:|---:|---:|---:|---:|---:|
| Unverändert und zurückgenommen | 928 | 0 | 2934 | 0 | 0 | 0 |
| Eigene Tonziele, 300 | 929 | +1 | 2934 | 0 | 2 | 2 |
| Direkte Etiketten, 300 | 1125 | +197 | 2912 | −22 | 38 | 16 |
| Bildziele, 300, ganz | 1127 | +199 | 2910 | −24 | 40 | 16 |
| Bildziele, 300, halb | 1046 | +118 | 2931 | −3 | 13 | 10 |
| Eigene Tonziele, 200 | 929 | +1 | 2934 | 0 | 2 | 2 |
| Bildziele, 200, ganz | 1118 | +190 | 2914 | −20 | 37 | 17 |
| Bildziele, 200, halb | 1043 | +115 | 2932 | −2 | 12 | 10 |
| **Bildziele, 200 und 100 zur Auswahl** | **1020** | **+92** | **2933** | **−1** | **9** | **8** |

Die Auswahl brachte 94 neue richtige Antworten und verlor zwei auf der neuen Stimme. 39 Fehler blieben dort bei mindestens 90 % Softmax gegenüber 83 vor der Anpassung. Auf vertrauten Stimmen waren es zehn statt elf. Die feste Halbierung auf 200 Paaren brachte insgesamt 23 zusätzliche neue Treffer gegenüber der Auswahl und opferte dafür drei weitere bisher richtige alte Antworten. Auch diese einfache Referenz erfüllte die Gewinn- und Erhaltungsgrenzen. Die Auswahl ist somit kein allgemeiner Sieger.

| Durchgang | Vorher neu | Halb 300 neu | Halb 300 alt verloren | Schrittwahl | Danach neu | Danach alt verloren | Danach alt netto |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 107 | 135 | 1 | ½ | 134 | 0 | +2 |
| 2 | 177 | 191 | 2 | ¾ | 195 | 4 | −2 |
| 3 | 149 | 179 | 2 | ½ | 178 | 2 | +1 |
| 4 | 131 | 161 | 5 | ¼ | 144 | 2 | −2 |
| 5 | 189 | 195 | 0 | 0 | 189 | 0 | 0 |
| 6 | 175 | 185 | 3 | ¼ | 180 | 1 | 0 |

Die feste Halbierung nach 300 Paaren scheiterte am vierten Durchgang mit fünf statt höchstens vier verlorenen alten Treffern. Bei der Auswahl gab es fünfmal mindestens vier zusätzliche neue Treffer, keine Verschlechterung auf der neuen Stimme und höchstens vier verlorene alte Treffer je Durchgang. Auch gegenüber dem ganzen Schritt und den reinen Tonzielen wurden die geplanten Kriterien erreicht. Im fünften Durchgang veränderte bereits der Viertelschritt drei Entscheidungen auf der Reserve und wurde verworfen.

## Gezielte Störungen

Zufällige Bildreihenfolge und zyklisch verschobene Bildziffern wurden je sechsmal sowohl auf 300 Paaren als auch beim Anpassungsteil der Auswahl abgewehrt. Die Modellbytes blieben identisch. Bei selektivem Tausch der Ziffern 2 und 3 waren pro Durchgang exakt 40 der 200 Lernpaare und 20 der 100 Auswahlpaare falsch. Alle Varianten erhielten je Abschnitt dieselbe Bildmenge.

- Der ganze Schritt mit diesem Tausch erreichte auf den neuen Stimmen noch 921 Treffer, darunter nur 9 von 240 bei den beiden betroffenen Ziffern gegenüber 176 vor dem Update. Auf vertrauten Stimmen gingen 286 richtige Antworten verloren.
- Der halbe Schritt auf allen 300 Paaren erreichte insgesamt 1.015 neue Treffer. Bei den betroffenen Ziffern blieben 156 und damit 20 weniger als vorher. Der Gesamtgewinn verdeckt den Schaden.
- Die Auswahl behielt fünfmal den Ausgangsstand. In Durchgang 4 genügten 115 Übereinstimmungen bei 182 geeigneten Lernpaaren und 61 von 88 vor der Auswahl. Der Viertelschritt erhöhte die zweite Zahl auf 67 und änderte nur eine Reserveentscheidung. Auf den neuen Testfällen stieg die Zahl richtiger Antworten von 131 auf 145. Die vertrauten Stimmen fielen von 498 auf 495. Eine gesonderte Wiederholung zeigte je einen verlorenen Treffer bei 2, 3 und 8.

**Folgerung.** Wenn auch die Auswahlpaare systematisch falsch sind, ist die Übereinstimmung mit ihnen keine unabhängige Kontrolle. Als Nächstes lohnt ein Test mit getrennt erhobenen Bestätigungen für geänderte Klassen. Die hier verwendeten Testetiketten bleiben außerhalb der Auswahl.

## Durchführung und Nachbau

Die numerischen Dateinummern bestimmen die Aufteilung, unabhängig von der Archivsortierung. Geprüft wurden genau 3.000 verschiedene Tonmerkmalszeilen, sechs vollständige Reihen mit je zehn Ziffern und 50 Indizes, übereinstimmende Klassen und Dateischlüssel sowie 60.000 Trainingsbilder. Innerhalb jedes Durchgangs sind alle 300 gezogenen Bilder auch nach Pixelvergleich verschieden. Bekannte Stimmen liefern je Ziffer die Indizes 0–34 zum Training, 35–39 als Reserve und 40–49 zur Endprüfung. Bei der zurückgehaltenen Stimme dienen 0–19 zur Anpassung, 20–29 zur Auswahl und 30–49 zur Endprüfung.

Pro Durchgang trainierte ein neuer 480→80→10-Hörer mit tanh und Adam auf 1.750 etikettierten Tönen. 20 Epochen mit Gruppen bis 64 ergeben 560 Schritte bei Lernrate 0,003. Die Seeds 1 bis 6 folgen der alphabetischen Reihenfolge. Getrennte Zufallsströme aus demselben Seed mischen Spendertraining und Paarung. Der Spender hinterlässt nur seine auf vier Bit übertragenen Inferenzgewichte. Aus Pocket wird ausschließlich der Bildleser benutzt. Der Generator benötigt die richtigen Klassen der Bilder und der neuen Töne für die künstliche Paarung. Der Lernaufruf erhält Tonmerkmale und Bildpixel. Lediglich die direkte Unterrichtskontrolle verwendet dabei Tonetiketten.

Die unveränderte Anpassungsregel aus dem Vorversuch nutzt Bildantworten ab 0,95 Softmax. Für die Auswahl wurden 171–185 von 200 Lernpaaren und 88–94 von 100 Auswahlpaaren berücksichtigt. Mindestens 50 Auswahlpaare, 60 % anfängliche Übereinstimmung, zwei zusätzliche Übereinstimmungen und höchstens eine abweichende Entscheidung auf den 250 alten Reservetönen waren gefordert. Bei Gleichstand zählte der kleinere Schritt. Es gab kein Nachtraining.

```sh
export PYTHONPATH=src:scripts OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -m unittest discover -s tests -p test_voices11bm.py -v
python scripts/voices11bm.py --data data --model tmp/bm/pocket/model.vwp --out tmp/bm/voices.json
python scripts/voices11bm.py --out tmp/bm/voices/repeat.json
```

Die Ausgabepfade müssen neu sein. Die JSON-Berichte enthalten Eingabeprüfsummen, 4-Bit-Modellkennungen, Schrittentscheidungen, abgelehnte Alternativen und Gruppenwerte. Für alle 19 Varianten je Durchgang wurde der einzelne Hörer mit 23.116 Byte separat neu gestartet. Im temporären Verzeichnis lagen ausschließlich der jeweilige Hörer und die beiden Rechenmodule. Alle 700 Prüfvektoren kamen ohne Zielwerte über stdin. Sämtliche Wahrscheinlichkeiten der 114 Neustarts stimmten exakt überein. Nach Rücknahme waren Dateikennung und Verhalten wieder identisch.

Python 3.12.16, NumPy 2.3.5, AMD EPYC 9V74, ein BLAS-Thread. Die beiden Läufe dauerten 16,77 und 17,13 Sekunden. Alle Berichtsfelder außer der Laufzeit waren identisch. Vier datensatzfreie Tests bestanden in 0,015 Sekunden. Die Tests prüfen unter anderem Gleichstand, den Übergang von einer zu zwei Reserveänderungen und Grenzfälle der Übereinstimmung.
