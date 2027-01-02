# PT12N64 · Welche Art des Träumens hilft beim Lernen?

2. Januar 2027 · Ausgang [PT12N63](https://github.com/Griggelor/VibeWeights/commit/61309400ee9376d9cc0730aa92ba819fb6d7b32d) · [Plan vor der Hauptprüfung](PT12N64_PLAN.md) · [Offline-Labor](evidence/pt12/sleep/Anleitung.txt)

**Entscheidung.** Der Symbiont kann in einem privaten Lernversuch selbst Verfahren zum Träumen erzeugen, erproben, verwerfen und weiterentwickeln. In einem zweiten Modus tut er dies ganz ohne neue Antworten. Der Nutzen auf neuen Aufgaben bleibt klein und wechselhaft. Die bisherige lokale Fragenwahl bleibt Standard. Weder der geschützte Weltbildkern noch Cale oder die aktive Population wurden geändert.

## Was tatsächlich ausgeführt wird

| Ziel | Neuer Pfad | Beobachtbare Grenze |
|---|---|---|
| Autonome Ruhephase | Die 16. bezahlte Antwort in [Lesson](../src/vibeweights/dream_cycle.py) startet die Suche ohne weiteren Prüferaufruf. Ähnliche Erinnerungen werden häufiger berücksichtigt, Zufall lässt weitere Quellen zu. | Auslösung und Arbeitsbudget sind vorgegeben. Kein ständig laufender Hintergrunddienst. |
| Verbindungen zwischen Themen | Frühere N62-Obstköpfe und abgeschlossene private Konzepte liefern Eingaben für neue Programme. Die Suche kann Koordinaten umordnen und zwei Vorhersagen kombinieren. | Die gemeinsame Darstellung mit sechs binären Eingängen ist vorgegeben. Der Schüler sieht keine Aufgabentexte. |
| Eigene Hypothesen | [Zwölf Operationen](../src/vibeweights/dream_ops.py) erzeugen unter anderem Zählregeln, Schwellen, Verzweigungen und Kombinationen. Die Reihenfolge und Länge der Programme entwickeln sich. | Die Maschine erfindet Folgen vorhandener Operationen. Die Sprache der Operationen und das Bewertungskriterium stammen von uns. |
| Selbstwiderlegung | [Suche](../src/vibeweights/dream_search.py) legt den Favoriten fest, fragt gezielt bei Widerspruch und prüft zusätzlich vier zufällig reservierte Fälle. | Gemeinsame Fehler können unentdeckt bleiben. Kein erdachtes Urteil wird als Beobachtung gespeichert. |
| Konsolidierung | Identische Vorhersagen werden für die Abstimmung zusammengelegt. [Abgekoppelte Inferenz](../src/vibeweights/dream_read.py) verwendet eine einzige 64-Bit-Vorhersagetabelle pro Konzept. | Die Tabelle enthält auch unbestätigte Vorhersagen. Nur sechs Eingänge. Keine allgemeine Gewichtsassimilation oder neuronale Verdichtung nachgewiesen. |
| Revidierbares Weltbild | World integriert ein privates Konzept je Sitzung, verwendet es für spätere Aufgaben und speichert Herkunft, Methode und Antwortverlauf rekonstruierbar. Eine Korrektur nimmt auch abhängige Entscheidungen zurück. | Die Rücknahme umfasst vorsichtshalber den ganzen zeitlichen Rest. Anschließend gilt die lokale Auswertung der damaligen echten Antworten. Der gemeinsame Kern bleibt schreibgeschützt. |
| Selbstentwicklung | Online-Vererbung in A, [sechs Generationen ohne neue Daten](../src/vibeweights/dream_offline.py) in B, [Austausch nach Beitrag zur Gruppe](../src/vibeweights/dream_team.py) in C. | Die Abstammung ändert sich nachweislich mit der Rückmeldung. Die automatische Freigabe auf historischen Aufgaben erkennt den Nutzen auf neuen Aufgaben bisher unzuverlässig. |

Das Wort „Traum“ bezeichnet hier Such- und Lernarbeit auf Grundlage vorliegender Erfahrungen. Insbesondere mutiert der Schüler keine Python-Dateien. Seine veränderlichen Programme sind Daten, die allein die vorgesehenen Operationen ausführen können. Ausgetauscht werden Vorhersagen und Suchmethoden. Die früheren PT11-Versuche bleiben separat.

## Messaufbau

[108 Aufgaben](evidence/pt12/sleep/worlds64.py) in vier Gruppen mit 24 Entwicklungsaufgaben, 24 Aufgaben in A, [24 weiteren in B](evidence/pt12/sleep/transfer64.py) und [36 in C](evidence/pt12/sleep/challenge64.py). Die Aufgaben haben unterschiedliche Signaturen unter Umbenennung oder Inversion der Eingangsachsen und Umkehrung des Ausgangs. Drei unabhängige Referenztests überprüfen zusammen alle 6.912 Zuordnungen. Die Beispiele stammen aus verschiedenen regelbasierten Themen, darunter Abstimmungen, Dienstpläne und Lieferungen. Eine künstliche Aufgabe ist kein Nachweis freien Sprachverständnisses.

Jede Regel hat 32 verfügbare und 32 zurückgehaltene Fälle. Die Schlussauswertung erhält nur die prognostizierten Masken, startet Python isoliert ohne Lernmodule und liefert die Vorhersagen an den externen Prüfer zurück. Für A, B und C gelten jeweils drei Startwerte 6401, 6402 und 6403. Es sind Wiederholungen derselben Aufgaben. Die drei Serien sind unterschiedlich schwer und dürfen nicht direkt gegeneinander gewertet werden. Keine Übertragung von Schlussurteilen in die Methodenentwicklung. Jede Weiterentwicklung hat eine neue Prüfung erhalten. Die nachträgliche Fehleranalyse weiter unten ist ausdrücklich davon getrennt.

### A · Während des Unterrichts

[Festlegung](evidence/pt12/sleep/freeze.md) · [Code vor dem Schlusslauf](https://github.com/Griggelor/VibeWeights/commit/b4a65249f0b7468d60d0d0f0709245b60481f216) · [Versuchsleiter](evidence/pt12/sleep/study64.py) · [6401](evidence/pt12/sleep/seed6401.json) · [6402](evidence/pt12/sleep/seed6402.json) · [6403](evidence/pt12/sleep/seed6403.json)

Acht Programme erzeugen pro Aufgabe je 96 Vorschläge. Der beste Vorschlag pro Programm ergibt sich aus den ersten 16 Beobachtungen. Gleichstände entscheidet die Zahl der Vorhersagewechsel zwischen benachbarten Eingaben. Die nächsten vier Fragen untersuchen Widersprüche, vier weitere wurden vorab zufällig reserviert. Erst diese acht echten späteren Urteile verändern die Bewertung der Programme. Eine Kontrolle zählt doppelt, frühere Bewertungen klingen ab. Vier Eltern erhalten vier neue Nachkommen. Die Auswahl der Nachkommen darf keine früheren Urteile ein zweites Mal als neue Evidenz zählen. Bei der Prüfung bleiben nur die Methoden, die ursprünglichen acht Obstköpfe und die für die aktuelle Aufgabe bezahlten Antworten.

| Richtige Antworten von 768 | 6401 | 6402 | 6403 | Mittel |
|---|---:|---:|---:|---:|
| Eigene entwickelte Methode | 556 | 530 | 561 | 549,00 |
| Feste Ausgangsprogramme | 543 | 540 | 557 | 546,67 |
| Eltern zufällig ausgewählt | 545 | 529 | 539 | 537,67 |
| Gleiche entwickelte Programme ohne Erinnerungen | 540 | 535 | 563 | 546,00 |
| Erinnerungen durchmischt | 539 | 549 | 560 | 549,33 |
| Lokaler Kopf bei genau denselben Fragen wie die entwickelte Methode | 556 | 530 | 567 | 551,00 |
| Lokaler Kopf mit eigener Fragenwahl | 597 | 597 | 597 | 597,00 |

Das eng definierte Ziel gegenüber festen und zufälligen Methoden ist erreicht. Den praktischen Vergleich gewinnt der bisherige lokale Lerner. Allein der Wechsel der Fragen kostet im Mittel 46 Treffer. Die vier tatsächlich übernommenen Vorschläge in 72 Prüfläufen bringen einmal Gleichstand und dreimal Verluste von drei, zwei und einem Treffer. Im Mittel gehen dadurch weitere zwei Treffer je Serie verloren. Die erlernte Methode hatte insgesamt 319 falsche Ja- und 338 falsche Nein-Antworten über die drei Wiederholungen. Die durchmischten Erinnerungen erzielen ein ähnliches Ergebnis. Ein allgemeiner Nutzen der früheren Obstkenntnisse ist offen.

### B · Selbstentwicklung im abgeschlossenen Archiv

[Festlegung](evidence/pt12/sleep/offline.md) · [Stand vor der Bestätigung](https://github.com/Griggelor/VibeWeights/commit/b24ee2709b37728318994a31d71e6115727a5933) · [Versuchsleiter](evidence/pt12/sleep/confirm64.py) · [6401](evidence/pt12/sleep/offline6401.json) · [6402](evidence/pt12/sleep/offline6402.json) · [6403](evidence/pt12/sleep/offline6403.json)

Das lokale Wachstum bestimmt wieder sämtliche Fragen. Der Schüler erhält für die Methodenentwicklung einmalig 24 frühere Verläufe mit je 24 Antworten. Darin dienen 16 Verläufe der Suche, acht der einmaligen abschließenden Auswahl. Im Archiv entstehen aus acht Programmen über sechs Generationen 24 neue Programme. Insgesamt 98.304 Versuche pro Startwert und Verfahren, je nach erlernten Sequenzen 213.504, 214.272 und 167.424 Einzeloperationen im lernenden Verfahren. Die erneute Berechnung identischer Folgen verbessert ihre Bewertung nicht. Ein weiterer Lauf mit denselben Daten und demselben Startwert reproduziert die Evolution.

| Richtige Antworten von 768 | 6401 | 6402 | 6403 | Mittel |
|---|---:|---:|---:|---:|
| Lokaler Kopf nach 16 | 542 | 542 | 542 | 542,00 |
| Entwickelter Vorschlag nach 16 | 526 | 505 | 520 | 517,00 |
| Feste Programme nach 16 | 535 | 535 | 534 | 534,67 |
| Zufällige Eltern nach 16 | 469 | 501 | 502 | 490,67 |
| Entwickelt ohne alte Köpfe bei Anwendung | 532 | 541 | 540 | 537,67 |
| Lokales Wachstum nach 24 | 539 | 539 | 539 | 539,00 |
| Historisch freigegebene Auswahl nach 24 | 539 | 539 | 534 | 537,33 |

Im ersten Lauf sinkt die Zahl der Fehler auf den 64 archivierten Freigabefällen von 27 auf 25. In den anderen Läufen steigt sie von 26 auf 28 und von 28 auf 29. Im ersten Fall schlägt der entwickelte Vorschlag die feste Methode auf unbekannten Familien trotzdem nicht. Gezielt erlernte Vererbung schlägt die Zufallskontrolle, verliert hier gegen die festen Programme. Diese Auswahlregel reicht als Nachweis eines langfristigen Nutzens nicht aus.

### C · Nützt der Austausch der Gruppe?

[Festlegung](evidence/pt12/sleep/portfolio.md) · [Stand vor dem Schlusslauf](https://github.com/Griggelor/VibeWeights/commit/cc027440998d32a2e686640719713799383827de) · [Versuchsleiter](evidence/pt12/sleep/team64.py) · [6401](evidence/pt12/sleep/team6401.json) · [6402](evidence/pt12/sleep/team6402.json) · [6403](evidence/pt12/sleep/team6403.json)

Einzelne gute Programme können dieselben Fehler machen. In C erhält deshalb jedes neu erzeugte Programm nacheinander die Gelegenheit, jedes bisherige Programm zu ersetzen. Der Schüler behält einen Wechsel nur, wenn die Gruppe im Sucharchiv zusammen weniger Fehler macht. Identische Vorhersagemasken stimmen nur einmal ab. Für jeden zusätzlichen Anpassungsfehler halbiert sich das Gewicht. Der lokale Kopf stimmt mit und entscheidet bei Gleichstand. Die acht separaten Verläufe bleiben bis zum Ende gesperrt.

Vier, zwei und drei Wechsel senken die Fehler im Sucharchiv von 39 auf 34, 36 auf 33 und 33 auf 30 je 128 spätere Antworten. Im getrennten Freigabearchiv stehen jedoch 26 gegen 28, 26 gegen 26 und 29 gegen 29 Fehler. **Keine der drei vorgeschlagenen Gruppen erhielt die Freigabe.**

| Richtige Antworten von 1.152 | 6401 | 6402 | 6403 | Mittel |
|---|---:|---:|---:|---:|
| Lokal nach 16 | 820 | 820 | 820 | 820,00 |
| Entwickelte Gruppe nach 16 | 826 | 824 | 824 | 824,67 |
| Feste Gruppe nach 16 | 829 | 816 | 827 | 824,00 |
| Zufälliger Austausch nach 16 | 822 | 820 | 825 | 822,33 |
| Entwickelte Gruppe ohne frühere Köpfe nach 16 | 828 | 823 | 829 | 826,67 |
| Lokal nach 24 | 868 | 868 | 868 | 868,00 |
| Entwickelte Gruppe nach 24 | 873 | 869 | 875 | 872,33 |
| Feste und freigegebene Gruppe nach 24 | 869 | 863 | 878 | 870,00 |
| Zufälliger Austausch nach 24 | 869 | 860 | 873 | 867,33 |
| Entwickelte Gruppe ohne frühere Köpfe nach 24 | 870 | 869 | 869 | 869,33 |

Im primären Vergleich nach 16 liegt der entwickelte Entwurf im Mittel 0,67 Treffer vor der festen Gruppe. Zwei von drei Einzelvergleichen gehen verloren. Nach 24 beträgt der Vorsprung gegenüber dem lokalen Kopf im Mittel 4,33 Treffer oder rund 0,38 Prozentpunkte. Nur der getrennt gemessene Entwurf erreicht diesen Wert. Mit der vorgesehenen Freigabe bleiben 870 Treffer im Mittel, darunter ein Rückgang auf 863 im zweiten Lauf. Kein belastbarer Beleg für allgemeine Selbstverbesserung. Die jeweils drei Wiederholungen mit identischen Prüfregeln sind keine unabhängigen neuen Aufgabensätze.

## Der offene Fehler aus N63

Die [instrumentierte Diagnose](evidence/pt12/sleep/diagnose64.json) ergibt, dass der frühere Kandidat in 2.304 neuen Vorschlägen kein einziges Mal vorkam. Die vier aktiven Fragen korrigierten die historische Teilregel daher nicht gezielt. Der frühere Kopf hatte die Gegenbeispiele 000000 und 111111 bereits in den ersten 20 echten Antworten. Seine vier damaligen Kontrollfragen hatten diesen Fehler übersehen. Nur ein neuer Lauf hätte einen der beiden Fälle aktiv wählen können und ließ ihn aus.

Eine [gesonderte Prüfung gespeicherter Regeln](../src/vibeweights/dream_revision.py) verwendet die zwanzig ursprünglichen Antworten. Sie findet die vier Eingänge, von denen der frühere Kopf tatsächlich abhängt. Bei widersprüchlichen Antworten innerhalb derselben Projektion verwirft sie die Verallgemeinerung. Andernfalls überträgt sie die beobachtete Korrektur versuchsweise auf alle Fälle, die nur in den bisher ignorierten Eingängen abweichen. Hier folgen sechs zusätzliche Vorhersagen. Die [historische Nachprüfung](evidence/pt12/sleep/gap.json) steigt von 26 auf 32 richtige Antworten. Der Fall und sein Fehler waren bei der Entwicklung bekannt.

Dass die frühere Regel zwei Eingänge ignoriert, beweist nicht, dass die wahre Regel sie ignorieren darf. Die nachträgliche Übertragung auf die Vorschläge nach 16 Beobachtungen korrigiert in A acht Antworten und beschädigt drei, in B korrigiert sie acht und beschädigt keine, in C verändert sie keine einzige Schlussantwort. Diese Zahlen sind über die Wiederholungen addiert. Die Prüfung bleibt ein eigener Versuch. Ihre Vermutungen werden nie als wahre externe Antwort zurückgespeist.

## Korrekturen und Grenzen

* Der erste direkte Test der Methodenbewertung konnte alte Lernbeispiele als neue Kontrollantworten erneut zählen. Der reguläre Sitzungsablauf trennte die Mengen bereits. Die Schnittstelle selbst prüft jetzt die Menge der bekannten Eingaben und verwirft Überschneidungen. Einweg-Iteratoren werden vor der Prüfung materialisiert.
* In einer frühen Generation entstanden überflüssige Anweisungen vor einer Operation, die das bisherige Zwischenergebnis ersetzt. Solche Präfixe werden beim Erzeugen neuer Programme entfernt. Beide Änderungen waren vor der Hauptmessung aktiv.
* Eine Mutation der Gleichstandsregel, künstliche Bewertungen, fehlende Quellen und ungültige Kontrollantworten gehören zu den Gegenproben. Eine frühere zu breite Textprüfung im Paket zählte auch den Erklärungssatz als Generation. Sie prüft nun die tatsächlichen sechs Zeilen. Die Entscheidung über Programme wird zusätzlich vollständig mit der Referenz verglichen.
* Der [Neustart](PT12N64_RESTART.py) spielte 24 Lektionen ohne Aufgabenprüfer in einem neuen Prozess nach. Eine korrigierte Antwort der vierten Lektion löste die Rücknahme von 21 Entscheidungen aus. Die acht ursprünglichen Quellen und drei früheren Lektionen blieben unverändert. Der korrigierte Zustand überstand den zweiten Neustart. [Messwerte](PT12N64_RESTART.json), 12,44 Sekunden lokal. Die Wiederherstellung rechnet alte Sitzungen neu durch. Die Skalierung auf sehr große Archive und der Betrieb über verschiedene Programmversionen sind offen.
* Die [Quellenprobe](PT12N64_SOURCE.py) kehrt bei bereits übernommenen Vorschlägen des Entwicklungskurses jeweils eine referenzierte Erinnerung um. Bei der vierten Waagenaufgabe ändern sowohl die zweite als auch die dritte frühere Abstimmungsaufgabe jeweils 17 von 64 Vorhersagen des neuen Vorschlags. Die Rückkehr zur alten Quelle erzeugt wieder exakt das Original. [Alle neun Eingriffe](PT12N64_SOURCE.json), 10,77 Sekunden lokal, unveränderte Ergebnisse im erneuten Lauf nach 11,62 Sekunden. Der Versuch erfasst auch Auswirkungen auf die Erinnerungswahl. Er zeigt die tatsächliche Abhängigkeit von anderem Wissen, keinen Qualitätsgewinn durch jede solche Verbindung.

## Reproduktion und Auslieferung

Python 3.12.16 und NumPy 2.3.5 lokal auf Linux. Aus dem Repository heraus ausführen. Für Windows setzt der [Workflow](../.github/workflows/pt12-dream.yml) die passenden Pfade. Die gespeicherten Ergebnisse werden nur bei identischer Reproduktion akzeptiert.

```bash
export OPENBLAS_NUM_THREADS=1
export PYTHONPATH=src:tests
python -B -W error -m unittest discover -s tests -p 'test_dream*.py'
S=docs/evidence/pt12/sleep
python -B -W error -m unittest discover -s "$S"
python -B -W error "$S/study64.py"
python -B -W error "$S/confirm64.py"
python -B -W error "$S/team64.py"
python -B -W error "$S/diagnose64.py"
python -B -W error "$S/gap64.py"
python -B -W error docs/PT12N64_RESTART.py
python -B -W error docs/PT12N64_SOURCE.py
python -B -W error "$S/package64.py"
```

* Der lokal verfügbare Ausschnitt umfasste 87 PT12-Vorgängertests vor der Änderung und 116 Tests einschließlich 29 neuer Prüfungen danach, bestanden in 10,21 bzw. 17,19 Sekunden. Dazu 20 Tests der Aufgabensätze und Versuchskontrollen in 1,53 Sekunden. Keine Überspringungen oder Ausfälle im Endlauf. Lokale Studiendauern A 63,17 s, B 20,90 s und C 31,76 s. Teilweise konkurrierende Arbeit im selben System, keine Geschwindigkeitsvergleiche.
* [Windows und Ubuntu am Paketstand](https://github.com/Griggelor/VibeWeights/actions/runs/53318132971) reproduzierten A, B, C und die beiden Fehleranalysen. Im vollständigen Repository bestanden je 39 Tests des Musters `test_dream*.py` und 20 Versuchsprüfungen. Windows 5,55 und 0,77 Sekunden, Ubuntu 6,90 und 0,91 Sekunden. Die Testmengen überschneiden sich mit den lokalen Prüfungen. Die gesonderten Neustart- und Quellenproben liefen lokal.
* [PT11-Regression am Paketstand](https://github.com/Griggelor/VibeWeights/actions/runs/53318133073) mit 3.375 bestandenen Tests in 251,60 Sekunden. Im zugehörigen Studio-Lauf bestanden sieben und drei weitere Tests. Kein Fehler oder Abbruch.
* [Paketbau](evidence/pt12/sleep/package64.py) lokal in 15,56 Sekunden. Alle drei Builds lieferten dieselben 394.365 Bytes mit SHA-256 `7fbaeba2fcceae9f7d5ed4b0bc82c81ad30355bf1ed9c183a54ec9a040718aa3`. Der Windows-Runner startete die entpackte Start.cmd per cmd.exe und prüfte eine Vorhersage und die Fehleranalyse. Die Python-Einstiege prüfen zusätzlich eine vollständige Nacht, Rückkehr zu N63, kaputte Daten und 1.536 Abfragen nach Entfernen der Lernmodule. Lokal wurden alle 24 Demos erneut aus dem endgültigen ZIP ausgeführt.
* Das Paket zeigt A mit festen Startprogrammen im Übungskurs, B mit Startwert 6401 einschließlich echter Neuberechnung der sechs Generationen und die historische Fehlerprüfung. Der Befehl `nacht` verändert keine gespeicherten Dateien. Die frei verwendbare Sitzungs-API World, ihre Wiederherstellung sowie die vollständigen Messreihen und Versuch C sind im Repository dokumentiert. Das Paket enthält keinen dauerhaft laufenden Dienst und nimmt keine Änderungen am aktiven Modell vor.

## PT12N65 · Nächster entscheidender Versuch

1. **Robuster Vergleich vor der Übernahme.** Gegen den tatsächlich verfügbaren lokalen Weg nach gleichem Unterricht antreten. Derzeit werden Entscheidungen gegen einen früheren lokalen Kopf geprüft, während das lokale Weiterlernen ihn noch verbessern kann. Spätere Antwortfolgen zeitlich getrennt auswerten. Beim Lernen der Entscheidung keine Schlussfälle verwenden.
2. **Lernen, wann welche Methode hilft.** Die Gruppe aus C als Ausgang vergleichen. Anhand beobachtbarer Widersprüche, unterschiedlicher Abhängigkeiten und belegter Fehler selbst zwischen Wiederholung, Analogie, lokaler Korrektur oder weiterer Frage wählen. Wechsel und Nichtstun mitbewerten. Die geringe Freigabestichprobe vergrößern. Gegen den besten festen Weg auf mehreren neuen Familien prüfen.
3. **Vermutungen gezielt angreifen.** Bei jeder Übernahme auch prüfen, welche Eingänge ein Kopf ignoriert. Unabhängigkeit durch gezielte Variation falsifizieren. Bei Widerlegung abhängige Vermutungen präzise statt pauschal zurücknehmen. Erst danach weitere Darstellungen, größere Eingaben und eine geprüfte Schnittstelle zum gemeinsamen Weltbild erproben.
