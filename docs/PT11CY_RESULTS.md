# PT11CY · Drei kontextabhängige R2-Blöcke in VibeWeights

27. Dezember 2026 · [Versuchsplan](PT11CY_PLAN.md) · [Erweiterung](PT11CY_DEPTH_PLAN.md) · [Nachbau](COURSE11CY.md) · [Originalmessung](evidence/pt11/context11cy/first.json) · [Drei Blöcke](evidence/pt11/context11cy/depth.json)

**Technische Abnahme bestanden.** Das Experiment nutzt die ersten drei aufeinanderfolgenden Blöcke aus [R2](https://huggingface.co/parkingsoman/Qwen4-35B-A3B-5.9B-Reasoning-Core-MLX/tree/5b39047f897f55256877fd3b2c8127516fe4d198). Gegenüber [CR](PT11CR_RESULTS.md) entsteht der Eingang des MLP hier aus einer echten Tokenfolge. Die [Sprachprüfung](PT11CZ_RESULTS.md) fiel negativ aus. Die vierte Schicht mit voller Attention, die restliche Modellkette, Generierung und ein Vergleich mit dem ursprünglichen Inferenzprogramm bleiben offen.

## Architektur und Referenzen

[Erstes Inventar](https://github.com/Griggelor/VibeWeights/actions/runs/52109596822) und [weitere Schichten](https://github.com/Griggelor/VibeWeights/actions/runs/52109750383) bestimmen die benötigten Parameter. Die Ausführung verwendet NumPy und den vorhandenen VibeWeights-Expertenpfad. Die Modellquellen dienen als Spezifikation. Weder ein Modellserver noch MLX, Transformers, PyTorch oder ausführbarer Code aus dem Checkpoint sind erforderlich.

1. [Front](../src/vibeweights/front11cy.py) behält 104.165 BPE-Einträge samt ursprünglicher Ordnung für englische ASCII-Wörter und Leerzeichen. Das W8-Embedding wird zu vier Residualströmen à 2.048 Werten erweitert. Zwischenzustände liest der originale finale Mischer. Das ist bei vorzeitigem Abbruch eine Versuchsentscheidung.
2. [Kontext](../src/vibeweights/context11cy.py) dekodiert affine Gruppen zu 64 mit 5, 6 und 8 Bit über Wortgrenzen hinweg. Pro Teilblock mischt eine Projektion mit Rang 256 normalisierte Residualströme. GatedDeltaNet verwendet eine kausale Faltung mit vier Positionen, 16 Schlüsselköpfen und 32 Wertköpfen der Breite 128. Der rekurrente Speicher startet je Eingabe leer. Das zweite Teilnetz nutzt den [nativen MLP](../src/vibeweights/native11cr.py) mit Top-8-Routing, maskierten Experten und gemeinsamem Zweig. Beide Ausgaben werden mit eigenen Einspeisegewichten zu den vier Strömen addiert.
3. [PLE](PLE11CY.md) ergänzt ausschließlich den zweiten Block vor seiner Mischung. Die gespeicherten drei ganzzahligen Parametergruppen stimmen mit der Nachrechnung überein. Drei vollständig geprüfte Dateien werden nacheinander entfernt. Die 5.040 benötigten Adressen ergeben sich aus den Test- und Lehrtexten sowie den numerischen Proben ohne Klassenwerte. Fehlende Zeilen führen zum Abbruch. Die Auswahl der Zeilen setzt also bekannte Eingaben voraus.
4. [Kontrollrechnung](../scripts/oracle11cy.py) löst in Float64 ein Dreieckssystem anstelle des schrittweisen Speichers. Vergleich mit getrenntem Bitdecoder, MLP-Referenz und direkter PLE-Summenrechnung. Die Referenzen teilen Parameter und Spezifikation. Gleichartige Interpretationsfehler sind deshalb möglich.

Quellen des Rechenwegs · [Mischer und Decoder](https://github.com/Neywa-Labs/mlx-vlm/blob/17b6dd1de772062a1255798e1d6f811c54fae1bd/mlx_vlm/models/qwen4_exp/language.py#L1163-L1572) · [initiale und finale Mischung](https://github.com/Neywa-Labs/mlx-vlm/blob/17b6dd1de772062a1255798e1d6f811c54fae1bd/mlx_vlm/models/qwen4_exp/language.py#L1723-L1773) · [Projektionen](https://github.com/Neywa-Labs/mlx-vlm/blob/17b6dd1de772062a1255798e1d6f811c54fae1bd/mlx_vlm/models/qwen3_5/language.py#L1108-L1250) · [Rekurrenz](https://github.com/Neywa-Labs/mlx-vlm/blob/17b6dd1de772062a1255798e1d6f811c54fae1bd/mlx_vlm/models/qwen3_5/gated_delta.py#L254-L414) · [Bitformat](https://github.com/ml-explore/mlx/blob/eb476313de39b99af2501c9b4340840ce56bc86d/mlx/backend/cpu/quantized.cpp#L85-L112)

## Abnahme auf den Token-IDs 65 und 66

Relative L2-Abweichungen gegenüber der separaten Rechnung am jeweiligen Blockeingang. Vorabgrenze 0,0001. Top-8-Reihenfolge pro Position exakt verglichen.

| Block | Maximum vor dem MLP | Maximum MLP bzw. Restzustand | Router korrekt |
|---|---:|---:|---:|
| 1 | 7,49 × 10⁻⁷ | 4,08 × 10⁻⁷ | 2/2 |
| 2 | 3,59 × 10⁻⁷ | 6,66 × 10⁻⁷ | 2/2 |
| 3 | 3,51 × 10⁻⁷ | 6,37 × 10⁻⁷ | 2/2 |

Ändert man nur die erste ID von 65 auf 66, verschiebt sich der zweite MLP-Eingang in Block 1 relativ um 0,593624. Mit Faltung allein um 0,535921, mit Rekurrenz allein um 0,108618, mit beiden abgeschaltet um 0. Das Einfügen einer 67 zwischen 65 und 66 wirkt mit 0,640904. Auf der Sechserfolge bewirkt die PLE-Zufuhr 0,516874 relative Änderung bei einem Referenzfehler von 7,14 × 10⁻⁸. Nach drei Blöcken verändert die Verlängerung den Zweitokenpräfix um 3,12 × 10⁻⁷. Das prüft Kausalität auf den bezeichneten Beispielen.

## Kosten der echten Läufe

| Posten | Ein Block | Drei Blöcke |
|---|---:|---:|
| Verschiedene ursprüngliche Tensordateien in Byte | 6.952.371.536 | 19.752.719.192 |
| Front einschließlich Wörtern in Byte | 274.201.939 | 359.840.959 |
| MLP-Dateien in Byte | 193.249.372 | 576.429.396 |
| Gespeicherte PLE-Zeilen samt Adressen in Byte | 0 | 2.620.800 |
| Abgelöste Gewichtsdateien gesamt in Byte | 467.451.311 | 938.891.155 |
| Gemeldeter maximaler RSS in KiB | 952.456 | 1.789.048 |

Dazu kommen die drei Quelldateien für Konfiguration, Metadaten und Vokabular mit 5.029.031 Byte sowie kleine lokale Berichte. Das sind Dateigrößen. Wiederholte Integritätsprüfungen lesen einzelne Dateien mehrfach. Von 12.800.347.656 geprüften PLE-Dateibytes gingen nur 403.200 quantisierte Nutzbytes in die Berechnung ein. Eine vollständige offene PLE-Tabelle wäre erheblich größer.

[Ein Block](https://github.com/Griggelor/VibeWeights/actions/runs/52110373226) brauchte 12,658 s für Aufbau und Kontrolle, 36,137 s für die Studie, 38,703 s für die Wiederholung. [Drei Blöcke](https://github.com/Griggelor/VibeWeights/actions/runs/52110998215) brauchten nach dem Export 157,845 s bzw. 158,675 s in zwei getrennten Prozessen. RSS für den ersten Lauf einschließlich Export, bei Tiefe drei ab Laden des abgelösten Pakets. Messungen auf unterschiedlichen GitHub-CPUs, keine Hochrechnung für Strix Halo. Die Berichte reproduzierten in beiden Fällen die geprüften Ergebnisse. Bei CY und CZ werden die kleinen Leser erneut angepasst. [DB](PT11DB_RESULTS.md) prüft dauerhaft gespeicherte Köpfe.
