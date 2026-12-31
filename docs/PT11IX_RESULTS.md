# PT11IX · Eigene Entscheidungen während des Lernens

[Vorabplan](PT11IX_PLAN.md) · [Lernender](../src/vibeweights/live11ix.py) · [Versuch](../scripts/live11ix.py) · [Tests](../tests/test_live11ix.py) · [Rohdaten](evidence/pt11/source11is/ix.json) · [Nachrechner](evidence/pt11/source11is/verify_ix.py)

## IX.1–4 · Wie eine Antwort wirksam wird

Der bisherige IS-Versuch hat die feste Vollprognose während der Kontakte ausgeführt und den gelernten Kopf am Ende bewertet. IX führt für jeden neuen Kontakt zuerst die bereits abgeschlossenen Belege in der ursprünglichen Reihenfolge zusammen. Dann bildet `Evidence.compile` mit der unveränderten IS-Kalibrierung die aktive Zeile. Deren Vorzeichen bestimmt die tatsächlich ausgeführte Antwort. Die feste Vollprognose für die gerade verfügbaren Geber wird als Vergleich vor der Auskunft festgehalten. Sie steht dem Lernenden nicht als zusätzliches Ziel zur Verfügung.

Bei einer Rückmeldung entscheidet ausschließlich die ursprünglich ausgegebene Handlung, was richtig oder falsch bedeutet. Im binären Versuch ist damit das Zielbit bekannt. Für die IS-Merkmale werden feste Vollprognose und Vergleichsprognosen ohne je eine Quelle auf der **heute verfügbaren** Gebermenge rekonstruiert. Nur diese Vergleiche ändern sich beim Entzug. Die frühere Handlung bleibt unverändert. Ein früherer Geber kann daher in der Geschichte eigener Handlungen erkennbar bleiben. Seine Gewichte und abgeleitete Vergleichswerte werden nach Entfernung für keine weitere Anwendung gespeichert.

Der Sofortlauf schließt jeden Kontakt direkt ab. Im verzögerten Lauf kommen nach der dritten Frage eines Blocks erst ihre eigene Auskunft und dann die zweite. Die erste trifft erst nach der ersten Frage des Folgeblocks ein. Am Ende werden die übrigen Auskünfte rückwärts abgeschlossen. Bis dahin offene Ereignisse beeinflussen weder die Gewichte noch den Ausfallzähler. Ein endgültiger Ausfall liefert kein Ziel. Zur Hälfte der regulären Kontakte entfällt ein zufällig bestimmter Geber. Nach zwei von vier zusätzlichen Kontakten entfällt der letzte.

## IX.5–6 · Sicherung, Wiederaufnahme und Entzug

Jede Ausgabe erhält eine zufällige 128-Bit-Kennung im UUID4-Format. Sie dient der Zuordnung. Der Empfänger prüft zusätzlich Tätigkeit, Position, Merkmal und Antwort. Nach der Wiederaufnahme können zuvor ausgegebene Vorgänge genau einmal abgeschlossen werden. Verschiedene Instanzen tragen verschiedene Kennungen. Diese werden im Messprotokoll ausgelassen. Die kanonische Sicherung enthält die Kalibrierung, eigene Anfangsbelege, verbliebene Quellen, ausgeführte Antworten und den Zustand jeder Rückmeldung. Für die Wiederaufnahme hält der Besitzer den aktuellen Prüfwert getrennt. Dies setzt einen vertrauenswürdigen Speicher für diesen Wert und eine einzige schreibende Instanz voraus. Unabhängig fortgesetzte Kopien, die Echtheit des Absenders und dauerhafte Speicherung bei Stromausfall sind nicht abgesichert.

Jeder Versuch wird durchgehend und mit Wiederaufnahme nach beiden Entzügen ausgeführt. Zufällige Vorgangskennungen unterscheiden sich zwischen Läufen. Das Prüfprotokoll vergleicht Handlungen, Verfügbarkeit, Größen und Gewichte. Nach jedem Entzug und zum Schluss entsteht unabhängig ein neuer IS-Empfänger aus den bezahlten Zielbits des Simulators. Die Anwendung der drei gespeicherten Gewichtsstände läuft zusätzlich in einem isolierten Prozess ohne Lernhistorie.

