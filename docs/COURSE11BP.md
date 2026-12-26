# PT11BP bis PT11BW lokal nachvollziehen

[Ergebnisse](PT11BP_RESULTS.md) · [Versuchsübersicht](MODULAR_COMPETENCE_TRANSFER.md) · [Prüfprotokoll](evidence/pt11/upgrade11bp/verification.json) · [Code auf GitHub](https://github.com/Griggelor/VibeWeights/commit/90e30297c5f05f26edfb33ddd70dc3609c9b238e)

## Ohne Mediendaten

In einer frischen Arbeitskopie von `research/pt11bo-inquiry` ab Projektwurzel unter Linux mit Python 3.12.16 und NumPy 2.3.5. Keine Aktivierung des Studio-Modus, kein Zugriff auf externe Lehrer. Die folgenden Tests verwenden synthetische Eingaben und die vorhandenen Tabellen.

```bash
export PYTHONPATH=src:scripts PYTHONUTF8=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
unset OPENBLAS_CORETYPE NPY_DISABLE_CPU_FEATURES
python -m unittest discover -s tests -p 'test_*11b[opqrstuvw].py'
work=$(mktemp -d)
python scripts/language11bp.py --out "$work/language.json"
python scripts/usage11bp.py --out "$work/usage.json"
cmp "$work/language.json" docs/evidence/pt11/upgrade11bp/usage_language.json
cmp "$work/usage.json" docs/evidence/pt11/upgrade11bp/usage.json
```

Der [Sprachvergleich](USAGE11BP_RESULTS.md) prüft 325 Entscheidungen über Neustart und Widerruf sowie wiederkehrende und gleichverteilte Anfragen. Die prognostische Strategie verfehlt das vorgegebene Kostenziel. Ein negatives Forschungsurteil im JSON ist kein technischer Testfehler.

## Gesamter Nachbau mit AY

Unveränderte [AY-Daten](COURSE11AY.md) mit `states/16521-free-8192.npz`, `digits.npz`, `speech.npz`, Katalog und Beispielen unter `data/`. Das GitHub-Artefakt `studio-smoke` aus [Lauf 51412756919](https://github.com/Griggelor/VibeWeights/actions/runs/51412756919) war bei der Prüfung bis 30. Dezember 2026, 18:58 UTC verfügbar. Für das verwendete ZIP galt SHA-256 `ca891d74303c76f7bee9b4429e9e1bf09326f6d825ae7df78ab6a13116fca2ff`. Nach Ablauf ist ein identischer lokaler Bestand oder der Neuaufbau der Daten nötig. Die Rohaufnahmen und persönlichen Profile sind nicht Teil dieser Änderung.

Der [Nachbau](../scripts/replay11bp.py) erzeugt den BM-Export, führt beide BO-Referenzen und die 15 neuen Auswertungen als Unterprozesse aus und vergleicht jeden Bericht einzeln. Einen noch nicht existierenden Zielordner verwenden. `--jobs 1` ist die Voreinstellung. Bis zu vier unabhängige Versuchsfolgen dürfen parallel laufen. Für Zeitvergleiche einzeln ausführen.

```bash
python scripts/replay11bp.py --data data --out tmp/replay-bp-bw --jobs 4
```

Erwartet werden 17 Meldungen mit `match` und abschließend `comparison.json` im Zielordner. Die Messungen enthalten betriebsabhängige Zeiten. Für den Vergleich entfallen Zeitfelder und in BQ die einzelne zeitabhängige Vergleichsentscheidung. Die übrigen Werte einschließlich Leistung, Modellprüfsummen und Gesamturteil müssen übereinstimmen. Andere BLAS-Kerne können bei gleichen Zählungen abweichende Gewichtshashes liefern. Die GitHub-Regression erzwingt Haswell für die bestehenden Tests. Die lokalen Hörreferenzen wurden mit natürlicher CPU-Auswahl auf AMD EPYC 9V74 erstellt. Keine Toleranzerweiterung bei abweichenden Messungen. Neue Umgebungen getrennt protokollieren.

Der Nachbau bricht bei Fehlern, Meldungen auf der Standardfehlerausgabe, einem Zeitlimit von 600 Sekunden je Teilprozess oder abweichender Referenz ab. Bereits erzeugte Ergebnisse bleiben im gewählten Ordner. Ein Neustart verwendet einen frischen Ordner. Die Prüfung in GitHub umfasst die Tests und Studio einschließlich Browser. Die großen Messreihen laufen separat.

## Einzelne Eingriffe

```bash
work=$(mktemp -d)
python scripts/pocket11bm.py --data data --out "$work/pocket" --examples
python scripts/upgrade11bp.py --model "$work/pocket/model.vwp" --out "$work/upgrade.json"
python scripts/calibrate11bv.py --out "$work/calibration.json"
python scripts/team11bw.py --out "$work/team.json"
```

BP zeigt die Prüfung und Rücknahme einer Revision auf einem temporären lokalen Journal. BV verwendet standardmäßig den hinterlegten BU-Vergleich. BW misst die Konkurrenz der Köpfe mit unabhängigen Bindungen. Für alle Zwischenversuche stehen die Befehle in den jeweiligen Ergebnissen und im gemeinsamen Nachbau.
