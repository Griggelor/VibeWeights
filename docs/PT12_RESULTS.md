# PT12A bis G · Was bleibt vom Wirt nach dem Abkoppeln?

1. Januar 2027 · Ausgang [PT11LX](https://github.com/Griggelor/VibeWeights/commit/bc77782b7c7fc7cb7ea1aaad1ab7145dc1563877) · [Daten und Quellcode](evidence/pt12/symbiont/) · [Weiterentwicklung](BACKLOG.md#nächste-arbeitspakete)

**Befund.** Der kleine Schüler übernimmt ausgewählte Antworten aus echten Qwen3-Läufen in eigene Gewichte. Beim Wechsel zum hier schwächeren Wirt schützt er alle 57 alten Treffer und lernt 35 neue richtige und eine falsche Antwort. Durch eine gezielte erneute Frage korrigiert er diese falsche Antwort. Die 15 ursprünglichen Fehler bleiben. Ob spätere Wirtswechsel die Auswahl zunehmend verbessern, ist offen. Der Endstand liegt auf denselben 126 Fragen zehn Treffer unter einer vollständigen Befragung des ersten Wirts.

Der Projektinitiator schlug den Symbionten, die eigene Anregung des Wirts, den Schutz beim Wechsel und spätere evolutionäre Verdichtung vor. ChatGPT und Teilagenten entwickelten Versuchsplan, Material, zwei getrennte Lernkomponenten und unabhängige Gegenrechnung. Der Schüler lernt die Bewertungskoeffizienten und die Antworten. Die Frageformen, Eingabemerkmale, Verlustfunktion und Priorisierung der Rückfragen sind programmiert. PT12 ist ein abgetrennter Versuchsaufbau. Kein Update des Weltbildkerns, der aktiven Population oder von Qwen3. Keine automatische Übernahme in die PT11-Population.

## A · Reale Wirte

[Vorab festgelegter Versuch](PT12_PLAN.md) · [Auswahlregeln vor der Auswertung](PT12B_PLAN.md) · [Erster Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/53131263985) · [Wiederholung](https://github.com/Griggelor/VibeWeights/actions/runs/53131951326)

[Beobachter](evidence/pt12/symbiont/observe.py) mit festgelegten Repository-Revisionen und SHA-256 der Gewichte. Ausschließlich CPU, vier Threads, PyTorch 2.10.0, Transformers 4.57.1. Je 180 kurze englische Aufgaben zu Hauptstädten, Elementsymbolen und Übersetzungen ins Deutsche. Je drei Beispiele, dann Textfortsetzung bis zum Zeilenende, höchstens acht Tokens. Keine Liste zulässiger Antworten im Prompt. Bewertung nach [vorab fixierten Schreibweisen](evidence/pt12/symbiont/facts.tsv). Sie kann sprachlich zulässige Antworten übersehen. Bezeichnungen für Modellstärke gelten nur für diese Abfrage. Das identische Fortsetzungsformat ist für ein Chatmodell möglicherweise ungünstig.

| Quelle | Hauptstädte / 42 | Symbole / 42 | Deutsch / 42 | Richtig / 126 | Laufzeit der Beobachtung |
|---|---:|---:|---:|---:|---:|
| Qwen/Qwen3-0.6B-Base | 41 | 42 | 20 | 103 | 31,2 s |
| Qwen/Qwen3-0.6B, nachtrainiert | 35 | 42 | 15 | 92 | 32,5 s |
| Base auf 14 von 28 Schichten gekürzt | 0 | 0 | 0 | 0 | 28,6 s |

Die beiden ersten sind vollständige verschiedene Checkpoints derselben Familie. Die Kürzung ist eine absichtlich beschädigte Kontrolle mit 49 leeren Ausgaben auf 126 Fragen. Der Test misst keinen Wechsel zwischen verschiedenen Modellfamilien. Wirtsmessung ohne Download und Laden. Die Wiederholung lieferte dieselben 540 Antworttexte. 452 Folgen von Tokenabständen und vier projizierte Merkmalsvektoren unterschieden sich numerisch. Die gesamte Auswertung bis einschließlich E mit Gewichtsprüfsummen blieb gleich.

## B bis E · Aufnahme und Abruf

Je Fach 12 Kontrollurteile, 24 Erstfragen, 18 zusätzliche und 6 zurückgehaltene Fragen. Insgesamt 36 Kontrollen pro Wirt, 72 alte, 54 neue und 18 ungelehrte Aufgaben. Der Beobachter erfasst den ganzen Vorrat für Paarvergleiche. Der Unterricht erhält nur die vorgesehenen Fälle. Die 18 unbekannten Fragen prüfen Enthaltung. Die 126 Unterrichtsschlüssel messen Abruf, keine Verallgemeinerung. Keine korrekten Lösungen aus der Referenz im Gewichtstraining. Der externe Prüfer meldet auf den 36 Kontrollfragen ausschließlich richtig oder falsch.

1. [Auswahl](../src/vibeweights/host_choice12.py). Beim ersten Wirt alle nichtleeren Antworten lernen, einschließlich der Fehler. Pro Wirt aus 36 Urteilen eine regularisierte lineare Schätzung lernen. Fach, Abschluss, Tokenabstände und zwei projizierte Aktivierungen vom letzten Eingabetoken vor Beginn der Antwort, je 96 Werte, Schichten 14 und 24 bzw. 7 und 14. Bei Konflikten muss die neue Schätzung positiv und besser als die alte sein. Die Werte sind keine kalibrierten Wahrscheinlichkeiten. Der Modellname ist kein Eingabemerkmal.
2. [Gedächtnis](../src/vibeweights/symbiont12.py). Eine gemeinsame lineare Matrix bildet Fach und englischen Begriff über 18 vorzeichenbehaftete Hashmerkmale und sechs Zeichenmerkmale auf UTF-8-Bits, Endsignale und 16 Prüfmerkmale ab. Regularisierte Anpassung und int16-Quantisierung. Vor der Erweiterung liest der Schüler seine früheren Antworten wieder aus. Die Matrix wird aus diesen und den akzeptierten Änderungen neu berechnet. Die Größe folgt der Anzahl gelernter Einträge und der längsten Antwort. Kein selbst entdecktes Wachstum von Experten, keine direkte Übernahme von Qwen-Parametern. Innere Aktivierungen helfen allenfalls bei der Auswahl. Die Antwortgewichte lernen hier aus Text.
3. [Kaltstart](evidence/pt12/symbiont/study.py). In einem frischen Python-Prozess mit -I -S, nur Leser und Gewichtsdatei im Arbeitsverzeichnis. Schlüssel per Standardeingabe. Keine Fachbibliothek, kein Qwen, kein Antwortverzeichnis. Das ist eine Abhängigkeitsprüfung, keine Betriebssystem-Sandbox. Ohne Gewichte keine Antworten. Nach zyklischem Vertauschen der Lerninhalte ändern sich 72 von 72 Ausgaben entsprechend. Die Prüfung unbekannter Eingaben ist heuristisch. Der Leser allein kann kein neues Wissen bewerten. Zum Weiterlernen benötigt der Versuch außerdem die bisherigen Schlüssel und Schätzwerte, die er für den Nachbau aus den Wirtsmessungen rekonstruiert.

| Stand | Richtige | Fehler | Offen | Gelernte Zuordnungen | Matrixwerte | Bytes inkl. Kopf und Prüfsumme |
|---|---:|---:|---:|---:|---:|---:|
| Base nach 72, übrige 54 offen | 57 | 15 | 54 | 72 | 280.896 | 561.836 |
| Wechsel auf nachtrainiert | 92 | 16 | 18 | 108 | 395.808 | 791.660 |
| Nach gezielten Rückfragen F und G | 93 | 15 | 18 | 108 | 395.808 | 791.660 |

Für Australien bietet der neue Wirt Sydney an. Der Schüler behält Canberra. Für kitchen behält er Küche statt Ofen. Canada kommt mit Ottawa neu hinzu. Bogotá ersetzt die ebenfalls zulässige Schreibweise Bogota. Die übrigen 18 ungelehrten Fälle bleiben separat sämtlich unbeantwortet. Beim Endstand entfallen auf die 42 Übersetzungen nur 10 Treffer, 14 Fehler und alle 18 Lücken. Hauptstädte liefern 41 und Symbole 42 Treffer. Die Matrix ist für diesen kleinen Bestand wesentlich größer als eine einfache Tabelle. Mehr Gewichte bedeuten hier zusätzliche Speicherkapazität.

## Wie gut ist die Auswahl?

[Alle Vergleiche](evidence/pt12/symbiont/results.json) · Ein Punkt pro Treffer, minus einer pro Fehler, Enthaltungen neutral. Die Datei enthält zusätzlich vierfache Fehlerkosten. Die folgenden Werte sind Nutzenpunkte.

| Wechsel | Behalten | Überschreiben | Ergänzen | Tokenabstand | Fachquote | Ohne innere Werte | Vertauschte Werte | Mit inneren Werten |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Base → nachtrainiert | 42 | 58 | 74 | 70 | 76 | 74 | 74 | 76 |
| Nachtrainiert → Base | 26 | 80 | 64 | 76 | 72 | 74 | 74 | 76 |
| Base → gekürzt | 42 | −60 | 14 | 12 | 42 | 42 | 42 | 42 |
| Nachtrainiert → gekürzt | 26 | −62 | −2 | 0 | 26 | 26 | 26 | 26 |
| Gekürzt → Base | −49 | 80 | 6 | 78 | 63 | 68 | 70 | 68 |
| Gekürzt → nachtrainiert | −49 | 58 | 19 | 50 | 47 | 51 | 53 | 52 |

Im Hauptwechsel vernichtet blindes Ersetzen zehn alte Treffer und repariert zwei Fehler. Die gelernte Auswahl hält alle 57 Treffer, korrigiert zunächst keinen der 15 Fehler und gewinnt auf 54 neuen Fragen 35 richtige, eine falsche und 18 Enthaltungen. Rückwärts repariert sie sieben alte Fehler und verliert einen Treffer. Mit 94 richtigen, 18 falschen und 14 offenen Antworten unterliegt sie dem vollständigen Ersatz nach dem primären Maß. Bei vierfachen Fehlerkosten liegt sie hier mit 22 gegen 11 Punkten vorn. Die Wahl der Fehlerkosten ist also relevant.

Die Fachquote erreicht im Hauptwechsel denselben Nutzen wie die volle Methode. Die zwei Punkte gegenüber weggelassenen oder verschobenen Aktivierungen sind schwache Evidenz. Gegen den gekürzten Wirt genügt bloßes Festhalten. In einer kontrollierten Mischung mit vollständigem Hauptstadtfach verliert der zuvor von Base unterrichtete Schüler einen richtigen Fall. Ein genereller Schutz folgt daraus nicht. Bei 3, 6 und 12 Urteilen pro Fach des zweiten Wirts ergibt adaptive Kontrollauswahl 75, 71 und 76 Punkte gegenüber 75, 75 und 76 bei fester Reihenfolge. Keine stetige Verbesserung durch mehr Urteile. Die frühe adaptive Wahl wurde mit vorab aufgezeichneten Beobachtungen simuliert.

## F und G · Echte zusätzliche Rückfragen

[Plan F](PT12F_PLAN.md) · [Chatlauf](https://github.com/Griggelor/VibeWeights/actions/runs/53131951366) · [Plan G](PT12G_PLAN.md) · [Neues Format](https://github.com/Griggelor/VibeWeights/actions/runs/53132234262)

Der Schüler priorisiert 18 Lücken und 24 weitere schwach bewertete Fälle. Das Vergleichsbudget umfasst 42 per festem Hash bestimmte Fragen. 19 überschneiden sich. Mit den 36 Kontrollen sind es 101 echte Fragen pro Lauf. Jede Strategie sieht nur die eigenen 42 Vorschläge und Kontrollurteile. Die Auswahl der Schlüssel erfolgt durch den Schüler nach festgelegter Regel, die neue Frageform stammt vom Entwickler. Kein freies Erfinden einer Lernstrategie.

| Verfahren | Wirtsangebote richtig aus 42 gezielten Fragen | Endstand richtig / falsch / offen | Nutzen gezielt | Nutzen feste Stichprobe | Nutzen blind gezielt |
|---|---:|---:|---:|---:|---:|
| [F · Chat ohne Thinking](evidence/pt12/symbiont/follow.json) | 1 | 92 / 16 / 18 | 76 | 76 | 42 |
| [G · Nachtrainiert mit Beispielen](evidence/pt12/symbiont/retry-instruct-result.json) | 13 | 93 / 15 / 18 | 78 | 76 | 66 |
| [G · Separater Rückwechsel zu Base](evidence/pt12/symbiont/retry-base-result.json) | 20 | 94 / 15 / 17 | 79 | 77 | 80 |

F brachte viele Wiederholungen der Fragewörter. Neun alte Treffer wären beim Überschreiben verloren gegangen. Der Schüler änderte nichts. G verwendete beschriftete Zeilen und bei Übersetzungen vier zusätzliche Beispiele außerhalb der Messung. Der nachtrainierte Wirt reparierte mit dieser Hilfe Fiji von „Port of Call“ zu „Suva“. Keine weitere Änderung, obwohl sechs der 18 fehlenden Übersetzungen korrekt angeboten wurden (milk, nose, sugar, salt, son, bread). Auch die Fachquote erreicht 78. Beim separaten Rückwechsel zu Base kommt zusätzlich son → Sohn an. Ohne innere Werte erzielt der Schüler dort sogar 81 Punkte. Beide G-Versuche beginnen mit dem unveränderten Stand nach F. Gleiche Fragen, abhängige Vergleiche, explorative Folgeversuche. Die Zahlen sind keine unabhängigen Bestätigungen.

## Nachbau und Grenzen

[PT12-Prüfung](https://github.com/Griggelor/VibeWeights/actions/runs/53132678361) · [PT11 und Studio](https://github.com/Griggelor/VibeWeights/actions/runs/53132562925) · [Gegenrechnung](evidence/pt12/symbiont/check.py)

Linux, Projektwurzel, Python 3.12. Keine Qwen-Downloads für den archivierten Nachbau.

```bash
python -m pip install numpy==2.3.5
export PYTHONPATH=.:src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=docs/evidence/pt12/symbiont
python -B -W error -m unittest test_symbiont12 test_host_choice12
python -B -W error "$d/verify.py"
python -B -W error "$d/package.py"
```

13 Modultests. Unabhängige SVD-Gegenrechnung für sechs Wechsel mit 756 von 756 übereinstimmenden Entscheidungen einschließlich Abruf. Wiederholung, Mischungen, Budgetfolgen und Rückfragen separat im Archiv geprüft. Das erste Hochladen der lokal und in CI identisch erzeugten Datei scheiterte am veralteten Namen PT12F. Der Workflow verwendet nun PT12G. Archiv-SHA-256 `59d4f561fc91028df39068f5614c939221e2169ed1e795c865e201c7d9871ac4`. Der Pakettest entpackt, entfernt Fragen.txt und prüft 144 Fragepaare über die Konsole. Die Windows-Startdatei dient als Einstieg, die automatisierte Prüfung ruft Python direkt auf. Für echte Neuberechnung die Workflows pt12-observe, pt12-ask und pt12-retry starten. Die ursprünglichen Aufnahmen und die Wiederholung im Unterordner repeat getrennt halten.

Im Archiv VibeWeights-PT12G.zip zunächst alles entpacken. Mit Python 3.12 Start.cmd oder `python -I -S -B -X utf8 console12.py` ausführen. Beispielsweise „Hauptstadt von Canada?“, „Hauptstadt von Fiji?“ oder „kitchen auf Deutsch?“. Englische Begriffe und begrenzte Fragemuster. Die linke Spalte ist der erste Unterricht, rechts der primäre Schüler nach G. Keine Antwortkorrekturen von Hand. Keine Gewichtsdateien der Wirte im Archiv.

**Folgerung.** Zuerst muss die Auswahl aus früheren Schäden und ausgelassenen Chancen lernen, auch bei unbekannten Wirten. Anschließend den Inhaltstransfer auf neue Eingaben mit einem Schüler testen, der Repräsentationen selbst nachbildet. Erst dann Verdichtung und Mutation gegen einfache Alternativen messen. Die heutige Abfrage liefert weder freie Sprachfähigkeit noch einen Prozentsatz übernommener Qwen-Kompetenzen.
