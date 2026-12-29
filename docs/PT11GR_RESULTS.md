# PT11GR · Getrennte Schätzungen helfen nur teilweise

[Vorabplan](PT11GR_PLAN.md) im Stand `5ecb9a9b`. Im kombinierten Wechsel erzielt die getrennte Wahl **20 332 Nettopunkte**. Das Hauptziel bleibt offen. Gegenüber dem unveränderten Stand gewinnt sie 963 richtige Anwendungen und verliert 406 bisher richtige. Dazu kommen 114 weitere Fehler und eine gesparte Kosteneinheit. Bei vier Punkten je Fehler bleiben 102 Punkte Vorteil. Ohne die zwei besten Starts sind es 87 Punkte Rückstand.

| Vergleich im kombinierten Verlauf | Abstand | ohne beste zwei | Siege / Niederlagen |
| --- | ---: | ---: | ---: |
| Eingefroren | +102 | −87 | 13 / 11 |
| Kumuliert | +118 | −28 | 17 / 7 |
| Kurz | +794 | +355 | 17 / 7 |
| Gemeinsame Wahl | +432 | +264 | 18 / 5 |
| Ohne Sichtbarkeitsschutz | +23 | −95 | 9 / 12 |
| Ohne Käufe | +1 568 | +1 259 | 23 / 1 |

Bei gleichbleibenden Verhältnissen liegt die Wahl 715 Punkte hinter dem eingefrorenen Stand. Bei alleiniger Änderung der Qualität sind es 677, bei umgekehrter Nachfrage 287, bei weniger einsehbaren Urteilen 603 Punkte Rückstand.

## Woraus die Wahl entstand

Jede Vermutung wird vor dem Eingang des Urteils aufgezeichnet. Zuverlässigkeit meint hier die Wahrscheinlichkeit eines gültigen Falls nach den tatsächlich vorliegenden Stimmen. Ein bezahlter Ausfall behält die frühere Entscheidung bei. Die Kosten fallen vollständig an. Die beiden anderen Signale schätzen Zahl der Anwendungen und Wahrscheinlichkeit eines sichtbaren Urteils. Über die letzten vier geschlossenen Abschnitte gewinnt je Signal die Vorhersage mit der geringsten Summe quadrierter Fehler. Die eingefrorene Variante kennt die 929 GF-Beispiele. Die kumulierte ergänzt jedes lokale Beispiel mit Gewicht vier, die kurze nur die letzten vier Abschnitte mit Gewicht 32. Unter 35 Prozent vermuteter Sichtbarkeit entfällt die kurze Zuverlässigkeitsschätzung.

Bei kombinierter Änderung wählte der Empfänger in 227 betroffenen Abschnitten für die Zuverlässigkeit 118-mal eingefroren, 82-mal kumuliert und 27-mal kurz. Beim Bedarf wählte er 227-mal kurz, bei der Sichtbarkeit 144-mal. Auch im entsprechenden Zeitfenster der stabilen Welt fiel die Bedarfswahl 226-mal auf kurz. Schon ohne Wechsel unterscheidet sich die simulierte Nachfrage vom GF-Ausgangsstand. In GF lagen die beiden Gruppen im Mittel bei 2,65 und 10,88 Anwendungen, hier liegen die Erwartungswerte bei drei und neun. Die Häufigkeit der Wahl allein belegt daher keine Erkennung eines Wechsels.

Von 6 336 vor Laufende fälligen Urteilen waren kombiniert 3 552 sichtbar. Die mittlere quadratische Abweichung der Zuverlässigkeit betrug 0,0776 gegenüber 0,0746 beim eingefrorenen Stand. Die beiden Verfahren beobachten nach eigener Kaufentscheidung unterschiedliche Antworten. Die Nachfrage sieht hingegen jedes Verfahren. Hier sinkt die mittlere quadratische Abweichung von 26,96 auf 14,04. Weniger Fehler bei der Nachfrage allein sichern keinen besseren Nettoertrag.

## Prüfung und Grenzen

Aus dem Projektverzeichnis mit dem Python-Umfeld des Projekts reproduzierbar.

```sh
d=docs/evidence/pt11/selection11gp
PYTHONPATH=src:scripts python -B -W error scripts/signals11gr.py | cmp - "$d/signals11gr.json"
python -I -B -W error "$d/verify_gr.py"
python -I -B -O -W error "$d/verify_gr.py"
PYTHONPATH=src:scripts:tests python -B -W error -m unittest test_signals11gr
```

[Archiv](evidence/pt11/selection11gp/signals11gr.json) und [Nachrechnung](evidence/pt11/selection11gp/verify_gr.py) stimmen für 241 920 Entscheidungen überein, auch mit optimiertem Interpreter. Der zweite Lauf mit anderer Hash-Reihenfolge war bytegleich. Die Fehlerlisten enthalten Summen in quadrierten Tausendsteln, gefolgt von sichtbaren und fälligen Fällen. Zwei ausstehende Abschnitte je Start fließen in den Nutzen, aber nicht mehr ins Lernen ein. Die fünf Verläufe teilen 24 Starts. Das sind keine 120 unabhängigen Wiederholungen. Die folgenden [Gruppenversuche](PT11GV_PLAN.md) trennen Erfahrung und prüfen den Preis einer gezielten Probe.
