# PT11DE · Wortgewichte ohne zusätzlichen Quantisierungsfehler

[Festlegung](PT11DE_PLAN.md) · [Implementierung](../src/vibeweights/exact11de.py) · [Nachbau](COURSE11CY.md) · [Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/52112971105) · [Messdaten](evidence/pt11/context11cy/demand.json)

**Der größere, bei Bedarf gelesene Experte erhält alle bisherigen Entscheidungen.** Die Datei beansprucht 55.263.902 Byte. Die ursprüngliche 32-MiB-Grenze von [DD](PT11DD_RESULTS.md) gilt für den dortigen Kompressionsversuch und wurde dort qualitativ verfehlt. DE ist eine separate Alternative für die Forschung mit höherem Platzbedarf. Sie bewahrt die W8-Codes und BF16-Parameter des veröffentlichten R2. Das ist keine Wiederherstellung von Werten vor der ursprünglichen Quantisierung.

## Was tatsächlich übernommen wurde

Aus Basisdatei und Tokenrangliste entstehen 25.301 Einträge für kleingeschriebene Einzelwörter, ohne Leerzeichen. Das lokale Paket enthält zusätzlich die 32 × 4 Klassengewichte aus dem eigenen Unterricht. Alle übernommenen Codes und Parameter wurden vor dem endgültigen Ablegen bitweise mit den entsprechenden Quellzeilen verglichen. Nach Entfernen des Spenders liefen zwei getrennte Prozesse ohne Unterricht oder externes Modell. Prüfsumme des erzeugten Pakets auf dem Referenzsystem

```text
af645d8c41cb7c879ab39caf5dc9947d68b72299cbda9ef9d4283006962095c4
```

Der Empfänger prüft beim Öffnen die vollständigen 55.263.902 Byte und lädt den 208.502 Byte großen Deskriptor. Danach liest er nur die benötigten Zeilen mit je 2.176 Byte. Ein einmaliger Durchgang über die 96 DC-Verben benötigt 210 Zeilenzugriffe, über die 64 DD-Verben weitere 134. Zusammen 748.544 Nutzbytes. Die nachfolgenden Einzeltests prüfen jede Gruppe in 64 Präsentationen erneut ohne Cache. Samt Kontrollen wurden insgesamt 48.655.360 Nutzbytes pro Prozess gelesen. Diese Zahlen sind keine Messung des residenten Speichers, der Datenträgerzugriffe des Betriebssystems oder der Startzeit.

| Liste | Richtige Zuordnungen | Richtige Schlussvarianten | Unbegründete Aussagen | Abweichungen zur ungekürzten Einbettung |
|---|---:|---:|---:|---:|
| DC | 20/24 | 1.408/1.536 | 128 | 0 |
| DD | 13/16 | 928/1.024 | 96 | 0 |

Die beiden Entscheidungsprüfsummen und die sieben falsch zugeordneten Gruppen bleiben erhalten. Dies ist ein Reproduktionsergebnis auf bekannten Aufgaben. Die erste Überprüfung des semantischen Nutzens steht in [DC](PT11DC_RESULTS.md), die zweite in [DD](PT11DD_RESULTS.md).

## Wann lohnt eine Rückfrage?

Für jede Präsentation berechnet der Empfänger beide möglichen Schlussklassen, solange noch unklar ist, welches beobachtete Verb zu welcher Bedingung gehört. In 1.280 von 2.560 Präsentationen ergab sich bei beiden Zuordnungen dieselbe korrekte Antwort. In der anderen Hälfte mussten die Zuordnungen geklärt werden. Eine simulierte korrekte Bestätigung löste diese 1.280 Fälle, eine stets falsche Bestätigung machte alle 1.280 falsch. Dieses Verhältnis folgt aus der ausgewogenen Konstruktion. Eine echte Nachfrage, eine verlässliche Quelle oder ein autonomer Diskurs sind dadurch nicht belegt.

Die Schlussalternativen sind nur vollständig, wenn zwei verschiedene Handlungen, zwei Personen und genau eine bijektive Zuordnung vorliegen. Bei unbekannten oder zusätzlichen Handlungen ist diese Annahme riskant. [Die nächste Prüfung](BACKLOG.md) muss solche Fälle einschließen. Bis dahin bleibt der Experte außerhalb der aktiven Population.
