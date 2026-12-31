# PT11IU · Die Auswahl der Frage hilft, die erlernte Zuteilung unterliegt

[Vorabplan und Folgeplan](PT11IU_PLAN.md) · [Lernregel](../src/vibeweights/query11iu.py) · [Hauptlauf](../scripts/query11iu.py) · [Zeitmessung](../scripts/time11iu.py) · [Folgeversuch](../scripts/check11iu.py) · [Tests](../tests/test_query11iu.py)

**Die gezielte Rückfrage gewinnt 88 vollständige Aufträge gegenüber einer zufälligen Frage auf derselben Tätigkeit.** Eine einfache Zuteilung nach der bisherigen IF-Fehlerquote löst aber 23 Dreier mehr als die gelernte Wahl. Bei bezahlter Prüfung der Verlässlichkeit schlägt die einfache Nachfragekontrolle beide lernenden Varianten im Folgeversuch. Keine Aktivierung.

## IU.1–6 · Den Mehrwert ganzer Aufträge lernen

[Messdatei](evidence/pt11/source11is/iu.json) · [Nachrechner](evidence/pt11/source11is/verify_iu.py). Erste Festlegung 290c81ef. Auf jedem der 128 Unterrichtsstarts entstehen vier getrennte Fälle. Neben IF wird für jede Tätigkeit einmal HX nachgerechnet und einmal die IF-Antwort mit dem kleinsten absoluten Skalarprodukt unter acht gemischten, freien Mustern bezahlt. Das sind 512 Fragen und 512 Nachrechnungen. Alle neun Prognosen stehen vor der Bewertung auf 24 zusätzlichen Dreiern fest. Die 9.216 tatsächlich ausgeführten binären IF-Antworten samt Folgen lassen sich hier eindeutig auf Alternativen umrechnen. Das gilt nur für einen vom Handeln unabhängigen Zielwert. Auf die vier Handlungsmöglichkeiten pro Start umgelegt ergeben sich 7.344 Dreier mit IF, 7.446 mit Frage und 7.299 mit HX. Diese vier Vergleichsfälle teilen sich dieselbe IF-Basis.

Zwei Ridge-Regressionen mit Regularisierung 4 schätzen die Änderung der Dreierzahl aus den 20 HY-Signalen, Nachfrage, kleinster und mittlerer normierter Randbreite sowie dem Widerspruch von Projektion und IF zur gewählten Frage. Das Modell führt je Folge die höchste Schätzung über dem angenommenen Preis von 0,1 Dreiern aus. Bei Gleichstand entscheidet die alphabetische Tätigkeit, dort zuerst die Frage. Fehlerkontrollen nutzen den Anteil falscher IF-Antworten auf beobachteten Kontakten. Pro Frage rekonstruiert ein eigener IF-Zweig den bezahlten Verlauf. Dieses Vorgehen kostet zusätzliche Rechnung. Im deterministischen Vergleich teilen festgelegte Zweige identische HX-Rechnungen. Die Zeitmessung trennt sie.

Je 12.288 verdeckte Dreier und Einzelaufgaben, davon 3.072 seltene Einzelaufgaben. 32 Starts, zwei Familien, acht Verläufe. W/N zählt Startsiege und Niederlagen der gelernten Wahl gegen die angegebene Zeile, über alle 16 abhängigen Lagen je Start. Netto zieht pro Zusatzfrage und HX-Aufruf 0,1 ab. Durchgehendes HX erhält vier Aufrufe.

| Verfahren | Dreier | Einzel | Selten | Fragen | HX | Netto | W/N | W/N netto |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Gelernt | 7.313 | 10.293 | 2.510 | 461 | 37 | 7.263,2 | – | – |
| IF | 7.097 | 10.231 | 2.505 | 0 | 0 | 7.097,0 | 28/4 | 27/5 |
| Fehlerfrage | 7.336 | 10.280 | 2.528 | 512 | 0 | 7.284,8 | 14/16 | 15/16 |
| Fehler-HX | 7.029 | 10.171 | 2.507 | 0 | 512 | 6.977,8 | 26/3 | 26/3 |
| HX | 6.779 | 10.058 | 2.477 | 0 | 2.048 | 6.574,2 | 27/5 | 28/4 |
| Ohne Frage | 7.083 | 10.254 | 2.500 | 0 | 228 | 7.060,2 | 29/3 | 27/4 |
| Ohne HX | 7.331 | 10.296 | 2.510 | 493 | 0 | 7.281,7 | 8/7 | 8/8 |
| Wahl bei Preis null | 7.319 | 10.294 | 2.511 | 468 | 44 | 7.267,8 | 0/3 | 7/3 |
| Zufallsmuster | 7.225 | 10.260 | 2.512 | 461 | 37 | 7.175,2 | 21/7 | 21/7 |

