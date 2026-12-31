# PT11HZ, IC, IG und IK · Was lohnt die Weitergabe?

[Vorabplan ab ed21adf7](PT11HZ_PLAN.md) · [Weitergabe](../src/vibeweights/budget11hz.py) · [Versuch](../scripts/budget11hz.py) · [Tests](../tests/test_budget11hz.py) · [Messdaten](evidence/pt11/effort11hy/hz.json) · [Nachrechnung](evidence/pt11/effort11hy/verify_hz.py)

**Alle 288 aufeinanderfolgenden Entzüge stimmen mit dem Neuaufbau überein. Für die gelernte Auswahl fehlt ein verlässlicher Vorteil.** Die wichtigste Gegenprobe lässt die gekauften Tätigkeiten und die Kosten unverändert und vertauscht nur die beiden Zwischenstufen. Sie gewinnt in IC 14 vollständige Aufträge. Der technische Erfolg in IG rechtfertigt keine allgemeine Bevorzugung der Auswahlregel.

## Vollständige Dreieraufträge

HZ, IC und IG haben je 48 getrennte Prüfstarts mit je 24 Einzelaufgaben und 24 Dreieraufträgen. IK wechselt zwischen 24 Starts pro Grenze. Damit sind pro Spalte 1.152 bzw. 576 Dreier möglich. Fett steht der vorab untersuchte Weg. Die letzte Zeile ist eine gesonderte Referenz mit 1.800 Byte.

| Weg | HZ 450 Byte | IC 450 Byte | IG vor Entzug | IK 225 Byte | IK 600 Byte |
|---|---:|---:|---:|---:|---:|
| Eigenlehre | 434 | 450 | 484 | 155 | 149 |
| Nur X | 630 | 612 | 634 | 212 | 220 |
| Nur Y | 611 | 634 | 635 | 218 | 212 |
| Selektiv XY | **622** | 616 | 643 | 195 | 239 |
| Selektiv YX | 618 | 634 | 627 | 198 | 235 |
| Vier Ursprünge direkt | 523 | 507 | 546 | 155 | 228 |
| Sechs Einzelbeiträge direkt | 516 | 508 | 555 | 155 | 193 |
| Ganze Zeile auslassen XY | 617 | 628 | 640 | 199 | 231 |
| Ganze Zeile auslassen YX | 628 | 632 | 633 | 193 | 241 |
| Doppelte Herkunft zulassen | 643 | 635 | 657 | 201 | 240 |
| Gelernte Wahl nur zwischen Paaren und Verzicht | 635 | 617 | 631 | 198 | 235 |
| Gelernt, Reihenfolge umkehren | 645 | 651 | 672 | 212 | 220 |
| Gelernt | 634 | **637** | **672** | 212 | 220 |
| Früheren Plan soweit möglich behalten | – | – | – | 220 | 223 |
| Neu wählen mit eigenen Folgen | – | – | – | **210** | **222** |
| Alle sechs auf allen Tätigkeiten außerhalb des Budgets | 691 | 664 | 730 | 254 | 260 |

**HZ · Starts 29360–29407.** Drei der vier Tätigkeiten erhalten die selektive XY-Kombination. Die Tätigkeit mit dem geringsten Bedarf bleibt lokal. 927 Einzelaufgaben gelingen. Gegen die stärkste budgetierte Kontrolle mit umgekehrter gelernter Reihenfolge gewinnt HZ 132 Dreier und verliert 155 bei 16 Startsiegen und 24 Niederlagen. Die ungefilterte Herkunft gewinnt ebenfalls gegen HZ. Die Vergleiche gelten je Start innerhalb einer Spalte.

**IC · Starts 29408–29455.** Auf 64 getrennten Lernstarts 29296–29359 wurden 144 Gruppen mit 384 Zeilen tatsächlich übertragen. Die übrigen 112 Tätigkeiten blieben lokal. Je Tätigkeit liefern zwei weitere bezahlte Fragen den Unterschied der richtigen Antworten gegenüber derselben Eigenlehre. Der Nettogewinn über alle Lernstarts beträgt 25. Die Lernenden sehen keine Folgen der übrigen Kaufmöglichkeiten. Pro Weg und Erfahrungsgruppe schätzt der Planer den Gewinn je Zweierprobe aus der Summe geteilt durch die Zahl der Beobachtungen plus vier. Er multipliziert mit 1.000, rundet ab und gewichtet mit dem Bedarf. Eine dynamische Programmierung maximiert die Summe unter der Bytegrenze.

