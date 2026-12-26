# PT11BP · Schutz früherer Antworten beim Import

[Vorabplan und getrennte Folge](RESERVE11BP_PLAN.md) · [Auswahl](../src/vibeweights/reserve11bp.py) · [Versuch](../scripts/reserve11bp.py) · [Auswahldaten](evidence/pt11/upgrade11bp/reserve.json) · [INT8-Daten](evidence/pt11/upgrade11bp/reserve_int8.json)

**Keine der kleinen Auswahlen genügt.** Die gezielte Auswahl nach schwacher bisheriger Zuständigkeit verliert mehr frühere Treffer als die mittlere Zufallsauswahl. Bei voller Reserve bleibt das Problem vor allem bei Versatz 700 bestehen. Es betrifft dort überwiegend Stimmen mit eigenem Kopf. Der folgende Vergleich behandelt den Import des dritten Kopfes bei BO, keinen Versionswechsel.

## Vergleich auf den BO-Aufteilungen

Je Reihe 20 Linien mit jeweils denselben Prüfaufnahmen für alle Verfahren. Bezugsgröße ist der jeweilige Empfänger. Unter „mit / ohne“ stehen die Bruttoverluste auf den beiden früheren Stimmen, aufgeteilt nach Zulassung eines eigenen Kopfes beim Lernen. Die dritte Stimme zeigt gewonnene abzüglich verlorener Treffer. Die unveränderten Empfänger erreichen 2.906 bzw. 3.172 Treffer auf der dritten Stimme. Alle Importvarianten verlieren je Reihe einen alten Treffer. Die Grenze auf den früheren Stimmen liegt bei 13 bzw. 7 Verlusten. Alle Importvarianten behalten mindestens 80 % des direkten Nettogewinns.

| Reserve | Byte | 600 mit / ohne | 600 gesamt | 600 dritte | 700 mit / ohne | 700 gesamt | 700 dritte |
|---|---:|---:|---:|---:|---:|---:|---:|
| Direkt | 0 | 16 / 36 | 52 | +401 | 28 / 1 | 29 | +267 |
| Voll | 1.728.000 | 6 / 6 | 12 | +359 | 10 / 1 | 11 | +247 |
| Gezielt | 345.600 | 12 / 36 | 48 | +385 | 25 / 1 | 26 | +260 |
| Zufall 0 | 345.600 | 10 / 8 | 18 | +376 | 20 / 1 | 21 | +263 |
| Zufall 1 | 345.600 | 10 / 14 | 24 | +381 | 24 / 1 | 25 | +262 |
| Zufall 2 | 345.600 | 11 / 29 | 40 | +395 | 28 / 1 | 29 | +263 |
| Zufall 3 | 345.600 | 6 / 11 | 17 | +364 | 17 / 1 | 18 | +259 |
| Zufall 4 | 345.600 | 8 / 14 | 22 | +379 | 20 / 1 | 21 | +264 |

Bei 600 entfielen zuvor 5.331 richtige Antworten auf 5.800 Fälle mit und 1.474 auf 2.200 ohne eigenen Kopf. Bei 700 waren es 5.477 von 6.000 und 1.319 von 2.000. Die fünf Zufallsziehungen verlieren im Mittel 24,2 bzw. 22,8 Treffer. Sie variieren nur die Auswahl der 90 Aufnahmen. Die gezielte Regel bewirkt nur zwei bzw. drei Absenkungen des neuen Zuständigkeitswerts gegenüber fünf bzw. sieben bei voller Reserve. Sie kennt die Zuständigkeit des neuen Kopfes bei Auswahl nicht. Bei 600 bleiben sämtliche 36 direkten Verluste ohne eigenen Kopf bestehen. Sechs dieser 36 Antworten kamen zuvor von einem anderen Spezialisten, die übrigen von der Basis.

## Warum bleiben bei 700 elf Verluste?

Die volle Reserve erhält alle 450 bisherigen Entscheidungen jeder Linie. Auf den anderen Aufnahmen gewinnt jedoch der importierte Kopf bei allen elf Verlusten mit positivem Vorsprung. Ein Gleichstand bei der Kennung scheidet aus. Die folgenden Werte sind Diagnosen nach Festlegung der Modelle.

