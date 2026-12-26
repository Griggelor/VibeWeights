# PT11BI1 · Was der lokale Wortgenerator gelernt hat

**Primärlauf ohne Nachweis eines Zusatznutzens.** Schon der Vorunterricht führte bei allen vier Starts zu 20 von 20 richtigen neuen Funksprüchen. Am korrekten Präfix gab es unter 1872 nächsten Wörtern einschließlich Satzzeichen und Ende keine Korrektur und keine Verschlechterung. Die kontrastive Anpassung konnte sich trotz veränderter Zielverteilungen nicht weiter verbessern. Das [Vorabkriterium](LANGUAGE11BI_PLAN.md) ist verfehlt. Keine Übernahme.

**Explorative Störprobe.** Nach dem ersten beobachteten Deckeneffekt wurde zusätzlich die überholte Farbe in der alten Meldung doppelt genannt. Die jüngste Meldung blieb unverändert. Im Vorvergleich wurden 191 falsche nächste Wahlen unter 344 noch korrekten Präfixen korrigiert, keine richtige verschlechtert. Die weiteren Positionen nach einem ersten Fehler gingen in die Distillation ein, aber nicht in diese Korrekturbilanz.

| Vollständige Sequenzen einschließlich Ende | Primärlauf von 80 | Störprobe von 80 | Störprobe je Start |
|---|---:|---:|---|
| Zufallsgewichte | 0 | 0 | 0, 0, 0, 0 |
| Eingefroren nach Vorunterricht | 80 | 4 | 0, 1, 2, 1 |
| Wiederholte Direktbewertung | 80 | 4 | 0, 1, 2, 1 |
| Prüfverteilung allein | 80 | 55 | 14, 14, 15, 12 |
| Vertauschter Kontrast | 80 | 35 | 8, 11, 7, 9 |
| Begrenzter Kontrast | 80 | 69 | 19, 16, 16, 18 |
| Eingefroren mit erneutem Lesen im Test | 80 | 80 | 20, 20, 20, 20 |
| Nächstes Beispiel als Ganzes | 0 | 0 | 0, 0, 0, 0 |
| Kontrast und Beispielabruf | 80 | 76 | 19, 18, 19, 20 |

Jeder Start variiert Initialisierung und frühere Meldungen. Die 20 Sollantworten wiederholen sich. Bei der Störprobe gelangen mit Kontrast 37 von 48 normalen Meldungen sowie alle 16 Sperren und 16 Enthaltungen. Satzbau und Schiff stimmten 80-mal, erste Wahl und Grund je 69-mal. Ein Gegenbeispiel bleibt bei Start 15101. Die alte Meldung „Früher grün grün“ überstimmt bei Nera die neue rote Flagge. Die Antwort nennt Süd und Grün. Erneutes Lesen zur Laufzeit löste alle Fälle. Die einfache Lesehilfe ist in diesem Versuch damit stärker als ihre Übertragung in Gewichte. Auch die explorative Differenz zur Prüfverteilung allein beträgt bei Start 15103 nur einen Satz.

## Was tatsächlich ausgeführt wurde

Der [Wortgenerator](../src/vibeweights/language11bi.py) verwendet 73 470 lokale Float64-Parameter, drei Wortzählungen für beide Meldungen zusammen und einzeln sowie das letzte erzeugte Token. Die feste Startposition erlaubt alle 30 Ausgabetokens einschließlich Ende. Kein vorgegebener Satzanfang. Der Vorunterricht nutzt 52 kurze Beispieldialoge mit neutraler erster Meldung und Referenztext. Die [Studie](../scripts/study11bi.py) vergleicht danach pro Start 468 Positionen einer gemeinsamen freien Fortsetzung unter drei Vorwärtsrechnungen je Position. Jedes Verfahren erhält dieselben Präfixe und 40 Gradientenupdates. Die Gegenprüfung liest die jüngste Meldung zweimal. Diese Vorgabe kommt vom Versuchsaufbau. Es handelt sich um eine EpiC-Analogie mit begrenztem Log-Kontrast und einer extern konstruierten Lesehilfe.

Der isolierte Python-Prozess erhält nur Eingabewörterbuch, sortiertes Ausgabevokabular aus dem Vorunterricht, Gewichte, Reihenfolge und zwei Meldungen je Aufgabe. Die Prüfung kontrollierte die tatsächliche Prozessübergabe. Modellwechsel bei identischen Gewichten liefert exakt denselben Text. Ein synthetischer Gewichtstausch erzwingt bereits am ersten Schritt das Ende oder eine andere Wortfolge. Alter Stand und angepasster Stand wurden im selben Prozess wiederhergestellt. Referenzsätze und Abrufbeispiele sind dort nicht verfügbar. Abruf und Mischung laufen als separate Kontrollen im Prüfprozess. Die reine Beispielkopie kann konstruktionsbedingt keine vollständige neue Antwort treffen, erreicht aber 72 richtige Erstwörter von 80.

Das Modell lernt lokale Tokenübergänge und eine Zuordnung weniger bekannter Wörter. Die zweite Meldung enthält die nötigen Fakten ausdrücklich. Andere Formulierungen ändern auch unbekannte Füllwörter. Weder freies mehrturniges Sprachverständnis noch ein LLM, unabhängige Autoren, die BB-Linie oder Medien sind damit nachgewiesen.

## Nachbau

```bash
PYTHONPATH=src:scripts OPENBLAS_NUM_THREADS=1 python scripts/study11bi.py
PYTHONPATH=src:scripts OPENBLAS_NUM_THREADS=1 python -m unittest discover -s tests -p test_language11bi.py -v
```

Der lokale Lauf einschließlich acht isolierter Neustarts dauerte 9,85 Sekunden. Alle acht [Tests](../tests/test_language11bi.py) bestanden in 2,14 Sekunden. Die Messdaten trennen `primary` und `exploratory`. Nur der Primärlauf entscheidet über `advance`.
