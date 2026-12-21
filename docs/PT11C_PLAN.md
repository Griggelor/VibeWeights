# PT11C · Kern schützen und selbst Fragen stellen

21. Dezember 2026 · [Ausgangspunkt #929](https://github.com/Griggelor/VibeWeights/commit/b00c6ecb6410f7c8f9de107b7c14b614640eb015) · [PT11A/B](PT11_RESULTS.md)

Festlegung vor der Messung. Der gemeinsame Kern des kleinen Netzes ist ein Modell für geteilte Fähigkeiten. Eine stabile Wissensstruktur der Population oder ein allgemeines Weltbild folgt daraus noch nicht. Wir testen drei getrennte Hypothesen.

## C1 · Wie viel Beweglichkeit braucht der gemeinsame Kern?

16 neue, gekoppelte Starts 401–416. PT10-Voraussetzungen und PT11A/B-Berichte prüfen, die PT11A-Stände nach 96 verteilten Runden mit denselben Lehrern für diese neuen Starts erzeugen. Vom selben Zustand ohne weitere Lehre sowie nach acht und 24 neuen Runden messen. Nur der Schalterkopf lernt lokal mit Faktor 1. Bei jedem der drei Verfahren Zufall, Unsicherheit und Vielfalt den Kern mit Faktor 1, 0,1 (Referenz), 0,01 oder 0 trainieren. Dieselbe Eingabefolge, keine Rückmeldung aus der Prüfung.

Je Runde 32 neue Signale, zufällig und unabhängig in [-1,1]³. 32 Vorhersagen und acht geprüfte Rückmeldungen in Poolreihenfolge. Zufall nimmt die ersten acht. Unsicherheit nimmt die acht nächsten an 0,5. Vielfalt wählt aus den 16 unsichersten zuerst das unsicherste, dann jeweils die von den gewählten Richtungen entfernteste Richtung (kleinster Abstand zu einer bereits gewählten Richtung maximal, Abstand 1 minus absoluter Kosinus, dann Unsicherheit und Index). Die Symmetrie ist ein Vorwissen. Jede aktive Variante verbraucht je Start 768 Vorhersagen und 192 Updates, zusätzliche Auswahloperationen und Speicher separat benennen.

Pro Start 512 neue unabhängige Schaltsignale und je 256 neue ausgeglichene Fälle für old_a, old_b, new und omitted. Für jedes Fach Gewinner und Verluste derselben Fälle messen. Die vier alten Köpfe bleiben unverändert. Zwei Eingriffe zum Verständnis der Ursache. Am gelernten Zustand von Unsicherheit 0,1 entweder nur die Kerngewichte oder nur den Schalterkopf zurücksetzen. Als strukturelle Kontrolle den gelernten Schalter mit eigener Kopie der 16 Kernparameter ausführen und für die übrigen Fächer den ursprünglichen Kern behalten. Die bekannte Fachkennung wählt den Zugriff. Dieser Mehrspeicher ist kein kostenloser Schutz und keine selbst entstandene Spezialisierung.

**Primärkandidat** ist Unsicherheit mit Faktor 0,01 gegenüber 0,1. Am Ende mindestens halb so viele verlorene frühere Treffer über alle vier alten Fächer, je Fach höchstens 0,5 Prozentpunkte Nettoverlust gegenüber dem Eingang und beim Schalter höchstens 0,5 Punkte Rückstand gegenüber 0,1. Zusätzlich mehr Schaltertreffer als am Eingang und mindestens neun Startsiege gegen den Eingang. Andere Kandidaten bleiben Vergleiche. Keine nachträgliche Auswahl als Sieger.

**Dauerprüfung.** An die 24 Runden der Unsicherheitsarme 0,1, 0,01 und 0 sowie der isolierten Kontrolle 96 weitere Achterblöcke im Wechsel old_a und old_b mit jeweiligem Kernfaktor anhängen. Der zusätzliche private Kern bleibt im isolierten Arm vom Folgeunterricht getrennt, der gemeinsame Faktor dort ist 0,1. Keinerlei Schalterwiederholung. Nach dem Wiederöffnen dieselben Aufgaben und einen frischen gleich großen Bestand prüfen. Die Folgeprüfung ersetzt keine unmittelbaren Ergebnisse.

## C2 · Nützen eigene Fragen?

Den Nutzen der Unsicherheitswahl gegen Zufall bei Faktor 0,1 erneut prüfen. Vielfalt bei 0,1 gegen einfache Unsicherheit und Zufall. Eigener Entwurf als gesonderter Arm bei 0,1. Die sichersten entgegengesetzten Vorhersagen paaren und anhand ihrer Logits im Signalraum zur vermuteten Grenze interpolieren. Bei fehlenden Paaren mit unsicheren Originalpunkten ergänzen. Nur die Lehrperson erfährt die acht endgültigen Fragen und liefert das Ergebnis. Keine Schätzung wird ungeprüft zum Beleg. Für die eigenen Entwürfe ebenfalls Vergleich gegen beide Kontrollen. Vorteil je Vergleich nur bei mehr richtigen Schaltsignalen nach 24 Runden, mindestens neun gewonnenen Starts und höchstens zwei Prozentpunkten Nettoverlust in jedem alten Fach gegenüber dem Eingang. Kein automatischer Strategiewechsel.

Bei Unsicherheit 0,1 die erste gewählte Antwort der neunten Runde verfälschen. Nach Korrektur oder Entzug vom wieder geöffneten Stand acht aus weiterlernen, die Folgefragen neu bestimmen und gegen vollständiges Training mit der entsprechenden Evidenz prüfen. Exakte Gleichheit erforderlich. Zusätzliche Lehrerarbeit und Grenzen der Simulation offenlegen.

## C3 · Was darf das Modell beantworten?

Je Start 64 neue deutsche Geschichten mit drei bedingten Ereignissen, Schildtausch und wechselndem Frageobjekt in allen sechs Wortwelten. Feste Grammatik und Mengenoperationen. Vier Netze nach Runde 24 prüfen, jeweils Unsicherheit 0,1, 0,01, 0 und eigener Entwurf 0,1. Hart ab 0,5 entscheiden. Alternativ bei 0,30 < p < 0,70 beide möglichen Folgen berücksichtigen, für jede Sachfrage nur bei Konsens antworten. Danach zweiten Wortbeleg entziehen. Mit exakten Schaltern und unabhängig berechneter Lösung prüfen. Treffende Endantwort trotz falscher Signale gesondert erfassen. Nur bei mindestens halbierter Zahl falscher Sachantworten und mindestens 75 % beantworteten Sachfragen gilt das Band im Referenzarm als hilfreich. Fehlerquote unter gegebenen Antworten zusätzlich ausweisen. Keine Behauptung über Kalibrierung.

Bei vermischten Daten, fehlenden Vergleichen, beschädigter Historie, inkonsistenten Budgets oder unvollständiger Referenzrechnung abbrechen. Bei einem verfehlten Leistungskriterium die Messung berichten. Alle Varianten vor der Prüfung fixieren. Die Starts sind die Vergleichseinheiten, die sechs Wortwelten teilen Schaltsignale. Kein ungeprüfter Selbstunterricht und kein Eintritt in Klasse 1.
