# PT11KB · Mehr lokale Kandidaten bei gleichem Spezialistenbudget

Vorabplan ab b96d75c. Grundlage sind [JR](PT11JR_RESULTS.md), [JN](PT11JN_RESULTS.md) und der [Auftrag](BACKLOG.md). Ausschließlich ein isolierter Versuch. Kein Eingriff in Kern oder aktive Population.

## Frage und Stichprobe

1. **KB.1** **Hypothese.** Der dritte lokale Kandidat korrigiert bei zehn bezahlten Fehlerpaaren nach eigener Revision mehr zusätzliche Fehler, als er zuvor richtige Entscheidungen zerstört. Gegenhypothese ist ein Verlust oder Gleichstand durch weitere Eingriffe.
2. **KB.2** **Hauptvergleich.** Zehn häufigste verschiedene Paare, drei gegen zwei lokale Kandidaten bei 200 frühen und 60 späteren Antworten. Für Erfolg auf *jedem* externen Bestand strikt mehr Treffer insgesamt und mindestens fünf von acht Schulsiege nach Revision verlangen. UCI, weitere Breiten, Kaufstufen und Zeitteilungen entscheiden das Ziel nicht.
3. **KB.3** **Entwicklung.** UCI wie JR, 1.100 Lehrbilder und 697 bekannte Prüfbilder. Schulen 28000 bis 28007.
4. **KB.4** **Bestätigung.** Fashion-MNIST 28008 bis 28015 und KMNIST 28016 bis 28023. Originale, Bindung und Bereinigung wie JI, je Klasse ausschließlich Testpositionen 800 bis vor 900 in ursprünglicher Reihenfolge nach Bereinigung. Je 1.000 Bilder achtmal geprüft, daher abhängige Anwendungen. Keine Nutzung ab 900 zur Bewertung.
5. **KB.5** **Ziehung.** Zufallsgenerator je Klasse mit Textschlüssel `kb-{Schule}-{Klasse}`. Von 83 verschiedenen Bildern pro Klasse je 24 an zwei Geber, sechs ungenutzt, drei eigene Startbilder und 26 weitere eigene. Keine identischen Eingaben zwischen Unterricht und Prüfung.

## Entscheidungen ohne Prüfantworten

6. **KB.6** Die ersten 200 eigenen Antworten aus dem Startkopf ergeben wie JR die beidseitige Verwechslungszahl. Absteigend ordnen, bei Gleichstand nach kleinerer und dann größerer Klasse. Eigene Regression mit 230 Bildern neu bilden. Die Geber sehen nur die bestellten Aufgaben.
7. **KB.7** Zusätzlich 140 frühe und 120 spätere sowie 230 frühe und 30 spätere Antworten aus demselben Material. Die erste Teilmenge verändert auch den Zwischenkopf. Danach stets dieselben 290 eigenen Bilder verwenden. Dies prüft die ganze Aufteilung und isoliert keine reine Wirkung der Stichprobengröße.
8. **KB.8** JR unverändert mit den Kaufstufen 1, 3, 5, 10, 20 und 45 ausführen. Erste Antwort vor späterer Rückmeldung festschreiben, danach denselben Block rückblickend auswerten, bei negativem Saldo stoppen. Keine Vorwegnahme unbezahlter Zeilen. Zu jeder Stufe den unveränderten Zweier und dieselben bezahlten Pakete mit drei Kandidaten vergleichen. Zusätzlich feste Einmalbestellungen von zehn und 45 Paaren.
9. **KB.9** Vom lokalen Sieger aus in absteigender lokaler Reihenfolge jeweils gegen den nächsten Kandidaten antreten. Nur ein gekauftes direktes Paar kann den Sieger ersetzen. Bei Null gewinnt die kleinere Klasse. Fehlende Zuständigkeit belässt den Sieger. Breiten zwei, drei und vier bei den festen Bestellungen, Gleichstände im lokalen Kopf nach Klassenindex. Zweier muss JR exakt treffen.
10. **KB.10** Als unabhängige Kostenkontrolle die von JR gewählten Stufen auf alle verschiedenen Zuteilungen unter den acht Schulen verteilen. Jede Schule nutzt ihre eigene Reihenfolge. Alle gestaffelten Paketkosten einschließlich beider Anfragen bleiben insgesamt gleich. Mittel, Rang und Zahl mindestens gleich guter Zuordnungen nach Revision für zwei und drei Kandidaten ausweisen. Dies ist eine rückblickende Kontrolle, keine handelnde Kaufregel.
11. **KB.11** Als teurere Referenz alle 45 bestellten Paare gegen alle zehn Klassen abstimmen lassen. Kleinste Klasse bei Stimmengleichheit. Auf denselben fusionierten, lexikografisch geordneten Paargewichten JN01 vor und nach exakter Kürzung packen und wieder einsetzen. Sämtliche Vorzeichen und Endentscheidungen müssen gleich sein. Es handelt sich um das JN-Format auf JR-Gewichten, nicht um eine neue JA-Quellenschätzung.

## Messung und Grenzen

12. **KB.12** Vor und nach Revision Treffer, gerettete und verlorene Antworten gegen lokal, Korrekturen jenseits der ersten zwei Plätze und tatsächlich genutzte Paarstimmen zählen. Änderungen zur Zweierwahl gesondert vergleichen.
13. **KB.13** Beidseitige Übertragungsbytes der zwei Geber, Paketrunden, 48 Bildverwendungen je Zeile und Geber, Einsatzbytes und ausgewertete Skalarprodukte der Köpfe getrennt verbuchen. Gleich teuer bedeutet gleiche Übertragung und Lehre. Zusätzliche Vergleiche bleiben sichtbar. Kein Geschwindigkeitsversprechen.
14. **KB.14** Beiträge nach Revision einzeln und vollständig entziehen. Mit allein verbliebenem Geber separat neu aufbauen. Ohne Beiträge muss das Einsatzpaket bytegleich dem revidierten Eigenkopf sein. Den isolierten Einsatz ohne Unterricht oder Prüfantworten gegen die direkte Rechnung prüfen.
15. **KB.15** Unabhängig ab Rohdaten mit der JG-Referenz im Merkmalsraum nachrechnen. Ziehung, Bestellungen, Stopp, Paketkosten, Stimmen, Entzug, Treffer und Kostenverteilung nachvollziehen. Nur kompakte Ergebnisse und Prüfsummen speichern.
16. **KB.16** Grenzfälle für Null, fehlende Paare, veränderte Reihenfolge, falsche Pakete und Mehrfachkandidaten prüfen. Gezielte Veränderungen von Kosten, Route oder Entzug müssen auffallen.
17. **KB.17** Bei Überschneidung, falschen Eingaben, unechter Kostengleichheit, abweichender Stimme, Rückstand nach Entzug oder fehlender Reproduzierbarkeit den betroffenen Nachweis sperren. Keine nachträgliche Auswahl aus den weiteren Kontrollen.
18. **KB.18** Hauptentscheidung und negative Befunde je Bestand dokumentieren. Eine Bestätigung rechtfertigt weitere isolierte Untersuchungen, keine Aufnahme in die aktive Population. Ohne doppelte Bestätigung bleibt die Zweierwahl Vergleichsbasis.