Bei sechs oder acht eigenen Beobachtungen misst XY sechs Nettotreffer auf 16 gekauften Gruppen, YX null auf 17. Ab zehn Beobachtungen führt X mit vier auf acht. Entsprechend wählt IC auf jedem Prüfstart zweimal XY und zweimal X. Nur die Tätigkeiten wechseln. Es gelingen 974 Einzelaufgaben. Gegen die umgekehrte Reihenfolge gewinnt IC 28 Dreier und verliert 42 bei 13 Startsiegen und 18 Niederlagen. Gegen Y bleiben trotz drei zusätzlicher Dreier nur 18 Startsiege bei 20 Niederlagen. Der Planer schätzt einzelne Antworten. Sein Zielwert bildet die gemeinsame Erfolgsbedingung aller drei Teile nur näherungsweise ab.

**IG · Starts 29456–29503.** Pro Start eine gemischte Folge aus A bis D, X und Y. Die gekauften Gruppen bleiben fest. Jeder Schritt entfernt eine weitere Identität und berechnet die übrigen Beiträge nach der HU-Mehrheitsregel neu. 204 der 288 Schritte ändern den Anwendungskopf. Die Vergleichsrechnung überspringt alle bis dahin entzogenen Ursprünge von Beginn an, baut die Zwischenstufen neu auf und wiederholt die eigene Lehre. Zustand, übertragene Zeilen, Herkunft und Anwendung stimmen vollständig überein.

| Zahl entzogener Quellen | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Dreier | 672 | 618 | 591 | 533 | 505 | 475 | 484 |
| Einzeln | 961 | 941 | 915 | 911 | 881 | 851 | 849 |
| Übertragene Byte für 48 Starts | 21.600 | 18.450 | 14.850 | 11.400 | 7.950 | 3.900 | 0 |

Die erneute Übermittlung kostet insgesamt 56.550 Byte zusätzlich. Am Ende stimmen alle Gewichte exakt mit der Eigenlehre überein. Die Rücknahme erfordert den Host mit Herkunft und lokalen Anteilen. Ein allein exportierter Anwendungskopf reicht dafür nicht.

**IK · Starts 29504–29551.** Nach der ersten IC-Wahl und ihren acht Rückmeldungen wechseln Achsen und Geberrollen. Eine Zielregel kehrt sich um. Der neue Empfängerstand enthält die frühere Eigenlehre einschließlich der bezahlten Rückmeldungen. Alle Wege greifen auf die neuen Angebote zu. Beibehalten bedeutet, die frühere Auswahl in absteigender Nachfrage soweit finanzierbar erneut anzufordern. Die neue Regel addiert je Tätigkeit beim bisherigen Kauf 250 Punkte je früherem Nettotreffer vor Gewichtung mit der Nachfrage. Gegenüber der eingefrorenen Schätzung ändern sich vier und sieben Pläne. Bei 225 Byte verliert die Aktualisierung zwei Dreier, bei 600 Byte gewinnt sie zwei. Die jeweils stärkste Kontrolle liegt zehn und 19 Dreier vorn. Gegen diese Kontrollen stehen neun zu sieben und acht zu 14 Startsiege und Niederlagen. 422 und 426 Einzelaufgaben gelingen, davon jeweils 355 von 432 auf den unveränderten Tätigkeiten. Keine nachträgliche Auswahl des besseren Falls.

## Kosten, Grenzen und Prüfung

Der Host kalibriert wie in [HU](PT11HU_RESULTS.md) vier Linien. Je Start gibt es 14 eigene Vorbeobachtungen. Je Periode fallen 384 vorgelagerte Lehrkontakte, 24 Achsenfragen und 16 eingehende Zeilen mit zusammen 881 bis 999 Byte an. Der kompakte HU-Verwaltungsstand belegt 4.095 bis 4.308 Byte. Der Host unterrichtet X und Y mit je 24 und den Empfänger mit 24 Beobachtungen. Von maximal 80 Lektionen sind damit 72 verbraucht. Acht weitere werden nur auf den Lernstarts und vor dem IK-Wechsel einzeln je Tätigkeit abgerechnet. Der Lernaufwand von 64 Starts mit insgesamt 28.800 ausgehenden Byte entfällt bei den festen Regeln.

