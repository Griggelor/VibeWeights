# PT11F6 · Kann der Empfänger selbst eine fehlende Erfahrung anfordern?

21. Dezember 2026 · Zusatzplan nach [F5](PT11F_FEEDBACK.md) und den [zugehörigen Daten](evidence/pt11/feedback11f.json). Aus den Annahmen lernt der Partner die spätere Nachfrage. Ein lokaler Hilfssampler mit denselben Punkten und dem eigenen Annahmegedächtnis könnte das Verfahren jedoch reproduzieren. Wir ändern deshalb den Zugang zu den Eingängen. Die Zielregel bleibt unverändert.

## Gekoppelte Unterrichtssituationen

16 neue Starts 941–956, je drei Welten aus F1 und vier Situationen. Identische 24 Runden mit je 32 neuen Signalen pro Kopf. Wie F1 aus rng("pt11f6-v1","menu",seed). Die drei Eingänge liegen vor einer Einschränkung unabhängig gleichverteilt in [−1,1]. Eine Einschränkung multipliziert genau einen Eingang mit 0,1. Das Verfahren erhält keine Situationskennung. Abschluss auf dem unveränderten Würfel mit 512 neuen gemeinsamen Signalen aus rng("pt11f6-v1","exam",seed). Jede der folgenden Situationen wird separat berichtet.

- full. Beide Köpfe sehen die vollständige Verteilung.
- shared. Beide sehen nur eine geringe Variation von z.
- split. A hat wenig Variation in z und B in y.
- switch. Wie split, nach zwölf Runden tauschen A und B die Einschränkungen.

**Anfrage.** Der Empfänger berechnet je Koordinate den Mittelwert der Quadrate aus seinen aktuellen 32 Angeboten. Hat genau eine Koordinate einen Wert unter 0,12, bittet er nur um deren Index (x, y oder z). Kein Ergebnis, kein Gewicht und kein eigener Messwert wird übertragen. Sonst kein Bedarf. Der Sender bietet aus seinem eigenen Pool die acht stärksten Ausschläge der gewünschten Koordinate an, nach Betrag absteigend und anschließend in Originalreihenfolge. Ohne Bedarf schickt er zur Aufwandkontrolle die ersten acht Punkte, die der Empfänger ignoriert. Es gibt keinen Zugriff auf die übrigen fremden Punkte.

Der Empfänger bewertet alle eigenen 32 und die acht fremden Angebote. Er berücksichtigt nur Partnerpunkte mit Betrag mindestens 0,6 in der erfragten Koordinate. Davon wählt er bis zu drei nach eigener Unsicherheit und ergänzt auf acht aus den eigenen 32 unsichersten. Unterricht wieder in kombinierter Originalreihenfolge. Gleichstände nach zwölf Dezimalstellen bevorzugen niedrigere Indizes. Jede Antwort wird ausschließlich von der zuständigen Lehrfunktion angefragt.

**Kontrollen.** solo ohne Partner. random mit den ersten acht fremden Beispielen und derselben Annahmeregel. wrong mit Angebot nach der nächsten Koordinate zyklisch (x→y→z→x), Empfänger prüft weiter das tatsächlich Gewünschte. free mit den nach Bedarf angebotenen acht Punkten, aber freier Unsicherheitswahl aus 40 wie F1 ohne Quote oder Mindestbetrag. synth als starke lokale Kontrolle mit eigener Erzeugung. Dazu aus den ersten acht eigenen Punkten die fehlende Koordinate abwechselnd auf −1 und +1 setzen, mit −1 beginnen und dieselbe Annahmeregel verwenden. Ohne Bedarf acht unveränderte eigene Zusatzprognosen ignorieren. Die synthetische Kontrolle setzt die Erlaubnis voraus, außerhalb der beobachteten Verteilung eine Frage zu stellen. Für alle 192 direkte Antworten, 192 lokale Updates und 960 Auswahlprognosen, außer solo mit 768. Keine Änderung der Basis. Alle Modelle vor der Prüfung fixieren.

## Kriterien

Primär gemeinsamer Treffer beider Köpfe am selben Signal. Je Verfahren, Welt und Situation Einzelköpfe, gemeinsame Treffer nach 8, 12 und 24 Runden und Zahl fremder oder synthetischer Fragen ausweisen. Als eigenständiges Ziel der Partnerhilfe gegenüber Alleinlernen in split und switch je positiver Saldo und mindestens neun Startsiege gegen solo in jeder der drei Welten am Ende. Die gezielte Koordinatenanfrage muss separat dieselben Bedingungen gegen random und wrong erfüllen. Eine Überlegenheit gegenüber lokaler Erzeugung nur bei denselben Bedingungen gegen synth. Freie Annahme getrennt vergleichen. In full und shared soll die Anfrage keine Partnerbeispiele übernehmen und mit solo identische Gewichte und Entscheidungen liefern. Auch ein Erfolg wird als Bewältigung einer künstlichen Beobachtungslücke eingeordnet.

Ein externer Prüfer kann eine angeforderte Antwort für ungültig erklären. In split und switch die erste von A ab Runde 13 angenommene Partnerfrage entziehen, ab Runde zwölf die Fragen wieder neu auswählen. Vergleich mit vollständigem Neutraining ohne diese Antwort. Ein autonomer Transport der Frage darf keinen Einfluss auf das Lernen von B haben, wenn dessen eigene Fragen unverändert sind. Keine Freigabe fremder Antworten, kein Klassenwechsel.
