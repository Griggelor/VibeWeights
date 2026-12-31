# PT11KH · Geber gemeinsam prüfen und einzeln zurücknehmen

[Vorabkriterien](PT11KH_PLAN.md) · [Kommandozeile](../scripts/feedback11kh.py) · [KG](PT11KG_PLAN.md) · [Synthetische Demo](evidence/pt11/utility11jy/demo_kh.py) · [Tests](../tests/test_feedback11kh.py)

**Die Demo zeigt eine tatsächlich wirksame Übernahme und einen vollständigen Rückbau.** Im geprüften Beispiel wählt KG für A die Hälfte und für B ein Viertel. Beide zusammen verändern vier Gewichtszeilen. Ohne Geber stimmt der neue Eigenkopf einschließlich Klassentabelle bytegenau mit einer getrennten JV-Schulung auf dem vollständigen eigenen Unterricht überein.

## KH.1–2 · Start und Eingaben

Im Projektstamm mit Python 3.12 und NumPy 2.3.5. Die Demo benötigt keine eigenen Daten. Sie erstellt alle Beispieldateien und entfernt sie nach Abschluss. Zur Kontrolle gibt sie die gemessenen Antworten je Betriebsart als Trefferzahlen, die Wahl je Geber und den Hash des gemeinsamen Einsatzkopfs aus.

```bash
python -I -B -W error docs/evidence/pt11/utility11jy/demo_kh.py
python -I -B -W error scripts/feedback11kh.py --help
```

Für eigene Versuche zwei getrennte lokale Unterrichtsdateien im [JV-Format](PT11JV_RESULTS.md) verwenden. Je Zeile ein UTF-8-JSON-Objekt mit genau den Feldern `text` und `label`. Die erste Datei enthält den ursprünglichen Unterricht. Die zweite enthält ausschließlich später hinzugekommene Beispiele. Beide Dateien benötigen dieselben mindestens zwei Klassen und jeweils eine positive gerade Zahl an Beispielen pro Klasse. Zwei je Klasse in der ersten und vier in der zweiten Datei sind zulässig. Die Dateien werden getrennt nach Klassennamen und innerhalb jeder Klasse nach JO-Merkmalsvektoren sortiert. Wiederholte Vektoren werden auch bei anderer Schreibweise oder abweichender Klasse abgewiesen.

Beide Geber trainieren getrennt mit JV. Es werden nur die mit `export` erzeugten Pakete eingelesen. Die Klassenanzahl muss mit der des Empfängers übereinstimmen. Unterschiedliche Zeilenzahlen unterstützt der separate [KF-Versuch](PT11KF_RESULTS.md). Ein gleicher Umfang beweist keine semantische Übereinstimmung. Eine vollständige Kopie des ersten, späteren oder kombinierten lokalen Kopfs und zweimal derselbe Geberinhalt sind unzulässig. Das Werkzeug erkennt keine Überschneidungen einzelner Trainingsbeispiele mit einem Geber, dessen Unterricht es nicht erhält.

## KH.3 · Eigener Durchlauf

Die folgenden Aufrufe erwarten lokale Dateien für die beiden Geber und den Empfänger sowie eine JV-Fragendatei mit je einem Feld `text`. Alle Ausgaben benötigen neue Zielnamen. Dafür sind ein Dateisystem mit Hardlinks und vertrauenswürdige Eingaben erforderlich.

```bash
python -I -B scripts/transfer11jv.py train school-a.jsonl a.state
python -I -B scripts/transfer11jv.py train school-b.jsonl b.state
python -I -B scripts/transfer11jv.py export a.state a.jv
python -I -B scripts/transfer11jv.py export b.state b.jv
python -I -B scripts/feedback11kh.py initial.jsonl extra.jsonl joint --lab --source a.jv --source b.jv
python -I -B scripts/transfer11jv.py predict joint questions.jsonl
python -I -B scripts/feedback11kh.py initial.jsonl extra.jsonl only-b --lab --source b.jv
python -I -B scripts/feedback11kh.py initial.jsonl extra.jsonl local --lab
```

**Was der Empfänger entscheidet.** Der Bediener wählt die Quellen und aktiviert den Laborweg mit `--lab`. Die fest gebundene [KD-Datei](evidence/pt11/utility11jy/kd_fit.json) wird über ihre festgelegte Prüfsumme geprüft. Bei zwei Quellen prüft KG vor der Aufnahme der neuen Lektionen 25 Kombinationen am früheren Eigenstand. Die ausgewählte Kombination wird nach Einbeziehung der neuen Lektionen neu auf den aktualisierten Kopf angewandt. Bei einer Quelle wird nur mit dieser entschieden. Ohne Geber entsteht der neue reine Eigenkopf. Der Neuaufbau liest weder alte Einsatzordner noch frühere Entscheidungen.

