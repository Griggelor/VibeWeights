# PT11CN bis CX · Gewichte direkt übernehmen und lokal prüfen

[Forschungsstand](MODULAR_COMPETENCE_TRANSFER.md) · [Echte Parameter](PT11CR_RESULTS.md) · [Wortköpfe](PT11CT_RESULTS.md) · [Revision](PT11CW_RESULTS.md) · [Schutzprüfung](PT11CX_RESULTS.md)

Der schnellste Weg zum Nachvollziehen ist der [CX-Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/52105955747). Die [zugehörige Datei](../.github/workflows/pt11cx-protect.yml) beschreibt auch den genauen Download. Die beiden anderen Workflows [CR](../.github/workflows/pt11cr-native.yml) und [CT](../.github/workflows/pt11ct-bank.yml) prüfen die großen Gewichte und sämtliche MLPs. Sie verwenden ausschließlich öffentliche Datendateien aus den unten genannten, festgeschriebenen Ständen. Nur Berichte werden als Actions-Artefakte abgelegt. Es werden keine Gewichte ins Repository geschrieben.

## Voraussetzungen für den eigenen Rechner

Aus dem Wurzelverzeichnis des Forschungsbranches starten. Für den isolierten Versuch genügt der Quellbaum und eine Python-3.12-Umgebung mit NumPy. Das normale Projektpaket behält seine bestehenden Abhängigkeiten für die anderen Experimente. Ein zusätzlicher Dienst, eine GPU und eine MLX-Installation sind für diese Versuche entbehrlich.

PowerShell unter Windows mit einer aktiven Python-Umgebung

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

Für den CI-Vergleich auf einem kompatiblen x86-64-Prozessor zusätzlich `OPENBLAS_CORETYPE=Haswell` und `NPY_DISABLE_CPU_FEATURES=AVX512F` als Umgebungsvariablen setzen. Andere BLAS-Bibliotheken können trotz ähnlicher Zahlen andere Fingerabdrücke erzeugen. Einen abweichenden Stand separat numerisch vergleichen. Die im Prüfprogramm festgelegten Herkunftswerte dienen der Reproduktion dieses Experiments.

## Eingaben und Integrität

