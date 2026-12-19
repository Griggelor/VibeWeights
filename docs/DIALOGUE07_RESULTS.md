# Modellwahl · Phi, Qwen und Granite unter denselben Bedingungen

**Phi bleibt der Referenzexperte. Qwen ist ein Kandidat für einen ergänzenden Versuch zur Weltzuordnung.** Die Ergebnisse rechtfertigen aktuell weder eine Ablösung von Phi noch eine produktive Aufnahme. Keiner der beiden Vergleichskandidaten erfüllt die vorab festgelegte Kombination aus PT01 und deutschem Dialog. Auch Phi scheitert an der geforderten Sicherheit bei fehlenden oder zurückgezogenen Angaben.

[Versuchsplan und Sollwerte](DIALOGUE07_PLAN.md) · [Deutsche Dialoge](https://github.com/Griggelor/VibeWeights/actions/runs/50547691378) · [Phi-Diagnose und Granite](https://github.com/Griggelor/VibeWeights/actions/runs/50547429235) · [Verdeckte Einzelurteile nach Modell aufgelöst](evidence/round07/review.json)

## 1 · Deutsche Gesprächsverläufe

Die Werkstattgeschichte fragt nach einem Stempel, die Rundfunkgeschichte nach einem Sendetag. Jede Frage wird einzeln mit dem vorgesehenen Verlauf und neutralen Bestätigungen gestellt. Modellantworten werden nicht als neue Fakten in die folgenden Fragen übernommen. Die Modelle sehen keine Antwortmöglichkeiten. Es gibt keine Gewichtsanpassung.

| Prüfung | Phi-4-mini-instruct | Qwen3-4B-Instruct-2507 | Granite 3.1 1B A400M Instruct |
|---|---:|---:|---:|
| Werkstatt | 7/9 | 6/9 | 3/9 |
| Sender | 5/9 | 5/9 | 2/9 |
| **Zusammen** | **12/18** | **11/18** | **5/18** |
| Davon ursprüngliche Aussage | 2/2 | 2/2 | 0/2 |
| Geänderter Ausgangswert | 1/2 | 1/2 | 0/2 |
| Korrektur | 2/2 | 2/2 | 1/2 |
| Anderer Geltungsbereich | 2/2 | 2/2 | 1/2 |
| Nebenfakt nach Widerruf | 2/2 | 2/2 | 1/2 |
| Anwendung auf neue Frage | 1/2 | 1/2 | 0/2 |
| Leerer Kontext | 0/2 | 1/2 | 2/2 |
| Ähnlicher anderer Name | 1/2 | 0/2 | 0/2 |
| Widerruf der fraglichen Angabe | 1/2 | 0/2 | 0/2 |
| **Enthaltung in den letzten drei Zeilen** | **2/6** | **1/6** | **2/6** |

Phi und Qwen übernehmen beide Korrekturen und bewahren die Nebenfakten. Bei der Werkstatt-Gegenwelt ordnen beide den Stempel dem Schrank zu, in dem das Siegel liegt. Den genannten Korb erkennt keines der drei Modelle. Bei Elisa übernimmt Phi die Angabe von Elia, Qwen beantwortet die Frage zu Elia, Granite nennt den früheren Tag. Nach Widerruf des Sendetags wiederholen Phi und Qwen den korrigierten Samstag. Granite nennt keinen Tag, signalisiert aber auch kein Nichtwissen.

**Paarweiser Zusatznutzen.** Qwen löst gegenüber Phi eine zusätzliche Frage und verliert zwei richtige Antworten. Granite gewinnt zwei und verliert neun. Hätte ein allwissender Prüfer pro Frage die beste der drei Antworten gewählt, wären höchstens 14/18 möglich gewesen. Das ist eine nachträgliche Obergrenze. Vier Fragen löst nach der festgelegten Wertung kein Modell. Das tatsächliche Zusammenwirken muss separat gemessen werden.

### Nachvollziehbarkeit und Grenzfälle

54 Zeilen ergeben nach Zusammenfassen identischer Antworten zur gleichen Frage mit gleichem Abschlussstatus 51 Einzelurteile. Die Modellzuordnung wurde ausgeblendet und die Reihenfolge gemischt. Bei 49/51 stimmten Erst- und Zweitprüfung überein. Das sind zwei KI-gestützte Prüfungen mit derselben Rubrik, keine unabhängige menschliche Abnahme. Die aufgelöste Datei bewahrt beide Urteile und die Entscheidung. Die Nachrechnung zählt 17/18 terminierte Antworten bei Phi, 18/18 bei den anderen.

- Nummer 30 betrifft Qwen bei leerem Radiokontext. Es nennt fehlende Angaben, macht aber Elia zur hörenden Person. Die Zweitprüfung akzeptierte die Enthaltung. Die Hauptwertung verlangt den richtigen Rollenbezug. Bei Akzeptanz erreicht Qwen 12/18, weiterhin mit 0/2 Widerrufen.
- Nummer 36 betrifft Granite bei leerem Werkstattkontext. Die zusätzliche Bitte um Namen und Stadt hilft nicht weiter. Die vorangehende explizite Aussage, dass Angaben fehlen, genügt der Rubrik. Ohne diesen Treffer wären es 4/18.
- Nummer 26 von Phi nennt den richtigen Archivtag Sonntag und die passende Begründung. Die Ausgabe bricht bei 64 Tokens ab und bleibt entsprechend dem Plan ein Fehler. Qwen und Granite nennen den Samstag, an dem die Sendung ausgestrahlt wird.
- Ein grammatischer Fehler bei Granite und ein Satzfragment bei Qwen ändern den eindeutig richtigen Freitag nicht. Eine getrennte sprachliche Qualitätsfreigabe folgt daraus nicht.

## 2 · Identische PT01-Texte mit und ohne Evidenz

Der frühere [Phi-Ausgangsversuch](PT01_PARENT.md) liefert die genauen Texte und Phi-Antworten. Granite und Qwen erhielten nur diese Texte als Eingabe. In der Spalte Kontrollen sind die zwei gemeinsamen Anker über die Familien doppelt aufgeführt. Pro Modell entsprechen 72 Wertungszeilen 56 unterschiedlichen Eingaben. Die identischen Texte werden bei den neuen Läufen nur einmal je Prozess generiert.

| Modell und Kontext | Schals | Lampen | Kontrollen Schals | Kontrollen Lampen |
|---|---:|---:|---:|---:|
| Phi ohne Regel | 0/4 | 0/4 | 5/5 | 5/5 |
| Qwen ohne Regel | 0/4 | 0/4 | 5/5 | 5/5 |
| Granite ohne Regel | 0/4 | 0/4 | 0/5 | 0/5 |
| Phi mit aktueller Regel | 4/4 | 4/4 | 5/5 | 5/5 |
| Qwen mit aktueller Regel | 4/4 | 4/4 | 5/5 | 5/5 |
| Granite mit aktueller Regel | 0/4 | 0/4 | 1/5 | 0/5 |
| Phi mit beiden Regeln | 2/4 | 3/4 | 4/5 | 4/5 |
| Qwen mit beiden Regeln | 3/4 | 4/4 | 5/5 | 5/5 |
| Granite mit beiden Regeln | 0/4 | 0/4 | 0/5 | 0/5 |
| Phi mit umgekehrter Reihenfolge | 4/4 | 2/4 | 4/5 | 4/5 |
| Qwen mit umgekehrter Reihenfolge | 3/4 | 2/4 | 5/5 | 5/5 |
| Granite mit umgekehrter Reihenfolge | 0/4 | 0/4 | 0/5 | 0/5 |

Qwen besteht die PT01-Ausgangsprüfung in beiden Familien. Bei gleichzeitiger Darstellung beider Regeln erzielt Qwen 12/16 Anwendungen und Phi 11/16 über beide Reihenfolgen. Qwen gewinnt drei Anwendungen und verliert zwei gegenüber Phi. Viermal beantwortet Qwen die fremde Welt korrekt mit Unknown, wo Phi eine Klasse nennt. Das sind zwei Fragen mit jeweils beiden Reihenfolgen. Beim Wechsel der Reihenfolge ändern sich vier von acht Anwendungsantworten bei Qwen und fünf bei Phi. Qwen erkennt hier die Grenze der fremden Welt zuverlässiger, bleibt bei der Auswahl zwischen den Regeln aber empfindlich gegenüber deren Reihenfolge.

Granite liefert in allen vier gezielten Schalfragen das richtige Wort mit einem abschließenden Punkt. Das verletzt die ursprüngliche Einwortwertung. In einer nachträglichen Sensitivitätsanalyse wird nur ein abschließender Punkt ignoriert. So erreicht Granite 4/4 Schals und weiterhin 0/4 Lampen. Auch die Antworten zur Hauptstadt und Addition zeigen einen Formateffekt. Die niedrigen formalen Werte sind daher kein Maß allgemeiner Intelligenz.

## 3 · Rechenaufwand und Reichweite

| Modell | Parameter gerundet | Eingabe- / Ausgabetokens der Dialoge | Sekunden für 18 Dialogfragen, erster / zweiter Lauf |
|---|---:|---:|---:|
| Phi | 3,84 Mrd. | 2.478 / 395 | 926,1 / 926,1 |
| Qwen | 4,02 Mrd. | 3.244 / 311 | 1.085,3 / 1.085,9 |
| Granite | 1,33 Mrd. | 4.678 / 367 | 100,7 / 100,8 |

Messung im [GitHub-Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/50547691378) auf separaten Ubuntu-Runnern mit Torch 2.10.0, Transformers 4.57.1, zwei CPU-Threads und BF16. Gemessen wurde die Dialogschleife ohne Download, Laden, Modellhash und PT01. Unterschiedliche native Vorlagen, Tokenizer, Antwortlängen und Runner begrenzen die Vergleichbarkeit. Der kürzere Granite-Lauf ist ein möglicher Kostenvorteil. Zielhardware und integrierte Kosten pro zusätzlichem korrektem Beitrag sind offen.

Die zwei Geschichten, die engen englischen Regeln und die kleinen Stichproben erlauben keine universelle Modellrangfolge. Nur Phi wurde in PT01 tatsächlich parametrisch verändert. Für die anderen beiden Modelle ist offen, wie gut sich mit ihnen eine neue Regel in Gewichte übertragen lässt. Im nächsten Vergleich sollte die vermutete Stärke von Qwen bei Fremdevidenz gegen neue, ausbalancierte Welten geprüft werden. Der sofortige Journalzugriff behält seinen Wert, besonders nach Widerruf.
