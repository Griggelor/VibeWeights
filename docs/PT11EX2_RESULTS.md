# PT11EX2 · Wiederholte Lesezugriffe auf den EX-Verbund

[Vorabplan](PT11EX2_PLAN.md) · [Lesezugriff](../src/vibeweights/cached11ex2.py) · [Gemeinsame Grenze](../src/vibeweights/durable11er.py) · [Versuch](../scripts/cached11ex2.py) · [Gegenproben](../tests/test_cached11ex2.py) · [Ausgangspunkt](PT11EX_RESULTS.md)

**Einsatzentscheidung.** Für mehrere Abfragen desselben unveränderten EX-Verlaufs lohnt sich ein lokal gehaltener Leser. Beim Wechsel der Revision fällt weiterhin die vollständige EX-Wiedergabe an. Das reguläre Register bleibt unverändert der Standard. Die Erweiterung schreibt weder in den Journalverlauf noch in Modellgewichte.

## Verwendung und Zuständigkeit

```python
from vibeweights.cached11ex2 import Reader

reader = Reader(registry)  # bestehendes EX-Register im laufenden Prozess
snapshot, path = reader.observe()
result = snapshot.branch.ask(scope, text, cue)
reader.clear()
```

Der Host muss nach jeder Änderung wieder lesen. Schon ausgelieferte Momentaufnahmen bleiben historische Antworten. Ein Leser gehört zu einem Prozess. Nach Neustart oder Fork einen neuen Leser anlegen. Ein geerbtes Objekt verweigert bereits vor dem Zugriff auf seine Sperre den Dienst.

Jedes Lesen prüft den Plan, beginnt dieselbe SQLite-Transaktion wie EX und liest den gesamten Journalinhalt samt Kettenspitze. Eine einzelne bestätigte Kopie darf wiederverwendet werden, wenn Registerpfade, Prozess, Plan einschließlich exakter Datentypen, Journalbytes, Spitze und die interne Prüfsumme über Kopie, Arbeitsdateiinhalt und Journal übereinstimmen. Der Leser gibt eine separate Kopie aus. Der Abgleich der Arbeitsdatei nutzt auch bei einem Treffer alle ER-Prüfungen. Ihr Inhalt kann das Ergebnis nie autorisieren. Bei Ausfall der Autorität gibt es keinen Ersatz aus dem Speicher.

Die Pfade heißen `verified` nach EX-Wiedergabe mit Speicherung, `hit` bei Wiederverwendung und `uncached` nach Wiedergabe ohne Speicherung. Ein Zähltest beobachtet direkt die Ausführung der sechs EX-Ereignisse beim ersten Lesen und nach dem Leeren sowie null Ereignisse beim Treffer. Die Voreinstellung begrenzt den einen Eintrag auf 1 MiB geprüften Inhalt, einstellbar von null bis 8 MiB. Gezählt werden Journal, Arbeitsdatei und lokale Darstellung des Ergebnisses samt Identität. Das ist keine RAM-Obergrenze. Python-Objekte, temporäre Kopien und SQLite kommen hinzu. Der Aufwand für Lesen und Prüfsumme wächst weiterhin mit der Dateigröße.

## Gegenprüfung

Eine unabhängige Prüfung fand am ersten Entwurf mehrere Fehler. Bei Revision null konnten die kanonischen Bytes für ein leeres Objekt oder eine leere Zeichenkette als leeres Ereignisprotokoll gelten. Ein späterer Auftrag scheiterte beim Anhängen. ER prüft nun den Binärtyp, eine kanonische Liste, nichtleere Ereignislisten und die Grundform der ER-Operationen vor der Wiedergabe. Ungültige Datentypen bei Übergabe oder Signatur brachen früher mit einem internen Typfehler ab. Sie liefern jetzt einen Eingabefehler mit verketteter Ursache. Die Arbeitskopie bleibt in diesen Fällen unangetastet.

Eine inhaltsgleiche Wörterbuch-Unterklasse im Herkunftsplan oder eine Liste anstelle eines Tupels konnte die JSON-Prüfung überstehen. Ein ersetzter Lexikonkopf in Wörterbuchform blieb durch die damalige Darstellung der Datenklassen unbemerkt. Der Leser prüft nun die Typen rekursiv und berücksichtigt auch intern abgeleitete Köpfe. Die Gegenprüfung bestätigte die Korrekturen einschließlich eines realen POSIX-Forks bei belegter Sperre. In der automatischen Suite simuliert ein geänderter Prozesswert diese Grenze. Ein separater isolierter Interpreter prüft den Neustart.

Weitere Gegenproben betreffen eine fremde Schreibtransaktion, offene Auswahl, Korrektur einer Sperre, EK- und Elternwechsel, Quellenentzug, zu kleines Speicherbudget, Rücknahme, geänderte Lehrerschlüssel, beschädigte Kopien und den Verlust der Autorität. Frühe Testfehler betrafen ein falsch maskiertes Nullbyte im simulierten Datenbankkopf und das Reparaturflag beim Erstellen einer leeren Arbeitskopie. Beide Eingaben wurden korrigiert.