## IX.7 · Mehr beobachtete Treffer in allen acht Vergleichen

**20.531 gegenüber 19.870 Treffern auf 28.032 bekannten Folgen.** Die Bedingung für einen Vorteil wird in sechs von acht Zellen erfüllt. Ohne gestörte Geber erreicht IX bei neun Eingängen mit Verzögerung nur ein Unentschieden nach Starts. Bei 23 Eingängen mit sofortiger Rückmeldung gibt es trotz 22 zusätzlichen Treffern mehr Niederlagen als Siege. Keine Aktivierung.

Jede Zeile umfasst 64 Starts, je 56 eigene Handlungen auf vier Tätigkeiten. Je Zeile gingen 80 Auskünfte endgültig verloren. Die Spalten „anders“ und „richtig“ beziehen sich auf die übrigen 3.504 Vorgänge. Siege und Niederlagen vergleichen die Treffer je Start. Beide Eingangsbreiten verwenden unskalierte Unterrichtsmengen. Neun Eingänge haben gleichverteilte Beträge, 23 häufiger kleine Beträge. Die Breite ist damit nicht isoliert variiert. Dieselben Starts und teils identische Handlungen kehren in mehreren Zeilen wieder.

| Eingänge | Geber | Auskunft | IX richtig | Fest richtig | Anders | Siege / Niederlagen | Vorteil |
|---|---|---|---:|---:|---:|---:|---|
| 9 | passend | sofort | 2.733 | 2.655 | 518 | 30 / 24 | ja |
| 9 | passend | verzögert | 2.717 | 2.655 | 458 | 27 / 27 | nein |
| 9 | teils fremd | sofort | 2.641 | 2.497 | 708 | 44 / 16 | ja |
| 9 | teils fremd | verzögert | 2.623 | 2.497 | 654 | 38 / 18 | ja |
| 23 | passend | sofort | 2.485 | 2.463 | 636 | 23 / 31 | nein |
| 23 | passend | verzögert | 2.500 | 2.463 | 569 | 30 / 24 | ja |
| 23 | teils fremd | sofort | 2.412 | 2.320 | 762 | 33 / 20 | ja |
| 23 | teils fremd | verzögert | 2.420 | 2.320 | 704 | 35 / 26 | ja |

Die 661 zusätzlichen Treffer verteilen sich ungleich. Stabil +47, Umkehr +506, neue Richtung +135, eine Achse +75, Rückkehr −45, schleichend +66, verrauschte Auskunft −112, fehlende Auskunft −11. Gezählt wird die beobachtete Richtigkeit einschließlich falscher Mitteilungen im Rauschfall. Das misst keine saubere Trefferrate auf diesen Kontakten.

**Die erste Phase bleibt schwächer.** Mit beiden Quellen ergeben sich 7.472 zu 7.578, mit einer 10.203 zu 9.772 und ohne Quelle 2.856 zu 2.520. Unterrichtsdauer und Regellage ändern sich gleichzeitig. Diese Zahlen isolieren keinen Nutzen des Entzugs. Die feste Vollprognose erhält im letzten Abschnitt nur die unveränderten Anfangsbelege. Der nächste Vergleich sollte eine günstige fortlaufende Korrektur mit denselben verfügbaren Beobachtungen einschließen und den Zeitpunkt des ersten Entzugs unabhängig variieren.

## IX.8 · Kosten und Gegenprüfung

28.672 Entscheidungen, 640 endgültige Ausfälle. Der Live-Pfad kompiliert vor jeder Frage neu. Dafür werden 180.992 abgeschlossene Ereignisse nochmals durchlaufen, davon 99.328 bei Sofortantwort und 81.664 bei Verzögerung. Die statische Kontrolle benötigt für die Vorhersage keine früheren Kontakte. Die Arbeitszählung umfasst keine Prüfung oder Wiederholung. Die erneute Verarbeitung wächst bei langen Folgen quadratisch mit der Kontaktzahl. Die 4.096 Sicherungen belegen je 1.535 bis 3.118 Byte. Bei allen 2.048 Entzügen der verzögerten Serie waren noch Vorgänge offen, zusammen 3.072. Alle 6.144 Vergleiche nach den Entzügen und am Schluss im wiederaufgenommenen Arm stimmen mit dem Neuaufbau überein.

