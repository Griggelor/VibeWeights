# PT12N11–N18 · Was kann ein schwächerer Wirt noch beibringen?

2. Januar 2027 · [Ausgangsstand N10](https://github.com/Griggelor/VibeWeights/commit/759de24ad0b25c5bca9f3befa4299fe6e6429a8b) · [Plan vor der Aufnahme](PT12N11_PLAN.md) · [Methode](evidence/pt12/explore/METHOD.md) · [Folgefragen](evidence/pt12/explore/NEXT.md) · [Code und Messdaten](evidence/pt12/explore/)

**Entscheidung.** Beim Wechsel zählt der zusätzliche Ertrag pro Fähigkeit. Ein pauschaler Ausschluss eines schwächeren Wirts hätte hier nützliche Lektionen verworfen. Umgekehrt lohnt es sich bislang kaum, alle Wirte nacheinander zu befragen. Die einfache Budgetreserve erreicht im Viererexperiment so viele neue Fähigkeiten wie Gemma allein. Bei knappen Mitteln müssen wir insbesondere die Kosten unabhängiger Rückmeldungen berücksichtigen.

Der Schüler lernt kleine ausführbare Funktionen aus fehlerhaften Ausgaben. Er passt ganzzahlige Gewichte an und wählt Wortoperationen und Verzweigungen. Das ist eine begrenzte Form der Regelinduktion. Weder innere Aktivierungen noch neuronale Gewichte der Wirte fließen hier ein. Keine autonome Erfindung der Operationsfamilie, kein Beleg für allgemeine Denkfähigkeit oder einen Prozentsatz übertragener LLM-Fähigkeiten. Weltbildkern, aktive Population und Cale bleiben unberührt.

## N11 und N12 · Was wurde gelernt?

[Vier CPU-Aufnahmen](https://github.com/Griggelor/VibeWeights/actions/runs/53281054707) mit je 168 neuen Anfragen. Qwen3-0.6B, Phi-1.5, Granite-4.0-350M und Gemma-4-E2B-it Q4_0. Rohprompt auf Englisch mit zwei Demonstrationen. Ausgewertet wurde das erste passende Antwortfeld am Anfang der Ausgabe. Modellrevision, Gewichtsprüfsumme und Laufzeitumgebung stehen in den vier JSON-Dateien. Die Wiedergabe prüft die Aufnahme gegen Manifest, Promptfolge und frühere Revisionen. Die Reihenfolge der Rückfragen wird auf diesen Aufnahmen simuliert. Die vier Modelle liefen für die Aufnahme, beim späteren Lernen und Abfragen waren sie abgekoppelt.

14 von außen gruppierte Vorgänge mit je zwölf Eingabepaaren. Der Lernende sieht Zahlen- oder Wortpaare und Antworten. Die Aufgabennummern, Anweisungen und Musterlösungen bleiben beim Versuchsaufbau. Der Schüler beginnt mit Addition, Multiplikation und beiden Verkettungsrichtungen. Er sucht bis zu zwei gewichtete Terme aus 1, a, b, a², ab, b² oder eine von 812 Wortoperationen. N12 ergänzt von uns vorgegebene Auswahloperationen nach Wert, Länge und alphabetischer Ordnung. Ein vorläufiger Kopf benötigt mindestens zwei passende Beobachtungen. Vor der Übernahme werden zwei neue Vorhersagen festgeschrieben, separat geprüft und beide müssen stimmen. Die Rückmeldung enthält nur Ja oder Nein. Fehlendes Urteil verhindert die Übernahme.

112 Startantworten entsprechen 196 angenommenen Kosteneinheiten. Höchstens 96 weitere Einheiten für selbst gewählte Anfragen bei Preisen 1, 3, 1, 2 in obiger Reihenfolge und höchstens 32 binäre Urteile. Die Preise sind Modellannahmen. Die getrennte Aufnahme aller 672 Antworten kostete real mehr als ein einzelner Durchlauf. Je Vorgang folgen 36 andere Testpaare, darunter bei Zahlen 18 mit mindestens einem mehrstelligen Argument. Zur Auswahl des Kopfes erhält der Schüler in der Hauptmessung zwei zusätzliche korrekte Kontextbeispiele. Er darf damit keinen neuen Kopf fitten. Der Ausführungsprozess erhält nur Modelle und Argumente. Eine Aufgabe zählt erst bei 36 richtigen Ausgaben.

| Versuch | Neue von 10 | Richtige von 504 | Offen |
|---|---:|---:|---:|
| Vier vorhandene Köpfe | 0 | 144 | 360 |
| Nur Anfangspaare | 1 | 180 | 324 |
| Feste Folge weiterer Beispiele | 3 | 252 | 252 |
| N11 ohne Vergleichsoperationen | 3 | 252 | 252 |
| N12 mit Vergleichsoperationen | 5 | 324 | 180 |
| N13 mit Reserve und Priorisierung | 5 | 324 | 180 |
| N13 mit Reserve in Angebotsfolge | 6 | 360 | 144 |
| Gemma allein im N12-Protokoll | 6 | 360 | 144 |
| Direkte lokale Ableitung aus den sauberen Kontextbeispielen | 10 | 504 | 0 |

Keine Fehlantworten in diesen Zeilen. Alle vier Ausgangsfähigkeiten blieben direkt nutzbar. **Die stärkste Kontrolle löst die gesamte Aufgabe aus den Kontextbeispielen.** Für Anwendungen mit solchen Beispielen ist ihr direkter Einsatz die vorrangige Vergleichsbasis. Auch der fehlerfreie Lehrer liefert alle zehn Ergänzungen. Ein einfacher lokaler Erstversuch mit 28 binären Urteilen ohne Beispiele gewann keine. Verschobene Antworten oder fehlende Bestätigung ergaben ebenfalls null, Umkehren des ersten Urteils jedes dritten Vorschlags zwei. Bei 24 Zufallsfolgen entstanden zwei bis vier neue Verfahren. Unter den 24 Wirtsreihenfolgen entstanden zwei bis sieben. Das sind wiederverwendete Beobachtungen. Keine statistisch unabhängigen Replikationen.

## N13 · Reserve und Quellenentzug

N12 lernte in der vorgesehenen Reihenfolge nur von Qwen. Vor dem letzten Wirt waren alle Urteile verbraucht. Im Einzelversuch lieferten Qwen, Phi, Granite und Gemma fünf, zwei, zwei und sechs neue Verfahren. Gemma allein verbrauchte 48 zusätzliche Kosteneinheiten und 18 Urteile bei weniger Startbeobachtungen.

N13 gibt je Stufe weitere 24 Einheiten und acht Urteile frei. Restbudget bleibt erhalten. Priorisierung nach Unterstützung, Mehrdeutigkeit und früheren Ablehnungen brachte über die 24 Reihenfolgen 16-mal fünf und achtmal sechs Ergänzungen. Beim direkten Entzug aus der priorisierten Hauptfolge gingen für Qwen, Phi, Granite und Gemma jeweils zwei, eine, null und zwei Ergänzungen verloren. Bei komplettem Neuaufbau ohne denselben Wirt blieben fünf, sechs, sechs und drei. Neuaufbau verschiebt Budget, Reihenfolge und Kontrollen. Er beantwortet eine andere Frage als das Entfernen einzelner Köpfe.

Die einfachere Reserve in Angebotsfolge erreichte sechs Ergänzungen mit 180 tatsächlich genutzten Antworten. Qwen lieferte Stundenumrechnung, Kartenpreis und Maximum, Granite die Initialen und Gemma Wortumkehr und Auswahl des längeren Wortes. Phi trug in dieser Variante keine neue Regel bei. Gemma allein gewann stattdessen den Rechteckumfang anstelle des Kartenpreises. Für das Labor N15 verwenden wir nach Sichtung diesen einfachen Vergleich. Die Datei reserve_student.json enthält dagegen die priorisierte Variante. Die beiden Ergebnisse sind getrennt nachbaubar. Mit den ersten echten Gemma-Antworten als Kontext erreichte die priorisierte Variante nur 288 von 504 statt 324 richtigen Ausgaben.

## N14 und N15 · Abruf und Rückfrage

Für den Sprachzugang wurden den vorhandenen Köpfen nachträglich die Instruktion und in einer Variante zwei zusätzliche Beschreibungen zugeordnet. Ein Vergleich von Wörtern und Zeichenfolgen mit Ablehnung bei geringer Trennschärfe erkannte beim N15-Schüler nur acht von 28 neuen englischen Aufträgen vollständig. Vier Fehlzuordnungen und 16 Enthaltungen. Von den acht Umschreibungen der Altaufgaben gelang keine vollständig. 288 richtige, 144 falsche und 576 offene Einzelantworten hängen jeweils gruppenweise von derselben Entscheidung ab. Ohne diese Vorsicht gelangen zehn Aufträge, aber 576 Einzelantworten waren falsch.

Eine selbst gewählte Rückfrage mit vollständiger korrekter Antwort fand alle zehn vorhandenen Verfahren. Fünf der sechs festen Beispielpositionen erreichten dasselbe. Eine bloße Ja/Nein-Bestätigung des sprachlichen Erstvorschlags löste drei von 14. Bei der zweiten Formulierung sank die Zahl korrekt erkannter Aufgaben nach Einprägen bestätigter erster Formulierungen von fünf auf zwei. Daher bieten die Pakete Nummern und Beispielsuche an. Die experimentelle englische Auswahl bleibt im Laborcode.

## N16 und N17 · Was bringt derselbe Unterricht einem fortgeschrittenen Schüler?

Explorative Anschlussprüfung mit anderem Budget. Alle zwölf geordneten Wirtswechsel und beide Zuordnungen der disjunkten Sechserhälften. Ein Vergleichsschüler mit vier Ausgangsköpfen erhält genau die zweite Hälfte. Je Kontakt maximal sechs Antworten und zwei Urteile je Vorgang. Richtige Wirtsfelder über alle 168 Anfragen waren 114 bei Gemma, 76 bei Qwen, 72 bei Granite und 65 bei Phi. Diese Zahlen beschreiben den Ausschnitt und das Ausgabeformat.

Bei unveränderter Suche ergaben die 24 zweiten Kontakte zusammen 28 zusätzliche vollständig beherrschte Verfahren. Der fortgeschrittene Schüler rief 1.455 statt 1.500 Antworten ab. 211 Rückfragen entfielen auf bereits beherrschte Aufgaben. Ein vorzeitiges Ende bei eindeutiger Mehrheit für einen vorhandenen Kopf sparte 26 Antworten, erklärte jedoch sechsmal eine unbekannte Aufgabe irrtümlich für bekannt. Maximal zwei zusätzliche Rückfragen erreichten bei 1.111 Antworten ebenfalls 28 Zuwächse, verloren aber fünf ansonsten mögliche Erwerbungen und gewannen andere. Drei zusätzliche Rückfragen lieferten 27. Die Summe allein verbirgt solche Verschiebungen.

## N18 · Eine zweite Erklärung nach einem Fehlschlag

Im ersten Gemma → Qwen-Versuch traf Qwen beim Kartenpreis nur zwei von sechs Antworten. 15 Hypothesen passten gleich oft, die Einfachheitsreihenfolge bevorzugte 3a + 2b. In der vertauschten Hälfte traf Qwen ebenfalls zweimal. Unter 26 Kandidaten gewann erst die Konstante 33, die der Prüfer verwarf. Die richtige Formel stand an zweiter Stelle. Der nächste Versuch nutzt dieselben Beobachtungen und zwei neue, getrennte Kontrollfälle. Pro zweitem Kontakt bleibt die Obergrenze von 28 Urteilen erhalten. In diesem Versuch werden die verfügbaren Urteile häufiger ausgeschöpft.

| Wahl nach einem abgelehnten Vorschlag | Zuwächse über 24 Wechsel | Genutzte Urteile der zweiten Kontakte |
|---|---:|---:|
| Kein Zweitversuch | 28 | 328 |
| Zufällige Alternative, acht Startwerte | 28–32 | 576 |
| Wiederkehrende Kandidaten aus früheren Ablehnungen bevorzugen | 38 | 576 |
| Nächstplatzierte zulässige Alternative | 40 | 576 |
| Dieselbe Alternative mit zwei anderen Kontrollfällen | 40 | 576 |

Die zweite Prüfung mit anderen Fällen ergab dieselben Einzelentscheidungen. Die zwölf zusätzlichen Übernahmen der einfachen Rangfolge waren auf allen 36 zurückgehaltenen Paaren ihrer Aufgabe korrekt. Die Zahl 40 zählt dieselbe Regel bei unterschiedlichen Schülern mehrfach. Alle Varianten verwenden dieselben 1.455 Antworten des zweiten Kontakts. Die zusätzlichen unabhängigen Urteile sind der wesentliche Mehraufwand. Die Verbesserung ist bei identischem Abrufbudget und gegenüber den zufälligen Alternativen im vorliegenden Datensatz sichtbar. Der Vergleich mit Verzicht hat unterschiedliche tatsächliche Prüfkosten. Keine allgemeine Überlegenheit über andere Unterrichtsverfahren.

**Ausgewählter Demonstrator.** Gemma in der ersten Hälfte ergänzte sechs Verfahren. Qwen ergänzte Kartenpreis, Personen pro Gruppe und Quadrat plus zweites Argument. Zusammen mit den vier Anfangsköpfen ergeben sich 13 von 14 Verfahren oder 468 von 504 richtigen Ausgaben bei sauberem Kontext. In der anderen Hälfte brachte Qwen nur den Kartenpreis hinzu. Dieser nachträglich ausgewählte Stand ist weder ein Durchschnitt noch ein direkter Ersatz des Vierervergleichs. Die letzte Wortregel kann ein Mensch anschließend lehren. Die Laborfunktion zum eigenen Unterricht prüft einen Kandidaten pro Lektion. Zweitversuche, automatische Wirtsauswahl und Prüfcode sind nicht Teil des Offline-Schülers.

## Qualität, Nachbau und Grenzen

Die unabhängige Gegenprüfung fand drei Fehler. Dieselben Argumente als Liste und Tupel konnten die Verschiedenheitsprüfung umgehen. Ein widersprüchlicher offener Lernschritt konnte trotz neu berechneter Prüfsumme geladen werden. Leere Ausgaben konnten als Übereinstimmung zählen. Gegenbeispiele und Korrekturen sind in den Tests des Lernkerns gesichert. Prüfsummen allein garantieren keine vertrauenswürdige Quelle.

- [Regression](https://github.com/Griggelor/VibeWeights/actions/runs/53281552994) mit 3.375 bestandenen Tests am neuen Lernkern. [PT12L/M](https://github.com/Griggelor/VibeWeights/actions/runs/53281552979) und [PT12N bis N10](https://github.com/Griggelor/VibeWeights/actions/runs/53281552996) ebenfalls grün. Spätere Änderungen beschränken sich auf Versuchsaufbau, CI und Dokumentation.
- Lokal 39 Tests einschließlich 13 bisheriger Tests sowie vollständige Wiedergabe. [Linux- und Windows-Prüfung](https://github.com/Griggelor/VibeWeights/actions/runs/53282838285) mit 26 neuen Tests, Studien, Neuaufbau, entpacktem CLI und Wiederanlauf. Die Tests starten Python direkt. Kein manueller Doppelklick auf Start.cmd und keine Messung auf Strix Halo.
- N15 prüft 360 Direktabfragen und eine zusätzliche Zahlenregel. N18 prüft je Kopf 36 Hauptfälle und 25 zusätzliche Randfälle einschließlich Null, Gleichstand und langer Eingaben. Das sind 793 Abfragen, nach ergänzendem menschlichem Unterricht 854. Beide Pakete testen Ablehnung und Neustart. Die vorgegebene Kontrollfolge für die vierzehnte Regel ist ein Funktionstest.

Python 3.12 im Repository, für die Wiedergabe dieser Runde genügt die Standardbibliothek. Die Matrix steht in [.github/workflows/pt12-explore.yml](../.github/workflows/pt12-explore.yml). Aus dem Projektstamm unter Bash ausführen.

```bash
set -e
export PYTHONPATH=.:src:tests
python -B -W error -m unittest test_explore12 test_splice12
for name in test_judge test_protocol study reserve language clarify switches retry package package18
do
    python -B -W error "docs/evidence/pt12/explore/$name.py"
done
```

[Anleitung N18](evidence/pt12/explore/Anleitung18.txt) und [Vergleich N15](evidence/pt12/explore/Anleitung.txt). SHA-256 der eingebetteten ZIP-Dateien, nicht der äußeren GitHub-Artefakte.

- VibeWeights-PT12N18.zip · `807979ed118ba4c193e83661fe717ab9f652e0910523cf56802e09f5d5b2ff37`
- VibeWeights-PT12N15.zip · `8c72589ec2b9c850a5c213bf5b98faa4fed8a0c7a197799a98b6acef030fc4b3`

## Nächster Versuch N19

Bisher legt die Umgebung zusammengehörige Beobachtungen und zwei Eingabeformate fest. Die Ausführung der gelernten Funktion gelingt deutlich besser als die Entscheidung, welche Funktion gemeint ist. Neue, vorher versiegelte Aufgaben in gemischten Strömen prüfen. Den Schüler bei Unsicherheit zwischen zwei Erklärungen selbst ein unterscheidendes Gegenbeispiel formulieren lassen. Unzuverlässige und späte Urteile, lokale Ableitung, feste Zweitversuche und Einzelwirte unter gleicher tatsächlicher Informationsmenge vergleichen. Festhalten, welche alten Aufgaben danach frei abrufbar bleiben. Erst danach weitere Quellen in großem Umfang anbinden.