Der Empfänger bekommt je Zeile neun vorzeichenbehaftete 64-Bit-Werte und je ein Byte für Tätigkeit, Sender und Herkunft. Die 75 Byte werden vor seiner Zustimmung belastet. Für den Kauf muss die ganze Gruppe ins Budget passen. Mit drei Plätzen passen weder vier noch sechs direkte Beiträge, beide Wege fallen auf Eigenlehre zurück. Auch bei acht Plätzen schöpft IK nur 7.425 von 14.400 möglichen Byte aus. Verglichen werden gleiche Obergrenzen. Die Grenzen gelten für die Weitergabe je Stand. Hosteingang, Unterricht, Steuerung und der bis zu 456 Byte große ausführbare Kopf sind getrennte Größen.

In einer Fehlerprobe wurden veränderte Paketfelder und eine ersetzte Rückmeldung zunächst akzeptiert. Der Empfänger prüft jetzt die vollständige Zeile gegen das Angebot. Der Übergang übernimmt ausschließlich die einmal bezahlte Rückmeldung. Wiederholte Pakete und abweichende Kennungen werden verworfen. Ein Test verfolgt sämtliche 934 Lehrkontakte über beide Perioden auf Überschneidungen mit den Prüfungen. Ein weiterer verändert die Prüfung ohne Änderung der Wahl oder Gewichte. Zwei anfänglich falsche Testerwartungen betrafen die Sortierung der Tätigkeiten und die mögliche Umverteilung auf eine zweite Tätigkeit.

Der isolierte GM-Prozess hat 3.072 Köpfe mit je 96 Antworten geprüft. Der unabhängige Prüfer nutzt ausschließlich Standardbibliothek und skalare Rechenfunktionen aus der [HU-Nachrechnung](evidence/pt11/choice11ht/verify_hu.py). Er zählt alle zulässigen Pläne auf und rekonstruiert Herkunft, Kosten, Gewichte, Treffer und Antwortprüfsumme aus den Starts. Die Sensormessung selbst prüft der Hauptlauf. Der Prüfer wies eine um ein Byte veränderte Abrechnung zurück.

```bash
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1
p=docs/evidence/pt11/effort11hy
python -B -W error -m unittest test_budget11hz test_lineage11hu
python -B -O -W error -m unittest test_budget11hz test_lineage11hu
python -B -W error scripts/budget11hz.py | cmp - "$p/hz.json"
PYTHONHASHSEED=924 python -B -O -W error scripts/budget11hz.py | cmp - "$p/hz.json"
python -B -I -S -W error "$p/verify_hz.py"
python -B -I -S -O -W error "$p/verify_hz.py"
```

Python 3.12.16 und NumPy 2.3.5. 13 neue und sieben HU-Tests bestanden in 0,966 und 0,832 Sekunden. Beide Nachbauten waren in 10,945 und 11,821 Sekunden bytegleich. Die unabhängigen Prüfungen bestanden in 6,624 und 5,683 Sekunden. Keine Warnungen, Auslassungen oder Abbrüche in diesen Prüfläufen.

Der Projektinitiator gibt die selektive Assimilation und den Erhalt früherer Fähigkeiten vor. ChatGPT hat Kosten, Graph, Lernregel, Reihenfolgen und Kontrollen festgelegt. Die Lernenden erwerben Gewichte, wählen unterstützte Zeilen und schätzen aus bezahlten Folgen ihren künftigen Nutzen. Die kleinen Stichproben je Weg und die binäre Erfahrungseinteilung begrenzen die Übertragbarkeit. Als Nächstes lohnt ein Vergleich mit dem beobachteten Gewinn vollständiger Aufträge und einer festen umgekehrten Reihenfolge bei exakt gleicher Zahlung. Keine Aktivierung in der Population oder am Weltbildkern.
