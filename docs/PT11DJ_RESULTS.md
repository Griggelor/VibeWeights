# PT11DJ bis DL2 · Eine Fähigkeit aus Wortgewichten in einen eigenen Kopf überführen

[Plan DJ](PT11DJ_PLAN.md) · [DK](PT11DK_PLAN.md) · [DL](PT11DL_PLAN.md) · [DL2](PT11DL2_PLAN.md) · [Nachbau](COURSE11DF.md) · [Messdaten](evidence/pt11/matching11df/index.json)

**Die lineare Auswahl zwischen zwei Wörtern lässt sich vollständig vom Spender ablösen.** Das kleinste geprüfte Paket umfasst 815.346 Byte einschließlich Rangliste. Auf den gemessenen Paaren bleiben alle 1.024 Rohentscheidungen der ungekürzten Rechnung gleich, darunter 224 falsche. Die Rangliste und die abgeleiteten Werte enthalten weiterhin Information aus R2. Der Kopf ersetzt weder das Sprachmodell noch den 55-MB-Experten für andere Aufgaben.

## DJ · Eine gelernte Richtung je Token auswerten

[Wortmaterial](../scripts/distractors11dj.py) · [Implementierung](../src/vibeweights/fold11dj.py) · [Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/52116986498) · [Messbericht](evidence/pt11/matching11df/preference.json)

96 alte DC-Verben und 32 neue Pluralnomen bilden den Unterricht. Ein eigenes lineares Modell lernt aus den gemittelten ursprünglichen W8-Tokenvektoren, welches Wort eher als Verb verwendet wird. Es sieht keine Position. Den gemeinsamen Offset darf man bei der Differenz weglassen. Der Empfänger rechnet die 2.048-dimensionalen Projektionen einmal auf die 25.301 Tokenzeilen ein und behält pro Zeile einen Wert und zwei Grenzen. Der spätere Aufruf benötigt nur die eigene Tokenisierung, Mittelwerte und einen Vergleich. Die ursprüngliche R2-Datei wurde vor dem Lernen des Kopfes entfernt. Vor den Ablösungstests wurde auch DE entfernt.

Der [erste Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/52116812178) scheiterte am bestehenden 2-MiB-Limit pro eingelesenem Array. Die Vorprobe mit einer direkt eingespeisten Matrix hatte diesen Fehler nicht erfasst. Der Export liest jetzt höchstens 512 Zeilen pro Bereich, einzelne Lehr- und Prüfwörter über Zeilenzugriff. Ein physischer W8-Test mit 1.025 Zeilen reproduziert die frühere Ablehnung und prüft den letzten Teilblock. Die Speichergrenze des Lesers bleibt unverändert.

| Eingabe je Wort | Richtig | Falsch | Enthaltung |
|---|---:|---:|---:|
| Unveränderte R2-Zeilen, anschließend DJ | 800 | 224 | 0 |
| Zeichenfolgen | 725 | 299 | 0 |
| Wortlänge und Zahl der Token | 601 | 354 | 69 |
| Verschobene Tokenzeilen | 525 | 499 | 0 |

Maximaler gemessener Unterschied der Rohdifferenzen 1,45 × 10⁻¹⁵ oder kleiner. Es sind 32 neue Verben und 32 neue Nomen, vollständig gekreuzt. Das Worturteil wird in vier Satzformen und zwei Personenrichtungen wiederholt. DG2 enthält sich bei allen 8.192 Sätzen. DJ mit DG2 trifft 6.400. Die zuerst oder zuletzt genannte Alternative trifft je 4.096. Das näher an den Namen gelegene Wort trifft alle 8.192. Bei 1.024 alten eindeutigen DG2-Sätzen geht keine Lesart verloren. Der Nutzen der R2-Geometrie ist auf Wortinformation allein belegt. Die Satzformen enthalten eine Positionsabkürzung.

## DK · Was passiert beim Wechsel der Bedeutung?

[Kontextkopf](../src/vibeweights/neighbors11dk.py) · [Gegenproben](../scripts/context11dk.py) · [Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/52117342390) · [Messbericht](evidence/pt11/matching11df/context.json)

Ein 345-Byte-Kopf lernt aus 768 Sätzen mit den alten vier Formen, welchen Kandidaten die Nachbarwörter als Verb kennzeichnen. Die beiden Namen und die beiden Kandidaten sind dabei maskiert. Seine Zähler für linkes Wort, rechtes Wort und Nachbarpaar werden mit Glättung ausgewertet. Das Training sieht keine neuen DK-Satzformen. Sechs weitere Formulierungen platzieren das Nomen gleich oft näher, gleich weit oder weiter von den Namen. Die zweite Liste kreuzt zwölf doppelt nutzbare Wörter in beiden Richtungen. Zum Beispiel kann *guards* handelnde Wachen bezeichnen oder beschreiben, was jemand tut. Die Wörter sind in den beiden Richtungen gleich, allein ihre Verwendung wechselt.

