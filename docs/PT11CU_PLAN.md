# PT11CU · Auswahl aus 40 R2-MLPs vor der Messung

## Frage und Daten

Kann ein eigener Auswahlkopf pro **vorgegebenem** Thema aus 40 getrennten
R2-MLPs mehr Nutzen ziehen als aus der Einbettung allein? Die 24 Prüfwörter
aus [PT11CS](PT11CS_PLAN.md) sind bereits bekannt. Damals erzielten die
Einbettung 18, der erste MLP 16 und sein Residualpfad 17 Treffer. Diese
Wörter dienen nur der Wiederholungsprüfung. Ein anderer Bearbeiter legt
die primäre Prüfgruppe unabhängig in `scripts/holdout11cv.py` als `FRESH`
fest. Es sind je Thema und Pol vier neue englische Kleinwörter, insgesamt
32. Kein Wort darf mehrfach oder in einer anderen Gruppe vorkommen.

Für die Auswahl und für die endgültigen Köpfe werden ausschließlich die
32 Fit-Wörter in der Reihenfolge von PT11CS verwendet. Das sind je vier
Beispiele pro Pol für temperature, speed, size und volume. Auch die
Vergleiche erhalten exakt dieses Wortbudget.

## Festgelegter Ablauf

1. Alle 88 verschiedenen Wörter einmal alphabetisch einbetten. Transformationen
   erhalten weder Wortlisten noch Themen, Klassen oder Gruppenzuordnungen.
   Jeder der 40 eingefrorenen MLPs verarbeitet einmal dieselben auf RMS 1
   gebrachten FP32-Einbettungen als unabhängige Zeilen. Null bleibt null.
   Es gibt keine Verkettung und keine Attention. Die 81 Kandidaten sind
   Einbettung, MLP(x) und x + MLP(x) je Schicht. Aktivierungen aus dem
   ursprünglichen Schichtkontext stehen nicht zur Verfügung.
2. Pro Kandidat und Thema vier Folds bilden. Fold j lässt jeweils das
   j-te positive und negative Fit-Wort aus. Aus den je drei übrigen
   L2-normalisierten Vektoren beider Pole zwei normierte Mittelwerte
   berechnen. Die größere Kosinusähnlichkeit entscheidet auf den zwei
   ausgelassenen Wörtern. Nullvektoren tragen null bei. Bei einer absoluten
   Differenz bis 1e-10 enthält sich der Kopf. Ein Treffer zählt einen
   Punkt, eine Enthaltung einen halben Punkt, ein Fehler null.
3. Pro Thema die höchste Punktzahl über acht ausgelassene Wörter wählen.
   Bei gleichem Bestwert hat die Einbettung Vorrang. Danach gelten
   aufsteigende Schichtnummer und MLP vor Residuum, unabhängig von der
   tatsächlichen Reihenfolge des Iterators. Die Zahl der gleich guten
   Kandidaten wird mitberichtet. Die Auswahlfunktion bekommt ausschließlich
   die Kreuzvalidierungswerte.
4. Mit allen acht Fit-Wörtern pro Thema endgültige Köpfe bilden. Beide
   Prüfgruppen getrennt mit der festen Wahl auswerten. Als weiterer,
   vorab festgelegter Vergleich stimmt jeder der 81 Köpfe einmal mit
   +1, −1 oder 0. Das Vorzeichen der Summe entscheidet. Diese Stimmen
   sind korreliert. Weitere feste Kontrollen sind Wortidentität und
   Zeichen-Bi- und Trigramme mit Wortgrenzen wie in PT11CS.
5. Die **primäre Gegenüberstellung** ist Wahlkopf gegenüber Einbettung auf
   den 32 neuen Wörtern. Mehr Punkte sind ein positives exploratives Signal.
   Zusätzlich werden Treffer, Enthaltungen, Treffer je Thema und paarweise
   Verbesserungen und Verschlechterungen berichtet. Die gemeinsame Stimme
   wird separat bewertet. Die Punktreihen aller Kandidaten dienen ausschließlich
   der Diagnose. Ein nachträglich bester Kandidat ist kein Auswahlnachweis.

## Ergebnisformat und Grenzen

`bank11cu.run(embed, layers, fresh)` erwartet den Wortencoder und einen
einmalig konsumierbaren Iterator von Paaren aus Schichtnummer und zeilenweise
arbeitender Transformation. Fehlende, doppelte oder ungültige Schichten und
nicht endliche Werte brechen die Studie ab. Die Kandidatenreihenfolge in
`points` ist Einbettung, M00, R00, M01, R01, …, M39, R39. M steht für den
MLP, R für die Summe mit dem RMS-normalisierten Eingang. `known` und
`fresh` sind getrennte Prüfungen mit 24 und 32 Wörtern. Die Felder
`better` und `worse` zählen Wörter mit höherem bzw. niedrigerem Einzelwert
als bei der Einbettung. Es gibt keine Nachwahl anhand dieser Messungen.

Bei 81 Kandidaten und nur acht Fit-Wörtern je Thema ist eine zufällig hohe
Kreuzvalidierung plausibel. Das Ergebnis gilt für diese Wortprobe. Es
belegt weder eine allgemeine Sprach- oder Logikfähigkeit noch die reale
Leistung einer vollständigen Qwen-Schicht oder eine produktive Aktivierung.
