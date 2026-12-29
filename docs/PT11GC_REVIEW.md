# PT11GC bis GE · Unabhängige Gegenproben

Geprüft wurden die neuen Laborpfade auf der Arbeitskopie ab `afaae656`. Die Gegenprüfung umfasst die Fragenwahl, die Bindung an tatsächlich bezahlte Folgen, die Wirkungsrechnung und den Entzug. Sie liefert keine Freigabe für eine aktive Population. Alle Daten stammen aus den synthetischen Versuchen.

## Vor der Reparatur reproduzierte Befunde

| Pfad | Eingabe und Abweichung | Relevanz und Nachprüfung |
|---|---|---|
| GC · `choices` | Bei acht verbleibenden Abschnitten und einer Gruppe ergeben sich 256 Nutzungen auf 20 Schlüssel. Die Berechnung schnitt 12,8 auf 12 ab. Bei 0,08 Zusatzwert je Nutzung blieb ein Kauf für eine Einheit aus, obwohl er 1,024 einbringt. | Hoch für Entscheidungen an der Gebührengrenze. Der Erwartungswert bleibt bis zur Entscheidung vollständig erhalten. Dieselbe Probe kauft jetzt. |
| GC · `read` und `episode` | Ein Anbieter verwendete dieselbe zulässige Liste bei jedem Abschnitt erneut. Bei identischer Wahl und identischer Folge zählte die Sofortliste im ersten Fall von Start 752 plötzlich 260 richtige und null falsche Anwendungen anstelle von 257 und drei. Die Auswertung sah zwanzigmal den letzten Abschnitt. | Hoch für Lieferanten mit wiederverwendetem Speicher. Der Standardgenerator lieferte bereits unveränderliche Tupel. Nach dem Kopieren an der Lesegrenze sind alle Ergebnisse identisch. |
| GC · `validate` | Bei einem doppelten Angebotsschlüssel war eine Stelle bereits bezahlt. Die Prüfung der offenen Stellen allein ließ die zweite Zahlung zu. | Mittel. FY verhinderte diese Eingabe schon im regulären Versuch. Jetzt lehnt die gemeinsame Prüfung das doppelte Angebot vor der Auswahl ab. |
| GE · `receive` | Bei acht Erträgen aus −3, −1, 0, 1 und 3 sind die Summen ±23 unmöglich. Die Prüfung des Wertebereichs allein akzeptierte beide. | Mittel. Der Test erzeugt alle erreichbaren Summen unabhängig und prüft die Nachricht am Empfänger. Beide Lücken werden jetzt erkannt. |
| GE · `Receiver` | Zwei aktive Beiträge zur gleichen Tätigkeit konnten im übergebenen Zustand trotz entgegengesetzter Richtung zugleich bestätigt sein. Auch gleichgerichtete Beiträge mit unterschiedlichen Stimmen wurden akzeptiert. | Mittel. Die reguläre Abstimmung erzeugte diese Zustände nicht. Der Konstruktor prüft jetzt die gemeinsame Beleglage aller wirksamen Beiträge. |

Alle fünf Fehler waren in den jeweils neuen Zwischenständen mit den verlinkten Gegenproben beobachtbar. Die Reparaturen liegen in den Fachmodulen und den Versuchsskripten. Die Gegenproben änderten keine Modellparameter.

## Reichweite der Nachweise

- [GC](../tests/test_guard11gc.py) vergleicht die freie Ausgabe mit allen 27 möglichen Restplänen für 35 Kombinationen aus Bedarf und Budget. Start 704 prüft echte Lehreraufrufe und ersetzt erst nach der Wahl die gesamte spätere Nutzung. Der Beleg bleibt gleich, die späteren Urteile ändern sich. Getauschte, zu frühe oder doppelte Urteile dürfen auch keine Teilbuchung auslösen. Im sechsten Fall von Start 752 werden aus den echten Auskünften, Ausgangsantworten und 640 einzelnen Nutzungen alle 19 Felder jedes Arms für beide Termine nachgerechnet.
- [Gemeinsames Budget](PT11GC_POOL_PLAN.md) wird direkt an der Auswahl geprüft. Eine unabhängige Aufzählung vergleicht in 225 Kombinationen je 36 Planpaare mit dem vollständigen erwarteten Ertrag. Bei Gleichstand zählt die kleinste Umverteilung. Beide Aufgaben enthalten dieselben Schlüssel und behalten ihre Erstkäufe. Ein doppelter Schlüssel innerhalb einer Aufgabe und ein unerreichbarer Gesamtpreis müssen scheitern. Diese Probe prüft den Optimierer. Den gesamten Paarversuch deckt sie nicht ab.
- [GD](../tests/test_guard11gd.py) trennt fehlende Beobachtung und beobachtetes Schweigen, vergleicht 27 Rückfallfälle und prüft die Lernrechnung an einem analytisch lösbaren Beispiel. Der Kurzlauf mit Kalibrierstart 13025 und Prüfstart 13153 protokolliert die echten FT-Aufrufe, die Lernbeispiele, den Neustart und die für alle Prognosen gemeinsamen informativen Fälle. Eine nur im Testprozess auf acht gesetzte Fallzahl fiel gegen vier tatsächlich informative Fälle auf.
- [GE](../tests/test_guard11ge.py) vertauscht Quelle, Inhalt und Empfänger bei gleichem Beleg. Exakt gegenläufige Beiträge heben sich zunächst auf. Nach neuem lokalem Lernen, Speicherung und Rücklesen bleibt der entzogene Teil auch bei einer folgenden Gegenstimme entfernt. Zwei absichtlich gegensätzliche Fragenpläne erreichen auf Start 14003 je 25 korrekte Anwendungen auf vollständig verschiedenen Positionen. Alle 25 Gewinne und 25 Verluste stimmen einzeln. Eine im Testprozess vorgenommene Ersetzung beider Mengen durch leere Mengen fiel auf.

Die beiden gezielten Veränderungen im Testprozess waren nach der jeweiligen Probe aufgehoben. Die Belegtests setzen einen vertrauenswürdigen Host für die Zuordnung von Quelle, lokalem Stand und tatsächlichem Verlauf voraus. Sie erkennen keine bewusst falsche Bestätigung des Hosts. Die Einzelfallprüfungen ersetzen weder die Nachrechnung der vollständigen Messreihen noch eine Prüfung aller früheren Projektteile.

## Nachbau

Python 3.12.16 auf der lokalen Arbeitskopie. Der erste Lauf prüft die unveränderten Vorläufer. Die beiden folgenden Läufe prüfen dieselben neuen Gegenproben bei geänderter Reihenfolge und Optimierung.

```sh
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
python -B -W error -m unittest test_guard11fz test_filter11ga test_reallocate11fy test_retarget11gb
PYTHONHASHSEED=122 python -B -W error -m unittest test_guard11gc test_guard11gd test_guard11ge
PYTHONHASHSEED=10 python -B -O -W error -m unittest test_guard11ge test_guard11gd test_guard11gc
```

15 von 15 Vorläufertests in 8,957 s. Nach den Korrekturen jeweils 19 von 19 Gegenproben einschließlich der gemeinsamen Budgetwahl in 1,596 s und 1,608 s. Keine Auslassung, Warnung oder Unterbrechung in diesen drei Läufen.
