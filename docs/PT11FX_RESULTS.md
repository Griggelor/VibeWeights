# PT11FX · Der Preis des Wartens

[Vorabplan](PT11FX_PLAN.md) · [Modell](../src/vibeweights/reserve11fx.py) · [Versuch](../scripts/reserve11fx.py) · [Gewichte](evidence/pt11/demand11fr/forecast.json) · [Daten](evidence/pt11/demand11fr/reserve11fx.json) · [Gegenrechnung](evidence/pt11/demand11fr/verify_fx.py)

**510 von 512 Entscheidungen verwenden sofort das ganze Budget.** Die beiden Rückstellungen entstehen nur durch die Forderung nach exakt gleichem Verbrauch. Sie kosten vier Treffer. Der Nutzen bleibt um 1.590 Punkte hinter FK zurück. Die starre halbe Reserve wird um 1.629 Punkte geschlagen. Kein allgemeiner Vorteil.

Der Kopf lernt aus den 327.680 historischen Nutzungen von FR. Er ordnet die Positionen nach früherer Häufigkeit und summiert die gesamte Nachfrage sowie die nach der möglichen zweiten Wahl verbleibende Nachfrage. Der Abstand der aktuellen Verteilung zur anfänglichen, gemessen als halbe Summe absoluter Differenzen, bestimmt eine von vier gleich breiten Gruppen. Die Zuordnung benutzt nur das sichtbare Präfix. Neue Lehrkontakte, richtige Antworten und Profilkennungen fehlen im Lernpfad. Die gespeicherten 40 Zählwerte benötigen mit Format 253 Byte. Gleiche Häufigkeiten werden nach fester Reihenfolge aufgelöst. Die Nachfrage ist im Labor unabhängig von früheren Käufen. Bei einem Assistenten könnte sich sein Verhalten auf spätere Fragen auswirken.

Die erste Wahl untersucht für jede bezahlbare Ausgabensumme ein bestes Sofortpaket. Für jede Gruppe rechnet sie den besten verbleibenden Kauf an den späteren Verwendungen ab. Nicht alle gleich teuren denkbaren Erstkäufe werden miteinander kombiniert. Die direkte FA/FE-Bewertung bleibt fest. Der Versuch auf Starts 528–559 vergleicht dieselben Welten und Kontrollwege wie FR, ergänzt um sofortige Verwendung der neuen Prognose und Reservierung bis zur Hälfte. Die Zielgröße ist in allen Fällen die vollständige Folge von 640 Nutzungen je Fall. Bei Start 555 im Fall 14 kostet die gemeinsame Wahl weniger als die feste, daher greift der unveränderte FK-Ersatz durch die feste Aufteilung genau einmal.

## Warum bleibt kein Spielraum?

Für eine beliebige festgelegte erste Wahl sei T die über alle Trainingsfolgen summierte Nutzung je Thema und R die noch mögliche Nutzung je Thema und beobachteter Gruppe. Das Verhältnis R/T ist für jede Gruppe durch das jeweils größte Verhältnis über die Themen begrenzt. Bei nichtnegativen Zusatznutzen gilt dieselbe Schranke für jedes zulässige Paket. Dessen über die ganze Zeit gerechneter Wert kann höchstens den besten fest gewählten Restkauf erreichen. Auch wenn man je Gruppe ein anderes Paket wählt, ist der erwartete spätere Nutzen damit begrenzt.

| Gruppe nach Verteilungsabstand | Höchster Anteil R/T |
|---|---:|
| Unter 0,25 | 0,18925 |
| Ab 0,25 bis unter 0,50 | 0,20659 |
| Ab 0,50 bis unter 0,75 | 0,51585 |
| Ab 0,75 | 0,01086 |
| Summe | **0,92256** |

Der [Gegenbeweis zur Überlegenheit des Wartens in dieser Schätzung](../tests/test_guard11fx.py) rechnet mit exakten Brüchen. Er gilt für die erlernten Häufigkeiten, identischen zulässigen Aktionen und nichtnegativen Grenzerträge. Er ist keine allgemeine Aussage über zukünftige Welten, neue Aktionen oder zusätzliche Ressourcen.

In den Ausnahmen 536 und 555, jeweils dritte Position im vierten Lehrverlauf, sind alle nach der Erstausgabe von fünf Einheiten noch bezahlbaren Kontrollen negativ bewertet. FX verschiebt jeweils eine. In 536 hat der Aufschub keine Wirkung, in 555 gehen vier Treffer verloren. Der erste Fünferkauf steht beim [zusätzlichen Verzichtstest](../tests/test_reallocate11fy.py) fest. Darf die letzte Einheit ungenutzt bleiben, kauft die bestehende Auswahl in beiden Fällen nichts mehr. Die starre Gleichheit der Ausgaben ist als experimentelle Kontrolle nützlich, als allgemeine Entwicklungsgrenze ungeeignet.

## Wiederholung mit 2.987 Ausgabeeinheiten je Weg

