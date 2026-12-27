# PT11ED · Was bleibt nach einer korrigierten Auskunft?

[Versuchsplan](PT11ED_PLAN.md) · [Stand 772fadf](https://github.com/Griggelor/VibeWeights/commit/772fadf73036b97dbe8da37655ea0278ae309217) · [Auswahlregel](../src/vibeweights/value11ed.py) · [Laborlauf](../scripts/choice11ed.py) · [Neue Texte](../scripts/holdout11ed.py) · [Messprotokoll](evidence/pt11/selection11eb/value.json) · [Prüflauf](https://github.com/Griggelor/VibeWeights/actions/runs/52141786681/job/161232205272)

**Die neue Wertregel verfehlt das Auswahlziel.** Auf 24 neuen Formen kostet sie 417 Punkte bei 25 Fehlern. Die Auswahl nach Unsicherheit erreicht 353 Punkte bei zehn Fehlern. Gegen die drei anderen Kontrollen gewinnt die Wertregel auf dieser Gruppe nach beiden Kriterien. Keine der drei Prüfgruppen erfüllt den vorab verlangten Vergleich mit allen vier Kontrollen. Ein Wechsel zur Wertregel ist damit nicht begründet.

Die frühe Falschauskunft verändert bei der Wertregel in allen 32 Starts die Menge der später gestellten Fragen. Die Korrektur stellt das Modell für die tatsächlich gestellten Fragen bytegenau wieder her. Auf den neuen Formen bleiben gegenüber durchgehend richtigem Unterricht 90 Punkte Mehrkosten. Die elf Folgefragen entscheiden mit darüber, was der Lerner später weiß.

## Vergleich bei richtigen Auskünften

Alle Verfahren beginnen je Start mit denselben sechs Antworten und wählen zwölf weitere verschiedene Fragen aus den 48 DU-Lehrformen. Nur angefragte Indizes liefern Antworten. Die Wertregel kombiniert Unsicherheit mit einer Vorschau auf die Kostenänderung bei den übrigen Angeboten und allen bereits bestätigten Beispielen. Für unbekannte Rollen schätzt sie das Fehlerrisiko aus der Verteilung der Modellwerte. Bei bekannten Rollen zählt die Abweichung von der erhaltenen Antwort. Die Vorschau berücksichtigt die Sperren des DU-Lesers und seine Enthaltungsschwelle von 0,25.

Eine Enthaltung kostet einen Punkt, eine falsche Antwort fünf. Die letzte Spalte zählt die Starts, in denen die Wertregel verglichen mit der jeweiligen Zeile günstiger, gleich teuer oder teurer war.

| Gruppe | Auswahl | Richtig | Offen | Falsch | Kosten | Günstiger / gleich / teurer |
|---|---|---:|---:|---:|---:|---:|
| ED neu | Wertregel | 451 | 292 | 25 | 417 | – |
| ED neu | Unsicherheit | 455 | 303 | 10 | 353 | 12 / 3 / 17 |
| ED neu | DV-Vorschau | 444 | 280 | 44 | 500 | 18 / 5 / 9 |
| ED neu | Fest | 386 | 352 | 30 | 502 | 19 / 4 / 9 |
| ED neu | Zufall | 427 | 315 | 26 | 445 | 17 / 4 / 11 |
| DU zuerst | Wertregel | 279 | 93 | 12 | 153 | – |
| DU zuerst | Unsicherheit | 288 | 93 | 3 | 108 | 9 / 6 / 17 |
| DU zuerst | DV-Vorschau | 286 | 81 | 17 | 166 | 14 / 7 / 11 |
| DU zuerst | Fest | 281 | 101 | 2 | 111 | 7 / 9 / 16 |
| DU zuerst | Zufall | 268 | 105 | 11 | 160 | 12 / 7 / 13 |
| DW danach | Wertregel | 357 | 24 | 3 | 39 | – |
| DW danach | Unsicherheit | 361 | 21 | 2 | 31 | 9 / 10 / 13 |
| DW danach | DV-Vorschau | 360 | 23 | 1 | 28 | 12 / 9 / 11 |
| DW danach | Fest | 334 | 48 | 2 | 58 | 17 / 9 / 6 |
| DW danach | Zufall | 341 | 38 | 5 | 63 | 17 / 9 / 6 |

Auf ED spart die Wertregel gegenüber Unsicherheit elf Enthaltungen, macht aber 15 zusätzliche Fehler. Daraus folgen 64 Punkte Mehrkosten. Auf DU schlägt sie die DV-Vorschau nach beiden Kriterien, auf DW nur den Zufall. Die vier alten Kontrollen reproduzieren auf DU und DW sämtliche Gesamtergebnisse und die einzelnen Kosten je Start aus [DV](PT11DV_RESULTS.md).

## Was bewirken die Schutzterme?

Je Gegenprobe entfällt ein Bestandteil der Auswahl. Die Auswertung verwendet immer denselben Leser und dieselben Kosten. Die drei Ergebnisfelder nennen Kosten und Fehler. Die letzte Spalte zählt Starts mit einer anderen Fragemenge als bei der vollständigen Wertregel.

| Auswahl | ED neu | DU | DW | Andere Menge |
|---|---:|---:|---:|---:|
| Wertregel | 417 / 25 | 153 / 12 | 39 / 3 | – |
| Ohne Sperren in der Vorschau | 434 / 26 | 148 / 8 | 58 / 3 | 32 |
| Ohne Fehlerzuschlag | 376 / 18 | 127 / 7 | 43 / 3 | 32 |
| Ohne bestätigte Beispiele | 417 / 25 | 153 / 12 | 39 / 3 | 0 |

Die Berücksichtigung der Sperren spart auf ED 17 und auf DW 19 Punkte, kostet auf DU aber fünf zusätzliche Punkte. Der Fehlerzuschlag in der Vorschau verschlechtert die Kosten auf ED um 41 und auf DU um 26 Punkte. Auf DW spart er vier. Die Fehlerwahrscheinlichkeit aus den Modellwerten ist unkalibriert. Die Messung belegt keinen einheitlichen Vorteil dieses Zuschlags.

13 der 48 Lehrformen sind bei der Vorhersage gesperrt. Die Wertregel wählt solche Formen in 109 von 384 Zusatzfragen. Sie können das Lernen für andere Texte beeinflussen. Bei jeder der acht Regeln wurden 4.416 frühere Antworten vor und nach einem weiteren korrekten Lernschritt geprüft. Bei der Wertregel waren 1.282 davon gesperrt. Bei keiner Regel wechselte eine dieser früheren Entscheidungen. Ohne Schutz der bestätigten Beispiele blieb auch die Reihenfolge der Wertregel in allen 32 sauberen Läufen gleich. Unter Falschauskunft unterscheiden sich dagegen die ED-Kosten mit und ohne diesen Term bereits vor der Korrektur mit 410 gegenüber 407 Punkten.

## Fehlunterricht, Korrektur und Widerruf

Bei der siebten Antwort vertauscht die Lehrfunktion Akteur und Adressat. Die elf folgenden Antworten sind richtig, ihre Fragen werden unter dem Einfluss der Vertauschung ausgewählt. Erst danach wird die siebte Antwort korrigiert oder entfernt. Die drei rechten Spalten beziehen sich auf dieselbe unter Fehlinformation gewählte Folge. Jedes Feld enthält Kosten und Fehler der Wertregel.

| Gruppe | Durchgehend richtig | Siebte falsch | Korrigiert | Entfernt |
|---|---:|---:|---:|---:|
| ED neu | 417 / 25 | 410 / 15 | 507 / 41 | 514 / 41 |
| DU | 153 / 12 | 206 / 17 | 174 / 16 | 193 / 17 |
| DW | 39 / 3 | 163 / 21 | 63 / 6 | 83 / 6 |

Auf ED führt die Korrektur gegenüber der Falschauskunft zu sieben zusätzlichen richtigen Entscheidungen und 33 weniger Enthaltungen. Gleichzeitig steigen die Fehler von 15 auf 41. Das kostet netto 97 Punkte. Gegenüber dem Entfernen bringt die Korrektur sieben richtige Antworten mehr bei gleicher Fehlerzahl. Auf DU und DW senkt die Korrektur die Kosten gegenüber dem Falschstand um 32 und 100 Punkte.

Auch bei Unsicherheit und DV-Vorschau ändert die Falschauskunft in allen 32 Starts die Fragemenge. Auf ED kostet Unsicherheit nach Korrektur 413 statt 353 Punkte, die DV-Vorschau 509 statt 500. Fest und Zufall behalten in allen Starts dieselben Fragen und erreichen nach Korrektur wieder 502 und 445 Punkte. Damit lässt sich der Einfluss der früheren Auswahl von der Reparatur einer einzelnen Antwort trennen.

Für acht Regeln und 32 Starts stimmen Korrektur und Wiederaufnahme nach Entfernung jeweils bytegenau mit einem Neuaufbau auf derselben Fragefolge überein. Alle 512 Prüfungen bestanden. Das Verfahren passt den Kopf aus den protokollierten Antworten erneut an. Es weist keine lokale Löschung einer Lektion aus einem neuronalen Modell nach.

## Aussagegrenzen und Wiederholung

Pro Start zählen 24 neue Formen sowie je zwölf DU- und DW-Formen. Die 32 Wiederholungen verwenden dieselben Texte. Sechs Namensfolgen und zwei Verben pro neuer Form sowie 72 Varianten je alter Form prüfen die Konsistenz der Rollen. Je Form zählt eine normalisierte Entscheidung vor der Schlussregel. Sieben ED-Formen und zwei DU-Formen sind stets gesperrt. Das erklärt 224 der 292 offenen ED-Entscheidungen der Wertregel. Auf DW ist keine Form gesperrt. Eine Übertragung auf andere Lehrmengen, andere Fehlerarten oder den vollständigen Host bleibt offen.

Der lokale Lauf und die Neuberechnung mit geändertem Python-Hashstart ergaben für das Messprotokoll denselben SHA-256-Wert `55a693853dae47914aafae832a74606b6254ca16dc6e9c6f70e67ad1256bc48d`. Vier [ED-Tests](../tests/test_value11ed.py) und drei [DV-Tests](../tests/test_inquiry11dv.py) bestanden.

```bash
export PYTHONPATH=src:scripts OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
python scripts/choice11ed.py --out local run
PYTHONHASHSEED=122 python scripts/choice11ed.py --out local replay
```
