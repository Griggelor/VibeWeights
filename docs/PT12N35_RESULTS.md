# PT12N35–N42 · Wann lohnt eine zusätzliche Regel?

2. Januar 2027 · [Ausgangspunkt N34](PT12N27_RESULTS.md) · [Basiscommit](https://github.com/Griggelor/VibeWeights/commit/b10ac40d6ce431b116f4cf32b1af4f61e6d5de40) · [Plan](PT12N35_PLAN.md) · [Festlegung](evidence/pt12/arena/FREEZE.md) · [Messdaten](evidence/pt12/arena/new.json) · [Labor](evidence/pt12/arena/Anleitung.txt)

**Entscheidung.** Die kombinierte Suche bleibt im privaten Labor. Die vorab festgelegten Ziele für den untersuchten Einsatz wurden erreicht. Auf allen fünf zurückgehaltenen Strömen gab es weniger Einsatzfehler als mit N34 und jeder gleich teuren alternativen Suchpolitik. Abgekoppelt nach Neustart wurden 1.555 weitere Antworten richtig, im Saldo über 15.000 Aufgaben. Der ältere Weg bleibt wichtig. Insbesondere einfache und periodische Regeln sitzen dort häufig genauer. In 25 von 150 Welten verschlechterte sich der neue Abschluss gegenüber N34. Keine Änderung von Weltbildkern, aktiver Population oder Cale.

## N35 · Was wurde tatsächlich getestet?

Auf den Plan folgte durch einen wiederholten Schreibvorgang ein inhaltsgleicher Commit ohne Dateidifferenz. Der [vorab veröffentlichte Aufbau](https://github.com/Griggelor/VibeWeights/commit/c9b2b52a2b7f711a6158019500b49b2aea34a076) verwendet einen unabhängig erstellten synthetischen [Prüfer](evidence/pt12/arena/worlds.py) und eine unabhängige [Vergleichssuche](evidence/pt12/arena/rival.py). Ein weiterer Agent prüfte den Modellkern separat. Keine neue Wirtsaufnahme. Der Test beginnt bei einem **vorgegebenen** Multiplikationskopf aus der geprüften N26-Bank. Der Name der Regel, ihre Grenzen und die Ergebnisse der Anwendung bleiben dem Schüler verborgen. Jede Welt hat einen eigenen Lernzustand. Die 150 Welten sind keine 150 gleichzeitig im Schüler gespeicherten Fähigkeiten.

Je Strom gibt es eine Folge von 120 Paaren, die für 30 verschiedene Regeln durchgespielt wird. Fünf neue Ströme ergeben so 18.000 Anwendungen, aber nur fünf unabhängige Nutzungsverläufe. Die Reihenfolge und der Zusammenhang zwischen den beiden Eingaben sind wichtig. Große einseitige Werte wechseln mit großen Paaren und Rückkehr in bekannte Bereiche. Die [Auswertung](evidence/pt12/arena/trial.py) zeigt dem Lernenden ausschließlich die aktuelle und vorherige Nutzung. Vor der Antwort darf er fragen. Alle Lern- und Prüfpaare sind neu, höchstens so groß wie das bisher größte Argument oder 32 und anhand der Eingabeteilung strikt von allen Anwendungs- und Abschlussaufgaben getrennt.

Pro Welt sechs Unterrichtsrunden mit je vier vollständigen Antworten und zwei binären Urteilen. Die feste und die unabhängige Suche sowie drei Zufallsläufe nutzen dieselbe neue Modellklasse und dieselbe Zahl von Antworten. N34 verwendet seine ursprüngliche vorsichtige Prüfung mit dem gleichen Zeitplan, jedoch nur einseitige Lernfragen. Damit vergleicht N34 das ganze Verfahren. Erst die anderen Vergleiche trennen den Beitrag der Suche und der Komposition. Die frühere N34-Messung mit 1.275 Fehlern hatte andere Aufgaben und vorgegebene Bereiche. Für diese Runde wurde N34 neu gemessen.

## N36–N38 · Konkurrenz, Kombination und Freigabe

Der [Kern](../src/vibeweights/arena12.py) vergleicht die Antworten mit der alten Berechnung. Aus ihren Differenzen schätzt er konstante, proportionale oder periodische Korrekturen pro Argument, eine gemeinsame Bedingung sowie Summen zweier einseitiger Korrekturen. Er kann dieselben Beobachtungen durch mehrere Programme erklären. Fehler auf der gesamten bisherigen Evidenz, Zahl erklärter Abweichungen und anschließend Einfachheit entscheiden über den Vorschlag. Bei einer Addition braucht es mindestens einen gemeinsamen Treffer und für jeden Anteil zwei Belege. Einseitig gemessene Änderungen allein garantieren keine Addierbarkeit.

Die aktive Suche prüft zuerst getrennte Änderungen und gemeinsame Wirkungen, grenzt Schwellen durch Teilung ein und prüft bei möglichen proportionalen Wirkungen die neue Obergrenze. Ein beobachteter Einsatzpunkt begrenzt die gelernte Sprungstelle. Perioden stammen aus ganzzahligen Intervallen. Die Hypothesen werden aus den Beobachtungen neu erzeugt. Nur der bestätigte Gewinner bleibt im Export. Die Konkurrenz ist kein dauerhaftes neuronales Expertennetz. Die Modellklasse und die Grenze von zwei addierten Komponenten gehören zu diesem Experiment.

Vor dem ersten Urteil sind beide Kontrollfragen und Vorhersagen festgelegt. Fehlende oder negative Urteile lassen den letzten Stand bestehen. Die Bewerber konkurrieren auf denselben Vollantworten, nur der ausgewählte erhält eine unabhängige Freigabeprüfung. Die Reichweite kann daher hinter der Nutzung zurückbleiben. Außerhalb rechnet der Grundkopf. Bis 32 auf beiden Seiten ist keine Änderung darstellbar. Der Export enthält die Bindung an den Grundkopf, Reichweite, Bedingungen, Koeffizienten und Prüfsumme. Ein separater Python-Prozess erhält nur Modellcode, Grundkopf, Exporte und die je 100 neuen Aufgaben. Die Abschlussprüfung enthält besonders viele Grenzfälle und ist keine Wiederholung der Nutzung.

[Entwicklung 3501](evidence/pt12/arena/pilot.json) und [Stand vor der Bestätigung](https://github.com/Griggelor/VibeWeights/commit/025d5f436baf8511167edc2bffd6303d2149ea31). Die erste Variante verursachte 22 neue Einsatzfehler gegenüber dem Grundkopf. Die gewählte Fassung reduzierte sie im Entwicklungsstrom auf zwei. Die folgenden Zahlen beziehen sich ausschließlich auf 3521, 3533, 3557, 3571 und 3593.

## N39 · Bestätigung

Fehlerzahlen, kleiner ist besser. Neu zählt eine falsche Antwort auf ein Paar, das der unveränderte Grundkopf richtig beantwortet. Ganz richtig zählt Welten mit 100 von 100 richtigen Abschlussantworten.

| Verfahren | Einsatz / 18.000 | davon neu | Abschluss / 15.000 | davon neu | Ganz richtig / 150 |
|---|---:|---:|---:|---:|---:|
| Grundkopf | 4.397 | 0 | 8.251 | 0 | 25 |
| N34 | 3.348 | 28 | 4.942 | 241 | 28 |
| Aktiv, festgelegt | 3.179 | 5 | 3.387 | 55 | 27 |
| Feste Fragen | 3.385 | 6 | 4.103 | 60 | 26 |
| Unabhängige Suche | 3.633 | 2 | 5.621 | 66 | 26 |
| Zufall 1 | 3.726 | 3 | 5.636 | 81 | 26 |
| Zufall 2 | 3.748 | 0 | 6.055 | 56 | 26 |
| Zufall 3 | 3.672 | 1 | 5.528 | 74 | 26 |
| Nur einzeln | 3.626 | 5 | 5.673 | 51 | 27 |
| Ohne gemeinsame Schwelle | 3.235 | 5 | 4.152 | 55 | 27 |
| Ohne Addition | 3.570 | 5 | 4.908 | 51 | 27 |
| Sparvariante | 3.122 | 4 | 6.480 | 61 | 25 |
| Jede siebte Lernantwort verfälscht | 3.450 | 4 | 5.090 | 26 | 26 |
| Jedes fünfte Urteil fehlt | 3.607 | 2 | 3.387 | 55 | 27 |
| Jedes fünfte Urteil verkehrt | 3.568 | 3 | 3.302 | 61 | 27 |

Pro regulärer Variante 3.600 vollständige Antworten und 1.800 angeforderte Urteile. Bei fehlenden Urteilen bleiben 1.500 verwertbar. Die Sparvariante verbrauchte 3.000 und 1.500. Die Hauptvariante hatte in 125 von 900 Runden mehr als einen ausreichend belegten Kandidaten, 36 Revisionen scheiterten. Im Einsatz wirkten 121-mal beide addierten Anteile und 56-mal eine gemeinsame Schwelle. Bei 7.293 Anfragen lag mindestens ein Argument außerhalb des bestätigten Bereichs. Alle geschützten Prüfungen und alle unveränderten Welten blieben fehlerfrei. Verfälschte Urteile senkten zufällig die Abschlussfehler, erhöhten jedoch die Zahl vorher richtiger, nun falscher Antworten. Daraus folgt keine Empfehlung für fehlerhafte Lehre.

| Familie | Einsatz N34 → aktiv | Abschluss N34 → aktiv | N34-Fehler im Einsatz behoben | N34-Treffer verloren |
|---|---:|---:|---:|---:|
| Unverändert | 0 → 0 | 0 → 0 | 0 | 0 |
| Eine Achse | 602 → 605 | 416 → 452 | 0 | 3 |
| Periodisch | 597 → 600 | 397 → 507 | 9 | 12 |
| Gemeinsame Schwelle | 438 → 382 | 1.327 → 562 | 56 | 0 |
| Zwei additive Wirkungen | 1.075 → 924 | 1.705 → 799 | 181 | 30 |
| Fremde Bedingungen | 636 → 668 | 1.097 → 1.067 | 57 | 89 |

Der [nachträgliche Paarvergleich](PT12N42_PAIRS.py) verwendet N34 als Bezug. Im Einsatz kippten 303 Antworten von falsch zu richtig und 134 in die Gegenrichtung. 43 Welten verbesserten sich, 90 blieben nach Fehlerzahl gleich, 17 verschlechterten sich. Im Abschluss waren es 2.194 Gewinne und 639 Verluste, entsprechend 59 bessere, 66 gleich gute und 25 schlechtere Welten. Die fünf neuen Fehler der ersten Tabelle beziehen sich ausschließlich auf den Grundkopf. Von 27 völlig richtigen Abschlusswelten waren 25 unverändert. Keine kombinierte Welt erreichte 100 von 100. Die Verbesserung ist an diesen Aufgaben nachgewiesen, eine allgemeine Überlegenheit bleibt offen.

## N40 · Wann nachfragen?

[Separat festgelegter Zusatzversuch](https://github.com/Griggelor/VibeWeights/commit/27cdae94f15782d57c9b246513835699de1c8d29) · [Hypothesen](evidence/pt12/arena/TIMING.md) · [Ergebnisse](evidence/pt12/arena/timing.json). Weitere 150 Welten auf fünf neuen Anfragesequenzen. Die Hauptauswertung oben bleibt unverändert. Alle Verfahren bis auf die Sparvariante nutzen dasselbe Budget. Nur der Zeitpunkt wechselt.

| Auslöser je 20 Anfragen | Vollantworten | Außerhalb | Einsatzfehler | davon neu | Abschlussfehler | davon neu |
|---|---:|---:|---:|---:|---:|---:|
| Standard bei 160 % oder Blockende | 3.600 | 7.245 | 3.208 | 1 | 3.537 | 66 |
| Sparen bei weniger als 180 % | 3.120 | 7.301 | 3.383 | 1 | 5.553 | 42 |
| 180 % oder Blockende | 3.600 | 7.189 | 3.300 | 1 | 2.423 | 98 |
| Vierte Überschreitung oder Blockende | 3.600 | 6.897 | 3.035 | 1 | 3.110 | 74 |
| Immer am Blockende | 3.600 | 7.532 | 3.223 | 3 | 2.346 | 89 |
| Immer zur Blockmitte | 3.600 | 7.982 | 3.309 | 3 | 3.290 | 76 |

Die erste Hypothese wurde nur teilweise bestätigt. Der Pflichttermin bei 180 Prozent half gegenüber dem Auslassen im Abschluss erheblich, verlor im Einsatz gegen den Standard. Die vierte Überschreitung des zuletzt untersuchten Maximums erfüllte beide vorher festgelegten Ziele im Gesamtergebnis. Gegen den Standard gewann sie in vier von fünf Strömen im Einsatz. Sie verlor im Abschluss 74 vorherige Grundkopftreffer gegenüber 66 beim Standard. Der späte Pflichttermin erreichte das beste Gesamtergebnis im Abschluss. Die Wahl des Zeitpunkts hängt damit vom Einsatzziel ab. Die Zahl vier bleibt eine vorgegebene Heuristik.

## N41–N42 · Getrennte Lernstände und Nachbau

Der [Build](https://github.com/Griggelor/VibeWeights/actions/runs/53300654340) erzeugt VibeWeights-PT12N42.zip. Python 3.12 und Standardbibliothek genügen. Die [Anleitung](evidence/pt12/arena/Anleitung.txt) zeigt die zwei künstlichen Lehrer, eigenen Unterricht und getrennte Speicherplätze. Der Standard bleibt unverändert. `neu bedarf` aktiviert die vierte Überschreitung. Jede Lehrsitzung beginnt beim alten Grundkopf. Laden erlaubt reine Abfragen. Eine Fortsetzung der Lernhistorie aus dem kompakten Export oder eine automatische Zuordnung des Aufgabenbereichs gibt es noch nicht.

Bei `test 150 140` liefert der Grundkopf 21.000, der doppelte Spezialist 21.005 und die gemeinsame Bedingung 20.993. Nach Entfernen beider Lehrmodule und Neustart bleiben diese Antworten abrufbar. Die Grenzen sind ungenau. Der zweite Schüler lernt 75 und 121 statt 75 und 120. Bei `test 75 120` gibt er 9.000 statt 8.993 aus. Der erste schätzt 78 und 127. Die Beispiele demonstrieren auch das Scheitern knapp an der Grenze.

Der erste Pakettest für die optionale Uhr deckte einen veralteten Modulverweis nach der Trennung vom Messskript auf. Nach Korrektur laufen die manuelle Rückfrage, Abbruch mit Rücknahme, beide Taktvarianten, die getrennten Exporte, beschädigte Dateien, Überschreibschutz und Rückkehr zu N34 und N26 im entpackten Paket. Der Zusatzversuch reproduzierte dieselben Messdaten mit der ausgelagerten Uhr. Die Windows-Stapeldatei ist enthalten, ihr Doppelklick und ein Leistungstest auf Strix Halo wurden nicht durchgeführt.

Lokal wie unter Windows und Linux bestanden je 65 Tests des N42-Ablaufs einschließlich 43 älterer Modultests, elf neuer Kernprüfungen und elf Prüfungen des Versuchsaufbaus. Beide Plattformen reproduzierten die Messdateien und den lokalen ZIP-Inhalt mit 140.782 Bytes und SHA-256 `97be0f0cb79631fb9ca70d81f6a697446cf13301058b63bba5b11a314aa18325`. [Build-Commit](https://github.com/Griggelor/VibeWeights/commit/b5fcefa383a46851bf179cca5f5d263b19ecf37a). Am unveränderten Kernstand bestanden [3.375 PT11-Regressionen in 246,862 Sekunden](https://github.com/Griggelor/VibeWeights/actions/runs/53300253859) sowie [PT12L/M](https://github.com/Griggelor/VibeWeights/actions/runs/53300253973), [N–N10](https://github.com/Griggelor/VibeWeights/actions/runs/53300253809), [N11–N18](https://github.com/Griggelor/VibeWeights/actions/runs/53300253868), [N19–N26](https://github.com/Griggelor/VibeWeights/actions/runs/53300253888) und [N27–N34](https://github.com/Griggelor/VibeWeights/actions/runs/53300253879).

Nachbau ab Projektstamm in Bash mit Python 3.12.

```bash
set -e
export PYTHONPATH=.:src:tests
python -B -W error -m unittest test_explore12 test_splice12 test_intent12 test_clarify12 test_phrasing12 test_scope12 test_arena12
python -B -W error -m unittest discover -s docs/evidence/pt12/arena
python -B -W error docs/evidence/pt12/arena/trial.py pilot
python -B -W error docs/evidence/pt12/arena/trial.py new
python -B -W error docs/evidence/pt12/arena/timing.py
python -B -W error docs/PT12N42_PAIRS.py
python -B -W error docs/evidence/pt12/arena/package42.py
```

## PT12N43 · Nächster entscheidender Versuch

Den alten und den kombinierten Spezialisten als getrennte Alternativen behalten. Die Auswahl muss ohne Familienkennung anhand zusätzlicher, im Budget enthaltener Gegenfragen erfolgen. Zuerst auf bereits vorhandenen echten Wirtsantworten aus [PT12N](PT12N_RESULTS.md) prüfen, welche Fragen damit überhaupt beantwortet werden können. Fehlende Aufnahmen als fehlend behandeln. Starke und schwache Lehrer in wechselnder Folge prüfen. An einem unabhängigen Urteil oder einer überprüfbaren Konsequenz messen, wann die alte Antwort besser war und der Schüler auf eine Übernahme verzichten sollte. Gegen den stärksten einzelnen Lehrer, den bisherigen Schüler, immer übernehmen, nie übernehmen und feste Budgetverteilung vergleichen. Nach Neustart alte Treffer, neue Fähigkeiten, Rückschritte, Kosten und verweigerte Übernahmen gemeinsam ausweisen. Keine weiteren Rechenoperatoren allein aufgrund dieser Messung hinzufügen.