Dateien aus [R2](https://huggingface.co/parkingsoman/Qwen4-35B-A3B-5.9B-Reasoning-Core-MLX/tree/5b39047f897f55256877fd3b2c8127516fe4d198) unter `input/r2` oder aus [U17D](https://huggingface.co/parkingsoman/Qwen4-35B-A3B-3B-Reasoning-Core-BF16/tree/3a3acaf3dd60e557e9f19d7326421622e7117e54) unter `input/u17d` bereitstellen. Für den jeweiligen Versuch genügen die folgenden Dateien. Jede genutzte Datei wird vor der Übernahme gegen die [erwarteten SHA-256-Werte](../src/vibeweights/native11cr.py) geprüft. Modellbedingungen und Weitergaberechte sind vor einer Verteilung separat zu klären.

| Versuch | Benötigte Daten |
|---|---|
| CT-Köpfe, CW und CX | R2 `tiktoken.model` und `backbone.safetensors` |
| CR mit R2-Schicht 0 und CS | Zusätzlich `config.json`, `core_meta.json`, `packed_moe-00001-of-00002.safetensors` |
| CU mit allen 40 MLPs | Zusätzlich `packed_moe-00002-of-00002.safetensors` |
| CR mit U17D | Nur `u17d_1_36l_raw32k_milestone1_sub3b_bf16.safetensors` |
| CN, separate Kalibrierung | [stream_cross.safetensors](https://github.com/ParkingSoman/Cale_Experimentation/blob/a2c0a5f1e4fbc1ad5eaf836d8ae57fe6aa14ee4d/archive/qwen4_early/purification_campaign/out/stream_cross.safetensors) in `input` |

Verzeichnisse für Ergebnisse neu wählen und außerhalb der Eingaben halten. Die Experimente lesen lokale Dateien. Die folgenden Einzelaufrufe lösen keinen automatischen Download aus.

## Kürzester Weg zu den vier eigenen Köpfen

```sh
python scripts/consolidate11ct.py --model-dir input/r2 --heads-only --out compact
python scripts/consolidate11ct.py --out compact --replay --digest d6bb2d286ad4d27b39ccdf0ab8096e64e6d6f0f799e92a15f33d3450aff458a5
python scripts/consolidate11ct.py --out compact --topic temperature --word frosty --digest d6bb2d286ad4d27b39ccdf0ab8096e64e6d6f0f799e92a15f33d3450aff458a5
```

Nach dem ersten Befehl genügen für die Einzelabfrage `compact/lexical.vw`, der separat gesicherte Fingerabdruck und der Empfängercode. Erwartet wird für frosty der Pol −1. Die vier Themen sind `temperature`, `speed`, `size` und `volume`. Negative und positive Werte bezeichnen niedrigen und hohen Pol, null bedeutet Enthaltung. Die getestete Sprache umfasst einzelne englische Wörter. Der Textfilter kennt ASCII-Buchstaben und Leerzeichen, maximal 128 Zeichen. Ein grammatisch korrekter Satz lässt sich damit nicht semantisch auswerten. Für den Neustartvergleich ist zusätzlich der lokale Bericht nötig.

## Eigene Revisionen ohne Spender

```sh
python scripts/review11cw.py --model compact/lexical.vw --digest d6bb2d286ad4d27b39ccdf0ab8096e64e6d6f0f799e92a15f33d3450aff458a5 --out review
python scripts/review11cw.py --model compact/lexical.vw --digest d6bb2d286ad4d27b39ccdf0ab8096e64e6d6f0f799e92a15f33d3450aff458a5 --out review --replay
python scripts/protect11cx.py --model compact/lexical.vw --out revision
python scripts/protect11cx.py --model compact/lexical.vw --out revision --replay
```

Die beiden Prüfungen verwenden festgelegte Wortlisten und simulierte Auskünfte. CX erwartet den ursprünglichen CI-Fingerabdruck. Es reproduziert die beobachtete Nebenwirkung von CW. Eigene Versuche können über `questions(model, candidates, per_topic)` und `revise(model, anchors, reviews, preserve=...)` andere Wörter wählen. Der Gastgeber muss die Herkunft der Auskunft prüfen. Der numerische Erhalt schützt auch bisherige Irrtümer. Zum Widerruf das ursprüngliche Paket wieder laden oder aus dem Original und den verbliebenen Auskünften neu rechnen. Es gibt keine automatische Veröffentlichung in Studio oder in der bestehenden Population.

## Weitere Messungen

```sh
python scripts/factors11cn.py --file input/stream_cross.safetensors --out result/factors.json
python scripts/native_donor11cr.py --family u17d --model-dir input/u17d --out u17d
python scripts/native_donor11cr.py --out u17d --replay
python scripts/native_donor11cr.py --family r2 --model-dir input/r2 --out r2
python scripts/native_donor11cr.py --out r2 --replay
python scripts/consolidate11ct.py --model-dir input/r2 --out bank
python scripts/consolidate11ct.py --out bank --replay
python -W error -m unittest discover -s tests -p "test_*11c[nopqrstuvwx].py"
```

Die zwei CR-Verzeichnisse enthalten jeweils `expert.vw` und einen Bericht. Bei R2 kommt `mlp.safetensors` hinzu. [CO](PT11CO.md), [CP](PT11CP.md) und [CQ](PT11CQ.md) beschreiben den direkten Einsatz. Die abgetrennten Experten benötigen passende numerische Eingänge der Breite 2.048. Ein beliebiger Vektor derselben Länge hat nicht automatisch die erforderliche Bedeutung. Berichte im selben Ordner ermöglichen Fehlersuche und Vergleich. Bei extern gelieferten Paketen stammt der vertrauenswürdige Fingerabdruck aus einem separaten, geprüften Inventar.

## Rücknahme und offene Nachweise

Die Dateien sind lokale Laborausgaben. Bestehende Modelle, persönliche Fakten und Kernwerte werden von diesen Skripten weder geladen noch überschrieben. Die Versuche lassen sich durch Entfernen der optionalen Adapter aus der Umgebung und Laden der vorherigen Pakete vollständig zurücknehmen. Offen sind ein Vergleich mit unabhängig berechneten Originalaktivierungen, echte kontextabhängige Aufgaben, deutsche Texte, Strix-Halo-Messungen und die Kosten einer späteren produktiven Integration.
