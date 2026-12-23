# PT11AS · Herkunft, Verfahren und Wiederaufnahme

23. Dezember 2026 · [Vorhaben](PT11AS_PLAN.md) · [Zusatzversuch](PT11AS_FOLLOWUP.md) · [Ergebnisse](PT11AS_RESULTS.md) · [Daten](evidence/pt11/experience11as/)

## Was tatsächlich fortgesetzt wurde

Die vier Linien 16521, 16522, 17521 und 17522 behalten die in [PT11AR](COURSE11AR.md) geschützten Ursprünge. Der [Schutzlauf](../scripts/protect11as.py) rekonstruiert jede Textlinie, registriert den bisherigen PT11AR-Übergangsschüler und prüft diesen vor und nach dem Aufruf eines neuen Spezialisten. Der neue Spezialist wird in diesem Test anschließend wieder entfernt. Der Leser darf keine geänderten Antworten und das Gastregister keine Unterrichtseinträge hinterlassen. Die früheren Referenzwerte gelten auch für seltene und abhängige Fälle.

Die Videofortsetzung rekonstruiert zusätzlich den privaten Schüler aus PT11AP, seinen rekurrenten Aufbau aus PT11AQ und den nach weiteren Erfahrungen gespeicherten Stand des Zweigs mit gewähltem Lehrer aus PT11AR. Das Siegel dieses letzten Netzes muss vor und nach der Untersuchung identisch sein. Die logischen Regelwelten und die gelernte Fragenbewertung sind neue private Erweiterungen. Das Wissen der Text- und Videospezialisten wird ihnen nicht als Vorwissen zugerechnet. Die vier Linien teilen ihre synthetischen Gesetzmäßigkeiten und Filme. Sie sind keine vier unabhängigen Datenbestände.

## Die Schüler entscheiden vor der Antwort

[Erfahrungsfolge](../scripts/life11as.py) · [Wahl und Übergangsköpfe](../src/vibeweights/experience11as.py) · [Gastfragen](../scripts/guest11as.py)

Zwei zufällige Permutationen auf vier Symbolen bilden eine Welt. Doppelte Ziehungen über verschiedene Welten sind möglich. Jede Linie beginnt mit vier zufälligen, verschiedenen Einzelerfahrungen. In jedem der nächsten 24 Zeitpunkte kann sie von zwei erreichbaren Startzuständen aus eine der beiden Operationen ausprobieren. Sie darf bereits bekannte Ergebnisse überprüfen oder keine Beobachtung kaufen. In den ersten acht Welten ist in der ersten Hälfte jeder dieser Welten auch eine Gastfrage möglich. Jede Gastzeile darf höchstens einmal je Welt angefragt werden. Die Auswahl beruht auf einer laufend gelernten linearen Schätzung des eigenen Ertrags. Sie sieht u. a. Unsicherheit, geschätzte Anschlussmöglichkeiten, Alter einer Beobachtung und die Anzahl der Hinweise für den Gast. Eine Unsicherheitsprämie mit Faktor 0,32 und zwölf Prozent zufällige Erkundung eröffnen Alternativen. Die pauschalen Kosten von 0,10 für einen Versuch, 0,075 für eine Prüfung und 0,14 für die Gastfrage sind gewählte Werte der Entscheidungsregel, keine gemessenen Sekunden.

Die [Protokolle](evidence/pt11/experience11as/trace16521.json) enthalten Welt, Zeitpunkt, erreichbare Zustände, Wahl, untersuchte Zeile, geschätzten Ertrag, Unsicherheitsprämie und Vorhersage. Erst danach ergänzt der Simulator Antwort, Bestätigung und Korrektur. Ein neuer oder tatsächlich revidierter Übergang bringt die Belohnung eins plus dem geschätzten Einfluss auf selbst konstruierbare Zweischrittversuche. Die Gewichte der Wertschätzung entwickeln sich auch zwischen Welten weiter. Dieses Lernziel belohnt bestätigte Neuerungen. Ein Einfluss auf spätere Prüfungen geht nicht direkt ein. Alle Angebote gehen aus unserer Schnittstelle hervor.

