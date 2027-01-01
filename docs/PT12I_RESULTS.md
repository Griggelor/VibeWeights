# PT12H, I und K · Vom Merken zur wiederholbaren Operation

1. Januar 2027 · Ausgang [PT12G](https://github.com/Griggelor/VibeWeights/commit/e7400a776c4e388e202c3938d50b9300304d7e1c) · [Plan vor der Abfrage](PT12I_PLAN.md) · [Methoden vor Auswertung](PT12I_METHODS.md) · [Zusatzversuch K](PT12K_PLAN.md) · [Messdaten und Nachbau](evidence/pt12/reason/)

**Das enge Ziel gelingt.** Ein Schüler kann aus kurzen Qwen3-Beispielen eine wiederholbare Ziffernoperation ableiten, nach dem Neustart auf viel längere Eingaben anwenden und Fehler eines ersten Versuchs durch eigene Prüfaufgaben mit externer Ja/Nein-Rückmeldung korrigieren. Die eigentliche offene Frage ist jetzt, wie der Schüler brauchbare Operationen außerhalb der von uns vorbereiteten Familie finden kann.

Der Projektinitiator priorisierte Denkfähigkeit, Eigenentwicklung und Autonomie über eine Optimierung des Faktenspeichers. ChatGPT und drei Agenten entwickelten zwei getrennte Lernverfahren, ein neuronales Gegenmodell, einen unabhängigen Prüfer sowie Gegenproben. Der Schüler bestimmt die Gewichte, in einer Variante auch Leserichtung und Zustandsteiler, vergleicht Vorschläge und wählt Prüfaufgaben. Von Menschen und Entwicklungssystem vorgegeben sind Dezimalsystem, Aufgaben, zulässige Bausteine, Korrektheitsmaß, Anpassungsverfahren und Prüfgrenzen. PT12J zur Verdichtung ist vertagt. Keine Veränderung von Weltbildkern, aktiver Population oder Qwen3. Der Versuch läuft als isoliertes Modul im Forschungszweig.

## Unterricht

Die [Fragen](evidence/pt12/reason/lessons.py) wurden vor den Läufen festgeschrieben. A bezeichnet a+b, B bezeichnet 3a+b. Beide erhalten dasselbe Lernverfahren ohne Kennzeichen als Eingabe. Eingabe und Ausgabe sind natürliche Zahlen in Dezimalschreibweise. Der Lehrer sieht drei gelöste Beispiele je Format. Die Schüler erhalten bei der Regelsuche nur Operanden und Wirtsausgaben. Die Aufgabe bleibt dem Lernalgorithmus unbekannt. Die Referenzrechnung läuft in der getrennten Bewertung.

Jeder Wirt bearbeitet je Operation 96 ganze Aufgaben mit zwei zweistelligen Operanden, 96 einzelne Spalten, 24 zusätzliche lokale Kontrollen und 24 getrennte vollständige Vergleichsaufgaben. Bei den Spalten steht der eingehende Zustand ausdrücklich als dritte Zahl in der Aufgabe. Die Umgebung liefert für A die Werte 0 bis 1 und für B 0 bis 3. Das ist eine erhebliche didaktische Hilfe. Der Hauptversuch aus ganzen Aufgaben sieht diese Eingaben nie.

[Erste Messung](https://github.com/Griggelor/VibeWeights/actions/runs/53138222629) · [Messung mit Unterstützung für aufgeteilte Gewichtsdateien](https://github.com/Griggelor/VibeWeights/actions/runs/53138403706). Die erste 1.7B-Ladung scheiterte vor Inferenz, da nur eine einzelne Datei erwartet wurde. Die Korrektur prüft den Index gegen das vollständige Inventar und die SHA-256-Werte aller Teile. Beide kleinen Wirte lieferten in der Wiederholung dieselben 960 Antworttexte. Bei Base änderten sich 459 Folgen von Logit-Abständen und drei Projektionsvektoren geringfügig. Der primäre Vergleich wird auf den Wiederholungsdaten erneut überprüft. Die Messdateien enthalten Modellrevisionen und Gewichtsprüfsummen. CPU, vier Threads, PyTorch 2.10.0, Transformers 4.57.1. Greedy bis Zeilenende, höchstens acht Tokens. Keine Reparatur fehlerhafter Antworten. Die zusätzlichen inneren Signale stammen vom letzten Eingabetoken vor Beginn der Ausgabe aus Schicht 14 und 24 mit je 96 projizierten Werten.

## PT12I · Was wird wirklich gelernt?

[Gesamtversuch](evidence/pt12/reason/experiment.py) · [Ergebnisse](evidence/pt12/reason/results.json) · [Prüfung](evidence/pt12/reason/exams.py)

* [Ganze Aufgaben](../src/vibeweights/discover12.py). Aus 7.200 Varianten wird nach Übereinstimmung der vollständigen Antworten gewählt. Die Suche lernt Leserichtung, zwei Zifferngewichte, Zustandsgewicht und Teiler. Dezimalstellen werden ausgerichtet. Die Ausgabestelle ist der Rest der Projektion bei Division durch zehn, der nächste Zustand der abgerundete Quotient beim gewählten Teiler. Die Präfixregel für den letzten Zustand ist vorgegeben. Bei zu wenig oder mehrdeutiger Evidenz bleibt die Antwort aus. Weder Beispiele noch Eingabepaare verbleiben im Modell.
* [Einzelschritte](../src/vibeweights/induce12.py). Ein ganzzahliges lineares Neuron lernt aus unzuverlässigen Ausgaben anhand möglichst vieler exakter Übereinstimmungen. Dünne und dichtere Vorschläge, kleine Mutationen und Entfernen von Gewichten konkurrieren. Hier geben wir die Leserichtung und die Aufteilung in Stelle und Übertrag fest vor. Diese Variante darf nicht als eigenständige Entdeckung des gesamten Algorithmus gewertet werden.
* [Neuronaler Vergleich](../src/vibeweights/auxiliary12.py). Ein kleines Netz mit 32 tanh-Einheiten lernt zusätzlich wahlweise die beiden inneren Projektionen nachzubilden. Identische Eingaben, sichtbare Antworten, Starts und Optimierung mit und ohne Zusatzaufgabe sowie mit verschobenen Merkmalen. Nur der Hauptausgang wird verwendet. Anders als bei PT12G sind Aktivierungen unmittelbar Teil des Lernziels.
* [Unabhängige Prüfung](evidence/pt12/reason/test_exams.py). Pro Aufgabe 648 bisher unbekannte Eingabepaare, jeweils 108 mit 2, 4, 8, 16, 32 oder 64 Stellen. Einschließlich ungleicher Längen, Überträgen, vertauschten Operanden und Nullen. Die vollständige Zahl muss stimmen. Die Goldwerte wurden mit Ganzzahlen und zusätzlich per Decimal unter eigener Präzision geprüft. Beide Aufgaben verwenden dieselben Operanden. Kein bloßer Schlüsselabruf kann auf diesen disjunkten Paaren einen Treffer erzielen. Lokale Muster können aus dem Unterricht bekannt sein. Neben einer zustandslosen Neusuche und verdrehten Antworten prüfen wir eine starke direkte affine Anpassung auf ganze Zahlen, die auf die eingebaute Ganzzahlarithmetik zurückgreift.

| Wirt | Aufgabe | Ganze Lehrantworten richtig / 96 | Spalten richtig / 96 | Schüler aus ganzen Antworten / 648 | Ohne Rückkopplung / 648 | Schüler aus Spalten / 648 | Direkte affine Anpassung / 648 |
|---|---|---:|---:|---:|---:|---:|---:|
| Qwen3-0.6B-Base | A | 96 | 95 | 648 | 124 | 648 | 648 |
| Qwen3-0.6B | A | 93 | 93 | 648 | 124 | 648 | 648 |
| Qwen3-1.7B | A | 96 | 96 | 648 | 124 | 648 | 648 |
| Qwen3-0.6B-Base | B | 6 | 40 | 0 | 0 | 648 | 648 |
| Qwen3-0.6B | B | 4 | 31 | 0 | 0 | 648 | 0 |
| Qwen3-1.7B | B | 19 | 54 | 0 | 0 | 648 | 648 |

A liefert für alle drei Wirte das Programm [−1, 1, 1, 1, 10]. Es liest von rechts, hat für beide Ziffern und den Übertrag Gewicht eins und teilt den Zustand durch zehn. Bei vertauschten Lehrantworten erzielt die neue Suche für A und B null Treffer. Bei B lässt der Hauptversuch aus ganzen Aufgaben in allen Fällen die Antwort offen. Die vorgeschaltete 25-Prozent-Hürde kann bei 4 bis 19 richtigen Antworten von 96 auch die wahre Regel aussperren. Die direkte affine Kontrolle zeigt, dass trotz schlechter Lehrer zwei Datensätze für eine einfachere Suche reichen. Wir haben die Schwelle nach Sichtung nicht geändert. Die aus Spalten trainierte Lösung für B lautet [0, 3, 1, 1] für konstanten Anteil, erste und zweite Ziffer sowie vorherigen Zustand.

Im gesonderten direkten Vergleich mit 24 Aufgaben je Operation erzielten die Wirte in Tabellenreihenfolge für A 20, 12 und 22 Treffer, für B 1, 1 und 3 Treffer. Der jeweilige Spaltenschüler erreichte 24 von 24. Dieser Vergleich ist eng. Der Schüler erhält eine auf die Aufgabe passende Architektur, der Wirt eine kurze Textvorlage ohne freie Rechenzeit. Hieraus folgt keine allgemeine Rangfolge der Modelle.

| MLP-Lehrziel | A ganze Aufgaben / 5.832 | B ganze Aufgaben / 5.832 | B unbekannte lokale Eingaben / 2.493 |
|---|---:|---:|---:|
| Nur sichtbare Ausgaben | 5.682 | 119 | 697 |
| Zusätzlich innere Werte | 5.682 | 111 | 708 |
| Zusätzlich vertauschte innere Werte | 5.682 | 111 | 707 |

Summen über drei Wirte und drei Initialisierungen auf identischen Prüffragen. Keine 5.832 unabhängigen Aufgaben. Für die lokale Prüfung wurden auch Demonstrationen und Kontrollen entfernt. Die kleine lokale Differenz schlägt sich nicht in besseren Endergebnissen nieder. Die erfolgreiche Regel und die neuronale Kontrolle sind separate Verfahren. Ein Nutzen der untersuchten inneren Repräsentationen für die abgekoppelte Denkfähigkeit ist nicht belegt.

## PT12H · Was schützt der Wechsel?

[Entscheidung und Abruf](../src/vibeweights/reason12.py). Alle sechs Reihenfolgen aus den drei Wirten. Pro Station 72 vollständige Lehrbeispiele für die Regelsuche und 96 Spalten für das Neuron. Auf den verbleibenden 24 Aufgaben sieht jede Station einen frischen Block zu acht. Zuerst werden alle Vorschläge protokolliert, dann werden Zustand und Ausgaben über JSON neu eingelesen und erst danach binär beurteilt. Pro Station acht Aufgaben mit bis zu drei bewerteten Antworten. Das misst einen Versionswechsel im Beispiel, keine lange Folge real verspäteter Rückmeldungen. Ein Punkt je Treffer, minus einer je Fehler, null bei Enthaltung. Bei Gleichstand bleibt die frühere Regel.

Nach dem ersten Wirt wählt der Schüler für A die ganze Regel, für B den lokalen Experten. An den nächsten beiden Stationen bleibt er dabei. Jede Zwischenstufe erreicht alle 648 Treffer pro Aufgabe. Die lokalen Experten aller drei Wirte sind identisch. Festhalten am ersten lokalen Experten, Ersetzen durch den jeweils neuen lokalen Experten und Wahl nach 24 Fachkontrollen sind ebenfalls perfekt. Bloßes Festhalten oder Ersetzen nur mit ganzen Regeln erzielt alle Treffer für A und keinen für B. Die Unterschiede erklären sich durch den Zugriff auf einen passenden Experten. Die Fähigkeit, zunehmend zuverlässiger zwischen starken und schwachen Wirten zu wählen, bleibt offen.

Die unabhängige Gegenprüfung deckte widersprüchliche Urteile für identische Ausgaben und unplausible Historieneinträge auf. Vor der Reparatur 15 fehlschlagende Teilprüfungen und drei unkontrollierte Fehler. Jetzt werden unter anderem falsche Revisionen, geänderte Kandidaten, Widersprüche, doppelte Gutschrift für verschiedene Zahlen, inkonsistente Zählungen und unzulässige Gleichstandsentscheidungen abgewiesen. Die Historie prüft interne Konsistenz. Sie beglaubigt keine externe Quelle.

## PT12K · Selbstverbesserung nach der Trennung

[Suchverfahren](../src/vibeweights/practice12.py) · [Prüfung](evidence/pt12/reason/selfstudy.py) · [Vollständige Verläufe](evidence/pt12/reason/practice.json)

Separater explorativer Versuch mit viel weniger Unterricht. Je Wirt fünf vorab bestimmte Ziehungen mit acht Spalten. Nach der Trennung stehen dem Lerner nur diese Erfahrungen, das erste Neuron und seine Hypothesen zur Verfügung. 1.296 allgemeine Kombinationen aus vier ganzzahligen Gewichten von −1 bis 4, ergänzt um lokale Mutationen des ersten Neurons. Beide richtigen Regeln liegen schon im vorgegebenen Suchraum. Die Lehrantworten gewichten die Alternativen. Der Schüler wählt Eingaben und eine vorgeschlagene Antwort aus dem Kandidatenfeld, um die verbleibende gewichtete Menge möglichst gleichmäßig zu trennen. Der externe Prüfer antwortet ausschließlich mit ja oder nein. Widersprechende Varianten scheiden aus. Der Lernende kennt die Lösung nicht, der Prüfer kennt sie. Ein falsches Urteil kann die richtige Regel dauerhaft entfernen. Die feste Gegenprobe nimmt die nächste unterscheidende Aufgabe aus derselben gemischten Reihenfolge und die populärste unterscheidende Antwort. Sie ändert somit auch die gewählte Vermutung.

Alle Rückfragen haben links drei Stellen. Die spätere Messung umfasst 192 neue Aufgaben je Operation mit 7, 13 und 31 Stellen, jeweils 64 pro Länge. Die Ergebnisse wirken nicht auf die Auswahl. Die Tabelle zählt Durchgänge mit 192 von 192 Treffern nach höchstens der genannten Zahl von Urteilen.

| Aufgabe und Strategie | Start | 4 | 8 | 16 | 24 | Urteile insgesamt |
|---|---:|---:|---:|---:|---:|---:|
| A aktiv mit Qwen3 / 15 | 15 | 15 | 15 | 15 | 15 | 31 |
| A feste Reihenfolge mit Qwen3 / 15 | 15 | 15 | 15 | 15 | 15 | 30 |
| A aktiv ohne Qwen3 / 5 | 0 | 0 | 0 | 0 | 3 | 106 |
| B aktiv mit Qwen3 / 15 | 7 | 12 | 15 | 15 | 15 | 68 |
| B feste Reihenfolge mit Qwen3 / 15 | 7 | 13 | 15 | 15 | 15 | 52 |
| B aktiv ohne Qwen3 / 5 | 0 | 0 | 3 | 5 | 5 | 43 |

Der Durchlauf ohne Lehrdaten ist für denselben Start unabhängig vom Wirtsnamen identisch und wird daher nur einmal je Start gezählt. In der Datei stehen 90 Verläufe einschließlich der geteilten Kontrollen, entsprechend 70 nach deren Zusammenfassung. Die 15 Läufe beruhen auf drei verwandten Modellen, denselben fünf Stichproben und derselben Prüfung. Die 192 Aufgaben werden je Lauf erneut verwendet. Qwen3 erspart in diesen Versuchen externe Urteile, benötigt aber zuvor acht eigene Abfragen. Aus der Anzahl der Urteile allein folgt keine Rechenkostenersparnis. Bei B steigen die exakten Treffer der aktiven Variante von 1.346 auf 2.880 aus 2.880 wiederholten Prüfungen. Bei den berichteten Messpunkten verliert kein zuvor perfekter Durchgang seine Vollständigkeit. Die aktive Auswahl kostet mehr als die einfachere feste Reihenfolge.

**Anschauliches Beispiel im Paket.** Base, B, Start 1. Nur drei der acht Lehrantworten sind korrekt. Das erste Neuron [0, 3, 0, 5] löst keine der 192 neuen Aufgaben. Die abgegebenen Vermutungen werden dreimal bestätigt, zweimal zurückgewiesen und einmal bestätigt. Von 1.350 Kandidaten bleiben 234, 42, 8, 7, 6 und schließlich einer übrig. Die letzte Variante [0, 3, 1, 1] löst alle 192. Das Beispiel wurde zur Illustration ausgewählt. Die Tabelle berücksichtigt auch alle übrigen Läufe.

## Nachbau und Tests

[Windows und Ubuntu](https://github.com/Griggelor/VibeWeights/actions/runs/53139689398) · [PT11 und Studio](https://github.com/Griggelor/VibeWeights/actions/runs/53139193218) · [Quellstand des Pakets](https://github.com/Griggelor/VibeWeights/commit/e87dd31186e1e8a0e7fe723a69d07011ce4ba923)

Python 3.12 im Projektstamm unter Linux. Das Archiv enthält die tatsächlich gemessenen Antworten. Für die Wiederholung sind keine Wirtsgewichte nötig.

```bash
python -m pip install numpy==2.3.5
export PYTHONPATH=.:src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=docs/evidence/pt12/reason
python -B -W error -m unittest test_symbiont12 test_host_choice12 test_induce12 test_discover12 test_auxiliary12 test_reason12 test_practice12
python -B -W error "$d/test_exams.py"
python -B -W error "$d/test_splits.py"
python -B -W error "$d/verify.py"
python -B -W error "$d/package.py"
```

Je Plattform 39 Modultests einschließlich der bisherigen PT12-Prüfungen, fünf Prüfungen des Examens und drei für Trennung und Gegenproben. Zusammen unter drei Sekunden je Plattform für die 47 Tests laut GitHub-Protokoll. Hinzu kommen vollständiger Nachbau und Paketprüfung. PT11 meldet 3.375 erfolgreiche Tests in 288,924 Sekunden, Studio erfolgreich. Keine übersprungenen Tests in den genannten Unittest-Summen. Die erste fehlgeschlagene Messung 1.7B ist oben dokumentiert. Für frische Wirtsläufe den Workflow pt12-teach verwenden. Die eigentliche Inferenzzeit betrug 186,9 Sekunden für Base, 186,2 für das nachtrainierte kleine Modell und 500,7 für den größeren Wirt. Modellbeschaffung kommt hinzu. Geänderte numerische Messwerte getrennt archivieren. Der Nachbau prüft die gespeicherten Dateien anhand von [Prüfsummen](evidence/pt12/reason/captures.json).

Paket VibeWeights-PT12K.zip, 32.965 Bytes. SHA-256 `a5235b33d9496452f40f1d23d2c213e581c79d20a5841f6a48a2176e9ade26c9`. Ubuntu, Windows und lokaler Nachbau identisch. Die kleine Parameterdatei beansprucht 214 Bytes einschließlich Vorzustand, Nachweisen und Prüfsumme. Der generische Ausführungsalgorithmus liegt separat im Programmcode. Die Parametergröße wäre als Kompressionsrate von Qwen3 irreführend. Das Paket enthält weder den Wirt noch den Prüfalgorithmus für die richtigen Lösungen. Zum Nachspielen von B sind acht Wirtsantworten und sechs Urteilsbits in Unterricht.json enthalten. Nach Entfernen dieser Datei wurden im frischen Prozess mit Python -I -S alle 1.296 Aufgaben über die Konsole richtig beantwortet. Unabhängig davon wurde C mit neun Ja/Nein-Antworten für a+3b angelernt und an einem neuen Paar überprüft. Die Windows-Startdatei ist eine Hülle um den getesteten Python-Befehl. Das manuelle Doppelklicken wurde nicht geprüft.

Nach dem Entpacken Start.cmd oder `python -I -S -B -X utf8 console.py` ausführen. `A 99999 1` startet die Addition, `B 12345 678` den Vergleich vor und nach den Rückfragen. `demo` führt die Suche mit den protokollierten Urteilen erneut aus. `lernen` ermöglicht eine eigene Regel C im aktuellen Prozess. Die Variante C nutzt keinen Qwen3-Unterricht und kann bis zur Erschöpfung ihres Fragenvorrats weiterfragen. Der Messversuch K hat dagegen ein Limit von 24 Urteilen. Ergebnisse mit ungeeigneter oder widersprüchlicher Regel sind unverlässlich.

**Nächste Forschungsentscheidung.** [PT12L bis N](BACKLOG.md#nächste-arbeitspakete) sollen die Grenzen der aktuellen Erklärungen erkennbar machen, die Zerlegung dem Schüler übertragen und den Wirtswechsel an tatsächlich widersprechenden, leistungsfähigen Experten testen. Eine neue Faktenkompression würde diese Kernfragen offenlassen.
