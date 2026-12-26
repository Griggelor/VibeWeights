# PT11BM · Was kann ein Schüler nach Entfernen des Spenders?

26. Dezember 2026 · [Ausgang PT11BL](https://github.com/Griggelor/VibeWeights/commit/27ab5359c20c2a37e208c252f0eeb907f63ce898) · [Plan vor der Auswertung](PT11BM_PLAN.md) · [Anleitung](COURSE11BM.md) · [Messdaten](evidence/pt11/learning11bm/) · [Getesteter Code](https://github.com/Griggelor/VibeWeights/commit/08aaedd549433dd41703a426c852e11e363257ae)

**Entscheidung.** Die lokale Fragewahl darf auf ausdrückliche Auswahl zwischen Sitzungen weiterlernen. Der Schüler kann übernommene Hörgewichte nachträglich ändern und selbst zwischen mehreren Schritten und Stillstand wählen. Die automatische Übernahme dieser Änderungen bleibt gesperrt. Die Sprachversuche übertragen begrenzte Begriffsbeziehungen aus einem festen 4B-Encoder. Für einen selbstlernenden generativen Sprachkern, eine verlässlich bessere nächste Generation oder eingesparte Vortrainingstoken fehlt der Nachweis.

## 1 · Vom Lernsignal zur neuen Struktur

[Unabhängige Prüfung und Gegenbeispiele](CHALLENGE11BM_RESULTS.md) · [Lernregel](../src/vibeweights/adaptive11bm.py) · [Lokaler Betrieb](../src/vibeweights/durable11bm.py)

Der Schüler sieht bei einer echten Rückfrage nur die nächste gültige Angabe und ob sie zum Abschluss reicht. Er bewertet die Prognose jeder vorhandenen Teilregel vor ihrer Änderung. Nach Rückmeldung kann aus zwei nacheinander gesehenen Zahlen eine neue Bereichsgrenze entstehen. Zu schwache Teilungen entfallen, ihr Platzbedarf steigt logarithmisch. Drei vorgegebene Zeitskalen konkurrieren. Die Gewichte und Bereichsgrenzen ändern sich mit den Beobachtungen. Zielgröße, Kandidatentypen, Lernregeln und mathematischer Löser stammen von den Entwicklern.

Die unabhängige Prüfung umfasste 34.560 vollständige synthetische Textdialoge einschließlich Kontrollen und Zufallsfällen. Alle endeten mit dem richtigen Wert. Auf den 4.608 strukturierten Fällen je Verfahren kostete die adaptive Wahl 7.134 Auskünfte, die feste Vergleichswahl 7.700 und die Sitzungsübung BL 7.407. Die stärkste vorab benannte einfache Kontrolle brauchte 7.197. Nachträglich ergab eine feste Halbierung kombiniert mit Abwertung um 0,85 bereits 7.139. Gegen sie gewann das neue Verfahren nur vier von acht Starts. Der Vorsprung von fünf Auskünften trägt keine allgemeine Überlegenheit.

### Die Wirkung der selbst gebildeten Bereiche

[Plan](TRAJECTORY11BM_PLAN.md) · [Echter Studiopfad](../scripts/trajectory11bm.py) · [Einzelwerte](evidence/pt11/learning11bm/trajectory.json)

Je acht Starts, zuerst 96 Fahrten, dann Umkehr der hilfreichen Frage für weitere 96 Fahrten bei derselben Folge sichtbarer Werte. 1.536 Lernaufgaben mit 2.255 Auskünften. Alle Lernzeiten waren ungerade. Nach jedem Abschnitt lief ein neuer Prozess auf den zehn zurückgehaltenen geraden Zahlen. Eine Prüfung ging jeweils von derselben Kopie aus. Die zweite Phase erhielt keine der geprüften Antworten. Die globale Kontrolle behielt die gelernten globalen Zähler und verlor nur die Teilungen.

| Sofort hilfreiche Fragen | Leerer Schüler | Nur global | Mit gelernten Bereichen |
|---|---:|---:|---:|
| Vor Umkehr | 48/80 | 47/80 | **74/80** |
| Nach Umkehr | 36/80 | 46/80 | **68/80** |
| Alle benötigten Auskünfte | 236 | 227 | **178** |

Alle Wege rechneten die Fälle zu Ende. 16 Prozessneustarts reproduzierten die nächste Wahl, acht Widerrufe den leeren Zustand. Die Diagnose isoliert den Beitrag der 11 bis 12 gebildeten Grenzen. Die Pilotaufgabe war dafür konstruiert. Alle Prüfantworten ergeben null, jede vierte Lernaufgabe hat eine positive Strecke. 160 Prüfungen verwenden zehn sichtbare Werte mehrfach. Eine allgemeine Verbesserung im freien Dialog lässt sich daraus nicht ableiten.

### Vererbung einer Lernpräferenz

[Versuch mit sechs Zahlen](METHOD11BM_RESULTS.md) · [32 Linien](evidence/pt11/learning11bm/method.json)

Ein anderer Schüler erhielt nur sechs relative Gewichte für Lernverfahren aus Fahrten und begann ohne Zähler, Trennwerte oder Beispiele beim Versand. Über je 3.072 neue Aufgaben sparte er bei stabilem Zusammenhang 48 Auskünfte gegenüber dem neutralen Start. Eine feste Teilung war noch einmal 43 günstiger. Bei einmaliger Umkehr kostete die Vererbung 56 zusätzliche Auskünfte, bei regelmäßigem Wechsel 149. Ein globaler Anteil von 95 % kann schon dadurch entstehen, dass anfangs kein anderer Kandidat existiert. Eine solche Präferenz darf kein Nachfolger automatisch übernehmen.

### Review vor der Übergabe

- Zwei Messvektoren erforderten bei der ersten Regel dieselbe Frage, obwohl einmal nur die Achse, einmal nur der Anzeigefehler den Fall sofort klären konnte. Der lokale Modus erkennt jetzt die jeweils einzige mögliche Sofortlösung, fragt danach und verbucht dafür keinen Lernerfolg. Das ist eine programmierte Verbesserung.
- Die erste Speicherprüfung übersah beschädigte Daten, einen ausgetauschten Stand mit gleicher Revisionsnummer und Rückstände nach Widerruf. Drei von acht gezielten Tests scheiterten zunächst. Inhaltsprüfung, Transaktion, Rücklesen und SQLite-Löschmodus behoben die Fehler. Eine simulierte stillschweigend ignorierte Schreiboperation darf keinen Erfolg melden.
- Im ersten Webstart kam `--personal` nur im Kommandozeilenmodus an. Die bestehenden Tests riefen den Konstruktor direkt auf. Der neue [HTTP-Test](../tests/profiles11bm.py) startete vier echte Serverprozesse. Vor der Korrektur waren die Zähler vor Lernen in A, vor Widerruf in B und nach Neustart beider Profile 0/1/0/0. Mit durchgereichtem Profilordner sind sie 0/0/1/0. Eine gelöschte Datei konnte durch einen alten Prozess mit zu weiten Rechten wieder entstehen. Zwei weitere Tests scheiterten. Jetzt prüft jedes Öffnen die Datei und SQLite darf sie nicht anlegen. Alle zehn [Speicherprüfungen](../tests/test_guard11bm.py) und der Profilwechsel bestanden.
- Eine gültige Korrektur setzt derzeit die gesamte adaptive Übung dieses Profils zurück. Nur die betroffenen Erfahrungen zu entziehen erfordert noch einen getrennt geprüften Mechanismus. [Lokale Daten, Grenzen und Wiederherstellung](COURSE11BM.md#weboberfläche-und-daten).

## 2 · Übernahme ohne neuen Beispielunterricht

[Sensorvergleich](SENSOR11BM_RESULTS.md) · [Sprach- und Rechengewichte](COMPACT11BM_RESULTS.md) · [Pocket](POCKET11BM.md)

| Übernommene Komponente | Ergebnis nach Übernahme | Verlust oder Grenze |
|---|---|---|
| Zwei vorhandene Ziffernnetze | 31.142 statt 473.376 Parameterbytes auf Platte. 7.798/8.000 Bilder und 432/500 Töne richtig | Ursprünglich 7.833 und 433. Entpackt wird dicht in FP32 gerechnet. Gleiche Architektur und bekannte Ein-/Ausgänge. |
| 50 mögliche Textzuordnungen und zwölf Physikfunktionen | 472 Entscheidungen und 13.260 Funktionswerte wie im Ursprung. 2.557 verschiedene Gewichtsrichtungen aus 6.744 Zeilen | Auch Fehler bleiben erhalten. Nur 36/50 neue Erstwahlen richtig. Ein fachfremdes Kreuzprodukt akzeptiert der Leser als Skalarprodukt. |
| Gemeinsamer Export | 174.119 Modellbytes plus 15.007 Byte Python-Code. Separater Start mit nur diesen vier Dateien, Interpreter und NumPy | Der dichte, ebenfalls komprimierte Vergleich für den Sprach- und Rechenteil ist auf Platte 136 Byte kleiner. Der Vorteil der Teilung liegt in den aktiven Zeilen. |

Die Konvertierung dieser bereits trainierten Gewichte benötigte keine neuen Lehrtexte. Sie setzt Vortraining und eine bekannte Schnittstelle voraus. Die Textroute ist ausschließlich ein Vorschlag. Eine Rechnung verlangt eine explizite Wahl des Physikplatzes. Die Bild- und Toneingänge benötigen vorbereitete Merkmale.

## 3 · Weiterlernen nach Entfernung des Spenders

[Einzelprobe](CROSSMODAL11BM_RESULTS.md) · [Sechs Stimmen](VOICES11BM_RESULTS.md) · [Prüfung der Paarung](PAIRGUARD11BM_RESULTS.md) · [Teilweise Störung](PARTIAL11BM_PLAN.md)

Bei einer einzelnen Stimme stieg der Hörer mit passenden Bildern von 177 auf 194–196 von 200 Treffern. Er verlor vier frühere Treffer auf vertrauten Stimmen. Erlaubt waren zwei. Die nachträglich bessere Halbierung war Anlass für den nächsten Versuch.

Sechs neu trainierte Spender ließen je eine Stimme komplett aus. Jeder erhielt 1.750 beschriftete Töne der anderen Stimmen über 20 Epochen. Der jeweilige 4-Bit-Schüler durfte mit seinem eigenen Bildleser für 200 Tonbeispiele Lernziele erzeugen. Die ursprünglichen Spendergewichte standen dafür nicht mehr zur Verfügung. 100 weitere Bild-Ton-Paare und 250 vertraute Töne ohne Etiketten dienten der Wahl zwischen Stillstand und vier Schrittweiten. Verändert wurden die 810 Parameter des Hörausgangs. Die endgültige Prüfung verwendete getrennte Aufnahmen.

| Verfahren | Neue Stimme, Summe von 1.200 | Bekannte Stimmen, Summe von 3.000 | Davon zuvor richtige Treffer verloren |
|---|---:|---:|---:|
| Übernahme ohne Änderung | 928 | 2.934 | 0 |
| Nur Tonziele, 300 Fälle | 929 | 2.934 | 2 |
| Voller Schritt, 300 Paare | 1.127 | 2.910 | 40 |
| Halber Schritt, 200 Paare | 1.043 | 2.932 | 12 |
| Eigene Wahl, 200 plus 100 Paare | **1.020** | **2.933** | **9** |

Die eigene Wahl verbesserte fünf Stimmen und ließ eine unverändert. Sie gewann auf vertrauten Stimmen acht zuvor falsche Antworten. Der Nettoverlust von eins verdeckt neun verlorene richtige Antworten. Der halbe Schritt auf 200 Paaren erfüllt ebenfalls die einfache Lernhürde. Alle 114 isolierten Neustarts je Lauf lieferten identische Wahrscheinlichkeiten. Der übernommene Hörer mit neuem Ausgang umfasst 23.116 Byte. Er benötigt danach keine Bilder oder Lerndaten mehr.

**Wo die Information herkommt.** Die Paarung nutzt wahre Ziffern, um passende Bilder und Töne künstlich zusammenzustellen. Sie liefert dadurch einen Teil der Lösung. Bei der Auswahl sieht der Schüler keine Tonetiketten. Die sechs Prüfungen teilen Aufnahmen, die früheren Studien nutzten dasselbe Material. Ein Versuch mit natürlich gemeinsam beobachteten Bildern und Tönen bleibt offen.

**Eine echte Schwachstelle.** Vor der neuen Widerspruchsprüfung blieben bei 270 vollständigen Vertauschungen zweier Ziffern 58 Gewichtsänderungen übrig. In 34 gingen richtige Antworten in der betroffenen Zweiergruppe der neuen Stimme verloren. Der neue Filter blockierte alle 270 Störungen und behielt alle fünf sauberen Änderungen. Bei ungeraden Aufnahmeindizes blieben 46 von 270 Änderungen, 14 mit Verlusten in der betroffenen Gruppe. [Einzelwerte](evidence/pt11/learning11bm/odd.json).

**Eine verworfene Optimierung.** Bei 6, 18 oder 30 falschen Paaren unter 300 sank die Nettozahl richtiger Antworten in den zwei betroffenen neuen Klassen in 3, 9 bzw. 6 von je 270 Prüfungen unter den Ausgangsstand. Wenn der Schüler bei hohen eigenen Tonwerten widersprechende Bildauskünfte ignorierte, stiegen diese Zahlen auf 4, 12 und 7. Trotz 108 statt 92 Nettogewinnen auf sauberem Material verlor er dort zwölf statt neun alte Treffer. Das [vorgegebene Ziel](PARTIAL11BM_PLAN.md) ist verfehlt. [Alle 1.632 Zeilen](evidence/pt11/learning11bm/partial.json) enthalten beide Verfahren einschließlich der sechs sauberen Läufe pro Verfahren. Eine Mischung muss im Zweifel eine Gegenfrage auslösen.

## 4 · Sprachwissen aus Qwen3-Embedding-4B

Die festgehaltene Version des öffentlichen Encoders rechnet lokal auf dem GitHub-Runner. Der Schüler arbeitet nach dem Export ohne Spender. Die Aufgabe ist Zuordnung zu deutschen Begriffen, kein generatives Gespräch.

| Vorab definierte Aufgabe | Übertragene Darstellung | Ergebnis |
|---|---|---|
| [40 Begriffe, 120 Fremdwörter](PT11BM_PLAN.md) | 151.665 Tokenzeilen auf 256 Richtungen und vier Bit, mit Tokenizer 30.836.195 Byte | 42 richtig, ursprüngliche Eingabetabelle 49, Schreibweise 57, alter AZ-Auszug 30, voller Encoder 76. Ziel verfehlt. |
| [48 andere Begriffe](DICTIONARY11BM_PLAN.md) | 192 ungepaarte bekannte Wortformen nach 655 verarbeiteten Token. 23.696 Byte, zusätzlich 49.152 Byte aktive Begriffsgewichte plus Arbeitskopien | 53/144, dieselben 53 Treffer wie beim großen Encoder. Schreibweise 27. Alle 36 unbekannten Wortformen abgewiesen. |
| [Weitere 48 Begriffe](ALIGN11BM_PLAN.md) | Sprachweise Mittelwerte entfernen, dann dieselbe Kodierung. 23.792 Byte | 65 → 76 von 144. Verzerrte Teilliste 73, voller Encoder mit derselben Behandlung 77. 74 seiner 77 richtigen Fälle blieben richtig. |
| Gleiche dritte Liste mit einheitlichem Arbeitsauftrag | 4.051 statt 646 verarbeitete Token. Ohne zusätzliche sprachweise Angleichung 23.636 Byte | **118/144** gegenüber 117 beim großen Encoder. 143 der 144 Entscheidungen stimmten überein. Mit Angleichung 116. Der Auftrag half mehr als die zusätzliche Transformation. |

[Direkte Projektion](evidence/pt11/learning11bm/lexical.json) · [Wortschatz](evidence/pt11/learning11bm/dictionary.json) · [Angleichung](evidence/pt11/learning11bm/alignment.json)

Die erste Projektion erhält die vollständige Eingabetabelle in komprimierter Form, die weiteren Schüler kennen beim Aufbau alle verwendeten Wortformen. Der Konverter erhält alphabetisch sortierte Listen ohne paarweise Zuordnungen. Die dritte Liste deckt in allen Sprachen dieselben Begriffe vollständig ab. Auch der Vergleich ohne sprachweise Angleichung zentriert an den deutschen Ankern. Er ist keine Messung des unveränderten Kosinus. Ein zusätzlicher Treffer des Schülers ist kein Nachweis höherer Intelligenz.

Im zweiten Versuch erreichte die programmierte Addition zweier Vektoren 49/504 richtige Kombinationen unter je 1.128 Möglichkeiten. Die Schreibweise erreichte 23, der große Encoder 46. Zwölf selbst gewählte englische Bestätigungen verbesserten die französischen und italienischen Treffer von 36 auf 38 von 96, mit zehn Reparaturen und acht neuen Fehlern. Sechs von 32 Zufallsfolgen erreichten mindestens 38. Der knappe Vorteil rechtfertigt keine automatische Nutzung.

### Kann der Schüler ein Vergleichsverfahren weitergeben?

[Vorabplan](RANK11BM_PLAN.md) · [Unabhängige neue Liste](../tests/novel11bm.json) · [Gewichte und alle Entscheidungen](evidence/pt11/learning11bm/ranking.json) · [Isolierter Prüflauf](https://github.com/Griggelor/VibeWeights/actions/runs/52004620766)

Zwei Schüler erhielten unabhängig aufgebaute Tabellen aus je 228 Wortformen. Der erste lernte aus 180 bestätigten Entscheidungen neun Koeffizienten für Ähnlichkeit, Abstand zu Konkurrenten, Übereinstimmung in der Gegenrichtung, Schreibweise und Enthaltung. 72 Byte Zahlen, 108 Byte mit Kennung und Prüfsumme. Nur diese Regel ging vom ersten zum zweiten Schüler über. Der zweite benötigte seinen eigenen Wortschatz von 27.890 Byte, die Laufzeit und Arbeitsspeicher für alle Vergleiche. Der Aufbau beider Tabellen mit dem 4B-Encoder kostete 4.813 und 4.782 verarbeitete Token. Die Größenangabe für die Regel darf daher nicht als Kosten des Wissens missverstanden werden.

Beim zweiten Schüler fehlten 12 der 60 deutschen Anker. Jede Fremdsprache enthielt alle 60 Wörter. Ein Wort außerhalb des Wortschatzes lässt sich einfach erkennen. Hier musste der Schüler bei 36 **bekannten** Wortformen erkennen, dass die passende deutsche Entsprechung fehlt. Weder die alphabetische Reihenfolge noch die Nummer der richtigen Lösung gelangten als Lernsignal zum Empfänger. Der isolierte Prozess erhielt nur seine eigene Tabelle, die neun Zahlen und Laufzeitcode. Die französischen und italienischen Fälle dienten anschließend als getrennte Kontrolle der lokalen englischen Rückmeldungen.

| Verfahren | Gesamt richtig / 180 | Zuordnung richtig / 144 | Lücke richtig / 36 | Unnötig abgelehnt | Falsch zugeordnet |
|---|---:|---:|---:|---:|---:|
| Pflichtwahl | 120 | 120 | 0 | 0 | 60 |
| Gelernte einfache Schwelle | 137 | 108 | 29 | 30 | 13 |
| Wahl nur bei gegenseitiger Erstwahl | 148 | 116 | 32 | 26 | 6 |
| Neun übernommene Koeffizienten | **153** | 124 | 29 | 15 | 12 |
| Ohne Schreibweise neu gelernt | **156** | 124 | 32 | 15 | 9 |
| Nur Schreibweise | 54 | 21 | 33 | 117 | 9 |
| Vertauschte Lernziele | 36 | 0 | 36 | 144 | 0 |

Die Hauptregel erreichte das vorab gesetzte Ziel exakt. Gegenüber der gegenseitigen Wahl gewann sie zehn Entscheidungen und verlor fünf. **Für automatische Antworten ist das ein schlechter Tausch, sobald ein falscher Vorschlag mehr als 11/6 einer unnötigen Ablehnung kostet.** Dann überwiegen sechs zusätzliche Fehlzuordnungen die elf vermiedenen Ablehnungen. Die Rechenannahme ist ein einheitlicher Preis für alle Fehlzuordnungen. Die einfache Regel ist eine starke Kontrolle. Die bessere Variante ohne Schreibweise muss mit unabhängigem Wortmaterial bestätigt werden.

Nachträgliche Gegenprobe aus den gespeicherten Vorhersagen. Nur wenn semantische Variante und gegenseitige Wahl denselben Begriff vorschlagen, kommt ein Vorschlag zustande. Das ergibt 149 richtige Entscheidungen, 28 unnötige Ablehnungen und drei Fehlzuordnungen. Dieses Verfahren war vor der Wertung nicht festgelegt. Es eignet sich als Vergleich für die nächste Runde.

Die lokale Korrektur eines gezielt falschen Beispiels und der Widerruf stellten die Ausgangsantworten und Gewichte wieder her. Nach zwölf selbst gewählten englischen Bestätigungen sank die Zahl richtiger französischer und italienischer Entscheidungen von 97 auf 96 von 120. Fünf Reparaturen, sechs neue Fehler. Die 32 Zufallsfolgen erreichten im Mittel 95,47. **Die Regel ließ sich weitergeben. Der Schüler verbesserte sie durch seine anschließenden Fragen nicht verlässlich.**

## 5 · Prüfung und nächste Entscheidung

[Nachweis mit Dateikennungen](evidence/pt11/learning11bm/verification.json) · [GitHub-Regression](https://github.com/Griggelor/VibeWeights/actions/runs/52005036590) · [Direkte Übernahme](https://github.com/Griggelor/VibeWeights/actions/runs/52002178300) · [Worttabelle](https://github.com/Griggelor/VibeWeights/actions/runs/52002896695) · [Kontext und Angleichung](https://github.com/Griggelor/VibeWeights/actions/runs/52003493147)

Lokal 58 neue Tests, 196 Tests im verfügbaren Ausschnitt einschließlich dieser 58. Auf GitHub 1.172 PT11-Tests und im getrennten Studioauftrag sieben Review- und drei Abstammungstests, Profilwechsel, Browserpfade, Neustarts und Wiederholung der vollständigen Vertauschungen. Keine Auslassung in der PT11-Regression. Keine allgemeine Aussage über die übrigen Testfamilien, Strix Halo oder ein Windows-Paket. Die Forschungsziele werden getrennt von technisch erfolgreichen Läufen bewertet.

Als Nächstes sollen Rückfragen gezielt die Kosten einer falschen Übernahme verringern. Dafür neue Wortschätze mit unterschiedlichen Lückenquoten und unabhängig erhobene Bild-Ton-Paare verwenden. Erst nach wiederholten Fachwechseln, Rücknahme und Vergleich mit einfachen Alternativen im selben fortgesetzten Schüler über eine gemeinsame Aktivierung entscheiden. [Roadmap](ACTIVE_ROADMAP.md) · [Offene Arbeiten](BACKLOG.md)
