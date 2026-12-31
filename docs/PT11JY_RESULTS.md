# PT11JY · Welche einzelnen Gewichte helfen?

[Plan](PT11JY_PLAN.md) · [Lernverfahren](../src/vibeweights/utility11jy.py) · [Versuch](../scripts/utility11jy.py) · [Tests](../tests/test_utility11jy.py) · [Messdaten](evidence/pt11/utility11jy/jy.json) · [Auswertung](evidence/pt11/utility11jy/report_jy.py) · [Gegenrechnung](evidence/pt11/utility11jy/verify_jy.py)

**Die gelernte Stärke hilft bei vielen passenden Beiträgen. Das Hauptziel verfehlt sie.** Nach sechs zusätzlichen Lektionen und zehn passenden Zeilen je Quelle gewinnt JY 42 Antworten gegenüber dem eigenen Kopf. Die feste halbe Stärke gewinnt 63. Gegen sie verliert JY in sechs Schulen, gewinnt in einer und spielt einmal unentschieden. Die bekannte Gruppe 7 wurde nach [Korrektur eines Platzhalters](PT11JZ_RESULTS.md) vollständig wiederholt.

## Wirkung in beiden Lernständen

Über acht Schulen mit je zwei Hälften sind es pro Zeile und Phase 3.200 Anwendungen derselben 400 Anfragen. Korrekturen und Schäden beziehen sich auf den Eigenkopf nach der neuen Lehre. Die letzte Spalte zählt ausgewählte Gewichtszeilen mit tatsächlich derselben Zielklasse und alle ausgewählten Zeilen über beide Quellen.

| Passung je Geber | JY vorher | JY danach | Korrekturen | Schäden | Netto danach | Identität richtig / ausgewählt |
|---|---:|---:|---:|---:|---:|---:|
| Eigener Kopf | 2.452 | 2.541 | 0 | 0 | 0 | 0 / 0 |
| Alle 20 | 2.577 | 2.598 | 135 | 78 | +57 | 562 / 562 |
| Zehn | 2.523 | 2.583 | 108 | 66 | +42 | 263 / 331 |
| Zwei | 2.449 | 2.541 | 50 | 50 | 0 | 48 / 160 |
| Eine unter 20 | 2.438 | 2.536 | 36 | 41 | −5 | 23 / 137 |
| Eine allein | 2.458 | 2.550 | 12 | 3 | +9 | 17 / 17 |
| Verwandte fremde | 2.438 | 2.529 | 27 | 39 | −12 | 0 / 114 |
| Entfernte fremde | 2.450 | 2.540 | 0 | 1 | −1 | 0 / 6 |

Der Schutz scheitert nach Revision in vier Schulen mit fremden Heimanliegen und einer mit Banking-Beiträgen. Selbst bei allen 562 korrekt zugeordneten Beiträgen gehen 78 vorher richtige Antworten verloren. Die Zuordnung allein reicht als Bewertung der Nützlichkeit nicht aus.

## Hauptvergleich mit zehn passenden Zeilen

Je Vergleich bedeutet Rest die Differenz JY minus Kontrolle nach Weglassen der zwei besten Schuldifferenzen. Für die Kombination wurden aus den 1.216 tatsächlich beobachteten Paarungen der drei Faltungen 331 aktive Beiträge gewählt. Die Stärken Viertel, Hälfte, einfach und doppelt kommen 95, 91, 88 und 57 Mal vor.

| Vergleich | Treffer | Siege / Niederlagen von JY | Rest |
|---|---:|---:|---:|
| Eigen | 2.541 | 6 / 2 | +24 |
| Viertel | 2.590 | 3 / 4 | −17 |
| Hälfte | 2.604 | 1 / 6 | −23 |
| Einfach JU | 2.597 | 2 / 6 | −21 |
| Doppelt | 2.556 | 7 / 1 | +9 |
| JX mit zwei Hälften | 2.590 | 3 / 4 | −16 |
| JX gegenseitig | 2.585 | 3 / 5 | −14 |
| Schwelle 0,2 | 2.585 | 3 / 5 | −14 |
| Nur konkrete Paarung | 2.586 | 3 / 3 | −9 |
| Nur Gruppenmittel | 2.578 | 2 / 3 | −5 |
| Wahre Zuordnung, einfach | 2.592 | 2 / 5 | −22 |

Bei doppeltem Schadenpreis wählt JY 237 Beiträge mit 78 Korrekturen und 49 Schäden, Saldo −20. Bei vierfachem Preis bleiben 138 Beiträge mit 49 Korrekturen und 26 Schäden, Saldo −55. Schon die feste Viertelstärke hat bei doppeltem Preis einen höheren Saldo von +23. Nach Entfernung von A bleiben bei einfachem Preis 2.565 Treffer. Nach Entfernung beider Quellen ist der Eigenkopf wieder identisch.

## Fehlerbehandlung und Belege

Im [ersten Lauf](https://github.com/Griggelor/VibeWeights/commit/a4e487f62ea9dd84c9c890bd6b8d5ffe583954d0) waren es 2.586 gegen 2.544 lokal und 2.609 bei halber Stärke. Ein synthetischer Gleichstand bei zwei verschiedenen Zeilen änderte beim Vertauschen der Lieferung zwei von acht Kopfeinträgen um bis zu 10.821 Einheiten. Die partielle Optimierung ordnet Geberzeilen jetzt vor der Lösung nach ihrem Inhalt, die ausgewählten Plätze werden zurückübersetzt. Das gilt auch für die Schwelle 0,2. Bei der ursprünglichen Messung veränderte eine Umkehr aller 448 gelieferten Tabellen keinen der 224 gewählten Köpfe. Die Schnittstelle selbst war trotzdem fehlerhaft.

14 Tests, alle sechs Reihenfolgen eines Dreierfalls und 225 zufällige Kontrollmatrizen bestanden. Das korrigierte Archiv von 410.237 Bytes stimmt regulär und mit Optimierung bei geändertem Hashstart überein. Lokale Gesamtläufe 102,932 und 155,751 s unter wechselnder Last. Unabhängige Rekonstruktion ab Originalen in 101,029 s, alle 448 Tabellen und 224 Fälle. Der Prüfer erkannte 14 manipulierte Archivfelder und das alte Archiv. Die ausgewählten, einseitig entzogenen und lokalen Köpfe liefen zusätzlich in einem Prozess ohne VibeWeights-Import. Zeitmessungen sind keine Beschleunigungsaussage.

[Weiter zu KD](PT11KD_RESULTS.md). JY muss für die Schätzung drei zusätzliche Unterrichte anlegen. KD lernt die Wirkung aus früheren Eingriffen an anderen Aufgaben und benötigt diese Faltungen am neuen Ort nur für den Vergleich mit JY.
