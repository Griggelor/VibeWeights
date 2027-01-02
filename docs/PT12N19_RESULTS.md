# PT12N19–N26 · Welche Aufgabe ist gemeint, welche Regel fehlt?

2. Januar 2027 · [Ausgangsstand N18](https://github.com/Griggelor/VibeWeights/commit/10688bdcb8e434e057515a5422df1ae7301ae1a6) · [Vorabplan](PT12N19_PLAN.md) · [Dialogversuch](evidence/pt12/intent/METHOD.md) · [Versuchsdateien](evidence/pt12/intent/) · [Anleitung](evidence/pt12/intent/Anleitung.txt)

**Ergebnis.** Der abgekoppelte Schüler wuchs von 13 auf 16 ausführbare Verfahren. Er erhielt drei neue Regeln aus gemischten Antworten von Qwen und Gemma. Bei der Auswahl einer vorhandenen Regel helfen selbst gestellte Ja/Nein-Fragen. Die direkte Textzuordnung führt zu häufig zu Fehlaufrufen. Das Offline-Labor nutzt deshalb den Dialog oder einen direkten Aufruf. Es bindet keinen Wirt ein. Weltbildkern, aktive Population und Cale bleiben unverändert.

Der Versuch betrifft kleine ausführbare Funktionen mit Gewichten und Wortoperationen in einer vorgegebenen Familie. Es wurden weder innere Repräsentationen der Wirte ausgelesen noch neuronale Sprachfähigkeiten übertragen. Die unabhängigen Urteile kamen im Experiment von einem Referenzprogramm. Im Paket gibt sie der Mensch. Eine autonome Wahrheitsprüfung bleibt offen.

## N19 · Versuchsaufbau und Vergleich

Der N18-Schüler wurde aus der damaligen Messung nachgebaut. Seine ZIP-Prüfsumme stimmte überein. Ein unabhängiger Agent erstellte 22 Aufgaben mit je drei Formulierungen und 30 neuen Argumentpaaren. Davon sind neun Aufgaben für den Schüler neu. Die Wirte erhielten die erste englische Formulierung, zwei gelöste Demonstrationen und eine Frage. Der Schüler erhält keine dieser Lösungen. Die anderen Formulierungen bleiben dem Sprachtraining vorenthalten. Für die operative Auswahl sind das Eingabeformat und ein Rückkanal je Auftrag bekannt. Das System zerlegt noch keinen freien Gesprächsstrom.

[Vier erfolgreiche CPU-Aufnahmen](https://github.com/Griggelor/VibeWeights/actions/runs/53287638999) lieferten 880 Felder aus 22 Aufgaben mit je zehn Eingabepaaren. Gemessen wurde das erste passende Antwortfeld am Beginn der Ausgabe. In dieser Reihenfolge waren 81 von 220 bei Qwen3-0.6B, 131 bei Gemma-4-E2B-it Q4_0, 85 bei Phi-1.5 und 77 bei Granite-4.0-350M richtig. Die Zahlen hängen vom Prompt und dem Ausgabeformat ab. Modellrevision, Gewichtsprüfsumme, Aufnahmezeiten und Laufzeitumgebung stehen in den jeweiligen JSON-Dateien. Die Aufnahme ist real, die Auswahl aus den gespeicherten Feldern ein Replay. Die Checksummen stimmen mit den Ausgaben der vier Jobs überein.

22 Aufträge laufen im Wechsel. Pro Auftrag wählt der Schüler sechs verschiedene Paare. Die aktive Auswahl bevorzugt Eingaben, auf denen die plausibelsten Erklärungen verschiedene Antworten liefern. Das Budget umfasst 132 Wirtsantworten und 88 binäre Urteile. Gleiche Anzahl bedeutet hier keine gleiche Rechenzeit. Bei der gemischten Hauptfolge wechseln Qwen und Gemma je Anfrage. Einzelquellen bekommen alle sechs Fragen desselben Auftrags. Die direkte Ableitung verwendet zur Kandidatensuche nur die vier ursprünglichen Grundfunktionen und aus Beispielen gefundene Regeln. Der Vergleich mit gleicher aktiver Eingabeauswahl nutzt dabei noch das Vorwissen für die Fragen. Der feste lokale Vergleich braucht es dafür nicht.

Zwei Kandidaten werden vor allen vier Rückmeldungen festgelegt. Für jeden müssen beide Urteile zu getrennten Vorhersagen positiv sein. Stimmen beide Kandidaten, bleibt der Auftrag offen. Neue Regeln benötigen zudem zwei passende Wirtsbeobachtungen. Ein Auftrag zählt als richtig, wenn der gewählte Kopf nach isoliertem Neustart auf allen 30 Paaren stimmt. Die alte Bank bleibt unverändert als Präfix erhalten. Der Lernende sieht anfangs weder die alte Zuordnung von Aufgabennummern noch die Trennung neuer und alter Gebiete.

| N19 vor nachträglicher Korrektur | Richtige Aufträge von 22 | Davon alt | Davon neu | Falsch | Offen |
|---|---:|---:|---:|---:|---:|
| Qwen → Gemma aktiv | 11 | 8 | 3 | 1 | 10 |
| Qwen → Gemma feste Folge | 9 | 7 | 2 | 0 | 13 |
| Gemma → Qwen aktiv | 12 | 10 | 2 | 0 | 10 |
| Ableitung aus gleicher aktiver Eingabe | 10 | 7 | 3 | 1 | 11 |
| Feste lokale Ableitung | 9 | 7 | 2 | 0 | 13 |
| Gemma allein aktiv oder fest | 11 | 9 | 2 | 0 | 11 |
| Qwen allein aktiv | 7 | 6 | 1 | 0 | 15 |
| Phi allein aktiv | 7 | 6 | 1 | 0 | 15 |
| Granite allein aktiv | 6 | 5 | 1 | 0 | 16 |
| Lokale Ableitung mit richtigen Beispielen | 18 | 12 | 6 | 0 | 4 |

Die zwölf zufälligen Folgen erreichten zehn bis 13 richtige Aufträge. Eine verschobene Zuordnung der Wirtsantworten ergab drei richtige Ergebnisse, darunter eine neue Funktion. Bei jedem fünften fehlenden Urteil blieben acht richtige und eine falsche Zuordnung. Bei jedem siebten umgekehrten Urteil waren neun richtig. Der vorab geforderte Vorteil gegenüber den stärksten Kontrollen ist verfehlt. Die aktive Hauptfolge bleibt zur Untersuchung des Wachstums erhalten. Der Wechsel der Reihenfolge oder die Wahl des besten Zufallsstarts wäre eine nachträgliche Auswahl. Die Wiederholungen verwenden dieselben Aufnahmen.

## N20 und N21 · Freier Abruf und Gegenfragen

Ein unabhängig implementierter Textkopf lernt Klassenmittelwerte aus Wörtern und Zeichenfolgen mit Häufigkeitsgewichtung. Beim ersten Durchlauf stand je bestätigter Bindung nur eine Formulierung zur Verfügung. 44 Anfragen umfassen zwei neue Formulierungen pro Aufgabe. Die Ergebnisse enthalten daher abhängige Wiederholungen.

| Abruf auf der ursprünglichen Bank nach N19 | Vollständig richtig | Falsch | Offen |
|---|---:|---:|---:|
| Bisherige lexikalische Auswahl | 4 | 11 | 29 |
| Gelernter Sprachkopf mit Mindestabstand | 5 | 24 | 15 |
| Feste Prüfung der führenden Textvorschläge | 11 | 0 | 33 |
| Nacheinander widerlegen | 17 | 0 | 27 |
| Adaptive Fragen mit Sprachgewichtung | 14 | 0 | 30 |
| Adaptive Fragen ohne Sprachgewichtung | 22 | 0 | 22 |
| Eine vollständige Beispielantwort | 32 | 4 | 8 |

Die vier binären Varianten nutzten jeweils 176 Urteile. Eine vollständige Beispielantwort ist informativer als ein Ja oder Nein. Das Einprägen der im Dialog bestätigten zweiten Formulierung verbesserte die dritte nicht. Bei der gleichgewichteten Auswahl fiel der freie Abruf von zwei auf einen vollständig richtigen Auftrag von 22. Gewichte aus bloßer sprachlicher Ähnlichkeit bleiben vom Standarddialog getrennt.

## N22 und N23 · Eine falsche Übernahme trotz zweier Bestätigungen

Die Aufgabe „kürzeres Wort, bei Gleichstand das erste“ passte auf ungleichen Wortlängen zum vorhandenen Vergleichsoperator, der beim Gleichstand das zweite wählt. Die zwei bisherigen Prüfungen enthielten keinen Gleichstand. Der Fehler war nach dem Abkoppeln auf den neuen Testpaaren sichtbar. Die neue Prüfung verwendet bei einer Längenentscheidung zwei verschiedene gleich lange Wörter sowie ein ungleiches Paar mit gewechselter Auswahlrichtung. Im kontrollierten Replay aller sechs aktiven Wirtsfolgen änderte sich nur dieser eine Fall der Hauptfolge. Er bleibt offen. Das löst die Verwechslung im Test, die fehlende Regel wird dadurch noch nicht beherrscht.

Die bereinigte Bank in vetted.json enthält die 13 alten Verfahren und zusätzlich ab + b, die kleinere Zahl und die Umkehrung des zweiten Worts. Der erste fehlerhafte Versuchsstand student.json bleibt für die Reproduktion im Versuchsordner, das Paket verwendet ausschließlich den bereinigten Stand. Die Hauptfolge erkennt nach der Korrektur 11 Aufträge beim Unterricht. 16 Funktionen sind verfügbar, weil auch alte Verfahren erhalten bleiben, die im Wirtskontakt nicht zuverlässig zugeordnet wurden.

Mit dieser Bank und vier binären Rückfragen erreichten die feste, sequenzielle, sprachgewichtete und gleichgewichtete Variante 11, 18, 16 und 24 richtige Zuordnungen von 44. Bei einem vollständigen Beispiel plus einer Bestätigung auf einem abweichenden Paar gelangen 16 von 22 Verfahren ohne Fehlaufruf. Gegenüber einem einzigen vollständigen Beispiel entfielen zwei Fehlaufrufe. 22 vollständige Antworten und 18 Bestätigungen waren nötig. Der feste Vergleich benötigte 22 Antworten und zehn Bestätigungen und erreichte acht richtige Aufträge. Die tatsächlichen Prüfkosten unterscheiden sich.

## N24 und N25 · Verdeckte Ausnahmen

| Bis zu sechs binäre Rückfragen | Richtig von 44 | Falsch | Offen | Urteile | Fälschlich bekannt unter 20 zusätzlichen Aufgaben |
|---|---:|---:|---:|---:|---:|
| Feste Folge nach Textvorschlägen | 16 | 0 | 28 | 264 | 0 |
| Sequenziell | 25 | 0 | 19 | 262 | 1 |
| Adaptive Fragen mit Sprachgewichtung | 29 | 1 | 14 | 253 | 1 |
| Adaptive Fragen ohne Sprachgewichtung | 32 | 0 | 12 | 242 | 1 |

Bei den 32 lösbaren Anfragen der letzten Zeile entspricht jede der 16 Regeln zwei Formulierungen. Die gleichgewichtete Suche nutzt die Antworten auf Rückfragen, keine sprachliche Bedeutung. Jedes fünfte fehlende Urteil ließ noch 31 richtige Zuordnungen zu. Mit jedem siebten umgekehrten Urteil blieben nur fünf. Die Leistungen setzen verlässliches Feedback voraus.

Ein Agent stellte 20 zusätzliche unbekannte Aufgaben unabhängig zusammen. Alle unterscheiden sich auf den zurückgehaltenen Paaren von der Bank. Der Kurzweg mit vollständigem Beispiel und einer Bestätigung verwechselt fünf davon mit Bekanntem. Der Standarddialog mit sechs kleinen Fragen übersah eine Rabattregel mit einem kostenlosen Artikel pro zehn Stück. Sämtliche Rückfragen lagen unterhalb der Rabattgrenze. In der anschließenden Anpassung ersetzt eine Prüfung außerhalb des bisherigen Bereichs die sechste lokale Frage. Bei Zahlen orientiert sich die Stellenzahl an den bisherigen Fragen und den tatsächlichen Argumenten. Bei Wörtern werden längere, gleich lange Wörter mit überlappender Grenze verwendet. Für 22 Ausgangsaufgaben blieben es 121 Urteile und für die 20 zusätzlichen Aufgaben 82. Alle 16 bekannten Funktionen wurden erkannt, alle sechs übrigen und alle 20 neuen Aufgaben blieben offen. Das Ergebnis nach der Anpassung ist explorativ.

100 konstruierte Rabattschwellen von 10 bis 1.000 in Zehnerschritten machen die Reichweite sichtbar. Nur kleine Fragen verwechselten alle 100 mit Multiplikation. Ein zusätzlicher Größenwechsel bis 11 erkannte eine Schwelle. Drei stufenweise Erweiterungen erkannten alle 100, benötigten aber 889 statt 600 Urteile. Fünf Fragen und eine an die Anfrage 2.222 angepasste Prüfung erkannten alle 100 mit 600 Urteilen. Bei einer Anfrage über 15 Stück blieben 91 entfernte Ausnahmen unsichtbar, als dieselbe Regel später auch bei 2.222 stimmen sollte. Die Testfamilie gehört zur Entwicklung. Eine Rangfolge für beliebige unbekannte Bedingungen lässt sich daraus nicht ableiten.

## N26 · Auslieferung, Integrität und Reproduktion

Im [Windows- und Linux-Build](https://github.com/Griggelor/VibeWeights/actions/runs/53288740103) liegen dieselben 94.223 Bytes wie im lokalen Paket. SHA-256 von VibeWeights-PT12N26.zip ist `4f129d1291a52f956b5f383b60f2a929562edcb25ecaa9cec83d2c06e69c677d`. Der Nutzer startet nach dem Entpacken mit Python 3.12 Start.cmd oder labor.py und gibt beispielsweise `frage 8 6` ein. Die Antworten zu einer gedachten Multiplikation führen zum Vorschlag 48. Ein direkter Aufruf ist weiterhin möglich. Der Kurzweg `schnell` ist schwächer gegen Ausnahmen. Dialoge speichern keine Zuordnungen automatisch. Eigener Unterricht lässt sich getrennt speichern und nachladen.

Die unabhängige Gegenprüfung provozierte eine Umleitung von Addition zu Multiplikation durch ungültige Gewichte. Auch negative Häufigkeitsgewichte und eine boolesche Versionsangabe wurden akzeptiert. Drei rote Gegenproben vor der Korrektur. Der Lader prüft nun Struktur, Werte, Bindungen und Prüfsumme. Die Prüfungen umfassen neu berechnete Prüfsummen, 81 Urteilskombinationen und eine erneute identische Anfrage mit veraltetem Urteil. Die Prüfsumme erkennt Beschädigung, sie beglaubigt keine fremde Datei. Die Sitzung trennt gleiche Aufträge. Die Reihenfolge abgeschlossener Urteile beeinflusst das Ergebnis nicht. Ausstehende Urteile leben innerhalb des laufenden Prozesses.

- 37 Tests lokal, unter Windows und Linux bestanden. 30 Modultests, drei unabhängige Aufgabenprüfungen, vier Integrationstests. Hash-Reihenfolge variiert. Der Integrationstest führte den Dialog mit allen 660 Zielpaaren durch. 480 korrekt und 180 offen, keine falsche Zuordnung. Das sind 22 Aufgaben mit je 30 Zielpaaren.
- Das entpackte ZIP lief mit isoliertem Python in einem neuen Verzeichnis. 480 direkte Fälle, alle 22 Aufträge im Dialog, Abbruch, Ablehnung, Unterricht und 510 direkte Fälle nach Laden eines 17. Verfahrens. Die erneute Prüfung ohne Laden erhielt alle Ausgangsköpfe. Ein beschädigter Zustand stoppte den Start. Getestet ist der Python-Einstieg. Kein manueller Doppelklick und keine Messung auf Strix Halo.
- [3.375 Regressionstests](https://github.com/Griggelor/VibeWeights/actions/runs/53288366157) am letzten Stand der Kernmodule in 174,975 Sekunden bestanden. [L/M](https://github.com/Griggelor/VibeWeights/actions/runs/53288366274), [N bis N10](https://github.com/Griggelor/VibeWeights/actions/runs/53288366158) und [N11–N18](https://github.com/Griggelor/VibeWeights/actions/runs/53288366252) ebenfalls grün. Die späteren Versuche, Bereichsprüfung und der Paketbau wurden in der eigenen Matrix geprüft.

Wiedergabe ab Projektstamm mit Bash und Python 3.12. Keine weiteren Downloads für die gespeicherten Aufnahmen erforderlich.

```bash
set -e
export PYTHONPATH=.:src:tests
python -B -W error -m unittest test_explore12 test_splice12 test_intent12 test_clarify12 test_phrasing12
for name in test_panel trial dialog boundary unknown_trial stress test_flow package26
do
    python -B -W error "docs/evidence/pt12/intent/$name.py"
done
```

## PT12N27 · Gültigkeitsbereich lernen

Im nächsten vorab festgelegten Strom sollen später auftretende Ausnahmen, abweichende Bedingungen und unzuverlässige Antworten getrennt vorkommen. Für bereits bewährte Köpfe den beobachteten Bereich speichern. Beim Verlassen des Bereichs oder nach Widerspruch die betroffene Stelle nachprüfen. Ein spezialisierter Kopf muss neue Fälle lösen und frühere Fälle erhalten. Mit festen und zufälligen Prüfungen bei gleicher tatsächlicher Zahl von Urteilen vergleichen. Übernahme nur nach einem neuen, unabhängigen Durchlauf. Die freie Sprachzuordnung und das Erlernen unbekannter Regelklassen bleiben offen.
