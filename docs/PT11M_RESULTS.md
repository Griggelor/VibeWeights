# PT11M · Was trägt eine selbst entwickelte Methode über den Unterricht hinaus?

21. Dezember 2026 · [Vorabplan](PT11M_PLAN.md) · [Merkmalsbildung](PT11M_DISCOVERY.md) · [Verschachtelung](PT11M_DEPTH.md) · [Roadmap](ACTIVE_ROADMAP.md) · [Journal](DEVELOPMENT_LOG.md)

**Der wichtigste Befund ist eine wiederkehrende, aber seltene Lösung.** In drei von 16 frischen Starts bildete der Kopf für Mengenerhalt zuerst die Summe der beiden Änderungen und multiplizierte diesen Zwischenwert später mit sich selbst. Er konnte damit Zu- und Abnahme von einer bloßen Umverteilung unterscheiden. Die erste Summe allein war in zwei dieser drei Starts als Entscheidung schlechter als die neuronale Prognose. Auch eine vorläufig unterlegene Idee kann als Baustein wertvoll sein.

In diesen drei Starts waren alle 384 Entscheidungen des Erhaltungskopfes richtig. Die beiden Köpfe gewannen gemeinsam gegenüber flacher Suche 131 gemeinsame Treffer, aber nur sieben Starts. Die drei genannten Starts liefern zusammen +164, die übrigen 13 zusammen −33. Die Aufteilung ist nachträglich. Ein allgemeiner Vorteil der Verschachtelung bleibt offen. Wir behalten flache Suche, Grundmethode und alternative Wege verfügbar.

## Was in einer Stunde passiert

Ein deutscher Beleg wie „Im Bereich Garten hat A 10 und B 4. Dann wird sprozzelt 2-mal ausgeführt. Danach hat A 8 und B 6.“ liefert pro Anwendung die Änderung (−1, +1). Die [Eingabegrammatik](../src/vibeweights/meaning11m.py) setzt die Namen im tatsächlichen Text in Anführungszeichen. Die Folgestunde darf dasselbe Wort in einem anderen Gebiet und mit anderen Ereignissen kombinieren. Die explizite Rechnung kann Endmengen angeben. Unbekannte oder widersprüchliche Belege führen bei betroffenen Wörtern zur Enthaltung.

Die [Population](../src/vibeweights/development11m.py) liest die Anfangsdifferenz, Wörter, Wiederholungszahlen und gelernte Änderungen pro Schritt und insgesamt. Die unveränderte PT11A-Basis liefert Projektionen. Je ein privater neuronaler Kopf schätzt, ob die Summe erhalten bleibt und ob A danach mehr als B besitzt. Beide tauschen vor der bestätigten Antwort eine vorläufige Wahrscheinlichkeit aus. Die ausgerechneten Endmengen bleiben außerhalb dieses Lernwegs. Die Eingaben enthalten bereits alle zur Lösung nötigen Informationen. Grammatik, additive Ereignisse, Merkmalsaufbereitung und die beiden Aufgaben sind vorgegeben.

Alle Reihen verwenden neue, aus PT10I und PT11A rekonstruierte Ausgangsmodelle des Typs spaced96. Pro Start acht Blöcke mit je 16 Aufgaben, zwölf Wortbelegen insgesamt und gesonderten Hilfsangeboten. Obst, Wasser, Geld und Lager wechseln sich ab. Ein vorher ausgespartes Gebiet namens Energie enthält nur noch nie zusammen unterrichtete Verbpaare. Die Gebiete sind sprachliche Kontexte derselben Mengenwelt. Das Experiment prüft Kombination und Kontextwechsel. Es belegt keine fachliche Physikkompetenz und kein freies Textverständnis. Nach dem vierten Block werden die bestätigten Ereignisse erneut eingelesen. Erst nach allen Unterrichts- und Revisionsläufen öffnet der Host die 128 Abschlussfälle je Start.

## M1, M3 und M5 · Folgen einer Wahl

[Hauptversuch](evidence/pt11/development11m.json) · [unabhängiger Vorwärtslauf](evidence/pt11/replay11m.json) · Starts 1601–1616. Jede der 2.048 Prüfaufgaben je Variante zählt gemeinsam nur bei zwei korrekten Antworten. Der vorab festgelegte Vergleich verlangt einen positiven Saldo und mindestens neun Startsiege. Die Zahlen sind deskriptiv.

