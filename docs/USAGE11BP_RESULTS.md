# PT11BP · Wann lohnt sich eine Lektion?

**Die prospektive Regel verfehlt das [vorab festgelegte Ziel](USAGE11BP_PLAN.md) bei allen drei Ankerzahlen.** Sie reagiert auf Aufgabenwechsel und schlägt reine Häufigkeit. Die Kosten einer falschen Übertragung können den Gewinn aus vielen zusätzlichen Treffern aufzehren. Kein Wechsel des Standards.

[Strommessung](evidence/pt11/upgrade11bp/usage.json) · [Korrektur und Neustart](evidence/pt11/upgrade11bp/usage_language.json) · [Auswahl](../src/vibeweights/usage11bp.py) · [Evaluation](../scripts/usage11bp.py) · [Tests](../tests/test_usage11bp.py)

## Kosten je 576 Anfragen

Arithmetische Mittel über 64 gepaarte Seeds und die drei Hauptbedingungen. Niedriger ist besser. Die Zufallsgruppen sind künstlich. Gezählt wurden einzeln ausgeführte spätere Lesezugriffe über den BO-Adviser, einschließlich Vetos. Die Prüfliste ist aus BO bekannt. Die Seeds variieren Anfragen und simulierte Auskünfte, keine unabhängigen Sprachkorpora.

| Strom | Deutsche Anker | Lokal | BO-Plan | Häufigkeit | Prospektiv | Mit BO-Grenze¹ |
|---|---:|---:|---:|---:|---:|---:|
| Wiederkehrend | 50 | 116,70 | 117,04 | 127,80 | 117,72 | 117,41 |
| Wiederkehrend | 75 | 136,44 | 135,33 | 149,57 | 144,09 | 138,27 |
| Wiederkehrend | 100 | 155,28 | 152,00 | 166,09 | 159,93 | 152,10 |
| Gleichverteilt | 50 | 123,30 | 123,63 | 135,31 | 123,92 | 123,81 |
| Gleichverteilt | 75 | 144,25 | 142,93 | 155,98 | 148,20 | 145,30 |
| Gleichverteilt | 100 | 158,06 | 154,69 | 169,19 | 161,26 | 156,83 |

¹ Explorativ nach dem ersten Lauf ergänzt. Der geerbte BO-Gewinn pro Nachbar begrenzt die prognostizierte Einsparung pro Zugriff. Alle Kosten der ersten vier Arme blieben pro Seed unverändert. Auch diese Variante unterbietet den BO-Plan bei 100 Ankern im wiederkehrenden Strom nicht.

Die Tabelle nimmt vorhandene Qualitätsdaten an. Benötigen BO und beide risikobasierten Regeln ein frisches Audit, kommen **je 48 Auskünfte** aus 24 simulierten historischen Paaren pro Strom hinzu. Die Kosten der Prüfung dieser Auskünfte sind unbekannt. Lokal und Häufigkeit brauchen keine Historie. Ohne Historie kaufen die risikobasierten Regeln nichts. Frühere Kosten für BO-Training und Tabellenerstellung sind ausgeklammert.

## Wirkung und Gegenbeispiel

Bei 100 Ankern in den drei wiederkehrenden Hauptbedingungen wählte die prospektive Regel an 484 von 960 Wechseln mindestens ein anderes Wort als mit dem vorherigen Fenster bei identischem verbliebenem Angebot. Der Algorithmus sieht die Phasengrenzen über den festen Takt. In den ersten 32 Zugriffen einer Phase wirken nur ältere Lektionen. Anschließend prognostiziert er den doppelten beobachteten lokalen Verlust. Für eine falsche Quelle setzt er fünf Punkte je erwartetem Zugriff an. BO-Historie und Budgetoptimierung entscheiden zwischen Verzicht, einer oder zwei Auskünften. Der Lehrer darf auch ein fehlendes Ziel bestätigen. Der lokale Filter kann die Übertragung verwerfen.

