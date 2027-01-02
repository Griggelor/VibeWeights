# PT12N63 · Was bringt eine Frage und was bleibt vom Träumen?

2. Januar 2027 · Ausgang [PT12N62](https://github.com/Griggelor/VibeWeights/commit/f61c8ba8bff683ac8c1f717ce61ca189b055548d) · [Versuchsplan](PT12N63_PLAN.md) · [Schüler](../src/vibeweights/inquiry12.py) · [Paket](evidence/pt12/inquiry/Anleitung.txt)

## Fragenauswahl und Kontrolle

Der private Schüler bewertet für jede mögliche Frage, wie weit die beiden möglichen Antworten die Unsicherheit über alle noch verfügbaren Lerneingaben verringern könnten. Er betrachtet zunächst nur lokal noch mögliche Regeln. Ist dieser Vorrat leer, vergleicht er vier lokale Entwürfe aus dem Wachstum von N60. Pro möglicher Antwort betrachtet er die Gruppe, die sie vorhergesagt hat. Die gewichtete Abnahme der Summe der Varianzen lässt sich für binäre Antworten direkt über die Kovarianzen ausrechnen. [Unabhängige Tests](../tests/test_inquiry12.py) zählen die Gruppen explizit aus. Die Schätzung hängt von den verfügbaren Entwürfen ab. Einigkeit kann auch einen gemeinsamen Irrtum verbergen.

Der Schüler reserviert vorab vier zufällig gezogene Kontrollen. Er plant die ersten 20 Fragen unabhängig von den Wirtsmessungen. Ein zweiter Lernweg nutzt diese Messungen bei denselben eigenen Fragen. Die beiden Prognosen für jede Kontrolle stammen aus unveränderten Kopien nach 20 Antworten. Nur bei weniger Fehlern wird der Weg mit Wirtsdaten gewählt. Danach verwenden beide alle 24 Antworten. Das erneute Lernen kann den Vorteil der Auswahl verändern. Vier Kontrollen sind eine kleine Stichprobe. Die Wirte kennen gegebenenfalls die Eingaben, die Kontrollurteile bleiben zurückgehalten.

Eine Sitzung hat höchstens eine offene Frage. Nach einer Korrektur werden beide Köpfe und ihre Auswahl aus den tatsächlich bezahlten Fragen neu aufgebaut. Der private Zwischenstand enthält abgeleitete Stützwerte und die Antworten. Die exportierten Köpfe enthalten nur Gewichte, Typ und Bias. Die Aufgabe bleibt vorgegeben. Die [Auswertung](evidence/pt12/inquiry/study63.py) startet einen isolierten Prozess ohne NumPy, Wirt, Übungsdaten oder Prüfer. Erst danach wird mit den Sollwerten verglichen.

## Wo das Träumen heute steht

[PT11BE](LEARNING11BE_RESULTS.md) enthält [Reflexion und Simulation](../src/vibeweights/learning11be.py). Dort schlug die Simulation das Wiederholen echter Beobachtungen bei beiden untersuchten Entfernungen nur in vier von 24 Linien. Im privaten N62-Labor entstehen innerhalb einer Aufgabe neue Gewichte durch Mutation, Vererbung und erneutes Anpassen. Wiederholte Auswertung derselben Geschichte erzeugt keinen fortlaufenden Traumzyklus. N63 rechnet die Folgen möglicher Antworten voraus, schreibt jedoch nur echte Rückmeldungen in die Lerngeschichte.

Die [Analogieprobe](evidence/pt12/inquiry/REFLECTION.md) läuft getrennt vom Paket. Sie fragt, ob ein früherer Kopf nach einer anderen Zuordnung seiner Eingänge ein neues Problem erklären kann. Der Versuch ist vor der Auswertung beschrieben, bleibt explorativ und hat keinen Zugang zum Weltbildkern. Dass beide Aufgabenfamilien sechs binäre Eingänge besitzen, ist vorgegeben. Das System entdeckt keine freie semantische Verbindung zwischen Früchten und Schaltern. Der aktive Bestand, der Weltbildkern und Cale bleiben unverändert.

## Reproduktion

Python 3.12 mit NumPy 2.3.5, aus dem Repository mit einem OpenBLAS-Thread. Die [vier Aufzeichnungen](https://github.com/Griggelor/VibeWeights/actions/runs/53312244395) sind für die Wiederholung im Repository enthalten. Der Nachbau braucht keinen Modellabruf.

```bash
export OPENBLAS_NUM_THREADS=1
export PYTHONPATH=src:tests
python -B -W error -m unittest test_inquiry12 test_paths12 test_sprout12
cd docs/evidence/pt12/inquiry
python -B -W error -m unittest discover
python -B -W error study63.py fruit
python -B -W error study63.py
python -B -W error ablate63.py
python -B -W error reflection63.py
python -B -W error package63.py
```

## Ergebnisse und Entscheidung

**Keine Ablösung des bisherigen Verfahrens.** [Acht neue Schalterregeln](evidence/pt12/inquiry/fresh63.py), 768 neue Wirtsmessungen und je Regel 32 zurückgehaltene Fälle. Die Aufgaben sind die Vergleichseinheiten. Einzeltreffer innerhalb einer Aufgabe sind voneinander abhängig. Die Fehlerzahlen beziehen sich auf Ja als positive Klasse. Die letzte Spalte zählt Regeln mit 24 richtigen Unterrichtsantworten und mindestens einem Fehler auf unbekannten Eingaben.

| Verfahren auf der Schalterserie | Treffer von 256 | Falsch Ja | Falsch Nein | Perfekt gelernt, später Fehler |
|---|---:|---:|---:|---:|
| Lokal wie N62 | 198 | 35 | 23 | 5 |
| Lokale N62-Fragen, vier Quellen beim Lernen | 198 | 35 | 23 | 5 |
| Gemeinsam | 204 | 29 | 23 | 3 |
| Gewichtete Fragen N62 | 194 | 46 | 16 | 4 |
| Qwen | 191 | 36 | 29 | 4 |
| Phi | 202 | 31 | 23 | 4 |
| Granite | 197 | 33 | 26 | 3 |
| Gemma | 215 | 18 | 23 | 4 |
| N63 primär | 195 | 42 | 19 | 5 |
| N63 Startwert 64 | 195 | 36 | 25 | 4 |
| N63 Startwert 65 | 194 | 44 | 18 | 3 |

[Alle Einzelergebnisse, Fragen und Gewichte](evidence/pt12/inquiry/result.json) · [Wiederholung der Obstserie](evidence/pt12/inquiry/fruit.json) · [Gekreuzter Vergleich](evidence/pt12/inquiry/ablation.json)

Im Hauptlauf waren die Kontrollfehler aller acht Paare gleich. Beide Wege lieferten nach 24 Urteilen je Aufgabe identische Gewichte. Der Schutz der Eigenständigkeit funktioniert, die Auswahl hatte hier keine reale Auswahlmöglichkeit. Mit Startwert 64 wechselte der Schüler bei Aufgabe 5 und gewann sechs Treffer gegenüber dem eigenen Weg. Bei 65 blieb er bei seinem Entwurf und verpasste dort fünf Treffer. Bei der seltenen Regel 2 verdecken 31/32 richtige Antworten den Umstand, dass der Schüler nur einen von zwei positiven Fällen erkennt. Bei Regel 7 übersieht der Schüler beide positiven Fälle.

Die nachträgliche Trennung von Fragenwahl und Kontrollreserve erklärt einen Teil des Misserfolgs. Beide Wege in der Tabelle lernen ausschließlich lokal, die letzten vier reservierten Antworten zählen zum Budget und werden zum Schluss mitgelernt.

| Fragenwahl | Obst ohne Reserve | Obst mit Reserve | Schalter ohne Reserve | Schalter mit Reserve |
|---|---:|---:|---:|---:|
| Bisher | 233 | 214 | 198 | 194 |
| Erwarteter Informationsgewinn | 215 | 217 | 208 | 195 |

Ohne Reserve gewinnt die neue Planung bei Schaltern zehn Treffer und verliert bei Obst 18. Die Kontrollreserve ändert auch die Reihenfolge der verbleibenden Fragen. Beide Effekte hängen von den Aufgaben ab. Die alten Obstwerte mit lokaler, gemeinsamer und gewichteter Wahl wurden mit 233, 208 und 212 exakt reproduziert.

## Eine Verbindung zwischen zwei Themen

Im [Zusatzversuch](evidence/pt12/inquiry/reflection.json) kommen die unveränderten Obstköpfe ohne neue Zuordnung auf 195. Mit anderer Zuordnung der Eingänge bleiben nach Entfernen identischer Gewichte 2.595 Vorschläge. Der Schüler wechselt zweimal und erreicht 213. Bei Aufgabe 5 steigt die Zahl richtiger Antworten von 10 auf 26, bei Aufgabe 6 von 16 auf 18. Nur die alten Gewichte und die schon bezahlten Urteile werden verwendet. Das ist eine Auswertung privater Kandidaten ohne dauerhafte Freigabe.

Die fünfte Aufgabe fragt, ob bei Rot und Blau gleich viele Schalter an sind wie bei Schwarz und Gelb. Der vierte Obstkopf hatte gelernt, eine Teilmenge der Fälle mit genau zwei reifen Früchten zu erkennen. Nach der neuen Zuordnung meldet er Ja, wenn in jeder Gruppe genau ein Schalter an ist. Auch zwei leere oder zwei volle Gruppen wären gleich groß. Diese Fälle fehlen in seiner Regel. Alle vier Kontrollfragen waren hier Nein-Fälle. Im Schlussversuch erkennt er sechs von zwölf Ja-Fällen und alle 20 Nein-Fälle. Die scheinbar perfekte Kontrolle hat die fehlenden Fälle nicht erkannt.

Die erste Gewichtsmischung mit Startwert 63 erreicht ebenfalls 213. Sie erzeugt für Aufgabe 5 nach der Umordnung **denselben Kopf**. In der [nachträglichen Gegenprobe](PT12N63_NULL.py) erreichen 32 weitere Mischungen mit Startwerten 64 bis 95 insgesamt [184 bis 205 Treffer, Median 195](PT12N63_NULL.json). Eine rekonstruiert denselben Kopf für Aufgabe 5. Ohne Obstkopf 4 sinkt die Summe auf 197. Das stützt die Nützlichkeit dieses einzelnen Musters. Die Mischungen verändern die Anzahl unterschiedlicher Vorschläge und bewahren die Gewichtshäufigkeiten. Nur eine Aufgabenserie und eine stark dominierende Aufgabe erlauben keine Aussage über allgemeinen Wissenstransfer.

## Prüfung und Nachbau

* Lokal unter Linux mit Python 3.12.16 und NumPy 2.3.5 bestanden 87 Tests im verfügbaren PT12-Ausschnitt in 7,04 s, davon acht neue Schülertests. Sieben weitere Aufgaben- und Analogietests bestanden in 0,21 s. Eine absichtlich gelockerte Gleichstandsentscheidung ließ die Gegenprobe scheitern.
* [GitHub zum Schülerstand](https://github.com/Griggelor/VibeWeights/commit/0ee3a1f9bba972744708ffee78156e914cce8c54) mit elf erfolgreichen Workflows, darunter [3.375 PT11-Regressionen in 194,07 s](https://github.com/Griggelor/VibeWeights/actions/runs/53312647671). Keine Änderung am alten Kern.
* [Windows und Ubuntu](https://github.com/Griggelor/VibeWeights/actions/runs/53313078259) bestätigten jeweils 23 Schüler- und sieben Serienprüfungen, beide Studien, die Trennung der Effekte und die Analogieprobe. Keine übersprungenen oder fehlgeschlagenen Tests in diesen Läufen. Das zusätzliche Mischen mit 32 weiteren Startwerten wurde lokal in 11,97 s geprüft. Vom Repository aus mit `python -B -W error docs/PT12N63_NULL.py` reproduzieren.
* [Paketbau](evidence/pt12/inquiry/package63.py) unter Linux, Ubuntu und Windows mit demselben SHA-256 `1d983f7dbef9c601ab038bd9ac6bc2c16e1d947431a8c69a16df1ff3ed5a78f2`. Acht Lektionen wiederhergestellt, 512 Abfragen ohne Unterricht oder NumPy, negative Tests für beschädigte Daten, Rückweg zum N62-Labor. Der Test startet den Python-Einstieg direkt. Der Doppelklick auf Start.cmd wurde nicht simuliert.
* Laufzeiten lokal für Obst 24,03 s, Schalter 20,67 s, gekreuzten Vergleich 17,27 s, Analogien 7,66 s und Paketprüfung 12,31 s. Teilweise parallel, keine Leistungsvergleiche. Befehle mit Warnungen als Fehler. Der erste Aufruf über ein fehlendes externes Zeitmessprogramm startete die Obststudie nicht. Der vollständige Lauf mit der Zeitmessung der Shell war erfolgreich.

## PT12N64

Zuerst prüfen, ob der Schüler die Lücke seiner eigenen Analogie entdecken kann. Bei gleicher Gesamtzahl von Urteilen gezielt Gegenbeispiele zu einer Teilregel suchen, ohne zufällige Kontrollen völlig zu verlieren. Gegen bisherige lokale Fragen, bloßes Wiederholen, vertauschte Gewichte und eine gleich große Suche ohne frühere Köpfe prüfen. Die eigenen Vermutungen mit Herkunft getrennt behalten, nach einer echten Widerlegung revidieren und nach Neustart auf unabhängigen Familien prüfen. Keine Fortschreibung des Weltbildkerns allein durch wiederholte Simulation.
