# PT11H · Wann gelten meine früheren Erfahrungen noch?

21. Dezember 2026 · Vorabplan nach [PT11G](PT11G_RESULTS.md) auf [1d0a7b33](https://github.com/Griggelor/VibeWeights/commit/1d0a7b3332121dbf406728a2158c0f862b11127e).

## Architekturentscheidung

Die Schule setzt Vergleichsbudgets und die Berechtigung zum Schreiben. Sie soll keine maximale Gedächtnislänge, keine feste Zahl von Alternativen und keine endgültige Breite eines Experten festlegen. Der gemeinsame Stand bleibt unverändert. Alternative Stände entstehen nur privat, mit Herkunft und reproduzierbarem Widerruf. H1–4 isolieren die Wirkung des Gedächtnisses mit dem bisherigen kleinen Kopf. Ein eigener Folgeversuch soll tatsächliches Wachstum messen. Zusätzliche Kapazität muss ihren Nutzen auf neuen Aufgaben zeigen.

## H1 · Was hat sich geändert?

16 neue Starts 1101–1116 ab PT11A spaced96. 32 Runden pro Kopf. Zulässige Tankszenen und Regel für A wie in G. Für B gilt x+y−z > 0. Die ersten 16 Runden beschränken die Beobachtungen von A in z und B in y wie G. Die sechs Versuche verwenden gekoppelte Zufallsreihen. Keine Kennung der Lage, keine künftigen Eingänge oder Fehlerkennzeichen für die Köpfe.

- stable bleibt unverändert.
- menu tauscht ab Runde 17 die beiden eingeschränkten Achsen. Die Regeln bleiben gleich.
- rule kehrt nur für A ab Runde 17 die richtige Antwort um.
- noise verdreht in Runde 13 bis einschließlich 22 bei jedem Kopf je zwei von sechs empfangenen Erstantworten, zufällig ohne Zurücklegen. Die wahre Regel bleibt gleich.
- both kombiniert menu, rule und noise.
- return kehrt die Regel von A ausschließlich in den Runden 17 bis 24 um. Danach gilt wieder die erste Regel.

Pro Kopf und Runde 32 eigene Eingänge. Wie in G die fehlende Achse ermitteln, eigene Ergänzungen erzeugen und die ersten fünf der sechs ausgewählten Fragen nehmen. Einer der fünf Plätze fällt vorab zufällig aus. Zwei neue uneingeschränkte Kontrollfragen und eine Rückfrage ergeben acht bezahlte Anfragen pro Runde. Die drei Ströme für Beobachtungen, Kontrollen und Abschluss bleiben getrennt. Es gibt keinen direkten Austausch zwischen den Köpfen in diesem Versuch. B dient bei Änderungen von A auch als unabhängige Kontrolle.

## H2 · Wem gilt die Rückfrage?

Der Kopf prüft die empfangene Antwort mit dem größten absoluten Abstand zur eigenen vorherigen Prognose. Bei Gleichstand auf zwölf Nachkommastellen die erste. Eine autorisierte zweite Quelle gibt im Versuch die richtige Antwort. Der Kopf darf die eigene Erwartung nicht als Wahrheit einsetzen. random überprüft eine gleichverteilte beantwortete Position. blind verbraucht dieselbe gezielte Rückfrage, verwirft jedoch die Zweitantwort. Alle anderen Verfahren berücksichtigen die gezielte Überprüfung. Unentdeckte Falschantworten bleiben möglich. In noise und both muss adaptive mehr Fehler als random aufdecken und mindestens neun von 16 Starts je Situation gewinnen. Lernwirkung getrennt gegen random und blind prüfen.

## H3 · Welches Gedächtnis hilft?

Die gerade bestätigten zwei Kontrollfälle werden am Stand vor der Übung bewertet. Der eigene mittlere quadratische Fehler wird in zeitlicher Folge erfasst. Nach jeder gültigen Runde alle Trennstellen des aktiven Verlaufs betrachten, die je Seite mindestens zwei gültige Runden lassen. Bei einem Fehleranstieg um d ist der Wert d² × links × rechts / (links + rechts), mit den jeweiligen Anzahlen gültiger Runden. Ist das gerundete Maximum auf zwölf Stellen strikt größer als 0,12, beginnt das aktive Gedächtnis am ersten gültigen rechten Wert, bei Gleichstand so früh wie möglich. Das Protokoll bleibt erhalten. Der Wert 0,12 ist ein vorgegebener Versuchswert. Ein erkannter Anstieg ist noch kein Beweis einer Regeländerung.

adaptive, random und blind verwenden dieses Verfahren. all berücksichtigt alle Kontrollen, short die letzten drei Runden. Wie G6 entscheidet der Kopf über null, einen oder zwei Durchgänge anhand des mittleren quadratischen Fehlers auf den aktiven Kontrollen. Gleichstand wie G6. once übernimmt stets einen Durchgang. Für diese Vergleiche sind die Alternativen identisch. Auswahl und Gedächtnisverwaltung dürfen allgemein auch mehr verarbeiten.

Nach Runde 16, 24 und 32 auf denselben 512 neuen zulässigen Szenen je Start unter der jeweils geltenden wahren Regel prüfen. Nur die Auswertung hat diese Antworten. Primär gemeinsame Treffer nach 32 Runden. Pro Situation Vorteil nur bei positivem Saldo und mindestens neun Startsiegen aus 16. Gegen all und short für rule, both und return getrennt prüfen. Fehlalarme bei stable, menu und noise, Verzögerung, Kontrolllänge, Antwortfehler und Kosten offenlegen. Als eigene Maße den Brier-Fehler der beiden Köpfe am Ende und die unmittelbare Fehlerabnahme der Wahl gegenüber einem Durchgang auf je 64 unabhängigen Diagnosefällen nach jeder Runde berichten. Beide dürfen das Hauptmaß nicht ersetzen.

## H4 · Darf eine frühere Korrektur weiterwirken?

In adaptive die Zweitantwort von A aus Runde 18 entziehen. Auch die beanstandete Erstantwort nicht weiterverwenden. Bei betroffener Kontrolle verfällt das gesamte Paar im Gedächtnis und als Änderungssignal. Ab dem versiegelten Stand 16 die Entscheidung über Rückfragen, Fehlerverlauf, Gedächtnis und Gewichte vollständig neu berechnen. Gegen Neutraining vergleichen, frühere Runden und B bewahren, alte Freigabe zurückweisen. In jedem Start die vollständige Ausgangsbasis und alle 1.024 früheren Entscheidungen prüfen. Keine automatische Übernahme in den Weltbildkern, kein Klassenwechsel.
