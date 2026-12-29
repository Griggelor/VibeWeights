# PT11GW · Vier weiterlernende Linien mit befristeten Rollen

[Vorabplan](PT11GW_PLAN.md) im Stand `597863fb`. [Rohdaten](evidence/pt11/selection11gp/roles11gw.json) · [Versuch](../scripts/roles11gw.py) · [Rollenwahl](../src/vibeweights/roles11gw.py)

**Das Ziel ist verfehlt.** Gleiche Erprobung aller Linien bringt gegenüber einer Konzentration auf bisherige Gewinner 104 zusätzliche Dreieraufträge bei festen und 38 bei wechselnden Rollen. Unter Wechsel gehen im seltenen Fach 22 richtige Einzelanwendungen verloren. Sowohl lokale Lehre als auch der vollständige Einkauf mit verbleibender lokaler Lehre sind insgesamt stärker.

## Was die Linien lernen

Jeder der 128 Starts enthält vier Geber, vier Tätigkeiten und drei Perioden. Jede Linie lernt je Periode aus 96 frischen Rückmeldungen. Beim Übergang bleibt ein Viertel der bisherigen Gewichte wirksam. Die ganzzahlige Speicherung skaliert dafür die neuen Beobachtungen der Folgeperioden mit vier und sechzehn. Die fachlich passenden Regeln werden vom Versuch vorgegeben. Andere Gebiete haben unabhängige Regeln, die zufällig teilweise passen können. In der Wechselwelt rotieren die Zuständigkeiten jede Periode um eine Position. Bei Doppelbegabung erhält ab der zweiten Periode eine Quelle zwei passende Gebiete und eine andere keines. Die vorgegebene Verteilung ist dem Empfänger unbekannt.

Die Aufgabe folgt dem Projektziel eigenständiger Spezialisierung. ChatGPT hat Lerngeschwindigkeit, Fragenbudget und die Auswahl aus 24 Zuordnungen festgelegt. Die vier Gewichtsmatrizen, Erfolgsbilanzen und darauf beruhenden Einsatzeinteilungen entstehen im Versuch. Sechs [GT-Messungen](PT11GT_RESULTS.md) erschließen je Periode eine neu gezogene gemeinsame Achsenordnung mit Vorzeichenwechsel. Der Empfänger führt seine eigene Erfahrung und die Bewertungen weiter. Die bisherigen Lieferungen laufen aus.

| Weg | Sensorfragen | Blinde Proben | Gekaufte Zeilen | Eigene Lehre | Summe |
|---|---:|---:|---:|---:|---:|
| Lokal | 0 | 0 | 0 | 42 | 42 |
| Vollständiger Kauf | 6 | 0 | 16 | 20 | 42 |
| Rollenwahl | 6 | 32 | 4 | 0 | 42 |

Die Erprobung gibt nur das Erfolgsbit einer festgelegten Geberentscheidung zurück. Die Eingabe und die ausgeführte Aktion bleiben beim Host. Gleichmäßige Erprobung verwendet zwei Proben je Linie und Fach. Die konzentrierte Kontrolle gibt ab Periode zwei dem bisherigen Sieger je Fach fünf, den übrigen je eine. Für die Vergleichbarkeit geht die jeweilige Trefferquote bezogen auf zwei Proben ein. Der Hauptweg addiert die aktuelle Bewertung zur halben bisherigen und wählt gemeinsam die höchste Gesamtsumme. Gleichstände folgen der ersten Anordnung in der Reihenfolge A bis D. Pro Fach fließt eine [GP-Lieferung](PT11GP_RESULTS.md) mit gleichem Gewicht neben dem lokalen Anteil ein. Nach der Anwendung kommen für alle Wege 16 weitere eigene Lektionen hinzu. Die 384 Geberlektionen pro Periode fallen gesondert an.

## Vollständige Dreieraufträge

Die erste Periode ist in allen Welten gleich. Danach stehen je 6.144 Aufträge auf 128 Starts zur Verfügung. Die Vergleiche erfolgen pro Start über die beiden Folgeperioden zusammen.

| Weg | Erste Periode von 3.072 | Stabil | Wechsel | Doppelrolle |
|---|---:|---:|---:|---:|
| Lokal | 1.290 | 3.606 | 3.606 | 3.606 |
| Vollkauf mit GT oder GH | 1.338 | 3.784 | 3.442 | 3.731 |
| Freie Vergabe je Fach | 956 | 2.727 | 2.400 | 2.682 |
| Nur aktuelle Bilanz | 1.076 | 2.626 | 2.472 | 2.417 |
| Kumulierte Bilanz | 1.076 | 2.930 | 2.295 | 2.597 |
| Konzentrierte Proben | 1.076 | 2.782 | 2.362 | 2.470 |
| Gleichmäßig und halbe Vorbilanz | 1.076 | 2.886 | 2.400 | 2.570 |

