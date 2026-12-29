# PT11HA, HE, HI, HM und HQ · Was trägt eine bezahlte Zuordnung?

[Vorabplan ab 538796a1](PT11HA_PLAN.md) · [Messung und Rollenwahl](../src/vibeweights/frames11ha.py) · [Versuchsablauf](../scripts/frames11ha.py) · [Rohdaten](evidence/pt11/transfer11gz/frames11ha.json) · [Nachrechnung](evidence/pt11/transfer11gz/verify_ha.py)

**Getrennte Achsenordnungen und fachliche Widersprüche lassen sich im kleinen GP-Versuch gemeinsam behandeln.** HA übertrifft nach eigener Fortbildung in beiden Lagen alle Kontrollen. Bei Lücken gewinnt das einfache Mittel. Gezieltes Nachmessen spart 472 Sensorfragen gegenüber einer vollständigen Wiederholung, der Vorsprung beträgt nur drei vollständige Aufträge. Wenn mehrere Linien dieselbe Tätigkeit beherrschen, lohnt es sich, mehr als eine zuzulassen. Die GH-Gewichtung mit allen Zeilen bleibt dort stärker. Nach dem Wechsel in HQ ist die beste Wahl, die alten Käufe zu behalten und die gesamte neue Zeit selbst zu lernen.

## Hauptlauf mit unveränderter GP2-Mischung

