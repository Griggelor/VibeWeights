# PT11Q · Was bleibt in den Gewichten und welche Frage hilft?

22. Dezember 2026 · [Vorabplan](PT11Q_PLAN.md) · [Zusatzplan](PT11Q_TRANSLATION.md) · [Vorstufe PT11P](PT11P_RESULTS.md) · [Roadmap](ACTIVE_ROADMAP.md) · [Journal](DEVELOPMENT_LOG.md)

**Zwischenwerte werden neuronal lesbar. Ihre Vorhersage verbessert das gemeinsame Urteil bisher nicht verlässlich.** Das beste Ergebnis auf verschobenen Zahlen liefert eine von außen gewählte Darstellung der Eingaben. Bei den Fragen gewinnt die Auswahl nach Uneinigkeit. Die direkte Prüfung eines verdächtigen Belegs schützt besonders gut vor unnötigen Wechseln. Alle bisherigen Stände bleiben erhalten. Keine Übernahme und keine Versetzung.

## Versuchsrahmen und Schutz

Der [Neuaufbau](../scripts/lineage11q.py) wiederholt PT11M Deep, PT11N Active, PT11O und PT11P Invent in der Plus-Welt. Die ersten 16 Linien reproduzieren das Elternmodell, die Quittung der Fragen und die Methodenwahl von PT11P 1901–1916. Die zweite Gruppe beginnt mit eigenen Basissamen 2201–2216. Die 32 Basisquittungen sind verschieden. Aufgabenstarts 2501–2516 und 2521–2536. Die neuen Netze beginnen jeweils mit frischen Gewichten. Die Herkunft beeinflusst die verfügbaren Teilwerte und die privaten älteren Köpfe. Die Gruppen teilen Lernverfahren, Aufgabenfamilien und Messmethode.

**Auswertungseinheit ist die Linie.** Ein vorab festgelegter Vorteil verlangt in jeder Gruppe einen positiven Saldo und mindestens neun von 16 Startsiegen. Gleiche Ergebnisse zählen als Unentschieden. Das ist eine praktische Prüfschwelle ohne Signifikanzanspruch. Alle Linien zählen, einschließlich ungünstiger früherer Methoden. [Herkunft und gewählte Ausdrücke](evidence/pt11/lineage11q.json).

Jeder der vier Läufe prüft vor und nach der Arbeit je Linie die gespeicherten Zustände und Wörter, 1.024 Entscheidungen des Weltbildkerns und 256 private ältere Aufgaben in zwei Abrufarten. Je Durchlauf blieben 32.768 Kernentscheidungen und 8.192 private Antworten je Abrufart gleich. Es sind dieselben Schutzproben in vier Läufen. Veränderungen an den trainierten Kopien werden gesondert ausgewiesen. Die Kontrolle bindet den lokalen Zustand an die im Repository hinterlegte Quittung. Sie prüft die hier behandelten Veränderungen und erhebt keinen Anspruch auf eine allgemeine Sicherheitsgarantie.

## 1 · Zunächst gleiche Widersprüche

In jedem von vier Blöcken erlebt jede Linie in zufälliger Reihenfolge vier Ursachen und eine stabile Kontrolle. Dieselbe Eingabe mit negativer Wirkung verfehlt nach bisheriger Rechnung das Ziel. Die erste Quelle meldet für alle vier Ursachen Erfolg. Im Kontrollfall meldet sie korrekt Misserfolg. In allen 640 Episoden sagt auch der tatsächlich geladene alte Ausdruck das Verfehlen des Ziels voraus. Hinter Erfolg können ein Lehrfehler, die Rückkehr der Zusatzwirkung Plus, eine Richtungsumkehr oder eine Spiegelung an einer Grenze stecken. Die Ursache bleibt dem Lernenden verborgen. Nur die Bewertung und der antwortende Lehrer kennen sie.

Jede Episode beginnt mit dem gleichen privaten Methodenbestand. Über Episoden hinweg lernt der Schätzer, welche Fragen etwas bringen. Für die Diagnose zählen der erste Beleg und alle bestätigten Antworten **dieser Episode**. Das Experiment gibt Episodengrenzen vor. Es prüft noch keinen eigenständigen Nachweis dieser Grenzen in einem unmarkierten Dauerstrom.

## 2 · Eigene Fragen und späterer Ertrag

