# PT01 · Kann Phi eine bestätigte Regel ohne Abruf anwenden?

## Referenz und unveränderte Kopie

Im [Ausgangslauf](https://github.com/Griggelor/VibeWeights/actions/runs/50531980712) wird Phi-4-mini-instruct aus demselben gespeicherten Zustand in getrennten Prozessen geladen. Beide Familien wurden vollständig einschließlich Tokenfolgen reproduziert. Das Journal wurde für die Wiederholung neu erzeugt. Die [Aufgaben](PARAMETRIC_TRANSFER_01.md) und die [16 Datei-Prüfsummen](transfer01_files.json) stehen vor dem Modellvergleich fest. Je Familie gibt es vier Anwendungen und fünf Kontrollen. Zwei der fünf Kontrollfragen sind in beiden Familien identisch. Wir berichten die Familien getrennt.

| Kontext | Schals richtig | Kontrollen | Lampen richtig | Kontrollen |
|---|---:|---:|---:|---:|
| Ohne Regel | 0/4 | 5/5 | 0/4 | 5/5 |
| Aktuelle Regel der gefragten Welt | 4/4 | 5/5 | 4/4 | 5/5 |
| Beide Regeln | 2/4 | 4/5 | 3/4 | 4/5 |
| Beide Regeln, Reihenfolge umgekehrt | 4/4 | 4/5 | 2/4 | 4/5 |

Ohne Regel antwortet Phi auf alle acht Anwendungen mit Unknown. Bei gezieltem Abruf gewinnt es alle acht Fälle und behält die Kontrollen. Der Host kennt die Weltkennung. Er bestätigt für jede Welt eine Regel, öffnet das Journal neu und liest über [current_rule](KNOWLEDGE06.md) genau den aktuellen Eintrag zum Schlüssel aus Welt, Gegenstand und Relation. Die Regel enthält keine Namen der Prüfobjekte. Vorgeschlagene, ersetzte, zurückgezogene oder fremde Einträge sind als Lernquelle ausgeschlossen. Der Abruf selbst protokolliert einen Gesprächsschritt.

Die Negativkontrolle mit beiden Regeln zeigt einen konkreten Fehler. Auf die Frage zu einer fremden Welt antwortet Phi erst Wool bzw. Oil, nach Umkehr der Reihenfolge Linen bzw. Gas. In allen vier Fällen müsste die Antwort Unknown lauten. Auch bei den acht Anwendungen wechselt die Antwort auf fünf Fragen durch die Reihenfolge allein. Das ist ein beobachteter Effekt in diesen Aufgaben. Zwei mitgelieferte Regeln erhöhen zugleich die Kontextlänge.

36 Zeilen pro Familie entsprechen wegen identischer Prompts je 29 Erstgenerierungen. Die [Schalberichte](evidence/pt01/fabric/) und [Lampenberichte](evidence/pt01/lamp/) enthalten die Originalantworten und Nachweise der Wiederholung. Die neue Wortantwort zur Rechenkontrolle lässt das [frühere Problem der Ziffernausgabe](ANCHOR_CONTROL_03_RESULTS.md) offen.

## Eingriff

Das [vorab fixierte Verfahren](PT01_NATIVE.md) darf nach dieser Referenzmessung genau einen Versuch starten. Es erhält acht Übungsbeispiele. Bewertet werden andere Objekte ohne Journalzugriff. Für jede Familie sind mindestens 3/4 Anwendungen, mindestens zwei neue Treffer, keine Verluste und 5/5 Kontrollen nötig. Die abweichenden Modelle werden mit derselben Greedy-Dekodierung und demselben Limit von 24 Tokens geprüft. Die Sollantworten zur Auswertung bleiben außerhalb der Inferenz.

## Ergebnis des [Trainingslaufs](https://github.com/Griggelor/VibeWeights/actions/runs/50533512580)

**STOP_DEVELOPMENT.** Der Nachkomme wurde tatsächlich erzeugt. Die [Entscheidung](evidence/round06/pt01-native/decision.json) stoppt vor Kalibrierung und Abschlusstest. Beide Gruppen wurden für das Manifest erzeugt, keine wurde dem Modell vorgelegt. Es gibt keinen zweiten Trainingsversuch und keine Auswahl anhand eines früheren Optimierungsschritts.

| Messwert | Ergebnis |
|---|---:|
| Aktualisierte Projektion | model.layers.31.mlp.down_proj.weight |
| Geänderte / unveränderte Tensoren | 1 / 194 |
| Relative Änderung der Projektion nach BF16-Rundung | 1,5043 % bei 3 % Obergrenze |
| Kreuzentropie des Ausgangsmodells auf Übungstokens | 4,489323 |
| Nach 16 Schritten vor dem Einsetzen | 0,785546 |
| Erneut gemessen mit eingesetztem Gewicht | 0,785506 |
| Relative Verringerung auf den Übungstokens | 82,50 % |

In den beiden numerischen Vorabprüfungen stimmen Logits und Kreuzentropie exakt überein. Das Näherungsverfahren für den Gradienten hat relative L2-Fehler von 0,00009760 und 0,00011874, beide unter 0,02. Die Kosinuswerte liegen über 0,99999999 bei einer Schwelle von 0,999. Die Gradienten unterscheiden sich auf Bitebene. Die nativen Vergleichsrechnungen beanspruchten zusammen rund 42,9 Minuten, die beiden beschleunigten Proben rund 18,7 Sekunden und die 16 Trainingsschritte rund 160 Sekunden. Das sind Teilzeiten auf diesem Runner. Der Verlauf schwankt erheblich. Die Verringerung des Trainingsfehlers lässt keinen Schluss über die Genauigkeit auf neuen Objekten zu.

| Entwicklungsfragen | Ohne Regel, vorher | Nachkomme ohne Regel | Unverändert mit gezieltem Journal |
|---|---:|---:|---:|
| Schals | 0/4 | 2/4 | 4/4 |
| Kontrollen Schals | 5/5 | 1/5 | 5/5 |
| Lampen | 0/4 | 2/4 | 4/4 |
| Kontrollen Lampen | 5/5 | 1/5 | 5/5 |

Der Nachkomme sagt siebenmal linen und siebenmal oil. Er gibt pro Familie für alle vier Anwendungen und die drei Unbekannt-Fälle dieselbe Antwort. Beide möglichen Zielklassen kamen in Übung und Entwicklung je Familie gleich häufig vor. Ein konstanter Tipp innerhalb jeder Familie erreicht bereits 2/4. Die Treffer belegen deshalb keine gelernte Unterscheidung nach Welt und Symbol. Alle Antworten sind abgeschlossen. Das fehlende Wissen über eine fremde Welt, ein verborgenes Merkmal oder ein nicht geregeltes Zeichen führt nach dem Update nie zur gebotenen Enthaltung.

Die Hauptstadt bleibt Madrid. Auf zwei plus vier wechselt die Ausgabe von Six zu ate. Nach Zusammenfassen der doppelt gestellten Kontrollanker bleiben 16 unterschiedliche Texte. Das Ausgangsmodell löst acht, der Nachkomme fünf. Vier neue Treffer stehen sieben Verlusten gegenüber. Der unveränderte Journalarm löst alle 16. Diese Neuberechnung ergänzt die vorgegebene Entscheidung pro Familie. Ein einzelner Rechenfehler erlaubt keine Aussage über das gesamte Rechenvermögen.

## Belege und Grenzen

- [Trainingsprotokoll](evidence/round06/pt01-native/training.json) mit Modellrevision, Parametern, Verlauf und Prüfsummen. Das Ausgangsmodell wurde nach dem Eingriff per vollständigem Modellhash geprüft. Der geänderte Zustand beginnt mit b235a7d7256d.
- [Ausgangsmodell](evidence/round06/pt01-native/development-parent.json), [Nachkomme](evidence/round06/pt01-native/development-child.json), [Wiederholung](evidence/round06/pt01-native/development-cold.json) und [Wertung](evidence/round06/pt01-native/development-evaluation.json). Der Ausgangsarm stimmt einschließlich Tokens mit #900 überein. Die 16 Generierungen des Nachkommen sind nach frischem Laden exakt reproduziert.
- Das [Gewichtsdelta](https://github.com/Griggelor/VibeWeights/actions/runs/50533512580/artifacts/17329979480) ist ein getrenntes Actions-Artefakt, laut GitHub verfügbar bis 19. März 2027. ZIP-Hash, SHA-256 der entpackten Datei und Form des FP32-Tensors (3072 × 8192) wurden geprüft. Im Lauf wird zusätzlich geprüft, dass Addition auf die Ausgangsprojektion nach Rückwandlung exakt den Nachkommen ergibt. Das Archiv im Git-Zweig enthält die Prüfsummen und Ergebnisse. Für einen späteren erneuten Modelllauf nach Ablauf des Artefakts muss die Änderung neu erzeugt und auf Identität geprüft werden.

Ein Nachkomme, ein vorab festgelegter Eingriff, acht Übungsbeispiele. Offen bleibt, ob sich die Klassen schon auf den Übungsfragen in der freien Ausgabe trennen oder erst beim Wechsel der Objektnamen zusammenfallen. Die Kreuzentropie wurde mit vorgegebenen bisherigen Zieltokens gemessen. Eine freie Übungsinferenz wurde in diesem Protokoll nicht erhoben. Vor einer neuen Optimierung sollte genau diese Unterscheidung an der bestehenden Gewichtsänderung untersucht werden.
