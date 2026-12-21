# PT10F–J · Wann reicht das Gelernte für den ersten Schulversuch?

21. Dezember 2026 · [Vorabplan](PT10_FJ_PLAN.md) · [Ergänzung nach dem ersten Quellenfehler](PT10_H_FOLLOWUP.md) · [Entscheidungsprotokoll](evidence/pt10/gate10.json) · [Vorherige Versuche](PT10_RESULTS.md)

**Entscheidung.** Alle 18 Prüfungen für einen kleinen, beaufsichtigten PT11-Versuch bestehen. Die bislang schwächere Aufgabenfolge erreicht im frischen Abschlusstest 90,63 % richtige Endantworten und 90,36 % vollständig richtige Grundlagen. Die Eignung gilt für den festgelegten Versuch mit überprüften Quellen. Zwei übereinstimmende Quellen können denselben Fehler liefern. Ungeprüfter Selbstunterricht bleibt gesperrt. Die Auswertung aktiviert keinen Kurs.

Die 18 Prüfungen betreffen vier übergreifende Nachweise und sieben Bedingungen je Kurs. Frühere Reparatur und Schutz vor unbegründeten Übernahmen, aktuelle Strukturdiagnose und Sprachprobe bilden die vier übergreifenden Nachweise. Je Kurs prüfen wir die gemeinsame 85-%-Hürde für Grundlagen und Endantwort an vier Messpunkten sowie den Erhalt eines ausgesparten Fachs an drei Messpunkten. Die Kriterien gelten je Kurs über alle Starts, sie garantieren keinen Mindestwert für einen einzelnen Lernenden.

## F · Lohnt sich gezielte Nachhilfe?

[Unterrichtslogik](../src/vibeweights/school10.py) · [Versuch](../scripts/trial_remedy10.py) · [Tests](../tests/test_remedy10.py) · [Messdaten mit gepaarten Starts](evidence/pt10/remedy10.json)

Die 16 neuen Starts 211–226 erhalten das Vortraining von PT07 und 24 Runden mit jeweils elf direkten Lernschritten aus PT10. Jeder Stand wird identisch verzweigt. Auf die ersten drei unterrichteten Entscheidungen bauen die zwei bekannten Kurse auf. Im Kurs **Folge** kann jeder einzelne Fehler das Endergebnis umkehren. Bei **Verknüpfung** kann ein Fehler in der ersten Teilentscheidung durch eine andere negative Bedingung unsichtbar bleiben. Deshalb zählt zuerst, wie oft alle drei Einzelergebnisse stimmen. Das vierte Fach bleibt ab Ende des Vortrainings von Unterricht und Diagnose ausgeschlossen.

Jeweils vor vier Nachhilferunden bewertet der Lerner acht frische Kontrollbeispiele je aktivem Fach. Er übt das Fach mit dem höchsten mittleren logarithmischen Verlust in den Runden 1, 2 und 4. In Runde 3 übt er das zweitschwächste Fach. Der nächste Viererblock beginnt mit einer neuen Messung. Beim Wiederöffnen wird der Beleg der letzten Diagnose über die Vorgängerkette geprüft. Eine beschädigte Kette oder ein zu kleines Budget verhindert die Übernahme. Die Wahl fällt in 279 von 384 Runden auf das neue Fach, in 56 auf das erste alte und in 49 auf das zweite alte.

| Verfahren während 24 Runden | Modellarbeit je Start | Alle drei richtig, von 8.192 | Differenz zugunsten der Nachhilfe | Siege der Nachhilfe, von 16 |
| --- | ---: | ---: | ---: | ---: |
| Vor weiterer Übung | 0 | 6.850 | +440 | 14 |
| Fachwechsel | 384 | 7.254 | +36 | 8 |
| Immer das neue Fach | 384 | 7.264 | +26 | 7 |
| Elf direkte Schritte pro Runde | 528 | 7.218 | +72 | 10 |
| Fehlerwahl mit sechs Vorhersagen | 528 | 7.267 | +23 | 9 |
| Gezielte Nachhilfe | 528 | 7.290 | — | — |

Die Nachhilfe verbessert die gemeinsamen Grundlagen von 83,62 % auf 88,99 %. Gegen elf direkte Schritte gewinnt sie zehn Starts bei einem Gleichstand. Gegen die Rotation gewinnt sie acht und verliert acht. Die vorab verlangten mindestens neun Siege gegen **beide** Kontrollen bleiben aus. Rotation bleibt die sparsame Referenz. Die Nachhilfe bleibt der vorab festgelegte Kandidat für die gesonderte Prüfung der absoluten Leistungsgrenzen. Im Vergleich zur Rotation kostet sie 37,5 % mehr Modellarbeit.

