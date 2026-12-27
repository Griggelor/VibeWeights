# PT11EB · Wann beschreibt ein wiederholtes Wort eine Person?

[Versuchsplan](PT11EB_PLAN.md#eb--auswahl-des-experten) · [Auswertung](../scripts/route11eb.py) · [Messdaten](evidence/pt11/selection11eb/selection.json) · [Prüflauf](https://github.com/Griggelor/VibeWeights/actions/runs/52142002224)

**Entscheidung.** Die gelernte Auswahl mit 60 wiederholten Beispielen erfüllt die vorab gesetzten Kriterien für den Laborvergleich mit [EA3](PT11EA_RESULTS.md). Sie löste 12 von 16 neuen Kontrastpaaren vollständig, EA3 löste 7. Bei 28 richtigen und vier offenen Satzformen gab es keinen falschen Vorschlag. Alle bisherigen Antworten blieben erhalten, einschließlich eines bekannten Fehlers in DY. Die aktive Population bleibt unverändert.

## Was die gelernte Auswahl beiträgt

Jedes Paar enthält einmal einen Verweis auf eine Person und einmal dieselbe Wortwiederholung als Nebenumstand. Bei „the one in amber“ kann die Farbe bestimmen, welche Person gemeint ist. Bei „under an amber light“ kann sie die Beleuchtung beschreiben, während beide Beteiligten schon mit Namen genannt sind. Nur wenn beide Ereignisse einschließlich ihrer Richtung stimmen, zählt das Paar als vollständig.

Der [Auswahlkopf](../src/vibeweights/select11eb.py) lernt aus Wortwiederholungen, Funktionswörtern und deren Position zu Namen und Verb. Namen und Handlung sind maskiert. Die Rollen selbst bestimmen die eingefrorenen Leser DU und DZ mit der vorhandenen Erweiterung für offene Eigenschaften. Für bekannte Eigenschaften und Texte ohne passende Wiederholung bleibt der bisherige Leser zuständig. Sperren greifen vor der Auswahl.

Bei einem Wert unter −0,15 bleibt es bei der direkten Lesart. Oberhalb von 0,15 prüft der Zusatzleser den Verweis. Im Zwischenbereich einschließlich der Grenzen darf bei zwei konkurrierenden Lesarten nur die übereinstimmende Antwort weitergegeben werden. Findet die vorbereitete Eigenschaftsprüfung keine Zuordnung, erhält der direkte Leser den Originaltext. Die Vorbereitung vereinheitlicht einige Einleitungen und versucht bei Mehrdeutigkeit die strengere Prüfung.

| Variante | Vollständige Paare von 16 | Richtig | Falsch | Offen | Fehlerkosten |
|---|---:|---:|---:|---:|---:|
| DZ | 3 | 18 | 5 | 9 | 34 |
| EA2 | 9 | 25 | 3 | 4 | 19 |
| EA3 | 7 | 23 | 2 | 7 | 17 |
| Gleiche Vorbereitung, Zusatzleser immer konsultiert | 10 | 26 | 2 | 4 | 14 |
| Auswahl mit umgekehrtem Vorzeichen | 3 | 16 | 7 | 9 | 44 |
| Kleine Auswahl mit 48 Lehrtexten | 12 | 28 | 0 | 4 | 4 |
| Hauptfassung mit 108 Lehrtexten | 12 | 28 | 0 | 4 | 4 |
| Vollständige Enthaltung, rechnerisch | 0 | 0 | 0 | 32 | 32 |

Eine fehlende richtige Antwort kostet einen Punkt. Ein falscher Vorschlag kostet zusätzlich vier Punkte. Die Tabelle misst Entscheidungsfehler. Laufzeit und Energiebedarf wurden hier nicht gemessen. Die gespeicherten Auswahlgewichte der Hauptfassung belegen 18.553 Byte.

**Zwei der fünf zusätzlichen vollständigen Paare lassen sich im direkten Vergleich der Auswahl zuordnen.** Bereits mit derselben Vorbereitung und ständig konsultiertem Zusatzleser stieg die Zahl von sieben auf zehn. Die gelernte Wahl korrigierte gegenüber dieser Variante zwei falsche Rollenentscheidungen bei beiläufigen Wiederholungen und verlor keinen Treffer. Die Zahl richtig gelöster echter Verweise blieb bei 13 von 16. In der Gegenprobe mit umgekehrtem Vorzeichen verschlechterte sich das Ergebnis auf drei vollständige Paare. Ein eigener Test bestätigte für ein Beispiel den Vorzeichenwechsel durch vertauschte Lehrantworten.

## Warum die kleine Fassung ausscheidet

Die [24 Lehrpaare](../scripts/course11eb.py) allein reichten auf den neuen Texten für dasselbe Ergebnis wie die Hauptfassung. Auf den acht älteren Listen gingen jedoch **vier verschiedene richtige Satzformen** verloren. Die beiden neuen Fehler sind in den vier Verlusten enthalten.

| Frühere Liste und nullbasierte Formnummern | Kleine Fassung gegenüber EA3 | Betroffene Varianten |
|---|---|---:|
| EA2, 2 und 11 | Falsche handelnde Person bei Farbe und Rolle | 24 |
| EA2-Kontrolle, 0 und 3 | Enthaltung bei Flussufer und Stadtplatz | 24 |

Beim Flussufer ist Zoe am Fluss. Nina grüßt Paul am Ufer. Die kleine Fassung ließ das Ereignis offen. Die Hauptfassung wählte die direkte Lesart und behielt Nina und Paul in der richtigen Reihenfolge.

Vor der Auswertung der neuen Proben kamen 24 bekannte EA-Formen, 16 EA2-Formen und 12 beziehungsweise 8 zugehörige Kontrollen zum Unterricht hinzu. Diese 60 Beispiele sind Entwicklungsmaterial. Ihre erneute Lösung prüft den Erhalt früherer Antworten. Über alle 126 älteren Formen mit 2.952 Varianten stimmten die Ereignisse der Hauptfassung mit EA3 überein. Dazu gehört auch die falsche Zuordnung in DY bei der ursprünglichen Form 19 mit zwölf Varianten. Die ältere Schwäche bleibt bestehen.

## Aussagekraft und offene Fälle

Die [neuen Prüftexte](../scripts/blind11eb.py) entstanden getrennt von Unterricht und Auswahlkopf. Ein dritter, für EC zuständiger Agent sah einen Ausschnitt und wirkte am Auswahlkopf nicht mit. Vor der Auswertung lagen die Gewichte beider Fassungen fest. Die Prüfung auf bekannte Formen nach Maskierung der Namen und des Verbs schloss kein Paar aus. Die 32 Satzformen stammen aus einer begrenzten kontrollierten Aufgabe. Die sechs Namensanordnungen und zwei Verben pro Form prüfen Stabilität und sind keine unabhängigen neuen Satzformen.

Die Auswahl trennte alle 16 Verweise von allen 16 beiläufigen Wiederholungen. Kein Wert lag im Unsicherheitsbereich. Tatsächlich auflösen konnte der Zusatzleser neun einfache und vier doppelte Verweise. Die vier offenen Formen erklären die Lücke zwischen Auswahl und Ereignis.

- Bei den Formen 12, 18 und 22 fiel die Wahl auf den Zusatzleser. Über „is clad in“, „working as“ gegenüber „serving as“ und „is on duty as“ fand er keine passende Zuordnung. Auch der direkte Leser enthielt sich.
- Bei Form 31 war der direkte Weg richtig gewählt. Zwei namentlich genannte Personen mit Berufsangaben und die spätere Erwähnung beider Berufe in einer Lesung führten zu keiner eindeutigen Rollenentscheidung.

Die numerische Umgebung führte je Variante 4.608 Anfragen aus. Jede der 384 Meldungen wurde mit drei Personenpaaren, zwei Regelrichtungen und zwei Fragevorzeichen geprüft. Die Hauptfassung lieferte 1.344 richtige Vorschläge. 192 erwartete Vorschläge fehlten. Bei den übrigen 3.072 Anfragen blieb die erwartete Enthaltung erhalten. In insgesamt 32.256 Aufrufen der sieben ausgeführten Varianten wurde kein Vorschlag als Fakt veröffentlicht.

## Wiederholung

Der [GitHub-Arbeitsablauf](../.github/workflows/pt11eb-selector.yml) baute die Komponenten mit Python 3.12 und NumPy 2.3.5 auf und bestätigte den bytegleichen Neustartvergleich. Lokal bestanden acht Tests zu [Unterricht](../tests/test_course11eb.py), [Prüftexten](../tests/test_blind11eb.py) und [Auswahl](../tests/test_select11eb.py). Dazu gehören erzwungene Uneinigkeit bei den Grenzwerten, Verneinung, der Flussuferfall und beschädigte Gewichte.

Nach Aufbau der Komponenten bis einschließlich DZ in einem frischen Ausgabeverzeichnis genügen die folgenden Schritte.

```bash
PYTHONPATH=src:scripts python scripts/route11eb.py --out local fit
PYTHONPATH=src:scripts python scripts/route11eb.py --out local run
PYTHONPATH=src:scripts PYTHONHASHSEED=122 python scripts/route11eb.py --out local replay
```

SHA-256 von `selection.json` ist `512f299e1cd393c8fa9ea7c08e535560b0b51f35e4e219bcc19d5de8534d2ae5`.

## PT11EB2 · Mehrgliedrige Einleitungen

[Auswertung](../scripts/wording11eb2.py) · [Neue Satzpaare](../scripts/phrases11eb2.py) · [Messdaten](evidence/pt11/selection11eb/phrases.json) · [Prüflauf](https://github.com/Griggelor/VibeWeights/actions/runs/52142783275)

**Auf den neuen Aufgaben gewann EB2 ein vollständiges Paar hinzu. Der einzige falsche Vorschlag blieb bestehen.** Die Erweiterung erfüllt damit das Kriterium für eine Verbesserung in diesem kleinen Vergleich. Der größere Gewinn von drei Paaren auf den bisherigen EB-Texten betrifft genau die drei offenen Verweise, die den Versuch ausgelöst hatten. Diese Texte zählen jetzt zum Entwicklungsmaterial.

Die [Regel](../src/vibeweights/phrases11eb2.py) stand vor dem ersten lokalen Lauf fest und wurde nach Auswertung der neuen Reserve unverändert gelassen. Die Gewichte blieben eingefroren. Nur bei einem Auswahlwert über 0,15 und fehlender Zuordnung im ersten Versuch darf EB2 zwei mit „and“ verbundene Beschreibungen kürzen. Dazu müssen unter anderem die letzten Verbindungswörter vor den Eigenschaften nach Abzug eines Artikels übereinstimmen. Eine Eigenschaft muss als bestimmter Ausdruck am Verb wiederkehren. Die Reihenfolge der Personen bleibt erhalten. Der bisherige Leser entscheidet erneut über die Rollen. Für eine bereits als mehrdeutig erkannte Bindung gibt es keinen zweiten Versuch.

| Material | Leser | Vollständige Paare | Richtig | Falsch | Offen | Fehlerkosten |
|---|---|---:|---:|---:|---:|---:|
| Bisherige EB-Texte | EB | 12 von 16 | 28 | 0 | 4 | 4 |
| Bisherige EB-Texte | EB2 | 15 von 16 | 31 | 0 | 1 | 1 |
| Neue Reserve | EB | 7 von 12 | 19 | 1 | 4 | 9 |
| Neue Reserve | EB2 | 8 von 12 | 20 | 1 | 3 | 8 |

Auf der neuen Reserve blieben nach Abgleich mit den bekannten Texten alle zwölf Paare erhalten. Bei drei Formen lieferte der zweite Versuch eine Rollenentscheidung. Nur bei „earning a living as a tailor“ gegenüber „employed as a baker“ schloss er eine Lücke. Beim Piloten und bei der Farbe Purpur hatte der direkte Leser bereits richtig entschieden. Auf den acht älteren Listen änderte sich keine Bewertung. Die bisherige EB-Form 31 blieb offen.

### Warum am Kai die falsche Person grüßt

> with Nina on duty at the quay and Paul waiting by the pier the one at the quay salutes Zoe

Nina steht am Kai. Der Leser schlug Paul als handelnde Person vor. Der Auswahlwert von rund 0,65 lag deutlich im positiven Bereich. Die erste Eigenschaftssuche blieb jedoch bei „duty“ und „waiting“ stehen. Die zweite Prüfung verwarf die Kombination „at“ und „by“. Damit entschied der direkte Leser auf dem ursprünglichen Text. Der Pfad `missing` bezeichnet hier die fehlende Verweisbindung und kann trotzdem einen falschen Vorschlag liefern.

Eine ergänzende lokale Gegenprobe nach dem Hauptlauf variierte nur Pauls Ortsangabe und den Verweis. Sie ist getrennt von den zwölf gewerteten Paaren zu lesen.

| Pauls Ortsangabe | „the one at the quay“ | Verweis auf Paul am Steg | Ausgeführter Weg |
|---|---|---|---|
| „waiting by the pier“ | Paul, falsch | Paul, richtig | direkter Rückgriff |
| „waiting at the pier“ | Nina, richtig | Paul, richtig | erneute Auflösung |

Für die nächste Prüfung sollten beide Verweise bei gleichbleibenden Beschreibungen systematisch wechseln. Ein Erfolg liegt erst vor, wenn der Vorschlag mit der gemeinten Person wechselt. Zusätzlich braucht es Gegenfälle wie „interested in purple“ gegenüber „dressed in purple“. Das gemeinsame Wort „in“ allein belegt keine Kleidungsfarbe.

Drei weitere neue Formen blieben offen. Bei Hütte und Deck sowie Ausbildung und Beruf fehlte eine passende parallele Einleitung. Bei der Gärtnerrolle im Film blieb die Bindung mehrdeutig. Alle zwölf beiläufigen Wiederholungen wurden direkt richtig gelesen.

Die numerische Umgebung führte für beide Leser zusammen 9.216 Anfragen auf dem Entwicklungsmaterial und 6.912 auf der neuen Reserve aus. Bei EB2 auf der Reserve gab es 960 richtige Vorschläge, 192 fehlende und 48 Vorschläge für ein falsches Paar. Alle 48 gehen auf dieselbe Satzform am Kai zurück. Kein Vorschlag wurde veröffentlicht.

Der [Arbeitsablauf](../.github/workflows/pt11eb2-phrases.yml) bestätigte Messung und Neustartvergleich. Nach dem Aufbau der EB-Gewichte genügen folgende Aufrufe.

```bash
PYTHONPATH=src:scripts python scripts/wording11eb2.py --out local run
PYTHONPATH=src:scripts PYTHONHASHSEED=122 python scripts/wording11eb2.py --out local replay
```

SHA-256 von `phrases.json` ist `2bb97dba328960bee2fa420ee528a2bb71b1c1815309d1cca7a2a33f5badcc2e`.
