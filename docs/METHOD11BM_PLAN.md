# PT11BM · Lässt sich eine Art zu fragen vererben?

Vorabplan zum eingefrorenen [Adaptive](../src/vibeweights/adaptive11bm.py), SHA-256 mit LF `6099f3323028b492155a9ceec73e63dc0914e7099bc4c9b8fdcc082bf9636aad`. Unabhängig von der parallelen Prüfung. Keine Anpassung an deren Fälle oder Ergebnisse.

**Hypothese.** Nach einer Aufgabe mit einem stabilen Zusammenhang zwischen einem beobachteten Wert und dem Erfolg einer Rückfrage lohnt es sich, im neuen Fach ebenfalls früh verschiedene Bereiche dieses Werts zu unterscheiden. Die sechs Zahlen aus `method()` enthalten nur Präferenzen für globale oder geteilte Zähler mit drei Vergessensraten. Die Zuordnung von Antworten, Grenzwert, Namen, Beispiele, Zähler und Zufallszustand dürfen nicht weitergegeben werden. Gegenhypothesen sind schnelle Anpassung des neutralen Schülers, Überanpassung an ein stabiles Fach und Überlegenheit einer einfachen festen Teilung.

## Population und Budget

32 gepaarte Linien i von 0 bis 31. Je ein Spender übt 192 Fahrten mit bekanntem Tempo aus 2, 6, 14, 18 und den beiden Rückfragen nach Halt und Zeit. Bis 10 ist Halt bevorzugt, darüber Zeit. In 15 % der Fälle sind beide Angaben nötig. Sonst schließt mit 90 % Wahrscheinlichkeit das bevorzugte Feld den Fall, mit 10 % das andere. Fallabschluss nach einem Feld ist durch Zeit oder Halt null möglich. Alle Eingaben bleiben im BC-Bereich.

Danach je Linie ein isolierter Neustart mit ausschließlich sechs Zahlen als Lernzustand. Für jede Bedingung beginnen alle Schüler frisch mit 96 Versandfällen mit Warenwert aus 11, 24, 64, 78 und den möglichen Fragen nach Porto und Freigrenze. Porto null oder bereits erreichte Freigrenze erlaubt einen Abschluss, sonst sind beide Auskünfte nötig. In 15 % sind beide nötig, sonst gilt die gleiche 90/10-Streuung. Vier Bedingungen in fester Reihenfolge j von 0 bis 3.

1. **Primär** bei niedrigem Warenwert bevorzugt Porto, bei hohem Freigrenze.
2. Dieselbe Regel kehrt sich nach 48 Entscheidungen um.
3. Ohne Bezug zum Warenwert wechselt die bevorzugte Frage alle zwölf Fälle.
4. Ohne Bezug zu Wert oder Vergangenheit ist die bevorzugte Frage zufällig.

Fälle aus Python Random mit 61000+i beim Spender und 62000+100j+i im Versand. Separater Zufall für die Wahl mit 63000+i und 64000+100j+i. Alle Schüler einer Bedingung sehen dieselbe Folge und beginnen mit demselben Wahl-Seed. Kein Lernen an hypothetischen Antworten. Eine weitere Frage bei zwei nötigen Angaben ist erzwungen und fließt ausschließlich in die Kosten ein. Stichproben im echten Dialog müssen dieselben Feldwahlen, Updates, vollständigen Zahlen und dieselben Kosten ergeben wie der schnelle Pfad.

## Vergleich und Urteil

Neutrales Adaptive, geerbtes Adaptive, zwischen global und geteilt vertauschte Dreierblöcke. Zusätzlich OutcomePolicy ohne Teilung sowie mit fester Teilung am halben Wertebereich, jeweils kumulativ und mit 0,85, und kumulativ je genauem Wert. Die stärkste einfache Variante wird je Bedingung im Nachhinein aus den fünf unverändert laufenden Verfahren ausgewiesen. Diese Hürde begünstigt die Kontrollen. Alle Verfahren nutzen dieselbe Exploration von zehn Prozent.

Primärmaß sind alle angeforderten Auskünfte pro 96 Fälle. Zusätzlich Differenzen je Linie, 95-%-Intervall der gepaarten Mittelwerte (t mit 31 Freiheitsgraden), Siege, Gleichstände und Kosten der ersten 24 Aufgaben. Die drei anderen Bedingungen sind diagnostisch. Wirkung gegenüber neutral gilt als Hinweis, wenn im primären Vergleich mindestens eine Auskunft je 96 Aufgaben im Mittel gespart wird, die Untergrenze positiv ist und die vertauschte Zuordnung schlechter abschneidet als die ererbte. Für praktischen Mehrwert muss der Mittelwert auch die stärkste einfache Variante schlagen. Keine Aussage über allgemeine Lernfähigkeit.

Mögliche Nullbefunde untersuchen wir anhand der übertragenen Massen, des Anteils verschiedener Fragen und der Anzahl der eingesparten und zusätzlich ausgelösten Zweitfragen. Kontrollieren, dass die ersten beiden Aufgaben vor dem ersten möglichen neuen Schnitt bei allen drei Adaptive-Varianten gleich behandelt werden. Eine Abweichung im Dialog sperrt die Interpretation, bis die Ursache geklärt ist.