| Variante | Erhalt | Vergleich | Beide | Long minus Variante | Siege Long |
|---|---:|---:|---:|---:|---:|
| Long, alle 16 Folgeaufgaben | 1.459 | 1.921 | 1.370 | — | — |
| Short, nur die erste Folgeaufgabe | 1.478 | 1.915 | 1.382 | −12 | 4 |
| Fixed, einfache Frage und einmal üben | 1.457 | 1.925 | 1.366 | +4 | 4 |
| Linear, dieselbe Wahl ohne Wachstum | 1.456 | 1.933 | 1.374 | −4 | 5 |
| Blind, dieselbe Wahl ohne Wortänderungen | 1.524 | 1.492 | 1.128 | +242 | 15 |

Nur der Vergleich mit Blind erfüllt beide Kriterien. Der Gewinn kommt vom Vergleich der Bestände. Bei Erhalt verschlechtert sich Long gegenüber Blind um 65 Treffer. Die explizite Referenz löst 2.048/2.048 und enthält sich bei allen 16 unbekannten Wörtern. Diese Zahl gehört zum programmierten Mengenpfad. Auch bei Blind bleibt dieser gesondert prüfbar.

Vor dem Öffnen der Zusatzantworten legt die Population ihre Wahl fest. Eine einzelne Handlung (a), eine Kombination (b) oder keine Zusatzfrage (skip) wird mit einem oder zwei Übungsdurchgängen kombiniert. Jeder der sechs privaten Verläufe lernt weiter. Der Fehler wird vor jeder Auflösung erfasst. Der PT11L-Schätzer gewichtet frühere Blockfehler mit Faktor 0,95 je Block. Ohne Vorgeschichte beginnt der Vergleich bei a1. Die Varianten mit voller Verzweigung vergleichen so auch abgelehnte Entscheidungen. Der ausgewählte Verlauf wird übernommen. Die Strategie wird hier gemeinsam gewählt, die Methoden innerhalb der Köpfe getrennt.

| Wahl auf denselben 128 Long-Ausgangsständen | Mittlerer Fehler erster Fall | Mittel aller 16 Fälle |
|---|---:|---:|
| a1 | 0,184120 | 0,159433 |
| b1 | 0,185262 | 0,159237 |
| skip1 | 0,185034 | 0,160207 |
| a2 | 0,183562 | 0,155369 |
| b2 | 0,185565 | 0,155347 |
| skip2 | 0,185034 | 0,156558 |

Die Rangfolge von a1 und b1 dreht sich 55 Mal um. Bei b1 gegenüber Verzicht mit gleicher Übungszahl geschieht das 59 Mal. Long wählt 16 Mal a1, 38 Mal a2 und 74 Mal b2. Short weicht 79 Mal ab. Die Langfristwahl nutzt nach dem ersten Block immer Wiederholung und verzichtet nie auf Hilfe. Ein Kostenvorteil ist damit nicht belegt.

## M4 und M6 · Was wuchs, was blieb wirksam?

Die [neuronale Variante](../src/vibeweights/method11m.py) nimmt neue Eingabeschlüssel auf. Nach jeweils zwölf hinreichend großen Prognosefehlern kann eine zusätzliche tanh-Einheit aus einer aktuellen Eingabe und einem früheren Ausgang entstehen. Alte und neue Modellvarianten lernen weiter. Nach mindestens 16 späteren Beobachtungen darf eine neue Variante die aktive ablösen. Die lineare Referenz bleibt verfügbar. Die Schwellen, der Aktivierungstyp und die Wachstumsheuristik sind Versuchsentscheidungen.

Bei Long entstehen in 32 Köpfen 239 private Einheiten. Einschließlich der Basisvarianten sind es 271 Modellvarianten, 303 Wechsel und 179 Rückgriffe auf eine früher aktive Variante. Am Schluss verwenden 22 Köpfe eine gewachsene Variante. Nutzung allein belegt keinen Vorteil.

| Verfahren | Gewählte Zusatzantworten | Für Vergleiche und Wahl insgesamt geöffnete Zusatzantworten | Übernommene Lernschritte beider Köpfe | Lernschritte mit Alternativen | Byte aller 16 Schlussjournale |
|---|---:|---:|---:|---:|---:|
| Long | 128 | 256 | 8.160 | 38.400 | 725.084 |
| Short | 93 | 256 | 6.628 | 38.400 | 686.086 |
| Fixed | 128 | 256 | 4.352 | 38.400 | 635.008 |
| Linear | 128 | 128 | 8.160 | 8.160 | 432.809 |
| Blind | 128 | 128 | 8.160 | 8.160 | 699.850 |

