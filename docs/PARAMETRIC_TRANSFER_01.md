# Vorbereitung des isolierten Gewichtsvergleichs

Der Journalabruf in #894 ist stabil. Die deutsche Episode in #895 besteht ihre Kontrollen. In #896 verfehlt bereits der unveränderte Parent die festgelegte Arithmetikform. #898 zeigt, dass eine strengere Formulierung einen neuen Fehler erzeugen kann. Deshalb sollte ein Nachkomme erst dann mit diesen Fähigkeiten verglichen werden, wenn der neue Ausgangswert feststeht. Der bisherige Entwicklungsstopp für weitere Optimiererserien bleibt bestehen.

## Vorbereitete Daten

[Generator](../scripts/prepare_transfer_01.py) mit python scripts/prepare_transfer_01.py NEUES_VERZEICHNIS ausführen. Er nutzt nur fiktive Daten, keine Nutzerdialoge, kein Journal und kein Modell. Er legt Fragen und Sollwerte getrennt ab. Keine Datei mit Sollwerten in den Inferenzprozess geben. Die deterministische Erzeugung ist öffentlich nachvollziehbar und bietet keine geheime Prüfmenge.

| Umfang pro Gruppe | Schals | Lampen |
|---|---:|---:|
| Neue Objekte mit bekannten Merkmalen in zwei gegensätzlichen Welten | 4 | 4 |
| Fremde Welt, verdecktes und ungeregeltes Merkmal | 3 | 3 |
| Unveränderte Kontrollfragen zum Allgemeinwissen und Rechnen | 2 | 2 |

Die beiden letzten Fragen sind in beiden Familien identisch. 18 Zeilen pro Gruppe sind 16 verschiedene Eingaben. Vier Gruppen ergeben 72 Zeilen und 64 unterschiedliche Texte. Objektnamen und Vorlagen der Anwendungsfragen wechseln, dieselben Weltregeln bleiben absichtlich erhalten. Wortlaut der Kontrollfragen und konkrete Werte sind vor dem ersten Modelllauf festgelegt. Die beiden Kontrollanker sollen als Wort beantwortet werden. Das ist eine neue Aufgabenfassung. Die frühere 5/5-Hürde bleibt davon unberührt.

## Ausführungsreihenfolge

1. Vor dem Modelltest den kompletten Datenstand versionieren. Zunächst nur Übungs- und Entwicklungsfälle verwenden. Prüfen, ob ein unveränderter, separat geladener Klon dieselben Tokens wie der Parent erzeugt. Die vier Anwendungen jeder Familie sollen ohne Fakten höchstens einen Treffer ergeben, alle fünf Kontrollen müssen stimmen. Auch bei einer falschen Ausgangsantwort das Original behalten.
2. Dieselben Entwicklungsfragen mit Zugriff auf die ausschließlich für diese Versuchsreihe bestätigte Regel prüfen. Jede Zuordnung darf nur aus dem bezeichneten Raum stammen. Den Zielgegenstand nicht in die Wiedergabe aufnehmen. Gegenprobe mit beiden Regeln, Reihenfolge gegenbalanciert. Bei nicht stabiler Basis nach dem betroffenen Kontrollfall diagnostizieren und vor Training stoppen.
3. Erst danach Lernverfahren, Rechenbudget, Seeds und Abbruchkriterien fixieren. Einen isolierten Nachkommen mit ausschließlich den acht Übungsbeispielen untersuchen. Parent, identischen unveränderten Kontrollklon und Nachkommen ohne Journal, Antwortliste oder Lehrer ausführen. Das Journal nur in einem gesonderten Vergleichsarm zulassen. Keine Kontrolle als Übungsziel verwenden.
4. Einmalig auf der Kalibrierungsgruppe prüfen. Erst nach Festlegung des Kandidaten die abschließende Gruppe auswerten. Je Familie mindestens 3/4, zwei gepaarte Gewinne, kein Verlust und 5/5 Kontrollen. Ohne unabhängige Cold-Wiederholung keine Abnahme. Eine zusätzliche unabhängige Replikation wäre für weitergehende Aussagen erforderlich.
5. Korrektur und Widerruf in einem getrennten Versuch mit neuer Vorabfestlegung testen. Den alten Wert, die Gegenwelt und die unveränderte Nebenkompetenz einzeln ausweisen. Ein fehlender Abruf belegt keine Löschung aus Gewichten.

Die aktuelle Lieferung umfasst den Datengenerator und dieses Prüfdesign. Es wurde weder ein Nachkomme trainiert noch eine neue Prüfung an der Abschlussgruppe durchgeführt.
