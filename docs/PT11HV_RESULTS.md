# PT11HV · Weniger schädliche Übernahmen, weniger Treffer

[Vorabplan](PT11HV_PLAN.md) · [Lernregel](../src/vibeweights/lesson11hv.py) · [FT-Lauf](../scripts/lesson11hv.py) · [Tests](../tests/test_lesson11hv.py) · [Messdaten](evidence/pt11/choice11ht/hv.json) · [Nachrechnung](evidence/pt11/choice11ht/verify_hv.py)

**Die flexible GS-Wahl bleibt die stärkere Referenz.** Bei gleicher Gesamtausgabe erzielt sie 99 und 88 richtige Teilantworten mehr als die neue Regel. Bei seltenen Tätigkeiten sind es 63 und zwei mehr. HV gewinnt gegen GS in neun bzw. acht Gruppen und verliert in beiden Reihen in 15. Ohne die zwei besten Gruppendifferenzen verbleiben −165 und −134. Beide vorab festgelegten Ziele verfehlt. Keine Aktivierung.

| Verfahren | Ein Wechsel | Selten | Früh + spät bezahlt | Zwei Wechsel | Selten | Früh + spät bezahlt |
|---|---:|---:|---:|---:|---:|---:|
| HV | 10.835 | 2.659 | 396 + 24 | 10.533 | 2.638 | 407 + 33 |
| Flexibel GS | 10.934 | 2.722 | 367 + 53 | 10.621 | 2.640 | 392 + 48 |
| HV ohne Warteabschlag | 10.798 | 2.643 | 400 + 20 | 10.510 | 2.639 | 414 + 26 |
| Rückschau über zwei Perioden | 10.826 | 2.648 | 397 + 23 | 10.550 | 2.638 | 408 + 32 |
| Gleiche Anteile | 10.822 | 2.618 | 392 + 28 | 10.552 | 2.632 | 401 + 39 |
| Eigene Lehre mit gleichen Einzelzahlungen | 10.742 | 2.709 | 396 + 24 | 10.414 | 2.580 | 407 + 33 |
| Einfaches Mittel bei HV-Übernahmen | 10.848 | 2.662 | 396 + 24 | 10.542 | 2.637 | 407 + 33 |
| HV nach Entzug | 10.542 | 2.644 | 396 + 24 | 10.268 | 2.575 | 407 + 33 |
| Unveränderter Anfang | 10.508 | 2.637 | 0 + 0 | 10.240 | 2.535 | 0 + 0 |

## Einzelkauf und Gesamtertrag

Je Reihe 24 Gruppen mit je vier Empfängern in sechs Perioden. Von 4.608 Anwendungen betreffen 1.152 eine Tätigkeit, die beim Empfänger in der Periode genau einmal vorkommt. Jede Anwendung kann mehrere richtige Teilantworten liefern. Eine Einheit bezahlt eine eigene Frage oder einen Import. Zwei bezahlen eine Doppelfrage oder eine Prüfung mit Kaufoption, auch bei Ablehnung. Die [HB](PT11HB_RESULTS.md)-Vorfragen, Geberausbildung und Anwendungen laufen außerhalb dieses Budgets.

| Prüfung und Wahl | Übernahmen | Hilfreich | Schädlich | Gleich | Gewonnen | Verloren |
|---|---:|---:|---:|---:|---:|---:|
| Ein Wechsel, HV | 117 | 71 | 41 | 5 | 422 | 185 |
| Ein Wechsel, GS | 134 | 75 | 50 | 9 | 424 | 236 |
| Zwei Wechsel, HV | 113 | 71 | 34 | 8 | 418 | 164 |
| Zwei Wechsel, GS | 120 | 66 | 44 | 10 | 381 | 224 |

Der Vergleich entfernt nur bei einer aktuellen Übernahme die aktive Fremdzeile vom selben persönlichen Kopf. Er misst die unmittelbare Wirkung gegenüber dem eigenen Stand nach derselben Lektion. Bei Ersatz einer früheren Zeile wird diese nicht wieder eingesetzt. Die Verfahren kaufen in verschiedenen Situationen. Neun und zehn weniger schädliche Übernahmen belegen daher keine entsprechende Zahl gezielt vermiedener Fehlkäufe.

Die mögliche Erklärung für den Rückstand liegt in der Eigenlehre und der Verteilung über die Zeit. In 38 bzw. 36 von 288 Empfängerfenstern kauft HV früh nichts. Davon folgt kein einziges Mal bzw. einmal späte Eigenlehre. In den übrigen 38 bzw. 35 Fällen kauft der Empfänger gar nichts. Trotz möglicher späterer Käufe verbraucht HV früher mehr Geld als GS. Der Warteabschlag für sich gewinnt gegenüber der sonst gleichen Wahl 37 und 23 Treffer, verliert aber im zweiten Test einen seltenen Treffer. Als Nächstes lohnt die Schätzung des Werts der nächsten freien Einheit für die ganze Gruppe. Die bisherigen Versuche identifizieren diese Wirkung nicht.

