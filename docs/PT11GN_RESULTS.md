# PT11GN · Kann sich die Deutung eigener Erfahrungen ändern?

[Vorabplan](PT11GN_PLAN.md) · [Korrektur](../src/vibeweights/adapt11gn.py) · [Versuch](../scripts/adapt11gn.py) · [Tests](../tests/test_adapt11gn.py) · [Rohdaten](evidence/pt11/social11gf/adapt11gn.json) · [Nachrechnung](evidence/pt11/social11gf/verify_gn.py)

**Das Ziel ist verfehlt.** Nach dem verdeckten Wechsel gewinnt die Anpassung mit kurzem Gedächtnis 40 Treffer gegenüber dem vollständigen Verlauf. Sie verliert zugleich 152 gegenüber dem unveränderten [GG2-Kopf](PT11GG2_RESULTS.md) und 206 gegenüber geglätteten lokalen Mitteln. Die Wirkung hängt stark von der Wechselrichtung ab. Keine Aktivierung.

| Verteilung | Hälfte | GD | Erweiterte Stimme | Geglättet | GG2 fest | Alle früheren Werkstätten | Letzte vier |
|---|---:|---:|---:|---:|---:|---:|---:|
| Alt, 35 Prozent sichtbar | 1 | 2.987 | 2.987 | 3.632 | 3.166 | 3.321 | 3.297 |
| Alt, 35 Prozent sichtbar | 2 | 2.905 | 2.905 | 3.567 | 3.197 | 3.412 | 3.338 |
| Geändert, 80 Prozent sichtbar | 1 | 5.594 | 6.007 | 5.936 | 6.085 | 5.850 | 5.837 |
| Geändert, 80 Prozent sichtbar | 2 | 5.674 | 6.010 | 5.803 | 5.963 | 5.651 | 5.698 |
| Wechsel | 1 | 4.269 | 4.432 | 4.788 | 4.559 | 4.567 | 4.543 |
| Wechsel | 2 | 4.266 | 4.453 | 4.630 | 4.576 | 4.384 | 4.424 |

Je Zeile 32 getrennte Reihen mit je acht Werkstätten und je acht Prüfentscheidungen. Die Zahlen sind tatsächlich richtige spätere Anwendungen, keine falschen Zusagen. Im Wechselversuch ändern sich Sichtbarkeit und Menge gemeinsam. Der Versuch trennt ihren Beitrag nicht. Als unabhängige Einheiten zählen die Reihen. Jede Messung derselben Werkstatt hat in allen Vergleichsarmen dieselben verborgenen Zielantworten.

## Nach dem Wechsel

- Gegen unverändertes GG2 gewinnen neun Reihen, 22 verlieren und eine bleibt gleich. Die Differenzen reichen von −32 bis +42. Durch 580 geänderte Fragen entstehen 1.006 neue richtige Anwendungen, während 1.158 zuvor richtige verloren gehen.
- Gegen das vollständige Gedächtnis gewinnen 17 Reihen und 14 verlieren. Die Differenz reicht von −18 bis +27. Gegen die Glättung gewinnt die Korrektur acht Reihen und verliert 24.
- Von wenig zu viel Sichtbarkeit fallen 2.798 statt 2.953 Treffer mit unverändertem GG2 an. In der Gegenrichtung sind es 1.626 statt 1.623. Die erste Richtung erklärt somit den ganzen Nettoverlust. Auch bei stationär hoher Sichtbarkeit kostet die Anpassung in beiden Hälften Treffer. Das spricht gegen eine Erklärung allein durch den verspäteten Austausch alter Beispiele.

| Gegenüber unverändertem GG2 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 35 auf 80 Prozent | −45 | −16 | −4 | −6 | +5 | −25 | −51 | −13 |
| 80 auf 35 Prozent | −10 | −17 | +4 | −26 | +36 | +8 | −1 | +9 |

