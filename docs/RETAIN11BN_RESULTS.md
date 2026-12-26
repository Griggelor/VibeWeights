# PT11BN · Was kostet der Schutz vertrauter Stimmen?

**Die gewichtete Projektion bewahrte fast alle zuvor richtigen Antworten, kostete aber zwei Drittel des sauberen Lerngewinns.** Von 92 zusätzlichen richtigen Antworten auf neue Stimmen blieben 29, bei pauschaler Halbierung 48. Für die [vorab vereinbarten 90 Prozent](RETAIN11BN_PLAN.md) waren mindestens 83 erforderlich. Beide Varianten verfehlen das Ziel. Der ursprüngliche [Fragenversuch](INQUIRY11BN_RESULTS.md) bleibt unverändert.

Der neue Lauf mischt die Zuordnungen und Tauschpositionen mit Startwert Stimme plus 100. Dadurch ändern sich auch die Vergleichswerte. Je Fall gibt es nur eine gezielte Auswahl der Auskünfte. Die Halbierung zieht die neuen Gewichte zur Hälfte zum Ausgangspunkt zurück. Die Projektion begrenzt stattdessen Änderungen besonders entlang der Merkmale, die auf unsicheren alten Reservetönen stark vertreten sind. Die 250 Reservetöne sind unbeschriftet. Der Sprachspender, die Prüftöne und der BM-Wächter bleiben gleich.

## Ergebnisse gegenüber dem unveränderten Modell

Je Spalte stehen Gewinne und Bruttoverluste, in Klammern die Nettobilanz. „Klassen“ zählt die betroffenen Einzelklassen mit Nettoverlust bei neuen Stimmen. Die KL-Divergenz misst, wie stark sich die Wahrscheinlichkeiten auf Reservetönen im Mittel verschoben haben, einschließlich unveränderter Fälle. Kleinere Werte bedeuten geringere Verschiebungen.

| Tausch | Schritt | Neue Stimmen | Vertraute Stimmen | Klassen | KL × 1000 |
|---|---|---:|---:|---:|---:|
| sauber | BM-Wächter | 92 / 1 (+91) | 7 / 8 (−1) | – | 6,363 |
| sauber | Gezielte Fragen | 93 / 1 (+92) | 6 / 8 (−2) | – | 6,360 |
| sauber | Halbierung | 49 / 1 (+48) | 5 / 4 (+1) | – | 1,360 |
| sauber | Projektion | 29 / 0 (+29) | 2 / 0 (+2) | – | 0,103 |
| 20 % | BM-Wächter | 2731 / 84 (+2647) | 216 / 308 (−92) | 17 | 4,861 |
| 20 % | Gezielte Fragen | 3922 / 59 (+3863) | 278 / 376 (−98) | 3 | 5,982 |
| 20 % | Halbierung | 2077 / 49 (+2028) | 207 / 159 (+48) | 1 | 1,282 |
| 20 % | Projektion | 1201 / 1 (+1200) | 85 / 0 (+85) | 0 | 0,093 |
| 40 % | BM-Wächter | 1959 / 87 (+1872) | 161 / 239 (−78) | 23 | 3,673 |
| 40 % | Gezielte Fragen | 3263 / 92 (+3171) | 248 / 312 (−64) | 20 | 5,439 |
| 40 % | Halbierung | 1664 / 58 (+1606) | 183 / 125 (+58) | 16 | 1,148 |
| 40 % | Projektion | 961 / 8 (+953) | 64 / 1 (+63) | 3 | 0,073 |

Der einzige alte Verlust der Projektion trat bei neuer Stimme 2, Tausch 6 gegen 8 und 40 % auf. Er betraf eine andere Ziffer. Eine Prüfung nur der beiden betroffenen Klassen hätte diesen Fehler übersehen. Sauber gewann die Projektion pro Stimme 6, 8, 11, 4, 0 und 0 Antworten. Die drei fragenden Varianten kosteten je 72, 3180 und 3024 Auskünfte für sauber, 20 und 40 %. Der BM-Wächter brauchte keine.

Die Verringerung der Verschiebung ist belegt. Ob die Gewichtung selbst einen Vorteil bei **gleichem** Lerngewinn liefert, ist offen. Die Projektion dämpfte stärker als die Halbierung. Der nächste Vergleich sollte die Stärke auf separatem Entwicklungsmaterial an einen gemeinsamen Lerngewinn anpassen. Es bleiben sechs Stimmen mit mehrfach verwendeten Prüftönen, 270 Versuche je Tauschstärke und künstliche Zuordnungen.

## Nachbau

Mit den [BM-Eingaben](COURSE11BM.md) unter `data/`, `tmp/bm/pocket/model.vwp` und `tmp/bm/voices.json` ab Projektwurzel ausführen. Für Wiederholungen mit `--out` einen neuen Dateinamen wählen.

```bash
export PYTHONPATH=src:scripts OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -m unittest discover -s tests -p test_retain11bn.py -v
python scripts/retain11bn.py
```

Die 2184 Zeilen in `tmp/bn/retain.json` verwenden die Spalten des Fragenversuchs mit der dort gewählten Schrittweite vor Zusatzschutz als `source_quarters`. Der Vektor `reserve_kl` folgt derselben Zeilenreihenfolge. Je Stimme lud ein isolierter Prozess den Ausgangszustand und sämtliche Kandidaten. Alle 2190 Vorhersagematrizen stimmten exakt mit den Werten vor dem Neustart überein. Fünf eigenständige Tests prüften unter anderem die analytisch lösbare reine Bias-Änderung, den Einfluss vollständig sicherer alter Voten und den Ausschluss einer scheinbaren Verbesserung durch Verrechnung alter Gewinne mit Verlusten.

Zwei vollständige Läufe mit Python 3.12.16 und NumPy 2.3.5 dauerten 25,12 bzw. 25,85 Sekunden. Der zweite mit `PYTHONHASHSEED=355` ergab eine bytegleiche Datei.
