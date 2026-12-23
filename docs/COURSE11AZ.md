# PT11AZ · Lokales Studio und Reproduktion

[Auswertung](PT11AZ_RESULTS.md) · [Plan](PT11AZ_PLAN.md) · [Anleitung](../studio/ANLEITUNG.txt) · [Vorgänger](COURSE11AY.md)

## Ausprobieren

Die Studio-Ausgabe für Windows x64 vollständig in einen eigenen Ordner entpacken und `Start.cmd` öffnen. Im Chat bei Schüler 16521 nacheinander **Schüler** und **Gewichtsauszug** wählen. Jeweils dieselbe Frage eingeben.

> How much remains after subtraction 19 7?

Der Auszug schlägt „Zweite Zahl abziehen“ vor. Der Schüler rechnet 19 − 7 = 12. Zum Vergleich „7 mal 8“ ausprobieren. Die direkte Eingabe gewinnt in allen Modi. Ein bereits erklärter persönlicher Ausdruck gewinnt ebenfalls. Der Modus für den früheren Wortschatz schaltet die Vorschläge aus. Die Zusatzmodule dürfen keine neuen Formeln oder Beispiele in den Schüler schreiben. Frühere Stände können einzelne Wege noch nicht kennen.

**Optional** das Studio schließen und `4B-einrichten.cmd` starten. Einmalig etwa 8,1 GB Internettransfer von Hugging Face über curl. Die drei Dateien werden gegen feste Prüfsummen geprüft. Für die Installation etwa 10 GB Platz vorsehen. Danach das Studio neu starten und **Qwen 4B** wählen. Als Vergleich eignet sich „What is the perimeter of a rectangular field 6 9?“. Im vollständigen Modus ist 30 zu erwarten. Die kompakte Variante wählte im Versuch eine falsche Formel. Der vollständige Modus rechnet lokal auf der CPU. Die erste Antwort kann durch Prüfen und Laden deutlich länger dauern. Auf dem physischen Strix Halo steht die Messung noch aus. Zum Entfernen bei geschlossenem Studio den separaten Ordner `qwen4b` löschen. Eigene Stände befinden sich in `eigene`.

An der bestehenden lokalen [Schnittstelle](../scripts/studio11ay.py) kann ein Chat-Aufruf zusätzlich `reader` mit dem Wert `local`, `compact` oder `full` enthalten. `state.language` meldet die Dateiverfügbarkeit. Der Server selbst fordert keine Gewichte aus dem Netz an. Ein Vorschlag enthält `proposed=true`, den benutzten Sprachzugang und keine vorgetäuschte Sicherheit. Er ist eine erzwungene Auswahl aus 38 Wegen. Die Anzeige allein bestätigt keine Sachrichtigkeit.

## Reproduktion aus Quellcode

Python 3.12, NumPy 2.3.5 und tokenizers 0.22.1 für den Versuch. Für die alten Zustände und Quelldaten zuerst die [PT11AY-Reproduktion](COURSE11AY.md) ausführen oder den Ordner `data` aus dem unveränderten Studio verwenden. Der Build benötigt zusätzlich die Windows-Laufzeit und die Quellenangabe zu FSDD aus PT11AY. Rohgewichte und generierte Binärdateien liegen außerhalb des Git-Verlaufs. In einem leeren Arbeitsverzeichnis des Projektstands ausführen.

```bash
export PYTHONPATH=src:scripts PYTHONUTF8=1
export OPENBLAS_NUM_THREADS=4 OMP_NUM_THREADS=4
python scripts/encode11az.py
python scripts/project11az.py probes source data/language
mv source qwen4b
python scripts/english11az.py
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_CORETYPE=Haswell
export NPY_DISABLE_CPU_FEATURES=AVX512F
python scripts/meta11az.py
python scripts/assess11az.py probes data/language/tokenizer.json
python scripts/audit11az.py probes
python -m unittest discover -s tests -p 'test_weights11az.py'
python scripts/portable11ay.py runtime FSDD-README.md VibeWeights-PT11AZ-Studio-Windows-x64.zip
```

Der [unabhängige Vergleich](../.github/workflows/pt11az-reference.yml) verwendet zusätzlich CPU-Torch 2.8.0, Transformers 4.57.3 und Accelerate 1.12.0. Der portable Betrieb verwendet Python und NumPy. Der mitgelieferte Tokenizer-Code ist auf gewöhnliche deutsche und englische Aufgabentexte ausgelegt. Er wurde auf den Versuchstexten geprüft. Er implementiert keine allgemeinen Sondertoken-Regeln für Chatvorlagen. Das optionale Modell wird in BF16 gespeichert und abschnittsweise als FP32 verarbeitet. [Quellstand und Prüfsummen](evidence/pt11/weights11az/source.json) · [Lizenz](../studio/QWEN-LICENSE.txt)

Die GitHub-Läufe referenzieren kurzfristige Artefakte des Messzeitpunkts. Nach deren Ablauf die Befehle oben mit neu erzeugten Daten nutzen. ZIP-Zeitstempel und Rechenbibliotheken können Binärprüfsummen verändern. Zum Prüfen des entpackten Pakets `python scripts/verify11ay.py --steps` in der angegebenen Linux-Vergleichsumgebung verwenden. Der eingebaute Manifesttest ist eine Konsistenzprüfung. Die Windows-Laufzeit wird separat mit [Basisfunktionen](../tests/smoke11ay.py) und [Sprachzugang](../tests/smoke11az.py) geprüft. Für letzteren muss der optionale Modellordner fehlen.
