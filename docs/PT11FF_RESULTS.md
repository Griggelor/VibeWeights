# PT11FF · Ein gemeinsames Fragenbudget

[Vorabplan](PT11FF_PLAN.md) · [Planstand d3d8f7fb](https://github.com/Griggelor/VibeWeights/commit/d3d8f7fb) · [Auswahl](../src/vibeweights/shared11ff.py) · [Messung](../scripts/shared11ff.py) · [Tests](../tests/test_shared11ff.py) · [Messbericht](evidence/pt11/allocation11ff/shared11ff.json)

**Das gemeinsame Budget erreicht das Primärziel knapp.** Bei regulärer Nachfrage und vier Punkten je Fehler erreicht es 218,57 Nettopunkte je 640 Anwendungen. Die stärkste Referenz, das feste Teilbudget, erreicht 217,88. Gegen [FE](PT11FE_RESULTS.md) beträgt der Vorsprung 4,91 Punkte bei denselben Gesamtausgaben. Zehn der 16 Starts gewinnen gegen FE, einer liegt gleichauf, fünf verlieren. Bei umgekehrten Präferenzen und vier Punkten je Fehler sowie bei acht Punkten in beiden Verteilungen liegt das feste Teilbudget vorn. Keine automatische Übernahme.

## Was die gemeinsame Wahl verändert

Die KI-Versuchsleitung legt die simulierten Quellen, Fehler, Rückmeldungen, Handlungen und Preise fest. Die beiden unveränderten Köpfe lernen aus den Starts 216–239. [FA](PT11FA_RESULTS.md) verwendet 694 Beobachtungen zur Weiternutzung, 220 Prüfungen und 177 Zweitunterrichte. Das sind 397 bezahlte Kontakte für 574 Einheiten, davon 50 Kontakte ohne Antwort. FE benötigt zusätzlich 576 Prüfungen für 576 Einheiten, darunter 49 ohne Antwort. Insgesamt 973 bezahlte Kalibrierkontakte für 1.150 Einheiten. Diese Kosten fallen für den gemeinsamen Aufbau an und sind getrennt von den Versuchsausgaben ausgewiesen.

Bei einer Meldung schätzt FA den Vorteil jeder bezahlten Handlung gegenüber der besseren kostenlosen Option aus Weiternutzung und Zurückstellung. Für ungemeldete Antworten schätzt FE den Vorteil einer Prüfung gegenüber der Weiternutzung. Die Wahl gewichtet beide Werte mit eins plus beobachteter Nachfrage. Sie maximiert die Summe der geschätzten Vorteile unter einer gemeinsamen Grenze von sechs Einheiten. Pro Zuordnung ist höchstens eine Handlung zulässig. Eine zurückgenommene Meldung bleibt ohne Eingriff. Gemeinsame Herkunft sperrt die Prüfung der eigenen Meldung. Die Wahl kann auf Ausgaben verzichten.

FA2 lässt eingesparte Mittel liegen. FE und die einfache Wahl nach früherem Fehlurteil verwenden den Rest nach FA2. Das Teilbudget reserviert vier Einheiten für Meldungen und zwei für eigene Fragen. Die neue zweistufige Wahl bedient zuerst Meldungen mit derselben neuen Schätzung und verteilt anschließend den Rest. Der maskierte Arm blendet frühere Urteile, Revisionszahl und geschätzte Quellenwerte bei der gemeinsamen Auswahl aus. Die Vorgeschichte bleibt erhalten. Die Maskierung trennt die Beiträge der einzelnen Signale nicht.

## Buchungen und Wirkung

Je Arm 256 Fälle aus 16 Starts, vier Lehrverläufen und vier Rückmeldungsprofilen. Jede Prüfung kostet eine Einheit, jeder Zweitunterricht zwei, auch bei ausbleibender Antwort. Die Spalte „Fälle mit eigener Prüfung“ zählt Situationen mit mindestens einer selbst veranlassten Prüfung. Mehrere Prüfungen sind möglich.

| Wahl | Meldung geprüft | Unterricht | Eigene Prüfungen | Fälle mit eigener Prüfung | Ohne Antwort | Bezahlt | Übrig |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| FA2 | 669 | 358 | 0 | 0 | 126 | 1.385 | 151 |
| FE | 669 | 358 | 150 | 61 | 153 | 1.535 | 1 |
| Früheres Urteil | 669 | 358 | 151 | 61 | 152 | 1.536 | 0 |
| Teilbudget 4 + 2 | 543 | 219 | 512 | 256 | 178 | 1.493 | 43 |
| Neue Schätzung, zweistufig | 724 | 351 | 109 | 41 | 155 | 1.535 | 1 |
| Gemeinsam | 639 | 289 | 318 | 158 | 177 | 1.535 | 1 |
| Gemeinsam, maskiert | 979 | 10 | 537 | 153 | 211 | 1.536 | 0 |

Die gemeinsame Wahl prüft in 158 von 256 Fällen mindestens eine ungemeldete Antwort, FE in 61. Das ergibt 168 zusätzliche eigene Prüfungen. Sie spart dafür 30 Prüfungen von Meldungen und 69 Zweitunterrichte. Das ergibt bei regulärer Nachfrage **445 weniger falsche und 524 weniger richtige Anwendungen**. Gegen das feste Teilbudget gewinnt sie 580 richtige Anwendungen, lässt jedoch 101 weitere Fehler zu und verbraucht 42 zusätzliche Einheiten innerhalb derselben Obergrenze. Das Primärziel bewertet die Qualität unter dem Budget. Kein Einzelfall überschreitet das Budget. Falls die im Plan genannte Grenze „keine Mehrkosten“ auch gleiche tatsächliche Ausgaben gegenüber jeder Referenz verlangt, ist dieser strengere Nachweis verfehlt.

| Wahl | Regulär richtig | Falsch | Offen | Wechsel richtig | Falsch | Offen |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| FA2 | 63.841 | 2.350 | 97.649 | 44.953 | 2.267 | 116.620 |
| FE | 63.794 | 2.274 | 97.772 | 44.750 | 2.110 | 116.980 |
| Früheres Urteil | 63.483 | 2.261 | 98.096 | 44.681 | 2.196 | 116.963 |
| Teilbudget 4 + 2 | 62.690 | 1.728 | 99.422 | 44.082 | 1.755 | 118.003 |
| Neue Schätzung, zweistufig | 63.788 | 2.295 | 97.757 | 44.876 | 2.175 | 116.789 |
| Gemeinsam | 63.270 | 1.829 | 98.741 | 44.487 | 1.912 | 117.441 |
| Gemeinsam, maskiert | 60.152 | 2.184 | 101.504 | 42.494 | 2.043 | 119.303 |

Jede Verteilung umfasst 163.840 Anwendungen je Arm. Beim Wechsel kehren sich ab Runde elf die Gewichte der Welten und die bevorzugten Rollen um. Beide Auswertungen verwenden dieselben eingefrorenen Modelle. Die Fehlerkosten ändern nur die Bewertung. Für zwei oder acht Punkte wurden keine neuen Köpfe trainiert. Nettowert ist die Zahl richtiger Antworten abzüglich Fehlerzahl mal Fehlerkosten. Enthaltungen zählen null. Die Kosten der Beschaffung begrenzen die Wahl und werden separat gezählt.

| Wahl | Regulär ×2 | ×4 | ×8 | Wechsel ×2 | ×4 | ×8 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| FA2 | 231,02 | 212,66 | 175,94 | 157,89 | 140,18 | 104,75 |
| FE | 231,43 | 213,66 | 178,13 | 158,32 | 141,84 | 108,87 |
| Früheres Urteil | 230,32 | 212,65 | 177,32 | 157,38 | 140,22 | 105,91 |
| Teilbudget 4 + 2 | 231,38 | 217,88 | 190,88 | 158,48 | 144,77 | 117,35 |
| Neue Schätzung, zweistufig | 231,24 | 213,31 | 177,45 | 158,30 | 141,31 | 107,33 |
| Gemeinsam | 232,86 | 218,57 | 189,99 | 158,84 | 143,90 | 114,03 |
| Gemeinsam, maskiert | 217,91 | 200,84 | 166,72 | 150,03 | 134,07 | 102,15 |

## Wo der Vorteil ausbleibt

Positive Differenzen stehen für einen Vorteil der gemeinsamen Wahl. Alle folgenden Werte sind Mittel je 640 Anwendungen bei vier Punkten je Fehler, aus ungerundeten Einzelwerten berechnet. Jede Gruppenzeile umfasst 64 Fälle. Lehrverlauf und Rückmeldungsprofil sind zwei Sichten auf dieselben Daten. Ein Wechsel der Bedeutung im Profil verändert die richtige Antwort in einzelnen Fällen. Der Wechsel der Nachfrage in den beiden rechten Spalten verändert nur deren Häufigkeit.

| Gruppe | Gemeinsam regulär | Δ FE | Δ 4 + 2 | Wechsel Δ FE | Wechsel Δ 4 + 2 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Stabile Lehrer | 234,83 | 1,94 | 2,64 | 0,52 | 3,39 |
| Lehrertausch | 211,36 | 5,69 | 0,34 | 1,39 | -4,84 |
| Beide erholt | 264,16 | -1,73 | 2,03 | -2,16 | 1,22 |
| Beide schwach | 163,94 | 13,73 | -2,27 | 8,52 | -3,25 |
| Reguläre Meldungen | 242,02 | 6,45 | 0,80 | 2,66 | -1,89 |
| Fehlerhafte Urteile | 206,70 | 6,20 | 1,59 | 4,47 | -0,58 |
| Gemeinsame Herkunft | 240,30 | 3,55 | -1,53 | 0,12 | -1,31 |
| Bedeutungswechsel | 185,27 | 3,42 | 1,89 | 1,02 | 0,30 |

Bei zwei schwachen Lehrern liegt die gemeinsame Wahl regulär deutlich vor FE, aber hinter der festen Aufteilung. Nach Erholung beider Lehrer schlägt FE die gemeinsame Wahl. Bei gemeinsamer Herkunft bleibt die feste Aufteilung vorn. Der kleine Gesamtvorsprung vor der festen Aufteilung ist kein belastbarer allgemeiner Vorrang.

Jeder Start fasst 16 Fälle zusammen. Die Spannweite gegenüber FE reicht regulär von −10,88 bis +41,62 Punkten. Die Starts 288 und 291 liefern zusammen 1.018 der 1.256 zusätzlich erzielten Nettopunkte gegenüber FE. Die Varianten innerhalb eines Starts teilen sich Teile ihrer Vorgeschichte.

| Start | Gemeinsam regulär | Δ FE | Δ 4 + 2 | Wechsel Δ FE | Wechsel Δ 4 + 2 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 288 | 202,00 | 22,00 | 3,31 | 3,94 | -2,94 |
| 289 | 121,81 | 6,69 | 2,62 | 2,88 | 6,69 |
| 290 | 256,50 | 0,00 | 6,75 | 0,00 | -4,25 |
| 291 | 219,38 | 41,62 | -1,75 | 5,88 | 1,50 |
| 292 | 220,12 | -3,38 | -2,62 | -0,38 | -3,12 |
| 293 | 151,88 | -10,88 | 2,38 | -2,00 | 7,38 |
| 294 | 207,88 | 5,88 | 0,00 | 7,62 | 0,00 |
| 295 | 173,56 | -1,44 | 3,12 | 0,88 | 2,88 |
| 296 | 279,50 | 0,12 | 3,38 | 0,12 | 1,88 |
| 297 | 196,81 | 8,75 | -12,31 | 11,00 | -12,31 |
| 298 | 184,12 | 0,56 | 2,94 | -1,25 | 4,69 |
| 299 | 224,81 | 0,31 | -2,31 | -0,25 | -4,44 |
| 300 | 332,50 | 7,44 | 1,81 | 6,50 | -11,69 |
| 301 | 209,62 | 3,06 | -2,06 | 1,00 | -2,25 |
| 302 | 242,50 | -0,94 | 3,00 | -3,25 | 1,19 |
| 303 | 274,12 | -1,31 | 2,75 | 0,38 | 0,88 |

## Gegenprüfung und Grenzen

Die sieben Pläne entstehen vor dem ersten bezahlten Kontakt. Die Auswahl erhält Merkmale der vorliegenden Meldungen und früheren Erfahrungen. Der Simulator verwendet die tatsächliche Richtigkeit zur Erzeugung fehleranfälliger Meldungen. Die spätere Nutzung und die bezahlten Antworten gehen nicht in die Wahl ein. Ein Gegenversuch auf Start 288 mit gesperrtem Prüf- und Nutzungsaufruf ließ die Planung und den anschließenden Unterricht durchlaufen.

Alle 1.792 Arbeitskopien wurden aus den Modellbytes erneut eingelesen. Der Versuch prüft Buchungen, Zuordnung der Antworten, die vier früheren Anker und jede Wirkung gegen die gewählte Handlung. Die unabhängige Gegenrechnung baute FA und FE erneut auf und rief das originale FE-Verfahren für alle 256 Fälle auf. Alle 768 Vergleiche für FA2, FE und das frühere Urteil ergaben identische Modellprüfsummen, richtige, falsche und offene Anwendungen, Ausgaben und Anzahlen eigener Prüfungen. Dauer einschließlich Kalibrierung 33,91 Sekunden.

Das Vertauschen zweier Zweige bei unverändertem Prüfwert wurde abgewiesen. Ein Gegenversuch mit künstlichen Köpfen zeigte die Grenze der lokalen Prüfung. Wer auch den mitgelieferten Prüfwert neu setzen kann, kann die Zweige gemeinsam mit ihm austauschen. Bei externer Wiederaufnahme müsste der Host den erwarteten Wert unabhängig halten. Hier werden die Fälle im selben Prozess erzeugt und bewertet. Die beiden frischen Prozesse wiederholen die gesamte Messung. Es gibt keine Wiederaufnahme mitten in einem Kauf, keine externe Abrechnung und keine Änderung der aktiven Population oder des Weltbildkerns.

## Nachbau

Ausgang ac5375ba, Linux x86_64, Python 3.12.16. Die frühere FE-Reihe mit 197 Fällen ohne Restbudget bleibt getrennt. Hier erhält FE auf den neuen Starts in 61 Fällen mindestens eine eigene Prüfung.

```sh
export PYTHONPATH=src:scripts:tests
python -B -W error -m unittest test_shared11ff test_initiative11fe test_confidence11fa2 test_assess11fa
PYTHONHASHSEED=10 python -B -W error scripts/shared11ff.py | sha256sum
PYTHONHASHSEED=122 python -B -W error scripts/shared11ff.py | sha256sum
```

27 Tests einschließlich sechs neuer Tests in 0,486 Sekunden bestanden, keine Auslassungen, Warnungen oder Abbrüche. Beide Vollmessungen dauerten 30,980 beziehungsweise 35,382 Sekunden. Beide Ausgaben einschließlich Zeilenumbruch ergaben SHA-256 `3ec1f311f5e813ac24aa304e5fd5ca6656bae72c0a8dd407ebafb1edda2b642c`.

[FF2](PT11FF2_RESULTS.md) hat die Replikation und den Vergleich bei identischen Ausgaben inzwischen durchgeführt. Offen bleibt, ob eine vor der Ausgabe erkennbare Nachfrageänderung und die tatsächlichen Fehlerkosten die Wahl zwischen festen und frei verfügbaren Mitteln verbessern. Das feste Teilbudget bleibt dabei die stärkste einfache Referenz.
