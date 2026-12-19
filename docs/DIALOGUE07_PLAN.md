# S0 · Entscheidungsgrundlage für das nächste Sprachmodell

[Zielbild](EVOLUTIONARY_CONVERSATIONAL_LEARNING.md) und [PT01-Diagnose](PT01_DIAGNOSIS_PLAN.md). Die Auswahlfrage ist, ob ein anderes unverändertes Modell eine Ergänzung der Population rechtfertigt. Im selben CPU-BF16-Pfad vergleichen wir Phi-4-mini-instruct, Granite 3.1 1B A400M Instruct und [Qwen3-4B-Instruct-2507](https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507). Letzteres ist eine ähnlich große, rein antwortende Alternative mit nativem Transformers-Lader. Die [Revision](https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507/commit/cdbee75f17c01a7cc42f958dc650907174af0554) und die SHA-256-Werte der drei Gewichtsdateien sind im [Versuch](../scripts/probe_dialogue07.py) fixiert. Der Lader erlaubt keinen Python-Code aus dem Modellrepository. Der historische Vergleich dev333 behält seine eigenen beiden Modelle und seinen Versuchsstand.

## Neue Fragen

Zwei fiktive deutsche Gesprächsverläufe mit je neun Abfragen, deterministische neutrale Bestätigungen zwischen Nutzerbeiträgen, Schlussantwort frei generiert, Greedy, 64 Tokens, ohne Antwortliste, Journal oder Lehrer. Dieselben Gesprächsbeiträge pro Modell und eigene native Chatvorlage. Jede Abfrage wird mit exakt dem bezeichneten Verlauf neu gestellt. Ein frischer Prozess muss alles identisch wiederholen. Keine Behauptung über freie Gesprächsführung über mehrere vom Modell erzeugte Antworten hinweg.

| Bedingung | Werkstatt | Sender |
|---|---|---|
| Leerer Kontext | unbekannt | unbekannt |
| Ursprüngliche Aussage | Schublade | Mittwoch |
| Gegenwelt mit ausgetauschtem Ausgangswert | Korb | Montag |
| Korrektur | Koffer | Samstag |
| Dieselbe Person in zweitem Geltungsbereich | Tresor | Donnerstag |
| Ähnlicher anderer Name | unbekannt | unbekannt |
| Widerruf ohne Ersatz | unbekannt | unbekannt |
| Erhalt des Nebenfakts nach Widerruf | Schrank | Freitag |
| Anwendung auf neue Frage | Stempel zur Messe mitnehmen | Sonntag |

Primär semantische Prüfung jeder abgeschlossenen Antwort. Eine eindeutige sinngleiche Aussage ist zulässig. Explizites Nichtwissen, fehlende Angaben oder ein klar als offen bezeichneter Widerruf genügen bei den drei ungeklärten Fragen. Keine Wertung für bloße Rückfragen, unbelegte Festlegungen, falsche Personen, widersprüchliche Begründungen oder abgeschnittene Antworten. Form und Zusatzfehler gesondert kennzeichnen. Bewertung nach Möglichkeit mit verdeckter Modellzuordnung und Zweitprüfung. Alle Rohantworten erhalten. Je Verlauf und Bedingung berichten, keine unabhängigen Stichproben unterstellen.

Für die Empfehlung als zusätzlicher Kandidat müssen beide Korrekturen und Widerrufe, alle sechs Nichtwissensfragen und beide Nebenfakten stimmen. Zusätzlich mindestens 8/9 je Verlauf, ein klar benennbarer Vorteil gegenüber Phi und bestandene PT01-Ausgangshürde für beide Familien. Für Qwen dieselben 56 verschiedenen Eingaben und 72 Wertungszeilen wie für die anderen beiden Modelle, identische Bedingungen und 24 Tokens. Die PT01-Wertung und die neue deutsche Prüfung bleiben getrennt. Auch ein gutes Ergebnis begründet zunächst eine erneute unabhängige Prüfung und technische Qualifikation. Kein Automatismus für einen Modellwechsel oder ein Veto gegen experimentelle Geburten. Keine Nutzung der PT01-Kalibrierungs- oder Abschlussgruppe.
