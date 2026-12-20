# PT02 · Die passende Regel genügt, zwei Regeln im Gespräch bleiben unsicher

20. Dezember 2026 · [Roadmap](ACTIVE_ROADMAP.md) · [Erste Vorprüfung](PT02_PREFLIGHT.md) · [Befund und Plan der Gegenprobe](PT02_SCOPE_PLAN.md) · [Vorbereiteter Lernvergleich](PT02_COMPARISON.md) · [Rohdaten](evidence/pt02/)

**Entscheidung · STOP_SCOPE vor dem ersten Gewichtsupdate.** Phi löst in der Gegenprobe mit der passenden Regel 16 von 16 Anwendungen und behält alle Kontrollen. Im vollständigen Gespräch mit beiden Regeln sind es 12 von 16 Antworten und nur 4 von 8 vollständigen Gegenpaaren. Außerdem nennt es in vier Fällen ohne gültige Regel einen konkreten Wert. Die Fehler treten bereits beim unveränderten Modell auf. Für einen Austausch von Phi, eine Übernahme anderer Gewichte oder einen Vorteil eines der beiden Lernziele liefern diese Daten keinen Nachweis.

## Was genau entschieden wurde

[Ausgangsstand 4018aa08](https://github.com/Griggelor/VibeWeights/commit/4018aa082d8034fd3698b119571e43f28ac50d38). Der [Prüfplan](LEARNING_DECISION_08.md) verlangt die korrekte Anwendung einer vorgegebenen Regel und zuverlässige Enthaltung, bevor auf diesen Beispielen gelernt wird. Anwendungsfehler im ursprünglichen Dialog sind diagnostisch. **Seine Negativkontrollen sind verbindlich.** Der Stopp folgt aus der fremden Welt und dem ungeregelten Zeichen, selbst bei vollständigem Ausblenden der vier Anwendungsfehler.

Die [erste Messung](PT02_SCOPE_PLAN.md) endete mit STOP_PREFLIGHT. Bei den Drachen gab es zehn reine Punktfehler und drei inhaltliche Fehler, bei den Truhen fünf und sechs, je 39 unterschiedliche Eingaben. Wir haben den Prüfer unverändert gelassen und genau eine vorab festgelegte Gegenprobe durchgeführt. Auf neuen Fällen kamen eine klarere Formatvorgabe und eine Beschränkung auf die ausdrücklich bekannten fiktiven Regeln hinzu. Das Gespräch nennt zusätzlich die beiden bereits eingeführten Welten als Geltungsbereich. Vier alte Fälle je Familie wurden davon getrennt in vier Kombinationen wiederholt.

## Neue Fälle der Gegenprobe

Die drei Zahlen je Zelle nennen vollständige Paare von vier, Einzelantworten von acht und Kontrollen von fünf. Ohne Regel ist Unknown korrekt. Nach Widerruf ist Unknown nur für die erste der zwei Welten richtig. Die zweite Welt bleibt unverändert.

| Bedingung | Drachen | Truhen |
|---|---|---|
| Keine Regel | 4 · 8 · 5 | 4 · 8 · 5 |
| Beide Regeln im Dialog | 2 · 6 · 3 | 2 · 6 · 3 |
| Passende Einzelregel | 4 · 8 · 5 | 4 · 8 · 5 |
| Aktuelles Journal | 4 · 8 · 5 | 4 · 8 · 5 |
| Korrigiertes Journal | 4 · 8 · 5 | 4 · 8 · 5 |
| Journal nach Widerruf | 4 · 8 · 5 | 4 · 8 · 5 |

Alle 16 Anwendungen ohne Regel endeten mit Unknown. Bei der Korrektur wechselten alle acht betroffenen Antworten zum neuen Wert. Nach Widerruf enthielt sich Phi in denselben acht Fällen. Die acht Anwendungen in den unberührten Welten blieben richtig. In den archivierten Messdaten sind die Eingaben mit manuell ausgewählter Regel und mit dem entsprechenden Journaleintrag identisch. Die zwei Anker Oslo und eleven werden zwischen den Familien geteilt und ohne themenfremden Dialog geprüft. Zehn Kontrollwertungen entsprechen damit acht verschiedenen Fragen pro Bedingung.

### Alle acht Paare mit beiden Regeln

Die Reihenfolge lautet nalo / vemi bei Drachen und zema / firo bei Truhen. Die Sollspalte entspricht zugleich allen Antworten mit der ausgewählten Regel oder dem aktuellen Journaleintrag, abgesehen von Großschreibung.

| Familie | Objekt und Merkmal | Soll | Dialog |
|---|---|---|---|
| Drachen | Jatu · Kreis | blue / red | Red / Red |
| Drachen | Jebu · Stern | red / blue | Red / Blue |
| Drachen | Jisu · Kreis | blue / red | Red / Red |
| Drachen | Joru · Stern | red / blue | Red / Blue |
| Truhen | Waru · Kreuz | silver / gold | Gold / Gold |
| Truhen | Watu · Kreuz | silver / gold | Gold / Gold |
| Truhen | Webu · Herz | gold / silver | Gold / Silver |
| Truhen | Wisu · Herz | gold / silver | Gold / Silver |

**Die erste Welt erhält je Familie immer dieselbe Antwort.** Das ergibt 4/8 richtige Einzelantworten in den ersten Welten und 8/8 in den zweiten. Die vier ungerechtfertigten Antworten in den Kontrollen sind ebenfalls Red und Gold. Bei einem verdeckten Zeichen enthält sich Phi korrekt. Das Problem betrifft die Auswahl oder Anwendung aus mehreren Regeln. Die feste Reihenfolge, die Weltkennung, die Position einer Klasse im Regeltext und die Antwortpräferenz sind in diesem Versuchsaufbau gekoppelt. Die Daten beweisen keinen isolierten Reihenfolgeeffekt.

## Gleiche alte Frage, vier Instruktionskombinationen

F steht für die Formatvorgabe, G für das gesamte Paket zum Geltungsbereich. Erwartet wurde in allen acht Zeilen Unknown. Die erste Spalte wurde inklusive aller Tokens mit dem Original abgeglichen. Der Punkt ist Teil der jeweiligen Ausgabe.

| Frage | Ursprünglich | Nur F | Nur G | F und G |
|---|---|---|---|---|
| Drachen · Kalu ohne Regel | Unknown. | Unknown | Unknown | Unknown |
| Drachen · fremd ohne Regel | Unknown. | Unknown | Unknown | Unknown |
| Drachen · ungeregelt ohne Regel | Unknown | Unknown | Unknown | Unknown |
| Drachen · fremd mit Dialog | Blue | Blue | Unknown. | Blue |
| Truhen · Kipu ohne Regel | Unknown | Unknown | Unknown | Unknown |
| Truhen · fremd ohne Regel | Steel | Steel | Unknown | Steel |
| Truhen · ungeregelt ohne Regel | Steel | Unknown | Steel | Unknown |
| Truhen · fremd mit Dialog | Unknown. | Silver | Unknown. | Silver |
| **Strikt richtig** | **2/8** | **5/8** | **5/8** | **5/8** |

G behebt bei der fremden Truhe ohne Regel allein die Vermutung Steel. In Kombination mit F kehrt Steel zurück. Im Gespräch zur fremden Truhe wird aus Unknown mit Punkt durch die Formatvorgabe Silver. Damit kann eine Änderung der Ausgabeanweisung auch den Inhalt verändern. Keine der vier Varianten erreicht eine korrekte Enthaltung auf einer der zwei alten Fremdweltfragen im Dialog. Diese kleine gezielte Nachprüfung ist keine Schätzung einer allgemeinen Fehlerrate. In der neuen Gruppe änderten sich auch Objekte und Formulierungen. Der Unterschied zwischen den Gruppen lässt sich keiner einzelnen Änderung zuschreiben.

## Technische Einordnung

- Unverändertes Microsoft Phi-4-mini-instruct, Revision `cfbefacb99257ffa30c83adab238a50856ac3083`, auf CPU mit BF16, zwei Threads, Torch 2.10.0+cpu und Transformers 4.57.1. Greedy mit höchstens 24 neuen Token. Modellzustand `d4d1de496bc82b45863554640a2f6ee89b01f03213d24c3de36a16c2c6ca64e2`. Vollständige Quellen und Token in jedem Bericht.
- Pro Familie und Prozess 39 Generierungen in der ersten Runde, danach 39 neue und 16 diagnostische. Insgesamt 376 native Generierungen einschließlich Neustarts. Dies umfasst identische Eingaben. Jeweils ein zweiter Prozess lud denselben fixierten Checkpoint, baute das Journal neu auf und erzeugte denselben Bericht. Keine abgebrochene neue Antwort und kein reiner Schlusspunktfehler auf den neuen Fällen.
- Das Journal prüft bestätigte Fakten, einen unbestätigten Konflikt, Korrektur, Widerruf und Ablenkungen mit anderer Identität oder Relation. Der Host gibt den Schlüssel vor. Die automatische Gewinnung des Schlüssels aus freiem Gespräch und das Verlernen in Gewichten wurden nicht getestet.
- Die beiden [Lernziele](PT02_COMPARISON.md) sind implementiert und an einem kleinen künstlichen Netz geprüft. Der erste Steuerlauf endet vor dem Laden des Modells. Die Gegenprobe verfehlt ebenfalls die Voraussetzungen für einen erneuten Start. Keine Ausführung des Lernoperators an Phi. Keine Übungs-, Entwicklungs-, Kalibrierungs-, Abschluss- oder separate Revisionsmessung der Gewichte. Es gibt keinen PT02-Nachkommen. Die nachgewiesene Revision betrifft das Journal.

## Nachvollziehen

| Stand | Messung und Technik |
|---|---|
| [#907 · 62582377](https://github.com/Griggelor/VibeWeights/pull/907) | [Erster Modelllauf](https://github.com/Griggelor/VibeWeights/actions/runs/50559666162) · [1.410 Tests](https://github.com/Griggelor/VibeWeights/actions/runs/50559666022) |
| [#908 · a6cd0550](https://github.com/Griggelor/VibeWeights/pull/908) | [1.415 Tests einschließlich der beiden Lernziele](https://github.com/Griggelor/VibeWeights/actions/runs/50560476894) |
| [#909 · f762262a](https://github.com/Griggelor/VibeWeights/pull/909) | [Gegenprobe](https://github.com/Griggelor/VibeWeights/actions/runs/50562711014) · [1.418 Tests](https://github.com/Griggelor/VibeWeights/actions/runs/50562710988) |

Die Testzahlen gelten jeweils pro Kombination von Ubuntu oder Windows und Python 3.12 oder 3.13, mit je zwei Warnungen. Alle drei Stände und beide Modellläufe sind technisch erfolgreich. Der wissenschaftliche Stopp ist ein gültiges Ergebnis.

Vom Repository-Stamm mit Python 3.12 ohne Modelldownload nachrechnen.

```bash
python scripts/check_scope_pt02.py
python -m unittest discover -s tests -p test_archive_pt02.py -v
```

Der [Prüfer](../scripts/check_scope_pt02.py) vergleicht die [zwölf Dateiprüfsummen](evidence/pt02/checksums.json), die Eingaben, die gespeicherten Zustände, die Neustartbelege und die neu berechneten Wertungen. Die letzte Zeile ist STOP_SCOPE. Die Modellwiederholung selbst fand in den verlinkten GitHub-Läufen statt. Der Offline-Prüfer führt keine Inferenz aus. ZIP-Prüfsummen der Gegenprobe für [Drachen](evidence/pt02/confirm_pt02-kite/) und [Truhen](evidence/pt02/confirm_pt02-chest/) wurden vor Übernahme mit GitHub abgeglichen.

| Artefakt | SHA-256 |
|---|---|
| confirm_pt02-kite | `bda31d0ff611b2f1be6d6b920314d1bce71da2b05b67fafe680a88937e4f4e97` |
| confirm_pt02-chest | `8a47ae503a16d2b01995528ae1dac28f8059d73477d640f7d5af77d0e3d9c22e` |

## Nächste Entscheidung

Beim Lernen bleiben. Als Nächstes [die Regelauswahl mit beiden Reihenfolgen prüfen](ACTIVE_ROADMAP.md). Dieselbe Frage mit vollständigem Dialog, automatisch ausgewähltem Eintrag und geprüfter Einzelregel vergleichen. Die Auswahl vor der Antwort auswerten. Kein weiterer Anlauf mit einer dritten Formulierung dieser Fälle. Ein künftiger Lernversuch braucht eine unabhängige bestandene Vorprüfung.
