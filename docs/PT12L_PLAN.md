# PT12L und M · Prüfen vor dem Ersetzen

1. Januar 2027 · Ausgang [PT12M2](PT12M2_BLOCK_SELECTION.md). Lokaler Versuchsplan vor dem neuen Messlauf, zusammen mit den Ergebnissen versioniert.

## Ausgang und Entscheidung

Im bisherigen Konsolenpfad setzt die letzte Vermutung immer C. Bei Addition der letzten drei Stellen bleibt mit Seed 0 nach 21 Fragen genau die gewöhnliche Addition übrig. Bei 12050 und 99 liefert sie 12149 statt 149. Bei Multiplikation bleiben sechs Kandidaten, deren Anführer bei diesem Beispiel keine Antwort liefert. Auch er würde eingetragen.

PT12L soll die bestehende Auswahl unter gleichen Lernbedingungen ergänzen. Ein Elternstand bleibt erhalten, solange kein eindeutiger Kandidat vorliegt oder eine unabhängige binäre Kontrolle scheitert. Die Kontrolle stellt neue Aufgaben anderer Längen und darf weder nachtrainieren noch das Abschlusszeugnis verwenden. Bei einer zuverlässigen Kontrolle sollen die getesteten falschen Übernahmen verschwinden und die bestätigten richtigen Regeln bleiben. Eine falsche Kontrolle darf die Lernquote senken. Ein systematisch irreführender Prüfer oder nicht abgedeckte Grenzen können dennoch täuschen.

## Versuch

- Zehn gepaarte Startwerte für richtige Lehre, ein falsches erstes Urteil, Wechsel zwischen Lehre und Kontrolle, dreistellige Begrenzung, Multiplikation, eine falsche Kontrollantwort und knappes Budget. Zusätzlich eine Regel mit späterer Grenze als negative Reichweitenkontrolle. Gegen die letzte Vermutung, Eindeutigkeit allein und Eindeutigkeit mit Kontrolle vergleichen. Kontrollaufwand und zurückbehaltene richtige Vorschläge separat zeigen. Keine Güte aus einer Enthaltung ableiten.
- Alle 30 bisherigen Acht-Beispiel-Stände aus drei Qwen3-Archiven, zwei Aufgaben und fünf Teilstichproben nachprüfen. Die 192 Aufgaben aus PT12K werden weder zur Kontrolle noch als Unterricht verwendet.
- PT12M soll aus ganzen Beispielen eigene Verknüpfungen innerhalb bereitgestellter Operatoren suchen. Mindestens Produkt, Quadrat plus zweiter Operand, Abstand und lineare Kombination getrennt prüfen. Gegen direkte affine Anpassung und PT12I-Zelle antreten, ganze Antworten der Wirte zusätzlich getrennt messen. Ohne Zugriff auf Referenzoperationen lernen. Nur nach Neuladen und bei vollständiger Übereinstimmung auf neuen Eingaben als vollständig gelöst zählen. Suchaufwand ausweisen. Keine Annahme allgemeiner Denkfähigkeit.
- Das Ergebnis ist ein isoliertes Labor. Die offenen Fragen zu realen Blöcken, Teilung und Entzug bleiben separate Nachweise.

## Zusätzliche Hypothese für fehlerhafte Lehre

Für 3a+b enthalten ganze Qwen-Antworten nur 4 bis 19 exakte Treffer unter 96 Aufgaben. Eine einzige falsche Antwort verhindert einen exakten Ausdruck. Vor Auswertung der neuen Suche deshalb zusätzlich alle Antworten nur als Priorität für vermutete Ausdrücke verwenden. Die Suche erhält keine Information darüber, welche Antworten stimmen. Die bisherige Ja/Nein-Lehre mit bis zu acht Rückfragen und danach bis zu acht getrennten Bestätigungen bleibt externe Hilfe. Die festen und adaptiven Verfahren sehen dieselben Eingaben je Start. Dieselben Rechenbausteine auch ohne Wirtsantworten sowie mit zyklisch verschobenen Antworten messen. Die adaptive Auswahl lohnt nur, wenn sie bei gleichem Budget gegenüber festem Plan zuverlässig gewinnt. Der separate Erfolg ohne Bestätigungen ist entscheidend für die Aussage zur Wirtsleistung. Keine Auswahl nach Abschlussprüfung.

## Kostenprüfung nach dem ersten M-Lauf

Volle Trennsuche nutzte für B über eine Million Tabelleneinträge bei 15 Erfolgen, feste Fragen rund 16.000 bei 14 Erfolgen. Explorative Alternative unter gleichem Budget von acht Lehrbits und acht Prüfantworten. Den jeweils am besten gestützten Kandidaten mit einer Frage prüfen, auf die möglichst wenige Alternativen genauso antworten. Höchstens vier informative Eingaben zur Wahl betrachten. Vor einem Urteil nur eine Vermutung pro Eingabe. Neue Reihenfolgen mit 8/16/32/96 tatsächlichen Archivantworten, drei Wirte, fünf gemeinsame Seeds pro Operation. Gegen feste und vollständige Trennsuche sowie ohne Antwortpriorität. Zahl der betrachteten Einträge bezieht sich allein auf die Fragenauswahl. Verfügbarkeit der Kandidaten, Tabellenaufbau und unabhängige Prüfung separat betrachten.
