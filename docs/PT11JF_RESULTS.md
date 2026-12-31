# PT11JF · Was lässt sich aus einem bezahlten Weg lernen?

[Vorabplan](PT11JF_PLAN.md) · [Festlegung c868128f](https://github.com/Griggelor/VibeWeights/commit/c868128f) · [Lernregeln](../src/vibeweights/budget11jf.py) · [Tests](../tests/test_budget11jf.py)

**Beim bisherigen IF und der flexiblen GS-Vergabe bleiben.** In der binären Aufgabe sagt das Fenster der letzten acht Aufträge die Zuverlässigkeit nach einem Wechsel besser voraus als die gesamte Vergangenheit. Es löst bei unabhängigen Berichten 147 zusätzliche Dreier gegenüber IF. Der Vorsprung gegen eine einfachere Schätzung ist instabil. Bei Kopien fehlen 16 Dreier gegenüber IF. In der Gruppenaufgabe kostet die gelernte Reserve bei gleichem Etat einschließlich Anlauf 145 Teiltreffer gegenüber GS. Keine Aktivierung.

## JF.1–5 · Rückfragen und ihre Kosten

[Lauf](../scripts/reliability11jf.py) · [Messdaten](evidence/pt11/judge11jc/jf_reliability.json) · [Nachrechnung](evidence/pt11/judge11jc/verify_jf_reliability.py)

20 Blöcke mit je acht Starts 27340–27499. Je Start beide HY-Familien und die zwei Welten j und (j+4) modulo acht, j ist die Position im Block. Damit kommt jede Kombination zweimal pro Block vor. Jeder Auftrag beginnt nach 40 Kontakten auf dem eigenen IF-Stand. Nur die Zuverlässigkeit läuft über die 32 Aufträge weiter. Die verdeckten 24 Einzel- und 24 Dreieraufträge bleiben außerhalb der Bewertung des Kanals. Die fünf Bedingungen teilen Aufgaben und Zufallsziehungen. Die Einheit für einen Sieg ist der gesamte Block.

Das Fenster fragt auf der meistgebrauchten Tätigkeit das unsicherste von acht freien Mustern ab. Zwei rasche Antworten, später eine verbindliche binäre Auflösung. Der Kopf steht vor der Auflösung fest. Aus den letzten acht abgeschlossenen Aufträgen zählen übereinstimmende Berichte je einmal, auch wenn sie abgewiesen wurden. Bei Trefferanteil (richtige + 1)/(übereinstimmende + 2) über 3/5 und aktueller Übereinstimmung lernt IF einmal aus dem Bericht. Bei widersprüchlichen Antworten bleibt IF unverändert. Im Kaltstart mit 1/2 wird keine Korrektur übernommen. Die simulierte Auflösung wäre bei fehlender verbindlicher Rückmeldung in der Anwendung nicht verfügbar.

Die vier Verfahren mit Auflösung zahlen je drei Kontakte. Die naive Variante schätzt die Richtigkeit des ersten Berichts aus den letzten acht Fällen, auch bei Widerspruch. Bei Übereinstimmung rechnet sie diese Wahrscheinlichkeit unter Annahme unabhängiger Fehler um. Der einfache Konsens übernimmt jede Übereinstimmung. Eine identische Kopie ist immer eine Übereinstimmung. Eine Herkunftsangabe allein ändert deshalb beim Fenster keine Wahl. Die für Kopien beobachtete Trefferquote geht einmal in die Schätzung ein. Die dritte bezahlte Auskunft ist bei den drei Sofortverfahren eine weitere Lektion. Sie lernen auf drei verschiedenen Tätigkeiten, geordnet vor dem Empfang nach Zufall, Fehlerquote oder Nachfrage. Bei gleicher Fragestrategie gilt für alle Verfahren dieselbe Fehlermaske pro Zahlungsposition. Im Kopienfall betrifft der gleiche Fehler auch die ersten beiden verschiedenen Sofortfragen. Bei der Wiederholung derselben Frage wird derselbe Bericht kopiert.

### Unabhängige Quellen

Vier Bedingungen zusammen. Je Arm 61.440 Dreier und 61.440 Einzelaufträge, darunter 15.360 seltene Einzelaufträge. Die Spalte falsch zählt übernommene Falschauskünfte. W/N und Rest vergleichen das Fenster mit der jeweiligen Zeile. Der Rest lässt die zwei besten Blockdifferenzen weg.

| Verfahren | Zusatzkontakte | Übernommen | Falsch | Dreier | Einzel | Selten | W/N | Rest |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Fenster | 7.680 | 1.093 | 131 | 36.043 | 51.209 | 12.492 | – | – |
| Gesamte Vergangenheit | 7.680 | 1.115 | 167 | 35.999 | 51.205 | 12.492 | 14/5 | +25 |
| Einfacher Konsens | 7.680 | 1.676 | 386 | 35.902 | 51.192 | 12.492 | 15/4 | +87 |
| Naive Unabhängigkeit | 7.680 | 1.128 | 147 | 36.022 | 51.205 | 12.492 | 9/6 | −7 |
| IF | 0 | 0 | 0 | 35.896 | 51.180 | 12.492 | 13/6 | +92 |
| IU-Fehlerfrage | 2.560 | 2.560 | 858 | 35.668 | 50.960 | 12.432 | 14/5 | +185 |
| Nachfrage | 2.560 | 2.560 | 858 | 35.654 | 51.126 | 12.492 | 17/3 | +271 |
| IF mit drei zufälligen Lektionen | 7.680 | 7.680 | 2.378 | 34.964 | 50.728 | 12.388 | 19/1 | +852 |
| Drei Fehlerfragen | 7.680 | 7.680 | 2.378 | 35.478 | 50.966 | 12.488 | 14/6 | +385 |
| Drei Nachfragefragen | 7.680 | 7.680 | 2.378 | 35.544 | 51.098 | 12.492 | 16/4 | +362 |

Alle 32.000 Entscheidungen über fünf Bedingungen und zehn Verfahren sind durchgerechnet. Insgesamt 73.600 Zusatzkontakte einschließlich 12.800 Auflösungen. Der identische IF-Ausgangspunkt wird pro Auftrag einmal erstellt und allen Varianten zugerechnet. Wie in IU liegen die schon vorhandenen Anfangsgewichte und die Kalibrierung außerhalb des Zusatzetats. Beim Fenster kosten die 147 zusätzlichen Dreier gegen IF rund 52 Zusatzkontakte pro gewonnenem Dreier. Es gibt keine Annahme über ihren Geldwert.

## JF.6–9 · Wann hilft eine bessere Schätzung?

| Fehlerrate | Fenster | IF | Drei Fehlerfragen | Naiv | Übernommen / falsch im Fenster | Fehler Fenster vor / nach Mitte | Fehler kumulativ vor / nach Mitte |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1/8 | 9.095 | 8.974 | 9.214 | 9.087 | 471 / 11 | 0,074 / 0,035 | 0,071 / 0,021 |
| 1/2 | 8.940 | 8.974 | 8.525 | 8.937 | 73 / 45 | 0,271 / 0,284 | 0,271 / 0,267 |
| 1/8 auf 1/2 | 8.999 | 8.974 | 8.894 | 8.994 | 310 / 48 | 0,074 / 0,304 | 0,071 / 0,378 |
| 1/2 auf 1/8 | 9.009 | 8.974 | 8.845 | 9.004 | 239 / 27 | 0,271 / 0,090 | 0,271 / 0,157 |
| 1/8 auf 1/2 mit Kopie | 8.958 | 8.974 | 8.931 | 8.961 | 356 / 84 | 0,153 / 0,279 | 0,152 / 0,313 |

Die ersten vier Zahlenspalten zählen vollständige Dreier, je 15.360. Der mittlere quadratische Fehler bei Übereinstimmung misst die Zuverlässigkeit des Berichts. Auf den 407 Übereinstimmungen nach den zwei unabhängigen Wechseln erreicht das Fenster 0,175204 gegen kumulativ 0,244637 und konstant 0,25. Dieser Teilnachweis gelingt. Nach dem Einbruch allein bleibt das Fenster schlechter als 0,25. Von 84 übernommenen Auskünften sind dann 41 falsch. Bei stabil guter Quelle lösen drei Fehlerfragen 119 Dreier mehr als das Fenster.

Bei Kopien erreicht das Fenster 12.784 Einzel- und 3.123 seltene Treffer gegen 12.795 und 3.123 bei IF. Die naive Regel überschätzt in diesem Fall die Verlässlichkeit, mit Fehler 0,237744 gegen 0,215854 über beide Hälften. Sie übernimmt 126 falsche Auskünfte, löst dennoch drei Dreier mehr. Ein besserer Schätzwert belegt noch keine bessere Zuteilung. Die Kopie ist ein Extremfall gemeinsamer Fehler nach dem Motiv aus IZ, keine Untersuchung der ganzen Bandbreite verwandter Gebergewichte.

## JF.10–12 · Den Preis einer Verschiebung lernen

[Lauf](../scripts/displacement11jf.py) · [Messdaten](evidence/pt11/judge11jc/jf_displacement.json) · [Nachrechnung](evidence/pt11/judge11jc/verify_jf_displacement.py)

In den 48 Lerngruppen erhält der Empfänger nur die sichtbaren Ergebnisse des vorab ausgelosten Wegs. Ein zweiter, separat bezahlter GS-Weg dient dem Kostenvergleich und bleibt vom Lernen ausgeschlossen. Die Vergabe erfolgt mit den unveränderten GS-Geboten. Eine Reserve gibt das übrige Geld in der zweiten Periode frei. In allen 144 Lernpaaren hätte die Reserve den ersten Kauf verändert. Tatsächlich wurde sie 76-mal gewählt. Der Preis ist die Differenz mittlerer sichtbarer Teiltreffer mit und ohne Reserve.

| Etat | Paare GS / Reserve | Gelernt früh | Gelernt spät | Summe | Neue gepaarte Wirkung früh / spät | Neue Paare |
|---|---:|---:|---:|---:|---:|---:|
| 2 | 32 / 42 | −1,219 | +2,625 | +1,406 | −2 / +14 | 23 |
| 3 | 36 / 34 | +2,039 | −0,170 | +1,869 | −18 / −24 | 25 |

Rechts stehen Summen der sichtbaren Unterschiede auf 16 neuen Gruppen. Beide Zweige beginnen je Paar gleich und werden separat bezahlt. Nur der vorab ausgeloste Weg wird fortgeführt. Die Reserve verliert über alle Paare 30 sichtbare und 20 vollständige Teiltreffer. Der mittlere quadratische Schätzfehler beträgt 27,586 gegen 26,987 bei einheitlichem Preis und 22,250 für null. Der Preisnachweis scheitert. Eine ergänzende Auslassungsprobe entfernt jeweils eine der 48 Lerngruppen. Bei zwei Einheiten bleibt die Summe 47-mal positiv, bei drei sogar 48-mal. Die Schätzung für drei widerspricht trotzdem den gepaarten Messungen. Unterschiedliche Ausgangslagen der zufällig gebildeten Gruppen können das kleine Signal überdecken.

## JF.13–18 · Tatsächliche Vergabe und Gesamtkosten

24 weitere Prüfgruppen, je Weg 4.608 Anwendungen mit fünf Teilen. Alle Wege verbrauchen den gesamten Etat von 177 Einheiten. Die persönliche Vorgeschichte wird je Weg fortgeführt.

| Regel | Frühe / späte Einheiten | Geänderte Käufe | Richtige Teile | Sichtbar | Selten |
|---|---:|---:|---:|---:|---:|
| Preis je Etat | 105 / 72 | 72 | 10.705 | 7.353 | 2.544 |
| Flexibles GS | 177 / 0 | 0 | 10.778 | 7.421 | 2.594 |
| Immer Reserve | 105 / 72 | 72 | 10.705 | 7.353 | 2.544 |
| Einheitlicher Preis | 105 / 72 | 72 | 10.705 | 7.353 | 2.544 |
| Nur später Zugewinn | 138 / 39 | 39 | 10.758 | 7.382 | 2.572 |

Die beiden positiven Nettowerte bewirken stets eine Reserve. Ohne Abzug der frühen Wirkung ändert sich die Entscheidung bei drei Einheiten. Der vollständige Preis kostet dagegen 53 Treffer. Gegen GS gewinnt er zehn Gruppen und verliert 14. Ohne die zwei besten Gruppen fehlen 134 Treffer. Die Anlaufphase kostet 358 Einheiten und bringt 20.883 richtige Teile gegen 20.955 mit GS. Zusammen **31.588 gegen 31.733** für je 535 Einheiten. 30 Gruppen gewonnen, 39 verloren, 86 seltene Treffer weniger und ein Rest von −206.

Die beiden Lernverläufe kosten je 358, beide Kontrollverläufe je 121 und die fünf Prüfverläufe je 177 Einheiten. Gesamtaufwand 1.843 Einheiten plus rechnerisch 5.952 Anfangsfragen bei sechs je Schüler und Verlauf. Gleiche Anfangszustände werden einmal pro Gruppe erzeugt. 47.616 Anwendungen aller Wege und Gebertraining außerhalb dieses Etats. Keine versteckten Kontrollwege im gelernten Preis. Alle 5.952 exportierten Köpfe lieferten im isolierten Prozess dieselben Entscheidungen.

**Folgerung.** Vor einem weiteren Reserveversuch die Streuung der beobachteten Treffer anhand vorab verfügbarer Merkmale mindern und die zeitliche Trennung zwischen frühem Verlust und spätem Gewinn beibehalten. Bei Rückfragen wäre zu prüfen, ob der Verzicht auf eine dritte Sofortlektion nur bei glaubhaftem Ausfall einer Quelle lohnt. Die Messdaten stammen aus zwei verschiedenen synthetischen Aufgabenräumen. Keine Übertragung auf reale menschliche Auskünfte, externe Wartezeiten oder Zielhardware.

## Nachbau und Grenzen der Tests

Python 3.12.16 und NumPy 2.3.5. Im Projektstamm ausführen. Die Nachrechner verwenden frühere unabhängige Prüfprogramme und archivierte Gewichte ohne Projektimporte. Die [ergänzende Gegenprobe](evidence/pt11/judge11jc/verify_jf_sensitivity.py) prüft zehn manipulierte Belege und die Auslassungsprobe auf den Lerngruppen.

```bash
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=docs/evidence/pt11/judge11jc
python -B -W error -m unittest test_budget11jf
python -B -O -W error -m unittest test_budget11jf
python -B -W error -m unittest test_query11iu test_scarce11iw
for task in reliability displacement
do
  PYTHONHASHSEED=21 python -B -W error scripts/"${task}"11jf.py | cmp - "$d/jf_${task}.json"
  PYTHONHASHSEED=91 python -B -O -W error scripts/"${task}"11jf.py | cmp - "$d/jf_${task}.json"
  python -B -I -S -W error "$d/verify_jf_${task}.py"
done
python -B -I -S -W error "$d/verify_jf_sensitivity.py"
```

14 neue Tests regulär in 4,390 s und optimiert in 3,859 s. Zusätzlich 31 IU/IW-Tests in 12,902 s. Keine Auslassung oder Warnung. Die Rückfragen liefen in 163,061 und 185,877 s, die Gruppen in 151,694 und 212,994 s. Jeweils bytegleich mit 191.753 und 52.062 Bytes. Unabhängige Nachrechnungen in 182,481 s und 9,843 s. Ein zu früh gestarteter erster FT-Nachrechner traf auf die noch leere Ausgabedatei und brach beim JSON-Lesen ab. Der unveränderte Prüfer bestand nach vollständigem Abschluss des Schreibers. Die Zusatzprüfung in 9,959 s erkannte zehn von zehn Eingriffen. Die Zeiten sind lokale Wandzeiten teils gleichzeitiger Läufe und kein Leistungsvergleich.