[Fragenerzeugung](../src/vibeweights/curiosity11q.py) verändert bekannte Eingaben, kombiniert sie oder erzeugt neue. Die Auswahl schätzt per rekursiver linearer Regression über 37 Merkmale den späteren Gewinn. Eingaben, Interaktionen und gewichtete Uneinigkeit gehen ein. Die Anfangsschätzung gewichtet Uneinigkeit positiv. Nach jeder Einzelantwort misst der Versuchsleiter die Änderung der gemeinsamen Trefferquote auf 16 separaten Aufgaben derselben Episode. Erst nach allen drei Fragen wird der Schätzer aktualisiert. Die 64 Abschlussaufgaben je Episode bleiben davon getrennt.

Die Hauptwertung umfasst 512 Widersprüche mit 32.768 Prüfaufgaben. Die Kosten umfassen zusätzlich 128 stabile Episoden. Die letzte Spalte zählt die Startsiege der Nutzenschätzung gegen die jeweilige Zeile in der historischen und neuen Gruppe.

| Wahl | Gemeinsam richtig | Richtige Behandlungsfamilie / 512 | Antworten | Entwurfsversuche | Geprüfte Kandidaten | Startsiege |
|---|---:|---:|---:|---:|---:|---:|
| Geschätzter Nutzen eigener Fragen | 31.289 | 363 | 1.920 | 42.592 | 30.720 | – |
| Uneinigkeit eigener Vorschläge | 31.881 | 425 | 1.920 | 43.129 | 30.720 | 2 / 3 |
| Nutzenschätzung auf externen Angeboten | 31.165 | 345 | 1.920 | 41.016 | 30.720 | 7 / 10 |
| Zufall aus denselben externen Angeboten | 29.795 | 224 | 1.920 | 41.016 | 30.720 | 16 / 16 |
| Anfangsbeleg dreimal wiederholen | 29.868 | 256 | 1.920 | 0 | 1.920 | 16 / 16 |
| Zweite Quelle zuerst zum Beleg, dann zwei eigene Fragen | 31.416 | 420 | 1.920 | 28.752 | 21.120 | 5 / 4 |
| Keine Frage | 28.936 | 128 | 0 | 0 | 0 | 16 / 16 |

Bei der Nutzenwahl wurden für 640 Episoden zusätzlich insgesamt 10.240 Feedbackaufgaben bereitgestellt. Jede Aufgabe kann mehrfach zur Bewertung der Zwischenstände dienen. Die spätere Quellenprüfung benötigt 640 weitere Antworten je Variante. Der Verzicht spart sämtliche aktiven Fragen und nutzt keine Feedbackaufgaben für die Wahl.

Die Nutzenschätzung gewinnt gegen Zufall, Wiederholung und Verzicht, verfehlt das Kriterium gegen externe Auswahl, Uneinigkeit und direkte Rückfrage. Sie erwartet im Mittel 9,09 Prozentpunkte Gewinn pro Frage und erreicht 2,09. Bei 16 Entwürfen pro Wahl verfallen 28.800 geprüfte Angebote. Zusätzlich scheitern 11.872 Entwurfsversuche bei der Nutzenschätzung. 583.680 Einzelvorhersagen bezeichnen die kalkulierten Stimmen von 19 Alternativen über alle Kandidaten, einschließlich wiederverwendeter Werte. Lehrerantworten zählen separat. Der Feedbacksatz, eine spätere Prüfung des Erstbelegs und die Abschlussprüfung gehören zum Versuchsaufwand. Es gibt keine kostenlosen Zusatzantworten für die laufende Wahl.

## 3 · Welche Behandlung trägt?

Das [private Archiv](../src/vibeweights/diagnosis11q.py) enthält den bisherigen Ausdruck, das tatsächlich gespeicherte PT11P-Programm, Richtungsumkehr und 16 Kombinationen aus zwei Referenzfeldern, zwei Richtungen und vier Operationen. Die äußere Grammatik stellt Begrenzung und Spiegelung bereit. Der Versuch misst Auswahl und Zusammensetzung innerhalb dieses Angebots. Die Suche erfindet die Grundoperationen bislang nicht selbst. Eine Abweichung vom ersten Beleg kostet einen Punkt, eine von einer bestätigten Antwort drei. Eine bestätigte Wiederholung ersetzt den schwächeren Beleg. Derselbe bestätigte Sachverhalt zählt einmal. Kein Kandidat wird durch sein eigenes Votum bestätigt oder endgültig gelöscht. Bei Gleichstand entscheidet die Reihenfolge im Archiv.

