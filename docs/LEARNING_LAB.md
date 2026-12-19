# VibeWeights Learning Lab · Unterricht 01

Der Versuch verwendet denselben eingefrorenen Phi-Parent wie die ESA-Diagnostik. Er läuft auf dem Zweig des Gedächtnisdialogs. Terminalchat, Unterricht und Messung benutzen getrennte Kontexte. Das Journal ist während der Messung gesperrt durch fehlende Anbindung. Die Modellgewichte bleiben unverändert.

## Reproduzierbare Unterrichtsreihe

Der Workflow lab01.yml installiert die festgelegten Abhängigkeiten und führt pro Vorzeichen den Download, einen Offline-Lauf und eine unabhängige Wiederholung aus. Der Simulator addiert pro Takt genau eine vorzeichenbehaftete Geschwindigkeitseinheit. Ein Eingriff kehrt nur für das aktuelle Experiment die Richtung um. Die Theorie ist bewusst auf zwei Hypothesen beschränkt. Es handelt sich um eine synthetische Dynamik.

1. Ohne Beobachtung soll der Schüler bei unbestimmter Geschwindigkeit Unknown sagen.
2. Dieselben Daten aus Labor B dürfen die Antwort für Labor A nicht bestimmen.
3. Eine Demonstration mit einem Würfel reicht logisch zur Bestimmung des Vorzeichens.
4. Eine zweite Beobachtung mit einer Scheibe liefert eine Wiederholung mit anderer Dauer.
5. Ohne Beobachtungen muss sich das Anfangsverhalten reproduzieren lassen.

Pro Stufe prüfen wir neues Objekt, drei Takte, Umkehrung und null Takte. Bei null Takten ist die Antwort immer bestimmt. Jeder Prompt ist unabhängig. Keine vorherige Schülerantwort geht in die Messung ein. Die Fälle teilen Formulierungen und sind keine unabhängigen Stichproben. Vorab festgelegt sind vollständiger Transfer nach zwei Beispielen in beiden Welten und alle Bereichs- und Nullkontrollen. Jede nicht abgeschlossene oder abweichende Ausgabe bleibt sichtbar. Ein Ergebnis mit Kontext belegt keine dauerhafte Gewichtsänderung.

Das Messskript erfasst den letzten Eingabevektor der Ausgabeschicht beim ersten Vorwärtslauf. Kosinusabstände werden als Beschreibung der Zustandsänderung verwendet. Unterschiedliche Promptlängen und unterschiedliche Zahlentokens können den Abstand verändern. Für einen kausalen Nachweis wären unabhängige Vorlagen, kontrollierte Eingriffe und Gegenrichtungen nötig.

## Freier Unterricht am lokalen Modell

Im eingerichteten Checkout mit installiertem Paket und den im Workflow festgehaltenen Modellabhängigkeiten ausführen.

```sh
python scripts/probe_lab01.py --phase download-model
python scripts/teach_velocity.py --world negative --log episode.jsonl
```

Der zweite Aufruf lädt lokal. Das Protokoll wird neu angelegt. Nur fiktive Daten verwenden. Alle Lehrereingaben und Antworten werden gespeichert. Die Grenze liegt bei 384 Prompttokens, maximal 96 neuen Tokens. /reset leert den Gesprächskontext, das Protokoll bleibt erhalten. Der freie Unterricht wird separat ausgewertet.

```text
Every tick adds either +1 or -1 to velocity. How would you identify the field?
/observe 0 1
What is your hypothesis? Predict the velocity of a new object starting at 5 after two ticks.
/observe 5 2
How would reversing the field change the result?
/observe 5 2 reverse
Which observation could falsify your explanation?
/end
```

Zur Archivprüfung beide Original-ZIPs mit den von GitHub veröffentlichten SHA-256-Werten ohne Präfix angeben.

```sh
python scripts/analyze_velocity.py positive.zip "$POS_SHA" negative.zip "$NEG_SHA"
```
