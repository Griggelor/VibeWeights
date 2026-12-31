# PT11IB, IE, II und IM · Einen selbst gelernten Preis nach dem Neustart weiterverwenden

[Vorabstand](https://github.com/Griggelor/VibeWeights/commit/ed21adf7) · [Plan](PT11IB_PLAN.md) · [Preiszustand](../src/vibeweights/recover11ib.py) · [FT-Lauf](../scripts/recover11ib.py) · [Tests](../tests/test_recover11ib.py) · [Belege](evidence/pt11/effort11hy/ib.json) · [Nachrechnung](evidence/pt11/effort11hy/verify_ib.py)

**Alle vier Gruppen setzen ihren Unterricht nach je zwei Prozessabbrüchen fort.** Die 96 Entscheidungen des Hauptwegs und die 32 Entscheidungen der zusätzlich bezahlten Lernreihe entsprechen bytegenau dem durchgehenden Lauf. In zwei von acht späteren Gruppenentscheidungen ändert der gelernte Preis tatsächlich einen Kauf. Die Zahl richtiger Teilantworten bleibt gegenüber der flexiblen GS-Wahl bei 1.770. Der zusätzliche Unterricht kostet 20 Einheiten. Ein Nutzen für die Trefferausbeute ist damit nicht belegt.

## IB · Was überlebt den Neustart?

[HW](PT11HW_RESULTS.md) setzte die flexible GS-Wahl fort. Hier erhält jede Gruppe zusätzlich eine eigene Vergleichsreihe ab denselben sechs Anfangsfragen pro Person. Sie hält in der ersten Periode mindestens eine Einheit zurück. Beide Wege geben in Periode zwei nur ihre eigenen Restmittel aus. Die [Lernregel aus IA](PT11IA_PLAN.md) erhält die öffentlichen Gebote vor der Wahl und die sichtbaren Treffer beider Wege. Pro Gruppe entsteht genau ein Trainingsbeispiel. Die vortrainierten Koeffizienten der getrennten IA-Auswertung kommen hier nicht zum Einsatz. Die Annahme, dass ein positiver geschätzter Vorteil eine Einheit Reserve rechtfertigt, stammt aus dem Versuchsaufbau. Die zwölf Koeffizienten folgen aus dem selbst erlebten Vergleich.

| FT-Starts | Sichtbare Treffer ohne / mit Reserve im Lernpaar | Schätzung positiv | Geänderte Käufe | Zahlung Hauptweg + Lernreihe | Richtige Teile im Hauptweg |
|---|---:|---:|---:|---:|---:|
| 46500–46523 | 88 / 88 | 0 von 2 | 0 | 20 + 8 | 464 |
| 46524–46547 | 106 / 121 | 2 von 2 | 1 | 16 + 4 | 483 |
| 46548–46571 | 108 / 103 | 0 von 2 | 0 | 16 + 4 | 414 |
| 46572–46595 | 106 / 113 | 2 von 2 | 1 | 16 + 4 | 409 |

Ab Periode drei läuft der erste Weg mit den dort erworbenen Lektionen und der neu gelernten Preisregel weiter. In Periode drei bleiben bei beiden positiven Schätzungen ohnehin je zwei Einheiten frei. Erst in Periode fünf verdrängt die Reserve jeweils eine andere Zuteilung. Die erste Gruppe liefert einen echten Nullfall. Ohne Unterschied bei den sichtbaren Treffern bleiben alle Koeffizienten null. Insgesamt verbucht der Hauptweg 36 eigene Zusatzfragen und 27 Übernahmen, die Lernreihe neun Zusatzfragen und neun Übernahmen. Eine Prüfung mit Kaufoption kann zwei Einheiten kosten. Die Rechnung umfasst die Käufe und Fragen nach der Einführung. Spendertraining, Anwendungen, Referenzläufe und verworfene Rechenarbeit sind darin nicht enthalten.

## IE und II · Reihenfolge, Abbruch und Konkurrenz

Die FT-Werkstatt öffnet die Räume, empfängt Angebote, kauft und wendet das Wissen in veränderter Reihenfolge an. Für Gleichstände gilt die vorab gebundene Teilnehmerliste. Über die 24 Hauptperioden kommt jede der 24 Anordnungen einmal vor. Jede Periode wird mit ihrer regulär angeordneten Referenz verglichen. Damit ist nicht jede Anordnung an jedem Zwischenstand untersucht.

Die Gruppen verwenden Quellenfolgen 2040–2043 und Budgetfolgen 1740–1743. Der Prozess endet je Gruppe in Periode zwei, drei, vier oder fünf einmal vor und einmal nach der SQLite-Bestätigung. Vor dem Abschluss sind beide Unterrichtswege der betreffenden Periode gemeinsam offen. Nach der Bestätigung weist der neue Prozess die Wiederholung der Periode ab. Zwei gleichzeitig gestartete Threads mit getrennten SQLite-Verbindungen bewerben sich dann um die nächste Periode. In allen vier Rennen beginnt genau einer die Berechnung. Die frischen Prozesse bestimmen zusammen 40 weitere Hauptentscheidungen selbst.

Die bestätigten Belege enthalten die beiden beobachteten Verläufe. Der Leser prüft die privaten GS-Belege über HW und leitet den Preis erneut aus dem damaligen Gebot und den sichtbaren Rückmeldungen ab. Er prüft Restmittel, Gewichte, persönliche Lektionen, befristete Übernahmen und Preisstand, bevor ein weiterer Raum öffnet. Damit darf auch kein fremdes Modell nachgeladen werden. Die abgeschlossenen FT-Fragen und Geberausbildungen werden beim Neustart nicht erneut bezahlt oder ausgeführt.

## IM · Entzug und Gegenprüfung

Eine eigene lokale Kopie erhält nur die ersten vier bestätigten Perioden. Der ausdrücklich verbuchte Entzug vor Periode fünf beendet die Preisverwendung in dieser Kopie. Die 32 Folgeentscheidungen stimmen mit der ursprünglichen HW-Werkstatt am selben Zwischenstand überein. Die Kopie zahlt 20 Einheiten, übernimmt sechs Beiträge und erwirbt 13 eigene Lektionen. Der Hauptweg zahlt für dasselbe Fenster ebenfalls 20 Einheiten, übernimmt sieben Beiträge und erwirbt zwölf Lektionen. Beide treffen 642 Teile. Sichtbar sind 398 Treffer nach Entzug und 393 bei fortgesetzter Preisverwendung. Eine gesonderte Ausführung der flexiblen HW-Wahl über alle sechs Perioden ergab für jede Gruppe exakt die ersten vier Hauptperioden und anschließend die beiden Perioden mit Entzug.

Der unabhängige Prüfer verwendet nur die Standardbibliothek und die archivierten Nachrechner für HW und IA. Er erzeugt den Unterricht erneut aus den Starts, zählt mögliche Zuteilungen vollständig auf und löst die Regression für ein Beispiel als exakten Bruch. Zwölf einzeln veränderte Kopien scheiterten, darunter falsche Modelle, vertauschte Empfänger, andere Treffer oder Entscheidungen, falsche Prozessangaben und ein wiederbelebtes Modell nach dem Entzug. Die Prozessabbrüche führt nur der Messlauf tatsächlich aus. Die Prüfsummen in derselben Datei schützen nicht gegen vollständigen Austausch. Unbestätigte Arbeit kann sich wiederholen. Keine externe Zahlung, kein Stromausfalltest und keine Aussage zu freier menschlicher Sprache. Kern und aktive Population bleiben unverändert.

## Nachbau

Linux, Python 3.12.16, NumPy 2.3.5 und SQLite 3.55.0. Acht Tests in 6,324 s und optimiert in 6,770 s bestanden. Keine Auslassungen, Warnungen oder unerwarteten Abbrüche. Der Messlauf benötigte 16,451 s. Die optimierte Wiederholung mit anderem Hash-Start ergab in 24,738 s dieselben 68.709 Bytes. Beide unabhängigen Prüfungen bestanden. Entwicklung getrennt mit FT-Starts 46860–46883, Quellenfolge 2055 und Budgetfolge 1755.

```bash
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1
d=docs/evidence/pt11/effort11hy
python -B -W error -m unittest test_recover11ib
python -B -O -W error -m unittest test_recover11ib
python -B -W error scripts/recover11ib.py | cmp - "$d/ib.json"
PYTHONHASHSEED=123 python -B -O -W error scripts/recover11ib.py | cmp - "$d/ib.json"
python -B -I -S -W error "$d/verify_ib.py"
python -B -O -I -S -W error "$d/verify_ib.py"
```
