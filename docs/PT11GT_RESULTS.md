# PT11GT · Sechs Sensorfragen für acht Käufe

[Vorabplan](PT11GT_PLAN.md) im Stand `e47f3693`. [Rohdaten](evidence/pt11/selection11gp/alignment11gt.json) · [Versuch](../scripts/alignment11gt.py) · [Zuordnung](../src/vibeweights/alignment11gt.py)

**Das vorab gesetzte Ziel für eine unbekannte gemeinsame vorzeichenbehaftete Permutation ist erreicht.** Bei passenden Regeln löst der ausgerichtete Empfänger 1.813 Dreieraufträge, die stärkste Kontrolle ohne geplante Ausrichtung 1.221. Bei einer unabhängig falschen Regel je Geber bleiben 1.273 gegen 1.105. Die Ausrichtung klärt, welche Achse welche ist. Ob eine Quelle inhaltlich hilft, bleibt eine andere Frage.

## Die genaue Annahme

Beide GM-Geber besitzen dieselben neun Merkmale wie der Empfänger. Sie vertauschen deren Reihenfolge und können jede Richtung umkehren. Die Zuordnung ist für beide Geber und alle Tätigkeiten gleich. Es gibt eine Schnittstelle, die frei gewählte Anregungen mit Werten ±2 in diese Darstellung übersetzt. Sie gibt keine fachlichen Antworten. Unterricht und Prüfung benutzen ±1. Aktivierungen aus beliebigen fremden Modellen, unterschiedliche Dimensionen und über mehrere Koordinaten verteilte Begriffe sind hier offen.

ChatGPT hat die Anregungen und die folgende Mischregel vorgegeben. Die Achsen und Gewichte entstehen im Lauf. Die erste Anregung belegt alle Merkmale gleich, vier weitere kodieren die jeweilige Position binär. Die sechste sichert die gerade Parität. Vorzeichenumkehr ändert bei sechs Werten die Parität einer Spalte nicht. Nur eindeutig und vollständig passende Spalten erlauben den Kauf. Dann überträgt der Host jede bezahlte Gewichtszeile aus der ermittelten Darstellung. Die Auftragsausführung benötigt anschließend nur einen lokalen GM-Kopf. Bis einschließlich zwei eigenen Beobachtungen pro Fach gilt einfaches Mitteln, darüber die GH-Gewichtung. Ausbleibende Zuordnung führt zu acht lokalen Lehrfragen.

## Vollständig gelöste Aufträge

Je Zelle stehen die Zahlen direkt nach 14 Gelegenheiten und nach vier zusätzlichen eigenen Beobachtungen je Fach. 128 frische Starts und damit je 3.072 Aufträge je Welt. Die lokale Wahl verfügt über 14 Lehrfragen. Direkte Kaufkontrollen erhalten acht Zeilen und sechs Lehrfragen. Bei Ausrichtung bleiben nach sechs Sensorfragen noch acht Gelegenheiten. Beide Geber haben je 792 Beispiele gesehen, der Empfänger zuvor 14 wie in [GP](PT11GP_RESULTS.md).

| Weg | Identisch | Umgeordnet | Umgeordnet und gestört | Ein defekter Messwert |
|---|---:|---:|---:|---:|
| Gleichmäßig lokal | 1.105 / 1.266 | 1.105 / 1.266 | 1.105 / 1.266 | 1.105 / 1.266 |
| Gezielt lokal | 1.097 / 1.312 | 1.097 / 1.312 | 1.097 / 1.312 | 1.097 / 1.312 |
| Direkt mitteln | 1.942 / 2.042 | 593 / 659 | 680 / 745 | 593 / 659 |
| Direkt GH | 1.671 / 1.984 | 906 / 1.116 | 913 / 1.112 | 906 / 1.116 |
| Zufällige Anregungen | 1.221 / 1.432 | 1.221 / 1.432 | 1.100 / 1.391 | 1.006 / 1.232 |
| Geplant und mitteln | 1.950 / 1.980 | 1.950 / 1.980 | 1.142 / 1.301 | 1.006 / 1.232 |
| Geplant und GH | 1.088 / 1.836 | 1.088 / 1.836 | 1.011 / 1.663 | 1.006 / 1.232 |
| Geplant und GP-Einzelprüfung | 1.033 / 1.353 | 1.033 / 1.353 | 964 / 1.278 | 1.006 / 1.232 |
| Geplant und nach Erfahrung mischen | 1.813 / 1.836 | 1.813 / 1.836 | 1.273 / 1.663 | 1.006 / 1.232 |

