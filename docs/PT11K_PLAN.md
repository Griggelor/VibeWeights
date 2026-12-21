# PT11K · Wann reicht die bisherige Erfahrung für eine Entscheidung?

21. Dezember 2026 · [Ausgangspunkt](PT11J_RESULTS.md) · [Leitlinie](LEARNING_CAPACITY.md)

## Jenseits einer festen Frist

In PT11J spart Open nur 20 von 4.096 möglichen Zusatzschritten ein. Nach einer Umkehr kann auch ein kurzfristig hilfreicher Schritt die Rückkehr erschweren. In K1–5 soll deshalb jeder Kopf selbst die Dauer des rückblickenden Prüfzeitraums und die Stärke der Erkundung wählen. Er kann Änderungen vollständig verwerfen und frühere private Fähigkeiten wieder aktivieren. Eine zweite Reihe soll auf neuen Starts eigene Bewertungsfunktionen und die Dauer der Nachbeobachtung untersuchen.

16 neue PT11A-Starts spaced96, 1401 bis 1416, pt11k-v1. Je Start 32 Runden mit zwei getrennten Köpfen auf den zulässigen Tankständen von PT11G. Stable verwendet 5x−7y+3z > 0 für A und x+y−z > 0 für B. In Temporary kehrt sich die Regel von A während Runde 17 bis 24 um. In Lasting bleibt sie ab Runde 17 umgekehrt. Turn wechselt ab 17 nur für A zu xy > 0. Noise kehrt in den Runden 13 bis 22 jeweils eine zufällige Übungsantwort pro Kopf um. Keine Lagekennung, kein Hinweis auf den Wechselzeitpunkt. Für Temporary und Lasting müssen alle Zustände und Wahlprotokolle bis einschließlich Runde 24 und bei B über den gesamten Verlauf identisch sein. Vorher ist die Dauer der Umkehr unbeobachtbar.

## K1 bis K3 · Beobachtungszeitraum, Veränderung und Erkundung

Pro Kopf und Runde vier Übungsantworten, vier frische Kontrollfälle für die Wahl und zwei erst nach der Wahl aufgedeckte Prüffälle. Die Überraschung ist der Brier-Fehler des aktuellen Kopfes auf den Übungen vor dem Training. Der Kopf entscheidet vor den heutigen Kontrollantworten, wie viele der jüngsten Kontrollrunden einschließlich heute zählen. Zur Verfügung stehen 1, 2, 4 und 8 Runden. Für die Erkundung stehen 0, 0,025 und 0,1 zur Verfügung.

Für jedes Paar aus Dauer und Bonus wird nach der Wahl festgestellt, wie gut sein damaliger Kandidat auf den beiden späteren Fällen war. Jede Alternative wird auf dem tatsächlich erreichten Zustand beurteilt. Ihr eigener hypothetischer Langzeitverlauf bleibt unbekannt. Für die nächste Wahl zählt das bisherige gewichtete Mittel der unabhängigen Fehler mit zwei neutralen Vorerfahrungen zu je 0,25. Gewicht 0,9 hoch Alter geteilt durch (1 + 16 × quadrierte Differenz der Überraschungen). Die letzte abgeschlossene Runde hat Alter null. Der Kopf minimiert diesen Schätzwert plus 0,001 je angeforderter Runde. Gleichstand nach zwölf Dezimalstellen in aufsteigender Reihenfolge von Dauer und Bonus. Anschließend wählt er den kleinsten mittleren Fehler auf dem aktiven Zeitraum abzüglich Bonus geteilt durch die Wurzel aus eins plus Zahl früherer tatsächlicher Wahlen dieses Weges. Bei Gleichstand nach zwölf Stellen gilt die Reihenfolge unten.

