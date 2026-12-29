# PT11GS · Erst nachfragen oder gleich übernehmen?

[Vorabplan](PT11GS_PLAN.md) · [Lernverfahren](../src/vibeweights/inquiry11gs.py) · [Versuch](../scripts/inquiry11gs.py) · [Tests](../tests/test_inquiry11gs.py) · [Gegenproben](../tests/test_guard11gs.py) · [Messdaten](evidence/pt11/selection11gp/inquiry11gs.json) · [Nachrechnung](evidence/pt11/selection11gp/verify_gs.py)

**Die Kontrolloption ist nicht belegt.** Die gelernte Auswahl gewinnt 359 richtige Anwendungen gegenüber dem lokalen Eingang. Ohne Kontrolloption gewinnt sie 385 und verbraucht 122 Einheiten weniger. Bei unabhängigen Gebern kostet die vollständige Wahl gegenüber dem Eingang 55 Treffer. Damit verfehlt sie zwei Bedingungen des Hauptziels. Auch gegen gleich teuren Eigenunterricht überwiegen die verlorenen Starts. Keine Aktivierung.

| Wahl | Passend | Gemeinsam gestört | Unabhängig | Keine Geber | Gesamt | Starts gewonnen / verloren |
|---|---:|---:|---:|---:|---:|---:|
| Gelernte Auswahl | 2.903 | 2.803 | 2.612 | 2.709 | 11.027 | – |
| Lokaler Eingang | 2.667 | 2.667 | 2.667 | 2.667 | 10.668 | 58 / 50 |
| Gezielte eigene Fragen zum gleichen Preis | 2.712 | 2.700 | 2.750 | 2.721 | 10.883 | 47 / 51 |
| Stets zwei gezielte eigene Fragen | 2.754 | 2.744 | 2.719 | 2.711 | 10.928 | 46 / 50 |
| Gelernte Auswahl ohne Kontrolle | 2.942 | 2.801 | 2.601 | 2.709 | 11.053 | 20 / 19 |
| Einfaches Mittel je Herkunft | 3.087 | 2.888 | 2.641 | 2.667 | 11.283 | 46 / 65 |
| Vollständiges GH | 2.868 | 2.737 | 2.638 | 2.667 | 10.910 | 56 / 54 |
| Aufnahme nur in der Lücke | 2.794 | 2.739 | 2.733 | 2.667 | 10.933 | 50 / 53 |

Jede Zelle zählt tatsächlich richtige Anwendungen nach dem Neustart. Die letzte Spalte vergleicht die gelernte Auswahl mit der angegebenen Zeile. Jeder der 128 Starts zählt einmal über seine vier gepaarten Welten. Die letzten drei Kontrollen dürfen alle angebotenen Werte auf einmal nutzen. Die ersten beiden gezielten Kontrollen wählen die Tätigkeit nach Bedarf geteilt durch eins plus Betrag der lokalen GG2-Schätzung in Treffern.

## Was die Kontrolle bewirkte

- In 512 Werkstätten gab es 155 Kontrollen. 41 führten zur Übernahme. In diesen ausgewählten Fällen wurden fünf Treffer mehr erzielt als mit der jeweils besten Wahl ohne Kontrolloption. Die 114 Ablehnungen kosteten gegenüber derselben Gegenwahl 31 Treffer. Diese Aufteilung beschreibt bereits getroffene Entscheidungen. Sie ist kein zufälliger Vergleich von Annahme und Ablehnung.
- Dazu kamen 152 direkte Übernahmen, 167 Paare eigener Fragen, 38 einzelne eigene Fragen und kein Verzicht. 527 selbst bezahlte Fragen, 152 Aktivierungen und 155 Optionen verbrauchten zusammen 834 der 1.024 Einheiten. Die Variante ohne Kontrolle nutzte 712. Mit dem Restbudget wurde keine weitere Entscheidung gekauft.
- Das mittlere Angebot der drei getrennt über FT unterrichteten Geber ist vor der Auswahl sichtbar. Eine Einheit bezahlt die Aktivierung eines einzelnen Tätigkeitswerts. Dies misst keine Ersparnis beim Transport unbekannter Gewichte. Eine eigene Frage kostet ebenfalls eine Einheit und benötigt zwei FT-Lehrkontakte. Das Ergebnis der Kontrollfrage geht immer in das eigene Lernen ein.

## Was nach der Aufnahme blieb

| Zeitpunkt | Geänderte Fragen | Neu richtig | Zuvor richtig verloren | Gesamt |
|---|---:|---:|---:|---:|
| Nach der Wahl | 748 | 1.937 | 1.578 | 11.027 |
| Nach vier weiteren eigenen Fragen | 1.425 | 3.705 | 3.106 | 11.267 |
| Danach mit Entzug | 1.181 | 3.163 | 2.469 | 11.362 |

