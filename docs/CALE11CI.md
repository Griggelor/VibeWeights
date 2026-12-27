# PT11CI · Den lokalen 5,9B-Spender befragen

> Diese Seite beschreibt den damaligen Stand. Der [direkte Gewichtsimport](PT11CR_RESULTS.md) und die [Übernahme in eigene Köpfe](PT11CT_RESULTS.md) laufen inzwischen ohne fremde Modelllaufzeit. Der frühere Aufnehmer für vollständige Antworten bleibt ein optionaler Vergleich.

Der Adapter zeichnet 16 Einzelantworten auf. Er trainiert und aktiviert nichts. Die Messung setzt einen **bereits vorliegenden, vertrauenswürdigen** Stand von [Cale 5,9B MLX](https://github.com/ParkingSoman/Cale_Experimentation/blob/a2c0a5f1e4fbc1ad5eaf836d8ae57fe6aa14ee4d/prototypes/qwen4-5.9b-reasoning-core/README.md) auf Apple Silicon voraus. Modell und Laufzeit sind separat bereitzustellen. Der Adapter lädt nichts aus dem Netz nach.

**Vertrauensgrenze.** Der Aufruf führt `run.py` und dessen Importe mit den Rechten des lokalen Benutzers aus. Nur ein geprüftes, während des Laufs unverändertes Exportverzeichnis verwenden. Die Offline-Schalter für Hugging Face und Transformers ersetzen keine Netzsperre. Fingerabdruck und lokale Prüfsummen erkennen Veränderungen, können aber die Herkunft eines fremden Exports nicht beglaubigen.

## Voraussetzungen und Ablauf

Im Projektstamm mit Python ab 3.10 in der vorbereiteten MLX-Umgebung arbeiten. Der [Exporter](https://github.com/ParkingSoman/Cale_Experimentation/blob/a2c0a5f1e4fbc1ad5eaf836d8ae57fe6aa14ee4d/labs/decomposition/hyperlab/export_standalone_6b.py) führt MLX ab 0.32.0, mlx-vlm ab 0.8.5, mlx-lm ab 0.32.0, NumPy ab 2.0.0, tiktoken ab 0.12.0 und safetensors ab 0.7.0 auf. Entscheidend ist insbesondere die Verfügbarkeit von `mlx_vlm.models.qwen4_exp` mit PLE-Speicher. Versionsangaben allein belegen die Kompatibilität nicht.

```bash
PYTHONPATH=src python scripts/cale11ci.py --model-dir /Pfad/zum/MLX-Export --out cale11ci.json
```

Der Ausgabepfad muss neu sein und außerhalb des Modells in einem vorhandenen Verzeichnis liegen. Der Adapter prüft die Dateiverweise und Funktionssignaturen und liest vor dem ersten Modellaufruf den gesamten Modellbestand für SHA-256. Das kann bei den vom Anbieter genannten rund 22,7 GB einige Zeit dauern. Anschließend erscheinen der Fingerabdruck und pro Frage die laufende Nummer mit `eos` oder `max_tokens`. Das Modell wird einmal geladen. Jede Frage beginnt einen neuen Chat mit genau einer Nutzernachricht und `reasoning_effort="off"`. Der [Runner](https://github.com/ParkingSoman/Cale_Experimentation/blob/a2c0a5f1e4fbc1ad5eaf836d8ae57fe6aa14ee4d/labs/decomposition/hyperlab/standalone_run.py) erzeugt je Aufruf einen neuen Cache und wählt bei Temperatur null das wahrscheinlichste Token. Nach spätestens 64 Schritten endet die Antwort. Leere Texte, Zusatztext und abgebrochene Antworten bleiben unverändert erhalten.

Erst nach allen 16 Antworten erscheint die vollständige UTF-8-Datei per Hardlink. Bei fehlenden Dateien, falschem Modelltyp, inkonsistenten Generierungsdaten, erkennbarer Änderung am Modell oder belegtem Ziel bricht der Adapter ab. Der Zielordner muss Hardlinks unterstützen. Das Ergebnis enthält Rohantworten und sollte lokal bleiben.

Die getrennte Auswertung benötigt keinen Spenderzugriff. Dafür in der VibeWeights-Umgebung ausführen.

```bash
PYTHONPATH=src python scripts/bridge11ci.py --trace cale11ci.json --out ergebnis11ci
```

## Welche Dateien in den Fingerabdruck eingehen

- `run.py`, `core_moe.py`, `encoding_qwen4.py`, `tiktoken.model`, `tokenizer_config.json` sowie, falls vorhanden, `tokenization_qwen4.py`, `generation_config.json` und `requirements.txt`.
- `core_meta.json` mit `cale_standalone_mlx_v1`, `core_6b_recovery_r2_fullh_a05`, 4-Bit-MoE, Schichten L00 bis L39 und allen in `moe_shards` aufgeführten Dateien.
- `model.safetensors.index.json` und alle über `weight_map` referenzierten Backbone-Dateien.
- `config.json`, das dort angegebene PLE-Manifest (üblicherweise `ple-store.json`) und alle Dateien für `weight`, `scales` und `biases` jeder PLE-Partition.

Der geprüfte Export verwendet reguläre Dateien im selben Ordner, keine Symlinks. Der Fingerabdruck ist SHA-256 über die nach Dateinamen sortierten UTF-8-Zeilen aus kleingeschriebenem SHA-256-Hexwert, zwei Leerzeichen, Dateiname und LF. Wenn `SHA256SUMS` vorliegt, muss jede dieser Dateien den dortigen Wert haben. Dokumentation, externe Python-Pakete und Hardware gehen nicht ein. Für Laufvergleiche Python-, Paket- und Hardwarestand separat festhalten.

## Stand der Prüfung

```bash
PYTHONPATH=src:scripts python -m unittest discover -s tests -p test_cale11ci.py -v
```

Unter Linux wurde der CLI-Pfad mit einem künstlichen lokalen Runner bis zum erneuten Lesen der Datei geprüft. Das belegt Aufrufprotokoll, Reihenfolge, Integritätsprüfungen und Fehlerbehandlung. Eine Ausführung auf Apple Silicon mit Originalgewichten steht aus. Erst dort lassen sich die reale Speicherbelegung, die Kompatibilität der MLX-Installation und die fachliche Qualität der Spenderantworten messen.
