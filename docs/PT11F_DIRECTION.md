# PT11F7 · Was an der Partnerfrage fehlt mir selbst?

21. Dezember 2026 · Zusatzplan nach [F6](PT11F_REQUESTS.md) und den [F6-Daten](evidence/pt11/requests11f.json). Bei unterschiedlichen Beobachtungslücken hilft der Zugang zu Partnerfragen gegenüber dem eingeschränkten Alleinlernen. Die größte Auslenkung allein schlägt zufällige Angebote nicht zuverlässig. Die eigene Erzeugung gewinnt alle sechs Vergleiche im Saldo gegen das gezielte Verfahren. F7 prüft, ob der Empfänger die fehlende Komponente einer Partnerfrage in einen selbst erzeugten Zusammenhang übertragen kann.

## Neue Geometrie, neue Starts

961–976 mit drei Welten wie zuvor. Neue Zufallsreihen für Menü und 512 Abschlussaufgaben wie F6 mit Schlüssel pt11f7-v1. In full keine Einschränkung. In shared und split liegt die fehlende Richtung schräg in der yz-Ebene. Winkel t aus rng("pt11f7-v1","angle",seed).uniform(π/6,π/3). A fehlt die Richtung (0,cos t,sin t). B fehlt in shared dieselbe und in split die senkrechte Richtung (0,−sin t,cos t). Die Projektion auf die jeweils fehlende Richtung wird auf 10 % reduziert und der ganze Punkt durch max(1,größter Absolutwert) geteilt. Die Abschlussaufgaben bleiben unbeschränkt. Keine Richtung und kein Situationsname gehen als Vorwissen an die Lerner.

Je Runde und Empfänger die Matrix der zweiten Momente der 32 eigenen Signale ohne Bias berechnen. Für die Zeilenpaare 01, 02, 12 das Kreuzprodukt größter Länge nehmen (Rundung auf zwölf Stellen für Gleichstände, frühestes Paar). Die Richtung ist nur verwendbar bei Länge mindestens 0,005 und mittlerer quadratischer Projektion unter 0,025 nach Normierung. Das Vorzeichen so wählen, dass die betragsgrößte Komponente positiv ist, bei Gleichstand die erste. Die auf zehn Stellen gerundete Richtung an den Partner senden. Eine solche Richtungsanfrage offenbart eine Eigenschaft der eigenen Beobachtungen. Sie enthält keine Fachantwort.

## Gemeinsame und eigene Konstruktion

Wie F6 die acht stärksten eigenen Ausschläge des Senders in der erbetenen Richtung anbieten, bei fehlendem Bedarf die ersten acht. Nach Betrag der Projektion auf zwölf Stellen, Gleichstand nach ursprünglichem Index. In random immer die ersten acht Punkte. Bei erkanntem Bedarf gelten die folgenden Varianten.

- solo. Keine Anfrage oder Übermittlung. Nur 32 eigene Eingänge.
- raw. Die acht Angebote unverändert zur Auswahl stellen.
- borrow. Je Angebot in Übermittlungsreihenfolge die Projektion in der gewünschten Richtung entnehmen. Beim entsprechenden der ersten acht eigenen Eingänge genau diese Komponente ersetzen und wie oben auf den Würfel begrenzen.
- random. Dieselbe Konstruktion mit den ersten acht zufällig angeordneten Partnerpunkten.
- synth. Die Angebote ignorieren. Wie borrow, aber die Komponenten abwechselnd auf −1 und +1 setzen, mit −1 beginnen.
- adaptive. Hauptverfahren. Zuerst borrow konstruieren. Falls weniger als drei der acht konstruierten Punkte den Mindestbetrag erreichen, alle acht durch synth ersetzen.

Zulässig sind nur Punkte mit absoluter Projektion von mindestens 0,6 auf die angefragte Richtung. Daraus höchstens drei unsicherste wählen, mit eigenen Fragen auf acht auffüllen wie F6. Bei fehlendem Bedarf Zusatzprognosen auf den empfangenen Punkten ignorieren. 192 Antworten der eigenen Lehrfunktion, 192 lokale Updates und 960 Auswahlprognosen je Kopf, bei solo 768. Die Lehrfunktion muss konstruierte Situationen bestätigen können. Die Kopfgewichte bleiben getrennt. Das gemeinsame Netz darf keine Änderung erfahren. Ein Austausch konstruierter Antworten ist untersagt.

## Vorabentscheidung

In split für einen eigenständigen Mehrwert der fremden Komponente muss borrow in jeder Welt einen positiven Saldo und mindestens neun Startsiege gegen random, raw und solo erreichen. Gegen synth separat messen, gleiche Schwellen. Für die automatische Wahl je Welt und in split und shared positiver Saldo und mindestens neun Startsiege gegenüber solo. In full sollen beide Gewichte und Entscheidungen mit solo identisch bleiben. Eigene Erzeugung in shared über die gewählte Quelle nachweisen. Der Hauptvergleich verwendet den gemeinsamen Treffer nach 24 Runden. Genauigkeit nach acht und zwölf Runden, Einzelköpfe, Nutzung je Quelle und Kontrollvergleiche getrennt ausweisen. Diese Erweiterung beendet PT11F unabhängig vom Resultat.