Referenz ist jeweils der lokale Eingang vor der Wahl. Eine geänderte binäre Frage bedient eine andere Menge von Anwendungen. Die beiden Trefferzahlen zählen diese disjunkten Mengen. Ein belegter Platz verdeckt den lokalen Wert auch während der vier zusätzlichen Fragen. Nach dem Entzug blieb in allen Werkstätten exakt der getrennt aus dem eigenen Unterricht berechnete Vektor. Der Entzug erhöht die Trefferzahl hier um 95. In der passenden Welt kostet er 65. Der Versuch belegt keinen dauerhaften Nutzen der Beiträge.

## Lernen und Prüfung

Die erste Gruppe von 192 Starts lieferte 2.472 Fälle, in denen sich Angebot und eigene Wahl nach einer bezahlten Frage widersprachen. Daraus lernte eine lineare Regression die Änderung des sichtbaren Ertrags bei Aufnahme. In 192 weiteren Starts wurden mit dieser eingefrorenen Entscheidung die vier Handlungserträge gelernt. Für eine und zwei eigene Fragen gab es je 6.144 Ziele, für direkte Aufnahme 2.042 und für die Kontrolle 4.608. Alle Regressionen verwenden eine quadratische Strafe von 16. Die Gebote gewichten den Nutzen mit dem jeweiligen Bedarf.

Für jeden Lehrstart und jede Welt wurden sechs Eingangsfragen, acht gegensätzliche Lehrfragen und acht gleichverteilt zufällige Zielfragen bezahlt. Zwei Kontakte je Frage ergeben 67.584 Lehrkontakte der Empfänger. Die Zielgröße ist das Doppelte des um eins zentrierten sichtbaren Ertrags, multipliziert mit der Differenz der Übereinstimmungen von neuer und alter Wahl mit der bezahlten Richtung. Im Mittel über die zufällige Richtung ergibt dies den Unterschied der sichtbaren Erträge. Ein unbezahltes Gegenurteil wird nicht benötigt. Der tatsächliche verborgene Nutzen kann davon abweichen.

Jede verfügbare Quelle erhielt 24 eigene Fragen. Identische Geberfragen werden bei gleichem Start und gleicher Bedarfsrichtung geteilt. Auch im Test werden identische Käufe mehrerer Kontrollen innerhalb derselben Werkstatt einmal ausgeführt und je Arm vollständig verrechnet. Die vier auswählenden Arme benötigten zusammen 1.316 unterschiedliche Fragen nach dem lokalen Eingang, also 2.632 Kontakte vor den späteren Zusatzfragen. Für 40.960 Prüfentscheidungen der zehn Arme waren nach Festlegung aller Entscheidungen 12.220 FT-Kontakte nötig. Die ausgewählte Variante lief zusätzlich allein im isolierten Prozess. Alle Wiederholungen und die geschützten FH-Antworten stimmten überein.

Die Gegenprüfung zeigte, dass ein übergebener Zwischenspeicher bezahlte Antworten aus einer anderen Werkstatt oder zur falschen Frage einschleusen konnte. Jetzt bleiben Antworten im ausstellenden Host. Die Wiederverwendung ist an einen dort hinterlegten Beleg für genau diese Frage gebunden. Die Messdaten blieben nach der Korrektur bytegleich.

## Messdaten lesen

In `rows` stehen Start, Welt, Bedarfsvektor, Wahl und die Ergebnisse in der Reihenfolge von `arms`. Die Wahl enthält Handlung, Tätigkeitsindex ab null, Preis, tatsächlich belegten Index oder `null`, sichtbare Unterrichtswerte, Handlung und Preis ohne Kontrolloption sowie die Zahl verschiedener nach dem Eingang bezahlter Lehrfragen der vier auswählenden Arme. Bei den Ergebnissen gilt die Reihenfolge von `fields`. Das niederwertigste Bit von `choices` gehört zur ersten Aufgabe. Eine Eins bedeutet `freigegeben`. Die Verdichtung unter `summary` nennt Treffer, Differenz der Auswahl zur Vergleichszeile, Startsiege, Niederlagen, kleinste und größte Differenz.

## Wiederholung

Vorabstand `5ecb9a9b4d58495553a3a3a81be9a964c88a56eb`. Python 3.12.16 mit NumPy 2.3.5. Die zweite vollständige Ausführung dauerte in der gemeinsamen Umgebung rund 69 Sekunden. Die Nachrechnung benötigt nur die Standardbibliothek und rekonstruiert beide Lernstufen aus den Startnummern.

```sh
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
d=docs/evidence/pt11/selection11gp
python -B -W error -m unittest test_inquiry11gs test_guard11gs
python -B -W error scripts/inquiry11gs.py | cmp "$d/inquiry11gs.json" -
python -I -S -B -W error "$d/verify_gs.py"
python -I -S -B -O -W error "$d/verify_gs.py"
```
