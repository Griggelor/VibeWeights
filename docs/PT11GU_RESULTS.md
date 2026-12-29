# PT11GU · Schweigt die Rückmeldung oder stimmt die Aussage seltener?

[Vorabplan](PT11GU_PLAN.md) · [Lernverfahren](../src/vibeweights/visibility11gu.py) · [Versuch](../scripts/visibility11gu.py) · [Tests](../tests/test_visibility11gu.py) · [Messdaten](evidence/pt11/selection11gp/visibility11gu.json) · [Nachrechnung](evidence/pt11/selection11gp/verify_gu.py)

**Das Eingangsmerkmal hilft bei Sichtverlust. Das vollständige Ziel wird verfehlt.** Bei zwei exakt gleichen Folgen sichtbarer Treffer reichten die Informationen darüber, welche Beurteilungen ankamen, für insgesamt 733 zusätzliche richtige Anwendungen. Von 32 gepaarten Reihen gewannen 29 und zwei verloren. Davon entfielen 657 Treffer auf den Sichtverlust und 76 auf den echten Anstieg der Quellenfehler. Bei echten Fehlern blieb die Schätzung der Gültigkeit zu hoch. Ein festes Gedächtnis von vier Werkstätten schlug die gelernte Auswahl der Zeitspanne um 235 Treffer. Keine Aktivierung.

## Was beobachtbar ist

Je Reihe lernte ein eigener [GG2-Kopf](PT11GG2_RESULTS.md) über 24 bezahlte FT-Fragen vier Empfehlungen. Die Hostumgebung änderte danach die Wahrscheinlichkeit, dass eine solche Empfehlung in der neuen Werkstatt zutrifft. Die Gegenfrage blieb bei 60 Prozent Gültigkeit und 80 Prozent Sicht. Welche der beiden möglichen Aussagen häufiger gebraucht wird, wurde in jedem Fall unabhängig und gleichverteilt gezogen. Hier ist die Güte der **übertragenen Empfehlung** geprüft. Einen Defekt im ursprünglichen Geber kann der Empfänger daraus nicht ableiten.

In den ersten acht Werkstätten waren die Empfehlungen zu 80 Prozent gültig und die Beurteilungen zu 80 Prozent sichtbar. Danach hatten zwei Bedingungen dieselbe Wahrscheinlichkeit von 32 Prozent für einen sichtbaren Treffer. Bei der einen fiel die Sicht auf 40 Prozent, bei der anderen die Gültigkeit. Ein gekoppelter Zufallszug stellte sicher, dass auch jede einzelne sichtbare Trefferzahl identisch war. Innerhalb jeder Bedingung wurde jede Kombination aus Eingang und Gültigkeit gemäß dem Produkt ihrer Wahrscheinlichkeiten gezogen. Das lässt sich über alle 25 gleich wahrscheinlichen Ausgänge exakt prüfen.

**Ohne die Meldung über den Eingang sind die beiden Verläufe anhand der bezahlten Trefferzahlen ununterscheidbar.** Der Rohverlauf führte in beiden Bedingungen zu genau denselben Entscheidungen. Mit gemeldetem Eingang trennte der Empfänger die Anteile zumindest teilweise. Die folgende Tabelle zeigt die Mittel der Schätzungen nach jedem Unterricht in der zweiten Hälfte. Die Fehler beziehen sich auf die tatsächliche Gültigkeitswahrscheinlichkeit der Empfehlung.

| Bedingung | Sicht geschätzt | Gültigkeit geschätzt | Gültigkeit nur aus Treffern | Mittlerer quadratischer Fehler mit Eingang | Nur aus Treffern |
|---|---:|---:|---:|---:|---:|
| Unverändert | 78,3 % | 77,6 % | 63,6 % | 0,00543 | 0,03270 |
| Weniger Sicht | 53,4 % | 74,6 % | 42,9 % | 0,01539 | 0,15642 |
| Mehr Fehler | 78,0 % | 53,3 % | 42,9 % | 0,04620 | 0,01987 |
| Andere Nachfrage | 78,3 % | 77,6 % | 63,6 % | 0,00543 | 0,03270 |

