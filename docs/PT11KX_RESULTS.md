# PT11KX · Erfahrungen anderer Schulen zur gleichen Gewichtsquelle

[Plan](PT11KX_PLAN.md) · [Festlegung vor der Messung](https://github.com/Griggelor/VibeWeights/commit/c99cffe4ac108d0f07dc53d01b2fed0b1f7b502b) · [Regler](../src/vibeweights/peers11kx.py) · [Ablauf](../scripts/peers11kx.py) · [Entwicklungsdaten](evidence/pt11/peer11kx/kx.json) · [Bestätigung](PT11KY_RESULTS.md)

Die gemeinsame Bewertung ordnet Folgen einer exakten, anonymen Gewichtsrevision zu. Jede frühere Schule meldet für jeden der acht Eingriffe Reparaturen und Schäden relativ zum Eigenkopf. Abgezogen wird der erwartete Effekt bei gleicher Unterrichtsmenge. Erst der Abschluss der ganzen Schule macht diese Differenzen für den nächsten Empfänger sichtbar. Eine neue Quelle startet wieder mit der bisherigen KR-Wahl.

Die Quellenerfahrung wird aus Folgen gelernt. Die Rechenregel, die acht Eingriffe und die Laborpreise sind vorgegeben. Gegenwärtig entstehen die Urteile aus der vollständigen Vergleichsrechnung. Das ist erheblich mehr Information als das Ergebnis einer einzigen selbst gewählten Antwort.

## Entwicklung mit KS

Vier Gebergruppen mit je vier Schulen, 1.024 unterschiedliche Fragen und 3.072 Anwendungen. Beim einfachen Preis erzielt die gemeinsame Bewertung 949 Treffer gegenüber lokal 918, KR 951 und Alter 956. Die vertauschte Bewertung erzielt 927. Gegen lokal gewinnt die gemeinsame Bewertung drei der vier Gruppen, nach Abzug der beiden besten Beiträge bleiben −2. Bei Preis vier ergeben 18 Reparaturen und fünf Schäden einen Saldo von −2. KR erreicht null, Alter +2. Diese Entwicklungsmessung verwendet bereits bekannte Eingaben.

## Gegenprüfung und Korrektur

Das [erste Verfahren](https://github.com/Griggelor/VibeWeights/commit/88bf74b0a8d9fe84576d162b17ab8ee45daea799) erkannte gleiche Pakete bereits unabhängig von der Reihenfolge. Die vollständige Zuordnung löste Gleichstände noch nach Lieferreihenfolge auf. Bei einer künstlichen orthogonalen Bank meldete dieselbe Quelle einmal 14 Reparaturen und bei Umkehr zwei Schäden. Auch die nächste Schule wählte aufgrund der unterschiedlichen Erfahrung einen anderen Weg. Das ist für die Verlässlichkeit der gemeinsamen Messung erheblich.

Außerdem akzeptierte der direkte Familienaufruf 64 identische spätere Fragen bei unterschiedlichen Startbeispielen. Die vorgelagerte Datenauswahl hatte dies in den realen Läufen verhindert. Die Trennung wird nun zusätzlich am Familieneingang geprüft. Das Gremium erhält ausschließlich Herkunftsmerkmale der Anfangslehre. Geteilte lokale Lehrer müssen bei einer Übertragung auf andere Umgebungen durch die aufrufende Instanz als gemeinsame Herkunft markiert werden. Verbundene Herkunftsgruppen zählen einmal, einschließlich transitiver Kopien. Diejenige des Empfängers ist ausgeschlossen.

[Reparatur](https://github.com/Griggelor/VibeWeights/commit/b88a39a4693ae4a62500eb43d5dffbec08e49265) mit kanonischer Reihenfolge vor dem Zusammenbau, entsprechend unabhängiger Sortierung im Prüfer und den beiden [Regressionsfällen](../tests/test_peers11kx.py). [Erneuter Originallauf](https://github.com/Griggelor/VibeWeights/actions/runs/53038019245) reproduziert beide veröffentlichten Ergebnisdateien bytegleich. Die Reparatur ändert die untersuchten Gegenbeispiele und lässt die Ergebnisse von KX und KY bestehen.