## Messung

Wie in EX wächst nur die Historie eines aktiven Beitrags. Pro Messpunkt ein Warmlauf und fünf Messungen. Die Referenz liest über `Registry.read()`. Kalt bedeutet nach `clear()` im laufenden Prozess. Die Messung nach Änderungen umfasst die ersten Lesezugriffe auf die folgenden sechs Revisionen mit abwechselnder Auswahl und Aufnahme, davon die erste als Warmlauf. Jede Revision wird zusätzlich regulär gelesen, die Reihenfolge wechselt. Die Schreibzeit ist ausgeschlossen. Jede Ausgabe wird als vollständiges Portfolio und anhand von neun Rollenentscheidungen einschließlich Grund und Kopf geprüft. Nach dem letzten Entzug wird die zuvor gesperrte Altantwort wieder möglich.

Lokaler Teilbestand über 120ec81e, AMD EPYC 9V74, Python 3.12.16 und SQLite 3.55.0, ein Thread je numerischer Bibliothek. Kein exklusiver CPU-Zugriff. Die folgende Tabelle zeigt den ersten eigenen Lauf nach Korrektur der vier primären Gegenproben mit Hash-Start 7. Millisekunden als Median mit Minimum und Maximum. Der separate Archivlauf kann andere Zeiten aufweisen.

| Übergänge | EX | Nach Leeren | Treffer | EX nach Änderung | Leser nach Änderung |
|---:|---:|---:|---:|---:|---:|
| 8 | 11,52 (8,40–14,43) | 11,92 (7,49–12,23) | 1,13 (0,62–1,74) | 10,09 (8,76–12,93) | 9,80 (8,31–24,68) |
| 32 | 33,58 (22,11–35,36) | 32,13 (22,03–35,02) | 1,13 (0,89–1,17) | 34,67 (30,60–36,65) | 36,54 (34,73–39,13) |
| 128 | 80,61 (74,67–97,74) | 78,40 (75,24–118,25) | 0,98 (0,89–1,12) | 121,69 (83,96–134,50) | 116,16 (79,29–128,45) |

Bei 128 Übergängen benötigte der Treffer im Median etwa 1,2 Prozent der vollständigen Lesezeit. Bei Hash-Start 122 waren es 0,98 gegenüber 108,70 ms. Die Arbeitskopien umfassten 9.088, 28.372 und 105.560 Byte. Die Ersparnis betrifft wiederholtes Lesen bei gleichem Inhalt. Keine belastbare Beschleunigung nach einer Änderung. Die Auswahl der abwechselnd gemessenen Ereignisse, die geringe Stichprobe und andere Last auf der Maschine begrenzen Aussagen über kleinere Unterschiede.

Nach der zusätzlichen Normalisierung der Fehlerklasse bei fehlerhafter Übergabe und Signatur liefen die Messreihen erneut unter höherer Last. Bei 128 Übergängen mit Hash-Start 7 lagen die Mediane bei 286,06 ms für EX, 314,87 ms nach Leeren, 1,49 ms für Treffer und 479,54 bzw. 409,23 ms nach Änderungen. Beim zweiten Start lagen die Mediane für EX und Treffer bei 164,01 und 1,19 ms. Der große Unterschied absoluter Zeiten ist ein weiterer Grund, allein den Vergleich innerhalb desselben Laufs zu werten.

## Nachbau und Grenzen

```bash
export PYTHONPATH=src:scripts OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B -W error -m unittest tests.test_cached11ex2 tests.test_registry11ex tests.test_durable11er tests.test_portfolio11eu tests.test_origins11es
PYTHONHASHSEED=7 python -B -W error scripts/cached11ex2.py | sha256sum
PYTHONHASHSEED=122 python -B -W error scripts/cached11ex2.py | sha256sum
```

Zunächst 34 bestehende EX- und ER-Tests vor und nach der Aufteilung des Lesewegs, danach 70 Tests in 6,055 Sekunden und abschließend 71 einschließlich 15 neuer Tests in 7,510 Sekunden bestanden. Keine Auslassungen, Warnungen oder Abbrüche dieser Läufe. Die vier vollständigen Versuche dauerten 12,038 und 11,944 sowie 21,953 und 30,476 Sekunden. Das JSON auf stdout einschließlich Zeilenumbruch blieb bytegleich, SHA-256 `0d4508ebcfee376d7b0618d70a5f7124d14c1e0e5f0dae6a0c0ed2d0224fb972`. Laufzeiten stehen separat auf stderr.

Die Prüfsumme der internen Kopie dient der Erkennung unbeabsichtigter Verfälschungen. Angreifer mit Schreibzugriff auf Prozessspeicher, eine vollständig zurückgesetzte vertrauenswürdige Datenbank und gleichzeitiges Umschreiben der Konfiguration im Prozess sind außerhalb des Vertrags. Der nächste sinnvolle Vergleich variiert die Zahl gleichzeitig aktiver Beiträge und den Änderungsanteil unter kontrollierter Last.
