# PT11H6 · Darf das private Netz über seine Ausgangsform hinauswachsen?

21. Dezember 2026 · Zusatzplan nach [H5](PT11H_ARCHIVE.md) und [dessen Daten](evidence/pt11/archive11h.json). Eine frische private Initialisierung hilft bei dauerhaft umgekehrten Regeln. Viele alte Stände zur Wahl zu haben kostet im stabilen Fall Treffer. H6 trennt diese Frage von echter zusätzlicher neuronaler Kapazität.

## Architektur und Budget

Der gemeinsame Kern bleibt derselbe. Ein privates Netz darf eine beliebig lange Folge radialer Neuronen an den lokalen Ausgang anschließen. Für einen Punkt x addiert jedes Neuron sein Gewicht multipliziert mit exp(−Abstand²/(2 × Breite²)) zum bisherigen Logit. Am Anfang hat ein neues Neuron Gewicht null und ändert daher keine Antwort. Sein Zentrum wird der bestätigte Übungspunkt mit dem höchsten absoluten Prognosefehler unter den bisher nicht als Zentrum verwendeten Punkten. Unterrichtet wird ausschließlich auf dem aktuellen Block. Die neuen Gewichte lernen je Beispiel simultan mit 0,5 × (Ziel − Prognose) × Aktivierung / max(1, Summe der quadrierten Aktivierungen). Sie sind pro Kopf getrennt.

16 neue Starts 1141–1156, pt11h6-v1. Der Host finanziert hier 40 Runden und je Runde maximal ein zusätzliches Neuron pro Kopf. Es gibt im Baustein keine maximale Breite, keine feste Eingabedimension und keine feste Laufzeit. 40 ist die Versuchsdauer. Weitere Formen, andere Budgets und zusätzliche Kandidaten dürfen angeboten werden. Die Auswahl der Architekturform ist vorgegeben. Der Kopf entscheidet über deren Nutzung.

Je Kopf und Runde fünf unabhängige zulässige Übungsszenen, davon eine ausgefallen, zwei frische Kontrollszenen. Keine Verfälschung und keine zweite Quelle. Alle Verfahren erhalten dieselben Aufgaben. Die erste Lage linear verwendet die ursprünglichen Regeln von H1. In xor gilt für A x × y > 0 und für B y × z > 0. In turn gilt bis einschließlich Runde 16 linear und danach xor. Die Köpfe erhalten keine Situationskennung. Dieselbe Gedächtniswahl wie in H3 auf eigenen Fehlern vor der Übung. Die Experimente verwenden bewusst gleichverteilte zulässige Aufgaben ohne verminderte Variation, um den Nutzen zusätzlicher Kapazität von der Auswahl anderer Übungsaufgaben zu trennen.

## Vergleich

- 0, 1, 2 wie H1. Den Stand behalten oder den bisherigen kleinen Kopf einmal bzw. zweimal mit der bestehenden Lernregel üben. Seine Regel berechnet die Updates im bisherigen Modell, eventuell vorhandene radiale Gewichte bleiben dabei unverändert.
- 3 lässt den kleinen Kopf unverändert und trainiert vorhandene radiale Gewichte einmal.
- 4, 5 erweitern den bisherigen Stand um ein neutrales Neuron mit Breite 0,35 bzw. 0,8 und trainieren die radialen Gewichte einmal. Der kleine Kopf bleibt dabei unverändert.

plain finanziert nur 0 bis 2. limited bietet alle, sperrt aber nur als Kontrolle das Wachstum ab vier Neuronen. open bietet alle Alternativen ohne Breitenlimit. forced erzwingt die Auswahl unter 4 und 5. Kleinster mittlerer quadratischer Fehler auf den aktiven Kontrollpaaren, gerundet auf zwölf Stellen. Gleichstand in der Reihenfolge 1, 0, 2, danach höherer Aufwand in Listenreihenfolge.

## Vorabentscheidung

Unabhängig prüfen, ob open vier Neuronen überschreitet, ob die zusätzlichen Neuronen die Ausgabe beeinflussen und ob der Gewinn auf neuen Aufgaben trägt. Gemeinsame Treffer nach 16, 24 und 40 Runden und Abschlussfehler der Wahrscheinlichkeiten auf denselben 512 getrennten Eingängen je Start. Mehrwert des freien Wachstums bei xor und turn nach Runde 40 nur mit positivem Saldo und mindestens neun von 16 Startsiegen je Lage gegen plain und limited. Gegen forced gesondert vergleichen. In linear den Preis berichten. Auf dem eingefrorenen open-Stand zusätzlich einmal die radialen Beiträge ausblenden und dieselben Aufgaben neu bewerten. Dieser Eingriff ersetzt keinen kontrollierten zweiten Lernverlauf.

Aus open in Runde 18 bei A die erste erhaltene Übungsantwort zurückziehen. Alle davon abhängigen Zentren, Gewichte, Bewertungen und Wahlen ab Stand 16 neu erzeugen. Exakt mit Neutraining vergleichen, B und frühere Zustände schützen. Vertauschte oder nachträglich veränderte private Erweiterungen müssen die gespeicherte Freigabe verlieren. Unveränderte gemeinsame Basis und vier Altfächer. Keine automatische Übernahme, keine Versetzung. H6 schließt PT11H unabhängig vom Ergebnis ab.
