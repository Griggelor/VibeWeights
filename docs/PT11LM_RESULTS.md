# PT11LM, LN und LQ · Was eine Entscheidung je Frage bewahrt

[Versuchsplan](PT11LM_PLAN.md) · [Alphabet vorab](PT11LQ_PLAN.md) · [Lernregel](../src/vibeweights/retention11lm.py) · [Durchführung](evidence/pt11/guard11lm/experiment.py) · [Gegenrechnung](evidence/pt11/guard11lm/reference.py) · [Text](evidence/pt11/guard11lm/lm.json) · [Zeichen](evidence/pt11/guard11lm/lq.json)

**Der Schutz des Startkopfes verfehlt das Ziel.** Die 20 Rückfälle in LL betrafen nur Fragen, die beide Spuren zunächst lösten und beide später verfehlten. Unter allen 124 anfänglich lokal gelösten Aufgaben verliert der reine Eigenkopf 25 und gewinnt 59 hinzu. Die lernende Regel rettet netto eine der alten Antworten, gewinnt aber auch eine neue weniger. Das gleiche Endergebnis verbirgt also einen Tausch.

## PT11LM und LN · Sechs bekannte GoEmotions-Schulen

Bei vollständiger Passung. Die 720 Fragen im Unterricht werden je vor der eigenen Lehre gewertet. Die 288 festen Fragen dienen nur der Kontrolle. Verluste und Gewinne am Schluss immer gegenüber dem anfänglichen Eigenkopf. Antworten auf dieselben Eingaben zu verschiedenen Zeitpunkten werden nicht als zusätzliche Fragen gewertet.

| Wahl | Unterricht | Schluss | Verluste | Gewinne |
|---|---:|---:|---:|---:|
| Unveränderter Start | 287 | 124 | 0 | 0 |
| Lokale Neulehre | 350 | 158 | 25 | 59 |
| Gewichtsmittel Start und aktuell | 330 | 147 | 9 | 32 |
| Start nach Abstand | 332 | 149 | 9 | 34 |
| Start nach Gesamtsaldo | 349 | 158 | 25 | 59 |
| Start gelernt | 346 | 158 | 24 | 58 |
| Start gelernt mit Preis vier | 348 | 158 | 25 | 59 |
| Einmalige Übernahme | 361 | 156 | 28 | 60 |
| Übernahme nach Abstand | 354 | 157 | 27 | 60 |
| Übernahme nach Gesamtsaldo | 355 | 155 | 28 | 59 |
| Übernahme gelernt | 358 | 155 | 28 | 59 |
| Übernahme gelernt mit Preis vier | 350 | 157 | 26 | 59 |
| Beide Entscheidungen kombiniert | 352 | 154 | 28 | 58 |

Die LN-Wahl senkt die 17 laufenden Schäden gegenüber aktueller lokaler Lehre auf acht, senkt aber auch die 28 Reparaturen auf 16. Gegen lokal drei Siege, keine Niederlage, drei Gleichstände und +1 nach Abzug der zwei stärksten Gruppen. Auf dem festen Test keine gewonnene und zwei verlorene Gruppen. Mit halb passenden Quellen 353 und 157 statt 355 und 158 bei dauerhafter Nutzung. Bei fremden Quellen 349 und 156 statt 354 und 156. Die vergleichbare Rückkehr auf Ebene ganzer Lektionen aus [LK](PT11LK_RESULTS.md) erreichte bei einfacher Schadengewichtung und sofortiger Auflösung über die drei Angebote zusammen 1.064 und 468 Treffer. LN erreicht 1.060 und 468. Die feinere Wahl allein trägt daher nicht.

Die Regel lernt den Wert eines Widerspruchs erst, wenn der neue Kopf bereits existiert. Eine drohende Regression vor dem Gewichtsupdate prognostiziert sie noch nicht. Die Auswahl routet zwischen Gewichten. Das eigentliche Weiterlernen erfolgt in den zwei LG-Spuren. Das Experiment bildet beide Antworten auch bei späterer Nichtnutzung. In der gemeinsamen Vergleichsrechnung werden drei Punktwertmatrizen pro Frage berechnet, bei der Lehre nochmals für den kontrollierten Vergleich. Keine Einsparung an Rechenzeit. Bei direktem Aufruf muss die Lehre dieselben Köpfe und Eingaben wie die Prognose erhalten. Die Lehrnummer schützt gegen Wiederholung und falsche Reihenfolge. Eine Bindung der Inhalte an eine offene externe Anfrage fehlt.

