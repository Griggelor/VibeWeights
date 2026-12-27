# PT11CQ · Direkter BF16-Teilimport aus Cale U17D

> Den anschließenden Versuch mit **echten veröffentlichten Modellgewichten** dokumentiert [CR](PT11CR_RESULTS.md). Die hier beschriebenen Formattests bleiben eigenständige Kontrollen. [Laboranleitung](COURSE11CN.md).

VibeWeights übernimmt einen lokalen SwiGLU-Experten oder den gemeinsamen
SwiGLU-Zweig eines Hybridkerns als eigenständige Gewichte. Nach dem Import
genügen die kompakte Datei, ihr separat festgehaltener SHA-256-Wert und die
NumPy-Rechnung in VibeWeights. Der Import führt keinen Code aus dem Spender aus.

## Quelle und Auswahl

Grundlage ist [ParkingSoman/Cale_Experimentation](https://github.com/ParkingSoman/Cale_Experimentation/tree/a2c0a5f1e4fbc1ad5eaf836d8ae57fe6aa14ee4d)
am Stand `a2c0a5f1e4fbc1ad5eaf836d8ae57fe6aa14ee4d`. Der Prototyp
`prototypes/qwen4-3b-reasoning-core/README.md` verweist auf
[den externen 3B-Checkpoint](https://huggingface.co/parkingsoman/Qwen4-35B-A3B-3B-Reasoning-Core-BF16).
Für den Import wird eine reguläre lokale Datei benötigt.

| Merkmal | Erwartung |
| --- | --- |
| Dateiname beim Anbieter | `u17d_1_36l_raw32k_milestone1_sub3b_bf16.safetensors` |
| Bytes | 5 923 195 400 |
| SHA-256 des Checkpoints | `2854d33dbec4b6898a5b40feb20fd1bfd9db7b4bc876a4ed64b4219de0748b76` |
| SHA-256 des zugehörigen Manifests | `066937e9d03a0bd57e8a844d0d1b82803f71d83f037825beab98e4ea9bde7764` |

Die Prüfsummen stammen aus `archive/qwen4_early/rcm_recovery/out/u17d.json`,
Feld `spec`. Die Berechnung steht in `rcm_recovery/common.py`, Funktion
`checkpoint`. Das Manifest in `labs/local_mac_lab/pillar2_lab/out/ckpts/`
weist 2 961 235 520 Gleitkommaparameter, 36 Schichten, D = 2048 und
`hybrid_dense_routed_moe` aus. Die Schichten sind im Export neu nummeriert.
Die ursprünglichen Schichten 3, 16, 24 und 30 fehlen. Der Index `expert`
bezeichnet eine lokale Zeile im komprimierten Bestand. Die ursprüngliche
Router-ID wäre gesondert über `orig_to_local` zuzuordnen.

## Lokaler Einsatz

Nach Installation des Pakets im Verzeichnis der Quelldatei ausführen.
Die exklusive Dateierstellung schützt einen vorhandenen Export.

```python
from hashlib import sha256
from pathlib import Path
import numpy as np
from vibeweights.bf16_11cq import load_u17d_expert, restore

path = Path("u17d_1_36l_raw32k_milestone1_sub3b_bf16.safetensors")
op = load_u17d_expert(path, layer=0, expert=0)
x = np.linspace(-1, 1, 2048, dtype=np.float32)
blob = op.pack()
digest = sha256(blob).hexdigest()
with Path("L00-E000.cq").open("xb") as f:
    f.write(blob)
print(digest, op.channels)
local = restore(Path("L00-E000.cq").read_bytes(), digest)
np.testing.assert_array_equal(op(x), local(x))
```

Der Import liest die gesamte Quelle zur Identitätsprüfung und dekodiert nur die
gewählten Matrizen. Für späteres Laden den ausgegebenen Wert unabhängig vom
Export aufbewahren. Ein erst beim Laden aus derselben Datei berechneter Wert
belegt keine Integrität. Das Format `CQ01` speichert Quellhash, Schicht,
lokale Zeile (−1 für den gemeinsamen Zweig), Eingabebreite und Kanalzahl.
Es folgen Gate, Up und Down zeilenweise als Little-Endian-BF16. Der Umfang
beträgt 43 + 6 × D × C Bytes bei C Kanälen.

## Rechenvertrag und Grenzen

Die Tensorbezeichnungen folgen `labs/unified_smooth_lab/export_rcm_from_h100.py`.
Die Rechnung folgt dem Einzelzweig aus `HybridDenseRoutedMoEOp` in
`labs/local_mac_lab/pillar2_lab/mlx_qwen4_ops.py`.

* Bei `expert=0` bis zur letzten vorhandenen lokalen Zeile liefern
  `core_ops.Lnn.gate_up` und `.down` die Matrizen [2C,D] und [D,C].
  Die erste Hälfte der Zeilen ist Gate, die zweite Up.
* Bei `expert=None` kommen `.sh_gate`, `.sh_up` und `.sh_down` zum Einsatz.
  Dieser gemeinsame Hybridzweig ist vom zusätzlichen Backbone-Modul
  `mlp.shared_expert` getrennt.

Für einen MLP-Eingang x der Form [D] oder [N,D] ergibt sich
`(SiLU(x @ Gate.T) * (x @ Up.T)) @ Down.T`. Die BF16-Gewichte bleiben
im Export bitgenau erhalten. Die Auswertung nutzt FP32 ohne die BF16-
Zwischenrundungen des MLX-Pfads. Der Rückgabewert ist der ungewichtete
Einzelbeitrag. Router, weitere Experten, W₀, Backbone und Tokenverarbeitung
bleiben außerhalb dieses Bausteins. Eine Vektorlänge von 2048 allein
belegt keine semantisch passende Eingabebasis.

## Prüfung

```sh
PYTHONPATH=src python -m unittest discover -s tests -p test_bf16_11cq.py
```

Die Tests ersetzen Größen und Quellenhash ausschließlich in ihrem Prozess.
Eine kleine BF16-Datei durchläuft denselben Reader und Import. Eine separate
Skalarrechnung prüft beide Zweige. Die Tests erzwingen beim gerouteten
Experten den Ausschnittzugriff, entfernen die Quelle vor der Auswertung und
provozieren falsche Zeilen, Datentypen, Formen, nicht endliche Werte sowie
Änderungen an Quelle und Export. Dieser lokale Nachweis umfasst keine
Aussage zur Modellqualität oder Kompatibilität der Aktivierungsbasis.
