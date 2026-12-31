# PT11JU · Fehlende Anliegen bei der Gewichtsübernahme

[Vorabplan](PT11JU_PLAN.md) · [Lernregel](../src/vibeweights/partial11ju.py) · [Versuch](../scripts/partial11ju.py) · [Messdaten](evidence/pt11/transfer11ji/ju.json) · [Kontrollrechnung](evidence/pt11/transfer11ji/verify_ju.py) · [Auswertung](evidence/pt11/transfer11ji/report_js.py)

**Bei halbem Ersatz fremder Zeilen schlägt die gelernte Teilzuordnung das lokale Modell und eine erzwungene vollständige Zuordnung in beiden Beständen. Bei ausschließlich fremden Quellen verschlechtert sie die Ergebnisse.** Die strengere Bedingung für einen Vorteil über alle festen Grenzen verfehlt sie bereits durch den Gleichstand mit der festen Grenze 0,2 auf Banking77.

**Korrektur zum Wortlaut des Vorabplans.** „Vollständig anonymisiert“ bezeichnete dort den Wegfall der Klassenbezeichnungen. Die Gewichte können weiterhin Informationen über den Unterricht enthalten. Eine Anonymisierung wurde weder vorausgesetzt noch nachgewiesen.

## JU.1–6 · Lernen ohne Kenntnis der Überschneidung

Nach [JS](PT11JS_RESULTS.md) beide Textsammlungen auf gleiche Vektoren prüfen. Von 17 Überschneidungen sind acht zwischen Trainingsmengen. Diese acht vor den neuen Auslosungen beidseitig entfernt. Die Prüfung umfasst die bisher ungenutzten Positionen ab 24 in der CLINC-Tokenfolge und ab 32 im bereinigten Banking-Bestand. Wie bei JO zusätzlich über gleiche Vektoren filtern. Zwei verbliebene Banking-Positionen stimmen mit einem CLINC-Lern- bzw. Validierungsvektor überein und entfallen. Ergebnis 14.851 bzw. 9.931 Lernanfragen, 865 bzw. 550 Prüfanfragen. Alle 150 bzw. 77 Klassen vertreten. Die Klassen tragen je nach verbleibender Anzahl verschieden viele Fälle bei. Die vier Schulen 27844–27847 wiederholen dieselben Prüfungen je Bestand.

Zwei Geber mit je zehn und ein Empfänger mit zwölf eigenen Fällen je Klasse. Die Geber lernen ihre vollständigen Regressionsköpfe. Anschließend liefert jeder bei halbem Ersatz nur einen Teil seiner Klassen und ergänzt die restlichen Positionen mit Zeilen aus dem jeweils anderen Bestand. Die Zahl original passender Zeilen ist dem Empfänger unbekannt. Die vollständige Störung füllt höchstens 77 der 150 CLINC-Plätze mit Banking-Zeilen. Die übrigen 73 sind leer. In der Gegenrichtung reichen 77 der 150 fremden Zeilen für alle Plätze.

Je zwei getrennt gelernte lokale Sechsergruppen liefern die Ähnlichkeit derselben Klasse sowie die größte Ähnlichkeit zu einer anderen Klasse, in beiden Richtungen. Die Schwelle maximiert die Anzahl korrekt angenommener eigener und korrekt verworfener stärkster Fremdpaare. Für die spätere Zuordnung fließen wieder alle zwölf lokalen Fälle ein. Die Schwelle wird ausschließlich am lokalen Unterricht bestimmt. Das ist eine Näherung für fremde Beiträge. Beide eigenen Gruppen lernen die gleiche Liste von Zielen.

## JU.7–12 · Welche Klassenbeiträge helfen

Maximiert wird nur der positive Überschuss über die Schwelle. Durch Nullgewinn vervollständigte Paarungen werden verworfen. Die verbleibenden Summen werden je Ziel neu normiert, um fehlende Zeilen gegenüber voll besetzten Summen nicht automatisch zu benachteiligen. Unbesetzte Ziele behalten die ursprüngliche lokale Zeile exakt.

| Treffer bei halbem Ersatz | Banking77 von 2.200 | CLINC150 von 3.460 |
|---|---:|---:|
| Lokal | 1.519 | 2.666 |
| Vollständige Zuordnung ohne Nachnormierung wie JS | 1.395 | 2.472 |
| Vollständige Zuordnung mit Nachnormierung | 1.460 | 2.554 |
| Positive Paarung ab null | 1.466 | 2.557 |
| Ab 0,1 | 1.555 | 2.629 |
| Ab 0,2 | 1.587 | 2.668 |
| Gegenseitig eindeutiges Maximum | 1.578 | 2.655 |
| Erst vollständig zuordnen, danach ablehnen | 1.582 | 2.682 |
| Gelernte Teilzuordnung | 1.587 | 2.683 |
| Wahre Zuordnung ohne fremde Aufgaben | 1.612 | 2.703 |

Die gelernte Auswahl gewinnt gegen lokal vier von vier bzw. drei von vier Schulen und gegen die vollständige Zuordnung jeweils alle vier. Auf Banking77 sind 295 von 315 angenommenen Zeilen formal richtig, bei 312 verfügbaren richtigen. 164 Treffer gewonnen, 96 verloren. Auf CLINC150 sind 579 von 621 richtig, 600 möglich. 131 gewonnen, 114 verloren. Nach Entzug der ersten Quelle 1.553 bzw. 2.674 Treffer, danach die örtlichen 1.519 und 2.666. Der Eingriff korrigiert tatsächliche Vorhersagen. Die zugesprochene Bedeutung einer semantisch verwandten anderen Klasse kann dennoch falsch sein.

Mit vollständiger Übereinstimmung erreicht die gelernte Teilzuordnung 1.661 bzw. 2.741, die vollständige normierte Lösung 1.674 bzw. 2.764. Bei ausschließlich fremden Beiträgen akzeptiert die Teilzuordnung 49 bzw. 82 unpassende Zeilen. Auf Banking77 elf gewonnene und 45 verlorene Antworten, auf CLINC150 sechs und 54. Daraus folgt die [nachträgliche Diagnose JW](PT11JW_RESULTS.md). Keine Aktivierung.

## JU.13 · Gegenprüfung

Ein Nullbeitrag konnte beim direkten Aufruf einer internen Zusammenführung eine lokale Zeile durch erneute Normierung verändern. Im reproduzierten Fall änderte sich die zweite Komponente von 29.243 auf 29.242. Die Auswahl schloss Nullzeilen bereits aus. Der Übergang lehnt jetzt auch direkt erzwungene Nullzuordnungen ab. [Test vor der Korrektur rot](../tests/test_partial11ju.py). Die Optimierung und die getrennte Rechnung bestätigen dieselben Messwerte. 85,945 bzw. 86,241 s für die bytegleichen Läufe, 97,018 s für die unabhängige Rekonstruktion. 15 geänderte Felder erkannt. Die erneute GitHub-Prüfung umfasst den korrigierten Stand.