## Was gelernt wurde

Der [Auftrag](BACKLOG.md) verlangt die getrennte Wertung je Tätigkeit. Der Versuchsaufbau legt die vier Tätigkeiten, GS als Ausgangspunkt, die Merkmale, das Zufallsverfahren und das Gewicht der Korrektur fest. Im [Vorabstand](https://github.com/Griggelor/VibeWeights/commit/1e6c32ae) sind Stichprobe, Vergleiche und Entscheidung festgehalten. Der Empfänger lernt die Koeffizienten aus eigenen tatsächlich ausgeführten Anwendungen im synthetischen FT-Labor. Neue menschliche Sprache bleibt offen.

Die 64 Trainingsgruppen ergeben 768 Fenster mit einer gleichverteilt gewählten Tätigkeit. Die zufällige Zuweisung führt zu 215 vollständigen Verzichten, 214 späten und 229 frühen Eigenlektionen sowie 110 frühen Fremdoptionen. Der Preis ist ein Viertel des Gruppenbudgets. Nur die ausgeführte Tätigkeit trägt zum Lernziel bei. Pro eingegangener Rückmeldung zählen die sichtbaren Treffer abzüglich zwei. Der Abzug verringert die Streuung und hebt sich im Erwartungswert auf, da der Eingang von der Ziehung unabhängig ist.

Drei GQ-Regressionen schätzen für jede der beiden HB-Gedächtnisvarianten die späte Eigenlektion gegenüber Verzicht, die frühe Eigenlektion gegenüber Verzicht und die Fremdoption gegenüber früher Eigenlektion gleicher Tätigkeit und gleichen Preises. Die signierte beobachtete Summe multipliziert mit der Zahl verfügbarer Wege schätzt den jeweiligen Unterschied. Davon wird der bisherige GS-Unterschied abgezogen, beim späten Lernen ist der Ausgangswert null. Die Regularisierung beträgt 32. Wegen der Streuung geht jeweils ein Viertel der geschätzten Korrektur in die frühen Gebote ein. Ein geschätzter negativer Wert des Wartens zählt als null, da vollständiger Verzicht möglich bleibt.

Vor der Verteilung bewertet HV alle verfügbaren GS-Pläne. Nur Preise und Gebote verlassen die Werkstatt. Spät gilt GS ohne Korrektur. Die kurze Rückschau ändert die Schätzung der Rückmeldungen, die Gleichverteilung reserviert persönliche Restmittel. Bei der Eigenkontrolle fehlen die fremden Vorschläge schon bei der Wahl der Fragen. Mittelung und Entzug verwenden dieselben Bezahlungen und persönlichen Lektionen wie HV und ändern seine Rückmeldungen nicht.

## Nachbau und Grenzen

```bash
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1
python -B -W error -m unittest test_lesson11hv test_classroom11hb test_guard11hb
python -B -W error scripts/lesson11hv.py > /tmp/lesson11hv.json
d=docs/evidence/pt11/choice11ht
cmp /tmp/lesson11hv.json "$d/hv.json"
python -B -I -S -W error "$d/verify_hv.py"
python -B -O -I -S -W error "$d/verify_hv.py"
```

Der Hauptlauf erzeugt die Messdatei auf der Standardausgabe. 10.622 gepackte Köpfe lieferten im isolierten Prozess dieselben Entscheidungen. Die Nachrechnung prüft aus den gespeicherten Merkmalen alle sechs Regressionen mit Brüchen, die Zuteilungen im Unterricht, Zahlungen und Zähler aus Einzelbelegen sowie die Entscheidungskriterien. Für Herkunft der Merkmale, Auswahl der Gebote und Anwendung der Köpfe ist der Hauptlauf erforderlich. Die Belege enthalten pro Gruppenperiode, Verfahren und Empfänger die Kaufkennung, Treffer und seltenen Treffer sowie die Vergleichswerte bei Mittelung und Entzug.

Lokal mit Python 3.12.16 und NumPy 2.3.5 bestanden 25 Tests einschließlich sieben HV-Tests in 4,44 s ohne Auslassungen oder Warnungen. Die Nachrechnung bestand regulär und optimiert und erkannte acht einzelne Änderungen an Koeffizient, Ziehung, Kopfzahl, Zahlung, seltenen Treffern, bereinigtem Vorsprung, Gruppenwert und Gesamturteil. Die Fortsetzung nach einem Abbruch untersucht [HW](PT11HW_RESULTS.md) gesondert.

Die Nachprüfung vergleicht bei jeder flexiblen Vergabe vor der Zahlung auch das vollständige GS-Angebot mit der bisherigen Vorauswahl. Alle 1.152 Entscheidungen stimmen einschließlich Tätigkeit, Preis und Fragerichtung überein. Das gilt für die geprüften Eingaben. Der Lauf mit vollständigen Belegen dauerte 57,44 s, die optimierte Wiederholung mit dieser zusätzlichen Gegenprobe und geändertem Hash-Start 54,77 s. Beide lieferten dieselben 88.128 Bytes.