## PT11LQ · Zwölf neue Buchstabenschulen

[UCI Letter Recognition](https://doi.org/10.24432/C5ZP40) nach Frey und Slate unter [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Aus den 16 diskreten Merkmalen je Zeichen entstehen 256 Indikatoren. Eigene Entnahme, Ausschluss aller mehrfach auftretenden Merkmalsvektoren, getrennte Geber, Schüler und Prüfungen. Daten und Lizenzhinweise im [Plan](PT11LQ_PLAN.md). Es geht um die Zuordnung vorverarbeiteter Merkmale, keine Texterkennung aus Pixelbildern.

| Verfahren | Laufend / 1.440 | Schluss / 576 | Verluste | Gewinne |
|---|---:|---:|---:|---:|
| Start | 800 | 320 | 0 | 0 |
| Lokale Neulehre | 966 | 433 | 24 | 137 |
| Gewichtsmittel | 925 | 408 | 11 | 99 |
| Start gelernt | 949 | 433 | 24 | 137 |
| Nächster Nachbar | 881 | 391 | 71 | 142 |
| Fünf Nachbarn | 783 | 372 | 70 | 122 |
| Einmalige passende Übernahme | 1.010 | 440 | 22 | 142 |
| Übernahme nach Abstand | 994 | 437 | 22 | 139 |
| Übernahme nach Gesamtsaldo | 996 | 439 | 22 | 141 |
| Übernahme gelernt | 1.001 | 440 | 22 | 142 |
| Übernahme gelernt mit Preis vier | 991 | 437 | 24 | 141 |
| Kombination | 984 | 440 | 22 | 142 |
| Gemeinsames Training mit Originalbeispielen und richtiger Klassenzuordnung | 1.059 | 456 | 22 | 158 |

Die fünf Nachbarn liefern am Schluss 372 Treffer, gemessen gegen den Start mit 320. Die gemeinsame Neulehre ist die stärkste Kontrolle, braucht aber die originalen passenden Geberbeispiele samt bekannter Zuordnung. Sie ist eine zusätzliche Vergleichsrechnung und kein Datenzugang für den Schüler.

**Die passende Gewichtsübernahme übertrifft hier lokal in beiden Messungen.** Laufend zehn Siege und keine Niederlage, nach Weglassen der zwei besten Schulergebnisse +29. Am Ende sechs Siege, eine Niederlage und Rest +3. Der Vorsprung kostet 21 neu falsche Antworten bei 65 Reparaturen im Unterricht, am Ende fünf Schäden bei zwölf Reparaturen. Bei vierfachem Preis wären die Salden −19 und −8. Bei halber Passung 995 und 442, bei fremden Quellen 951 und 437. Der Hauptvergleich der lernenden Auswahl bleibt negativ. Sie erreicht im Fremdfall 956 und 436, im Unterricht weiter unter lokal. Daraus folgt [LT](PT11LT_PLAN.md).

## Prüfgrenzen

[Erster LM-Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/53122519444) wegen eines falsch umbenannten historischen Eingabepfades abgebrochen. Den Namen wiederhergestellt und den gesamten Bezugsteil mit LL verglichen. [LM aus Originalen](https://github.com/Griggelor/VibeWeights/actions/runs/53122608313), [Bytevergleich](https://github.com/Griggelor/VibeWeights/actions/runs/53122874155), [LQ aus Originalen](https://github.com/Griggelor/VibeWeights/actions/runs/53122608314) und [Wiederholung](https://github.com/Griggelor/VibeWeights/actions/runs/53122874135) bestanden. Die SVD-Kontrolle rekonstruiert alle 396 historischen Kopfkennungen in LM und sämtliche 198 bzw. 396 Zeilen mit 13 bzw. 16 Kontrollwegen. Ein Test vertauscht die späteren Prüfklassen und verlangt unveränderte Unterrichtsfolgen. Er bezieht sich auf die Gegenrechnung. Die getrennte Durchführung verwendet die festen Fragen ausschließlich zur Auswertung.