Die lokale Übergangsschicht hat acht Softmax-Zeilen. Die symmetrische Aktualisierung einer neuen Zeile wird mit 96 skalaren Gradientenschritten berechnet. Bei einer bestätigten Änderung ersetzt die neue Zeile die alte im aktuellen Zweig. Die Historie erhält beide Belege. Ein Weltwechsel fügt eine neue Schicht an. Der Versuch beschränkt die Anzahl der Welten, das Register hat keine feste Anzahl von Einträgen. Der Schüler kennt die aktuelle Weltkennung. Er muss Kontextgrenzen nicht selbst erkennen. In jeder dritten Welt tauscht der Simulator nach zwölf Gelegenheiten zwei Ziele desselben Operators. Zeitpunkt und Index werden der Wahlregel nicht als Änderungssignal gemeldet.

**Einzelne Frage.** Vier Anfangsbelege, je Linie und Welt getrennt. Alle Varianten teilen exakt diesen Start. Der gezielte Vergleich priorisiert die Zeile mit der größten Unsicherheit gewichtet nach erwarteter Zahl zusätzlicher Zweischrittversuche. Die eigene Beobachtung ist auf erreichbare Startpunkte beschränkt, die direkte Antwort und der Gast können alle offenen Zeilen adressieren. Die zufällige Frage zieht gleichverteilt eine offene Zeile. Die freie Entscheidung kann auch eine Kontrolle oder eine Enthaltung sein. Nur die freie Linie lernt anschließend weiter. Die externe Bewertung zählt 224 Ketten je Welt vollständig aus, also alle Wege der Längen drei bis fünf ab vier Zuständen. Die Verkettung in dieser Teilprüfung ist vorgegeben. Die 90-Prozent-Schwelle gilt für die größte fortgepflanzte Ausgabewahrscheinlichkeit. Die Welt ist deterministisch, die geänderte Zuordnung kann diese Sicherheit trotzdem entwerten.

## Dory als getrennte Quelle

[Vorbereitung](../.github/workflows/pt11as-prepare.yml) · [Inferenz](../.github/workflows/pt11as-guest.yml) · [Originalwerte](evidence/pt11/experience11as/guest.json)