| Ursache bei Nutzenwahl | Richtige Familie / 128 | Gemeinsame Treffer / 8.192 | Ohne zugehörige Option am selben Verlauf | Nach späterer Prüfung |
|---|---:|---:|---:|---:|
| Einzelner Lehrfehler | 49 | 7.650 | 7.378 | 8.182 |
| Plus kehrt zurück | 112 | 7.999 | 7.127 | 7.999 |
| Richtung wechselt | 113 | 8.014 | 7.378 | 8.014 |
| Spiegelung | 89 | 7.626 | 6.962 | 7.626 |
| Stabile Kontrolle | 128 | 8.180 | 7.511 | 8.180 |

Die Nutzenschätzung meldet unter stabilen Bedingungen keinen falschen Wechsel, bei einem einzelnen Lehrfehler jedoch 79 von 128. Vier echte Wechsel bleiben als lokale Erklärung stehen. Die direkte Prüfung zu Beginn reduziert die 79 Fehlalarme auf null. Die Bedeutung der Meldung ist auf die jeweilige Behandlung beschränkt. Ein passender Familienname garantiert keinen korrekten Ausdruck.

Nach vier dazwischenliegenden Episoden öffnet der Versuchsleiter die Belege der ersten 15 Episoden je Linie erneut. Die Wahl bleibt beim Laden gleich. Bei den darin enthaltenen 384 Widersprüchen verbessern spätere verlässliche Antworten zum Erstbeleg 23.494 auf 23.886 Treffer. Die letzten fünf Episoden werden separat am Ende nachgeprüft. Die nachträgliche Prüfung beeinflusst die primäre Wertung und weitere Fragen nicht. Pro Linie wird außerdem der Erstbeleg der sechsten Episode entzogen. Alle 45 folgenden Fragen, Antworten und die fortlaufenden Nutzenschätzungen werden neu erzeugt. Alle 32 korrigierten Geschichten stimmen mit einem von vorn neu aufgebauten Verlauf überein. Unveränderter Neustart und Widerruf sind getrennte Vergleiche.

**Verbindung mit den neuronalen Ständen.** Vor der Prüfung stehen vier gespeicherte Fassungen des internen Netzes zur Verfügung. Die Diagnose lädt Classic, Plus, Classic mit gedrehter Richtung oder für die neue Familie Bounce. Dieses vorgegebene Zuordnungsschema verschafft Zugang zu bereits unterrichteten Spezialisten. Es prüft den Nutzen der Einladung, keine selbst gelernte Zuordnung. Bei Nutzenwahl gelingen 29.724 gemeinsame Treffer, mit festem Classic 28.421 und mit dem zuletzt gelernten Cap 28.150. Die Wahl nach Uneinigkeit erreicht 30.137 auf dem neuronalen Weg. Das Archiv allein bleibt in beiden Fällen besser. [Versuch](../scripts/trial_inquiry11q.py) · [Alle Ergebnisse und Entzüge](evidence/pt11/inquiry11q.json).

## 4 · Neuronales Lernen und Übertragung

Die [Aufgaben](../scripts/tasks11q.py) haben sieben Angaben. Quelle und Schwelle entscheiden über die Ausführung. Classic addiert die vorzeichenbehaftete Schrittweite zum alten Wert. Plus addiert zusätzlich Quelle minus Schwelle. Bounce spiegelt einen zu kleinen neuen Wert an der Grenze. Cap begrenzt den neuen Wert nach oben. Das Ziel entscheidet über Erfolg. Bei inaktiver Bedingung bleibt der Wert erhalten. Lernziel sind Erfolg und Ausführung gemeinsam. Dieselbe Eingabe aus PT11P kann je nach zusätzlicher Grenze verschiedene Urteile erfordern. Der Versuch enthält je einen expliziten Zeugen für Bounce und Cap.

Der reguläre Zahlenbereich reicht von 3 bis 25, der ferne von 32 bis 54. Die Schrittweite bleibt 1 bis 8. Eine von Welt und Vorzeichen unabhängige Zuordnung trennt Unterricht, kleines Feedback, Nahprüfung und Vorzeichenpaare. Jedes reguläre Panel ist über die vier Kombinationen der beiden Zielbits ausgeglichen. In beiden kontrollierten deutschen Satzformen wurden zusammen 65.536 Rückübersetzungen geprüft und ebenso viele unbekannte Verben zurückgewiesen. Die Eingabe ins Netz sind ausgelesene Zahlen und Vorzeichen. Freie Sprache und eigenständiges Erlernen der Satzform sind damit offen.

