# PT11L7 · Wie viel Einfluss verdient die eigene Korrektur?

21. Dezember 2026 · Zusatzversuch nach den ersten Ergebnissen von [L1–4](PT11L_PLAN.md). Die Reihen L5 und L6 sind separat geplant.

In allen vier Lagen von L1–4 lag Trust am Ende hinter Direct. Am identischen Stand änderte die Vertrauenskorrektur bei 1.085 von 3.840 abgeschlossenen Entscheidungen den gewählten Weg gegenüber der direkten Auswahl. 917 dieser Änderungen ersetzten einen aktuellen Kandidaten durch Recall. Der spätere Fehler war unter diesen 917 Angeboten 303 Mal geringer und 473 Mal höher. Die ursprüngliche Regel gibt der gelernten Korrektur immer das Gewicht eins. Wir prüfen, ob der Kopf diesen Einfluss aus eigenen früheren Fehlprognosen lernen kann.

16 weitere PT11A-Starts 1561–1576, pt11l7-v1. Material, Angebote, spätere Messungen, Schutzprüfungen und alle drei Widerrufe wie bei Trust. Für jede abgeschlossene Empfehlung außer Raw bildet der Kopf zwei Differenzen zu Raw. Die erste Größe c ist die **damals vor der Wahl** erwartete Differenz der Korrekturen. Die zweite Größe d ist die später eingetretene Differenz der Korrekturen, also der tatsächlich gemessenen Abweichungen zwischen gereiftem Fehler und ursprünglichem Kontrollfehler. Beide beziehen sich auf das eingefrorene Angebot der Quellrunde.

Zum Zeitpunkt einer neuen Wahl berechnet der Kopf die Gewichte w nach Kontext und Alter wie in L1–4. Über alle abgeschlossenen Vergleiche lautet der Faktor Summe(w × c × d) geteilt durch (0,01 + Summe(w × c²)). Die Konstante 0,01 ist eine vorgegebene Regularisierung gegen starke Ausschläge bei wenig Evidenz. Ohne Evidenz gilt null. Fehlende Urteile bleiben leere Zeitschichten. Der Faktor multipliziert die gegenwärtige Vertrauenskorrektur jedes Ratgebers. Ein negativer Faktor kann einen wiederholt irreführenden Zusammenhang umkehren.

- Scale lernt den Faktor ohne feste Unter- oder Obergrenze.
- Bounded lernt denselben Faktor, beschränkt seine Anwendung aber auf das Intervall von null bis eins.
- Trust verwendet den bisherigen festen Faktor eins.
- Direct vergleicht Raw und Memory direkt nach Kontrollfehler.

Jeden Vergleich mit Scale separat ausweisen. Ein Vorteil verlangt jeweils mehr gemeinsame Treffer und mindestens neun Startsiege in jeder Lage nach Runde 32. Zusätzlich Faktoren unter null und über eins, Wahländerungen gegenüber der direkten Auswahl am selben Stand sowie deren tatsächlich gemessene Folgen berichten. Alle Diagnosen früherer Reihen um den identischen Vergleich am selben Stand ergänzen. Unterschiede zwischen eigens trainierten Verläufen und einer einzelnen geänderten Entscheidung getrennt behandeln.


## Berichtigung der Ausgangszahl

Die [erste Fassung](https://github.com/Griggelor/VibeWeights/commit/8efa4e6c5c52b71ef0e791aa649f77b43adeff74) enthielt einen Additionsfehler. In der nichtlinearen Lage waren 71 der Wechsel zu Recall und 88 sämtlicher abweichender Wahlen besser. Für die Teilmenge der 917 Wechsel zu Recall zählen 84 + 75 + 73 + 71 = 303. Die ursprüngliche Fassung nannte 320. Das betrifft die Diagnose von L1–4. Plan, Auswertungskriterien und Daten von L7 bleiben unverändert.
