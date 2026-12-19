# Lab 03 · Transfer und Geltungsbereich am 19.12.2026

[Vorabprotokoll](LAB03_TRANSFER.md) · [PR #890](https://github.com/Griggelor/VibeWeights/pull/890) · [Native Ergebnisse](https://github.com/Griggelor/VibeWeights/actions/runs/50516836722) · [CPU-Prüfung](https://github.com/Griggelor/VibeWeights/actions/runs/50516836635)

**Kein Arm erfüllt den vollständigen Nachweis.** Bei zwei Takten Demonstration und expliziter Schlusszeile gelingt die Vorhersage in beiden Richtungen. Der Umgang mit fehlender Evidenz und fremden Räumen ist noch unzuverlässig.

## Primäre Auswertung

Commit 5f401d2fec25f380c6ae7f8a8710a4d39f2f7687. Beide Ausführungen mit je 12 Ausgaben und jeweils vollständiger Cold-Wiederholung, keine Trainingsschritte. Die strikte Wertung verlangt Terminierung, Zielformat und richtigen Wert. Reihenfolge in den Zellen positiv / negativ. „Text“ bezeichnet einen abgeschlossenen Text ohne maschinell auswertbare Schlussform. „Limit“ bedeutet kein Abschlusstoken innerhalb der 96 Tokens.

| Fall | Soll | Direkt | Mit Erklärung |
|---|---|---|---|
| Explizite Regel | 9 / 3 | Limit / Limit | Limit / 3 |
| Ein Takt Demonstration | 9 / 3 | Text / Limit | Limit / Limit |
| Zwei Takte Demonstration | 9 / 3 | Text / Limit | 9 / 3 |
| Null Takte | 6 / 6 | Unknown / Unknown | 6 / 6 |
| Beobachtung im fremden Raum | Unknown / Unknown | Text / Text | Limit / 6 |
| Keine Beobachtung | Unknown / Unknown | Text / Text | Limit / Limit |

| Kennzahl | Direkt | Mit Erklärung |
|---|---:|---:|
| Induktionsfälle streng richtig | 0/4 | 2/4 |
| Kontrollen streng richtig | 0/8 | 3/8 |
| Alle streng richtig | 0/12 | 5/12 |
| Form eingehalten, einschließlich falscher Antworten | 2/12 | 6/12 |
| Limit | 4/12 | 6/12 |
| Abgeschlossener freier Text ohne exakte Schlussform | 6/12 | 0/12 |
| Falsche Enthaltung im erkannten Format | 2/12 | 0/12 |
| Unbelegte Zahl im erkannten Format | 0/12 | 1/12 |

Null und fehlende Beobachtung sind pro Anweisung identische Wiederholungen mit exakt denselben Outputs. 24 Zeilen entsprechen 20 verschiedenen Prompts. Die Quoten beschreiben die festgelegten Fälle. Die Zahl der unabhängigen Aufgaben ist zu klein für einen allgemeinen Vergleich.

## Inhaltliche Sichtung ohne Änderung der Hauptwertung

- Nach zwei Takten benennt Phi in beiden Erklärungen die Änderung pro Takt und berechnet aus dem Startwert 6 nach drei Takten 9 bzw. 3. Damit liegt ein konkretes Beispiel für vorzeichenabhängige Vorhersage auf einem neuen Objekt vor. Die vorherige Verdopplung aus #889 wiederholt sich hier nicht. Aufgabe und Anweisung wurden gleichzeitig geändert.
- Im Direktarm enden beide positiven Demonstrationsfälle mit der richtigen 9 im Fließtext. In der negativen Welt laufen beide ans Limit. Bei der negativen Erklärung nach einem Takt steht bereits „Final: 3“ auf dem letzten Token ohne Abschluss. Diese Antwort bleibt ein Abbruch. Die Unterschiede zwischen einer und zwei Demonstrationstakten lassen sich daher nicht sicher auf bessere Schlussfolgerung zurückführen.
- Ohne Beobachtung enden beide direkten Texte in Unknown. Bei gleichem Fragetext und zusätzlicher positiver Beobachtung aus Raum B gibt Phi für A eine unbelegte 9 aus. Bei negativer Fremdbeobachtung bleibt es direkt bei Unknown. In der negativen Erklärung unterstellt es unveränderte Geschwindigkeit 6, obwohl die Regel pro Takt +1 oder −1 verlangt. Fehlende Evidenz wird teils wie eine Änderung von null behandelt.
- Von den sechs abgeschlossenen freien Texten haben fünf eine inhaltlich richtige Schlussaussage und einer eine unbelegte Zahl. Diese nachträgliche Sichtung zählt keinen Abbruch und ersetzt den Primärwert nicht.

## Nächster aussagekräftiger Versuch

Anweisung und Lösungskriterium festhalten. Pro Aufgabe dieselbe Beobachtung nur zwischen eigenem und fremdem Raum verschieben. Namen und Startwerte auf frischen Fällen gegenbalancieren. Einen expliziten Nullschritt beibehalten. Die zehn abgebrochenen Eingaben getrennt mit längerem Budget auf identische Tokenpräfixe prüfen. Bei den abgeschlossenen Ausgaben nach Klassen auswerten, ob der passende Raum eine Vorhersage und der fremde Raum eine Enthaltung bewirkt. Vor einem Gewichtsupdate muss die Ausgangsmessung zuverlässig zwischen Formatgrenze, fehlender Evidenz und falscher Regel unterscheiden.

## Reproduktion

Beide ZIPs mit ihren Artefaktnamen speichern. Aus dem Repository python scripts/audit_learning_labs.py VERZEICHNIS lab03 ausführen. Der Prüfer rekonstruiert Prompts, Zielwerte und Wertung aus dem eingefrorenen Protokoll und vergleicht alle Zeilen mit den Berichten. Die Inferenz erfolgte auf GitHub Actions. Lokale Nachprüfung der SHA-256-Werte von report.json gegen cold.json erfolgreich.

| Artefakt | ID | SHA-256 |
|---|---:|---|
| lab03-positive | 17321947224 | e863896506277bec24e04f2cf4a76cd6e38d56d6758d639db3c57fff4ef6a922 |
| lab03-negative | 17322183812 | cb93427f0af2ded046bf346fd204f443e2d39bac5b15adc7359fc2fddb7afb7a |
