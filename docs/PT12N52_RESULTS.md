# PT12N52–N62 · Konkurrenz, Wachstum und die nächste Frage

2. Januar 2027 · [Ausgangsstand N51](https://github.com/Griggelor/VibeWeights/commit/60c16fade0b1e73b5e34a3d85b0c7cd1e0148b50) · [Plan N52](PT12N52_PLAN.md) · [Frageplan N62](PT12N62_PLAN.md) · [Messdaten](evidence/pt12/paths/) · [Bestätigungsserie](evidence/pt12/validation/) · [Paketbedienung](evidence/pt12/validation/Anleitung.txt)

## Fragestellung und Abgrenzung

N51 fand 17 unmittelbare Übernahmen. Nur fünf waren der eigenen Lösung unmittelbar überlegen. Ein generelles Übernahmeverbot schadete dennoch. Deshalb gibt der Schüler bei Konflikt den unterlegenen Lernweg zunächst nicht auf. Wir trennen vier Fragen. Wie gut wählt er den aktuellen Ausgabekopf? Kann er den Vorrat an Gewichten erweitern? Wer sollte die nächste Frage stellen? Wohin fließen knappe zusätzliche Urteile?

Drei neue Serien umfassen 28 Regeln und 2.688 echte Wirtsantworten mit insgesamt 272.808 Eingabetokens laut den jeweiligen Tokenizern. Qwen/Qwen3-0.6B, microsoft/phi-1_5, ibm-granite/granite-4.0-350m und google/gemma-4-E2B-it-qat-q4_0-gguf lieferten die Differenz der Tokenwerte B minus A. [Becher](https://github.com/Griggelor/VibeWeights/actions/runs/53305403342), [Lampen](https://github.com/Griggelor/VibeWeights/actions/runs/53306312046), [Obst](https://github.com/Griggelor/VibeWeights/actions/runs/53307984572). Das Aufnahmeverfahren prüft Modellstände, die Wiedergabe zusätzlich Dateihashes, Identität, Promptfolge und Länge. Die teilweise mitgespeicherten Projektionen von Zwischenaktivierungen sind in dieser Runde ungenutzt. Der Schüler sieht weder Wirtsnamen noch Aufgabentext, er erhält sechs Bits, anonyme Signale und auf Nachfrage das binäre Urteil eines unabhängigen Regelprüfers. Verglichen werden von Messwerten beeinflusste Schüler. Das ist keine Messung der direkten Antwortqualität der Wirte.

Von 64 Mustern je Aufgabe sind 24 für Wirtswerte vorgesehen. Weitere acht sind nur für eigene Rückfragen zugelassen. Alle 32 können vom Schüler befragt werden. Die restlichen 32 bleiben je Aufgabe außerhalb des Unterrichts, stets zusammen mit ihrem Bitkomplement. Die Aufteilung wurde so gewählt, dass beide Klassen in jedem Teil vorkommen. Eine Wiederverwendung desselben Musters bei einer anderen Aufgabe ist möglich. Der Schüler startet pro Regel frisch. Für die Schlussprüfung gehen nur anonyme Köpfe und Eingaben in einen neuen Prozess mit Standardbibliothek. Alle Vergleiche desselben Satzes sind gepaart. Die unabhängige Einheit ist die Aufgabe, keine der Zahlen ist eine Schätzung über beliebige Texte oder Wirte.

Die drei Agentenrollen waren getrennt. Eine erstellte Aufgaben und unabhängig nachgerechnete Prüfungen, eine das konkurrierende Komitee und die spätere Gegenprobe zur Fragenwahl, eine prüfte den Kern mit synthetischen Fällen und absichtlich verfälschtem Code. Die Aufnahmen durften vor der Festlegung der jeweiligen Lernregel beginnen. Die Rohdaten wurden erst danach ausgewertet. Für die erste Serie erfolgte auch die Einsicht in die Aufgabe erst nach Festlegung, ebenso beim Wachstum für die zweite Serie. Die spätere Budgetstudie und N61 sind explorativ.

## N52–N55 · Sechs Lernwege, ein gemeinsames Urteil

[Festlegung](evidence/pt12/paths/FREEZE.md) · [Kern](../src/vibeweights/paths12.py) · [Lern- und Messverfahren](evidence/pt12/paths/study_paths.py) · [eingefrorener Stand](https://github.com/Griggelor/VibeWeights/commit/2dbdf6fee2d1077accd2bd06a14d3fde78bdfbec)

Jeder Wirt unterstützt Kandidaten über quadrierte Korrelation. Der Schüler speichert die verdichtete Unterstützung je Kandidat, keine Rohlogits im privaten Zustand. Sechs Wege pflegen je eine eigene Rangfolge aus 2.112 Gewichtsvektoren. Ein Weg ist rein lokal, einer nutzt die stärkste Unterstützung je Kandidat und vier arbeiten jeweils mit einer einzigen Quelle. Das ist logische Parallelität bei gemeinsam genutzten Antworten. Die Wege können denselben Kopf erreichen. Die ersten vier Fragen wählt der lokale Schüler. Ab der fünften werden die Prognosen vor jeder Anpassung gewertet. Ab der sechsten darf eine auf 16 Merkmalen gelernte Auswahl den aktiven privaten Kopf wechseln. Bei ausbleibender Antwort bleibt der letzte lückenlos bestätigte Stand verfügbar. Ein leerer Kandidatenvorrat führt hier zur Enthaltung.

Die Zielgröße im Training umfasst den aktuellen und zwei spätere Schritte sowie einen Zusatzverlust von 0,25 für neue Fehler gegenüber dem frühen eigenen Kopf. Die Entwicklungsdaten sind 28 frühere Aufgaben mit bis zu 896 unterschiedlichen Unterrichtsurteilen. Die kurzsichtige Kontrolle benutzt ausschließlich aktuelle Ziele. Je Entwicklungsserie wird der gesamte Satz beim Training ausgelassen. In der Entwicklung nach acht Urteilen 777/896 gegenüber 765 ohne Zukunftsziel, 784 bei Sofortwahl, 803 bei N50. Über die Schritte fünf bis acht 2.798 gegenüber 2.812 und 2.931 bei Sofortwahl. Die Entwicklungsdaten haben die Methodenwahl beeinflusst. Für neue Serien bleiben die globalen Parameter fest. Die private Erfahrung jedes Weges ändert sich weiter.

## N56–N58 · Erste vorab festgelegte Prüfung

[Alle Einzelzahlen](evidence/pt12/paths/new.json) · [Fragenvarianten](evidence/pt12/paths/probes.json). Zwölf Becherregeln, 384 Schlussantworten. Bis zu acht Fragen je Regel. Früher Stopp bei fehlender Trennung.

| Verfahren | Treffer | Summe Schritte 5–8 | Wirtswerte | Fragen |
|---|---:|---:|---:|---:|
| Langfristige Auswahl | 278 | 1.049 | 1.152 | 94 |
| Gegenwartsziel, gleiche Fragen | 278 | 1.047 | 1.152 | 94 |
| Sofort höchste relative Masse | 278 | 1.046 | 1.152 | 94 |
| Früh auf einen Weg festgelegt | 274 | 1.037 | 1.152 | 94 |
| Eigener Kopf, gleiche Fragen | 272 | 1.070 | 1.152 | 94 |
| Lokale Suche ohne Wirtswerte | 285 | 1.046 | 0 | 96 |
| N50, selektive Aufnahme | 288 | – | 960 | 95 |
| Bisherige fortlaufende Methode | 273 | – | 1.152 | 96 |
| Beste einzelne Quelle im bisherigen Verfahren, Gemma | 294 | – | 288 | 94 |
| Unabhängiges Komitee, stabilisierte Gleichstände | 277 | – | 1.152 | 96 |

**Primäres Ziel verfehlt.** Weder der Gleichstand bei acht noch drei zusätzliche Treffer über vier Zeitpunkte rechtfertigen den Vorrang der langfristigen Wahl. Nach vier Urteilen waren 221 Antworten richtig. Bis zur achten Stufe gewann die Hauptvariante 95 richtige und verlor 38. Sieben von zwölf Aufgaben haben dann nur noch einen unterschiedlichen Kopf unter den sechs führenden Vorschlägen. Das Auswechseln eines Wegnamens kann also wirkungslos sein.

Bei einer falschen fünften Antwort sinkt die Summe richtiger Schlussantworten am achten Schritt auf 237. Eine nach dem siebten Schritt berichtigte Antwort ergibt 283, eine nachgelieferte 285 und eine dauerhaft fehlende 221. Diese Varianten reservieren jeweils 96 Fragenplätze, bei der Korrektur kommen zwölf Berichtigungen hinzu. Bei dauerhaft fehlender Antwort bleiben zwölf unbeantwortet. Der Neuaufbau nutzt nur eigene Daten. Er stimmt mit der sauberen Wiedergabe der tatsächlich gestellten Fragen überein. Bereits veränderte Folgefragen erklären Unterschiede zum ungestörten Lauf. Ein besserer Endwert durch Störung ist kein Beleg für einen Vorteil falschen Unterrichts.

Ab Schritt sechs die nächste Frage allein dem langfristig bevorzugten Weg zu geben ergab 269 statt 278. Alleinige Fragenwahl des zuversichtlichsten Wegs ergab 289, die des eigenen 276. Nach zwölf Schritten 283, 293 und 294 gegenüber 287. Die Ausgabewahl blieb gleich. Die geänderte Fragenwahl ist ein eigener Eingriff.

## N59 · Neue Gewichte nach einem Gegenbeispiel

[Vorabfestlegung](evidence/pt12/paths/GROWTH.md) · [Wachstumskern](../src/vibeweights/sprout12.py) · [Versuchsaufbau](evidence/pt12/paths/grow.py) · [Becher](evidence/pt12/paths/growth-new.json) · [Lampen](evidence/pt12/paths/growth-later.json)

Der alte Vorrat kann sieben Becherregeln auf allen 64 Mustern selbst bei nachträglich optimaler Auswahl nicht genau lösen. Die minimalen Fehler je Regel sind 0, 0, 0, 0, 8, 12, 0, 16, 20, 16, 16 und 16. Diese Diagnose nach der ersten Auswertung dient nur der Entwicklung. Growth sucht auch bei einstimmigen Altvorschlägen weiter nach Gegenbeispielen. Neben dem festen Vorrat entstehen vererbbare Änderungen an Verbindungen und Schwellen sowie zwei frisch angepasste Regressionsköpfe. Eine passende eigene Mutation kann bei gleichem Fehler einen erneuten Wettbewerb überstehen. Der frühere Kontrollausgang bleibt über decision() erreichbar, der gewachsene über contest(). Eine Rücknahme löscht veraltete Zwischenergebnisse. Die privaten Zustandsformate sind gegeneinander gesperrt.

| 24 eigene Urteile je Regel | Becher, Entwicklung /384 | Lampen, Bestätigung /256 |
|---|---:|---:|
| Eigene Auswahl mit Wachstum | 323 | 225 |
| Fester Vorrat, gleiche Fragen | 290 | 206 |
| Vererbung aus, gleiche Fragen | 323 | 216 |
| Frühere Prognosefehler aus, gleiche Fragen | 321 | 215 |
| Nur Mutation | 311 | 215 |
| Nur lineare Regression | 279 | 209 |
| Nur Regression mit Paarmerkmalen | 288 | 220 |
| Wachstum ohne Wirte mit eigenen Fragen | 333 | 217 |

Auf den acht zuvor nicht ausgewerteten Lampenaufgaben wurden alle vier vorab festgelegten Vergleiche gewonnen. Gegen den festen Vorrat vier Aufgaben besser, vier gleich. Der Gewinn von zehn Treffern aus der Prognosegeschichte konzentriert sich vollständig auf eine Aufgabe. Der Gewinn von neun Treffern aus Vererbung verteilt sich auf zwei. Aktiv wurden vier Köpfe aus dem festen Vorrat, drei Mutationen und eine Regression mit Paarmerkmalen. Von acht auf 24 eigene Urteile wurden 44 Fehler behoben und zwölf richtige Antworten verloren. Mit 8, 12, 16, 24 und 32 Urteilen betrugen die Summen 193, 218, 223, 225 und 236. Der alte Schüler stoppte mit insgesamt 84 Fragen bei 202. Das ist kein Vergleich gleicher Kosten mit 192 Fragen. Auf den Bechern ergeben sich 278, 312, 320, 323 und 323. Nach 32 schlagen dort sowohl der Verzicht auf Vererbung (331) als auch der Verzicht auf die vergangenen Fehler (334) die Hauptvariante. Keine allgemeine Dominanz.

## N60 · Den Nutzen weiterer Fragen lernen

[Budgetverfahren](evidence/pt12/paths/budget.py) · [Becher](evidence/pt12/paths/budget-new.json) · [Lampen](evidence/pt12/paths/budget-later.json)

Die zusätzliche Regression lernt auf den 28 älteren Aufgaben den Gewinn der nächsten vier Urteile auf noch unbefragten Unterrichtsmustern. Sie sieht unter anderem bisherige Fehler, verbleibende Meinungsunterschiede und Größe des bisherigen Budgets. Jede Aufgabe bekommt zuerst acht Fragen. Danach werden Viererblöcke bis zu 28 Fragen je Aufgabe bei insgesamt 16 je Aufgabe im Mittel verteilt. Bei den Bechern 314 gegenüber 320 bei gleichmäßiger Verteilung, 304 nach bloßem Widerspruch und 302–326 bei vier zufälligen Zuteilungen. Bei den Lampen 219 gegenüber 223, 223 und 213–221. Die adaptive Verteilung bleibt ein Versuch. Es wird keine automatische Umschaltung auf sie vorgenommen.

### Wirt oder Fragenfolge?

[Einzelwirte](PT12N60_AUDIT.json) · [Programm](PT12N60_AUDIT.py) · [Kreuzvergleich](PT12N60_CROSS.json) · [Programm](PT12N60_CROSS.py). Nachträgliche Kontrollen mit 24 Urteilen. Bei einem Wirt werden 24 Signale pro Aufgabe gelesen, bei vier Wirten 96. Unabhängig davon kostete die Gesamtaufnahme stets vier Quellen. Die umgekehrte Reihenfolge der Quellen reproduzierte alle Fragen und die überprüften Gewichte.

| Impuls für die Fragen / Gewichte beim Lernen | Becher /384 | Lampen /256 |
|---|---:|---:|
| Qwen3 / Qwen3 | 336 | 222 |
| Phi / Phi | 320 | 226 |
| Granite / Granite | 344 | 231 |
| Gemma / Gemma | 336 | 224 |
| Vier / Vier | 323 | 225 |
| Granite / Vier | 344 | 231 |
| Vier / Granite | 323 | 225 |
| Vier / ohne Wirtswerte | 323 | 219 |
| Lokal / Vier | 333 | 217 |

Die Fragen wählt jeweils der Schüler anhand der angegebenen Signale. Beim Überkreuzen wird die vollständige Fragenfolge der ersten Variante mit demselben unabhängigen Prüfer an die zweite weitergegeben. Der diagonale Kontrolllauf reproduziert die Einzelwerte jeder Aufgabe. Auf beiden Sätzen verschwindet der gesamte Abstand zu Granite bei Übernahme der Fragenfolge. Das gilt für dieses Paar. Bei anderen Kombinationen sind die Gewichte selbst wichtig. Ohne Wirtswerte beim Lernen bleibt die Herkunft der Fragen ein indirekter Übertragungskanal.

## N61 · Wettbewerb um die nächste Frage

[Code](PT12N61_QUESTIONS.py) · [Spuren](PT12N61_QUESTIONS.json) · [synthetische Tests](PT12N61_TEST.py) · [Windows und Ubuntu](https://github.com/Griggelor/VibeWeights/actions/runs/53307984383)

Ein gemeinsamer, ein lokaler und vier einzelne Schüler entwickeln sich auf denselben Rückmeldungen. Jeder schlägt eine Frage vor. Für jeden Fehler vor der Anpassung ab Frage fünf halbiert sich das relative Stimmgewicht. In der Variante leader gewinnt die größte aufsummierte Unterstützung eines Fragevorschlags. Bei Gleichstand entscheidet die kleinere der beiden Stimmenmassen für Ja und Nein, danach die feste Eingabereihenfolge. In dispute ist der Widerspruch vorrangig. In equal sind alle Stimmen für den primären Widerspruch gleich schwer. Nur eine Frage wird gestellt. Der Ausgabeweg bleibt der vierfach informierte Schüler. Sechs volle Verläufe erfordern mehr lokale Arbeit. Es gibt keine sechsfache Belastung des Prüfers.

Bei den Bechern mit 288 Urteilen erreicht leader 344, dispute und equal je 336, pooled 323. Bei den Lampen mit 192 Urteilen erreicht leader 232, dispute 232, equal 226 und pooled 225. In 25 von 79 bzw. 20 von 61 Situationen mit unterschiedlichen Vorschlägen wählte leader eine andere Frage als die gemeinsame Variante am selben Punkt. Die Änderung beeinflusst auch spätere Vorschläge. Vier Aufgaben pro Serie wechseln den finalen Kopf. Bei den Lampen verbessert sich die Summe um sieben, eine der acht Aufgaben verliert dabei vier Treffer. Beide Serien waren bekannt. Deshalb wurde eine dritte Serie vor der Ergebnisentscheidung angesetzt.

## N62 · Was bestätigt sich auf ungesehenen Regeln?

[Vorabkriterien](PT12N62_PLAN.md) · [Durchführung](evidence/pt12/validation/confirm62.py) · [Alle Verläufe und anonymen Köpfe](evidence/pt12/validation/result.json) · [Nachträglicher Kreuzvergleich](PT12N62_DIAGNOSE.json) · [Diagnoseprogramm](PT12N62_DIAGNOSE.py)

Acht Obstregeln mit mindestens drei relevanten Eingaben. Alle Varianten stellen 192 verschiedene Fragen über acht getrennte Aufgaben. Die vier Quellen kosten 768 Wirtswerte, ein einzelner Wirt 192. Das Stimmgewicht verändert nur die Fragewahl. Es gibt keine nachträgliche Auswechslung der Hauptmethode.

| Fragenwahl | Richtige von 256 | Davon bei Regel 4 von 32 |
|---|---:|---:|
| Vorab gewählt, gewichtete Mehrheit der Vorschläge | 212 | 6 |
| Bisherige gemeinsame Fragenwahl | 208 | 14 |
| Dieselbe Mehrheit ohne Prognosegewicht | 212 | 6 |
| Widerspruch zuerst, ohne Prognosegewicht | 215 | 14 |
| Widerspruch zuerst, mit Prognosegewicht | 217 | 14 |
| Lokaler Schüler ohne Wirte | 233 | 26 |
| Nur Qwen3 | 215 | 16 |
| Nur Phi | 212 | 14 |
| Nur Granite | 223 | 18 |
| Nur Gemma | 223 | 13 |

Die neue Auswahl gewinnt gegenüber der alten vier Treffer. Zwei Aufgaben verbessern sich um acht und vier, eine verschlechtert sich um acht, fünf bleiben gleich. Gegen die ansonsten gleiche Abstimmung ohne Fehlergewicht verliert sie auf Aufgabe sieben zwei und gewinnt auf Aufgabe fünf zwei. Damit ist das erste Ziel auf dieser Stichprobe erreicht. Ein Zusatznutzen der Fehlerhistorie für diese Abstimmung und ein Vorsprung vor der besten einzelnen Quelle wurden verfehlt. Der stärkste Vergleich ist der lokale Lerner. Eine pauschale Bevorzugung mehrerer Wirte wäre zu teuer und in dieser Serie schädlich.

**Fehleranalyse.** Die vierte Aufgabe verlangt genau zwei reife Früchte aus einer vorgegebenen Vierergruppe. 19 der 24 gewählten Eingaben sind gleich. Der lokale Schüler sieht zehn positive Fälle, die gewichtete Variante acht. Beide lösen die eigenen 24 Unterrichtsfälle fehlerfrei. Auf neuen Mustern schafft die lokale Mutation 26/32, der nach früheren Fehlern ausgewählte Kopf mit Paarmerkmalen 6/32. Alle vier Kandidaten aus dem gewichteten Verlauf treffen bei nachträglicher Prüfung der acht ungestellten Unterrichtsfragen jeweils nur vier. Diese Zusatzurteile waren bei der Auswahl nicht verfügbar und ändern das Ergebnis nicht. Selbst ein später Wechsel zwischen diesen vier Köpfen wäre anhand der Trefferzahl dort nicht begründbar.

**Kreuzvergleich nach Auswertung.** Bei gewichteten Fragen und anschließender lokaler Gewichtsbildung 210, mit denselben Fragen und vier Quellen 212. Bei lokalen Fragen und lokaler Gewichtsbildung 233, bei identischen lokalen Fragen und vier Quellen 235. Für die Zählregel ergeben sich in dieser Reihenfolge 4, 6, 26 und 26. Der Gewinn gegenüber der Hauptmethode fällt damit besonders bei der Fragenwahl an. Die 235 sind eine nachträgliche Gegenprobe, kein vom Schüler selbständig ausgewähltes Ergebnis. In den früheren beiden Serien brachte die lokale Fragenfolge mit allen vier Quellen nur 333 und 217. Kein fester Fragesteller gewinnt überall.

**Entscheidung für N63.** Den Nutzen einer Frage getrennt von der Zuverlässigkeit des Antwortenden schätzen. Einen unabhängig fragenden lokalen Schüler schützen und mit wachsendem Gegenentwurf vergleichen. Bei gleichem Gesamtbudget einige unvoreingenommene Kontrollfragen reservieren. Insbesondere Aufgaben mit scheinbar perfekter Anpassung und schlecht repräsentierten Kombinationen prüfen. Gegen lokal, den besten Einzelwirt und die lokale Fragenfolge mit Wirtsgewichten auf frischen Regeln antreten. Automatische Übernahme in die aktive Population bleibt offen. Der Weltbildkern wurde nicht verändert. Der Versuch bleibt privat und getrennt von der aktiven Population. Cale ist optional. Der Schüler lernt aus vorgegebenen Problemen und überprüfbaren Antworten. Seine Gewichte funktionieren nach Abkopplung, seine Lernziele und seine Ergebniskontrolle sind weiterhin begrenzt.

## Nachbau und Qualitätssicherung

[Neue Regression und N60](https://github.com/Griggelor/VibeWeights/actions/runs/53307558580) · [PT11 einschließlich Studio](https://github.com/Griggelor/VibeWeights/actions/runs/53307558559) · [N62](https://github.com/Griggelor/VibeWeights/actions/runs/53308938245) · [Bauanleitung und Befehle](evidence/pt12/validation/Anleitung.txt)

* Lokal Python 3.12.16 und NumPy 2.3.5. 79 Kerntests, 16 Tests der Versuchsverfahren, drei Planungstests und fünf Tests der dritten Serie. Auf Windows und Ubuntu dieselben Gruppen. Separat auf GitHub 3.375 PT11-Tests und die Studio-Gruppen mit sieben und drei Tests. Auch die älteren PT12-Workflows auf dem Kernstand d984d514 waren erfolgreich. Keine Addition wiederholter Plattformläufe.
* Ein einmalig durchlaufbarer Quelleniterator wurde bei der Prüfung geleert. Vor der Korrektur blieben von vier Strömen null übrig. Das einmalige Materialisieren und Negativtests sichern die Quelle. Die unabhängigen Tests erkannten absichtlich stets positive Bewertungen, nach dem Lernen bewertete Prognosen und versehentlich entfernte Vererbung. Unter anderem endet die alte Suche in einem synthetischen Sechsbitfall nach zehn Fragen. Erst die elfte findet den Widerspruch und eine Mutation.
* [Erster Windows-Fehler](https://github.com/Griggelor/VibeWeights/actions/runs/53307044373) im unabhängigen Komitee. Mathematisch gleichwertige Eingaben wurden je nach Summenreihenfolge anders aufgelöst. Auf den Schaltern 249 gegenüber 247, mit künstlichen Änderungen um rund 10 hoch −15 wurden noch andere Fragen gewählt. Nach einheitlicher Rundung auf zehn Nachkommastellen 240. Bei den Bechern im ursprünglichen lokalen Vergleich 255, nach Korrektur 277. Nur der Komiteewert wurde aktualisiert. Der frühere Vergleich ist im Commit d9e35c3c erhalten.
* [Zweiter Windows-Fehler](https://github.com/Griggelor/VibeWeights/actions/runs/53307260972) bei der exakten Wiedergabe der Vögel trotz gleicher Treffer. Zwei gleichwertige Rechenwege lieferten bei Aufgabe vier, Schritt 24, Gewichtsindex 10 einen Rundungsgrenzfall um −0,1356865232535. Die beiden neuen Regressionen lösen dasselbe regularisierte Problem mit freiem Bias mittels ganzzahliger Elimination bis zur letzten Division. Prüfung von Gradient, konstantem Ziel, Zeilenreihenfolge und allen 480 gespeicherten Regressionsköpfen an fünf Zeitpunkten über 48 Regeln. Kein gespeicherter Kopf musste geändert werden.
* Der erste lokale Paketaufruf lief der Erstellung der Lampendatei voraus. Die endgültige Reihenfolge prüft die Messdateien vor dem Paket. Der Pakettest startet die Konsole in einem Verzeichnis mit Leerzeichen und Umlauten. Er prüft alle Lernläufe, fehlenden optionalen Unterricht, beschädigte Daten, den Übergang zu den alten Laboren und den getrennten Betrieb. Nach Entfernen aller Unterrichtsdaten und Lernmodule blieben für N60 1.280 Eingaben und für N62 512 Eingaben mit jeweils zwei Ausgaben unverändert. Das misst identische Ausführung, keine zusätzlichen unabhängigen Qualitätstests. Der Windows-Starter wurde auf seinen Inhalt geprüft. Die Konsolentests nutzen den von ihm aufgerufenen Python-Einstieg.
* Die Prüfsummen dienen dem Erkennen von Verwechslungen und Dateischäden. Sie sind kein Nachweis der Herkunft fremder Dateien. Der private Lernzustand enthält die eigenen beantworteten und offenen Fragen sowie verdichtete Hinweise. Für die portable Endvorhersage genügen die Köpfe. Die Bibliotheksdatei enthält zusätzlich die optionalen Unterrichtsdaten für die Live-Demo.

Im Wurzelverzeichnis mit Python 3.12 und NumPy 2.3.5 arbeiten. Unter Linux PYTHONPATH auf `.:src:tests`, unter Windows auf `.;src;tests` setzen. OPENBLAS_NUM_THREADS und OMP_NUM_THREADS jeweils auf 1 setzen. Für den Paketbau aus den eingecheckten Messungen sind keine neuen Modellabrufe nötig.

```sh
python -B -W error docs/evidence/pt12/paths/study_paths.py train
python -B -W error docs/evidence/pt12/paths/study_paths.py switch tree fresh confirm new
python -B -W error docs/evidence/pt12/paths/adapt_probe.py switch tree fresh confirm new
python -B -W error docs/evidence/pt12/paths/grow.py switch tree fresh confirm new later
python -B -W error docs/evidence/pt12/paths/budget.py train
python -B -W error docs/evidence/pt12/paths/budget.py new later
python -B -W error docs/PT12N60_AUDIT.py
python -B -W error docs/PT12N60_CROSS.py
python -B -W error docs/PT12N61_TEST.py
python -B -W error docs/PT12N61_QUESTIONS.py
python -B -W error docs/evidence/pt12/validation/confirm62.py
python -B -W error docs/PT12N62_DIAGNOSE.py
python -B -W error docs/evidence/pt12/validation/package62.py
```

VibeWeights-PT12N62.zip · 286.709 Bytes · SHA-256 `693d41bc2baac4fb3f40372ce56bac38a11c4b8a7f702ba1ed658febf0c30aa3`. Der Quellstand für das Paket ist [a2d7a189e03d03725a9022a4eb0a2548b8d2c5c5](https://github.com/Griggelor/VibeWeights/commit/a2d7a189e03d03725a9022a4eb0a2548b8d2c5c5). Die vorherigen Labore bleiben unter `wege` und `alt` erreichbar.
