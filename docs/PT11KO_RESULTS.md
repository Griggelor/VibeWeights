# PT11KO · Ein lokaler Lauf mit wirksamem Entzug

[Plan](PT11KO_PLAN.md) · [Laborprogramm](../scripts/live11ko.py) · [Vollständiges Beispiel](evidence/pt11/lease11kk/demo_ko.py) · [Tests](../tests/test_live11ko.py) · [Regler](PT11KM_PLAN.md)

**Ergebnis.** Auf 72 künstlichen Anfragen blieben 64 Antworten richtig, gegenüber 58 bei ausschließlich lokalen Vorhersagen. Der Geber reparierte sechs Antworten und zerstörte keine zuvor richtige. 24 Anfragen erforderten eine zweite Vorhersage, davon 16 für die beiden stillen Prüfungen und acht für den Einsatz. Im Test liefen Kalibrierung, KD-Zuordnung und Zusammenführung jeweils dreimal. Der tragbare Klassifikator lief zwölfmal für neun lokale und drei ergänzte Lektionen. In den übrigen sechs Lektionen wurde der Geberkopf gar nicht berechnet.

## Nachvollziehbarer Ablauf

Das Beispiel erzeugt pro Klasse zwei eigene Anfangsbeispiele und neun neue Lektionen mit je zwei Beispielen. In vier Klassen entstehen so 80 lokale Datensätze. Die Geber sind zwei über die JV-CLI separat gelernte und ohne Namen exportierte Pakete. Die vier Klassen der zweiten Version sind absichtlich ungeeignet. Ihre Wirkung im Versuch sagt nichts über die Zuverlässigkeit der Prüfung unbekannter Quellen im Allgemeinen aus.

| Runde ab 0 | Bereits aufgelöste Lektionen | Quelle | Aktion | Geänderte Gewichtszeilen |
| --- | ---: | --- | --- | ---: |
| 0 | 0 | A | Stille Prüfung | 4 |
| 1 und 2 | 0 | A | Rückmeldung abwarten | entfällt |
| 3 | 1 | A | Ergänzten Kopf einsetzen | 4 |
| 4 | 2 | B | Neue Version still prüfen | 0 |
| 5 und 6 | 3 und 4 | B | Rückmeldung abwarten | entfällt |
| 7 | 5 | B | Lokal bleiben | entfällt |
| 8 | 6 | entzogen | Lokal bleiben | entfällt |

Zwei Rückmeldungen treffen nach der letzten Runde ein. Beide fließen in die lokale Schulung ein. Der Entzug bleibt bestehen. Das Beispiel erstellt zusätzlich über die bestehende JV-CLI einen Vergleichskopf aus den 80 lokalen Beispielen. Beide Dateien des KO-Exports stimmen byteweise mit diesem Neuaufbau überein. Nach Entfernen der Lerndaten, Geber, Zwischenstände und des Vergleichskopfs beantwortet der abgelöste Kopf vier kurze Kontrollfragen im frischen Prozess korrekt. Die Begriffe sind aus der Lehre bekannt.

**Grenze des Nachweises.** Im ersten Versuch mit einfachen Farbnamen und einer Zahl änderte KD keine Zeile. Für die Funktionsprüfung wurde deshalb ein gezieltes Beispiel mit wiederholten Zahlen als Störmerkmal gewählt. Die sechs Reparaturen sind ein ausgewählter Testfall. Bei ausgelassenen Berechnungen ist die alternative Antwort unbekannt. Die gezählten Berechnungen sind keine Zeitmessung. Im exportierten Endstand bleibt ausschließlich der Eigenunterricht erhalten. Das Beispiel belegt weder dauerhafte Aufnahme eines fremden Wissensbeitrags noch einen allgemeinen Vorteil der Regel.

## Ausführen

Im Projektstamm oder im vollständig entpackten Testpaket mit Python 3.12 und NumPy 2.3.5. Das JV-Ausgabeverfahren benötigt ein Dateisystem mit Hardlinks. Das Beispiel arbeitet im temporären Verzeichnis und räumt seine erzeugten Dateien anschließend auf.

