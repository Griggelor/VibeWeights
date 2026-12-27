# PT11CO · Einzelne Cale-Experten in VibeWeights

> Den anschließenden Versuch mit **echten veröffentlichten Modellgewichten** dokumentiert [CR](PT11CR_RESULTS.md). Die hier beschriebenen Formattests bleiben eigenständige Kontrollen. [Laboranleitung](COURSE11CN.md).

[Implementierung](../src/vibeweights/moe11co.py) · [Prüfungen](../tests/test_moe11co.py) · [Datenleser](../src/vibeweights/tensor11cn.py)

Ein einzelner gerouteter SwiGLU-Experte lässt sich aus einem gepackten Schichtabbild lösen, in einem eigenen Format speichern und nach einem Neustart unmittelbar mit NumPy auswerten. Ein eigener Kopf kann den Ergebnisvektor lesen. Alternativ kann ein eigener Router die erhaltenen Experten einer Schicht gewichten. Der Eingangsvektor muss bereits in einem geeigneten Merkmalsraum liegen. Gleiche Breite allein belegt keine inhaltliche Kompatibilität.

## Herkunft und Umfang

Die Formatprüfung bezieht sich auf den Stand `a2c0a5f1e4fbc1ad5eaf836d8ae57fe6aa14ee4d` von ParkingSoman/Cale_Experimentation. Die folgenden Quellen wurden als Spezifikation gelesen. Das Modul lädt weder deren Code noch MLX, Torch oder Transformers.

