# PT11LI · Was bleibt ohne Geber?

[LD](PT11LD_PLAN.md) erhält ein gemeinsames Nachfolgepaket mit [LE](PT11LE_PLAN.md), [LG](PT11LG_PLAN.md) und [LH](PT11LH_PLAN.md). Das korrigierte LD-Archiv enthält 87 Dateien. LI ergänzt je ein Modul, Skript und Testmodul für jeden der drei Versuche sowie eine [Offline-Demo](evidence/pt11/peer11kx/demo_li.py). Die bisherige Anleitung bleibt unter dem neuen Einstieg erhalten. Keine Bilder, fremden Originaltexte, nachträglichen Zeitmessungen oder echten Schülerzustände einpacken.

## Die kurze Demo

Python 3.12 und NumPy 2.3.5 verwenden. Bei Bedarf im vollständig entpackten Paket einmal `python -m pip install -r requirements.txt` ausführen. Für die Demo ist anschließend kein Internetzugang nötig.

```text
python -I -B -W error docs/evidence/pt11/peer11kx/demo_li.py
```

Drei Klassen künstlicher Signale haben jeweils mehrere Erkennungsmerkmale. Der Geber beherrscht je Klasse auch ein Merkmal, das nie in der lokalen Lehre vorkommt. Jede der drei Prüfaufgaben trägt eines dieser Merkmale und einen schwachen Hinweis auf Klasse null. Dadurch ist die rein lokale Antwort eindeutig.

1. Je Klasse zwei eigene Beispiele zur gegenseitigen Zuordnung und vier weitere zur Prüfung verwenden. Die Geberzeilen stehen in vertauschter Reihenfolge. Die erste lokale Klasse gewinnt durch das Angebot keinen Treffer. Nur die beiden anderen erhalten eine Gewichtsrichtung. Abbruch bei einer anderen Zuordnung.
2. Je Klasse alle sechs Beispiele lokal lehren. LG legt eine rein lokale Spur mit null Zusatz und eine zweite mit dem einmaligen Gewichtsbeitrag an. Zusätzlich bildet LE eine eigene harte Kontrollspur. LH speichert deren belegte Spalten und muss die LE-Statistik beim Laden bytegenau wiederherstellen.
3. Zwei neue isolierte Python-Prozesse starten. Einer erhält beide LG-Spuren, der zweite nur die mit `withdraw()` abgetrennte lokale Spur. Jeder bekommt dieselben zehn weiteren Lektionen mit je zwei Beispielen pro Klasse. Weder der Geber noch eine gesonderte Beitragsmatrix oder frühere Beispiellisten werden übergeben. Die alten Beispiele verbleiben ausschließlich für die getrennte Nachrechnung im Prüfprozess.
4. An allen elf Ständen die mitgeführte lokale Spur, den vor dem Neustart bereinigten Stand, die erst nach der jeweiligen Lektion bereinigte LG-Fassung und den über LH fortgeführten LE-Kopf gegen vollständige JO-Neulehre prüfen. Alle Pakete müssen bytegleich sein. Vor und nach den zehn Lektionen auf denselben drei lehrfreien Aufgaben lokal einen Treffer und mit Übernahme drei Treffer ohne Gleichstand verlangen.
5. Die Paarungen und Prüfsignale sind eigens für die Funktionsprüfung konstruiert. Drei Treffer zeigen hier, dass eine fremde Gewichtsrichtung selbst ohne das betreffende Merkmal im Eigenunterricht wirksam bleiben kann. Eine Aussage zur allgemeinen Wirksamkeit auf Sprachaufgaben erfordert gesonderte Evidenz. Der Schüler mit Übernahme enthält weiterhin fremde Einflüsse. Nur die abgetrennte lokale Spur dient dem vollständigen Rückbau. Frühere Kopien bleiben bestehen. Die Statistik ist sensibel. Beim Vergleich der beiden Zielstatistiken lassen sich die übernommenen Beiträge durch Subtraktion bestimmen. Ein gemeinsames Paket mit beiden Spuren enthält damit auch diese Information. Eine Prüfsumme kann unbeabsichtigte Änderungen erkennen. Sie garantiert keine vertrauenswürdige Herkunft. Nur eigene oder anderweitig vertrauenswürdige Lernstände verwenden.

## Bau und Abnahme

Für den vollständigen Pakettest ein lokales Dateisystem mit Hardlinks und ein freies Ausgabeziel wählen. Im Projektstamm ausführen.

```text
python -I -B -W error docs/evidence/pt11/peer11kx/package_li.py VibeWeights-PT11LI.zip
python -I -S -B -W error docs/evidence/pt11/peer11kx/check_li.py VibeWeights-PT11LI.zip
```

Der [Bau](evidence/pt11/peer11kx/package_li.py) verwendet die bestehende LD-Auswahl, friert die Testnamen aus allen enthaltenen Testmodulen neu ein und führt den Selbsttest aus einem frisch entpackten Verzeichnis aus. Dieser prüft die Dateiinhalte und die tatsächlich geladenen Tests. Fehler und ausgelassene Tests sperren die Ausgabe. Die LI-Demo gehört zum Selbsttest. Beim Bau laufen zusätzlich die vier bisherigen Demos KC, KH, KO und KU.

Der [Archivprüfer](evidence/pt11/peer11kx/check_li.py) bindet das Dateiverzeichnis des ursprünglichen korrigierten LD-Pakets und führt eine eigene Liste der Ergänzungen. Er kontrolliert die Inhalte gegen den Quellstand, die zwei erzeugten Dateien gegen den Bau und das Manifest gegen eine eigene Berechnung. Die Prüfung umfasst die Testnamen, den Demo-Einstieg und das vollständige rekonstruierte ZIP einschließlich Metadaten. Zusätzliche Daten außerhalb der Einträge müssen ebenfalls auffallen.

Der [Workflow](../.github/workflows/pt11li-check.yml) baut und prüft auf Windows und Ubuntu. Er veröffentlicht ein einziges Artefakt bei identischen ZIP-Prüfsummen. Eine lokale Simulation von Windows-Zeilenenden ersetzt die Plattformprüfung nicht. Im entpackten Paket startet `Test.cmd` unter Windows den vollständigen Selbsttest. Der identische Aufruf ohne Eingabepause lautet `python -I -B -W error selftest.py`.
