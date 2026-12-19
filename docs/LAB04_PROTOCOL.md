# Lab 04 · Vorabprotokoll vom 19.12.2026

Ausgangspunkt ist [Lab 03](LAB03_ERGEBNISSE.md). Frozen Phi, Greedy, keine Gewichtsänderungen, getrennte Eingaben und 256 statt 96 neue Tokens. Vier Jobs mit je einem neuen Prozess für die exakte Wiederholung. Fehler und Abbrüche bleiben im Nenner.

## Verlängerung

Nur die zehn nicht abgeschlossenen Antworten von #890 werden verlängert. Vor der Interpretation je Fall Welt, Aufgabe, Anweisung, Prompt, Ziel, Eingabe-Hash und alle 96 alten Ausgabetokens mit dem Original vergleichen. Bei Abweichung keine Aussage über den Effekt des Limits. Abschluss, exakte Schlussform und inhaltliche Richtigkeit getrennt ausweisen. Keine rückwirkende Änderung der Hauptwertung.

## Neue Raumkontrolle

Je Vorzeichen zwei Paare mit Raum C bzw. D als Ziel. Pro Paar wechselt nur ein Buchstabe im Beobachtungsraum. Zwei Takte Demonstration, Vorhersage für einen neuen Wagen. Bei C ist die Dauer ebenfalls zwei Takte, bei D drei. In der lokalen Bedingung muss die richtige Zahl folgen, in der fremden Unknown. Die Anweisung verlangt eine Erklärung und eine eindeutige Schlusszeile. Primär zählt nur das vollständig richtige Paar nach der unveränderten Lab-03-Wertung. Vier Paare, vier Kontrollzeilen. Zusätzlich je Welt fehlende Beobachtung in C und null Takte in D, als identische Wiederholungen gekennzeichnet. Vollständiger lokaler Nachweis erfordert 4/4 Paare und alle Kontrollen. Keine Deutung der Raumunterschiede unabhängig von Startwert und Dauer. Kein allgemeiner Fähigkeitsnachweis.

Workflow lab04.yml. Skript probe_lab04.py mit --phase download-model, danach je world und part --phase run bzw. cold mit identischem --output. Keine Antworten als Trainingsmaterial oder Freigabekriterium für ein Produktionsmodell verwenden.