Bei Umordnung gewinnt der Hauptweg gegen zufällige Anregungen auf 88 Starts und verliert auf keinem. Mit zusätzlicher inhaltlicher Störung gewinnt er gegen die gleichmäßige lokale Lehre auf 73 und verliert auf 44. Auch die vier übrigen Kontrollen ohne geplante Ausrichtung erfüllen jeweils beide Kriterien in diesen Welten. Die geplante Ausrichtung allein macht das Mischverfahren nicht überlegen. Gegen ausgerichtetes Mitteln steht es bei passenden Gebern 16 zu 72, bei Störung 69 zu 28. Nach vier weiteren Beispielen schaltet jedes Fach auf GH. Die identischen Ergebnisse dieser beiden Wege sind dann konstruktiv bedingt.

## Störungen, Lücke und Erhalt

Je fehlerfreier Welt sind alle 128 Zuordnungen korrekt, bei zufälligen Anregungen 36 von 128. Der Hauptweg kauft dort je 1.024 Zeilen. Das sind 96.722, 96.784 und 96.743 Lieferbytes vor der Rückwandlung. Zufällige Messungen führen zu 288 Käufen je Welt. In der Störprobe werden alle 128 beschädigten Serien erkannt und keine Zeilen übernommen. Die sechs erfolglosen Messungen bleiben bezahlt. Gezielte lokale Lehre ohne diesen Verlust erreicht 91 zusätzliche Aufträge.

| Welt | Einzel von 3.072 | Lücke von 768 | Einzel neu / verloren | Dreier neu / verloren | Einzel nach Lehre neu / verloren | Dreier nach Lehre neu / verloren |
|---|---:|---:|---:|---:|---:|---:|
| Identisch oder umgeordnet, je | 2.546 | 665 | 709 / 90 | 1.186 / 96 | 241 / 224 | 451 / 428 |
| Mit inhaltlicher Störung | 2.277 | 520 | 562 / 212 | 782 / 232 | 425 / 214 | 724 / 334 |
| Ein defekter Messwert | 2.144 | 511 | 417 / 200 | 516 / 233 | 365 / 238 | 506 / 280 |

Die erste Differenz bezieht sich auf den lokalen Ausgangskopf. Die zweite bezieht sich auf den Stand nach den 14 Gelegenheiten. Gezielte eigene Lehre erreicht in der Lücke 547. Der positive Gesamteffekt bei Konflikt gilt damit nicht für den völlig unerfahrenen Teil. Auch bei passenden Gebern sinkt der Wert für die Lücke nach eigener Lehre von 665 auf 591.

## Nachvollzug

Alle 3.072 Einzelentzüge nach Speicherung und Fortlernen sowie die Anwendung in einem Prozess ohne Projektzugriff stimmen mit der Gegenrechnung überein. Die [Tests](../tests/test_alignment11gt.py) prüfen alle 48 signierten Zuordnungen dreier Achsen und alle 54 Einzelstörstellen eines neundimensionalen Falls. Die [unabhängige Nachrechnung](evidence/pt11/selection11gp/verify_gt.py) löst die Zuordnung mit vollständigem Spaltenvergleich. Sie baut auf den unabhängigen GP- und GH-Rechnungen auf. Die Masken folgen GP, die letzte ist der lokale Ausgangskopf. Die sechs Anregungen sind zusätzlich zu den Aktionsbytes unter `probes` verzeichnet. Der Wiederholungslauf war bytegleich und dauerte hier rund 52 Sekunden. Beide Nachrechnungen bestanden.

```bash
export PYTHONPATH=src:scripts:tests
D=docs/evidence/pt11/selection11gp
python -B -W error -m unittest test_alignment11gt
python -B -W error scripts/alignment11gt.py | cmp "$D/alignment11gt.json" -
python -I -S -B -W error "$D/verify_gt.py"
python -I -S -B -O -W error "$D/verify_gt.py"
```

[GW](PT11GW_PLAN.md) untersucht nach erneuter Ausrichtung die fachliche Zuständigkeit fortlernender Geber. Kein Eingriff in Kern oder aktive Population.