Die Spalten zählen Werkstätten seit dem Wechsel. Eine Zelle summiert die Differenzen der jeweiligen 16 Reihen. Ab der fünften Werkstatt ist der kurze Verlauf vollständig ausgetauscht. Ein durchgängiger Vorteil ist danach in keiner Richtung zu sehen.

## Lernweg

Das Projektziel ist selbstständige Verbesserung. ChatGPT hat die Bedingungen und die Fensterlänge festgelegt. Für die Anpassung zählen nur sichtbare Folgen bezahlter Fragen. Im Gegensatz zu GG2 werden die Rückmeldungen zwischen Werkstätten fortlaufend verarbeitet. Jede neue Werkstatt besitzt eigene verdeckte Vorlieben und beginnt mit 24 lokalen Zufallsfragen. Je Tätigkeit werden sechs Differenzen gebildet, eine pro möglicher sichtbarer Trefferzahl von null bis fünf. Ein zusätzlicher linearer Kopf korrigiert die GG2-Prognose mit diesen sechs Merkmalen.

Vor der Rückmeldung werden die Gewichte aller Prüfköpfe für die Werkstatt festgeschrieben. Erst dann liefern acht zusätzliche Zufallsfragen zu anderen Gegenständen die Ziele für die nächste Werkstatt. Eine Ridge-Regression mit Strafgewicht 24 lernt die Abweichung des sichtbaren Ertragsunterschieds aus GG2 von der bisherigen Prognose. Für den kurzen Verlauf zählen nur die letzten vier vollständig abgeschlossenen Werkstätten, für die Kontrolle alle bisherigen der Reihe. Keine Information über Wechsel, Startnummer oder Sichtbarkeit am Eingang des Lernenden. Die abschließenden Prüfantworten sind getrennt und fließen niemals ein.

## Nachweise und Grenzen

1.536 Werkstätten einschließlich beider stationärer Kontrollen. Je 48 lokale und 16 nachgelieferte Lehrkontakte. Acht Prüfentscheidungen mit je zwei Stimmen pro Arm. Nach getrennter Wahl und isoliertem Neustart wird je Vorgang und tatsächlich gewählter Aktion einmal die FT-Anwendung ausgeführt. Damit entsprechen 73.728 Prüfentscheidungen mit 147.456 verrechneten Kontakten 39.456 tatsächlich ausgeführten Prüfstimmen. FH-Bestand, Weltbildkern und aktive Population sind unverändert.

Der Bericht enthält je Zeile Start, Verteilung, sechs Korrekturen des kurzen Verlaufs in Millionsteln und Messwerte gemäß `fields`. Die vier Bits folgen der GG2-Wortreihenfolge. Gewinne und Verluste beziehen sich auf das unveränderte GG2. Eine Prüfsumme bindet die Koeffizienten aller kumulativen Köpfe.

Ein manipuliertes spätes Urteil lässt die aktuelle Wahl unberührt, ändert die vier folgenden Korrekturen und verschwindet danach aus dem kurzen Verlauf. Die vollständige Anpassung behält den Unterschied. Ein zu kurzer Vektor oder ein boolesches Ziel konnte zunächst als gültiger Beitrag eingehen. Der Eingang prüft jetzt die vollständige Form, unveränderliche Werte, Zahlentypen und erreichbare Größen. Drei Tests bestanden in 2,094 s ohne Warnungen, Auslassungen oder Abbruch. Die unabhängige Rechnung aus Startnummern mit rationalen Zahlen bestätigt alle Korrekturen und Prüfentscheidungen auch mit Optimierung. Der erste Lauf benötigte 36,857 s. Eine Wiederholung nach der Eingangsprüfung mit abweichendem Hashstart benötigte 57,791 s und lieferte identische Bytes.

```sh
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F PYTHONHASHSEED=123
d=docs/evidence/pt11/social11gf
python -B -W error -m unittest test_adapt11gn
python -B -W error scripts/adapt11gn.py | cmp "$d/adapt11gn.json" -
python -I -B -W error "$d/verify_gn.py"
python -I -B -O -W error "$d/verify_gn.py"
```
