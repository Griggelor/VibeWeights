# PT11ET · Bedarf aus früherer Nutzung

[Vorabplan](PT11ET_PLAN.md) · [Schätzer](../src/vibeweights/traffic11et.py) · [Versuch](../scripts/traffic11et.py) · [Tests](../tests/test_traffic11et.py) · [Daten](evidence/pt11/utility11ep/et.json)

**Der größere Gewinn liegt in der zusätzlichen Beobachtung.** Unter gleichem Unterrichtsbudget löst die neue Auswahl 208,29 von 320 Prüfaufgaben gegenüber 173,21 für den rückblickenden Erfolg bezahlter Fragen in EP. Allein die letzte beobachtete Runde liefert bereits 205,02. Der eigene Beitrag des veränderlichen Gedächtnisses gegenüber dieser einfachen, gleich informierten Kontrolle beträgt 3,27 Treffer. Das sind rund 1,02 Prozentpunkte. Der Hauptvergleich über drei vorab festgelegte Verläufe ist bestanden. Bei gleichmäßiger Nachfrage fehlt der Vorteil.

## Änderung der Architektur

[EP2](PT11EP_RESULTS.md) bewertet nur Themen, die der Lernende kürzlich erfragt hat. Ein lange nicht erfragtes Thema kann wichtig geworden sein. Der bisherige Kontextleser ordnet auch Anfragen zu, deren Rollenbedeutung noch offen ist. ET erhält nach der Wahl der drei Fragen rückblickend die Kontexte der 32 Nutzungen. Es speichert die Häufigkeiten je erkanntem Thema. Weder Rollenziele noch die spätere Prüfung gelangen zum Schätzer. Die zusätzlichen Nutzungen werden in den vier Vergleichsarmen mit Bedarfshistorie gleich behandelt. Die frühere Bewertungsstrecke ist dort ausgeschaltet.

Für jede mögliche Länge des aktuellen Abschnitts hält der Schätzer eine Hypothese. Bestehende Hypothesen teilen sich vor der nächsten informativen Beobachtung 90 Prozent des Gewichts. Die übrigen zehn Prozent gehen an einen Neustart mit je einer virtuellen Beobachtung pro Thema. Die Wahrscheinlichkeit der gesehenen Folge unter jeder Hypothese korrigiert die Gewichte. Der Schätzer integriert über die unbekannten Themenhäufigkeiten mit einer Dirichlet-Verteilung. Die gewichtete Vorhersage bestimmt die Priorität. Gleichstände löst die Warteschlange. Die Neustartwahrscheinlichkeit ist ein einstellbarer Versuchswert. Es gibt keinen vorgegebenen Schaltzeitpunkt und keine fest gelernte Themenrangfolge.

Eine vollständig unzuordenbare Runde liefert keine beobachteten Themen. Sie verlängert den gespeicherten Verlauf, lässt aber die letzte informative Schätzung unverändert. Die Tests prüfen auch diesen Fall. Der Versuchsaufbau ordnet alle 640 Nutzungen je Start zu. Bei anderem Kontextleser oder Geltungsbereich ist eine Neukalibrierung erforderlich. ET kann einen vollständig neuen Kontext allein nicht identifizieren. [EQ](PT11EQ_RESULTS.md) bearbeitet diesen Fall getrennt.

## Ergebnisse auf 16 neuen Starts von 80 bis 95

Gleiche Konstruktion wie EP2. Drei von acht Lernangeboten je Runde. Jeweils zehn Runden Vorlauf und zehn Prüfrunden. Wechsel bedeutet Umkehr ab Runde elf. Bei Rotation ändern sich die Gewichte alle fünf Runden.

| Auswahl | Stabil | Wechsel | Rotation | Gleichverteilt | Mittel ohne Gleichverteilung |
|---|---:|---:|---:|---:|---:|
| ET mit veränderlicher Dauer | 224,75 | 202,50 | 197,63 | 115,94 | 208,29 |
| Nur letzte informative Runde | 220,06 | 200,88 | 194,13 | 116,63 | 205,02 |
| Alle bisherigen Häufigkeiten | 224,75 | 67,44 | 64,88 | 115,31 | 119,02 |
| Häufigkeiten mit drei Runden Halbwertszeit | 224,75 | 163,69 | 153,88 | 116,94 | 180,77 |
| EP aus bewerteten Fragen | 204,25 | 164,94 | 150,44 | 116,19 | 173,21 |
| Bedarf im Unterricht | 135,75 | 105,81 | 114,63 | 119,31 | 118,73 |
| Zufällige offene Frage | 117,31 | 122,63 | 116,06 | 116,13 | 118,67 |

Die Spannen für ET betragen 213–241, 194–214, 185–214 und 97–129. Standardabweichungen 7,12, 5,98, 7,78 und 8,42. Nach der Umkehr sinkt die erste Runde auf durchschnittlich 2,88 Treffer von 32. Die zweite erreicht 20,75. Der Einbruch macht die zeitliche Grenze sichtbar. Die Wahl der ersten betroffenen Fragen konnte den Wechsel noch nicht kennen.

Gegenüber der letzten informativen Runde gewinnt ET bei stabiler Nutzung in zehn Starts, bei Umkehr in neun und bei Rotation in zehn. Über alle drei Verläufe zusammen sind 15 Starts positiv, einer negativ. Die Summe der Differenzen beträgt 157 Treffer auf 15.360 Aufgaben. Lässt man jeweils einen vollständigen Start weg, liegt der Vorteil bei 3,02 bis 3,58 Treffern pro 320 Aufgaben. Diese nachträgliche Robustheitsprüfung ergänzt den vorab bestimmten Mittelwert. Start 86 liegt vier Treffer auf 960 zurück. Bei gleichverteilter Nutzung ist ET in neun von 16 Starts schlechter als die letzte Runde.

## Aufwand und Aussagegrenze

448 Läufe mit jeweils 60 bezahlten Fragen. Keine falsche Zusage, kein Verlust der vier alten Rollen pro Prüfrunde. 8.960 zusätzliche numerische Ereignisse stimmen mit der lexikalischen Wahl einschließlich Enthaltung überein. Alle 256 Läufe der vier gleich informierten Varianten wurden unabhängig anhand der Themenzählungen mit einer zweiten Berechnung über Fakultätsverhältnisse geprüft. Sämtliche Auswahlfolgen und Trefferverläufe stimmten überein.

Für ET werden 640 Kontexte je Lauf erneut durch den Router geschickt. Die Historie mit 20 Häufigkeitsvektoren benötigt als kanonisches JSON 353 bis 372 Byte zusätzlich zum Leser und Rollenverbund. Sie enthält weder Nutztexte noch Zuordnungsprotokoll einzelner Rückmeldungen. Der Unterschied zu den größeren EP-Ständen ist deshalb kein gleichwertiger Kompressionsvergleich. Der Speicher für die vorübergehenden Verteilungen kommt hinzu. Mit jeder informativen Runde wächst die Hypothesenzahl um eins, die Arbeit über einen Kurs quadratisch. Eine Trunkierung ist bisher nicht geprüft.

**Offen bleibt die Trennung von Nachfrage und Lernwert.** Der Versuch verwendet gleich teure, korrekte Antworten und zwei gleich häufige Rollenwörter je Thema. Ein stark nachgefragtes Thema kann eine unzuverlässige Quelle, hohe Kosten oder sehr ungleich verteilte Rollen enthalten. Das nächste Experiment soll diese Unterschiede ohne Zugriff auf zukünftige Aufgaben lernen und gegen die starke Ein-Runden-Kontrolle messen.