- 1.070 Auskünfte für 860 Lektionen. Bei 109 Käufen wurde später kein passender Nachbar mehr angefragt. 469 Käufe führten nie zu einer zugelassenen Übertragung, einschließlich der 109. Insgesamt 2.370 Zugriffe über akzeptierte Lektionen.
- 1.641 zusätzliche Treffer, kein verlorener Treffer. Gleichzeitig wurden **366 Lücken zu falschen Vorschlägen**. Damit steigen die Kosten um 1.070 − 1.641 + 4 × 366 = 893 Punkte über 192 Ströme. BO zahlte 326 Auskünfte für 956 zusätzliche Treffer ohne solche Fehlwechsel.
- Selbst bei sauberer Quelle schwankte die Differenz gegenüber lokal zwischen −34 und +61 Punkten bei 100 Ankern. 32 Ströme waren günstiger, 30 teurer, zwei gleich. Ein richtiges englisches Ziel kann über eine falsche Wortverbindung schaden. Bei 75 Ankern und plausiblen gemeinsamen Fehlern gingen zudem 26 zuvor richtige Antworten über 64 Ströme verloren.
- Die prospektive Regel prüfte 111.717 noch verfügbare englische Kandidaten gegenüber 19.008 im BO-Anfangsplan. Die zusätzliche diagnostische Neuberechnung mit dem Vorfenster ist hierin ausgeklammert. Der serialisierte Schülerzustand belegte im Mittel 347 gegenüber 243 Byte, hinzu kommen die gemeinsame Tabelle mit 50.187 Byte, 596 Byte Filter und 305 Byte Regel. Das sind kanonische Nutzdaten. Arbeitsspeicher, Energie, reine Latenz und Rechenzeit jedes Arms sind ungemessen.

Im JSON stehen pro Zelle Kosten in Seed-Reihenfolge, Summen je Phase, kumulierte Zähler sowie Sensitivität für Fehlerpreise 2, 5 und 10 bei unveränderter Auswahl. Die BO-Quellenumschaltung simuliert einen Bruch zwischen Audit und Unterricht. Sie wechselt nicht innerhalb eines Stroms. Die simulierten Quellenangebote werden einmal je Wort gezogen. Eine neue Anfrage löst keine weitere bezahlte Bestätigung aus.

## Korrektur im selben Schüler

Gezielt ausgewählter Mechanismustest auf dem 100er-Graphen, getrennt von der Kostenstudie. Ein falscher Bericht ordnete „aigle“ und „aquila“ zunächst „Falke“ zu. Die Korrektur desselben Berichts auf „Adler“ erreichte beide. Anschließend lernte der Schüler unabhängig „iron“ und schlug bei „fer“ nun „Eisen“ vor. Nach drei bezahlten Berichten erhielt ein neuer Python-Prozess im temporären Verzeichnis nur Lesecode, Tabelle, Regel, Filter, gespeicherte Evidenz und Textanfragen. Keine Lösungsdatei, kein Lehrer, kein Gesprächsverlauf. Alle 325 Ausgaben einschließlich Herkunft stimmten vor dem Widerruf mit dem gespeicherten Verlauf überein. Nach Widerruf der ersten Lektion entsprachen sie vollständig dem Kontrolllauf mit nur „iron“. Der Revisionszähler blieb bei vier.

Freie Texteingabe funktioniert hier als Wortsuche mit vorgegebener Sprache. Unbekannte Wörter bleiben unbekannt. „Un’aquila vola“ und „Abito a L’Aquila“ erzeugen für „aquila“ denselben Vorschlag „Adler“, auch beim Städtenamen. Das belegt die Grenze der Methode. Freie Satzgenerierung, kontextgerechtes Sprachverständnis, autonom entstandene Lernverfahren und Assimilation in Sprachmodellgewichte bleiben offen. Die Lektionen liegen als widerrufbare Einträge im SourceBook vor.

## Nachbau

Ab Repositorywurzel mit Python und NumPy, ohne Modellabruf. Neue Ausgabepfade verwenden.

```sh
export PYTHONPATH=src:scripts OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -m unittest discover -s tests -p test_usage11bp.py -v
python scripts/usage11bp.py --out usage.json
python scripts/language11bp.py --out usage_language.json
cmp usage.json docs/evidence/pt11/upgrade11bp/usage.json
cmp usage_language.json docs/evidence/pt11/upgrade11bp/usage_language.json
```

Linux x86_64, AMD EPYC 9V74, Python 3.12.16. Sechs Tests bestanden in 0,46 s, keine übersprungen, keine Warnungen oder Abbrüche. Gesamtlauf mit fünf Armen 45,93 s einschließlich Auswertung und Kontrollrechnungen. Der Nachbau mit PYTHONHASHSEED=116 lieferte in 47,15 s bytegleiche Ströme. Auch das Protokoll des isolierten Neustarts war bei Wiederholung bytegleich. Der nächste Versuch sollte den Schaden einer falschen Wortverbindung und die tatsächliche Änderungswahrscheinlichkeit getrennt von der Quellenqualität schätzen und an einer neuen Liste prüfen.
