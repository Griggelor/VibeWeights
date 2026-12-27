# PT11CY bis DE · Reproduktion des nativen Transfers

[Übergabe](MODULAR_COMPETENCE_TRANSFER.md) · [Rohdaten und Prüfsummen](evidence/pt11/context11cy/index.json) · [Vorherige Versuche und Umgebung](COURSE11CN.md)

Die folgenden Befehle gelten ab dem Wurzelverzeichnis in einer Python-3.12-Umgebung mit NumPy 2.3.5. VibeWeights wird aus dem Quellbaum geladen. Kein externer Modellserver. Die Actions-Workflows laden festgeschriebene Daten in temporäre Verzeichnisse, prüfen sie und entfernen sie wieder. Für die manuelle Wiederholung die benötigten Dateien aus [R2, Revision 5b39047f](https://huggingface.co/parkingsoman/Qwen4-35B-A3B-5.9B-Reasoning-Core-MLX/tree/5b39047f897f55256877fd3b2c8127516fe4d198) unter `input/r2` vorhalten. Neue, vorher unbenutzte Ausgabeordner außerhalb des Eingabeverzeichnisses verwenden. Lokale Quelldaten bleiben bei den manuellen Befehlen erhalten. Die Workflows prüfen den Entzug explizit.

* DE und DA brauchen nur `tiktoken.model` und `backbone.safetensors`.
* CY, CZ, DB, DC und DD brauchen zusätzlich `config.json`, `core_meta.json` und `packed_moe-00001-of-00002.safetensors`.
* Die Tiefenprüfung braucht außerdem alle drei `ple-0000*-of-00003.safetensors`. Die vollständigen Quelldateien belegen zusammen knapp 20 GB. Auf der CI werden sie nacheinander verarbeitet. Die [Quellprüfsummen](../src/vibeweights/native11cr.py) und [PLE-Prüfsummen](../src/vibeweights/ple_store11cy.py) sind festgeschrieben.

PowerShell unter Windows

```powershell
$env:PYTHONPATH = "src;scripts"
$env:PYTHONUTF8 = "1"
$env:OPENBLAS_NUM_THREADS = "1"
$env:OMP_NUM_THREADS = "1"
python -m pip install numpy==2.3.5
```

Bash unter Linux

```sh
export PYTHONPATH=src:scripts PYTHONUTF8=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -m pip install numpy==2.3.5
```

Die CI setzt zusätzlich auf kompatiblen CPUs `OPENBLAS_CORETYPE=Haswell` und `NPY_DISABLE_CPU_FEATURES=AVX512F`. Ergebnisse und Laufzeiten auf anderen Systemen getrennt bewerten. Freie Laufzeit, Energieverbrauch und GPU-Pfade auf Strix Halo sind offen.

## Kleinster Versuch mit den originalen Wortwerten

[DE](PT11DE_RESULTS.md) · [Ablauf einschließlich Download](../.github/workflows/pt11de-demand.yml)

```sh
python scripts/demand11de.py --model-dir input/r2 --out local-de
python scripts/demand11de.py --out local-de --run
python scripts/demand11de.py --out local-de --replay
```

Die Datei `local-de/relations.safetensors` enthält den eigenen Kopf und die benötigten Wortparameter. Das zweite Kommando prüft 40 Gruppen, das dritte die Wiederholung. Im eigenen Programm `Exact` als Kontextmanager mit einer unabhängig überprüften Prüfsumme öffnen. Die daneben erzeugte lokale Pin-Datei erleichtert Wiederholungen und ist keine unabhängige Vertrauensquelle.

## Kontext und geteilte Köpfe

[CY](PT11CY_RESULTS.md) · [CZ](PT11CZ_RESULTS.md) · [DB](PT11DB_RESULTS.md) · [Erster Block](../.github/workflows/pt11cy-context.yml) · [Kopfaufteilung](../.github/workflows/pt11db-shared.yml) · [Drei Blöcke](../.github/workflows/pt11cy-depth.yml)

```sh
python scripts/first11cy.py --model-dir input/r2 --out native-cy --relations
python scripts/first11cy.py --out native-cy --replay --relations
python scripts/sharing11db.py --out native-cy fit
python scripts/sharing11db.py --out native-cy run
python scripts/sharing11db.py --out native-cy replay
python scripts/depth11cy.py --model-dir input/r2 --out depth-cy
python scripts/depth11cy.py --out depth-cy --run
python scripts/depth11cy.py --out depth-cy --replay
```

DB verwendet die zwei im ersten Versuch festgehaltenen SHA-256-Werte. Die PLE-Zeilen des Tiefenversuchs decken nur den vorab bestimmten Eingabebestand ab. Bei fremden Adressen wird abgebrochen.

## Vergleich der Wortgeometrie und Rückfragen

[DC](PT11DC_RESULTS.md) · [DD](PT11DD_RESULTS.md) · [DA](PT11DA_RESULTS.md) · [DC-Ablauf](../.github/workflows/pt11dc-binding.yml) · [DD-Ablauf](../.github/workflows/pt11dd-retain.yml) · [DA-Ablauf](../.github/workflows/pt11da-risk.yml)

```sh
python scripts/assign11dc.py --front native-cy --out compact-dc
python scripts/assign11dc.py --out compact-dc --replay
python scripts/retain11dd.py --front native-cy --out compact-dd
python scripts/retain11dd.py --out compact-dd --replay
python scripts/consolidate11ct.py --heads-only --model-dir input/r2 --out lexical-ct
python scripts/check11da.py --model lexical-ct/lexical.vw --out questions-da
python scripts/check11da.py --model lexical-ct/lexical.vw --out questions-da --replay
```

Alle Messungen bleiben im Labor. Die Workflows veröffentlichen ausschließlich Berichte im Repository-Kontext, keine Gewichte. Die Referenzberichte im Git-Baum enthalten die im jeweiligen Job ausgegebenen JSON-Zeilen samt abschließendem LF. Die Prüfsummen betreffen den ursprünglichen Lauf, einschließlich eventueller Zeitangaben. Andere Systeme müssen interne Wiederholbarkeit und die fachlichen Ergebnisse prüfen. Ein erfolgreicher Programmlauf kann auch ein negatives Forschungsergebnis liefern.
