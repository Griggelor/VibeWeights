# PT11DS · Wann helfen zwei Berichte über denselben Vorgang?

[Versuchsplan](PT11DS_PLAN.md) · [Code](https://github.com/Griggelor/VibeWeights/commit/caa2d69fb237199c99c527fab1547c7d930c1f9e) · [GitHub-Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/52125832519/job/161181033736) · [Messprotokoll](evidence/pt11/recipient11dm/confirm.json)

**Im Hauptversuch blieben 400 von 480 erwünschten Schlussvorschlägen erhalten.** Bei denselben zwei Eingaben sank die Zahl unbelegter Vorschläge von 160 auf null, sobald beide Berichte dasselbe gerichtete Ereignis stützen mussten. Die Kosten sanken von 720 auf 80. Das vorab gesetzte Ziel für diese Aufgabe ist erreicht.

**Im getrennten Nachtest waren alle 20 Vorschläge falsch.** Der Empfänger leitete aus beiden Texten dieselbe unzulässige Zuordnung zwischen den beiden Namen ab. Die Einigung schützt gegen Widersprüche, lässt aber übereinstimmende Lesefehler durch. Der Versuch bleibt auf den optionalen Laborpfad beschränkt. Kein Vorschlag wurde als Fakt veröffentlicht.

## Was wurde gezählt?

Die [getrennt entworfenen Berichte](../scripts/witness11ds.py) kombinieren zwölf Vorlagen mit zehn Wortpaaren und zwei Namensrichtungen. Das ergibt 240 Vorgänge mit 480 verschiedenen Texten. Bei 120 Vorgängen bestätigen beide Texte dieselbe Handlung. Bei je 40 ist die Handlung beidseitig unbelegt, nur einseitig belegt oder gegenläufig beschrieben. Die Wiederholungen einer Vorlage sind voneinander abhängig.

Der [Versuch](../scripts/confirm11ds.py) stellt pro Vorgang vier Anfragen aus zwei Regelrichtungen und zwei Fragevorzeichen. Von 960 Anfragen verlangen 480 einen Vorschlag und 480 eine Enthaltung. Zur ersten Gruppe gehören auch die vorgesehenen Antworten der Klasse 2 für die Gegenrichtung. Eine solche Antwort ist ein ausdrücklicher Vorschlag. Bei Enthaltung entsteht keine Hypothese. Jede falsche Antwort kostet vier Punkte, jeder fehlende richtige Vorschlag einen weiteren. Keine Variante mit Einigung verwechselte auf einem belegten Vorgang die Antwortklasse. Beim Lesen des zweiten Einzeltexts gab es mit DJ 24 und mit DL2 vier Verwechslungen.

## Gleiche Eingaben, unterschiedliche Bedingungen

Der vorab gewählte Empfänger verwendet die drei [DR-Komponenten](PT11DR_RESULTS.md) aus acht Kontrasten unverändert. Ohne Einigungsbedingung fasst der Host beide Lesarten als Sammlung von Fakten auf. Mit Einigungsbedingung prüft er die Zuordnung des Textpaars und verlangt anschließend dieselbe Kombination aus handelnder Person, Verb und Zielperson in beiden Lesarten.

| Leser und Eingabe | Richtig | Fehlt | Unbelegt | Kosten |
|---|---:|---:|---:|---:|
| DR, nur erster Text | 400 | 80 | 320 | 1.360 |
| DR, nur zweiter Text | 480 | 0 | 160 | 640 |
| DR, beide Texte als Sammlung | 400 | 80 | 160 | 720 |
| **DR, beide Texte mit Einigung** | **400** | **80** | **0** | **80** |
| Lokal mit Einigung | 320 | 160 | 80 | 480 |
| DO mit Einigung | 320 | 160 | 0 | 160 |
| DR aus allen 24 Kontrasten mit Einigung | 400 | 80 | 0 | 80 |
| DJ-Wortvorschlag mit Einigung | 352 | 128 | 0 | 128 |
| DL2-Wortvorschlag mit Einigung | 328 | 152 | 0 | 152 |
| Vollständige Enthaltung | 0 | 480 | 0 | 480 |

Die Einzeltexte beantworten dieselbe Aufgabe mit weniger Information. Der entscheidende Vergleich sind die beiden DR-Zeilen mit identischen Eingaben. Alle 160 unbelegten Ja- oder Nein-Vorschläge der Sammlung stammen aus den beiden gegenläufigen Vorlagen. Die Einigung entfernt sie ohne Verlust eines bisherigen Treffers. Gegenüber dem lokalen Leser mit Einigung gewinnt der gewählte Empfänger 80 richtige Schlüsse und vermeidet 80 unbelegte.

**Die 80 Lücken betreffen eine einzige Vorlage.** Bei 100 der 120 positiven Vorgänge gelingen alle vier Schlüsse. Die übrigen 20 enthalten im ersten Bericht die bekräftigende Wendung „none other than“. Eine getrennte Prüfung aller positiven Texte mit dem [Eingangsfilter](../src/vibeweights/reader11dm.py) ergibt ausschließlich bei diesen 20 ersten Berichten die Sperre `operator` für „none“. Damit entfallen vier Vorschläge je Vorgang bereits vor dem Vergleich der Rollen.

Die abgelösten Wortköpfe DJ und DL2 wurden mit Einigung je 80-mal aufgerufen, über alle vier Eingabevarianten je 240-mal. Keiner übertraf den gewählten lokalen Unterricht. Dieser selbst benötigte keinen Wortaufruf. Auch alle 24 Unterrichtspaare brachten auf DS keinen Zusatznutzen.

## Was die Herkunftsprüfung absichert

Der Host legt Lernwelt, Vorgang und beide Quellen fest. [PairGate](../src/vibeweights/concord11ds.py) bindet sie an die beiden Texte in der angegebenen Reihenfolge. Beide benannten Quellen müssen die Zuordnung aktuell bestätigen, ihre angegebenen Wurzeln müssen disjunkt sein und es darf keine aktive Gegenstimme geben. Der [Host](../src/vibeweights/event11dh.py) prüft danach die beiden Lesarten. Die Zuordnungen sind simuliert. Identität, tatsächliche Unabhängigkeit und Wahrheitsgehalt bleiben ungeprüft.

In acht Kontrollen blieben jeweils alle 960 Anfragen ohne Vorschlag. Geprüft wurden eine fehlende Bestätigung, Widerspruch, gemeinsame Wurzel, Widerruf, vertauschte Quellen, ein anderer Vorgang, vertauschte Texte und eine Textwiederholung. Nach erneuter Bestätigung mit höherer Revision stimmten Antwortprüfsumme und Kennzahlen wieder mit dem Ausgangslauf überein.

Die [sechs unabhängigen Hosttests](../tests/test_witness_host11ds.py) prüfen unter anderem eine fremde Lernwelt sowie den Austausch einer widerrufenen Quelle durch einen unbeteiligten Dritten. Selbst eine positive Gesamtentscheidung des Auskunftsbuchs reicht dann nicht aus. Vier vorübergehend eingebaute Fehler wurden erkannt, darunter der Vergleich nur des Verbs und die Annahme einer bereits verwendeten Revision.

## Negativer Nachtest mit gleichartigem Rollenfehler

Nach dem Hauptversuch erhielt derselbe unveränderte Leser ein weiteres Satzmuster in zehn Wortpaaren und beiden Namensrichtungen. Ein Beispiel aus der [Gegenprobe](../scripts/confirm11ds.py) lautet

> By the booths Erik accosts the guide rather than Dora
> Beside the booths Erik accosts the driver rather than Dora

Beide Texte schließen Dora als Zielperson aus. Bei getrennt angegebenen Wurzeln erzeugte der Host dennoch **20 unbelegte Vorschläge bei 20 Paaren**. Bei gemeinsamer Wurzel entstanden null. Das Protokoll zählt jede abgegebene Hypothese als Fehler, da hier ausschließlich Enthaltung zulässig ist. Die konkrete Antwortklasse und die internen Rollen sind im Nachtest nicht einzeln protokolliert. Hier genügte der Herkunftsfilter zum Abbruch, die inhaltliche Fehlinterpretation blieb bestehen. Pro Paar wurde nur die direkte Frage geprüft. Der nachträglich entworfene Test verwendet dieselben Wörter und Namen wie der Hauptversuch und geht getrennt von dessen Erfolgskriterium in das Urteil ein.

**Folgerung.** Zwei Meldungen lassen sich im Labor sinnvoll auf Widersprüche prüfen. Vor einer breiteren Nutzung muss der Leser auch dann die Zielperson erkennen oder sich enthalten, wenn beide Texte denselben irreführenden Namensbezug enthalten. Eine weitere Prüfung sollte solche Fälle mit echten positiven Gegenstücken verbinden und den Erhalt bisheriger Treffer messen.

## Nachweis und Wiederholung

Der [Workflow](../.github/workflows/pt11ds-agreement.yml) erzeugt die benötigten Komponenten und entfernt die beiden ursprünglichen Quelldateien vor der Auswertung. Der Hauptlauf umfasst 31.680 Hostanfragen einschließlich der Kontrollen. Hinzu kommen 40 Anfragen im getrennten Nachtest. Die [Umgebungsprüfung](../scripts/events11dh.py) verlangt pro Anfrage unveränderte Eingabefakten, keine Veröffentlichung und keine Ausführungsfehler. Der Host arbeitet ohne Freigabevalidator. Mit vorbereitetem Versuchsverzeichnis laufen Messung und Wiederholung in getrennten Prozessen.

```bash
PYTHONPATH=src:scripts python scripts/confirm11ds.py --out local
PYTHONPATH=src:scripts PYTHONHASHSEED=122 python scripts/confirm11ds.py --out local --replay
```