GT und GH sind hier dieselbe starke Kontrolle. Die 20 lokalen Lektionen liefern bereits fünf pro Tätigkeit, oberhalb der GT-Umschaltschwelle. Bei festen Rollen gewinnt der Hauptweg gegen Vollkauf auf 11 Starts und verliert auf 115, bei wechselnden Rollen gegen Lokal auf 6 und 119. Die gemeinsame Vergabe gewinnt gegen freie Wahl bei festen Rollen auf 73 und verliert auf 34. Bei Wechsel steht es trotz gleicher Summe 49 zu 58, bei Doppelbegabung 51 zu 63. Eine feste Zuordnung verschlechtert die Nutzung mehrfach geeigneter Quellen.

Von 1.024 fachlichen Zuständigkeiten in den Folgeperioden trifft der Hauptweg bei festen Rollen 763 und bei Wechsel 403. Die kumulierte Bilanz trifft dort 790 und 294, die rein aktuelle 582 und 510. Das erklärt den Wert dauerhaft gesammelter Beobachtungen in der stabilen Welt und ihre Kosten nach einem Wechsel.

## Seltenes Fach und Fortlernen

Eine zufällig festgelegte Tätigkeit kommt je Periode nur in sechs Dreieraufträgen vor, jede andere in 22. Hinzu kommen pro Tätigkeit sechs gesonderte Einzelanwendungen. Pro Welt stehen in den beiden Folgeperioden jeweils 1.536 seltene Einzel- und 1.536 Dreieraufträge mit seltenem Anteil zur Verfügung.

| Welt | Seltene Einzel gleichmäßig / konzentriert | Dreier mit seltenem Anteil gleichmäßig / konzentriert | Alle Einzel neu / verloren nach Lehre | Alle Dreier neu / verloren nach Lehre |
|---|---:|---:|---:|---:|
| Stabil | 1.166 / 1.162 | 731 / 700 | 436 / 276 | 790 / 451 |
| Wechsel | 1.088 / 1.110 | 596 / 564 | 428 / 283 | 695 / 401 |
| Doppelrolle | 1.119 / 1.105 | 659 / 636 | 424 / 280 | 745 / 434 |

Der Gewinn bei gemeinsamen Aufgaben genügt damit nicht für den Erhalt der einzelnen seltenen Antworten. In der Wechselwelt trifft die faire Wahl die seltene Zuständigkeit zwar 92 statt 85 Mal von 256. Die gewählten Geber behalten aber Anteile früherer Regeln. Die Rollenbezeichnung allein garantiert die konkrete Antwort nicht.

## Nachvollzug und Grenzen

Die vier Käufe pro Einsatz benötigen in den Folgeperioden 66.854, 66.268 und 66.857 Lieferbytes je Welt. Der Vollkauf benötigt 267.804, 265.600 und 267.592. Alle 4.608 separaten Entzüge über die drei Perioden nach Speicherung und Fortlernen stimmen mit dem erneuten Empfang der übrigen Zeilen überein. Das entfernt den direkten Beitrag. Die historische Bewertung bleibt für die nächste Vergabe bestehen.

Die Rohdaten führen getrennte Bitmasken für gleichmäßige und konzentrierte Proben in Fachfolge Wartung, Betrieb, Diagnose, Einsatz und innerhalb jedes Fachs in Geberfolge A bis D. Vierstellige Folgen nennen die Geber 0 bis 3 je Fach. Die Anwendungsmasken folgen GP, zusätzlich zuletzt der Stand des Hauptwegs nach Lehre. Die [Tests](../tests/test_roles11gw.py) prüfen auch ein handgerechnetes Zuteilungsproblem und getrennte Eingaben. Die [unabhängige Nachrechnung](evidence/pt11/selection11gp/verify_gw.py) nutzt Bruchrechnung für die Bewertungen und die unabhängigen Vorstufen. Beide Modi reproduzieren das Archiv.

```bash
export PYTHONPATH=src:scripts:tests
D=docs/evidence/pt11/selection11gp
python -B -W error -m unittest test_roles11gw
python -B -W error scripts/roles11gw.py | cmp "$D/roles11gw.json" -
python -I -S -B -W error "$D/verify_gw.py"
python -I -S -B -O -W error "$D/verify_gw.py"
```

Der Hauptlauf benötigte hier rund 70 Sekunden Prozessorzeit und unter paralleler Last 116 Sekunden Gesamtzeit. Die nächste sinnvolle Gegenprobe wäre eine anhand eigener späterer Folgen gelernte Wahl zwischen älterer und frischer Bilanz mit frei verteilbarem Budget für Direktkäufe und lokalen Unterricht. Die Vierergruppe und die Sensorannahme bleiben Laborvorgaben. Keine Aktivierung und keine Änderung von Population oder Kern.
