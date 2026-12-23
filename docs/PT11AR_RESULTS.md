# PT11AR · Was kann der Schüler, wenn Dory geht?

23. Dezember 2026 · [Vorhaben vor der ersten Antwort](https://github.com/Griggelor/VibeWeights/blob/75cc074b1685df76568d78c7e8abf39db4d3dcaa/docs/PT11AR_PLAN.md) · [Durchführung](COURSE11AR.md) · [Messdaten](evidence/pt11/guest11ar/) · [Roadmap](ACTIVE_ROADMAP.md)

**Empfehlung zur Assimilation.** Den Gast als getrennte, abschaltbare Quelle für Vorschläge behalten. Eine Übernahme seiner Gewichte oder eine feste Lehrerrolle wäre durch diese Ergebnisse nicht gedeckt. Aus bestätigten Einzelantworten kann ein lokaler Schüler neue Fälle beantworten. Für die Wahl der Reihenfolge steuerte der Gast in diesem Versuch keinen verwertbaren Beleg bei. Besonders aufschlussreich ist eine vom Schüler selbst priorisierte Gegenprobe.

## 1 · Ein echter Gast mit drei Rechenbudgets

[CPU-Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/51333834613) · [Rohwerte](evidence/pt11/guest11ar/guest.json) · [Laufzeitprotokoll](evidence/pt11/guest11ar/runtime.json)

Dasselbe eingefrorene BF16-Modell erhielt in jeder Einstellung dieselben zwölf englischen Fragen mit jeweils beiden Zuordnungsregeln. Vor jeder Frage wurde der Kontext gelöscht. Vorgegeben war eine Entscheidung zwischen vier Buchstaben. In allen 36 Fällen lag auch das wahrscheinlichste nächste Token des gesamten Vokabulars unter diesen vier. Weitere erzeugte Token oder freie Erklärungen wurden nicht geprüft.

| Schleifen | Effektive Schichten | Einzelregeln | Paare | Zeit für 608 Eingabetoken | Sekunden je Treffer inkl. Fehler |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 52 | 4/8 | 1/4 | 28,40 s | 5,68 |
| 2 | 76 | 4/8 | 0/4 | 41,37 s | 10,34 |
| 4 | 124 | 7/8 | 0/4 | 67,44 s | 9,63 |

Die erste Zählung über die C-Schnittstelle meldete dreimal 52 physische Schichten. Deshalb prüfen wir zusätzlich den Protokolleintrag für die tatsächlich angewandte Überschreibung sowie die effektive Schichtzahl des Modellladers. Dieser weist 14 Eingangsschichten, 24 je Schleife und 14 Ausgangsschichten aus. Der größte gemessene Prozessspeicher liegt bei rund 7,9 GiB. Ein HTTP-504-Fehler beim Modellabruf wurde vor der erfolgreichen Prüfsummenkontrolle automatisch wiederholt.

Die Antworten zeigen eine deutliche Präferenz für C und D. Bei vier Schleifen wählt Dory für die Paare ab A, B, C und D jeweils C, C, C und D. Richtig wären A, B, D und C. Eine einzelne Rohtextvorlage, zwölf Fälle, fest begrenzte Antwortlänge und eine gemeinsame Regelwelt erlauben keine allgemeine Aussage über die Fähigkeiten von Dory. Die Vorlage, die Entscheidung nach nur einem Token und das Modellverhalten bleiben miteinander verknüpft.

## 2 · Der Schüler nach dem Neustart

[Zustände und Vorschläge](evidence/pt11/guest11ar/transfer.json) · [Getrennte Ausführung](../scripts/exam11ar.py)

Ein neuer lokaler Spezialist erhält ausschließlich bestätigte Vorschläge. Der Prüfer kennt die Regeln bereits. Er kann jede Lehrerantwort ablehnen, gibt aber bei einem Fehler die Lösung nicht weiter. Die Form einer Übergangsmatrix, die Verkettung und die beiden möglichen Richtungen sind eingebaut. Gelernt werden die Übergangswahrscheinlichkeiten. Eine Richtungsstimme setzt unterschiedliche, sichere Vorhersagen und eine bestätigte Antwort voraus. Auch der einzige richtige Paarvorschlag bei einer Schleife erfüllt diese Bedingungen nicht.

| Unterricht | Neue Ketten richtig | Falsch | Enthaltung | Nach Korrektur richtig | Nach Widerruf richtig unter 226 entscheidbaren Fällen |
| --- | ---: | ---: | ---: | ---: | ---: |
| Dory mit einer Schleife | 24 | 0 | 456 | 12 | 12 |
| Dory mit zwei Schleifen | 4 | 0 | 476 | 4 | 4 |
| Dory mit vier Schleifen | 99 | 0 | 381 | 59 | 36 |
| Direkte Bestätigung | 480 | 0 | 0 | 480 | 226 |

Der Entzug betrifft 254 weitere Ketten. Bei jeder der vier Linien bleiben alle diese Fragen offen. Auch nach der Korrektur und beim Widerruf gibt es keine falschen Antworten. Alle Ursprungszustände liefern nach der Rückkehr exakt die früheren Ausgaben. Ohne Unterricht und mit durchgehend verschobenen Antworten bleiben sämtliche Fälle offen. Die direkte Kontrolle mit absichtlich umgedrehter Reihenfolge löst 264 Fälle und verfehlt 216.

Entfernt man die Richtungswerte, ergeben sich in jedem Gastzweig exakt gleich viele Treffer. Bei den 99 gelösten Fällen reicht das Wissen aus sieben Übergängen und die Übereinstimmung beider Richtungen. **Es gibt hier keinen Nachweis für eine von Dory übernommene Ausführungsmethode.** Die Texteingabe und Objektnamen werden fest übersetzt. Die 480 Kombinationen sind eine vollständige Auszählung der gewählten Längen, keine 480 unabhängigen Lernversuche. Die direkte Kontrolle belegt außerdem, dass in dieser Umgebung die bestätigende Instanz den Gast vollständig ersetzen kann.

## 3 · Welche Beobachtung fehlte?

[Nachträgliche Diagnose](evidence/pt11/guest11ar/diagnosis.json) · [Berechnung](../scripts/transfer11ar.py)

Die Linie mit vier Schleifen hatte die größte Unsicherheit bei Rot auf D. Die korrekte Antwort ist B. Dory hatte D geliefert. Bei ihrem ersten Vergleich der Ausführungsrichtungen wählte die Linie Start B. Rot gefolgt von Blau ergibt B, die umgekehrte Reihenfolge D. Der Gast schlug C vor, also keine der beiden Prognosen. Damit hatte der Schüler bereits eine Frage gefunden, an der er zwei plausible Methoden unterscheiden konnte.

Wir haben anschließend auf Kopien desselben Zustands die beiden **richtigen Beobachtungen direkt** gegeben. Diese Diagnose war vor der Erhebung nicht als Hauptvergleich festgelegt. Die vier Prüfungen verwenden dieselben Fälle.

| Zusätzliche bestätigte Erfahrung | Treffer von 480 | Falsche Antworten |
| --- | ---: | ---: |
| Keine | 99 | 0 |
| Nur die gewählte Gegenprobe ab B | 195 | 0 |
| Nur Rot auf D | 264 | 0 |
| Beide | 480 | 0 |

Die Gegenprobe beseitigt einen Konflikt über die Reihenfolge. Die Einzelregel schließt eine Wissenslücke. Erst zusammen reichen sie hier für alle Ketten. Die Suche nach Widerspruch und die verfügbaren Methoden sind vorgegeben. Ein echter nächster Test müsste weniger als zwölf Anfragen erlauben, bevor die Reihenfolge der Fragen einen nachweisbaren Vorteil gegenüber einer zufälligen Auswahl erbringen kann.

**Zusatzkontrolle mit genau zwei Rückfragen.** Unter den fünf abgelehnten Gastantworten gibt es zehn mögliche Zweiergruppen. Wir haben alle auf getrennten Kopien geprüft, jeweils Einzelregel vor Paarbeleg. Bei gleichverteiltem Zufall ergeben sich im Mittel 277,8 Treffer. Drei Gruppen erreichen 480. Die Kombination aus größter Unsicherheit und dem ersten trennenden Vergleich gehört dazu. Die Wahl der beiden Fragetypen erfolgte nach Sichtung der Ergebnisse. Der Vergleich motiviert einen zukünftigen Blindversuch und belegt noch keine verallgemeinerbare Überlegenheit der Auswahlstrategie.

## 4 · Kann der Schüler vor einer Bewegung die Methode wechseln?

[Videolauf](https://github.com/Griggelor/VibeWeights/actions/runs/51334108441) · [Teilung](evidence/pt11/guest11ar/data.json) · [Wahl vor der Bewertung](evidence/pt11/guest11ar/choice.json) · [Ergebnisse je Person](evidence/pt11/guest11ar/grade.json)

Vier fortgeführte EPFL-Videolinien sehen dieselben neuen Ausschnitte aus dem KTH-Bestand. 1.521 Fenster von acht Personen dienen dem Training der Methodenwahl, 1.518 von acht weiteren der festen Vergleichswahl. Die Prüfung umfasst 1.719 Fenster aus 216 Aufnahmen von neun anderen Personen. Von jeder Aufnahme liegen alle Ausschnitte auf derselben Seite der Trennung. Aus 32 sichtbaren Bildern ist das Bewegungsraster der nächsten fünf vorherzusagen. Ein kleinerer mittlerer quadratischer Fehler ist besser.

| Linie | Feste Wahl auf Entwicklungsdaten | Fehler fest | Bewegungsschwelle | Gelernte Wahl | Personen mit Vorteil gegenüber beiden |
| --- | --- | ---: | ---: | ---: | ---: |
| 16521 | vier Durchläufe | 0,009057 | 0,007259 | 0,007300 | 4/9 |
| 16522 | direkte Auslese | 0,009598 | 0,007404 | 0,007420 | 3/9 |
| 17521 | früherer Traum | 0,009012 | 0,007365 | 0,007149 | 6/9 |
| 17522 | vier Durchläufe | 0,009149 | 0,007216 | 0,007215 | 4/9 |
| Mittel | | 0,009204 | 0,007311 | 0,007271 | |

Die gelernte Wahl senkt den Fehler gegenüber der festen Wahl um 21,0 % und gewinnt in allen vier Linien. Gegenüber der Bewegungsschwelle beträgt der mittlere Vorsprung 0,55 % bei zwei Siegen in vier Linien. Einer der beiden Unterschiede ist sehr klein. Eine allgemein bessere Methodenwahl ist damit nicht belegt.

**Wann hilft die aufwendigere Entscheidung?** Die Gruppen sind vor dem Zielbild an der Stärke der sichtbaren Bewegung erkennbar. Bei 337 aktiven Prüffenstern gewinnt die gelernte Wahl gegenüber der einfachen Schwelle in allen Linien, im Mittel um 6,93 %. Bei 450 ruhigen Fenstern ist ihr Fehler um 32,46 % höher, ebenfalls mit übereinstimmender Richtung in allen vier Linien. Die einfache Regel schreibt hier immer die letzte Bewegung fort. Unbekannt bleibt, ob die Schüler auch den genauen Beginn einer Bewegung, eine Umkehr oder eine Unterbrechung voraussehen.

Bei insgesamt 6.876 Entscheidungen nutzen die Linien 4.442-mal die letzte Bewegung, 1.050-mal die direkte Auslese, 530-mal den schnellen Pfad, 463-mal vier Durchläufe und 391-mal die frühere Traumkopie. Der Vergleich bezahlt für jeden Fall alle Vorhersagen. Rechenzeit lässt sich daraus noch nicht einsparen. Die vier Linien sind wegen der gemeinsamen Aufnahmen keine unabhängigen Wiederholungen mit neuen Personen.

## 5 · Welcher Lehrer hilft nach weiteren Erfahrungen?

[Lehrerwahl](evidence/pt11/guest11ar/teach.json) · [Fünf getrennte Fortsetzungen](evidence/pt11/guest11ar/dream.json) · [Nachrechnung](evidence/pt11/guest11ar/summary.json)

Die Schätzung der Lehrergüte lernt aus 756 früheren Fällen. Es folgen 382 Übungsfälle und 383 weitere Fälle aus jeweils anderen Personen. Die vier Übungszweige erhalten 120 Aktualisierungen mit je 32 Fällen. Eine fünfte Kopie pausiert. Nach dem Neustart folgen für alle fünf Kopien dieselben 60 Aktualisierungen je Linie. Die Auswertung nutzt jeweils den schnellen eigenen Pfad ohne den Lehrer.

| Lehrer während des ersten Abschnitts | KTH direkt danach | KTH nach weiteren Erfahrungen | Davon aktive Fälle | Alte EPFL-Fälle nach weiteren Erfahrungen |
| --- | ---: | ---: | ---: | ---: |
| Pause | 0,009546 | 0,007054 | 0,022510 | 0,011848 |
| Immer vier Durchläufe | 0,009479 | 0,007008 | 0,022460 | 0,011812 |
| Gelernte Wahl | 0,008196 | 0,006771 | 0,021979 | 0,012134 |
| Zyklisch anderer Anbieter | 0,009043 | 0,006944 | 0,022478 | 0,012093 |
| Echte Beobachtung | 0,007724 | 0,006466 | 0,020112 | 0,012701 |

Der Traum mit gewähltem Lehrer gewinnt auf KTH in allen vier Linien gegen Pause, den festen tiefen Lehrer und den Lehrertausch. Gegenüber Pause bleiben nach weiteren Erfahrungen noch 4,02 % weniger Fehler, unmittelbar danach waren es 14,14 %. Die echte Beobachtung gewinnt auf KTH in allen vier Linien gegen die Lehrerwahl. Sie liefert zusätzliche Zielinformationen.

Auf der früheren EPFL-Prüfung verschlechtert die gewählte Traumkopie nach weiteren Erfahrungen den mittleren Fehler gegenüber der Pause um 2,41 %. Auch die mit echten Beobachtungen trainierte Kopie verliert dort. Der ursprüngliche Spezialist bleibt erhalten. Der neue Zweig eignet sich als Ergänzung, eine globale Ersetzung wäre durch die Messung nicht gerechtfertigt.

## 6 · Schutz und Reichweite

[Vier Schutzläufe](https://github.com/Griggelor/VibeWeights/actions/runs/51335431710) · [Geschützte Zustände](evidence/pt11/guest11ar/core.json) · [Siegel der Videolinien](evidence/pt11/guest11ar/guard.json)

Alle 34.816 Textvergleiche stimmen überein. Die Nachweise für Kern und privaten Zustand entsprechen in allen vier Fällen PT11AQ. Die Videolinien reproduzieren ihre jeweiligen PT11AP- und PT11AQ-Stände vor der Untersuchung und bestätigen die unveränderten Quellen danach. Die zusätzlichen Zustände lassen sich getrennt prüfen oder verwerfen. Der Sprachzweig ist ein neuer kleiner Spezialist. Nur der Videoversuch setzt die vier vorhandenen Lernbiografien fort. Keiner der Versuche genehmigt automatisch eine Verdichtung, ein Überschreiben des Weltbildkerns oder den Übergang zu PT12.

**Nächste Frage für [PT11AS](ACTIVE_ROADMAP.md).** Kann der Schüler bei wenigen zulässigen Fragen selbst entscheiden, wann ihn eine eigene Beobachtung weiterbringt als ein Gast, und bleibt diese Kompetenz in einer anderen Umgebung erhalten?
