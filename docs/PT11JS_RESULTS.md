# PT11JS · Regressionsgewichte zwischen unabhängigen Sprachschulen

[Plan und Quelle](PT11JS_PLAN.md) · [Gewichtszuordnung](../src/vibeweights/assignment11js.py) · [Schulen](../scripts/banking11js.py) · [Archiv](evidence/pt11/transfer11ji/js.json) · [Nachrechnung](evidence/pt11/transfer11ji/verify_js.py) · [Auswertung](evidence/pt11/transfer11ji/report_js.py) · [Werkzeug](PT11JV_RESULTS.md)

**3.761 von 4.928 Anwendungen gegenüber 3.438 bei der stärkeren lokalen Regression und 3.788 beim gemeinsamen Training.** Die Differenz zur stärkeren lokalen Kontrolle beträgt 323 Treffer und 6,55 Prozentpunkte. Vier von vier Schulen gewinnen. Die globale Zuordnung gewinnt gegen die einfachere gierige nur zwei Antworten in einer Schule. In den übrigen drei herrscht Gleichstand. Die vorgegebene stärkere Behauptung über den Wert der globalen Paarung scheitert damit.

## JS.1–8 · Was übertragen wurde

Banking77, PolyAI, Casanueva et al., 2020. Die 77 englischen Anliegen sind semantisch nahe beieinander. Der Versuch klassifiziert Texte. Gemeinsame Merkmalsdefinition und die Bedeutung aller 77 Klassen vorausgesetzt. Vor sämtlichen Auslosungen exakte Merkmalswiederholungen in Dateireihenfolge entfernt, Training zuerst. 9.939 und 3.016 verschiedene Fälle. 16 je Klasse aus der Prüfung, 1.232 verschiedene Anfragen. Vier Auslosungen 27840–27843 derselben Prüfung mit je zwei getrennten Zehnergruppen von Lehrbeispielen und vier eigenen pro Klasse. Später acht eigene je Klasse hinzufügen.

Jeder Lerner bestimmt seine eigenen Regressionskoeffizienten zu 77 gleichzeitigen Zielen. Die Strafe entspricht der mittleren quadratischen Eingabelänge. Jede gerundete Klassenzeile auf 32.768 normieren. Den beiden Gebern verschiedene zyklische Umordnungen geben. Der Empfänger bestimmt für jeden unabhängig die vollständige Zuordnung mit der größten Summe der Skalarprodukte. Die Gleichheit der erreichten Summe mit der dualen Grenze prüft das Optimum. Das besagt nur, dass keine andere zulässige Paarung die Zielfunktion verbessert. Richtige Bedeutung und höhere Prüfleistung müssen getrennt gemessen werden.

Eine eigene und zwei zugeordnete Zeilen gehen durch Addition in je eine neue Zeile ein. Nur diese 77 Ausgänge sind im Einsatzkopf. Die Inputs der fremden Schulen stehen dem Empfänger im Hauptweg nicht zur Verfügung. Beim Vergleich mit korrekter Zuordnung kennt nur die Auswertung die wahren Klassenplätze. Die Messung vor jedem zusätzlichen Unterricht bindet zunächst alle 616 eigenen Vorhersagen je Schule und Lage.

| Treffer von 4.928 | Richtige Reihenfolge | 38 vertauscht | 77 vertauscht |
|---|---:|---:|---:|
| Global vor Revision | 3.630 | 3.630 | 3.630 |
| Lokale Regression vor Revision, roh | 2.706 | 2.706 | 2.706 |
| Globale Paarung nach Revision | 3.761 | 3.761 | 3.761 |
| Lokale Regression, roh | 3.429 | 3.429 | 3.429 |
| Lokale Regression, normiert | 3.438 | 3.438 | 3.438 |
| Gemeldete Reihenfolge | 3.761 | 2.915 | 1.139 |
| Gierige Paarung | 3.759 | 3.759 | 3.759 |
| Gegenseitig eindeutige Paarung mit Rückfall | 3.755 | 3.738 | 3.671 |
| Eingefrorene globale Paarung | 3.742 | 3.742 | 3.742 |
| Optimale Paarung nach Schwerpunkt, Regressionszeilen | 3.761 | 3.761 | 3.761 |
| JO nur mit Schwerpunkten | 3.322 | 3.312 | 3.308 |
| Nur zugeordnete Geber | 3.628 | 3.628 | 3.628 |
| Gemeinsame Regression mit allen Beispielen | 3.788 | 3.788 | 3.788 |