```bash
python -I -B -W error docs/evidence/pt11/lease11kk/demo_ko.py
python -I -B -W error scripts/live11ko.py --help
```

Eigene lokale JV-JSONL-Dateien enthalten ein Objekt pro Zeile, beispielsweise `{"text":"blue sky","label":"A"}`. Für den KD-Versuch muss jede Datei alle Klassen mit gleicher positiver gerader Beispielzahl enthalten. Über alle lokalen Dateien hinweg darf kein JO-Merkmalsvektor zweimal vorkommen. Eine bloße Änderung der Schreibweise genügt häufig nicht. Quellen mit `scripts/transfer11jv.py train` und `export` erzeugen. Nur vertrauenswürdige Pakete verwenden.

```bash
python -I -B scripts/live11ko.py start.jsonl Stand1 --lab --source A.jv --lesson L0.jsonl --lesson L1.jsonl
python -I -B scripts/live11ko.py start.jsonl Stand2 --lab --lag 1 --source A.jv --source B.jv --switch 2 --withdraw 3 --lesson L0.jsonl --lesson L1.jsonl --lesson L2.jsonl --lesson L3.jsonl
python -I -B src/vibeweights/deploy11jv.py Stand2 fragen.jsonl
```

Die Reihenfolge der Optionen `--lesson` gibt den Zeitverlauf vor. `--lag` zählt zusätzliche Schritte vor Freigabe einer Rückmeldung, standardmäßig null. `--switch` bezeichnet den ersten Schritt mit der zweiten Quelle. Zwei Quellen erfordern diesen Wechsel. `--withdraw` bezeichnet den ersten Schritt ohne Quelle. Ohne die Option wird die Quelle nach der letzten Vorhersage und vor den noch ausstehenden Rückmeldungen entzogen. Auch beim letzten Schritt ohne eigene Anfrage wird der Entzug verbindlich. Das Labor gibt einen zusammengefassten Ablauf aus. Es ist eine lokale Wiedergabe mit bereits beschrifteten Dateien. Die Prognosefunktion erhält vor der Entscheidung keine aktuellen Antworten.

Ein neuer Ausgabeordner enthält nur `head.jo` und `labels.json`. Frühere Ausgaben bleiben erhalten. Die lokale Klassentabelle enthält die Namen der Klassen. Gewichte und Tabellen sind keine Garantie für Anonymität. Der Bericht enthält weder Namen, Texte noch Dateipfade. Das Beispiel erreicht die aktive Population nicht.

## Prüfungen

Im Projektstamm unter Linux mit `PYTHONPATH=src:scripts:tests`, `OPENBLAS_NUM_THREADS=1`, `OMP_NUM_THREADS=1`. Der Aufruf `python -B -W error -m unittest -v test_live11ko` bestand mit elf Tests in 13,076 Sekunden. Die Tests erzwingen unter anderem eine doppelte Eingabe bei noch ausstehender Antwort, eine verspätete ungültige Klasse, identische Geber unter vertauschter Zeilenfolge und ein beschädigtes Modell. Sie prüfen alle lokalen Zwischenköpfe gegen separate JV-Neuschulung aus dem jeweils schon bekannten Präfix. Eine Änderung noch nicht freigegebener Beschriftungen lässt alle Prognosen vor ihrer Freigabe unverändert und verändert den Endstand nach Freigabe.

**Nach unabhängiger Gegenprobe.** Die erste CLI-Fassung akzeptierte mehrfach gesetzte Zeitoptionen und ließ die letzte Angabe gewinnen. Dadurch konnte sich der Entzug unbeabsichtigt verschieben. `--switch`, `--withdraw` und `--lag` dürfen jetzt jeweils nur einmal erscheinen. Ein erster kombinierter lokaler Teststart während der Ergänzung scheiterte am noch fehlenden Gegenprüfmodul. Mit vollständigem [Gegenprüfmodul](../tests/test_guard11ko.py) bestanden nach der Korrektur alle 17 Tests aus `python -OB -W error -m unittest test_live11ko test_guard11ko` in 18,708 Sekunden ohne Auslassungen. Der zweite künstliche Strom prüft auch einen Schaden, dessen Rückmeldung erst nach Entzug eintrifft.
