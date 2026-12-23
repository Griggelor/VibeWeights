# PT11BB · Messlabor für den lokalen Schüler

[Auswertung](PT11BB_RESULTS.md) · [Versuchsplan](PT11BB_PLAN.md) · [Eingabegrößen und Konventionen](COURSE11BA.md) · [Messdaten](evidence/pt11/compiler11bb)

## Drei Beispiele ohne weitere Modelle

Im Quellstand des [Entwicklungszweigs](https://github.com/Griggelor/VibeWeights/tree/research/pt11bb-compiler) genügt für diese Abfragen Python 3.12 mit seiner Standardbibliothek. Die Befehle gelten ab dem Projektordner unter Bash. In PowerShell vor den Python-Befehlen stattdessen `$env:PYTHONPATH="src;scripts"` setzen.

```bash
export PYTHONPATH=src:scripts
python scripts/lab11bb.py 'Reinheit nach Dephasierung' .5 0
python scripts/lab11bb.py note 'X Plus 10 %' 1 0 0
python scripts/lab11bb.py film 1 2
```

Der erste Aufruf liefert etwa 0,624992. Der zweite setzt eine Messnotiz in eine Messvorschrift um und wertet sie am Bloch-Vektor (1, 0, 0) aus. Das ergibt 0,9. Der dritte verwendet den gespeicherten Zustand der ersten Filmszene. Zwei Sekunden nach der angesagten Zeit liegt der Wagen bei −19,442 Metern. Die Konsole zeigt beim Film die unbearbeitete Schätzung, einschließlich der Hörfehler in Szene 6 und 7.

## Chat im Studio

Den Datenordner des bisherigen Studios als `data` in den neuen Quellstand kopieren oder nach [PT11AY](COURSE11AY.md) rekonstruieren. Das alte Windows-ZIP enthält den neuen Code nicht. In einer Python-Umgebung mit NumPy 2.3.5 und dem Suchpfad von oben `python scripts/studio11ay.py` ausführen. Beim freien Schüler 16521 mit 8192 Schritten den Sprachzugang **Messlabor · 16521** wählen. Über die lokale Schnittstelle entspricht das `reader="lab"`. Der frühere Modus „Assimiliert“ zeigt den Stand mit acht Physikfunktionen. Beim Weiterlernen an einer Kopie wechselt der Elternstand und das Labor wird deaktiviert.

| Eingabe | Erwartete Reaktion |
|---|---|
| `Reinheit nach Dephasierung 0,5 0` | Ungefähr 0,625 bei halber Kohärenz |
| `CHSH 45 Grad 1` | Ungefähr 2,82842 |
| `CHSH Wert 0,25 1` | Rechenweg bestätigen oder neu formulieren |
| `Messnotiz X Plus 10 % \| 1 0 0` | Wahrscheinlichkeit 0,9 |
| `Filmszene 1 2` | −19,442 m |
| `Filmszene 6 2` | Rückfrage zur Zeit |
| `Filmszene 6 2 \| 6` | Mit bestätigten sechs Sekunden etwa 37,361 m |

Ohne Einheit liegen beide Zahlen für die Physikfunktionen in [−1, 1]. Für Winkel entsprechen sie Vielfachen von π. Ein normierter Stärkewert b steht für (1+b)/2. Bei expliziter Winkelangabe in Grad oder rad wird eine Stärke direkt in [0, 1] angegeben. Messnotizen brauchen eine Achse, ein Vorzeichen und einen symmetrischen Anzeigefehler zwischen 0 und 40 Prozent. Beim Film bezeichnet die zweite Zahl die Zeit nach der angesagten Fahrzeit. Die Rückfrage korrigiert nur die aktuelle Berechnung. Ein dauerhaftes Umlernen des Hörers findet dabei nicht statt.

## Was beim Neustart übrig bleibt

[study11bb.py](../scripts/study11bb.py) kopiert genau fünf Dateien in einen leeren Ordner und startet dort einen isolierten Python-Prozess. Die Eingabe enthält Fragen und Prüfpunkte. Die Auswertung gegen die Sollwerte erfolgt außerhalb des Prozesses.

- [protected.json](evidence/pt11/assimilation11ba/protected.json) und [extension.json](evidence/pt11/compiler11bb/extension.json) enthalten den geschützten Schüler und die Ergänzung. Der Zusatz ist über SHA-256 an den Schüler gebunden. Seine eigene Prüfsumme lautet `1a242fbe849179f945c1697fcdaafa618a35f15ffe98e59f70a91958fa98e065`.
- [child11ba.py](../src/vibeweights/child11ba.py), [compiler11bb.py](../src/vibeweights/compiler11bb.py) und [lab11bb.py](../scripts/lab11bb.py) enthalten den benötigten Rechencode. Der Prozess verarbeitet bereits übersetzte Messungen und Szenen. Er hat keinen Zugriff auf die ursprünglichen Spender, den Film oder die Messdokumente.

## Wiederholung des Experiments

In einer frischen Arbeitskopie mit den Studio-Daten, `data/speech.npz`, `data/Fahrstrecke.mp4` und FFmpeg im Suchpfad arbeiten. Der Studienlauf schreibt die erzeugten JSON-Dateien im Ordner [compiler11bb](evidence/pt11/compiler11bb) neu. Die Werte der Eingabedatei `language.json` und des Schichtvergleichs bleiben erhalten.

```bash
export PYTHONPATH=src:scripts PYTHONUTF8=1
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
python -m pip install numpy==2.3.5 pillow==13.0.0 imageio-ffmpeg==0.6.0
python -m unittest discover -s tests -p 'test_compiler11bb.py'
python scripts/study11bb.py
python tests/audit11bb.py
python tests/smoke11bb.py
```

Der [Workflow](../.github/workflows/pt11bb-check.yml) zeigt bei Bedarf die Einbindung des FFmpeg-Programms und den Wiederaufbau des Films aus den neun WAV-Dateien von PT11AY. Der ursprüngliche Film hatte SHA-256 `d42fce09bb51f8e84a507fd59275999767434eeb9baf7769421551dd82e1ce7a`, der auf GitHub neu kodierte Film `4f984e9933ee7e071e3cfc9976fea7ba057bd26139a19d5f6e781c68ed37c4a3`. Der [Wiederholungslauf](https://github.com/Griggelor/VibeWeights/actions/runs/51447767134) prüft die Entscheidungen und Ergebnisgrenzen. Die temporären Studio- und Windows-Artefakte können ablaufen. Die lokale Wiederholung mit dem vorhandenen Datenordner ist davon unabhängig.

Für den Schichtvergleich genügen die gespeicherten Ähnlichkeiten zu den Unterrichtstexten in [layers.z64](evidence/pt11/compiler11bb/layers.z64). Die entpackte JSON-Datei hat SHA-256 `37ab3a7554add1359d44918688f0b9ca09bd30ede45e9382c927f92e75e5f3a0`. Der optionale [Encoderlauf](../.github/workflows/pt11bb-encoder.yml) verwendet NumPy 2.3.5, tokenizers 0.22.1, curl und `python scripts/documents11bb.py`. Das lädt rund 8 GB für die festgelegte Qwen-Revision und erzeugt `layers.json` im Arbeitsordner. Die Studie verwendet den geprüften, komprimierten Stand. Eine neue Ausgabe sollte vor einem Austausch separat verglichen werden.

## Welche Ideen wurden aufgegriffen?

- [What the Weights Say and What the Model Knows](https://arxiv.org/abs/2612.35664) gab den Anstoß, unterschiedlich angeordnete Gewichte bei gleicher Funktion zu testen.
- [From LoRA to Language](https://arxiv.org/abs/2611.09454) motivierte die Funktionsproben und die Kontrolle mit beschädigten Spendern. Das Auslesen echter LoRA-Adapter in natürliche Sprache bleibt offen.
- [Video-as-Weights](https://arxiv.org/abs/2611.28221) führte hier zum Vergleich von Szenengewichten mit und ohne gespeicherten Rest. Der Versuch verwendet eine vorgegebene Fahrstrecke.
- [IMPACT](https://arxiv.org/abs/2612.28156) war Anlass für die selektive Untersuchung von Zwischenzuständen. Die Auswahl erfolgt hier über die Güte der späteren Messung. Eine Ausrichtung verschiedener Tokenizer wurde nicht implementiert.
