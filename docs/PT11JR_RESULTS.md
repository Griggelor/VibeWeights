# PT11JR · Den nächsten Spezialisten selbst bestellen

[Plan](PT11JR_PLAN.md) · [Kaufregel](../src/vibeweights/purchase11jr.py) · [Ablauf](../scripts/purchase11jr.py) · [Tests](../tests/test_purchase11jr.py) · [Gegenrechnung](evidence/pt11/transfer11ji/verify_jr.py) · [Summen](evidence/pt11/transfer11ji/report_jr.py)

## JR.1–5 · Welche Entscheidung der Empfänger trifft

Nach [JM](PT11JM_RESULTS.md) ist die Reihenfolge der 45 verschiedenen Paare selbst eine Lernaufgabe. Das Verfahren ordnet sie nach beidseitigen Fehlern auf den ersten 200 eigenen Anwendungen. Gleiche Häufigkeiten löst die lexikografische Reihenfolge auf. Alle Paare zeigen von der kleineren zur größeren Klasse. Die feste Folge startet mit zyklischen Nachbarn und geht zu größeren Abständen über. Die Zufallsfolge bleibt pro Schule fest. Die zehn JG-Aufgaben verwenden wie bisher pro Klasse die häufigste Gegenklasse, auch wenn dadurch eine Beziehung zweimal bezahlt wird.

Wie in JM je Klasse zwei unabhängige Geber mit je 24 Lehrbildern, sechs ungenutzte Reservebilder und für den Empfänger drei Startbilder, 20 Anwendungen und sechs spätere Unterrichtsbilder. Acht Schulen je Bestand. [UCI](evidence/pt11/transfer11ji/jr.json) mit bekannten 697 Bildern und Schulen 27816–27823 dient zur Entwicklung. [Fashion-MNIST](evidence/pt11/transfer11ji/jr_fashion.json) mit 27824–27831 und [KMNIST](evidence/pt11/transfer11ji/jr_kmnist.json) mit 27832–27839 erhalten neue Prüfbilder auf den Positionen 700 bis vor 800 je Klasse nach Bereinigung. Je 1.000 Bilder werden mit acht verschiedenen Unterrichten wiederholt. Die 8.000 Entscheidungen sind abhängig. Weder die Bilder noch der Lösungsschlüssel fließen in die Bestellung ein.

**Die zehn häufigsten verschiedenen Paare und die adaptive Kaufregel erreichen beide Ziele auf KMNIST, auf Fashion-MNIST verfehlen beide die jeweiligen Vorgaben.** Für eine verlässliche Auswahl der richtigen Kaufmenge pro Schule fehlt ein Nachweis. Keine Aktivierung.

## JR.6 · Kostenkurve der Paaraufgaben

Treffer vor und nach der Revision des lokalen Kopfs von 230 auf 290 eigene Bilder, jeweils von 8.000. Die Bytekosten der einmaligen Bestellung umfassen beide Richtungen des Verkehrs mit zwei Gebern für alle acht Schulen. Je Zeile und Geber 48 Bildverwendungen. Die unveränderten zehn JG-Zeilen kosten ebenfalls 128.320 Bytes.

| Paare | Bytes | Fashion nach Fehlern | Fashion zyklisch | Fashion zufällig | KMNIST nach Fehlern | KMNIST zyklisch | KMNIST zufällig |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | 13.984 | 5.790 / 5.891 | 5.739 / 5.848 | 5.735 / 5.848 | 4.096 / 4.165 | 4.088 / 4.146 | 4.082 / 4.133 |
| 3 | 39.392 | 5.847 / 5.943 | 5.736 / 5.847 | 5.741 / 5.850 | 4.112 / 4.189 | 4.113 / 4.176 | 4.098 / 4.157 |
| 5 | 64.800 | 5.876 / 5.953 | 5.739 / 5.852 | 5.749 / 5.853 | 4.140 / 4.217 | 4.130 / 4.192 | 4.110 / 4.168 |
| 10 | 128.320 | 5.924 / 5.975 | 5.747 / 5.859 | 5.778 / 5.880 | 4.190 / 4.252 | 4.126 / 4.193 | 4.141 / 4.201 |
| 20 | 255.360 | 5.950 / 5.997 | 5.927 / 6.005 | 5.839 / 5.931 | 4.244 / 4.268 | 4.189 / 4.259 | 4.211 / 4.238 |
| 45 | 572.960 | 5.961 / 6.000 | 5.961 / 6.000 | 5.961 / 6.000 | 4.330 / 4.355 | 4.330 / 4.355 | 4.330 / 4.355 |

Auf Fashion gewinnen die zehn häufigsten Paare nach Revision 116 Antworten gegen die zyklische und 95 gegen die zufällige Reihenfolge. Die JG-Regel erreicht jedoch 5.978 Treffer. Der Kandidat verliert drei Treffer und fünf von acht Schulen. Er korrigiert 372 Fehler und zerstört 253 richtige Antworten. JG korrigiert 313 und zerstört 191. Die 59 zusätzlichen Korrekturen reichen für die 62 zusätzlichen Verluste nicht aus.

Auf KMNIST erzielt der Kandidat nach Revision 59 Treffer mehr als die zyklische und 51 mehr als die zufällige Variante. Er gewinnt 28 gegen JG, fünf Schulen bei einer Niederlage und zwei Gleichständen. Die vollständige Bank holt hier 103 weitere Treffer. Für 2.781 lokale Fehler liegt die richtige Klasse außerhalb der beiden Spitzenplätze. Auf Fashion sind es 981. Keine der hier geprüften Regeln kann diese Fehler beheben.

## JR.7–11 · Was eine Zwischenentscheidung kostet

