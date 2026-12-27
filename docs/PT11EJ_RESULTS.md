# PT11EJ · Wiederaufnahme nach verlorener Antwort

[ED3](PT11ED2_RESULTS.md) · [Speicher](../src/vibeweights/durable11ej.py) · [Versuch](../scripts/durable11ej.py) · [Tests](../tests/test_durable11ej.py)

Die ED-Wertregel mit Start 0 benötigte acht neue Antworten nach Berichtigung der siebten Lektion. Der Lehrer verbuchte die erste Antwort und simulierte anschließend einen Timeout. Beim erneuten Aufruf lieferte er seine gespeicherte Antwort. **Neun Aufrufe führten zu acht Abbuchungen und acht Lehrerwirkungen.** Alle 18 Positionen und die gepackten Modellbytes stimmten mit dem von Anfang an korrekten Lauf überein. Der zweite Prozess schloss die Reparatur ab. Der dritte prüfte den Abschluss ohne Aufruf des Reparaturlehrers. Das Labor berechnet Ausgangslog und sauberen Kontrolllauf weiterhin separat aus den Versuchsdaten.

[Messbericht](evidence/pt11/transfer11eg/durable.json) · [Ausführung und Replay](https://github.com/Griggelor/VibeWeights/actions/runs/52153984540/job/161271254161)

## Vertrag

`Durable(path, budget, *ed3_args, session=kennung, create=True)` legt einen Auftrag exklusiv an. Der Aufrufer vergibt eine eindeutige Sitzungskennung und hält sie mit Plan, Ursprungshistorie, Korrektur, Schwelle und Gesamtbudget stabil. Nach einem Fehler öffnet er denselben Auftrag ohne `create=True` erneut. Pro Instanz ist ein Aufruf von `advance(teach)` zulässig. Ein unvollständiger Lauf bei erschöpftem Budget liefert `None`.

Vor dem Aufruf von `teach(key, index)` bestätigt SQLite den ED3-Stand mit einer offenen Reservierung. Diese zählt bereits zu `used`. Der Schlüssel bindet Sitzung und vollständigen bisherigen ED3-Stand einschließlich der offenen Frage. Ein erneuter Versuch verwendet denselben Schlüssel auch beim letzten Budgetplatz. Erst eine gültige Antwort ersetzt die Reservierung samt Präfix in einer Transaktion. Der Lehrer muss Schlüssel, Wirkung und Antwort seinerseits atomar speichern und bei Wiederholung dieselbe Antwort liefern. Im Versuch dient dazu eine zweite SQLite-Datei. Transportversuche können sich wiederholen und verursachen gegebenenfalls eigene Kosten.

Eine zusätzliche Gegenprobe hat eine Lücke aufgedeckt. Bei einer offenen Reservierung konnte ein inzwischen veralteter Zugriff den Lehrer erneut kontaktieren. Der bedingte Schreibvorgang erkannte den Konflikt erst danach. Die neue Vorprüfung vergleicht den aktuellen Stand vor der ersten Anfrage. Auch bei einer dazwischen eintretenden Änderung bleibt der Lehrer für die eindeutige Wirkung verantwortlich.

## Grenzen

Der Prüfwert neben dem Zustand erkennt versehentliche Änderungen. Wer die Datei samt Prüfwert ersetzen kann, kann auch alte gültige Stände zurückspielen. Schutz dagegen braucht einen getrennt vertrauenswürdigen aktuellen Versionsstand. Eine bedingte Aktualisierung verhindert das Überschreiben eines neueren Standes durch einen alten Zugriff. Der Versuch setzt einen aktiven Bearbeiter, vertrauenswürdige lokale Dateien und dauerhafte Schlüssel beim Lehrer voraus. Er prüft weder Stromverlust und Dateisystemschäden noch beliebige externe Nebenwirkungen. Ein einzelner Start belegt keinen Transfer auf andere Aufgaben.

## Lokale Wiederholung

Ein neues Ausgabeverzeichnis pro Versuch verwenden. Die sechs Tests prüfen zusätzlich einen harten Prozessabbruch vor der Antwort, ungültige Antworten, Budgetgrenzen, geänderte Daten, getrennte Sitzungen und einen veralteten Zugriff.

```sh
export PYTHONPATH=src:scripts OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -m unittest discover -s tests -p test_durable11ej.py
python scripts/durable11ej.py --out local-ej save
python scripts/durable11ej.py --out local-ej run
PYTHONHASHSEED=122 python scripts/durable11ej.py --out local-ej replay
```
