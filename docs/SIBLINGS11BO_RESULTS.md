# PT11BO · Zwei getrennte Lerner mit gemeinsamer Basis

[Vorabplan](SIBLINGS11BO_PLAN.md) · [Einzelwerte](evidence/pt11/inquiry11bo/siblings.json) · [Versuch](../scripts/siblings11bo.py)

**Die getrennte Aufnahme ergab in allen 20 Linien bytegenau denselben Endstand wie das gemeinsame Lernen. Das Schutzziel wurde verfehlt.** Auf der dritten Stimme kamen netto 401 Treffer hinzu. Auf den ersten beiden Stimmen gingen 52 zuvor richtige Antworten verloren, auf alten Stimmen eine. Diese Verluste treten auch bei der gemeinsamen Aufnahme auf.

| Prüffälle | Empfänger | Nach Transfer | Gemeinsame Gruppe | Gewonnen / verloren gegenüber Empfänger |
|---|---:|---:|---:|---:|
| 6.000 alte | 5.861 | 5.860 | 5.860 | 0 / 1 |
| 8.000 erste und zweite neue Stimme | 6.805 | 6.761 | 6.761 | 8 / 52 |
| 4.000 dritte Stimme | 2.906 | 3.307 | 3.307 | 425 / 24 |

In sechs Linien gab es Verluste bei früheren neuen Stimmen. Die nachträgliche Aufteilung nach Aufnahmeentscheidung zeigt, dass auch abgewiesene Kandidaten für den Erhalt bisheriger Antworten wichtig sind. Bei 29 Begegnungen mit eigenem aufgenommenem Kopf ergaben sich ein Gewinn und 16 Verluste, bei elf ohne eigenen Kopf sieben Gewinne und 36 Verluste. Die Aufnahme eines Kopfes allein belegt nicht, dass er die frühere Antwort geliefert hat.

## Was unabhängig war

Versatz 600 und alle 20 Dreieraufteilungen der sechs vorhandenen Personen. Eine eingefrorene Basis pro Linie aus 900 alten Tönen. Beide Geschwister erhalten getrennte Kopien derselben Basis, dieselben 250 alten Reservetöne und denselben Bildleser. Der Empfänger bekommt nur die Lernpaare der ersten beiden neuen Stimmen, der Sender nur die der dritten. Die Kontrolle bekommt alle drei nacheinander. Eine gemeinsame Bildbank erlaubt wiederholte Bilder. Die wahre Ziffer bestimmt die künstliche Paarung. Weder der Sender noch der Empfänger bekommt die anderen Lernpaare oder Köpfe vor der jeweiligen Aufnahmeentscheidung. Die Trennung gilt für Funktionsargumente innerhalb eines Prozesses.

Die Frageindizes stimmen für alle Begegnungen mit der Kontrolle überein. Vor der dritten Stimme stimmen auch die Empfängerbytes überein. Der Sender kann bei der Aufnahme keine Konflikte mit den beiden anderen Stimmen berücksichtigen. Dass alle 20 Endstände dennoch gleich ausfallen, zeigt hier keinen zusätzlichen Nutzen der gemeinsamen Aufnahmeprüfung. Die gemeinsame Kontrolle nimmt mit der bestehenden BN-Gruppenregel nacheinander auf. Sie trainiert keinen einzigen gemeinsamen Ausgang.

| Begegnung | Aufgenommene Köpfe | Auskünfte | Davon für abgewiesene Kandidaten |
|---|---:|---:|---:|
| Empfänger, erste Stimme | 16 | 202 | 10 |
| Empfänger, zweite Stimme | 13 | 156 | 0 |
| Sender, dritte Stimme | 14 | 180 | 12 |

Die Geschwister zusammen und die Kontrolle separat benötigten je 538 simulierte Auskünfte. Von 20 Sendern lieferten 14 je eine [Kapsel](CAPSULE11BO_RESULTS.md) zu 5.232 Byte, insgesamt 73.248 Byte. Die sechs Linien ohne Übertragung bleiben enthalten. Die übernommenen Köpfe entschieden 2.568 der 18.000 Prüffälle ohne erneuten Unterricht oder Stimmkennung. Aufnahmen werden zwischen Linien wiederverwendet. Es gab keine neuen Personen.

## Nachvollziehen

Mit den [BN-Voraussetzungen](COURSE11BN.md) und freiem Ausgabepfad im Projektverzeichnis ausführen.

```sh
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python scripts/siblings11bo.py --out tmp/bo/siblings/siblings.json
python -m unittest test_siblings11bo test_capsule11bo test_hearing11bo test_expert11bn
```

Der lokale Lauf dauerte mit Python 3.12.16 und NumPy 2.3.5 insgesamt 17,209 Sekunden. Ein zweiter Lauf mit zusätzlicher Einzelbilanz der früheren Stimmen und `PYTHONHASHSEED=171` dauerte 15,324 Sekunden. Alle vorhandenen Berichtsfelder einschließlich Modellprüfsummen blieben identisch. Je Lauf 20 isolierte Neustarts mit gleichem vollständigem Ausgabefeld. Jede Rücknahme ergab die ursprünglichen Empfängerbytes. Alle 14 Tests bestanden in 0,969 Sekunden. Drei neue Gegenproben prüfen die Abgrenzung der Lernmengen mit markierten Beispielen, die Grenzen der gemischten Prüfung und das Scheitern bei früherem Einzelverlust trotz positivem Gesamtsaldo. Kein Windows- oder Studio-Test.

**Nächste Prüfung.** Vor der Übernahme unabhängig gelernter Köpfe die Zuständigkeit auf zurückgehaltenen Beispielen früherer neuer Stimmen prüfen und den zusätzlichen Speicherbedarf offenlegen. Die aktuelle Gruppe verwendet dafür nur die alte Reserve und Kontrollfälle des jeweiligen Kandidaten.
