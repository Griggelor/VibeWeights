# PT11AL · Was weiß der Schüler über sich selbst?

23. Dezember 2026 · [Versuchsplan](PT11AL_PLAN.md) · [Ergebnisse](PT11AL_RESULTS.md) · [Hauptlauf](evidence/pt11/self11al/self.json) · [Zusatzversuch](evidence/pt11/self11al/imagine.json)

**Die Beschreibung des eigenen Aufbaus verändert die Wahl der nächsten Übung. Sie verbessert diese Wahl im Hauptversuch nicht.** Der Schüler kann viel genauer feststellen, welche seiner Fähigkeiten dieselben Gewichte verwenden, als abschätzen, welche Fähigkeit nach dem nächsten Unterricht besonders viel Wiederholung braucht.

## 1 · Aufbau und Entscheidung

Das [Versuchsmodell](../src/vibeweights/self11al.py) ist eine isolierte Variante der privaten Wahrnehmungsbank. Zwei von drei Fächern nutzen dieselben 48 versteckten Einheiten. Das dritte Fach hat 48 eigene. Alle drei Aufteilungen werden mit je vier Initialisierungen verglichen. Jede Bank lernt die drei Fächer in 24 Runden mit je fünf Aktualisierungen pro Fach und Runde. Der Weltbildkern ist für diesen Versuch weder Eingabe noch Ziel.

Nach dem Lernen wird für jedes der drei Fächer ein Schwerpunktblock geplant. Auf zwölf Übungsschritte folgen vier Wiederholungsschritte für **eines der beiden anderen Fächer**. Welche Wiederholung das Modell wählt, hängt von seiner Prognose ab. Bewertet wird die mittlere Kreuzentropie über drei Fächer mit je 192 zurückgehaltenen Beispielen. Das Maß bestraft auch zuversichtliche falsche Antworten. Kleinere Werte sind besser.

Während der ersten zwölf Runden spielt das Modell auf Kopien beide möglichen Übungsabläufe durch. Die Folgen werden auf 48 Kalibrierbeispielen pro Fach gemessen. Aus den 24 beobachteten Folgen pro Schüler lernt ein regularisierter linearer Schätzer den erwarteten Verlustunterschied. Eingaben sind vorherige Fehler, die Überschneidung der aktiven Gewichte und Produkte dieser Größen. Der Schätzer erhält keine Fachnummer, Prüfantwort oder Anweisung zur bevorzugten Handlung. Die Methode gibt ihm aber zwei Handlungsoptionen und einen vorgegebenen Maßstab. Die Entwicklung eigener Ziele wird hier nicht untersucht.

Die eigene Struktur wird als numerische Tabelle vermittelt. Jeder Eintrag beschreibt den Anteil gemeinsam genutzter Lerngewichte zweier Fächer. Die Tabelle wird aus den tatsächlich aktiven Zeilen gelesen. Sie ist kein sprachlich vermitteltes Wissen über das gesamte VibeWeights-System. Nur die Information über die eigenen Wege wird im Entscheidungstest variiert. Der zuvor gelernte Schätzer, die Merkmale, die Gewichte und beide möglichen Übungsfolgen bleiben je Fall gleich.

## 2 · Stimmt die Beschreibung?

| Information zur Entscheidungszeit | Abweichende Wahl gegenüber korrekt | Bessere Übung gewählt | Mittlerer Prüfverlust | Richtige Antworten aus 20.736 |
|---|---:|---:|---:|---:|
| Korrekter Aufbau | 0 | 12/36 | 0,280086 | 18.297 |
| Verdeckter Aufbau | 13 | 15/36 | 0,277471 | 18.372 |
| Vertauschte Zuordnung | 19 | 19/36 | 0,276479 | 18.346 |
| Vertauscht und durch eigene Probe geprüft | 1 | 13/36 | 0,279881 | 18.307 |
| Nur eigene Probe | 1 | 13/36 | 0,279881 | 18.307 |

In der verdeckten Bedingung erhält der Schüler den Anteil 1/3 für beide anderen Fächer, den Erwartungswert über die drei Aufteilungen. Die vertauschte Bedingung ordnet den privaten Zweig zyklisch einem anderen Fach zu. Die Kontrollbedingungen ersetzen das Wissen erst zum Zeitpunkt der Entscheidung. Die vorangehende Ausbildung des Schätzers nutzte immer die korrekte Tabelle.

**Korrektur durch Erfahrung.** Eine einzige Aktualisierung des Schwerpunktfachs auf einer Kopie genügt, um die Veränderung der Ausgabe für je zwölf unbeschriftet verwendete Beispiele aller Fächer zu messen. Die Schwelle zwischen verbunden und getrennt folgt aus früheren eigenen Messungen. Für 70 von 72 fremden Fachverbindungen stimmt die Einschätzung nach der Probe. Bei der vertauschten Tabelle waren es 24. Unter Einschluss des eigenen Fachs stimmen nach der Probe 33 der 36 Zeilen vollständig.

