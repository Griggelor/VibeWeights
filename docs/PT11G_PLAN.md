# PT11G · Woran merkt ein Kopf, dass er dazulernt?

21. Dezember 2026 · Vorabplan auf [PT11F](PT11F_RESULTS.md) bei [fe7a3636](https://github.com/Griggelor/VibeWeights/commit/fe7a363692673349054130e952b2ad7fd342e9ea). Die Nachfrage eines anderen Kopfes ließ sich vorhersagen. Der Nutzen der angenommenen Fragen blieb offen.

## G1 · Begrenzte Lehrzeit und mögliche Situationen

16 neue Starts 1001–1016 ab PT11A spaced96. Die drei Regeln und beide lokalen Köpfe wie in [F1](PT11F_PLAN.md). Jeder normierte Wert x bedeutet einen Tankfüllstand (x+1)/2. Drei Tanks von je einer Einheit dürfen zusammen höchstens 1,65 Einheiten enthalten. Wir ziehen die drei Werte unabhängig gleichverteilt zwischen −1 und +1, verkleinern bei Bedarf eine Koordinate auf ein Zehntel und verwerfen Überfüllungen. Bei gleicher Lücke fehlt beiden Variation in z. Bei verschiedenen Lücken fehlt sie A in z und B in y. Beim Wechsel tauschen sie nach Runde zwölf diese Einschränkungen. Den Lernenden ist die Bedingung unbekannt.

Jeder Kopf hat für 24 Runden je sechs Übungsanfragen und zwei reservierte Fortschrittskontrollen, zusammen 192 Anfragen. Ein zufällig vorab gezogener Übungsplatz je Kopf und Runde fällt aus. Auch unmögliche Fragen kosten einen Platz. Falls beides zutrifft, zählt die Unmöglichkeit zuerst. Kein Ersatz. Nur gültige eigene Antworten fließen als Gewichtsupdate in den lokalen Kopf. Kontrollfragen liefern ausschließlich eine Bewertung. Gleiches Anfragelimit bedeutet nicht gleiche Updatezahl. Die 32 eigenen Beobachtungen, Angebote, Ausfälle, Kontrollfragen und Abschlussaufgaben sind je Start und Situation zwischen Verfahren gekoppelt.

## G2 · Persönliche Fortschrittsmessung

Jeder Kopf wählt die Quelle vor seiner Übung. Auf zwei neuen zulässigen Situationen ohne Beobachtungslücke messen wir die quadratische Fehlerabnahme der eigenen Wahrscheinlichkeiten zwischen dem Zustand vor und nach den Updates. Erst nach der Übung erhält der Kopf das Ergebnis. Die nächsten Quellenschätzungen verwenden je Quelle die Summe der letzten acht vorhandenen Werte geteilt durch deren Zahl plus eins. Fehlende Werte zählen nur für den Zeittakt. Negative Werte bleiben negativ. Weder Partnerzustand noch fremde Antworten, Zielregel, Prüfwerte oder künftige Fragen gehen in diese Rechnung ein.

Nach dem Einfrieren auf dem Verlauf von progress prüfen wir jede Runde auf 64 weiteren frischen Situationen je Kopf. Wir vergleichen die Richtung der Änderung und den mittleren quadratischen Abstand zum dortigen Gewinn. Für eine brauchbare **Messung** muss die Zweierprobe je Situation und Welt häufiger das richtige als das falsche Vorzeichen liefern und näher liegen als die Nullprognose. Für eine brauchbare **Vorhersage** muss ab Runde sechs die vorab geschätzte Änderung in jedem Feld einen kleineren quadratischen Fehler haben als null und als eine gemeinsame Schätzung ohne Quellentrennung mit demselben Acht-Werte-Fenster. Das sind diagnostische Tests. Keine Rückgabe dieser nachträglichen Ergebnisse an die Lernenden.

## G3 · Wer liefert die nächste Übung?

Bei genau einer Achse mit mittlerem Quadrat unter 0,12 erfragt der Kopf diese Achse wie in F6. Der andere bietet acht seiner 32 zulässigen Beobachtungen mit dem größten Betrag dort an. Ohne Anfrage die ersten acht. Zur Vergleichbarkeit werden die Angebote in allen Varianten vorbereitet. Die beiden lokalen Verfahren benutzen die fremden Werte nicht zur Auswahl.

- own nimmt die sechs unsichersten eigenen Situationen.
- peer nimmt drei eigene und drei aus den acht angebotenen Situationen.
- mix setzt die erfragte Komponente jedes Angebots in den entsprechenden der ersten acht eigenen Zusammenhänge und wählt daraus drei zusätzlich zu drei eigenen. Der Lehrer darf eine Überfüllung ablehnen.
- make setzt die erfragte Komponente abwechselnd auf −1 und die zulässige Obergrenze mit kleinem Rundungsabstand. Wieder drei zusätzliche und drei eigene. Ohne Achse verwenden mix und make die ersten acht unverändert.

Niedriger Abstand zu 0,5 hat Vorrang, bei Gleichstand nach zwölf Stellen der kleinere Index. Keine Doppelung innerhalb einer Sechsergruppe. Unterricht in ursprünglicher Reihenfolge, eigene zuerst. Beide Auswahlen stehen vor der ersten Antwort fest.

Pro Kopf und Start eine zufällige feste Reihenfolge der vier Quellen. cycle wiederholt sie. progress und reverse besuchen in den ersten vier Runden alle Quellen und in den Runden 5, 10, 15 und 20 nochmals je eine in dieser Reihenfolge. Sonst wählt progress den höchsten und reverse den niedrigsten geschätzten Gewinn. Gleichstand nach zwölf Stellen in der festen Reihenfolge auflösen.

Pro Start 512 neue gemeinsame zulässige Signale ohne Lücke. Hauptmaß sind beide richtigen Entscheidungen am selben Signal nach 24 Runden. Zwischenstände nach acht und zwölf Runden, Einzelköpfe, Nutzung, Ausfälle und Ablehnungen getrennt. Vorteil der Fortschrittssteuerung nur bei positivem Saldo und mindestens neun von 16 Startsiegen je Situation und Welt gegen cycle und reverse. Überlegenheit gegen jede feste Quelle separat nach derselben Schwelle. Besonders wichtig bleibt der Vergleich mit make.

## G4 · Widerruf von Übung und Selbstbeurteilung

In progress nach Runde acht die erste später wirklich gelernte zusammengesetzte Frage von A entziehen. Fehlende Fälle ausweisen. Getrennt die erste Kontrollantwort von A in Runde neun entfernen. Im zweiten Fall entfällt die Bewertung der ganzen Runde, die Übungsantworten bleiben. Die Quellenschätzungen aus der bereinigten Geschichte neu aufbauen. Veränderte spätere Quellen, Fragen und Abschlussentscheidungen zählen. Wiederanlauf und Neutraining müssen exakt übereinstimmen. B darf sich bei seinen nur vom Menü abhängigen Angeboten nicht ändern. Veraltete Freigaben sperren. Die vollständige Basis und je 1.024 Altentscheidungen pro Start prüfen. Keine Freigabe und kein Klassenwechsel.