### Was passiert mit den bisherigen Köpfen?

Die [private Fortsetzung](../scripts/heads11q.py) lernt genau einmal an 768 Fällen je Phase. Die vorhandenen Eingaben, Rückmeldungen des jeweils anderen Kopfes und die Projektion bleiben verwendbar. Die Grenze kommt als zusätzlicher Rohwert hinzu. Der symbolische Methodenbestand wird dabei nicht weitertrainiert. In jeder Phase ändern sich bei jedem Kopf mindestens 1.761 vorhandene Gewichte einschließlich Bias. Insgesamt wachsen 6.044 Einheiten hinzu.

| Neue Aufgaben je Phase / 8.192 | Vorher | Nachher |
|---|---:|---:|
| Classic | 4.340 | 2.822 |
| Plus | 2.768 | 2.239 |
| Bounce | 2.209 | 2.321 |
| Cap | 2.335 | 3.241 |

Auf den älteren privaten Aufgaben sinkt der rein neuronale Abruf der Kopien von 2.817 auf 2.685. Hinter dem Saldo stehen 1.372 Verluste und 1.240 Gewinne. Kombinierter Abruf fällt von 2.558 auf 2.534. Wachstum und Gewichtsänderungen allein gewährleisten keinen Erhalt. Dieser Einzelpass und die folgenden Netze unterscheiden sich in Architektur, Vorgeschichte und Übungsumfang. Ein unmittelbarer Leistungsvergleich wäre irreführend. [Einzeldaten](evidence/pt11/heads11q.json).

### Was lernt ein neu begonnenes Netz?

Das [Versuchsnetz](../src/vibeweights/neural11q.py) hat neun Eingänge, zwei verborgene tanh-Schichten mit je 32 Einheiten, zwei Zwischenwertausgänge und zwei binäre Urteile. Zur direkten Verbindung von der zweiten Schicht zu den Urteilen kommt ein über zwei lernbare Faktoren gewichteter Weg über die Zwischenwerte. Die Verlustfunktion kombiniert mittlere binäre Kreuzentropie mit gegebenenfalls 0,3 mal dem mittleren quadratischen Hilfsfehler. Adam mit Lernrate 0,006, zwölf Durchgänge zu 24 Schritten je Phase, 32 Fälle je Schritt. Pro Variante 1.152 Schritte vor der Rückkehrprobe. Alle Varianten eines Starts beginnen mit denselben Gewichten und derselben Reihenfolge der aktuellen Beispiele. Die Wiederholungsvariante ersetzt ab der zweiten Phase acht der 32 Plätze durch frühere Beispiele.

Die zwei Hilfsgrößen sind die Operanden der gewählten früheren PT11P-Wirkung, jeweils geteilt durch 16. In 25 Linien sind das Differenz und vorzeichenbehaftete Schrittweite. Sieben arbeiten mit abweichenden Ausdrücken. Der externe Weg erhält die Werte auch zur Prüfung. Der interne Weg bekommt sie ausschließlich als zusätzliches Lernziel. Die Kontrollvariante vertauscht diese Ziele innerhalb der Phase. Die Zentrierung zieht von den fünf Positionswerten ihren fallweisen Mittelwert ab. Die beiden freien Kanäle bleiben außer bei externer Hilfe null.

Hauptwertung über Plus, Bounce und Cap unmittelbar nach dem jeweiligen Unterricht. Je 24.576 Nah- und Fernfälle, je 6.144 aktive Vorzeichenpaare mit wechselndem oder stabilem Endurteil. Ein Paar zählt nur bei vier richtigen Bits. Kleinere Brier-Werte bedeuten geringeren mittleren quadratischen Wahrscheinlichkeitsfehler über beide Ausgänge auf Nahfällen.