## JS.9–13 · Wie stabil der Effekt ist

Vor der Revision treffen 610 von 616 Zuordnungen je Lage den richtigen Ursprung, danach alle 616. Bei der gierigen Zuordnung 596 und 614, bei globaler Zuordnung nach Schwerpunkt 596 und 616. Die umgeordneten Angebote ergeben in jeder Schule identische Hauptgewichte. Die drei Lagen sind daher eine Prüfung der Invarianz und zählen je Schule nur einmal. Unter korrekten Meldungen gehen anfangs gegenüber der gemeldeten Reihenfolge 21 Treffer verloren. Die Revision verbessert das Ergebnis um 19 gegenüber der eingefrorenen Zuordnung mit derselben neuen lokalen Zeile.

Beim Einzelentzug bleiben je nach entfernter Quelle 3.657 bzw. 3.649 Treffer, beim vollständigen Entzug exakt die 3.438 des normierten eigenen Kopfes. Der Kopf ohne Geber, lokale Beispiele und Lerncode im Einsatzprozess ist 630.796 Bytes groß. Für die spätere Bearbeitung sind die lokalen Gewichte und Einzelbeiträge getrennt vorzuhalten. Zwei Eingänge im gleichen unkodierten JO-Format hätten gemeinsam 1.261.592 Bytes. Im [CLI-Nachlauf](PT11JV_RESULTS.md) benötigt der tatsächliche namenlose Export mit Base64 und Formatdaten je 841.235 Bytes.

Die Zusammenführung der vollen Merkmalsprodukte und der Klassensummen in der zentralen Kontrolle ergibt dieselben gerundeten Regressionszeilen wie das gemeinsame Training. Bei 64-Bit-Ganzzahlen braucht diese Darstellung pro Geber rechnerisch 34.816.008 Bytes einschließlich Anzahl. Diese wurde im Speicher nachgerechnet, eine Übertragung solcher Pakete fand nicht statt. Die produktbezogenen Summen enthalten sensible Informationen. Keine Annahme der Vertraulichkeit.

## JS.14–15 · Fehler und Gegenproben

Beim Addieren inkompatibler Quellstatistiken akzeptierte NumPy die automatische Erweiterung einer 1 × 1-Matrix auf 3 × 3. Auch ungültige Anzahlen, Datentypen und unmögliche Werte waren zulässig. [Tests vor Korrektur rot](../tests/test_assignment11js.py). Jetzt gleiche Dimensionen, positive Mengen, Datentypen, Symmetrie, Wertebereiche, notwendige Summenbeziehungen und die Schranke für Kreuzprodukte prüfen. Das beweist keine authentische Datenerhebung. Die Kontrolle bleibt intern. Alle Versuche verwenden selbst gebildete homogene Matrizen. Die vollständige Neuberechnung blieb nach beiden Änderungen bytegleich.

Ausführung 36,080 s, optimiert 38,212 s, nach letzter Härtung 55,942 s. Unabhängige Rechnung in 30,649 s mit anderem Zuordnungslöser. Kleine vollständig aufgezählte Permutationen prüfen beide Löser, 14 manipulierte Archivfelder abgewiesen. Keine allgemeine Aussage über offene Klassensätze. Die [Folgeprüfung JU](PT11JU_RESULTS.md) zeigt den Schaden ungeprüft vollständiger Zuordnung.
