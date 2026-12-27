# PT11CN · Welche fremden Gewichte lassen sich direkt in einen eigenen Kopf übernehmen?

**Alle 20 linearen Eingriffe sind in eigenen Kopfgewichten reproduzierbar.** Der Spender muss anschließend weder installiert noch in den Speicher geladen werden. Die Aussage gilt für die hier untersuchte Matrixoperation. Für die nichtlinearen Experten siehe [CR](PT11CR_RESULTS.md).

[Vorabplan](PT11CN_PLAN.md) · [Datenleser](../src/vibeweights/tensor11cn.py) · [Versuch](../scripts/factors11cn.py) · [20 Einzelprotokolle](evidence/pt11/factors11cn/factors.json) · [Nachbau](COURSE11CN.md)

## Herkunft und Rechnung

Das [Cale-Archiv](https://github.com/ParkingSoman/Cale_Experimentation/tree/a2c0a5f1e4fbc1ad5eaf836d8ae57fe6aa14ee4d/archive/qwen4_early/purification_campaign/out) enthält in `stream_cross.safetensors` die Kalibrierungen zweier Sprachkorpora für die Schichten 10 bis 19. Die SHA-256-Prüfsumme der 1.313.797 Bytes ist `bf8fffd8140240d06dc8fc712d13d69ba29696a34a74111db6fbfff4a1847f76`. Der Leser verlangt das genaue Inventar der 40 Tensoren. Je Paar liegt D im Format 2048 × 4 und P im Format 4 × 2048 vor. Es handelt sich um nachträglich bestimmte Kalibriergewichte. Die später ausgelesenen originalen Modellparameter haben eine andere Herkunft.

Für Zeilenvektoren x führt der Eingriff zu `x − 0.5 (x Pᵀ) Dᵀ`. Direkt vor einem affinen Kopf mit Matrix W und Offset b ist das äquivalent zu `W_neu = W − 0.5 Pᵀ (Dᵀ W)` bei unverändertem b. Damit bleibt die Anzahl der Parameter im Kopf gleich. [fold](../src/vibeweights/expert11cp.py) liefert separate neue Matrizen. Die Originalköpfe blieben bytegleich. Bei einer dazwischenliegenden Nichtlinearität wäre diese Umformung im Allgemeinen falsch.

## Messung

Für jedes Paar wurden dieselben 64 Zufallsvektoren mit Seed 413 und zwei technische Prüfkörper als Köpfe eingesetzt. Ein isolierter Python-Prozess erhielt nur die veränderten Kopfgewichte und Eingaben. Die Referenz bildet die dichte Matrix separat in Float64. Der größte Fehler über alle 20 Paare lag für jeden Test unter der vorab festgelegten Grenze 0,0001.

| Prüfung | Größter Fehler |
|---|---:|
| P D gegen Einheitsmatrix, absolut | 2,73 × 10⁻⁹ |
| Halbierung in den D-Richtungen, relativ | 9,07 × 10⁻⁷ |
| Nullraum von P, relativ | 7,95 × 10⁻⁹ |
| Direkte Anwendung gegen dichte Referenz, relativ | 2,67 × 10⁻⁸ |
| Eigene Kopfgewichte nach Neustart gegen Referenz, relativ | 1,14 × 10⁻¹⁵ |

Die Tabelle rundet die Obergrenzen auf. Überspringen, Vertauschen der vier Richtungen oder Zuordnen der Nachbarschicht verursachten mindestens 0,018 relativen Fehler. 17 der 1.280 technischen Kopfentscheidungen wechselten gegenüber dem unveränderten Eingang. Der Vergleich zwischen getrennten und gemeinsam berechneten Eingaben ergab keinen Entscheidungswechsel. Bei Entfernen des Experten gab die Umgebung kein Ergebnis aus. Der vollständige Versuch wurde erneut ausgeführt und die JSON-Datei bytegleich reproduziert.

Es gibt hier keine Sprachziele und keine semantisch beschrifteten Eingaben. Aus dem Eingriff folgt weder eine Verbesserung der 17 Entscheidungen noch eine Trennung von Logik und Faktenwissen. Für eine unveränderte numerische Richtung ist zusätzlich zu gleicher Breite ein übereinstimmender Merkmalsraum nötig.
