# PT11GK · Wofür den nächsten Unterricht verwenden?

[Vorabplan](PT11GK_PLAN.md) · [Kopf](../src/vibeweights/syllabus11gk.py) · [Versuch](../scripts/syllabus11gk.py) · [Tests](../tests/test_syllabus11gk.py) · [Gegenproben](../tests/test_guard11gk.py) · [Daten und Lernprodukt](evidence/pt11/social11gf/syllabus11gk.json) · [Nachrechnung](evidence/pt11/social11gf/verify_gk.py)

**Das Ziel gelingt bei ungleichem Bedarf und geänderten Mengen.** Bei ursprünglichen Mengen fehlen drei Treffer gegenüber der einfachen bedarfsgewichteten Unsicherheit. Die Berücksichtigung des Bedarfs bringt gegenüber derselben gelernten Wahl ohne Bedarf 128 bzw. 149 Treffer. Bei gleichem Bedarf ist die einfachste Unsicherheitsregel in beiden Fällen stärker. Keine Aktivierung.

| Menge und Bedarf | Lücke gezielt | Gleichmäßig | Unsicherheit | Unsicherheit mit Bedarf | Gelernt ohne Bedarf | Gelernt mit Bedarf |
|---|---:|---:|---:|---:|---:|---:|
| Alt, gleich | 2.605 | 2.602 | 2.664 | 2.664 | 2.560 | 2.560 |
| Alt, ungleich | 2.576 | 2.553 | 2.637 | 2.646 | 2.515 | 2.643 |
| Geändert, gleich | 4.210 | 4.144 | 4.212 | 4.212 | 4.208 | 4.208 |
| Geändert, ungleich | 4.171 | 4.122 | 4.222 | 4.233 | 4.147 | 4.296 |

Je Zeile 192 gepaarte Starts mit je acht abschließenden Prüfentscheidungen. Die Werte zählen tatsächliche richtige Anwendungen. Keine falschen Zusagen. Sichtbarkeit jeweils ½. Gegen bedarfsgewichtete Unsicherheit gewinnt die gelernte Wahl bei ungleichem Bedarf mit alten Mengen 54 Starts und verliert 49, mit geänderten Mengen 63 und 44. Die Einzeldifferenzen reichen von −11 bis +9 bzw. −20 bis +11. Die übrigen Starts sind Gleichstände.

## Wo entsteht der Unterschied?

- **Alte Mengen und ungleicher Bedarf.** 572 von 1.536 freien Lehrfragen gehen zur anfänglichen Lücke. In 21 von 192 Starts bleibt sie unberührt. Dort und in den übrigen Starts zusammen ergeben sich in der Lücke 689 Treffer gegenüber 643 bei bedarfsgewichteter Unsicherheit. Bei bekannten Tätigkeiten gehen relativ dazu 49 Treffer verloren. Gegenüber dem Stand nach sechs Einführungsvorgängen wechseln 463 Prüfentscheidungen. 819 Anwendungen werden gewonnen und 631 verloren.
- **Geänderte Mengen und ungleicher Bedarf.** 634 Lehrfragen betreffen die Lücke. Elf Starts lassen sie offen. In der Lücke 1.097 gegenüber 1.039 Treffern, bei bekannten Tätigkeiten fünf zusätzliche Treffer. Gegen die Einführung ändern sich 476 Prüfentscheidungen. 1.422 neue und 994 verlorene Anwendungen.
- **Bedarf als Eingabe.** In 191 bzw. 185 Starts liefert dieselbe gelernte Zuordnung mit dem Bedarfsprofil eine andere Lehrfolge. Bei gleichem Bedarf treffen beide Varianten immer dieselbe Wahl.

## Wie lernt der Empfänger?

