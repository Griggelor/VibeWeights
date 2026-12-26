# PT11BX bis PT11CE · Nachbau und Einstieg

[Übergabe](MODULAR_COMPETENCE_TRANSFER.md) · [Cale-Prüfung](CALE_TRANSFER.md) · [Vorhaben](BACKLOG.md) · [Prüfprotokoll](evidence/pt11/receipt11bx/verification.json) · [Code](https://github.com/Griggelor/VibeWeights/commit/a319c95c279431676dd2a811e4f805196ca1b7c1) · [GitHub](https://github.com/Griggelor/VibeWeights/actions/runs/52023642219)

Vom aktuellen Zweig `research/pt11bo-inquiry` einschließlich der Messdateien ausgehen. Jeder Bericht ist ein abgeschlossener Vergleich mit Ergebnissen für und gegen die Hypothese. Eine als falsch gekennzeichnete Forschungshypothese ist kein Fehler der Ausführung. Alle acht Studien laufen außerhalb des Studio-Standards. Es werden keine Qwen-Gewichte, Konten oder Server benötigt.

| PT11 | Frage | Ergebnisse |
|---|---|---|
| BX | Können Empfänger gemeinsam prüfen, übernehmen und selektiv widerrufen? | [Verbund und Laufzeit](PT11BX_RESULTS.md) |
| BY | Welche Teile eines geänderten Ausgangs lohnen den Versand? | [Teilmenge oder vier Bit](PT11BY_RESULTS.md) |
| BZ | Verschwindet Wissen bei der Entfernung bevorzugter Einheiten? | [Abruf und Sonde](PT11BZ_RESULTS.md) |
| CA | Sind über mehrere Einheiten verteilte Richtungen gezielt veränderbar? | [Kausaler Eingriff](PT11BZ_RESULTS.md) |
| CB | Gelingen wirklich neue Folgen nach einem Faktenwechsel? | [Wiederholte Anwendung](PT11CB_RESULTS.md) |
| CC | Ist der Eingriff mehr als eine gemeinsame Verschiebung? | [Alle Permutationen](PT11CC_RESULTS.md) |
| CD | Welche Daten tragen zur Verbesserung bei? | [Gekreuzte Kalibrierung](PT11CC_RESULTS.md) |
| CE | Bleibt die Wirkung mit verdeckten Eingabekoordinaten und zufälligen Beobachtungen erhalten? | [Robustheit](PT11CC_RESULTS.md) |

## Ohne Mediendaten

In einer frischen Arbeitskopie ab Projektwurzel unter Linux. Vergleichsumgebung Python 3.12.16 mit NumPy 2.3.5. Pro Lauf ein neuer Zielordner.

```bash
export PYTHONPATH=src:scripts PYTHONUTF8=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
unset OPENBLAS_CORETYPE NPY_DISABLE_CPU_FEATURES
python -m unittest discover -s tests -p 'test_*11bx.py'
python -m unittest discover -s tests -p 'test_*11by.py'
python -m unittest discover -s tests -p 'test_*11bz.py'
python -m unittest discover -s tests -p 'test_*11c[a-e].py'
python scripts/replay11bx.py --out tmp/synthetic-bx --synthetic --jobs 3
```

Der [Nachbau](../scripts/replay11bx.py) prüft in diesem Modus sechs Studien. Für die strengere Einzelprüfung dieselbe Umgebung verwenden und `python scripts/robust11ce.py --out tmp/ce/robust.json` ausführen. Die Datei enthält jeden Modellstart und jede Neuzuordnung. Vergleich mit [robust.json](evidence/pt11/robust11ce/robust.json). Für schnelle Eingriffstests reichen [die kontrollierten Rechenbeispiele](../tests/test_subspace11ca.py).

## Mit unveränderten AY-Daten

Die Datenquelle, das befristete Archiv und die Prüfsumme sind im [vorigen Nachbau](COURSE11BP.md) angegeben. Das verwendete Archiv war bis 30. Dezember 2026 um 18:58 UTC verfügbar. Danach ist ein identischer lokaler Bestand oder der Neuaufbau nach [AY](COURSE11AY.md) erforderlich. Der gemeinsame Lauf besorgt keine Dateien aus dem Netz. Die in Git enthaltenen BW-Messwerte dienen der Abstammungskontrolle von BX.

```bash
PYTHONHASHSEED=222 python scripts/replay11bx.py --data data --out tmp/full-bx --jobs 5
```

Acht Meldungen mit `match` und abschließend `comparison.json` werden erwartet. BX wird zuerst ausgeführt. CA prüft die gerade neu erzeugten BZ-Gewichte. Bei fehlgeschlagenem Teilprozess, Standardfehlerausgabe, Zeitüberschreitung von 600 Sekunden je Teilprozess oder abweichenden Werten bricht der Nachbau ab. Bei `--jobs 1` laufen alle Studien nacheinander. Nur die eigentlichen Zeitfelder aus BX und CB sind vom Vergleich ausgenommen. Das Laufzeitkriterium von BX wird weiterhin verglichen. Modellprüfsummen und numerische Entscheidungen hängen von BLAS, CPU und NumPy ab. Abweichende Plattformen separat prüfen.

## Verifikation und Abgrenzung

- Lokal bestanden die 44 neuen Tests jeweils mit natürlicher CPU-Auswahl und mit `OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F`. Die Regression in GitHub umfasst 1.334 Tests. Hinzu kommen Studio und die Browserläufe. Der vollständige experimentelle Nachbau lief separat auf Linux mit einem BLAS-Thread je Prozess.
- Sechs Berichte waren bytegleich, bei BX und CB stimmten alle übrigen Felder überein. Nach der Korrektur der BLAS-Blockgrenzen wurden die BX-Zeiten durch die Messung der Endfassung ersetzt. Ein weiterer Durchlauf bestätigte den Bericht unabhängig von den Zeitwerten. Die Versuche mit ungeprüftem und geprüftem Ausgang in BY stimmen für alle 40 Linien mit BX überein.
- Keine Modellimporte, persönliche Nutzerdaten oder Freigabe für Studio. Auf Strix Halo zuerst Tests, dann den vollständigen Nachbau mit einem Prozess ausführen. Abweichende Prüfsummen dokumentieren. Geschwindigkeit und Speicher erst bei gleicher Ausgangsqualität vergleichen. Die CE-Ergebnisse erlauben keine Aussage zur Energieeinsparung.