| Linienseed | Konflikte in der Reserve vor Schutz | Absenkung | Frühere Verluste | Restvorsprung des neuen Kopfes |
|---|---:|---:|---:|---:|
| 27880 | 2 | 0,0725 | 1 | 0,1242 |
| 27881 | 6 | 0,2267 | 5 | 0,0134–0,1872 |
| 27882 | 3 | 0,2754 | 3 | 0,0564–0,1998 |
| 27888 | 0 | 0 | 1 | 0,0537 |
| 27892 | 1 | 0,1116 | 1 | 0,1888 |

In den ersten vier Linien verdrängt der neue Kopf einen Spezialisten bei Stimmen mit eigenem Kopf. Nur in der letzten verdrängt er die Basis bei einer Stimme ohne eigenen Kopf. Zehn Verluste entstehen trotz Absenkung, einer ohne beobachteten Konflikt. Allein der Schutz von Stimmen ohne eigenen Kopf könnte die vier überschüssigen Verluste folglich nicht beseitigen. Bei 600 betreffen dagegen sechs der zwölf Restverluste Basisentscheidungen auf Stimmen ohne eigenen Kopf. Zwei der zwölf entstehen ohne Absenkung. Keine neue Schwelle aus den Restvorsprüngen abgeleitet.

## Explorative Folge mit höherer Abdeckung

Alle 450 Zeilen als INT8 mit je einer FP32-Skala belegen **217.800 Byte**. Nach Rekonstruktion verbleiben dieselben 12 bzw. 11 früheren Bruttoverluste wie bei voller Reserve, auch dieselbe Aufteilung mit und ohne Kopf. Netto auf der dritten Stimme +358 bzw. +247, je ein alter Verlust. Nur Reihe 600 besteht die relativen BO-Kriterien. Die rekonstruierte Reserve ist geschützt, auf den ursprünglichen FP64-Aufnahmen ändern sich aber zwei bzw. sechs Antworten in jeweils ebenso vielen Linien. Dies sind Abweichungen gegenüber dem Empfänger, keine geprüften Fehler gegenüber Ziffernlabels. Der Schutz der Originalaufnahmen ist somit widerlegt.

Beide Sparverfahren reduzieren nur den aufzubewahrenden Merkmalsbestand. Die Auswahl sieht die volle Lernreserve und benötigt bei gezielter Auswahl zusätzlich die Auswertung des Empfängers. INT8 benötigt zur Kalibrierung wieder eine vollständige FP64-Matrix. Weder Spitzenbedarf noch Zeitersparnis sind nachgewiesen. Übertragen werden bei erfolgtem Import weiterhin 5.232 Byte je Kopf. Die Lernenden nutzten 538 bzw. 585 simulierte Auskünfte, der Schutz keine weiteren. Die sechs Stimmen und künstlichen Zuordnungen sind bekannte Entwicklungsdaten. Vor einer Bestätigung auf neuen Personen bleibt zu prüfen, ob sich Konflikte außerhalb der Reserve ohne Verlust des Zusatznutzens abfangen lassen.

## Nachbau und Kontrollen

Mit [AY-Daten und BM-Pocket](COURSE11BO.md) aus dem Projektverzeichnis, neue Ausgabepfade wählen.

```sh
export PYTHONPATH=src:scripts OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
unset OPENBLAS_CORETYPE NPY_DISABLE_CPU_FEATURES
python scripts/reserve11bp.py --out tmp/bp/reserve.json
python scripts/reserve11bp.py --int8 --out tmp/bp/reserve_int8.json
for t in reserve11bp protect11bo siblings11bo; do
    python -m unittest discover -s tests -p "test_${t}.py"
done
```

Python 3.12.16, NumPy 2.3.5. Die erste Gegenprobe mit erzwungenem Haswell und deaktiviertem AVX512F wich bei 27780 im direkten Modellhash ab. Ohne beide Vorgaben stimmten alle 40 direkten Prüfsummen und sämtliche BO-Zähler je Linie für Empfänger, direkten Import und volle Reserve. Auswahllauf 22,638 s, bytegleiche Wiederholung mit PYTHONHASHSEED=123 in 21,895 s. Nach Erweiterung um INT8 erneut bytegleiche Auswahldatei und für alle 40 Linien identische Kontrollarme in der Folge. Beide abschließenden Läufe parallel in zusammen rund 25 s. Je Linie pro unterschiedlichem Modellstand ein isolierter Neustart, insgesamt 92 im Auswahllauf und 93 im Folgelauf. Rücknahme aller kalibrierten Importe bytegleich. Sechs neue Tests und jeweils drei BO-Tests bestanden in 0,168 / 0,730 / 0,027 s, keine Fehler, Auslassungen oder Warnungen.
