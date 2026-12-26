# PT11BL · BI1 · Wo das Geld und die Sekunden hingehören

[Vorabplan](READING11BL_PLAN.md) · [Früherer Versuch](PT11BC_RESULTS.md) · [Leser](../src/vibeweights/reading11bl.py) · [Auswertung](../scripts/reading11bl.py) · [Gegenproben](../tests/test_reading11bl.py)

**Ergebnis auf Entwicklungsdaten.** Der neue Leser erzeugt für die 27 bekannten Fachaufgaben 18 richtige Zahlen und neun Rückfragen an die richtige Stelle zum richtigen Feld. Die neun fremden Fragen werden abgewiesen. Die drei Autoren waren hier vollständig bekannt. Das ist eine Regression auf Entwicklungsdaten. Über die Aufnahme ins Studio entscheidet die getrennte Bestätigung. Der Leser enthält manuell formulierte Regeln. Weder Sprachgewichte noch Rechenvorschrift oder Rückfragegewichte wurden dafür trainiert.

| Maßstab | A | B | C | Falsche direkte Zahl | Fremdtexte abgelehnt |
|---|---:|---:|---:|---:|---:|
| Geschlossene BC-Grammatik | 0/9 | 0/9 | 0/9 | 0 | 9/9 |
| Leser BC, frühere Wertung | 9/9 | 8/9 | 5/9 | 1 | 9/9 |
| Leser BC, zusätzlich Feld und Empfänger | 8/9 | 7/9 | 5/9 | 1 | 9/9 |
| Leser BL, zusätzlich Feld und Empfänger | 9/9 | 9/9 | 9/9 | 0 | 9/9 |

## Nachweis vor und nach der Reparatur

Ausgang cdea7e46. Vor dem Eingriff lief `scripts/reading11bc.py` mit der ursprünglichen Auswertung. Dann wurden die erzeugten Frames einzeln untersucht. Der bisherige Leser gehörte nicht zum regulären Studio-Pfad.

- **C6, hohe Relevanz bei Aktivierung.** „Unter 50 Euro Warenwert“ wurde in `reading11bc.shipping` zum konkreten Einkauf. Die zweite Nennung als Freigrenze machte die fiktive Bestellung portofrei. Soll war eine Frage nach dem Warenwert. Ein unabhängiger Gegenfall mit 31 Euro erzeugte denselben Fehler. BL bindet beide Betragsschwellen als Tarifbedingungen, prüft ihre Übereinstimmung und lässt den Einkauf offen. Eine ungebundene Zahl füllt keine Restposition.
- **B6 und C4.** Die Gebühr hinter „darunter beträgt es“ blieb ungebunden. In C4 führte die Nähe der Versandfrage zum aktuellen Warenwert zu doppeltem Porto. BL wertet lokale Bindungen vor und hinter dem Betrag aus. Bei konkurrierenden Rollen folgt Ablehnung.
- **C2.** Die frühere Abstandswertung für zwei Sekundenangaben scheitert an konkurrierenden Haltewörtern. BL unterscheidet den Zeitpunkt des Stopps von der Beobachtungsdauer anhand der Formulierung im Teilsatz. Die Probe vertauscht zeitliche Reihenfolge und Satzstellung unabhängig.
- **A6, B3 und C1.** Unicode-casefold wandelt ß in ss um. Das frühere Muster enthielt weiterhin ß. Dadurch fehlte die konstante Fahrt im Frame. A6 und B3 fragten nach dem Halt statt nach Zeit bzw. Tempo. Der alte Zähler wertete beides als Treffer. BL normalisiert Vokabular und Eingabe gleich. „Konstant“ erlaubt einen anschließend genannten Stopp, „ohne Halt“ widerspricht ihm.
- **Weitere Gegenproben.** Vor der Implementierung lief der erste Stand der sechs neuen Testmethoden über einen temporären Import des BC-Lesers. 13 fehlerhafte Assertions und drei Fehler einschließlich Unterfällen. Der erste BL-Versuch nahm eine Frage nach dem gesamten Warenkorb mit Versand an. Die Portofrage muss jetzt auf die Versandkosten zielen. Zusätzliche Tests decken unter anderem fehlende und zugleich angegebene Werte, unzulässige Einheiten, widersprüchliche Regeln und eine Frage nach der Fehlerwahrscheinlichkeit ab.

## Wiederholung

Im Projektordner unter Linux mit Python 3.12.16 und NumPy 2.3.5 ausgeführt.

```bash
export PYTHONPATH=src:scripts PYTHONDONTWRITEBYTECODE=1
python scripts/reading11bc.py
python scripts/reading11bl.py
python -m unittest discover -s tests -p 'test_reading11bl.py'
python -m unittest discover -s tests -p 'test_*11bc.py'
```

Der direkte Auswertungspfad ist `strip_style` → jeweiliger Leser → `decide` mit geprüftem Elternstand und unveränderten fünf Gewichten. Für die Ergebnisprüfung gilt die absolute Toleranz 1e-8. Nur die Auswertung kennt die manuell ergänzten Sollfelder. Ein Fehler beim Entscheiden wird nicht als korrekte Ablehnung verbucht.

Acht neue Tests in 0,133 s und 18 BC-Tests in 2,434 s bestanden, ohne Überspringen oder Warnungen. Vier direkte Auswertungen im selben Prozess ergaben identische Wertungen bei 0,044 bis 0,298 CPU-Sekunden. Auch in drei neuen Prozessen mit PYTHONHASHSEED 0, 42 und 100 waren die sortierten Ergebnisse nach Entfernung der Laufzeit identisch. Eine zusätzliche Robustheitsprobe mit 5.000 zufälligen Tokenfolgen erzeugte keine unerwartete Ausnahme. Eine Folge „2 m/s Wie weit“ ergab einen unvollständigen Fahrt-Frame. Das prüft die Fehlergrenze, nicht die Erkennung beliebiger Fremdtexte.

Vor der getrennten Bestätigung eingefrorene SHA-256 des Lesers `ae6a7f6c0acb0c6db65487aaa79e8305bd394c8449c2cca594300cb52aa27635`.

## Einsatzgrenzen

Kurze deutsche Einzelaufgaben bis 500 Zeichen, ein bekanntes Vokabular und die drei BC-Familien. Beträge in Euro, Zeiten in Sekunden, Tempo in m/s und Fehler in Prozent mit bis zu zwei Nachkommastellen. Der Bloch-Vektor steht nach dem senkrechten Strich. Unbekannte Werte werden weiterhin nur über das ganzzahlige BC-Raster ergänzt. Untergrenze und Freigrenze müssen zusammenpassen. Eine einzelne Untergrenze ohne Nachweis des kostenlosen Versands wird abgelehnt. „Bestellung über 48 Euro“ gilt in der kaufmännischen Lesart als Bestellung im Wert von 48 Euro.

Der Leser prüft lokale Beziehungen und ausgewählte Widersprüche. Eine vollständige deutsche Satzanalyse fehlt. Unbekannte Wörter können verständliche Fragen ausschließen, bekannte Wörter können in unbekannten Kombinationen irreführen. Mehrstufige Tarife, Beschleunigung, mehrmalige Stopps, freie Korrektursätze und unsymmetrische Messfehler sind außerhalb des Vertrags. Geeignet für einen begrenzten Versuch mit überprüfbaren Angaben. Das Ergebnis belegt weder generativen Sprachtransfer noch Medienverarbeitung oder eine allgemeine Verlässlichkeit außerhalb der Prüffälle.