Ein Schritt zählt einen Aufruf des Lernens eines Kopfes. Der Aufwand pro Aufruf wächst mit der Zahl der Methoden. Kosten für Wiederherstellung, Revision und Prüfungen sind hier separat zu betrachten. Die Werte sind keine Messung von FLOPs oder Spitzenspeicher. Long erreicht nach den acht Blöcken 224, 351, 457, 607, 750, 910, 1.104 und 1.370 gemeinsame Treffer. Insgesamt gehen dabei 544 vorher richtige gemeinsame Antworten verloren. Diese Kurve vermischt wachsende Wortabdeckung und Lernen. Die allererste Prüfung umfasst auch noch unbekannte Wörter. Sie wird erst nachträglich auf eingefrorenen Ständen ausgeführt.

## Warum ein zweiter Versuch nötig wurde

Die getrennte Nachrechnung fand im Hauptversuch nur 503 positive Erhaltungsfälle. Long erkannte 95 davon und 1.364 von 1.545 Änderungen. Ständiges Verneinen hätte bereits 1.545 richtige Antworten ergeben. Deswegen folgten zwei vorab festgelegte Zusatzversuche mit **neuen Starts und ausgewogenen Klassen**. Ergebnisse verschiedener Reihen dürfen nicht direkt als Verbesserung derselben Population gelesen werden.

### Selbst gebildete Ausdrücke

[Plan](PT11M_DISCOVERY.md) · [Ergebnisse](evidence/pt11/discovery11m.json) · Starts 1621–1636. Je Start 32 Fälle für jede der vier Kombinationen der beiden Zielwerte. Alle lernen mit a1. Jeder Kopf erhält im [Suchverfahren](../src/vibeweights/discovery11m.py) nach jeweils 32 bestätigten Fällen Gelegenheit zu einem Vorschlag. Er sucht Kombination, Richtung und Schwelle bei minimalem bisherigem Klassifikationsfehler. Erst nach mindestens 16 neuen Vergleichen gegen die laufende neuronale Vorhersage darf der Vorschlag sie ersetzen. Frühere Programme können wiedergewählt oder als Eingabe genutzt werden. Die Prognose ist damit ein Hybrid aus neuronalem Kopf und gelernt ausgewähltem Rechenausdruck.

| Verfahren | Erhalt | Vergleich | Beide | Siege der Kombination |
|---|---:|---:|---:|---:|
| Compose | 2.040 | 1.876 | 1.869 | — |
| Nur einzelne Merkmale | 1.056 | 1.880 | 968 | 16/16 |
| Nur neuronale Köpfe mit Wachstum | 1.050 | 1.930 | 989 | 16/16 |

Compose gewinnt 901 bzw. 880 gemeinsame Treffer. Die zweite Aufgabe verliert gegenüber dem neuronalen Verfahren 54 Treffer. Von 128 Vorschlägen sind 73 verschachtelt, elf davon am Ende aktiv. Die Köpfe prüfen 214.834 Kandidaten gegenüber 2.934 bei einzelnen Merkmalen. Diese Mehrarbeit und die angebotene Operation Betrag einer Summe sind wesentliche Hilfen. In zehn Starts ist bereits der erste Vorschlag für Mengenerhalt der Betrag der Summe beider Änderungen.

### Was bleibt ohne diese Hilfe?

[Plan](PT11M_DEPTH.md) · [Ergebnisse](evidence/pt11/depth11m.json) · Starts 1641–1656. Nur Eingaben, Addition, Subtraktion und Multiplikation bleiben. Flat verknüpft ursprüngliche Merkmale, Deep kann vorherige Ausdrücke weiterverwenden. Beide verwenden dieselben Lernaufgaben und erhalten gleich viele Vorschläge.

| Verfahren | Erhalt | Vergleich | Beide | Differenz Deep | Siege Deep |
|---|---:|---:|---:|---:|---:|
| Deep | 1.354 | 1.876 | 1.244 | — | — |
| Flat | 1.222 | 1.864 | 1.113 | +131 | 7/16 |
| Nur neuronale Köpfe mit Wachstum | 1.034 | 1.916 | 957 | +287 | 10/16 |