**Ausgabe.** Die JSON-Zeile nennt unter `path` den tatsächlich ausgeführten Weg `pair`, `single` oder `local`. Die Liste `sources` verwendet bei zwei Gebern die von KG festgelegte Reihenfolge nach Gewichtsinhalt. Die Kennungen entsprechen der JV-Ausgabe bei `export`. Die Liste `policy` ordnet den beiden Kennungen in genau derselben Reihenfolge die Entscheidungen zu. Möglich sind Verzicht (`own`), ein Viertel (`quarter`), die Hälfte (`half`) oder eine pro Zeile von KD bestimmte Stärke bei doppelten (`kd2`) oder einfachen Kosten (`kd`). `extra_fixed` und `extra_lost` zählen bei zwei Gebern Korrekturen und Verluste auf den späteren Lektionen vor deren Einbeziehung. `changed_rows` zählt dagegen die am Ende wirklich vom neuen lokalen Kopf abweichenden Zeilen. `head` ist die SHA-256-Summe der Datei `head.jo`.

## KH.4–5 · Nachweis und Grenzen

Die vier synthetischen Klassen stehen für Farben. Zwei alte und vier neue Beispiele je Klasse verwenden unterschiedliche Farbwörter. A kennt passende Verknüpfungen für die ersten beiden Klassen, B für die übrigen. Die restlichen Geberzeilen stammen aus anderen Themen. Für die spätere Auswahl korrigiert die gewählte Kombination 16 Antworten auf 16 neuen Lektionen und verliert keine. Das sind Auswahlbelege. Die vier zusätzlichen Einzelwortfragen kommen weder im alten noch im neuen Eigenunterricht vor. Ihre Wörter sind jeweils in einem passenden Geberbeispiel enthalten. Es handelt sich um einen konstruierten Funktionsnachweis.

| Verfügbare Pakete beim Neuaufbau | Richtige Antworten auf vier weitere Fragen |
|---|---:|
| A und B | 4 |
| A allein | 2 |
| B allein | 3 |
| Keine | 1 |

Bei umgekehrter Geber- und Unterrichtsreihenfolge blieben Bericht, Gewichte und Namen identisch. Für die Einzelentzüge wurden dieselben Unterrichtsdateien in einem getrennten Arbeitsordner jeweils mit nur einer Quelle verwendet. Nach Löschen der synthetischen Unterrichts- und Geberdateien liefen die Vorhersagen in isolierten Prozessen mit den beiden kopierten JV-Einsatzmodulen, NumPy, den Fragen und den jeweiligen Einsatzdateien. Der gemeinsame Kopf hat SHA-256 `24183ab6460518a90e3b9b6c41e549e1324b7c0a4891288c501f131dc2dce452`.

Die temporäre Demo prüft neben positiven Antworten die Zuordnung der Auswahl zur richtigen Quelle. Negative Tests decken unter anderem fehlende Laborwahl, Klassenzahl und Gleichverteilung, Merkmalsdubletten, ungültige Pakete, Eigenkopien und bereits belegte Ziele ab.

```bash
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python -B -W error -m unittest test_feedback11kh test_pair11kg test_assess11kd test_outcome11kd
python -B -O -W error -m unittest test_feedback11kh
```

Linux, Python 3.12.16 und NumPy 2.3.5. Die separat gestartete Demo lief in 10,605 s. Sechs erste KH-Tests bestanden in 26,702 s. Nach Erweiterung der Prüfung auf rückstandsfreie Ausführung bestanden 49 kombinierte Tests in 32,263 s sowie sechs KH-Tests in 20,300 s unter Optimierung. Die Mengen überschneiden sich. Keine Auslassung, Warnung oder Zeitüberschreitung.

Ein Neuaufbau entfernt keinen früheren Einsatzordner. Bereits weitergegebene Kopien bleiben verwendbar. Die Dateiprüfung belegt keine Identität des Absenders. Die Demo verwendet keine reale Prüfgruppe. Sie liefert keine Schätzung der Wirkung auf unbekannte menschliche Anfragen und keine Freigabe zur aktiven Verwendung.