In der letzten Preisvariante gilt nur bei der Wahl der Preis null. Die Tabelle bewertet zur Vergleichbarkeit anschließend wieder mit 0,1. Die gelernte Wahl lässt 14 Folgen unverändert. Die 461 Fragen gewinnen 221 Dreier gegenüber IF, während die 37 Nachrechnungen fünf kosten. Die Rekonstruktion kostet 5.447 IF-Aufbauschritte und 354 HX-Schritte, jeweils Start plus beobachtete Kontakte. Durchgehendes HX benötigt 21.888 Schritte. Diese Größen erlauben keinen direkten Zeitvergleich.

| Verlauf | Gelernt | IF | Fehlerfrage | Fehler-HX | HX | Fragen | HX gewählt |
|---|---:|---:|---:|---:|---:|---:|---:|
| Stabil | 1.276 | 1.273 | 1.284 | 1.278 | 1.245 | 51 | 7 |
| Umkehr | 1.039 | 987 | 1.030 | 1.030 | 1.104 | 51 | 13 |
| Neue Richtung | 729 | 694 | 739 | 681 | 661 | 60 | 2 |
| Eine Achse | 896 | 879 | 904 | 837 | 789 | 56 | 6 |
| Rückkehr | 1.070 | 1.039 | 1.080 | 1.037 | 998 | 60 | 2 |
| Schleichend | 693 | 662 | 697 | 651 | 641 | 60 | 4 |
| Rauschen | 964 | 942 | 947 | 890 | 716 | 63 | 0 |
| Fehlende Folgen | 646 | 621 | 655 | 625 | 625 | 60 | 3 |

## IU.7–11 · Nichtwissen und Zeit

Bei den 461 gewählten Fragen ergibt eine richtige Auskunft 6.530 Dreier, eine falsche 5.982, eine fehlende oder erst nach Abschluss eingespielte je 6.309 wie IF. Alle verspäteten Zuordnungen werden abgewiesen. Über alle 512 Folgen einschließlich HX und Verzicht sind es 7.313, 6.765 und zweimal 7.092. Die Wirkung der falschen Antwort hängt von der Wahl der Frage ab. Diese vier Eingriffe sind von den Störungen der vorangehenden 40 Kontakte getrennt.

[Zeitdaten](evidence/pt11/source11is/iu_clock.json). 96 Folgen auf zwölf getrennten Starts, je 2.304 Dreier und Einzel. Linux x86-64, virtueller AMD EPYC 9V74, Python 3.12.16, NumPy 2.3.5, ein OpenBLAS-Thread. Wie [IN](PT11IN_RESULTS.md) ab Grundlehre bis Zeilenwahl, gemeinsame Vorbereitung, Kalibrierung, Export und Prüfung ausgenommen. Geleerte Richtungs-Caches und gemischte Reihenfolge. Eine begonnene Zusatzaktion darf überziehen. Nutzbar ist nur ein rechtzeitig abgeschlossener Vorschlag. Bei HX bleibt die Projektion, sonst IF. Die simulierte Auskunft hat keine externe Wartezeit.

| Verfahren | Dreier | Einzel | Begonnen / genutzt | Median ms | Mittel ms | Max. ms | ≥100 ms |
|---|---:|---:|---:|---:|---:|---:|---:|
| Gelernt | 1.391 | 1.916 | 94 / 88 | 7,20 | 17,73 | 107,44 | 6 |
| IF | 1.360 | 1.903 | 0 / 0 | 5,09 | 6,09 | 22,67 | 0 |
| Fehlerfrage | 1.394 | 1.929 | 96 / 96 | 6,99 | 9,14 | 33,59 | 0 |
| Fehler-HX | 1.372 | 1.900 | 96 / 37 | 101,79 | 92,88 | 128,03 | 59 |
| HX | 1.144 | 1.811 | 149 / 53 | 105,96 | 113,27 | 180,37 | 96 |
| Ohne Frage | 1.356 | 1.898 | 49 / 17 | 50,29 | 51,12 | 113,41 | 32 |
| Ohne HX | 1.399 | 1.923 | 93 / 93 | 7,06 | 8,22 | 22,56 | 0 |

## IU.12–17 · Eine zweite Auskunft oder ein Verzicht?

[Folgemessung](evidence/pt11/source11is/iu_check.json) · [Nachrechner](evidence/pt11/source11is/verify_iu_check.py). Zweite Festlegung 2ccb1b71. Auf weiteren 128 Unterrichtsstarts mit je 24 bezahlten Folgedreiern gewinnen 512 richtige Zusatzantworten 151 Dreier und 512 absichtlich falsche kosten 233. Zwei neue Schätzungen ersetzen die HX-Alternative. Aus acht gesondert berechneten, simulierten Kontrollantworten mit bekanntem Ergebnis beträgt die geschätzte Verlässlichkeit (Treffer + 1) / 10. Die gelernte Wahl gewichtet damit beide prognostizierten Änderungen. Die einfache Kontrolle verwendet stattdessen die beiden Mittelwerte des Unterrichts, fragt bei positivem Nettoertrag die Tätigkeit mit der höchsten Fehlerquote. Die erzwungene Wahl verzichtet nie. Doppelte Auskunft nutzt ebenfalls die Fehlerquote, lernt bei Übereinstimmung genau einmal. Höchste Nachfrage fragt stets auf der am häufigsten benötigten Tätigkeit. Alle wählen dort das unsicherste der acht Muster.