Die Gesamtarbeit von 528 Einheiten ergibt sich aus 192 Lernschritten zu je zwei Einheiten und 144 zusätzlichen Vorhersagen. Direkter Unterricht verwendet dieselbe Arbeit für 264 Lernschritte. Alle Verfahren erhalten pro Runde drei Achterblöcke zum Üben und drei zur Kontrolle und erzeugen eine Modellkopie. Der Host prüft das gesamte Angebot. Material, Kopieren, Prüfungen und SQLite sind in diesen Einheiten nicht enthalten. Die [Zeitmessung des ersten GitHub-Laufs](https://github.com/Griggelor/VibeWeights/actions/runs/50771650931/job/156675569194) ergab in Summe rund 74 Sekunden für Vortraining, Grundkurs, Nachhilfe, Folgezweige und Journal aller Starts ohne Abschlussauswertung. Daraus lässt sich keine Hardwarebeschleunigung ableiten.

## I · Was bleibt nach 96 weiteren Unterrichtsrunden erhalten?

Beide Fortsetzungen erhalten 768 Updates in 96 Runden. Im ersten Zweig wechseln zwei alte Fächer mit je 48 Blöcken. Im zweiten Zweig entfallen 36 Blöcke auf jedes alte Fach und 24 auf Wiederholungen des neuen Fachs in jeder vierten Runde. Das verdrängt einen Teil des alten Stoffs. Die beiden Zweige sehen dasselbe Angebot, ihre tatsächlich geübten Beispiele unterscheiden sich. Nach 24 und 96 Runden werden die Journale geschlossen und erneut geladen. Beide Verläufe eines Starts stehen vor der Prüfung fest. Keine Prüfantwort fließt zurück.

| Nachhilfe und verteilte Wiederholung | Folge, alle drei | Folge, Endantwort | Verknüpfung, alle drei | Verknüpfung, Endantwort |
| --- | ---: | ---: | ---: | ---: |
| Vor Nachhilfe | 84,55 % | 85,18 % | 82,69 % | 90,36 % |
| Nach Nachhilfe | 89,38 % | 89,79 % | 88,60 % | 93,46 % |
| Weitere 24 Runden | 89,06 % | 89,58 % | 88,35 % | 93,24 % |
| Weitere 96 Runden | 91,14 % | 91,33 % | 90,45 % | 94,78 % |
| 96 Runden, neue Aufgaben | 90,36 % | 90,63 % | 89,65 % | 93,68 % |

Je Zelle 4.096 Entscheidungen. Die ersten vier Zeilen beziehen sich innerhalb eines Kurses auf dieselben Aufgaben. Die letzte Zeile ist eine neue Prüfung. Prüfbeispiele und Unterrichtsmaterial werden auf direkte Überschneidungen geprüft. Gleiche Regeln und dieselben Starts begrenzen die Aussagekraft.

| Zeitpunkt | Nur alte Fächer, alle drei richtig | Verteilt, alle drei richtig | Differenz | Starts mit Vorteil |
| --- | ---: | ---: | ---: | ---: |
| 24 Runden | 7.326 | 7.267 | −59 | 4/16 |
| 96 Runden | 7.367 | 7.438 | +71 | 9/16 |
| Neue Aufgaben nach 96 Runden | 7.315 | 7.373 | +58 | 10/16 |

Der Gewinn zeigt sich erst am späteren Messpunkt. Er ist im Mittel positiv und zwischen Starts unterschiedlich. Im frischen Test reichen die gemeinsamen Grundlagen beider Kurse von 413 bis 487 richtigen Aufgaben je 512. Das ausgesparte Fach verliert im wiederholten Bestand gegenüber dem Ausgangspunkt höchstens vier Treffer je 4.096. Unter der Oberfläche gibt es Austausch. Beispielsweise gehen zwischen Nachhilfe und Runde 96 im Kurs Folge sieben frühere Treffer des ausgesparten Fachs verloren und drei kommen hinzu.

Am Ende stimmen bei Verknüpfung 3.837 Endantworten, darunter 165 trotz fehlerhafter Grundlagen. Bei Folge sind es 3.712 mit elf solchen Fällen. Die Prüfung deckt fortgesetztes Lernen und Neustarts ab. Aussagen über jahrelange Speicherung, reale Schulfächer oder unbekannte Aufgabengeneratoren wären verfrüht.

## G und H · Welche Information fehlt?

[Diagnose und Auswahl](../src/vibeweights/mechanism10.py) · [Versuch](../scripts/trial_mechanism10.py) · [Tests](../tests/test_mechanism10.py) · [Messdaten und Beispiel](evidence/pt10/mechanism10.json)

In PT10A gab es beliebige Wahrheitstabellen. Hier ist die Familie der möglichen Schaltungen bekannt. Drei Eingänge werden in zwei Schritten mit UND, ODER oder XOR verknüpft. Es gibt 27 physische Anordnungen. Manche haben dasselbe Verhalten. Wir berücksichtigen jede Anordnung mit gleichem Gewicht und prüfen nacheinander jede der acht Eingaben als zurückgehaltenes Ziel. Die Eingabe ist bekannt, das Ergebnis bleibt der Fragewahl verborgen.

Der Experte streicht unvereinbare Erklärungen und prüft, ob die übrigen dieselbe Zielantwort ergeben. Falls keine normale Frage genügt, benennt er die noch unklaren Bauteile. Die adaptive Regel wählt das Bauteil mit der größten erwarteten Abnahme der Unsicherheit über die Zielantwort. Wenn erst zwei Informationen zusammen nützen, wählt sie eine möglichst ausgewogene Aufteilung. Eine separate Funktion bekommt nur die simulierte Hardware und den gewünschten Baustein. Sie liefert keine Prüfantwort.

| Strategie | Richtig von 216 | Offen | Weitere normale Fragen | Strukturfragen | Einzelmeldungen |
| --- | ---: | ---: | ---: | ---: | ---: |
| Bis zu zwei normale Fragen | 63 | 153 | 378 | 0 | 0 |
| Bis zu fünf normale Fragen | 192 | 24 | 630 | 0 | 0 |
| Zwei plus feste Strukturfolge | 216 | 0 | 378 | 222 | 444 |
| Zwei plus gezielte Strukturfragen | 216 | 0 | 378 | 177 | 354 |

Zu jeder Strategie kommen 378 Anfangsbeobachtungen hinzu. Bei gültigen Meldungen tritt kein Fehler auf. Die adaptive Auswahl spart 45 von 222 Strukturfragen bzw. 20,27 % bei gleichem Ergebnis. Eine Strukturfrage hat zwei Meldungen. Deren reale Beschaffungskosten sind unbekannt. Die Messung belegt einen Vorteil bei der Anzahl dieser Fragen.

In sechs getrennten Störversuchen fehlen Meldungen, sind veraltet, widersprechen sich, haben denselben Ursprung, gehören zu einer anderen Welt oder sind überzählig. Alle jeweils 153 tatsächlich angefragten fehlerhaften Pakete werden zurückgewiesen. Die anderen 63 Sitzungen entscheiden vorher. Die beiden Herkunftsangaben stammen im Versuch aus derselben simulierten Hardware. Sie belegen keine unabhängige physische Beobachtung. Melden beide die gleiche falsche erste Operation, ergeben sich 132 richtige, **48 falsch akzeptierte** und 36 widersprüchliche Fälle. Diese Gefahr bleibt im ursprünglichen Verfahren bestehen.

### Getrennte Folgeprüfung mit einem zusätzlichen Messkanal

[Fehlertolerante Auswertung](../src/vibeweights/sensor10.py) · [Versuch](../scripts/trial_sensor10.py) · [Tests](../tests/test_sensor10.py) · [Messdaten](evidence/pt10/sensor10.json)

Nach dem ersten Fund haben wir einen [Zusatzversuch vorab festgelegt](PT10_H_FOLLOWUP.md). Er lässt höchstens einen gemeinsam falsch gemeldeten Strukturwert zu. Der Experte kennt dessen Position nicht. Er behält jede Schaltung, die höchstens einer der gemeldeten Angaben widerspricht und zu allen beobachteten Ausgaben passt. Die neue Messung sieht den inneren Zustand an einer anderen Eingabe. Ausgabe- und Innensensor gelten in diesem Versuch als verlässlich. Die Zielkonfiguration ist für beide Kanäle gesperrt.

| Fehlerlage | Fälle | Richtig mit Verhalten und Struktur | Richtig mit zusätzlichem Innensensor | Weiter offen |
| --- | ---: | ---: | ---: | ---: |
| Kein Defekt | 216 | 198 | 210 | 6 |
| Falscher verbleibender Eingang | 432 | 420 | 432 | 0 |
| Falsche innere Operation | 432 | 402 | 432 | 0 |
| Falsche äußere Operation | 432 | 420 | 420 | 12 |
| Gesamt | 1.512 | 1.440 | 1.494 | 18 |

Keine der beiden vorsichtigeren Varianten übernimmt eine falsche Antwort. Die 60 zusätzlichen Innenmessungen klären 54 weitere Fälle. Die 18 verbleibenden Enthaltungen haben eine konkrete Ursache. Ist das innere Gatter UND, können äußeres ODER und XOR nur bei 111 verschiedene Antworten liefern. Ist genau 111 die verdeckte Frage und kann die Angabe zum äußeren Gatter falsch sein, trennt keine erlaubte Innenmessung diese Erklärungen. Der nächste sinnvolle Kanal wäre etwa eine separat geprüfte Kennung des äußeren Bauteils. Der ursprüngliche Vergleich und diese erweiterte Fehlerfamilie haben unterschiedliche Nenner. Mehrere defekte Bauteile oder falsche Innenmessungen sind nicht abgedeckt.

## J · Eine kleine Sprach- und Mengenprobe

[Sprachkern](../src/vibeweights/readiness10.py) · [Aufgabengenerator und Auswertung](../scripts/trial_readiness10.py) · [Tests](../tests/test_readiness10.py) · [Messdaten](evidence/pt10/readiness10.json)

Drei Kunstwörter stehen je nach Welt für eine Kugel mehr, eine weniger oder die Übergabe einer Kugel an eine zweite Person. In den ersten beiden Fällen bleibt die zweite Person unverändert. Zwei Demonstrationen mit Vorher- und Nachherbestand legen die dritte Wortbedeutung durch Ausschluss fest. Die Namen ändern sich zwischen Unterricht und Prüfung. Die Reihenfolge der Personen wechselt. Pro Welt gibt es 32 Geschichten mit je vier Ereignissen und zwei Fragen zu Anzahl und Größenvergleich. Dieselben Geschichten laufen unter allen sechs möglichen Wortbelegungen.

| Zustand | Richtig | Falsch | Enthaltung |
| --- | ---: | ---: | ---: |
| Vor Unterricht | 48 | 0 | 336 |
| Nach zwei Demonstrationen | 384 | 0 | 0 |
| Nach Speichern und Laden | 384 | 0 | 0 |
| Nach Entzug der zweiten Demonstration | 222 | 0 | 162 |
| Nach erneutem Unterricht | 384 | 0 | 0 |

Jede Frage wird einzeln beantwortet, wenn alle noch möglichen Belegungen dasselbe Ergebnis liefern. Das erklärt die 48 eindeutigen Antworten vor dem Unterricht. Alle 30 Negativkontrollen zu unlesbaren Belegen, Widersprüchen, unzureichenden Mengen, vertauschten Welten und veralteten Ständen bestehen. Die Sprachprobe verwendet einen eigenen symbolischen Leser mit vorgegebener Grammatik und Zählverfahren. Das neuronale Netz aus der Nachhilfe hat diese Geschichten nicht selbst gelesen. Die Verbindung beider Pfade bleibt ein Ziel für PT11.

## Reproduktion und Konsequenz

[Entscheidungslogik](../src/vibeweights/gate10.py) · [Auswertung](../scripts/trial_gate10.py) · [Fehlerfälle](../tests/test_gate10.py) · [GitHub-Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/50772288279) · [Workflow](../.github/workflows/school10.yml)

Die Auswertung liest sechs Berichte, darunter die wiederholten PT10A- und PT10C-Kontrollen. Sie prüft Summen, Übergänge, Budgets, Startwerte und Kriterien. Sie hält die Prüfsummen ihrer Eingaben fest. Ein fehlender oder widersprüchlicher Pflichtwert bricht die Berechnung ab. Ein verfehltes Leistungskriterium erscheint als negativer Befund. Die Funktion vertraut den Eingaben des Versuchshosts. Der Workflow erzeugt alle 13 Berichte erneut und vergleicht sie byteweise mit dem eingecheckten Stand.

Im eingerichteten CPU-Projekt kann man die neuen Versuche gemeinsam mit den beiden vorausgesetzten Berichten in einem frischen Verzeichnis ausführen.

```bash
out=$(mktemp -d)
for name in guard10 repair10 remedy10 mechanism10 sensor10 readiness10
do
  python "scripts/trial_$name.py" > "$out/$name.json" || exit 1
done
python scripts/trial_gate10.py --results "$out" > "$out/gate10.json"
cmp "$out/gate10.json" docs/evidence/pt10/gate10.json
PT10_RESULTS_DIR="$out" python -m pytest -q tests/test_{remedy,mechanism,sensor,readiness,gate}10.py
```

Optional hält `python scripts/trial_remedy10.py --journal-dir /tmp/vw-pt10fi` die 256 Kursjournale lokal. Derselbe Aufruf verwendet vorhandene Stände weiter. Für ein unabhängiges Neutraining ein leeres Verzeichnis wählen. Die Messdaten des lokalen Neulaufs, der Wiederaufnahme und der ersten Ausführung auf GitHub stimmen bytegenau überein.

**Nächster Versuch.** Eine erste kleine PT11-Lektion mit neuen Objekten, kontrollierten deutschen Ereignissen und einer verdeckten Mengenfrage über denselben Lernpfad führen. Die Erfahrungen mit vertauschten Namen, Widerruf, gemeinsamer Fehlinformation und späterer Wiederholung bleiben Pflichtkontrollen. Die beiden bisherigen Einzelsysteme dienen als Vergleich. Vor der ersten Messung konkrete Aufgaben, Abbruchbedingungen und Erfolgskriterien festlegen.