| Variante | Nah | Fern | Wechselpaare | Stabile Paare | Brier |
|---|---:|---:|---:|---:|---:|
| Rohwerte | 23.142 | 20.477 | 4.357 | 5.596 | 0,02143 |
| Externe Teilwerte | 23.355 | 20.956 | 4.639 | 5.674 | 0,01842 |
| Interne Hilfsziele | 23.123 | 20.561 | 4.262 | 5.571 | 0,02165 |
| Vertauschte Hilfsziele | 23.146 | 20.643 | 4.204 | 5.594 | 0,02157 |
| Zentriert mit Hilfszielen | 23.233 | 23.326 | 4.372 | 5.607 | 0,02001 |
| Wiederholung mit Hilfszielen | 22.838 | 20.412 | 4.044 | 5.019 | 0,02614 |

Externe Werte gewinnen gegen Rohwerte um 105 und 108 Treffer bei je 13 Startsiegen. Interne Hilfsziele verlieren 17 und 2 Treffer gegen Rohwerte sowie 35 in der ersten Gruppe gegen vertauschte Ziele. In der zweiten gewinnen sie 12 gegen vertauschte Ziele. Kein interner Vorteil nach der vorab gesetzten Schwelle. Besonders bei aktiven Vorzeichenwechseln ist Vorsicht geboten. Nur sechs von 32 Linien lösen mit internem Hilfsziel mehr Wechselpaare als mit Rohwerten. Bei externen Teilwerten sind es 27 von 32. Das ist eine ergänzende Auswertung. Zentrierung mit Hilfszielen gewinnt gegen unzentrierte Hilfsziele 53 und 57 Nahfälle bei neun und zwölf Startsiegen.

### Was verraten die Schichten?

- Sämtliche Parameter eines kleinen Testnetzes werden mit zentralen numerischen Differenzen gegen die analytischen Gradienten geprüft, mit und ohne Zusatzverlust. Im internen Netz beträgt der mittlere Abstand der beiden Gewichtsmatrizen vom Start nach Cap 4,75 und 10,58 in Frobeniusnorm.
- Lineare Ausleser mit quadratischer Regularisierung werden auf den Trainingsaktivierungen angepasst und ausschließlich zur Messung eingesetzt. Der mittlere Fehler beim Lesen der beiden Teilwerte auf Nahfällen sinkt von 0,01490 und 0,04180 im Rohnetz auf 0,00966 und 0,01019 im internen Netz. Vertauschte Ziele ergeben 0,01388 und 0,03734. Der eigene Hilfsausgang erreicht mit korrektem Zusatzverlust 0,01707 gegenüber 0,27635 bei vertauschten Zielen.
- Ausschalten des internen Zusatzwegs ändert bei 403 Aufgaben mindestens ein Bit und senkt die gemeinsamen Treffer von 23.123 auf 23.039. Die direkte Verbindung bleibt bestehen. Das zeigt eine begrenzte Abhängigkeit von diesem Weg. Welcher semantische Inhalt dafür notwendig ist, bleibt offen.
- Entzug beider externer Eingaben senkt 23.355 auf 21.600. Wiedereinschalten reproduziert die ursprünglichen Wahrscheinlichkeiten exakt. Die externe Hilfe ist nützlich, ihr Wegfall kostet mehr als der ursprüngliche Gewinn. In allen Varianten ohne externen Eingang bewirkt der Entzug keinerlei Änderung.

### Erhalt und Widerruf

Im internen Netz verändert sich die Classic-Leistung auf denselben 8.192 Aufgaben von 7.595 über 7.153 und 6.929 auf 7.334. Ein zusätzlicher Schritt mit 32 Classic-Aufgaben bringt sie auf 7.348. Mit Wiederholung sind es nach Cap 7.520 und nach dem Zusatzschritt 7.528. Dem besseren Erhalt um 186 stehen 285 weniger Treffer in der Hauptwertung gegenüber.

Vor Cap werden Gewichte, Adam-Momente und Schrittzahl an die bisherige Geschichte gebunden. Fortsetzung aus diesem Stand erzeugt in 32 von 32 Linien denselben Endzustand wie durchgehendes Training. Nach Entzug des ersten Cap-Belegs fehlen alle zwölf Präsentationen. Neuverarbeitung ab dem letzten unbelasteten Stand stimmt einschließlich Optimierer exakt mit vollständigem Neuunterricht ohne diesen Beleg überein und unterscheidet sich vom Original. Das prüft einen gezielten Widerruf auf dem internen Weg. [Versuch](../scripts/trial_neural11q.py) · [Messwerte aller Lernphasen](evidence/pt11/neural11q.json).

## 5 · Frische Gegenprüfung der Zahlenverschiebung