| Weg | Richtig | Falsch | Offen | Netto | Differenz | Ohne zwei | S / G / N | σ je 640 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| FX variabel | 93.465 | 3.255 | 230.960 | 80.445 | — | — | — | 33,33 |
| FK sofort | 95.559 | 3.381 | 228.740 | 82.035 | −1.590 | −2.036 | 11 / 0 / 21 | 33,31 |
| Gemeinsam | 96.915 | 3.764 | 227.001 | 81.859 | −1.414 | −1.821 | 8 / 0 / 24 | 32,60 |
| Fest geteilt | 95.494 | 3.480 | 228.706 | 81.574 | −1.129 | −1.581 | 15 / 0 / 17 | 33,42 |
| FR sofort | 96.647 | 3.833 | 227.200 | 81.315 | −870 | −1.302 | 13 / 0 / 19 | 34,12 |
| Direkt gestuft | 94.503 | 3.429 | 229.748 | 80.787 | −342 | −616 | 15 / 0 / 17 | 33,07 |
| FR gestuft | 94.568 | 3.488 | 229.624 | 80.616 | −171 | −598 | 14 / 0 / 18 | 33,47 |
| FX sofort | 93.469 | 3.255 | 230.956 | 80.449 | −4 | −4 | 0 / 31 / 1 | 33,33 |
| Zählen mit Frist | 95.182 | 3.803 | 228.695 | 79.970 | 475 | −46 | 16 / 0 / 16 | 34,00 |
| Zählen mit Alarm | 95.456 | 3.908 | 228.316 | 79.824 | 621 | 102 | 17 / 0 / 15 | 34,21 |
| FX halbe Reserve | 92.240 | 3.356 | 232.084 | 78.816 | 1.629 | 1.241 | 26 / 0 / 6 | 33,37 |

Netto entspricht richtigen abzüglich viermal falscher Antworten. Die Differenzen sowie Siege, Gleichstände und Niederlagen beziehen sich auf die erste Zeile gegenüber dem jeweiligen Vergleichsweg. Je Vergleich entfallen bei „ohne zwei“ die beiden günstigsten Startdifferenzen. σ beschreibt die Streuung der 32 Startmittel über jeweils 16 Fälle.

| Weg | Alte Treffer verloren | Selten R / F / O | Ohne Auskunft | Eigenprüfung | Neuunterricht | Späte Einheiten | Geändert | Netto bei 2 / 8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| FX variabel | 6.717 | 8.916 / 482 / 31.714 | 348 | 1.784 | 182 | 2 | 1 | 86.955 / 67.425 |
| FK sofort | 5.362 | 9.068 / 439 / 31.605 | 259 | 1.068 | 394 | 0 | 0 | 88.797 / 68.511 |
| Gemeinsam | 4.627 | 9.191 / 510 / 31.411 | 237 | 628 | 512 | 0 | 0 | 89.387 / 66.803 |
| Fest geteilt | 5.352 | 9.085 / 453 / 31.574 | 244 | 1.024 | 396 | 0 | 0 | 88.534 / 67.654 |
| FR sofort | 5.102 | 9.106 / 487 / 31.519 | 241 | 785 | 565 | 0 | 0 | 88.981 / 65.983 |
| Direkt gestuft | 6.154 | 8.973 / 520 / 31.619 | 304 | 1.373 | 337 | 1.381 | 380 | 87.645 / 67.071 |
| FR gestuft | 6.463 | 8.973 / 516 / 31.623 | 293 | 1.330 | 407 | 1.351 | 377 | 87.592 / 66.664 |
| FX sofort | 6.714 | 8.920 / 482 / 31.710 | 346 | 1.782 | 183 | 0 | 0 | 86.959 / 67.429 |
| Zählen mit Frist | 5.957 | 9.006 / 532 / 31.574 | 254 | 918 | 517 | 1.351 | 181 | 87.576 / 64.758 |
| Zählen mit Alarm | 5.767 | 9.027 / 525 / 31.560 | 238 | 798 | 556 | 1.351 | 78 | 87.640 / 64.192 |
| FX halbe Reserve | 7.596 | 8.878 / 488 / 31.746 | 368 | 2.009 | 135 | 1.436 | 279 | 85.528 / 65.392 |

Selten sind Schlüssel mit höchstens zwei Nutzungen im Fall. R, F und O stehen für richtig, falsch und offen. Alte Treffer beziehen sich auf den unveränderten Anfangsstand. „Geändert“ zählt Fälle mit anderem Kauf als bei unverändert angesetztem Bedarf am zweiten Entscheidungspunkt.

Damit bleibt offen, ob die Vorhersage bei **später neu verfügbaren** Mitteln nützt. [FY](PT11FY_RESULTS.md) trennt diese Frage vom Preis freiwilligen Wartens. Der Projektinitiator gab das Lernziel vor. ChatGPT entwickelte die Schätzung und den Vergleich, ein unabhängiger Prüfer rekonstruierte die Zählungen und die Grenze. Der Kopf lernte die Nutzungsgewichte. Keine Aktivierung oder Änderung an geschützten Daten.