Beide Empfänger kaufen das erste Fehlerpaar und antworten vor Rückmeldung auf 60 eigene Fälle. Danach wird der gerade bezahlte Stand rückblickend an denselben Fällen bewertet. Bleibt die Trefferzahl gleich oder steigt, bestellt die Hauptregel bis zur nächsten Stufe. Die strenge Regel setzt einen Anstieg voraus. Ein Abbruch behält alle bezahlten Zeilen. Alle Aufträge, Antworten und Prüfsummen zählen mit. Bei den externen Daten sind das je Schule 1.588 Bytes pro Paar und 160 Bytes pro Übertragungsrunde. Die Stufen und Stoppkriterien sind vorgegeben, Zuordnung und tatsächliche Zahl der Paare hängen von den eigenen Erfahrungen ab.

| Bestand und Wahl | Paare über acht Schulen | Bytes | Vorher | Nachher |
|---|---:|---:|---:|---:|
| Fashion lokal | 0 | 0 | 5.745 | 5.856 |
| Fashion streng | 14 | 23.992 | 5.810 | 5.907 |
| Fashion ab Verlust stoppen | 208 | 336.224 | 5.927 | 5.982 |
| KMNIST lokal | 0 | 0 | 4.087 | 4.142 |
| KMNIST streng | 14 | 23.992 | 4.100 | 4.175 |
| KMNIST ab Verlust stoppen | 268 | 432.304 | 4.274 | 4.310 |

Auf Fashion kauft die Hauptregel 10, 5, 10, 45, 45, 45, 45 und 3 Paare. Sie verliert 23 Treffer gegen die günstigeren 20 zyklischen Paare und 15 gegen die 20 häufigsten. Auf KMNIST kauft sie 3, 45, 20, 45, 45, 20, 45 und 45 Paare und gewinnt 42 Treffer gegen die beste günstigere feste Stufe. Die strenge Regel kommt in beiden Beständen nie über drei Paare hinaus. Bei je fünf Schulen gibt es für die erste bezahlte Zeile keinen messbaren Nettogewinn in den 60 Beispielen.

**Zusatzdiagnose nach der UCI-Auswertung.** Bei unveränderter Summe der Bestellgrößen einschließlich aller Paketköpfe die erreichten Stufen zwischen den acht Schulen vertauschen. Jede Schule nutzt weiter ihre eigene gelernte Rangliste. Bei den 840 verschiedenen Zuordnungen auf Fashion ergeben sich im Mittel 5.980,75 Treffer. 413 erreichen mindestens die 5.982 der tatsächlichen Wahl. Auf KMNIST ergeben die 168 Zuordnungen im Mittel 4.312,5 und 102 erreichen mindestens die beobachteten 4.310. Auf UCI erreicht die adaptive Wahl 5.080 bei einem Mittel von 5.086,625. Die Kaufmenge erklärt damit einen großen Teil der beobachteten Verbesserung. Dieser Vergleich ist deskriptiv. Er ersetzt keine unabhängige Bestätigung.

## JR.12 · Gegenprüfung und Nachbau

Der Nachrechner verwendet die unabhängige JG-Referenz und erzeugt alle Zeilen aus beiden Unterrichtsmengen vorab. Er rekonstruiert daraus, welche Teilmengen die tatsächlich handelnden Verfahren jeweils kaufen durften. Im ersten UCI-Vergleich meldete er 649 statt 692 Bytes für die erste Paarbestellung. Er hatte die Anfrage nur für einen der beiden Geber mitgerechnet. Nach Korrektur stimmt die Rechnung für alle Stufen. Die handelnde Implementierung blieb unverändert. Stichproben mit einem nach dem Stopp gesperrten Geber, falscher Preisangabe, veränderter Antwort, neu eingesetzter Zeile und unvollständiger Rückmeldung prüfen die Grenzen. Der isolierte Einsatz vergleicht jeden unterschiedlichen Kopf einer Schule einmal mit der direkten Rechnung.

```bash
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
p=docs/evidence/pt11/transfer11ji
python -B -W error -m unittest test_purchase11jr test_experts11jg
python -B -O -W error -m unittest test_purchase11jr test_experts11jg
python -B -W error scripts/purchase11jr.py > /tmp/jr.json
cmp /tmp/jr.json "$p/jr.json"
python -B -I -W error "$p/verify_jr.py"
python -B -I -S -W error "$p/report_jr.py"
for source in fashion kmnist
do
  python -B -W error scripts/purchase11jr.py "$source" > "/tmp/jr_$source.json"
  cmp "/tmp/jr_$source.json" "$p/jr_$source.json"
  python -B -I -W error "$p/verify_jr.py" "/tmp/jr_$source.json" "$source"
done
```

Die Schleife setzt beide gebundenen Originalverzeichnisse voraus. Linux, Python 3.12.16, NumPy 2.3.5. Acht neue und elf benachbarte Tests ohne Auslassungen in 1,290 s bzw. optimiert in 0,954 s. UCI in 5,961 s und mit Optimierung und Hashstart 97 in 4,223 s bytegleich, 211.237 Bytes. Nachrechnung 2,279 s. Zusätzlich eine synthetische Schule mit 196 Eingängen und 1.000 Prüfbildern unabhängig rekonstruiert.

[Externe Läufe](https://github.com/Griggelor/VibeWeights/actions/runs/52992061550) mit unabhängiger Gegenrechnung bestanden. Als nächstes wäre zu prüfen, ob eine wechselnde Zahl eigener Beobachtungen vor dem Kauf die bisher vielen Nullsalden besser trennt. Eine Regel sollte auch gegen dieselben anders verteilten Kosten gewinnen, bevor sie als bessere individuelle Entscheidung gilt.