Der [Zusatzplan](PT11Q_TRANSLATION.md) entstand nach dem Hauptbefund und vor dem [Zusatzlauf](../scripts/trial_translation11q.py). Neue Trainings- und Prüfziehungen bei denselben 32 Linien. Der nachträgliche Vergleich je Linie und Welt findet zwischen Haupt- und Zusatzlauf einen identischen Trainingsfall und zwei identische Nahprüffälle. Kein Trainingsfall überschneidet sich mit der Nahprüfung. Die Ziehungen sind damit keine vollständig neuen Aufgabenbestände. Jede Nahaufgabe wird zusätzlich um 29 in allen fünf Positionsfeldern verschoben. Das richtige Urteil muss gleich bleiben. Die Gegenprobe verschiebt nur die Grenze um acht. In 1.665 von 16.384 Bounce- und Cap-Fällen muss sich dadurch das Endurteil ändern.

| Darstellung | Beide Aufgaben richtig / 24.576 | Widersprüche | Echte Grenzwechsel gelöst / 1.665 | Stabile Grenzpaare / 14.719 |
|---|---:|---:|---:|---:|
| Rohwerte | 19.985 | 3.826 | 1.094 | 13.620 |
| Interne Hilfsziele | 20.336 | 3.438 | 1.030 | 13.653 |
| Nur Zentrierung | 23.310 | 0 | 1.113 | 13.742 |
| Zentrierung und Hilfsziele | 23.265 | 0 | 1.065 | 13.732 |

Die Zentrierung gewinnt mit und ohne Hilfsziel in jeder Linie. Das zusätzliche Hilfsziel gewinnt bei Zentrierung nur in acht und zwei Linien. Gleiche Ausgaben auf verschobenen Aufgaben folgen aus der vorgegebenen Darstellung. Ein konsistentes Urteil kann zweimal falsch sein. Die 552 verfehlten echten Grenzwechsel bei alleiniger Zentrierung zeigen verbleibende Schwächen. [Messwerte](evidence/pt11/translation11q.json).

## Reproduktion und Ressourcen

Python 3.12.16 unter Linux x86-64, NumPy 2.3.5. Lokal sechs parallele Prozesse. Die vier Läufe einschließlich Laden und Schutzkontrollen dauerten 48,60 s für die bisherigen Köpfe, 17,39 s für die neuen Netze, 10,81 s für die Verschiebung und 9,46 s für die Fragen. Der gesonderte Aufbau der Eltern ist darin nicht enthalten. Höchster gemeldeter Spitzenwert eines einzelnen Arbeitsprozesses 37.328 KiB. Über alle Linien summiert dauerten die Fragerunden mit Nutzenschätzung 1,92 s, bei Uneinigkeit 1,70 s und auf externen Angeboten 1,87 s. Das sind lokale Messungen mit gemeinsamem Rechner, keine Prognose für das Windows-Gerät mit Strix Halo. [Zeitdaten](evidence/pt11/timing11q.json) · [GitHub-Prüfung](../.github/workflows/pt11q.yml).

```bash
python -m pip install numpy==2.3.5
export PYTHONPATH=src PYTHONUTF8=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
python -m unittest discover -s tests -p 'test_*11*.py'
out=$(mktemp -d)
python scripts/lineage11q.py "$out/parents" --workers 2 > "$out/lineage.json"
cmp "$out/lineage.json" docs/evidence/pt11/lineage11q.json
for trial in heads neural translation inquiry
do
  python "scripts/trial_${trial}11q.py" "$out/parents" --workers 2 > "$out/$trial.json"
done
python tests/audit11q.py "$out"
```

Der [Abgleich](../tests/audit11q.py) verlangt exakte Zählwerte und Quittungen sowie höchstens 0,00001 absolute Abweichung bei Fließkommazahlen zwischen Rechnern. Neustart und Neuunterricht müssen auf demselben Rechner exakt übereinstimmen. Rechenzeiten sind von der Gleichheitsprüfung ausgenommen.

**Entscheidung für PT11R.** Vergleichbare Situationen auch ohne vorgegebene Zentrierung erkennen lernen, zugleich echte Änderungen unterscheiden. Quellenprüfung, Lernerhalt und die Verbindung zu früheren Fähigkeiten müssen mitwachsen. Der Ausgang der Experimente legt weder eine dauerhafte Architektur noch eine feste Auswahl von Methoden fest.
