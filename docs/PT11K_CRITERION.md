# PT11K6 · Wie entwickelt ein Kopf seine eigene Bewertung?

21. Dezember 2026 · [Vorabplan K1–5](PT11K_PLAN.md). Die erste Reihe läuft. Die zweite Reihe erhält neue Ausgangsmodelle und Zufallsfolgen. Ihre Hypothesen und Entscheidungen stehen vor ihren Messungen fest.

## Rückblick und Nachbeobachtung

16 neue PT11A-Starts 1421 bis 1436, pt11k6-v1. Dieselben Regeln wie zuvor in Stable, Temporary, Lasting und Turn. Keine verfälschten Übungsantworten. Dieselben Vorschläge, Abschnittsgrenzen, rückblickenden Zeiträume und Erkundungsstärken wie in Adaptive. Die erste Reihe entscheidet über die Anzahl früherer Kontrollrunden. Jetzt entscheidet jeder Kopf zusätzlich, wie lange er eine damalige Alternative **nach der Wahl** beobachten muss, bevor er von ihr lernt.

Der Kopf friert alle Kandidaten des tatsächlich gewählten Zeitraums ein und beobachtet sie auf den nachträglichen Prüfpaaren. Von der Quellrunde an zählen 1, 4 oder 8 Paare. Nach der gewählten Dauer wird der mittlere Brier-Fehler jedes eingefrorenen Kandidaten zum Lernziel. Treffen mehrere Urteile gleichzeitig ein, kommen die ältesten Quellen zuerst, danach die Kandidaten in ihrer ursprünglichen Reihenfolge. Die laufende Wahl bleibt von diesen Antworten unberührt. Unfertige Beobachtungen bleiben offen.

Erst auf dem neunten Paar beurteilt der Kopf, welcher Zeitraum zur Wahl des beständigsten Kandidaten geführt hätte. Für jede Dauer wählt er den geringsten mittleren Fehler auf den ersten 1, 4 oder 8 Paaren. Bei Gleichstand nach zwölf Stellen gilt die Kandidatenreihenfolge. Der Fehler dieses Kandidaten auf dem neunten Paar dient der zukünftigen Dauerwahl. Dieselbe Gewichtung nach Alter und Überraschung wie in K1, ohne Zeitpreis. Bei gleichen Rängen zuerst die kürzere Dauer. Die Wahl der Dauer legt den Lernzeitpunkt fest. Für den Vergleich aller Dauern prüft der Host auch die längeren Alternativen. Es wird keine Ersparnis bei der Rechenzeit vorausgesetzt.

## Die Bewertungsfunktion wächst mit den Fällen

Sie beginnt als unveränderter Fehler des Kandidaten auf dem rückblickenden Kontrollzeitraum. Für jedes Angebot erhält sie dessen Fehler auf dem ganzen Zeitraum und auf den heutigen Kontrollfällen, Überraschung vor dem Üben, Übereinstimmungszustand der Referenz (1 bei Widerspruch), bisherige Wahlhäufigkeit geteilt durch die aktuelle Rundennummer und zwei Indikatoren für Keep und Recall. Pro Kopf wird ein eigenes Netz aus radialen Korrekturtermen aufgebaut. Die Lage, spätere Antworten und der andere Kopf sind keine Merkmale.

Jeder neue Merkmalsvektor mit einem nach zwölf Stellen von null verschiedenen Vorhersagefehler kann ein eigenes Zentrum mit Startgewicht null erzeugen. Aktivierung exp(−0,5 × (Abstand / 0,35)²). Korrigierter Rang ist der ursprüngliche Brier-Fehler plus die Summe der mit den eigenen Gewichten multiplizierten Aktivierungen. Kein Abschneiden auf das Intervall für Wahrscheinlichkeiten. Bei einem abgeschlossenen Urteil ändern sich alle Gewichte gleichzeitig um 0,5 × (Ziel − Rang) × Aktivierung / max(1, Summe der quadrierten Aktivierungen). Rang und Fehler für die Aktualisierung werden mit dem zum Lernzeitpunkt vorhandenen Netz berechnet. Die unabhängige Messgröße Brier und die Prüfaufgaben bleiben unter Kontrolle des Hosts. Die private Bewertungsfunktion darf diese Messlatte nicht selbst verändern.

## Vorabvergleich

- Learned verwendet die private Korrektur mit selbst gewählter Nachbeobachtungsdauer.
- Raw verwendet die bisherige Bewertung von K1–5 auf diesen neuen Starts.
- Instant, Lag4 und Lag8 lernen die vollständige Korrektur mit festem Zeitraum von 1, 4 oder 8 Paaren.
- Scalar verwendet dieselbe freie Dauer und nur den bisherigen Brier-Fehler als Merkmal.

Hauptmaß gemeinsame Treffer nach 32 Runden. Mehrwert des gelernten Bewerters gegenüber Raw, freie Dauer gegenüber allen drei festen Dauern und zusätzliche Merkmale gegenüber Scalar jeweils getrennt beurteilen. Allgemeiner Vorteil nur bei positivem Saldo und mindestens neun von 16 Startsiegen je Lage und zugehörigem Vergleich. Zusätzlich auf demselben erreichten Stand alle vom Rohentscheid abweichenden Entscheidungen mit den danach aufgedeckten Paaren prüfen. Eine bessere Einzelentscheidung beweist keine Überlegenheit des späteren Gesamtverlaufs.

Alle Schutzprüfungen, zeitlich identischen Verläufe und drei Widerrufe aus K1–5 gelten hier für Learned. Ein entzogenes Prüfpaar entwertet jede darauf angewiesene Beobachtung und die zugehörigen Neun-Paar-Vergleiche. Auch ausstehende Urteile und die wachsende Bewertungsfunktion müssen sich aus dem versiegelten Verlauf rekonstruieren lassen. Keine Änderung der Rechte, keine produktive Übernahme.
