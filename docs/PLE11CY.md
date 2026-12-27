# PT11CY · Optionale PLE-Zufuhr für R2

**Fortschreibung.** [Der Versuch mit echten Gewichten](PT11CY_RESULTS.md) hat alle drei Quelldateien geprüft und 5.040 Adressen für die bekannten Folgen übernommen. Die unten aufgeführten synthetischen Kontrollen bleiben als unabhängige Beispiele erhalten.

Der erste Block benötigt keine PLE. Im zweiten Block addiert `ple` die PLE-Ausgabe zum Eingang vor der ersten Hyperverbindung. Der Versuch lässt sich separat prüfen. Er ersetzt weder die CY-Abnahme bis zum ersten MLP-Eingang noch den Vergleich mit einer Originalausgabe.

## Schnittstelle und Grenzen

`ple_rows(ids, cfg, weights=None)` liefert für jedes Token in Kopfreihenfolge Paare aus Shard und lokaler Zeile. `cfg` ist das R2-Textkonfigurations-Dictionary mit `ple_layer_ids=[2]`. Ist eine der drei I64-Konstanten unter `ple.ple_embedding.` vorhanden, müssen alle drei exakt mit der Rechnung übereinstimmen. Das betrifft `layer_multipliers`, `ngram_heads_offsets` und `ngram_heads_vocab_sizes`. Für die Vorplanung ohne Gewichte werden sie aus der Konfiguration berechnet.

`ple(x, ids, weights, cfg, lookup)` verarbeitet ein vollständiges Präfix ohne Maskierung, Batch oder Cache. Ein- und Ausgabe haben die Form `(T, 4, 2048)`. Die Ausgabe enthält das Residuum bereits. Der Aufrufer liefert die dequantisierten Gewichte unter `ple.{key_proj,value_proj,norm_key,norm_query,norm_conv,conv1d}.weight`, I64-Konstanten bleiben ganzzahlig. `lookup(shard, local_row)` liefert 128 dekodierte Fließkommazahlen. Jede Adresse wird je Aufruf höchstens einmal abgefragt. Für die Dateien ist der Importer zuständig.

## Kontrollwerte und Kosten

Für die Konfiguration des R2-Stands `5b39047f897f55256877fd3b2c8127516fe4d198` fehlt ein expliziter Seed. Mit dem MLX-Standardwert 1234 ergeben sich die Multiplikatoren 23703573157769, 20109073645365 und 8052911324071. Die acht Bigramm- und acht Trigrammköpfe nutzen 16 aufeinanderfolgende Primzahlen ab 10.000.000. Aus 160.003.086 gültigen und 498 abschließenden Füllzeilen entstehen 128 Shards zu 1.250.028 Zeilen. Die Füllzeilen gehen in die Shardgrenzen ein und werden beim Hashen nie gewählt. Der erste EOS-Wert füllt fehlende Vorgeschichte und setzt sie nach EOS zurück. Die Faltung läuft über diese Grenze weiter.

| Anteil | Rechnung für R2 |
|---|---|
| Tabellen einschließlich Padding | 160.003.584 × 128 Werte, 12.800.286.720 Byte bei 80 Byte je Zeile |
| Ein Token | 16 Zeilen, höchstens 1.280 Byte Nutzdaten, 8.192 Byte dekodiert |
| Projektionen | 20.971.520 Gewichte, je Token ebenso viele Multiplikationen mit Akkumulation |
| Normen und Faltung | 24.576 und 32.768 Gewichte, zusammen 114.688 Byte BF16 |
| Metadaten für Hash und Adressierung | 35 Ganzzahlen, 280 Byte |

Dies sind Rechengrößen. Dateiübertragung, Integritätsprüfung, Header und temporäre Arbeitsbereiche werden dadurch nicht gemessen. Die Rechnung verwendet FP32. Eine bitgleiche BF16-Ausführung ist offen.

## Lokale Prüfung

`PYTHONPATH=src python -m unittest discover -s tests -p test_ple11cy.py`

Python 3.12.16, NumPy 2.3.5, acht Tests in 0,080 s bestanden. Die 48 Adressen für die Tokenfolge `[1, 248319, 3]` wurden unabhängig mit JavaScript-BigInt und Primzahlen aus SymPy berechnet. Ein skalarer Vergleich mit synthetischen Gewichten prüft zehn Positionen einschließlich EOS und wiederholter Adressen. Ein Impuls prüft die Tap-Reihenfolge und Abstände der Faltung. Fünf isolierte Änderungen im Arbeitsspeicher wurden jeweils erkannt. Sie verschoben die Hashfolge, entfernten Padding oder Normoffset, kehrten den Faltungskern um oder entfernten die Dilatation.

Zusätzliche lokale Probe mit den R2-Abmessungen und synthetischen Daten für `[1, 248319]`. Eingang konstant 2, Zeilen konstant 1, Wertprojektion als Einheitsmatrix, letzter Faltungstap 1, übrige Gewichte 0. 32 verschiedene Zeilen gelesen. Alle 16.384 Ausgabewerte lagen mit 3,2310567 innerhalb von 0,000001 des analytischen Sollwerts. Originalgewichte und ursprüngliche Laufzeit waren an diesen lokalen Tests nicht beteiligt.

## Referenzen

Eigenständige NumPy-Rechnung nach den fachlichen Regeln aus Neywa-Labs/mlx-vlm, Stand `17b6dd1de772062a1255798e1d6f811c54fae1bd`. [Konfiguration](https://github.com/Neywa-Labs/mlx-vlm/blob/17b6dd1de772062a1255798e1d6f811c54fae1bd/mlx_vlm/models/qwen4_exp/config.py), [Normalisierung](https://github.com/Neywa-Labs/mlx-vlm/blob/17b6dd1de772062a1255798e1d6f811c54fae1bd/mlx_vlm/models/qwen4_exp/language.py#L742-L769), [N-Gramme, PLE und Decoder](https://github.com/Neywa-Labs/mlx-vlm/blob/17b6dd1de772062a1255798e1d6f811c54fae1bd/mlx_vlm/models/qwen4_exp/language.py#L1206-L1555), [Tabellenspeicher](https://github.com/Neywa-Labs/mlx-vlm/blob/17b6dd1de772062a1255798e1d6f811c54fae1bd/mlx_vlm/models/qwen4_exp/ple_storage.py).
