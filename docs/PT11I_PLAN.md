# PT11I · Wie lernt ein Kopf, welchen Weg er als Nächstes einschlägt?

21. Dezember 2026 · [Ausgang](PT11H_RESULTS.md) · [Leitlinie](LEARNING_CAPACITY.md)

## Vorabplan I1 bis I6

16 neue PT11A-Starts spaced96, 1201 bis 1216, pt11i-v1. Jeder Kopf entscheidet privat. Der Host kennt die Lage und kontrolliert Unterricht, Belege und Rechte. Von der Wahl getrennt bleiben die Befugnisse am Weltbildkern. Die vier alten Fächer werden vor und nach dem gesamten Start mit je 256 Fällen kontrolliert. Der vollständige gemeinsame Stand muss identisch bleiben.

Jede Lage dauert 32 Runden. A lernt 5x−7y+3z > 0 und B lernt x+y−z > 0 auf den zulässigen Tankständen von PT11G. Stable bleibt linear. Split reduziert beim Ziehen nur für A die Variation in z und für B die in y auf ein Zehntel. Return kehrt die Regel von A während Runde 17 bis 24 um. Xor verwendet die Regeln xy > 0 und yz > 0. Noise kehrt je Kopf in Runde 13 bis 22 jeweils eine zufällige Übungsantwort um. Kontrollen bleiben sauber.

Pro Runde und Kopf 16 eigene Eingänge. Vier lokale Übungen plus eine weitere Bestätigung, zwei frische Kontrollfälle für die Wahl und zwei erst **nach** der Wahl aufgedeckte Fälle zur späteren Korrektur. Das kostet 288 Antworten pro Kopf, auch wenn eine Kontrolle einen Teil ignoriert. Für die Wahl zählen bis zu vier neueste Kontrollpaare einschließlich des heutigen. Die unabhängigen Nachprüfungen gelangen weder in dieses Fenster noch in die Gewichte. Alle Verfahren erhalten gekoppelte Zufallsfolgen. Die getrennte Abschlussprüfung wird erst nach dem Einfrieren aufgerufen.

1. Learn übt zweimal mit dem bisherigen privaten Kopf nach PT11D und behält seine radialen Gewichte.
2. Recall nimmt den auf dem Wahlfenster besten eigenen älteren Zustand samt Identität und Zusatzneuronen. Jeder frühere Stand bleibt erreichbar. Der aktuelle Stand selbst ist ausgenommen. Bei Gleichstand zählt das früheste Auftreten.
3. Grow setzt wie H6 ein neutrales Neuron am überraschendsten freien Zentrum an, trainiert die radialen Gewichte und bietet die bessere der Breiten 0,35 und 0,8 an.
4. Spawn initialisiert einen eigenständigen privaten Kopf mit neuer Identität, vier zufälligen Gewichten in [−0,3, 0,3], Nullbias, Nullversatz und ohne Zusatzneuronen. Er übt zweimal. Übernommene Köpfe bleiben über ihr Archiv weiter trainierbar. Der Elternstand bleibt erhalten.
5. Peer fragt bei zu wenig Variation nach einem Beispiel der schwächsten Achse. Maß ist das kleinste mittlere Koordinatenquadrat unter 0,12. Der Partner nennt den stärksten Ausschlag aus seinen 16 Beobachtungen. Die Lehrquelle des Empfängers bewertet den Punkt. Ohne Bedarf ersetzt Extra ihn durch die fünfte eigene Beobachtung. Die Übung mit dieser zusätzlichen Bestätigung steht in Konkurrenz zu allen anderen Vorschlägen.
6. Wait behält den Stand und sammelt die vier eigenen bestätigten Beispiele. Diese stehen vor den nächsten vier im nächsten Trainingsblock. Recall lässt die Warteschlange stehen. Jeder übernommene Trainingsschritt verbraucht sie.

## Lernen über die eigene Wahl

Für jeden aktuell angebotenen Weg mittlerer quadratischer Wahrscheinlichkeitsfehler (Brier) auf dem Wahlfenster. Dazu kommt der bisher beobachtete Unterschied Nachprüfung minus Wahlfehler desselben Weges bei diesem Kopf. Gewichte 1, 0,8, 0,8² usw. rückwärts über alle abgeschlossenen Runden, vier neutrale Beobachtungen im Nenner. Neue Wege dürfen sofort ohne Korrektur teilnehmen. Kleinster Wert, bei Gleichstand nach Rundung auf zwölf Stellen die Reihenfolge oben. Auch die verworfenen Alternativen werden mit demselben frischen Paar nachgeprüft. Nur so ist ihre Fehlereinschätzung direkt beobachtbar. Dieser Aufwand wird ausgewiesen.

Learned gegen Raw ohne Korrektur, Local mit eigenem Zusatzbeispiel, Discard ohne Sammeln beim Abwarten, Plain nur mit Learn, Grow, Wait sowie Practice mit ausschließlich Learn. Außerdem jeweils genau Learn, Recall, Grow oder Spawn entfernen. Das Entfernen von Learn lässt die Übung mit fünftem Beispiel zu. Gleiche Anzahl Lehrantworten bedeutet keine gleiche Rechenzeit. Erfahrungen werden beim jeweiligen Verfahren neu erzeugt.

## Bewertung vor der Messung

Je Start dieselben 512 separaten Eingänge für die Stände nach 16, 24 und 32 Runden. Hauptmaß gemeinsame richtige Antworten auf demselben Eingang nach 32 Runden. Je Lage und Vergleich gilt ein Vorteil bei positivem Saldo und mindestens neun von 16 Startsiegen. Allgemeiner Vorteil der Korrektur nur gegen Raw in allen fünf Lagen, der gesamten Wahl gegen Plain und Practice ebenfalls in allen fünf. Hilfe speziell gegen Local in Split, Rückkehr gegen Weglassen von Recall in Return, Wachstum gegen Weglassen von Grow in Xor. Alle weiteren Ergebnisse einschließlich der Zwischenstände sind beschreibend. Kein Signifikanztest. Kosten, Verwendung und Wirkungen auf spätere Fehler getrennt berichten.

Zwei getrennte Widerrufe beim Hauptverfahren in Runde 18 bei A. Einmal entfällt die erste Übungsantwort, einmal das spätere Prüfpaar. Ab Stand 16 alles Betroffene neu berechnen und auf exakte Gleichheit mit frischem Training prüfen. Frühere Entscheidungen und B müssen unverändert sein, bei späterem Entzug auch die Wahl derselben Runde. Vertauschte Rollen, veränderte Basis, unvollständiges Archiv und alte Freigaben müssen abgewiesen werden. Keine automatische Übernahme oder Versetzung. Eine separate Reihe auf frischen Starts soll das Erzeugen zusätzlicher Lernwege prüfen.
