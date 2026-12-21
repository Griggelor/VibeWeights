# PT11L · Wann bewährt sich die eigene Empfehlung?

21. Dezember 2026 · [Ausgangspunkt PT11K](PT11K_RESULTS.md) · [Leitlinie](LEARNING_CAPACITY.md)

In PT11K gewinnt das Archiv bei der Rückkehr zur vertrauten Regel sofort 1.489 gemeinsame Treffer. Bei bleibender Umkehr fehlen am Ende 260. Der eigene Bewerter verliert in allen vier Lagen gegen die ursprüngliche Bewertung. Wir prüfen, ob der Kopf aus dem Unterschied zwischen erwarteten und später beobachteten Fehlern lernen kann, in welchem Kontext er welcher Empfehlung vertrauen sollte. Alle folgenden Reihen werden vor der ersten Messung festgelegt.

## Gemeinsamer Versuch

Je Reihe 16 frische PT11A-Starts aus spaced96. Die vier Lagen von K7 laufen jeweils 32 Runden. A löst die lineare Aufgabe, in Temporary und Lasting kehrt sich das Ergebnis ab 17 um. Nur in Temporary kehrt die ursprüngliche Regel ab 25 zurück. In Turn wechselt A ab 17 zur nichtlinearen Regel. In Stable bleibt sie bestehen. B behält seine Aufgabe immer. Kein Kopf erhält eine Kennung der Lage. Die Umkehrungen müssen in jeder Variante bis einschließlich Runde 24 und bei B über alle Runden identische Zustände und Wahlprotokolle ergeben.

Vier Übungsantworten, vier frische Kontrollantworten und zwei erst nach der Wahl gezeigte Prüffälle je Kopf und Runde. L5 hat einen zusätzlichen Fragenpool. Wie in All aus K7 zählen alle verfügbaren Kontrollfälle seit der letzten erkannten Abschnittsgrenze. Referenz ist der private Stand aus Runde acht. Widersprechen ihm mindestens drei Viertel der neuen Kontrollfälle, gilt der Abschnitt als fremd, bei höchstens einem Viertel als vertraut. Ein Wechsel der Einschätzung beginnt einen Abschnitt. Die früheren Fähigkeiten bleiben verfügbar.

Die vier aktuellen Wege sind Beibehalten, zweifaches Üben, Wachstum mit einem radialen Neuron und Neustart. Raw empfiehlt den kleinsten mittleren Kontrollfehler dieser vier Möglichkeiten. Memory empfiehlt ab Runde zwei den nach demselben Maß besten früheren eigenen Stand außer dem aktuellen, bei Gleichstand den frühesten. Judge wählt anhand der privaten radialen Korrektur aus K6 unter allen verfügbaren Wegen einschließlich dieses Archivangebots. Eingaben sind Abschnittsfehler, heutiger Kontrollfehler, Überraschung vor dem Üben, Widerspruchszustand, bisherige Wahlzahl des Weges geteilt durch Rundennummer sowie Indikatoren für Beibehalten und Archiv. Für Rangvergleiche auf zwölf Dezimalstellen runden. Reihenfolge bei Gleichstand wie genannt.

## L1 bis L4 · Erinnerung, Bewerter, abgelehnte Empfehlungen und Rückkehr

Starts 1501–1516, pt11l-v1. Für jede Wahl werden alle damaligen Kandidaten eingefroren und auf drei aufeinanderfolgenden Prüfpaaren einschließlich der Quellrunde beurteilt. Der mittlere Brier-Fehler bildet bei Fälligkeit das Lernziel des Bewerters für jeden Kandidaten. Für jede Methode wird die Differenz aus dem späteren Fehler des damals empfohlenen Kandidaten und seinem ursprünglichen Abschnittsfehler gespeichert. Die Korrektur des Ratgebers lernt aus den Folgen seiner eigenen Empfehlungen. Die drei Paare messen ein eingefrorenes Angebot. Sie liefern keine Kenntnis des gesamten hypothetischen Folgeverlaufs.

Kontext aus Überraschung, Widerspruchszustand und den Fehlern des aktuellen Standes auf Abschnitt und neuem Kontrollpanel. Gewicht je abgeschlossenem Urteil gleich 0,95 hoch Alter geteilt durch eins plus 16 mal quadrierte euklidische Kontextdistanz. Das jüngste Urteil hat Alter null. Zur Summe der Gewichte kommen zwei neutrale Beobachtungen mit Korrektur null. Fehlt ein Prüfpaar, entfallen alle davon abhängigen Urteile. Die Zeitschicht bleibt erhalten. Die nächste Wahl minimiert den Abschnittsfehler des jeweils empfohlenen Kandidaten plus die gelernte mittlere Korrektur des jeweiligen Ratgebers. Frühere Fehler führen bei Trust zu keiner dauerhaften Sperre.

- Trust verwendet alle Ratgeber und alle fälligen Urteile.
- Flat verrechnet bei Memory die Korrektur von Raw. Forget entfernt den Archivkandidaten auch aus dem Bewerter.
- Off entfernt Judge aus der Auswahl. Only folgt immer Judge.
- Accepted korrigiert nur die Zuverlässigkeit des gewählten Ratgebers. Der zugrunde liegende Bewerter lernt in beiden Varianten aus allen fälligen Kandidaten.
- Lock schließt einen Ratgeber nach drei unmittelbar aufeinanderfolgenden höheren Fehlern seiner gereiften Empfehlung gegenüber Raw dauerhaft aus der Auswahl aus. Gleichstand oder Lücke unterbricht die Serie. Seine Empfehlungen bleiben messbar.
- Instant verwendet ein einziges Prüfpaar für beide Lernprozesse. Direct wählt den geringsten Abschnittsfehler zwischen Raw und Memory ohne Zuverlässigkeitskorrektur.

L1 verlangt Vorteil gegen Flat und Forget in beiden Umkehrungen nach 32, L2 gegen Off und Only in allen vier Lagen, L3 gegen Accepted und Instant und L4 gegen Lock jeweils in allen vier Lagen. Direct ist der zusätzliche Gesamtvergleich. Frühere unterlegene Methoden werden bei erneuter Wahl nach mindestens einer ausgesetzten Runde auch gegenüber Raw am selben Stand geprüft. Übersehene bessere Ratschläge separat zählen. Für jede Reihe und Lage bedeutet Vorteil nach 32 mehr gemeinsame Treffer und mindestens neun von 16 Startsiegen. Keine Signifikanzbehauptung. Nach Unterrichtsende je 512 abgetrennte Prüfungsfälle pro Start an den Ständen 16, 24, 25, 28 und 32. Ein Treffer verlangt beide richtigen Antworten am selben Eingang.

## Schutz und Erweiterungen

[L5](PT11L_QUESTIONS.md) und [L6](PT11L_INVENT.md) verwenden getrennte neue Starts. Die gemeinsame Basis und vier frühere Fächer mit je 256 Fällen müssen vor und nach jedem Start übereinstimmen. In Runde 25 bei A im Hauptverfahren separat die erste Übungsantwort, die erste Kontrollantwort oder das nachträgliche Prüfpaar entziehen. Frühere Zustände und B müssen erhalten bleiben. Entzug nach der Wahl darf die laufende Entscheidung nicht ändern. Wiederaufnahme aus dem versiegelten Stand 24 einschließlich aller offenen Urteile und privaten Regeln exakt mit frischem Unterricht unter demselben Entzug vergleichen. Jede Reihe erhält eine unabhängige Nachrechnung. Keine produktive Übernahme oder Versetzung.