- [R2-Aufbau](https://github.com/ParkingSoman/Cale_Experimentation/blob/a2c0a5f1e4fbc1ad5eaf836d8ae57fe6aa14ee4d/labs/decomposition/hyperlab/m5_recovery_dagger_lab.py#L721-L754) und [Speicherung](https://github.com/ParkingSoman/Cale_Experimentation/blob/a2c0a5f1e4fbc1ad5eaf836d8ae57fe6aa14ee4d/labs/decomposition/hyperlab/transition_pivot_6b_lab.py#L369-L386) setzen alle 256 Experten auf verfügbar, verwenden `nofallback` und speichern keine Korrektur des gemeinsamen Experten. Ein Routing-Modus mit Ersatzexperten wäre für diesen Aufbau eine experimentelle Änderung.
- [Packen und Kanalbelegung](https://github.com/ParkingSoman/Cale_Experimentation/blob/a2c0a5f1e4fbc1ad5eaf836d8ae57fe6aa14ee4d/labs/decomposition/hyperlab/hyper_moe.py#L626-L735), [Export](https://github.com/ParkingSoman/Cale_Experimentation/blob/a2c0a5f1e4fbc1ad5eaf836d8ae57fe6aa14ee4d/labs/decomposition/hyperlab/export_standalone_6b.py#L236-L315) und [Start](https://github.com/ParkingSoman/Cale_Experimentation/blob/a2c0a5f1e4fbc1ad5eaf836d8ae57fe6aa14ee4d/labs/decomposition/hyperlab/standalone_run.py#L178-L205) trennen Schichtgewichte und Backbone. Maßgeblich sind `moe_bits` und die beiden Formate der exportierten Schicht. `spec.bits_routed` kann noch den Wert vor der erneuten Quantisierung enthalten.
- [Routing und Kombination](https://github.com/ParkingSoman/Cale_Experimentation/blob/a2c0a5f1e4fbc1ad5eaf836d8ae57fe6aa14ee4d/labs/decomposition/hyperlab/standalone_core_moe.py#L399-L441) und [MLX-Bitbelegung](https://github.com/ml-explore/mlx/blob/v0.32.0/mlx/backend/cpu/quantized.cpp) bilden die Referenz. Berechnung hier in FP32. Bei Gleichstand gewinnt die kleinere ursprüngliche ID. Abweichungen gegenüber MLX durch Rundung, Summenreihenfolge und Gleichstände sind möglich.

## Verwendung

`paths` enthält die lokal geprüften MoE-Shards. `core_meta` ist das eingelesene JSON-Objekt des Standalone-Exports. Herkunft und Prüfsummen gehören in ein separates vertrauenswürdiges Inventar.

```python
from hashlib import sha256
from vibeweights.tensor11cn import SafeTensorSet
from vibeweights.moe11co import PackedMoE, restore

with SafeTensorSet(paths, expected=known_digests) as weights:
    block = PackedMoE(weights, core_meta, layer=0, hidden_size=2048)

expert = block.detach(block.live_ids[0])
payload = expert.pack()
digest = sha256(payload).hexdigest()
del expert, block

kernel = restore(payload, digest)
features = kernel(x)
```

Der erste verfügbare Experte dient hier nur dem Schnittstellentest. Eine Kompetenzwahl braucht einen unabhängigen Wirksamkeitsvergleich. Beim späteren Laden muss der erwartete Digest aus dem geprüften Inventar kommen. Eine frisch aus einer fremden Datei erzeugte Prüfsumme belegt keine Herkunft.

`x` ist ein endlicher Gleitkommavektor oder Stapel mit letzter Achse D. `block.expert(x, id)` liefert dieselbe ungewichtete Funktion wie das abgelöste Modul. `block.forward(x, logits, top_k=8, norm_topk_prob=True)` erwartet vom Aufrufer je Zeile E Router-Logits und liefert die geroutete Summe sowie ursprüngliche IDs, Gewichte, ausgeführte IDs und Matrix-MACs. Die beiden Argumentwerte im Beispiel sind explizite Einstellungen. Für einen Vergleich mit einem fremden Router sind dessen wirksame Einstellungen erforderlich.

| Modus | Wirkung |
|---|---|
| `nofallback` | Zuerst über alle IDs auswählen. Entfernte Treffer erhalten Gewicht null. |
| `renorm_survivors` | Bei beschnittener ID-Menge die übrigen Treffer auf Summe eins normieren. Bei Masse bis 1e−8 bleibt das Ergebnis null. |
| `sink_topk` | Höchstens `top_k_live` verfügbare IDs nach Wahrscheinlichkeit wählen. |
| `sink_all_live` | Alle verfügbaren IDs in ursprünglicher Reihenfolge verwenden. |

Die Softmax läuft immer über alle IDs. Bei aktivierter Top-k-Normierung ist der Nenner die Masse der ursprünglichen Top-k-Auswahl. Bei den beiden Sink-Modi kann die resultierende Summe daher auch größer als eins sein. Ein ausgefallener Pfad erzeugt keine Ersatzantwort. Bei Gewicht null wird der Experte übersprungen.

Der optionale Aufruf `block.shared(x, gate=G, up=U, down=W, selector=S)` benötigt die separaten dichten Projektionen in den Formen (H,D), (H,D), (D,H), (1,D). Eine vorhandene Korrektur `dW_sh` mit Form (H,D) wirkt vor der sigmoidalen Gewichtung als zusätzlicher Matrixterm. Das entspricht der unfusionierten Variante. MLX kann stattdessen erneut quantisieren. Der Aufrufer entscheidet über das Addieren dieses Beitrags zur gerouteten Ausgabe. Der Einzelimport enthält weder diese Projektionen noch Attention, PLE, Tokenizer, Residualpfad oder Sprachkopf.

## Format, Kosten und Grenzen

Unterstützt wird `cale_standalone_mlx_v1` mit affinen 4-Bit-Gewichten und Gruppengrößen 32, 64 oder 128. Ein Bucket mit S echten Einträgen und gepolsterter Breite W enthält S+1 Zeilen. Die letzte ist inaktiv. Die Abbildung `remap` muss jede echte Zeile genau einmal belegen und über alle Buckets genau die Live-IDs abdecken. Gate und Up liegen nacheinander in einer Matrix (2W,D), Down in (D,W). Acht Werte pro U32 beginnen beim niederwertigsten Halbbyte. Pro Gruppe gilt Wert = Code × Skala + Offset. Der Aktivitätsfilter wirkt vor Down, ein optionaler Expertenbias danach.

Der Import hält eine gepackte Schicht im RAM, zusätzlich entstehen temporäre Kopien einzelner Tensoren. Nur ausgeführte Experten werden für die Matrizenprodukte entpackt. Pro Token und aktivem Experten fallen 3DW Matrix-MACs einschließlich Padding an. Router, Gewichtsdekodierung, Aktivierung und Ausgabemischung sind darin nicht enthalten. Die Zählung ist keine Laufzeitmessung.

Das Einzelmodul speichert einen 36-Byte-Kopf mit Kennung `VW11CO01` und sieben Little-Endian-U32-Werten für Schicht, Experten-ID, D, W, beide Gruppengrößen und Biasflag. Es folgen W Maskenbytes, je Projektion die U32-Wörter und zwei FP32-Gruppentabellen, abschließend gegebenenfalls D FP32-Biaswerte. Bei D=2048, W=64, zweimal Gruppengröße 64 und ohne Bias sind es 245.860 Byte einschließlich Kopf. Die wiederhergestellte Funktion kennt keine anderen Experten. Diese Übernahme behält die ausgewählten fremden Gewichte. Sie belegt weder eigenes Erlernen der Funktion noch übertragene Sprach- oder Schlussfähigkeit.

## Lokale Gegenproben

```sh
PYTHONPATH=src:scripts OPENBLAS_NUM_THREADS=1 python -W error -m unittest discover -s tests -p test_moe11co.py
```

15 Tests bestanden unter Python 3.12.16 und NumPy 2.3.5 in 0,362 s. Keine Auslassungen oder Warnungen. Pytest war lokal nicht installiert. Die Referenz rekonstruiert die dichte FP64-Funktion aus den Werten **vor** der Packung und entfernt inaktive Kanäle. Abgedeckt sind unter anderem mutierte Gewichtshalbbytes, tote Routen, vertauschte Slotreihenfolge, Schwellenfälle, defekte Kapseln mit neu berechneter Prüfsumme und ein isolierter Neustart ohne Quelldateien. Ein analytischer Test mit D=2048, E=256, G64, W=64 und Top-8 führt 3.145.728 Matrix-MACs aus. Alle diese Tests verwenden kontrollierte Gewichte. Die Originaltensoren sind inzwischen geprüft. Ein unabhängig im Originalsystem aufgezeichneter Ausgang für denselben Eingangsvektor bleibt offen.
