# PT11BH2 · Interne Köpfe und externe Partner

[Plan](SOCIETY11BH_PLAN.md) · [Kanalsteuerung](../src/vibeweights/society11bh2.py) · [Studie](../scripts/study11bh2.py) · [Tests](../tests/test_society11bh2.py)

**Keine Übernahme.** Die freie Partnerwahl erreicht mit beiden Kanälen nach drei Generationen 66,78 % richtige Entscheidungen. Im festen Lehrerring sind es 66,84 %. Der Unterschied beträgt genau eine Entscheidung unter 1.728, die freie Wahl gewinnt in drei der acht Linien. Die Streuung der Differenzen zwischen Linien beträgt 1,27 Prozentpunkte. Ein Vorteil aus eigenständiger Arbeitsteilung ist nicht belegt.

## Vier Kombinationen und Kontrollen

Aus echten BB-Sprachwerten für neue synthetische Zettel muss jeder Schüler eine Messung aus 50 Möglichkeiten wählen. Alle acht Linien sehen dieselben 72 Prüfzettel, je zwei Fassungen zu 36 gerichteten Paaren. Es sind **keine** alten Diagnosefragen. Jede Linie variiert die Verteilung der privaten Beispiele und die Reihenfolge der unbeschrifteten Aufgaben. G0 bezeichnet den Start nach privatem Unterricht. Die Trefferquoten in Prozent beziehen sich jeweils auf die Entscheidungen dreier Empfänger.

| Auswahl innerhalb des Modells | Zwischen Modellen | G0 | G1 | G2 | G3 | G3 erster Kopf allein |
|---|---|---:|---:|---:|---:|---:|
| Aus | Aus | 63,14 | 63,31 | 63,02 | 63,08 | 63,08 |
| An | Aus | 64,81 | 64,87 | 64,93 | 64,47 | 63,02 |
| Aus | An | 65,74 | 65,74 | 65,57 | 66,20 | 63,66 |
| An | An | 66,15 | 66,26 | 66,15 | 66,78 | 63,37 |
| An | Fester Ring | 65,80 | 65,68 | 66,20 | 66,84 | 63,60 |
| An | Vertauschte Meldungen | 35,07 | 35,30 | 35,76 | 35,82 | 62,67 |
| An | Jeweils anderer Partner | 65,45 | 65,86 | 65,51 | 66,38 | 63,89 |

Bei beiden offenen Kanälen lösen in G3 alle drei Schüler zusammen 66,67 % der Zettel einstimmig richtig. Ohne beide Kanäle sind es 50,35 %, im Ring 63,72 %. Gleiche Meldungen können dieselben Fehler verbreiten. Einstimmigkeit ist keine unabhängige Bestätigung.

**Entzug bei gleichen Gewichten.** Am unveränderten G3-Stand mit beiden Kanälen verändert das Abschalten der externen Meldungen 91 Entscheidungen und senkt die Trefferquote auf 65,22 %. Abschalten der internen Auswahl verändert 62 Entscheidungen und erhöht die Quote auf 67,01 %. Der andere Lehrer verändert 82 Entscheidungen, Ergebnis 66,09 %. Nach Rückkehr zur ursprünglichen Zuordnung stimmen alle Ausgabewerte exakt. Wird nur beim Übergang von G1 zu G2 der jeweils andere Lehrer eingesetzt, erreicht der einzelne erste Kopf in G2 63,37 % statt 63,54 % und nach Rückkehr in G3 63,25 % statt 63,37 %.

**Fehler im ersten Tauschversuch.** Das Verschieben um eine Zeile ließ bei den sortierten Prüffällen 60 von 72 Zielklassen unverändert. Damit erreichten die vermeintlich vertauschten Meldungen 70,66 %. Ein Regressionstest reproduzierte die falsche Zuordnung. Der korrigierte Zufallszyklus ohne Fixpunkte erhält nur zwei Zielklassen. Die übrigen Arme blieben unverändert. Am eingefrorenen G3-Stand mit beiden Kanälen erreichen 32 weitere zufällige Zyklen im Mittel 36,49 % bei 3,66 Prozentpunkten Streuung. Die Korrektur nutzt denselben Prüfbestand.

