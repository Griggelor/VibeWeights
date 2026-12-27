# PT11CR und CS · Echte Modellgewichte in VibeWeights

**Der direkte Teilimport gelingt bei beiden veröffentlichten Modellen.** Ein einzelner Experte, ein vollständiger MLP mit Router und gemeinsame Ausführung unter eigenen Köpfen sind technisch möglich. Für die Wortaufgabe war die direkte Einbettung am nützlichsten. Der nächste [Versuch mit allen 40 MLPs](PT11CT_RESULTS.md) untersucht diese Entscheidung breiter.

[Importplan](PT11CN_PLAN.md) · [Wortprobe vorab](PT11CS_PLAN.md) · [Inventar](https://github.com/Griggelor/VibeWeights/actions/runs/52103067892) · [Realer Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/52103558132) · [Laboranleitung](COURSE11CN.md)

## Herkunft und Messaufbau

Geprüft sind die über [Cale](https://github.com/ParkingSoman/Cale_Experimentation/tree/a2c0a5f1e4fbc1ad5eaf836d8ae57fe6aa14ee4d) veröffentlichten Exporte [U17D](https://huggingface.co/parkingsoman/Qwen4-35B-A3B-3B-Reasoning-Core-BF16/tree/3a3acaf3dd60e557e9f19d7326421622e7117e54) und [R2](https://huggingface.co/parkingsoman/Qwen4-35B-A3B-5.9B-Reasoning-Core-MLX/tree/5b39047f897f55256877fd3b2c8127516fe4d198). Versionsstände und SHA-256-Werte sind im [Leser](../src/vibeweights/native11cr.py) fest vorgegeben. Der Versuch lädt ausschließlich Datendateien. Er führt keine Programme aus dem Modellrepository aus. Die Rohdateien und Gewichtsableitungen wurden auf temporären Linux-Runnern verwendet. In GitHub liegen Versuchsprogramme und Messberichte.

Der [Versuch](../scripts/native_donor11cr.py) liest die Parameter, trennt sie ab, prüft numerische Ausgaben und beginnt nach Entzug des Quellverzeichnisses einen neuen Python-Prozess. Der Kontrollpfad entpackt die Werte separat und berechnet die gewichtete Funktion in Float64. Der eigene Pfad rechnet mit NumPy 2.3.5 in Float32 unter Python 3.12.16 auf der CPU. Die gemessenen Fehler beziehen sich auf den ersten von zwölf reproduzierbaren Eingangsvektoren der Breite 2.048. U17D prüft zusätzlich den ganzen Stapel. Die SHA-256-Werte der Ausgaben des gesamten Stapels stimmen vor und nach Neustart für alle drei Fälle exakt überein. Das ist eine interne Rechenprüfung ohne Vergleich mit den Ausgaben eines extern laufenden MLX-Modells.

| Spender und Auswahl | Abgetrennte Datei in Bytes | Relativer Fehler gegen Float64 |
|---|---:|---:|
| [U17D](evidence/pt11/native11cr/u17d.json) · Schicht 0, lokaler Experte 0, 72 Kanäle | 884.779 | 3,33 × 10⁻⁷ |
| [R2](evidence/pt11/native11cr/r2.json) · Schicht 0, Experte 253 | 245.860 | 2,89 × 10⁻⁷ |
| R2 · vollständiger MLP 0, 38 Tensoren | 193.249.372 | 3,50 × 10⁻⁷ |

Die Integritätsprüfung las die kompletten benötigten Dateien, bei U17D 5.923.195.400 Bytes und bei R2 für den MLP 6.952.371.536 Bytes. Für die U17D-Parameter selbst wurden danach 884.736 Bytes abgerufen. Bei R2 umfasst die zusätzliche Lesezählung 386.487.808 Bytes für Aufbau und Serialisierung. Sie ist weder die Dateigröße noch der maximale Arbeitsspeicher. [U17D](PT11CQ.md) verwendet BF16 und eine lokale Nummerierung. [R2](PT11CO.md) behält die ursprüngliche Router-ID, die gepackten 4-Bit-Projektionen, Kanalmasken und affine Quantisierung. Der gemeinsame Zweig hat 8-Bit-Projektionen und eine separate Gewichtung.

## Was tatsächlich ausgeführt wurde

Der R2-Router hat 256 verfügbare Experten und wählt acht je Zeile. Im Stapel liefen 63 verschiedene Experten. Die erste Auswahl war 253, 139, 250, 210, 29, 254, 198 und 196. Sie stimmt mit der unabhängigen Sortierung in doppelter Genauigkeit überein. Experte 253 wurde wegen der ersten Routerposition gewählt. Dieser Index bezeichnet keine identifizierte logische Fähigkeit.

Die R2-Konfiguration lässt `norm_topk_prob` aus. Der erste Bericht erfasst beim Lesen mit `get` dafür null. [Der Folgelauf](evidence/pt11/lexical11ct/transfer.json) unterscheidet den fehlenden Eintrag explizit. Das Labor verwendet wie der [Referenzstandard](https://github.com/Neywa-Labs/mlx-vlm/blob/17b6dd1de772062a1255798e1d6f811c54fae1bd/mlx_vlm/models/qwen4_exp/config.py#L64) die Renormierung auf die ausgewählten acht Experten. Ausschalten änderte die Ausgabematrix um 42,47 % der Norm der Ausgangsrechnung. Das misst Empfindlichkeit gegenüber der Rechenvorschrift. Daraus lässt sich keine Änderung der Antwortqualität ableiten.

Zwei eigene [affine Köpfe](PT11CP.md) forderten je sechs der zwölf Zeilen an. Drei Zeilen überlappten. Getrennte Aufrufe verarbeiteten zwölf Zeilen, ein Aufruf für alle ebenfalls zwölf und ein gemeinsamer Aufruf nur bei Bedarf neun. Bei allen drei Varianten blieben sämtliche angeforderten Entscheidungen identisch. Die Umgebung veröffentlichte beide kontrollierten Ergebnisse im gemeinsamen Fall in einem Aufruf, getrennt in zwei. Ohne Anbieter blieb sie ohne Antwort. Das belegt 25 % weniger transformierte Zeilen bei genau diesem Muster. Die Köpfe sind technische Testköpfe. Es liegt kein Laufzeitbenchmark vor.

## Wortbedeutung mit R2

Vier eigene Richtungen wurden aus 32 Fitwörtern ermittelt. Auf 24 zurückgehaltenen Wörtern mit vorgegebenem Thema ergaben sich folgende Resultate. Eine Enthaltung zählt einen halben Punkt.

| Merkmale | Treffer | Enthaltungen | Punkte | 95-%-Quantil bei 64 Permutationen |
|---|---:|---:|---:|---:|
| Reine Wortidentität | 0 | 24 | 12 | – |
| Zeichenpaare und -tripel | 14 | 1 | 14,5 | – |
| R2-Einbettung | 18 | 0 | 18 | 15 |
| MLP 0 allein | 16 | 0 | 16 | 16 |
| Eingang plus MLP 0 | 17 | 0 | 17 | 16 |

Die Einbettung erreichte mit vertauschten Themen nur zwölf Treffer. Beim Vorzeichenwechsel der Trainingsrollen kehrten sich die Antworten um. Der alte Einbettungskopf unmittelbar auf dem MLP erreichte zwölf Treffer. Ein passend neu bestimmter Kopf hilft, doch der zusätzliche Rechenschritt verbessert hier die Basis nicht. Die 24 Wörter gelten ab diesem Lauf als bekannte Prüffälle.

## Reichweite

Der MLP bekommt Eingaben des Empfängers. Ein vollständiger Decoder würde Zustände nach der Aufmerksamkeit, Normalisierung und Mischung der Residualströme sowie gegebenenfalls zusätzliche Einbettungen benötigen. Die drei PLE-Dateien aus dem Inventar mit zusammen 12.800.347.656 Bytes wurden hier nicht genutzt. Der Versuch testet weder den vollständigen Kontextpfad noch Sprachgenerierung. Welche Teile des Spenders für belastbare Schlüsse ursächlich sind, bleibt offen.