[Vorabstand 59773bd9](https://github.com/Griggelor/VibeWeights/commit/59773bd9). 96 Starts pro Lage. Jeweils 24 neue Dreieraufträge, von denen alle drei Teile gelingen müssen, und 24 weitere einzelne Aufgaben. In den letzten beiden Spalten stehen die Siege und Niederlagen des jeweiligen Hauptwegs gegen die stärkste Kontrolle nach Fortbildung. Gleichstände ergänzen auf 96. Jedes Ergebnis ist eine gepaarte Labormessung. Nur der vorher festgelegte Vergleich gegen alle Kontrollen entscheidet.

| Stufe und Lage | Sofort | Nach Fortbildung | Beste Kontrolle danach | Siege | Niederlagen |
|---|---:|---:|---|---:|---:|
| HA passend | 1.637 | **1.686** | Mittel 1.601 | 50 | 28 |
| HA je eine falsche Tätigkeit | 1.357 | **1.533** | GH 1.381 | 60 | 20 |
| HE je drei fehlende Kanäle | 1.228 | 1.272 | Mittel 1.286 | 35 | 38 |
| HI je zwei fehlende Kanäle und ein Messfehler | 1.394 | 1.410 | Mittel 1.433 | 32 | 41 |
| HM einzelne Spezialisten | 993 | 1.136 | Gezielte Eigenlehre 1.284 | 24 | 63 |
| HM überlappende Fähigkeiten | 1.259 | 1.384 | GH 1.401 | 32 | 38 |
| HQ nach Wechsel | 887 | 1.093 | Behalten und Eigenlehre 1.184 | 31 | 49 |

Je 2.304 einzelne Aufgaben und vollständige Dreieraufträge. Die ursprüngliche Lücke hat 576 Einzelproben. Neu und verloren beziehen sich auf dieselben Prüfaufträge vor und nach den 16 weiteren Lektionen des Hauptwegs. In den Rohdaten sind zusätzlich für beide Stände die gewonnenen und verlorenen Einzel- und Dreieraufgaben gegenüber jeder Kontrolle sowie die Extremwerte und Quadratsummen der gepaarten Differenzen enthalten.

| Lage | Einzeln danach | Lücke danach | Dreier neu / verloren | Gleichmäßig lokal | Gezielt lokal | Mittel | GH | Verschobene GP2-Lehre |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| HA passend | 2.081 | 515 | 168 / 119 | 1.088 | 1.142 | 1.601 | 1.518 | 121 |
| HA widersprechend | 2.008 | 485 | 330 / 154 | 1.088 | 1.142 | 996 | 1.381 | 158 |
| HE | 1.914 | 469 | 161 / 117 | 1.006 | 1.122 | 1.286 | 1.170 | 357 |
| HI | 1.946 | 485 | 145 / 129 | 1.030 | 1.138 | 1.433 | 1.293 | 290 |
| HM einzeln | 1.807 | 445 | 324 / 181 | 1.158 | 1.284 | 850 | 1.204 | 737 |
| HM Überlappung | 1.955 | 493 | 314 / 189 | 1.158 | 1.284 | 1.194 | 1.401 | 523 |
| HQ | 1.835 | 472 | 335 / 129 | 890 | 1.016 | 1.109 | 981 | 456 |

Die letzten fünf Spalten zählen vollständige Aufträge nach Fortbildung. Mittel, GH und verschobene GP2-Lehre erhalten dieselben gekauften Zeilen und Lektionen wie der Hauptweg vor der Rollenauswahl. Beide lokalen Wege verwenden alle Gelegenheiten. Der gezielte Weg gewichtet den Bedarf und die bisherigen Lektionen wie GP und wählt unter drei Eingaben die kleinste eigene Entscheidungssicherheit. Die anderen Wege lernen gleichmäßig. Vorwissen je Tätigkeit 0, 2, 4 und 8 Beispiele in zufälliger Zuordnung. Nach der ersten Anwendung kommen vier je Tätigkeit hinzu. Das gesonderte Gebertraining umfasst bei HA bis HI 792 Beobachtungen je Geber und bei HM und HQ 96 je Linie und Periode. Achtung bei der Übertragung auf reale Kosten. Eine Sensorfrage, eine übernommene Zeile und eine eigene Lektion zählen im Labor gleich viel.

### HA, HE und HI

- **HA** · Auf den Starts 28000–28095 pro Geber sechs [GT-Fragen](PT11GT_RESULTS.md). Ein fremder Sensor liefert die signiert umgeordneten Komponenten der vom Empfänger gesetzten Anregung. Jede Linie hat ihre eigene verborgene Zuordnung. Nach zwölf Messungen, acht Käufen und acht lokalen Beispielen bildet [GP2](PT11GP2_RESULTS.md) aus den zurückübersetzten Zeilen und der lokalen Erfahrung einen eigenen Kopf. Direkter Kauf ohne Ausrichtung bei 20 eigenen Beispielen löst nach Fortbildung 789 und 774 Aufträge. Bei Widerspruch ist je Geber eine zufällige Tätigkeit vollständig invertiert.
- **HE** · Starts 28100–28195. Vollständig ausfallende Kanäle antworten mit Null. Nicht eindeutig zugeordnete Spalten steuern keine Fremdgewichte bei. Bei sechs nutzbaren Kanälen je Geber löst die Teilübernahme 316 Aufträge mehr als das Verwerfen beider Lieferungen nach bezahlter Prüfung mit anschließend 16 eigenen Beispielen. Das einfache Mittel mit denselben Teilgewichten liegt 14 vor GP2.
- **HI** · Starts 28200–28295. Eine lebende Komponente einer der ersten zwölf Antworten kippt im Vorzeichen. Bei verletzter Parität berücksichtigt der Empfänger die noch freien Zuordnungen mit genau einem abweichenden Messwert. Weitere Anregungen teilen die Kandidaten, selbst ein einzelner Kandidat benötigt eine Bestätigung. Die Nachmessungen müssen verlässlich sein. 88-mal genügt eine Frage, achtmal sind zwei nötig. 1.256 Messungen statt 1.728 bei vollständiger Wiederholung der betroffenen Reihe. Je acht Käufe. Der Hauptweg hat damit 664 eigene Lektionen vor Fortbildung, die Wiederholung 192. Auslassen des beschädigten Kanals ergibt 1.350 Aufträge, Wiederholung 1.407. Gegen die Wiederholung 34 Siege und 34 Niederlagen. Keine Zusage für mehrere Fehler oder eine veränderte Darstellung während der Messung.

### HM und HQ

**HM** · Starts 28300–28395. Vier getrennte Ausrichtungen kosten 24 Gelegenheiten, alle Käufe 16 und eigene Lehre 16. Jede Linie lernt für vier Tätigkeiten. Eine oder zwei Linien haben je Tätigkeit die richtige Regel, die übrigen unabhängige Regeln. In der zweiten Lage passt jede Linie zu zwei Tätigkeiten. Der Empfänger bewertet jede gekaufte Zeile an denselben aktuellen eigenen Beispielen. Er lässt jede Zeile mit mehr richtigen als falschen Entscheidungen zu. Für diese Auswahl gibt es keine feste Zahl von Tätigkeiten oder Gebern. Die Vergleichswege verwenden die [GW-Zuordnung](PT11GW_RESULTS.md) auf denselben bezahlten Beispielen, einmal als Permutation und einmal mit freier Einzelwahl je Tätigkeit.

| Nach Fortbildung | GW starr | GW frei | GP2 alle | GP2 ausgewählt | Keine / eine / mehrere Linien pro Tätigkeit | Mehrere Tätigkeiten pro Linie |
|---|---:|---:|---:|---:|---|---:|
| Einzelne Spezialisten | 1.227 | 1.147 | 1.072 | 1.136 | 10 / 95 / 279 | 290 von 384 |
| Überlappung | 1.239 | 1.218 | 1.321 | 1.384 | 0 / 21 / 363 | 371 von 384 |

Bei einzelnen Spezialisten ist die Auswahl zu großzügig. Auch hier nimmt sie in 279 von 384 Fällen mehrere Linien. Bei Überlappung gewinnt sie 145 Aufträge gegen die starre Zuordnung und 63 gegen ungefiltertes GP2. Der Abstand von −17 zu GH bleibt.

**HQ** · Starts 28400–28495. Auf eine eigene erste Periode mit Überlappung folgt ein Wechsel der Zuständigkeiten und der Achsen je Linie. Die Linien behalten ein Viertel ihres alten Lernbeitrags. Eine zufällige Zielregel kehrt sich um. Der Empfänger behält seine eigenen Lektionen und ersetzt die Käufe. Der Rollenfilter sieht nur die eigenen aktuellen Beispiele. Die Kontrolle mit alten Käufen bewertet diese ebenfalls neu, verwendet aber alle 56 Gelegenheiten der zweiten Periode für eigene Lehre. Das Ersetzen erreicht gegen ungefiltertes neues GP2 +99 vollständige Aufträge und gegen Behalten −91. Auf den drei unveränderten Tätigkeiten 1.486 gegen 1.511 von 1.728 richtigen Einzelentscheidungen, 129 hinzugewonnen und 154 verloren. Auf der geänderten Tätigkeit 349 gegen 352 von 576.

Je Start nach Fortbildung alle 16 Zeilen einzeln und alle vier Quellen jeweils vollständig entzogen. Bei 1.920 Eingriffen identische lokale Lektionen, verbleibende Lieferungen, Auswahl und Gewichte wie im getrennten Neuaufbau ohne den jeweiligen Kauf. Der portable GM-Kopf benötigt keine Spender. Gezielt entziehen lässt sich ein Beitrag mit dem gesonderten Verwaltungsstand und den eigenen aktuellen Beispielen.

## Nachprüfung mit ungleicher Abdeckung

[Vorabplan 35c1c6a8](PT11HE_PLAN.md) · [Gewichtung](../src/vibeweights/calibration11he.py) · [Versuch](../scripts/calibration11he.py) · [Rohdaten](evidence/pt11/transfer11gz/calibration11he.json) · [Unabhängige Nachrechnung](evidence/pt11/transfer11gz/verify_he.py)

Die ursprünglichen HE- und HI-Ergebnisse gaben Anlass, die Messabdeckung ausdrücklich zu verwenden. Pro Start fehlen bei einer zufälligen Linie zwei und bei der anderen vier Kanäle. In der zweiten Lage verwendet ein unabhängig gewählter Geber pro Tätigkeit drei falsche Vorzeichen. Je Lage in 77 von 96 Starts eine Zusatzfrage und in 19 zwei. Die 28 Gelegenheiten enthalten wieder acht Käufe. Der Empfänger beobachtet eine echte Null auf einer zugeordneten Achse anders als einen nicht erfassten Kanal.

Auf den Lehrstarts 29000–29063 liefert die eigene binäre Entscheidung nach ihrem Erfolg oder Misserfolg die richtige Richtung. Je zwölf getrennte Entscheidungen vor und nach Fortbildung, zusammen 3.072 pro Schätzung in den beiden Lagen. Eine regularisierte Regression wie bei GP2 gewichtet die lokale Zeile nach null, einer oder zwei gemessenen Quellen an der jeweiligen Achse. Bei Fremdgewichten werden Richtung, Übereinstimmung mit der lokalen Zeile und deren Betrag nach einer oder zwei Quellen getrennt. Ein gemeinsames Merkmal erfasst die Einigkeit der Geber. Die Kontrolle ohne Aufteilung verwendet dieselben Merkmale und Beobachtungen mit zusammengefasster Abdeckung. Beide Gewichtsvektoren vor der Prüfung auf den Starts 29100–29195 eingefroren.

| Lage | Getrennt sofort / danach | Einzeln danach | Ohne Trennung | Mittel | GP2 | GH | Gezielt lokal |
|---|---:|---:|---:|---:|---:|---:|---:|
| Passend | 1.281 / **1.358** | 1.935 | 1.296 | 1.291 | 1.259 | 1.178 | 1.125 |
| Ein schwächerer Geber | 923 / 1.011 | 1.770 | 1.031 | 1.022 | 1.000 | 1.021 | 1.125 |

Bei passenden Regeln +62 vollständige Aufträge gegen dieselbe Schätzung ohne Trennung, 50 Siege und 25 Niederlagen. Gegen Mittel +67, 52 Siege und 23 Niederlagen. Mit schwächerem Geber −20 gegen die zusammengefasste Kontrolle und −114 gegen gezielte Eigenlehre. Die Abdeckung sagt damit wenig über die fachliche Brauchbarkeit. Als Nächstes lohnt die Prüfung einer gemeinsamen Bewertung der gemessenen Abdeckung und der eigenen Widersprüche je Geber auf frischen Fällen.

## Reproduktion und Grenzen

Vom Repository-Stamm aus ausführen. Die Messskripte schreiben ausschließlich JSON auf die Standardausgabe. Die Nachrechner benötigen nur die Standardbibliothek und die archivierten früheren GP-Referenzen.

```sh
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
p=docs/evidence/pt11/transfer11gz
python -B -W error -m unittest test_calibration11he test_guard11ha test_frames11ha test_alignment11gt test_fusion11gp2 test_roles11gw
python -B -W error scripts/frames11ha.py | cmp "$p/frames11ha.json" -
python -B -W error scripts/calibration11he.py | cmp "$p/calibration11he.json" -
for v in "$p/verify_ha.py" "$p/verify_he.py"
do
    python -B -I -S -W error "$v"
    python -B -I -S -O -W error "$v"
done
```

30 Tests in 10,868 Sekunden bestanden, keine Auslassungen oder Warnungen. Der erste Stand des Messhosts hätte eine vertauschte Zeile umbenannt oder aus einem Mehrfachpaket nur die erste Zeile übernommen. Die unabhängigen Gegenproben auf Start 28999 zeigten beide Fehler sowie eine unerkannte ungültige Modusangabe bei leerer Tabelle. Vor der Übersetzung werden Markt, Modus und exakter Zeilenumfang geprüft. Zusätzliche Gegenproben sichern fehlende Mittel vor Kauf und fehlerhafte Auswahlnamen ab. Bei zwei Lücken alle 1.512 einzelnen Ausfallkombinationen im geprüften Neun-Achsen-Rahmen korrekt. Beide Messdateien nach neuem Lauf bytegleich. Die unabhängigen Nachrechner reproduzierten ohne Projektimporte 672 Hauptfälle, die 1.920 Eingriffe und 192 weitere Fälle einschließlich beider Regressionslösungen mit rationaler Rechnung, jeweils auch unter `-O`.

Der Projektinitiator gibt das Ziel der modularen Übernahme vor. ChatGPT entwickelte Messverfahren, Fehlerannahmen, Rollenfilter und Versuchsaufbau. Die Arbeitskopien lernen lokale und fremde Zeilen, die Zuordnungen und im Zusatzversuch die beiden gemeinsamen Gewichtungen. Die Mehrheitsregel und die Kosten sind vorgegeben. Die isolierte Anwendung prüft den portablen numerischen Kopf. Kein Nachweis für Sprachmodelle oder freie Darstellungswechsel. Keine Änderung an Weltbildkern oder aktiver Population, kein nativer Cale-Lauf.