## Was haben die Schüler selbst geändert?

Der Projektinitiator gab die beiden Ebenen und ihre Kontrollen vor. ChatGPT implementierte Aufgaben, Lernsignale und Partnerprotokoll. Jeder der drei Schüler besitzt zwei private BH1-Adapter. Der aktive interne Vergleich lässt je Aufgabe den Kopf mit größerem Abstand zwischen erster und zweiter Bewertung antworten. Jeder Schüler wählt aus zwei externen Vorschlägen einen aus und mittelt ihn gleichgewichtet mit seinem eigenen. Der feste Ring bindet jeden Empfänger immer an denselben Lehrer. Ohne externen Kanal sieht jeder Schüler nur seine eigenen Werte. Alle Varianten berechnen dieselben Kopfvorschläge, Auswahlvarianten und Updates. Für die Vergleichsrechnung abgeschaltete Meldungen werden vor der Annahme durch Eigenwerte ersetzt.

Jeder Schüler überprüft anhand 24 gemeinsamer beschrifteter Fälle, wie stark die bisherige Zuverlässigkeit der beiden Lehrer gegenüber ihrer aktuellen Sicherheit zählen soll. Er vergleicht seine vererbte Gewichtung mit zwei benachbarten Varianten. Dieses Verfahren greift den Gedanken aus [BG2](EVOLUTION11BG_RESULTS.md) auf. Der numerische BG2-Schätzer wurde nicht übertragen. Beide Adapter der nächsten Kopie lernen aus der gewichteten Vorhersage auf 16 neuen Fällen ohne Zielwerte. Die 96 privaten beschrifteten Zettel zu Beginn verteilen sich gleichmäßig auf sechs Köpfe, zusätzliche Lehrerantworten gibt es nicht.

Im gemeinsamen Arm kam der zweite Kopf bei 194, 195 und 183 von je 384 Unterrichtsentscheidungen zum Einsatz. Bei 503 von 1.080 aufeinanderfolgenden Entscheidungen innerhalb desselben Unterrichtsblocks wechselte der Lehrer. Überträgt man nur die drei gelernten Gewichtungen auf die frische Startpopulation der jeweils nächsten Linie, erreichen sie wie die reine Abstandswahl 66,15 %. Die Empfänger bewerten die fremden Partner selbst auf ihren Kalibrierfällen. Der Partnerwechsel belegt keine neue Lehrfähigkeit. Gemeinsame Aufgabe und gleichartige Köpfe begrenzen die Aussage. Der nächste Nachweis braucht neue Aufgabenfamilien und Partner mit komplementären, separat belegten Fähigkeiten.

## Nachbau und Grenzen

```bash
export OPENBLAS_NUM_THREADS=1 PYTHONPATH=src:scripts
python -B scripts/study11bh2.py
python -B -m unittest discover -s tests -p test_society11bh2.py -v
```

Python 3.12.16 mit NumPy 2.3.5. Im Messlauf 2,399 s Gesamtzeit, CPU des Hauptprozesses 1,400 s bis zum Trainingsende und 0,588 s für die Prüfung. Sechs Tests in 2,710 s bestanden, ohne Auslassungen. In einem frischen Prozess mit `python -I -S -B` stimmen 1.728 von 1.728 Einzelentscheidungen allein aus übergebenen BB-Eingangsvektoren und den 24 ersten Kopfmatrizen des gemeinsamen G3-Arms. Getrennte Prüfung der Auslese, kein Neustart der gesamten Texteingabe. Keine Messung der fachlichen Rechnung, der Antwortformulierung oder der Interaktion über ein Netzwerk. Keine Änderung von BB oder Weltbildkern.
