# PT09B und E · Welche Antworten hängen an einem Beleg?

[Versuchsplan](PT09_10_PLAN.md) · [Messdaten mit Einzelantworten](evidence/pt09/core09.json) · [Gesamtergebnisse](PT09_10_RESULTS.md)

Der Beleg für Ada in Nord trägt drei Antworten. Zieht man ihn zurück, verliert das System die direkte Zuordnung zu Stern sowie die beiden daraus abgeleiteten Wege nach Tal und Wald. Ben und Clara bleiben erreichbar. Auch die gleichnamige Ada in Sued behält ihre eigene Antwort Hafen. Diese zusätzliche sechste Kontrollfrage ergänzt die fünf geplanten Abfragen. Der Versuch ermittelt die Reichweite eines Widerrufs innerhalb eines festgelegten Fragenbestands. Eine selten abgefragte Fähigkeit kann trotz geringer Reichweite unverzichtbar sein.

| Einzeln entzogener Beleg | Vorhersage aus Elternkanten | Geänderte Antworten | Nach Rückkehr zur Sicherung wie zuvor |
| --- | ---: | ---: | ---: |
| Ada in Nord | 3 | 3 | 6/6 |
| Ben | 1 | 1 | 6/6 |
| Clara | 1 | 1 | 6/6 |

`measure_evidence_impact` erhält das private Buch, die ID eines lebenden atomaren Belegs, eine feste Folge aus Name, Gruppe, Welt, Pfad und Schlüssel sowie die logische Zeit. Es erstellt getrennte SQLite-Kopien für Ausgangslage, Eingriff und Wiederherstellung. Es liest die Antworten über die Projektion des Revisionsbuchs. Die direkte Zuordnung kommt aus Gewichtsseiten, mehrstufige Schlüsse aus dem abgeleiteten Index. Die Vorhersage beruht auf den registrierten Abhängigkeiten. Damit bleibt die Bedeutung einzelner neuronaler Parameter offen. Die Originaldaten und die Uhr bleiben beim Eingriff unverändert. Bücher mit angehängtem Klassenjournal werden für diesen Eingriff abgewiesen.

## Verdichtung und zeitliche Gültigkeit

| Darstellung | Bytes | Datensätze | Einzelne Zeugnisse |
| --- | ---: | ---: | ---: |
| UTF-8-JSON | 2.704 | 8 | 12 |
| zlib, Stufe 9 | 417 | 8 | 12 |
| Erste Hälfte der Datensätze als JSON | 1.662 | 4 | 8 |

`compact_evidence` sichert den aktiven Ausschnitt mit Elternreferenzen. Der Bytevergleich beschreibt genau diesen kleinen und stark repetitiven Ausschnitt. Die naive Kürzung hängt von der Reihenfolge ab. Die vollständige Historie bleibt im ursprünglichen Journal. Die Kompression verändert keine Bedeutung und erlernt keine neuen allgemeinen Regeln.

`revalidate_compact` prüft Format, Umfang, Bereich, Zeit, aktuelle Revision und alle Eltern erneut am vertrauenswürdigen Original. Nach Widerruf von Ada sind drei der acht Datensätze überholt. Nach Fristablauf bei Clara kommt ein vierter hinzu. Die Folgeeingriffe prüfen auch Anfragen ohne gültige Antwort. Das Archiv schreibt nichts zurück. Bei Änderungen oder fortgeschrittener Uhr erneut validieren. Gleiche lokale IDs und derselbe Bereich könnten in anderen Datenbanken vorkommen. Für die [Schulübergabe](../scripts/trial_bridge10.py) bindet der Host die erwarteten Aufgaben und prüft das vollständige Archiv vor und nach der Auswahl.

[Implementierung](../src/vibeweights/core09.py) · [Versuch](../scripts/trial_core09.py) · [Tests](../tests/test_core09.py)