Die Schlussgewichte sind für identische Eingaben nach vollständigem Entzug unabhängig von Reihenfolge und Geberlage. Auf den wiederholt geprüften Endständen ergeben sich 4.308 von 12.288 vollständigen Dreiern und 8.540 von 12.288 Einzelaufgaben. Das ist eine Kontrolle der Übereinstimmung. Schon die vier Bedingungen mit gleichem Start und gleicher Breite liefern am Ende denselben Kopf. Die drei exportierten Zustände je Folge stimmen nach isolierter Anwendung in allen 512 Versuchen überein.

Der Nachrechner verwendet ausschließlich die getrennt geprüfte IS-Kalibrierung, die vorhandene IS-Referenz und die Standardbibliothek. Er bestimmt die Verfügbarkeit jeder Antwort direkt aus der Position im Dreierblock. Er reproduziert die 512 Protokolle mit sämtlichen Entscheidungsbits, Prüfergebnissen, Sicherungsgrößen und Kosten in 39,554 s. Die Wiederaufnahme selbst wird vom Versuch und den Tests geprüft. Der zufällige Kennungsinhalt wird im Rohprotokoll nicht nachgebaut.

Im Projektstamm mit Python 3.12, NumPy und `PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1` ausführen. Grundlage ist die unveränderte [IS-Messdatei](evidence/pt11/source11is/is.json). Der Versuch schreibt das deterministische Protokoll auf die Standardausgabe.

```sh
python -B -W error scripts/live11ix.py
python -B -W error -m unittest test_live11ix test_source11is
python -B -I -S -W error docs/evidence/pt11/source11is/verify_ix.py
```

14 neue Tests normal und mit Optimierung, 26 mit IS zusammen bestanden. Einschließlich absichtlich vertauschter und erneut eingespielter Antworten, doppelter Zustellung aus mehreren Threads, fehlerhafter Sicherungen und eines Neustarts mit offener Handlung in einem neuen Prozess. Keine übersprungenen Tests.

Der erste Volllauf mit Hashstart 21 benötigte 117,765 s. Die Wiederholung mit Hashstart 91 und `-O` dauerte 111,736 s. Beide Protokolle waren im direkten Bytevergleich gleich. Die gemeinsame lokale Prüfung von HT, HX, HY, IN, IU, IS und IX bestand mit 85 Tests in 5,396 s.

## Ergänzende Gegenprobe nach dem Hauptlauf

Der [zusätzliche Rechner](evidence/pt11/source11is/audit_live.py) rekonstruiert auf denselben Kontakten vor jeder Entscheidung die IF-Projektion sowie die Kombination der erlernten Quellenauswahl mit IF. Beide verwenden ausschließlich vorher verfügbare Auskünfte in ursprünglicher Reihenfolge und die dann noch vorhandenen Geber. Das ist hier möglich, weil das Zielbit aus einer ausgeführten binären Handlung und ihrer Richtigkeit folgt und die nächste Eingabe davon unabhängig ist. Diese Kontrollen wurden nach dem Hauptvergleich ergänzt. Sie sind keine weiteren bezahlten Aktionen oder Zeitmessungen.

| Verfahren | Beobachtete Treffer von 28.032 | Differenz zu IX |
|---|---:|---:|
| Unveränderte Vollantwort | 19.870 | −661 |
| IX | 20.531 | 0 |
| IF | 20.772 | +241 |
| Quellenauswahl mit IF | 20.851 | +320 |

[Alle acht Gruppen](evidence/pt11/source11is/ix_comparison.json) zeigen denselben Rang zwischen IX und den beiden nachgeprüften Verfahren. IF mit Quellenauswahl ist damit die vorrangige Referenz für die nächste Onlineprüfung. Der Vorteil des passenden Zeitmodells am Ende einzelner Kurse in IS reicht als Begründung für seinen Einsatz bei jedem Kontakt nicht aus.