| Pfad | Richtig auf DJ / 8.192 | Neue Positionen / 12.288 | Rollenwechsel / 1.584 |
|---|---:|---:|---:|
| Abstand zu Namen | 8.192 | 4.096 | 528 |
| Nur Rohwert des Wortkopfs | 6.400 | 9.600 | 792 |
| Stabiles DJ zuerst, sonst Kontext | 8.048 | 12.072 | 1.536 |
| Nur eigener Kontext | 8.192 | 12.288 | 1.584 |
| Kontext zuerst, stabiles DJ bei Gleichstand | 8.192 | 12.288 | 1.584 |

Der reine Wortvergleich trifft bei symmetrischen Lesarten genau die Hälfte. Der Kontextkopf hat in diesem Material keinen Gleichstand. Der kombinierte Primärpfad würde daher kein einziges Mal auf DJ zurückgreifen. Die Messung rechnet alle Vergleichswege separat. Der Versuch belegt keinen Laufzeitgewinn. Die erlernten Nachbarwörter reichen für diese wenigen Vorlagen aus. Freie Berichte, neue Syntax und Sätze mit fehlendem Ereignis stehen aus. Den Wortkopf hier vorzuschalten kostet 216 beziehungsweise 48 richtige Entscheidungen.

## DL und DL2 · Was ändert ein einziger Fehler im Unterricht?

[DL-Rechnung](../src/vibeweights/sparse11dl.py) · [DL-Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/52117477705) · [DL-Daten](evidence/pt11/matching11df/sensitivity.json) · [DL2-Rechnung](../src/vibeweights/bounded11dl.py) · [DL2-Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/52117876050) · [DL2-Daten](evidence/pt11/matching11df/cancel.json)

Der lineare Kopf zerlegt seinen Score in 128 Beiträge. Kehrt man eine einzelne Beschriftung um, ändert sich der Wert um das negative Doppelte genau dieses Beitrags. Andere Änderungen der Eingaben oder des Lernverfahrens sind nicht abgedeckt. Die vollständige Gegenrechnung über 131.072 Kombinationen entdeckt 387 empfindliche Paare, damit 637 stabile. Eine einzige geänderte Lehrzeile beeinflusst im Extremfall 79 Paare.

DJ fasst die Änderungen aller Lehrzeichen in zwei Grenzen zusammen. DL behält für die sechs größten Änderungen pro Token die Nummer der betroffenen Zeile und FP16-Grenzen. Erst die Änderungen derselben Zeile werden zwischen den Wörtern verglichen. DL2 speichert neun Änderungen mit Vorzeichen und Nummer in einem Byte und der Größenklasse in einem weiteren Byte, jeweils relativ zum aufgerundeten Maximum. Das [Paket](../src/vibeweights/compact11dl.py) entfernt zusätzlich identische Anteile gemeinsamer Teilwörter aus der Intervallrechnung. Kein Unterricht beim Neustart.

| Variante | Byte mit Rangliste | Stabile Auswahl | Richtig | Falsch | Enthaltung |
|---|---:|---:|---:|---:|---:|
| DJ | 815.346 | 344 | 326 | 18 | 680 |
| DL | 967.153 | 496 | 459 | 37 | 528 |
| DL mit Kürzung | 967.153 | 498 | 461 | 37 | 526 |
| DL2 ohne Kürzung | 1.017.755 | 510 | 467 | 43 | 514 |
| DL2 mit Kürzung | 1.017.755 | 513 | 469 | 44 | 511 |

Alle Varianten erhalten die Rohentscheidung. Keine als stabil gewählte Richtung kehrt sich bei einer der 128 einzeln geänderten Beschriftungen um. DL2 erreicht erstmals die vorab gesetzten 512 Entscheidungen unter 1 MiB und erhält alle 496 aus DL. Die 17 zusätzlichen Entscheidungen sind zehnmal richtig und siebenmal falsch. Die sachliche Trefferquote unter den gewählten Paaren sinkt von 94,8 % bei DJ auf 91,4 % bei DL2. Für den Einsatz muss die Fehlerwirkung zählen. Die größere Abdeckung begründet keine automatische Aufwertung dieser Variante.

**Entscheidung.** Sprachumgebung zuerst auswerten. Für den nächsten Transfer Fälle sammeln, bei denen der eigene Leser tatsächlich ausfällt. Die kompakte R2-Richtung dort als Vorschlag gegen eine weitere eigene Lektion vergleichen. Die bisherigen Formulierungen nur noch als Regression verwenden. Keine Schreibrechte für die Experten, keine Gewichte im Repository.