Beim echten Gültigkeitsabfall liegt die aus dem Rohverlauf geschätzte Quote zufällig nahe an 40 Prozent. Dieser Vorteil genügt, um das vorab verlangte niedrigere Fehlermaß in **beiden** Wechselrichtungen zu verfehlen. Die allein verschobene Nachfrage änderte die Schätzungen nie. Alle Tätigkeiten wurden weiterhin gleich häufig unterrichtet.

## Anwendungen nach dem Wechsel

| Bedingung | Auswahl mit Eingang | Nur Treffer | Ganzer Verlauf | Letzte vier | Immer Empfehlung | Immer Gegenfrage |
|---|---:|---:|---:|---:|---:|---:|
| Unverändert | 5.275 | 5.190 | 5.305 | 5.157 | 5.317 | 3.881 |
| Weniger Sicht | 5.118 | 4.461 | 5.307 | 5.079 | 5.325 | 3.881 |
| Mehr Fehler | 3.237 | 3.161 | 2.813 | 3.511 | 2.530 | 3.881 |
| Andere Nachfrage | 5.281 | 5.201 | 5.314 | 5.175 | 5.322 | 3.888 |
| Beide Wechsel zusammen | 8.355 | 7.622 | 8.120 | 8.590 | 7.855 | 7.762 |

Vor dem Wechsel lautete die gemeinsame Zeile 5.213, 5.082, 5.213, 5.205, 5.348 und 3.988. Jede Bedingung umfasst pro Hälfte 32 Reihen zu je acht Werkstätten mit acht Prüfentscheidungen. Die Zahlen zählen richtige Anwendungen, keine bloßen Zusagen. Im gepaarten Vergleich gewann die Auswahl mit Eingang gegen das feste kurze Gedächtnis vier Reihen und verlor 18.

- Bei weniger Sicht änderten sich gegenüber dem Rohverlauf 102 Werkstattentscheidungen. Dabei entstanden 2.182 richtige Anwendungen neu und 1.525 zuvor richtige entfielen. Bei mehr Fehlern waren es 45 Werkstattentscheidungen mit 603 neuen und 527 verlorenen Treffern. Beide Richtungen betreffen verschiedene Anwendungen, auch wenn sie im selben Fall gültig sind.
- Bei den zwei je nur einmal benötigten Tätigkeiten erzielte die Auswahl über beide Wechsel zusammen 2.068 Treffer, der Rohverlauf 1.891 und das kurze Gedächtnis 2.162. Der Vorteil gegenüber der Rohzahl beschränkte sich also nicht auf die häufigen Tätigkeiten.
- Nach dem Entzug blieb stets die Gegenfrage. Sie wurde unabhängig aus den vier tatsächlich bezahlten eigenen Gegenfragen der Werkstatt aufgebaut. Die Gegenrichtung ist konstruktionsbedingt komplementär zur Empfehlung. Damit ist die Entfernung der fremden Werte belegt. Ein ohne diese Begegnung entstandener unabhängiger Lehrplan ist damit nicht untersucht.

## Zeitpunkt und Entscheidung

Die Tabelle zählt Werkstätten, in denen der Empfänger die Gegenfrage vorzog. Jede Spalte enthält 32 Entscheidungen je Bedingung.

| Werkstatt seit Wechsel | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Unverändert oder nur Nachfrage verschoben | 0 | 1 | 1 | 2 | 3 | 4 | 2 | 1 |
| Weniger Sicht | 1 | 1 | 4 | 3 | 3 | 4 | 8 | 8 |
| Mehr Fehler | 4 | 10 | 13 | 20 | 17 | 21 | 21 | 23 |

Die Auswahl nutzte bei Sichtverlust in 151 von 256 Werkstätten das kurze Gedächtnis, bei Gültigkeitsverlust in 143 und bei unveränderter Lage in 44. Innerhalb der zweiten Hälfte wechselte die Entscheidung zwischen Empfehlung und Gegenfrage 25, 51 und 15 Mal. In der letzten Werkstatt wählten trotz erhöhten Fehlerrisikos noch neun von 32 Reihen die Empfehlung. Bei echtem Gültigkeitsverlust gewann die sofortige durchgängige Gegenfrage weitere 644 Treffer gegenüber der Auswahl.

## Lernweg und Kosten

