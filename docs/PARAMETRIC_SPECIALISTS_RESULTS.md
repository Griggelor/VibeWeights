# Parametrische Spezialisten · Erwerb, Korrektur und Widerruf

## Was ist in den Gewichten angekommen?

Der [erste Versuch](BILINEAR_01.md) verwendet einen lernbaren Faktor pro Welt und Symbol. Der [zweite Versuch](TEXT_FACTOR.md) gewinnt diese Wörter aus künstlichen deutschen Übungssätzen. Im [gekoppelten Versuch](JOURNAL_TO_FACTOR.md) stammen die Lernziele aus exakt ausgewählten, ausdrücklich bestätigten Einträgen des Anwendungsjournals. Die Ausgangszustände enthalten keine gelernte Zuordnung. Separate Prozesse berechnen die Antworten nach dem Training allein aus Fragen, Klassennamen und Gewichten.

Die folgenden Zahlen beziehen sich auf abgeschlossene kleine Experimente. Alle Daten sind synthetisch. Die Gruppierung der Welten und die binäre Aufgabenstruktur passen bei den ersten beiden Testfamilien zur Produktform des Modells. Die Experimente verwenden keine Phi-Aktivierungen. Es gibt keine automatische Übernahme privater Gespräche.

| Prüfung | Beobachtung | Grenze |
|---|---|---|
| Zwei Aufgaben mit sechs Welten und sechs Symbolen | Je 12/12 nie geübte Paare, jeweils in fünf Initialisierungen | Alle Identitäten waren im Training vorhanden |
| Zusätzlicher Ausnahmeblock | Rang 1 im Mittel 5,6/12, Rang 2 nachträglich 10/12 | Nur eine Aufgabe, kein unabhängiger Vergleich auf frischem Material |
| Deutscher Texteingang | 16/16 neue Kombinationen und 48/48 Umformulierungen bei allen fünf Starts | Wiederkehrende Schlüsselwörter und eng begrenzte Satzstruktur |
| Gegenproben | 4/7 roh, 7/7 nach nachträglicher Rollen- und Negationsprüfung | Auf sieben Zusatzfällen nur 5/7 mit Prüfung |
| Anbindung an das Journal | 48 aktuelle Lehrbeispiele, sechs korrigiert, sechs widerrufen | Ein festgelegter Seed, derselbe Korpus wie im Textversuch |

## Korrekturen müssen weitergegeben werden

Der [gekoppelte Modelllauf](https://github.com/Griggelor/VibeWeights/actions/runs/50533665036) prüft 64 Abfragen pro Zustand. Vor der Korrektur sind die Übungspaare der Welt Avero in sechs Einträgen festgelegt. Zwei weitere Kombinationen wurden nie geübt. Nach dem Wechsel ist jede der acht Aussagen zu dieser Welt umgekehrt. Nach Widerruf ist Unknown das erwartete Ergebnis.

| Zustand | Avero | Andere Welten | Enthaltungen insgesamt |
|---|---:|---:|---:|
| Untrainiert | 0/8 | 0/56 | 64 |
| Gelernt | 8/8 | 56/56 | 0 |
| Nach lokaler Korrektur | 8/8 | 56/56 | 0 |
| Widerruf nur im Journal, gespeichertes Modell unverändert | 0/8 | 56/56 | 0 |
| Widerruf zusätzlich im Modell | 8/8 | 56/56 | 8 |

Die Negativkontrolle ist absichtlich dieselbe gespeicherte Gewichtsversion wie nach der Korrektur. Ein nachträglicher Widerruf im Journal ändert diese Datei nicht. Der aktive Arm setzt den Faktor der Welt auf null. Die Eingriffe sind explizite Host-Operationen und gelten für die gesamte betroffene Welt. Daraus folgt kein Verfahren zum vollständigen Vergessen einer Einzelinformation in verteilten Gewichten oder älteren Kopien.

In der ungünstigen Ausnahmeaufgabe ändern gemeinsame Updates je nach Start eine bis neun Antworten der anderen Welten. Über fünf Starts ergeben sich 22 Änderungen unter 150 wiederholt abgefragten Fällen. Zwei richtige Antworten gehen verloren, elf neue Treffer kommen hinzu, neun geänderte Antworten bleiben falsch. Der positive Gesamtsaldo verdeckt beide Verluste. Die lokale Variante lässt alle 150 Antworten unverändert, auch die bereits falschen. Auf den beiden neuen Kombinationen der korrigierten Welt erreicht die lokale Variante über die fünf Starts nur 4/10 und die gemeinsame 5/10. Die Begrenzung des Eingriffs garantiert somit keine erfolgreiche Korrektur. Unter der einfacheren Modellannahme erreichen beide Verfahren die gleiche Richtigkeit.

## Legen 24 Beobachtungen die zwölf offenen Werte fest?

Eine nachträgliche [vollständige Suche](../scripts/check_factor_identifiability.py) erhält nur die 24 beobachteten Vorzeichen. Sie nimmt eine Produktregel an, die optional auf einem Rechteck das Vorzeichen umkehrt. Für jede mögliche Zeilen- und Spaltenauswahl wird die Umkehr auf den bekannten Feldern rückgängig gemacht. Der verbundene Beobachtungsgraph bestimmt dann alle Faktoren bis auf ein gemeinsames Vorzeichen. Widersprüche verwerfen den Kandidaten. Gezählt werden unterschiedliche Antworten auf den zwölf offenen Feldern, unabhängig davon, wie viele Regeln dieselbe Antwortfolge ergeben.

| Zulässige Ausnahmen | Aufgabe 1 | Aufgabe 2 | Ausnahmeaufgabe |
|---|---:|---:|---:|
| Keine oder genau drei Zeilen mal drei Spalten | 1 | 1 | 1 |
| Keine oder je eine bis drei Zeilen und Spalten | 25 | 25 | 1 |

Die [Ergebnislisten](evidence/round06/bilinear/identifiability.json) sind in der Reihenfolge von HELD im ursprünglichen Versuch gespeichert. Bei variabler Blockgröße kann in beiden einfachen Aufgaben jede einzelne der zwölf nicht gezeigten Antworten abweichen. Schon eine Ausnahme in genau einem verborgenen Feld ist unsichtbar. Die 12/12 hängen also von der passenden Strukturannahme ab. In der Ausnahmeaufgabe bleiben innerhalb beider untersuchter Regelfamilien alle zwölf Antworten eindeutig. Die Fehler des einfachen Lerners lassen sich dort nicht allein mit Mehrdeutigkeit in diesen Familien erklären. Eine zusätzliche lokale Kontrolle über alle 2.048 Vorzeichenbelegungen nach Fixierung des ersten Faktors und alle zulässigen Blöcke bestätigt die Anzahlen. Die Suche benutzt eine stärkere Strukturannahme als die trainierten Modelle und verändert keine ihrer Vorhersagen.

## Reproduktion

Die [Messdaten](evidence/round06/) enthalten beide kleinen Modelle, den Vergleich der Kapazität, die Ausgaben auf Umformulierungen und die vollständig simulierte Anbindung. Der Prüfer scripts/check_round06.py liest die gespeicherten Zustände und berechnet die Vorhersagen neu. Die nativen Berichte werden getrennt überprüft. Für lokale Ausführung das Repository wie üblich installieren oder das Verzeichnis src in PYTHONPATH aufnehmen.