Deep prüft 133.054 Kandidaten, Flat 117.214. 69 von 128 Vorschlägen verwenden frühere Ergebnisse. 13 von 32 Köpfen nutzen am Schluss eine solche Methode. Der Vergleich gegen die neuronale Variante erfüllt das Kriterium. Gegen Flat bleibt es offen. In den Starts 1645, 1652 und 1653 entsteht die Regel, dass das Quadrat der summierten Änderungen höchstens null sein darf. In zwei Fällen wird der Wert nochmals quadriert, mit identischem Wahrheitswert auf den geprüften Zahlen. Die gemeinsame Trefferzahl beträgt dort 116, 119 und 123 von 128. Das Verfahren kennt keine feste Tiefengrenze. Das Unterrichtsbudget erlaubt hier vier Vorschläge und nur die ersten drei können rechtzeitig genug Bestätigung erhalten. Die arithmetischen Bausteine und die Vorverarbeitung sind vom Versuch vorgegeben.

## M2 und M7 · Schutz, Wiederaufnahme und Entzug

Jede Revision bindet Schule, Modus, Eingabemodell, Herkunft, Bestätigungen, frühere Entscheidungen und den vollständigen privaten Lernstand an eine vom Host getrennt gehaltene Quittung. Der Host prüft die isolierte Eingabeprojektion gegen die ursprünglichen Gewichte. Es gibt keinen Schreibweg in die gemeinsame Basis. Ein Neustart berechnet die Geschichte mit den protokollierten Antworten erneut. Ein Entzug baut auch abgelehnte Alternativen, spätere Wahlen und gelernte Programme neu auf. Die ursprüngliche Fassung bleibt als getrennte Forschungsaufzeichnung erhalten. Der vertrauenswürdige Host muss die neue Quittung als gültig führen. Das Verfahren garantiert keine Löschung aller alten Kopien oder Schutz vor einem böswilligen Host.

In drei Reihen bleiben 48 Ausgangsmodelle und 49.152 geprüfte Altentscheidungen bei direkter Abfrage der vier alten Fächer erhalten. Derselbe Test läuft auch über die neue Population in allen Varianten. Im Hauptversuch stimmen 16 fortgesetzte Hauptläufe mit denen ohne Neustart und 32 Entzüge mit frischem Unterricht überein. Das frühe Entfernen eines Wortbelegs verändert 23 spätere Wahlen, das Entfernen eines späteren Unterrichtsbeispiels zwei. In den Zusatzreihen stimmen weitere 32 Entzüge. Einzelne Angebote, Konflikte, unzulässige Eingaben und veraltete Quittungen werden zusätzlich in Tests geprüft. Dies belegt die Isolation in diesem Aufbau. Die alten Köpfe liefen unter ihrer ursprünglichen Aufgabenkennung. Freie Wahl des zuständigen Experten ist hier offen.

## Reproduktion

Python 3.12, Standardbibliothek, aus dem Projektverzeichnis. Die Ordner für vollständige Journale müssen neu oder leer sein. Die [CI](../.github/workflows/pt11m.yml) erzeugt die Berichte neu und vergleicht sie byteweise.

```bash
set -eu
export PYTHONPATH=src
out=$(mktemp -d)
data=docs/evidence/pt11
python -m unittest discover -s tests -p 'test_*11m.py'
python scripts/trial_development11m.py --workers 2 --journal-dir "$out/logs" > "$out/development.json"
cmp "$out/development.json" "$data/development11m.json"
python tests/audit11m.py "$out/development.json"
python tests/replay11m.py "$out/development.json" "$out/logs" > "$out/replay.json"
cmp "$out/replay.json" "$data/replay11m.json"
python scripts/trial_discovery11m.py --workers 2 > "$out/discovery.json"
python scripts/trial_discovery11m.py --depth --workers 2 > "$out/depth.json"
for trial in discovery depth
do
  cmp "$out/$trial.json" "$data/${trial}11m.json"
  python tests/audit_discovery11m.py "$out/$trial.json"
done
```

Der [unabhängige Vorwärtslauf](../tests/replay11m.py) prüft 80 Journale und 20.480 Einzelentscheidungen des Hauptversuchs aus gespeicherten Gewichten. Er implementiert keine zweite Trainingsroutine. Die [Kontrolle der Zusatzreihen](../tests/audit_discovery11m.py) prüft Klassen, Zeitpunkte, Abhängigkeiten, Auswahl und Summen. Die Versuche ersetzen keinen langen freien Lehrblock. Als Nächstes folgt PT11N mit längerem, unterschiedlich geordnetem Unterricht und eigenen, bisher unzugänglichen Aufgabenfamilien. Keine produktive Übernahme oder Versetzung.