Dieselbe [BF16-Revision](https://huggingface.co/nvidia/NVIDIA-Nemotron-Labs-Dory2.0-4B-GGUF/tree/a08b6fd522cfca5b2a5d63cb075073da944125c9) mit geprüfter Prüfsumme, derselbe [CPU-Stand](https://github.com/shan18/llama.cpp/tree/c7a2009584dce855eb7dece379010e89f1ceb521) und derselbe [Prozess](../scripts/dory11ar.cpp) wie zuvor. Der Gast sieht jeweils zwei oder drei andere Zeilen sowie den Hinweis, dass jedes Ausgabesymbol einmal vorkommt. Die gesuchte Zeile bleibt verborgen. Vier Schleifen und ein Fortsetzungstoken unter A bis D. Kein Dialogverlauf. Die veralteten Aufrufe der festen C-Schnittstelle sind aus PT11AR bekannt.

Alle 64 potenziellen Antworten werden vorab einmal abgefragt. Die Wahlregel bekommt weder diese Tabelle noch die Trefferquote vor ihrer Entscheidung. Der Simulator schlägt erst nach Auswahl der Zeile den Vorschlag nach. Jeder Vorschlag wird gegen die simulierte Welt geprüft. Ein abgelehnter Vorschlag bringt keine korrigierte Ausgabe und keinen Gewichtseintrag. Der Prüfaufwand ist zusätzliche externe Information. Die Nachrechnung verwendet dieselben Messwerte in den vier getrennten Verläufen. Das sind keine 64 unabhängigen Gespräche je Schüler. Gastzeiten umfassen den dokumentierten Vorwärtslauf. Die Zeiten der Schüleraufträge umfassen zusätzlich Methodenlernen, Gegenkopien und Auswertung, ohne Wartezeit für Modellabruf und Kernrekonstruktion. Daraus lässt sich keine direkte Geschwindigkeitsrelation pro Anfrage ableiten.

## Methoden unabhängig von den Übergängen

[Netz](../src/vibeweights/method11as.py) · [Auswertung](../scripts/study11as.py) · [Eigenständige Anwendung](../scripts/apply11as.py)

Pro Demonstration sind drei wechselnde Operatoren als Zeilenmatrizen, ein Anfangswert und ein Endwert gegeben. Dazwischen liegt ein unbekannter Weg. Das Netz mischt an jedem inneren Schritt über Softmax drei angebotene Operatoren und eine Identität. Der Fehler ist die negative Log-Wahrscheinlichkeit des beobachteten Endwertes. Gradienten laufen durch die Folge der Matrixprodukte. Der Suchaufwand wächst von einer bis zu acht Positionen mit höchstens fünf Neustarts je Länge und 250 Aktualisierungen je Start. Diese Grenzen sind konfigurierbar. Sobald ein diskreter Vorschlag die gesamten Demonstrationen erklärt, wird die Wahl der Positionen mit Logits von ±16 fixiert. Der Weg kann Operationen mehrfach verwenden, weglassen oder umordnen. Operatorbegriff, Positionsauswahl und Matrixprodukt sind vorgegeben.

Die vier Zielwege sind nur dem Generator und Prüfer bekannt. Die 48 Lehrfälle je Weg verwenden wechselnde Permutationen mit fünf Symbolen. Die beiden getrennten Prüfsätze mit je 128 Fällen pro Weg und Linie enthalten sieben Symbole und neue, nicht umkehrbare Abbildungen. Mindestens zwei Eingaben haben denselben Ausgang. Zusätzlich werden Symbolnummern und die Reihenfolge benannter Rollen vertauscht. Ein fester Übersetzer stellt die Rollenreihenfolge wieder her. Diese zweite Darstellung zählt nicht doppelt. Die Umkehrkontrolle kennt den Zielweg und kehrt ihn um. Ein symmetrischer Weg bleibt dabei identisch. Die versiegelten Methodengewichte ruhen während des anschließenden Unterrichts. Die verzögerte Prüfung misst Abruf und Übertragung aus einem erhaltenen Spezialisten. Interferenz in gemeinsam genutzten Gewichten untersucht der Traumversuch.

Eine zusätzliche Gegenprobe wendet die Methoden auf die zwei tatsächlich erlernten Operatoren der aktuellen Welt und den ersten Operator der benachbarten Welt an. Pro Linie entstehen 768 Fälle. In einem neuen Prozess erhält der Schüler nur die Gewichte und die zu bearbeitenden Eingaben. Der Kontrolllauf verwendet dieselben Methoden mit vollständig korrekten Übergängen.

## Traum und eigene Vorschläge

[Gemeinsamer Decoder](../src/vibeweights/dream11as.py) · [Zusätzliche Rückfrage](../scripts/revisit11as.py)

Ein gemeinsamer trainierbarer Decoder von zwölf auf 32 Zahlen und ein erweiterbarer Vektor mit zwölf Zahlen pro Welt bilden die private Kandidatenkopie. Aus 24 Welten lernt sie zunächst 45 Schritte. Der Decoder und die Vektoren werden kopiert. Ein Zweig pausiert. In drei weiteren Zweigen folgen je 55 Schritte. Der Traum lässt die erhaltenen Spezialisten Wahrscheinlichkeiten für selbst erzeugte Zweischrittfolgen liefern. Pro Welt werden bis zu acht sichere Vorschläge mit der größten Abweichung zur aktuellen Kopie gewählt. Die Ableitung berücksichtigt die Verwendung beider Operationen. Die Gegenprobe verschiebt die Lehrer zwischen Welten. Die Wiederholung nutzt ausschließlich die letzten bestätigten Einzelwerte dieser Welten. Kein Zweig bekommt eine zusätzliche Beobachtung. Dieselbe Zahl von Aktualisierungen bedeutet je nach Lehrer unterschiedliche Rechnung.

Nach Neustart werden die Vektoren um 24 Welten erweitert. Alle Zweige üben ausschließlich diese weiteren Beobachtungen für 45 Schritte. Die erste Hälfte erhält dabei keine Wiederholung. Tatsächlich erzeugt die Simulation die getrennten Verlaufsspeicher vor der Nachrechnung. Die spätere Hälfte tritt erst bei der Erweiterung in den Decoder ein. Erfasst sind je Abschnitt Treffer der wahrscheinlichsten Antwort, sichere Treffer, sichere Fehler, Enthaltungen und mittlere quadratische Abweichung der Verteilung vom Einheitsvektor. Die Originalköpfe bleiben lesbar. Ein Entzug entfernt sämtliche Belege einer Zeile und prüft, ob die übrigen Ausgaben erhalten bleiben und sich der Ausgangszustand wiederherstellen lässt.

Die [zusätzliche Hypothese](PT11AS_FOLLOWUP.md) verwendet 48 weitere Weltziehungen. Die Häufigkeit mehrfach belegter Ziele schätzt jeder Schüler aus seinen früheren vollständigen Prognosen. Bei ungewöhnlichen Doppelbelegungen wird die ältere beteiligte Zuordnung nochmals angefragt. Der zufällige Vergleich ist der exakte Mittelwert über acht mögliche Abfragen auf denselben Zuständen. Die Fragezeitpunkte sind für alle Varianten identisch. Eine weitere explorative Kontrolle setzt die Wertschätzung der Aktionen zurück und erhält den Zufallszustand für die Erkundung. Dadurch bleiben angebotene Startpunkte und Zeitpunkte der zufälligen Erkundung gleich. Die Zahl der gekauften Beobachtungen bleibt frei.

## Online nachgeforderte Berechnung

[Erfassung](../scripts/film11as.py) · [Wahl](../src/vibeweights/budget11as.py) · [Lauf](../scripts/movie11as.py)

KTH wird gegen die [früheren Prüfsummen](evidence/pt11/video11ah/kth.json) kontrolliert. Für die Wiederherstellung des gewählten PT11AR-Zweigs werden dessen frühere Trainingsfenster nochmals verwendet. Die Bildstatistiken für das neuronale Netz bleiben die von EPFL. Für die neue Untersuchung werden alle vollständigen 37-Bild-Abschnitte jeder KTH-Aufnahme ab Bild null verwendet. Sämtliche Aufnahmen einer Person liegen in derselben Teilung. Die KTH-Prüfpersonen waren bereits in früheren Projektberichten zu sehen. Als zusätzliche ungeübte Ganzaufnahme dient [vtest.avi aus dem festgelegten OpenCV-Stand](https://github.com/opencv/opencv/blob/49486f61fb25722cbcf586b7f4320921d46fb38e/samples/data/vtest.avi). Die Aufnahme allein belegt keine allgemeine Übertragbarkeit.

Aus der Vergangenheit kommen Helligkeit, Bewegung, Schwankung und die Geschwindigkeit des horizontalen Bewegungsschwerpunkts. Ziel sind die mittleren absoluten Bildänderungen im Raster aus vier mal acht Zellen in den nächsten fünf Bildern, skaliert wie in PT11AQ. Die [festgelegten Ereigniskriterien](PT11AS_PLAN.md) werden erst für die getrennte Auswertung verwendet. Eine Änderung des Schwerpunkts kann auch durch eine Kamerabewegung, mehrere Personen oder die Bewegung einzelner Gliedmaßen entstehen. Die Einteilung ist keine manuelle Annotation von Handlungen.

Zunächst steht für jedes Fenster die Fortschreibung der letzten Bewegung zur Verfügung. Die gelernte Entscheidung kombiniert elf sichtbare Merkmale und das fortgeschriebene Raster mit 128 zufälligen, festgehaltenen nichtlinearen Merkmalen. Eine regularisierte Regression lernt auf den Trainingspersonen die erwartete Fehlerreduktion durch vier rekurrente Schritte. Ein unabhängiger Vergleich prüft allein die Größe der letzten sichtbaren Bewegung. Beide Verfahren verwenden das 75-Prozent-Quantil der eigenen Trainingswerte. Die feste Alternative vertieft jedes vierte Fenster.

Je 16 aufeinanderfolgende Fenster in der gespeicherten Reihenfolge stehen vier Vertiefungen zur Verfügung. Am Ende gilt der abgerundete Anteil des bekannten Restes. Wenn die verbleibenden Plätze gerade noch für die Quote reichen, muss die Methode diese Plätze nutzen. Innerhalb einer Aufnahme bleibt die zeitliche Reihenfolge erhalten. Ein Quotenblock kann über eine Aufnahmengrenze reichen. Die Entscheidung sieht keine späteren Messwerte. Die Protokolle enthalten alle drei Masken und die geschätzte Fehlerreduktion vor der Bewertung. Nur ausgewählte Fenster werden durch den Bildeingang und die vier rekurrenten Schritte geschickt. Die Fortführung des unveränderten Basismodells, allgemeine Vorverarbeitung und Training sind zusätzliche Kosten. Die Messzeiten der ausgewählten Netzausführungen und der gelernten Wahl sind getrennt erfasst. Eine Gleichheit der Zahl teurer Aufrufe impliziert keine identische Gesamtzeit.

## Reproduktion und Fortsetzung

Im Projektverzeichnis mit Python 3.12 und NumPy 2.3.5. Für alle früheren PT11-Tests sind zusätzlich die Pakete des [Testauftrags](../.github/workflows/pt11as-check.yml) erforderlich.

```bash
export PYTHONPATH=src:scripts
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
python -m unittest discover -s tests -p 'test_*11as.py'
python tests/audit11as.py
```

Die [Nachrechnung](../tests/audit11as.py) reproduziert die Entscheidungen, Methoden, Traumkopien und Zusatzprüfungen. Sie kontrolliert die protokollierten Videoquoten, Personen- und Ereignismittel, Elternzustände und Kernbelege. Der vollständige Videolauf und die Gastlogits sind eigenständige Rechenschritte. Die Quelldateien und Modellgewichte werden nicht mitgeliefert. Für eine erneute Inferenz zuerst den [CPU-Bau](../.github/workflows/pt11as-prepare.yml) und den [Gastauftrag](../.github/workflows/pt11as-guest.yml) ausführen. Die Schutzaufträge verwenden die archivierten Antworten. Neue Logits wären als eigenes Experiment zu versionieren. Mit sechs entpackten GitHub-Auftragsprotokollen aus dem Originalversuch kann die Ablage in einem neuen Verzeichnis rekonstruiert werden.

```bash
python tests/audit11as.py NEUES_VERZEICHNIS GAST_LOG VIDEO_LOG SCHUTZ_1 SCHUTZ_2 SCHUTZ_3 SCHUTZ_4
```

Ein Beispiel für einen getrennten Neustart einer Linie aus dem Repository. Die Tupel bezeichnen Methodennummer, Welt und Startwert. Der Prozess benötigt die Gewichte, ohne den Gast aufzurufen.

```python
import json
from pathlib import Path
from apply11as import Application
from vibeweights.experience11as import Agency

path = Path("docs/evidence/pt11/experience11as/line16521.json")
line = json.loads(path.read_text())
pupil = Application(line["state"])
print(pupil.scores([(0, 0, 1), (2, 17, 3)]))
policy = Agency.load(line["policy"])
```

Die Dateien enthalten die Hauptzustände der 48 Welten, vier Verfahren und die fortsetzbare Fragenbewertung einschließlich Zufallszustand. Die Zusatzwelten, Traumkopien und Videonetze werden aus den dokumentierten Quellen rekonstruiert. Die bei der Prüfung verwendete Anwendung liest ausschließlich den Unterbaum `state`. Frühere Originaldateien bleiben unverändert.