Jeder Kopf hält ab der achten abgeschlossenen Runde seinen damaligen eigenen Stand als Referenz. Bei mindestens drei Vierteln falscher Entscheidungen dieser Referenz auf den neuen Kontrollen wird ein Bruch angenommen. Bei höchstens einem Viertel bleibt oder wird der Zustand vertraut. Dazwischen bleibt die bisherige Einschätzung bestehen. Anfangs gilt vertraut. Wechselt die Einschätzung, beginnt der verwendbare Abschnitt neu. Ältere Modelle bleiben erhalten. Die Regel meldet Widerspruch oder Übereinstimmung. Sie kann keine zukünftige Dauer beweisen. Referenzzeitpunkt und Schwellen sind Versuchsvorgaben.

## K4 und K5 · Aussetzen und wiederverwenden

- Keep behält den privaten Stand vollständig bei.
- Learn übt zweimal mit dem bisherigen kleinen Kopf. Radiale Gewichte bleiben erhalten.
- Grow ergänzt ein privates Neuron der Breite 0,35 und trainiert die radialen Beiträge einmal wie in H6.
- Restart übt zweimal mit einem neuen privaten Kopf wie in PT11I.
- Recall nimmt ab der zweiten Runde den auf dem jeweiligen Kontrollzeitraum besten früheren eigenen Stand ohne den aktuellen. Bei Gleichstand zählt der früheste Stand. Der gewählte Stand darf in künftigen Runden weiterlernen.

Alle Vorschläge werden vor der Annahme privat berechnet. Aussetzen spart hier eine Übernahme, keine Kandidatenberechnung. Die Prüfungen aller zwölf Planvarianten dienen dem Lernen über die Wahl und kosten zusätzliche Prognosen ohne zusätzliche Lehrantworten. Die Schutzrechte des Weltbildkerns bleiben unabhängig vom Prüfbudget.

## Vergleich vor der Messung

Adaptive erhält alle Möglichkeiten. One, Four und Eight legen jeweils den rückblickenden Zeitraum fest und lernen den Bonus. Plain verwendet keinen Bonus, Bold immer 0,1. Blind ignoriert nur die erkannten Abschnittsgrenzen. Forced entfernt Keep, Forget entfernt Recall. Ein älterer Stand kann mit dem aktuellen identisch sein. Forced erzwingt deshalb nicht zwingend eine Gewichtsänderung.

512 getrennte gemeinsame Prüfungen pro Start nach Runden 16, 24, 25, 28 und 32, aufgerufen erst nach dem Einfrieren. Vorteil je Lage bedeutet mehr gemeinsame Treffer beider Köpfe am selben Eingang und mindestens neun von 16 Startsiegen. Keine Signifikanzbehauptung. K1 und K3 verlangen nach Runde 32 je Lage einen Vorteil gegenüber allen drei festen Zeiträumen bzw. beiden festen Boni. K2 verlangt bei Temporary und Lasting gegenüber Blind einen Vorteil nach Runde 25 sowie keine negative Gesamtdifferenz nach 32 in beiden Lagen. K4 verlangt bei Stable und Noise gegenüber Forced den Vorteil nach 32. K5 verlangt bei Temporary gegenüber Forget den Vorteil nach 25 und 32. Getrennt berichten wir Fehlalarme, Wiederwahl, auf den späteren Fällen verhinderte und übernommene Verschlechterungen sowie gewonnene und verlorene gemeinsame Antworten. Die Prüfung zur Unterscheidbarkeit ist zwingend.

In Runde 25 bei A in Adaptive getrennt die erste Übungsantwort, die erste Kontrollantwort oder das nachträgliche Prüfpaar entziehen. Fehlende Antworten werden ausgelassen. Bei Entzug des Prüfpaares bleibt eine leere Zeitschicht im Verlauf. Ab Stand 24 neu aufbauen, mit frischem Training exakt vergleichen, B und frühere Zustände schützen. Entzug einer nachträglichen Prüfung darf die laufende Wahl nicht ändern. Vollständigen gemeinsamen Kern und vier alte Fächer mit je 256 Fällen vor und nach jedem Start vergleichen. Keine produktive Übernahme und keine Versetzung.