Wie in [GN](PT11GN_RESULTS.md) konkurrieren der gesamte Verlauf und ein Fenster von vier Werkstätten. Für jede Richtung führt der Empfänger zwei geglättete Anteile. Er teilt die Zahl angekommener Beurteilungen plus eins durch die Zahl bezahlter Fragen plus zwei und die Zahl positiver Meldungen plus eins durch die Zahl angekommener Beurteilungen plus zwei. Jede gültige, sichtbare Antwort hat hier mindestens eine Anwendung. Beim Rohverlauf zählt jede fehlende Beurteilung als beobachtete Null.

Jede neue bezahlte Meldung prüft die beiden älteren Vorhersagen. Maß ist die Summe der quadratischen Fehler für den Eingang und, wenn vorhanden, die bedingte Gültigkeit. Es zählen die letzten vier Werkstätten. Bei Gleichstand bleibt der gesamte Verlauf zuständig. Für die spätere Anwendung werden die jetzt bezahlten Fragen einbezogen. Die höhere geschätzte Gültigkeit entscheidet für die ganze Quelle über alle Tätigkeiten. Eine feinere Unterscheidung einzelner Quellenschwächen wurde hier nicht gelernt.

32 separat unterrichtete Geber benötigten 1.536 FT-Kontakte. In den 2.048 Werkstätten kamen je acht bezahlte Fragen zu unterschiedlichen Gegenständen hinzu, zusammen 32.768 Kontakte. Erst nach der Festlegung aller Entscheidungen liefen die beiden unbedingten Referenzarme mit insgesamt 65.536 Prüfkontakten. Die gleichen Fragen der anderen Arme wurden aus diesen Prüfungen abgerechnet. Kein Prüfwert ging in den Unterricht ein. Jeder der 14.336 Köpfe wurde im isolierten Prozess mit acht Aufgaben angewandt. Die Hauptvariante lief zusätzlich getrennt. Es gab keine falsche Zusage, keinen Unterschied beim Neustart und keine geänderte geschützte FH-Antwort.

Die Trennung beruht auf einer verlässlichen Eingangsangabe und auf einer Verdeckung, die innerhalb jeder Bedingung unabhängig von der Gültigkeit ist. Wenn nur falsche Antworten verschwinden oder richtige Antworten keine spätere Anwendung haben, lassen sich die beiden Anteile auf diese Weise nicht mehr getrennt bestimmen.

## Messdaten lesen

In `rows` stehen Start, Bedingung, Bedarf, Richtungen der vier Empfehlungen, Eingänge, sichtbare Treffer, Zeitfenster, Übernahmen, Schätzwerte und richtige Anwendungen. Die Richtungen, Eingänge, Zeitfenster und Übernahmen sind Bitmasken. Das erste Bit ist jeweils das niederwertigste. Zuerst kommen vier Empfehlungen und danach vier Gegenfragen. Bei den Zeitfenstern stehen die beiden Bits für die Wahl des kurzen Verlaufs mit und ohne gemeldeten Eingang. Übernahmen und Schätzungen folgen der Reihenfolge von `arms`. Nur die ersten vier Arme schätzen die Anteile, jeweils Sicht und Gültigkeit in Millionsteln. Bei den Treffern stehen zuerst Empfehlung und Gegenfrage insgesamt, danach die beiden Werte für seltene Tätigkeiten. Aus diesen beiden Richtungen ergeben sich alle Armwerte. `squared` summiert die quadrierten Abweichungen in der angegebenen Millionstelskala vor der Mittelung.

## Wiederholung

Vorabstand `fba39d86291b7899d4af659ee49fb1d9b4d68983`. Python 3.12.16 mit NumPy 2.3.5. Die Hauptmessungen dauerten etwa 36 und 35 Sekunden und lieferten bytegleiche Ergebnisse. Der Prüfer berechnet die Daten aus den Starts ohne Projektimporte und ohne NumPy neu.

```sh
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
d=docs/evidence/pt11/selection11gp
python -B -W error -m unittest test_visibility11gu
python -B -W error scripts/visibility11gu.py | cmp "$d/visibility11gu.json" -
python -I -S -B -W error "$d/verify_gu.py"
python -I -S -B -O -W error "$d/verify_gu.py"
```