Das Projektziel ist selbst gewählter Unterricht. ChatGPT hat den Handlungsraum und die Preisgleichheit, die Rückmeldungen und die Merkmalsgruppen festgelegt. Bei 192 separaten Lehrstarts erhält der feste [GG2-Kopf](PT11GG2_RESULTS.md) acht zufällig bezahlte Fragen je Tätigkeit. Zwei weitere unabhängige Zufallsfragen je Tätigkeit dienen der Schätzung des Ertragsunterschieds vor und nach jedem einzelnen Lernschritt. Nur der sichtbare Ertrag der tatsächlich bezahlten Zielentscheidung geht ein. Bleibt die Wahl gleich, ist ihr Unterschied null. Bei einem Wechsel zählt der um eins verminderte sichtbare Ertrag doppelt, mit positivem Vorzeichen für Übereinstimmung mit der neuen Wahl und negativem für Übereinstimmung mit der alten. Das ist bei gleichverteilten Zufallsfragen im Mittel die gesuchte sichtbare Differenz.

16 Tabellenzellen kombinieren die bisherige Zahl eigener Beobachtungen von null, eins, zwei bis drei oder mindestens vier mit dem Betrag der GG2-Differenz in Intervallen ab null, 0,25, 0,5 und 0,75. Pro Zelle glätten 32 rechnerische Beispiele zum Mittel der jeweiligen Beobachtungsgruppe. Für die Auswahl wird die gelernte Differenz mit dem bekannten Bedarf multipliziert. Die Unsicherheitskontrolle teilt stattdessen den Bedarf durch eins plus Betrag der GG2-Prognose. Bei Gleichstand hat die seltener gelernte Tätigkeit Vorrang, danach gilt die feste Wortreihenfolge.

Die Prüfung startet mit zweimaligem Unterricht zu drei zufällig angeordneten Tätigkeiten. Danach sind acht eigene Fragen frei wählbar. Jede Wahl sieht nur die bereits bezahlten Folgen. Die gezielte Kontrolle verwendet vier Fragen für die Lücke und vier abwechselnd für die anderen Tätigkeiten. Alle Arme erhalten bei gleicher Tätigkeit und Besuchsnummer dieselbe Frage und Rückmeldung. In der Prüfung sind es je zwei Zielentscheidungen pro Tätigkeit oder 1, 1, 2 und 4 in zufälliger Verteilung. Jeder Arm behält dasselbe GG2-Modell. [GO](PT11GO_PLAN.md) nutzt diese Zuteilung bei geänderten Mengen und ungleichem Bedarf.

## Prüfung und Nachbau

30.720 Kontakte zum Lernen der Zuordnung. Je Prüfstart und Bedingung 28 eigene Lehrkontakte pro Arm einschließlich Einführung. In der Auswertung wird der Unterricht für die Einführung einmal je Mengenverteilung ausgeführt. Die 16 Prüfkontakte je Arm und Start sind ein Gegenwert. Nach isoliertem Neustart wird jede tatsächlich gewählte Aktion je Vorgang einmal beim FT-Host geprüft. Eins plus sechs Köpfe einschließlich des anfänglichen Vergleichs ergeben 43.008 Prüfentscheidungen mit 86.016 verrechneten und 17.360 tatsächlich ausgeführten Prüfstimmen. Für jeden Vorgang zählen zwei Kontakte je unterschiedlicher Aktion. Die getrennte Anwendung ohne Wiederverwendung liefert dieselben Treffer. FH-Kontrollen und aktive Population unverändert.

Der Bericht enthält je Zeile Start, Bedingung, Index der Lücke, Bedarfsvektor, die acht zusätzlichen Tätigkeitsindizes je Arm, Anfangswerte und Endwerte gemäß `fields`. Die vier Bits und Indizes folgen der GG2-Reihenfolge. Die unabhängige Nachrechnung bestätigt alle 36.864 zusätzlichen Unterrichtswahlen, Entscheidungen, Anwendungen und Neustartprüfsummen mit und ohne Optimierung. Lauf 37,848 s, Wiederholung bei geändertem Hashstart 38,098 s und bytegleich.

Sechs Tests bestanden in 0,827 s ohne Warnungen, Auslassungen oder Abbruch.

```sh
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F PYTHONHASHSEED=122
d=docs/evidence/pt11/social11gf
python -B -W error -m unittest test_syllabus11gk test_guard11gk
python -B -W error scripts/syllabus11gk.py | cmp "$d/syllabus11gk.json" -
python -I -B -W error "$d/verify_gk.py"
python -I -B -O -W error "$d/verify_gk.py"
```