| Verfahren | Sauber | 1/8 | 1/4 | 1/2 | Kanalbruch | Stationär | Antworten bezahlt | Netto | Netto bei vorhandenen Kontrollen |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Gelernt | 7.236 | 7.158 | 7.102 | 7.071 | 6.945 | 28.567 | 17.941 | 26.772,9 | 28.411,3 |
| IF | 7.110 | 7.110 | 7.110 | 7.110 | 7.110 | 28.440 | 0 | 28.440,0 | 28.440,0 |
| Fehlerfrage | 7.285 | 7.177 | 7.082 | 6.967 | 6.967 | 28.511 | 2.048 | 28.306,2 | 28.306,2 |
| Doppelt | 7.285 | 7.218 | 7.150 | 7.017 | 7.017 | 28.670 | 4.096 | 28.260,4 | 28.260,4 |
| Höchste Nachfrage | 7.350 | 7.227 | 7.124 | 7.007 | 7.007 | 28.708 | 2.048 | 28.503,2 | 28.503,2 |
| Einfache Schätzung | 7.285 | 7.171 | 7.127 | 7.117 | 6.967 | 28.700 | 17.484 | 26.951,6 | 28.590,0 |
| Erzwungen | 7.237 | 7.169 | 7.105 | 7.042 | 6.945 | 28.553 | 18.432 | 26.709,8 | 28.348,2 |

Stationär sind die ersten vier Stufen mit zusammen 49.152 Dreiern auf 32 neuen Starts. Die Kontrollantworten kosten 16.384 zusätzliche Auskünfte je Verfahren mit Schätzung. Gelernt fragt in den vier Stufen 508, 473, 395 und 181 Mal. Die einfache Regel fragt 512, 376, 189 und 23 Mal. Die erste Auskunft war in 0, 71, 155 und 259 von jeweils 512 simulierten Möglichkeiten falsch, die zweite widersprach in 0, 119, 209 und 248 Fällen. Gleiche Zufallsziehungen verbinden die Stufen. Die gelernte Wahl gewinnt brutto gegen IF 17 zu 14 Starts, gegen Nachfrage 14 zu 17, gegen einfache Schätzung 12 zu 20. Netto gegen IF und Nachfrage je 0 zu 32. Beim Kanalbruch sind die acht Kontrollen zuverlässig und die aktuelle Antwort hat 50 % Fehlerrisiko. Alle 512 Entscheidungen entsprechen daher vor dem Empfang der sauberen Lage. Die Auskünfte sind simuliert und voneinander unabhängig. Korreliertes Fehlverhalten von zwei Auskunftsgebern bleibt ungeprüft.

**Entscheidung.** Die bedarfsbezogene Frage als günstige Referenz erhalten. Künftig prüfen, ob schon vorhandene, tatsächlich überprüfbare Auskünfte über mehrere Folgen eine einfache Zuverlässigkeitsschätzung tragen und wie schnell diese nach einem Kanalwechsel verfällt. Die jetzigen acht Prüfungen pro Folge verbrauchen ihren Vorteil.

## Nachbau und Grenzen

Im Projektstamm mit Python 3.12 und NumPy, bei direktem Skriptaufruf mit `PYTHONPATH=src:scripts:tests` und `OPENBLAS_NUM_THREADS=1`. Messskripte schreiben JSON auf die Standardausgabe. Die Uhr getrennt von den deterministischen Dateien vergleichen.

```sh
python -B -W error scripts/query11iu.py
python -B -W error scripts/time11iu.py
python -B -W error scripts/check11iu.py
python -B -W error -m unittest discover -s tests -p test_query11iu.py
python -B -I -S -W error docs/evidence/pt11/source11is/verify_iu.py
python -B -I -S -W error docs/evidence/pt11/source11is/verify_iu_check.py
```

Hauptlauf 113,304 s und optimiert 128,752 s, Folgeversuch 62,748 s und optimiert 48,688 s. Jeweils bei gewechseltem Hashstart 21/91 bytegleich. Zeitlauf 31,427 s. Nachrechner 73,828 s und 50,569 s ohne Projektimporte und NumPy, mit exakter rationaler Regression. Sie prüfen auch alle 672 zeitabhängigen Entscheidungen und Antwortmasken, nicht die verstrichene Zeit selbst. Nur die erste Serie enthält zusätzlich einen isolierten Export der fertigen Köpfe. 20 neue Tests normal und mit `-O` bestanden, ohne Überspringen. Im ersten Debuglauf wies der Fit veränderliche Listen statt Tupeln zurück. Der Erzeuger wurde vor der Hauptprüfung berichtigt.