Die Korrekturregel ersetzt widersprechende Tabelleneinträge durch das Ergebnis der Probe. Bei binären Einträgen führt sie konstruktionsbedingt zu derselben Tabelle wie die Probe allein. Das ist eine programmierte Revisionsregel. Der Schüler hat weder das Misstrauen selbst entwickelt noch spontan beschlossen, die Probe vorzunehmen. Der zusätzliche Prüfschritt kostet eine Aktualisierung auf einer Kopie. Die Originalbank wird nach jedem Vergleich mit dem unveränderten Ausgangsstand abgeglichen.

Die richtige Tabelle verschlechtert den mittleren Prüfverlust gegenüber der verdeckten um rund 0,0026. Die Probe verbessert die sachliche Beschreibung, verschlechtert aber den Verlust gegenüber der vertauschten Tabelle. Daraus folgt keine Empfehlung, falsche Auskünfte zu geben. Mit anderen Startwerten wechselt die Richtung des kleinen Unterschieds. Sichtbar wird eine Schwäche der Handlungsprognose.

## 3 · Kann der Schüler die Folgen vorab ausprobieren?

Der [Zusatzversuch](../scripts/imagine11al.py) verwendet vier andere Initialisierungen und dasselbe Material. Er entstand nach der Hauptmessung. Für die neueren Schätzer werden 24 weitere Kalibrierfolgen aus den späteren zwölf Runden verwendet. Die Probeläufe zur Wahl verwenden je 96 weitere Beispiele pro Fach, die beim Lernen des Schätzers unberührt blieben. Die Prüfungen beeinflussen keine Wahl.

| Entscheidungsgrundlage | Bessere Übung gewählt | Mittlerer Prüfverlust |
|---|---:|---:|
| Frühe Erfahrungen und korrekte Tabelle | 19/36 | 0,270921 |
| Frühe Erfahrungen ohne genaue Tabelle | 20/36 | 0,271471 |
| Frühe Erfahrungen und vertauschte Tabelle | 19/36 | 0,271255 |
| Spätere Erfahrungen und korrekte Tabelle | 21/36 | 0,269704 |
| Spätere Erfahrungen ohne genaue Tabelle | 20/36 | 0,269170 |
| Spätere Erfahrungen und vertauschte Tabelle | 20/36 | 0,269355 |
| Zwei Probeläufe mit anderen Übungsbeispielen | 27/36 | 0,267534 |
| Zwei Probeläufe mit den geplanten Beispielen | 30/36 | 0,266766 |

Beide Formen der Probe erreichen bei allen vier Startwerten einen kleineren mittleren Verlust als der frühe Schätzer mit korrektem Plan. Die geplante Form gewinnt in 14 der 17 Fälle, in denen ihre Wahl von diesem Schätzer abweicht. Die unabhängige Form gewinnt in 12 von 16. Die unabhängige Form beantwortet die Frage, ob der Vorteil bei einer anderen Ziehung von Übungsbeispielen noch erkennbar ist. Für diesen Vergleich wird dasselbe Übungsmaterial neu gezogen. Überschneidungen sind möglich.

**Kosten.** Die Handlungsalternativen teilen sich zwölf Schritte. Beide Wiederholungen benötigen je vier weitere Schritte. Der Vergleich kostet 20 zusätzliche Aktualisierungen, zwei Auswertungen auf je 288 Kalibrierbeispielen und temporäre Kopien pro Entscheidung. Das echte Übungsbudget bleibt bei 16 Schritten. Zur Gegenprobe berechnet die Auswertung stets beide möglichen Resultate. Die Prüfergebnisse werden erst nach der Wahl gelesen. Die zusätzlichen Kosten der früheren Kalibrierung kommen hinzu. Ein Vorteil bei identischem Rechenbudget ist offen.

## 4 · Aussagegrenze

Die 36 Entscheidungen sind zwölf Schüler mit jeweils drei möglichen Schwerpunkten. Die 20.736 Ausgaben verwenden dieselben Prüfbeispiele mehrfach. Ein funktionales Modell der eigenen Lernwege, ein bewusstes Selbst und ein sprachliches Verständnis des eigenen Aufbaus sind verschiedene Fragen. Hier sind nur die Verhaltenswirkung einer prüfbaren Beschreibung, die beobachtete Kopplung und die Prognose der eigenen Übungsfolgen messbar. Die nächste Prüfung sollte dem Schüler die Wahl zwischen direkter Entscheidung, eigener Probe und Rückfrage unter einem gemeinsamen Kostenbudget überlassen.
