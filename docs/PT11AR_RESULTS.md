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
