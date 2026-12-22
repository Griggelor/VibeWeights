# PT11AH · Quellen, Bedienung und Wiederholung

22. Dezember 2026 · [Versuchsbericht](PT11AH_RESULTS.md) · [Vorabplan](PT11AH_PLAN.md) · [Lokaler Unterricht mit eigenen Medien](VISION11AG.md)

## Herkunft und Einsatzbereich

- [KTH Action Database](https://www.csc.kth.se/cvap/actions/) und [Aufteilung der Personen und Zeitfenster](https://www.csc.kth.se/cvap/actions/00sequences.txt). Die Anbieter nennen nichtkommerzielle Nutzung. Christian Schuldt, Ivan Laptev und Barbara Caputo, *Recognizing Human Actions: A Local SVM Approach*, ICPR 2004. Alle sechs Archive und die Zeitangaben werden gegen [sieben SHA256-Werte](evidence/pt11/video11ah/kth.json) geprüft. Das Archiv mit Klatschen enthält 99 Videodateien, die fünf übrigen je 100.
- [EPFL IXMAS, neue Ansichten und Verdeckungen](https://www.epfl.ch/labs/cvlab/data/data-ixmas10/). Die neuen Aufnahmen sind für Forschungszwecke bereitgestellt. Daniel Weinland, Mustafa Özuysal und Pascal Fua, *Making Action Recognition Robust to Occlusions and Viewpoint Changes*, ECCV 2010, [DOI](https://doi.org/10.1007/978-3-642-15558-1_46). Verwendet wird ausschließlich das Archiv der neuen, auf die Person zugeschnittenen Aufnahmen. Das [Skript](../scripts/views11ah.py) prüft den vollständigen Archivwert vor dem Lesen. Eine vorgegebene Region ist eine erhebliche Hilfe.
- [TensorFlow-Blumenarchiv](https://www.tensorflow.org/tutorials/load_data/images), individuelle Urheber und Lizenzzeilen im Archiv. [ResNet-18](https://docs.pytorch.org/vision/main/models/generated/torchvision.models.resnet18.html) liefert wie in [PT11AG](VISION11AG.md) eingefrorene Bildmerkmale. Die Videoköpfe arbeiten direkt mit Grauwertfolgen und Bewegungsmerkmalen. Nur Projektcode und abgeleitete Messwerte liegen im Repository. Die Quelle und ihre Nutzungsbedingungen gelten für die jeweiligen Materialien.

## Einen Clip abfragen

Der [Befehlsleser](../scripts/commands11ah.py) lernt in jedem Aufruf lokal auf der Forschungsgruppe aus dem EPFL-Archiv. Hierfür sind Python 3.12, NumPy, Pillow und PyAV erforderlich. Die Beispiele verwenden die Bash-Syntax aus dem Projektverzeichnis. Für PowerShell `$env:PYTHONPATH = "src;scripts"` setzen.

```bash
export PYTHONPATH=src:scripts OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONUTF8=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
python -m pip install numpy==2.3.5 pillow==13.0.0 av==16.1.0
curl --http1.1 -fSL --retry 2 -o views.zip https://documents.epfl.ch/groups/c/cv/cvlab-ixmas10/www/nixmas.zip
python scripts/commands11ah.py views.zip
python scripts/commands11ah.py views.zip --clip eigener-film.mp4 --prompt "Bitte erkenne die Bewegung."
python scripts/commands11ah.py views.zip --clip eigener-film.mp4 --prompt "Bitte schätze die Position im Film."
python scripts/commands11ah.py views.zip --clip eigener-film.mp4 --prompt "Bitte folge dem Plan zum Film." --plan plan.png --start A
```

Der lokale Clip und der Plan sind Platzhalter für eigene Dateien. Der Leser nimmt die ersten 20 Bilder, normiert auf 64 × 48 Graustufen und erwartet eine ähnlich große Person wie im zugeschnittenen Lehrmaterial. Er kennt nur die gelehrten Handlungskategorien. Ein fremdes Motiv kann fälschlich einer davon zugeordnet werden. Die Zahl der Prognose ist die erwartete horizontale Position der Pixelveränderung im nächsten Fenster in Bildbreiten. Der Plan benötigt die [kontrollierte Zeichensprache](DIAGRAM11AH.md). Im Beispiel wählen die Handlungscodes 3, 4, 7, 9, 10 und 12 Zweig 1. Diese Gruppierung ist eine Übungsregel. Eigene Bild- und Videoetiketten lassen sich weiterhin über den [widerrufbaren Dateizugang](VISION11AG.md) unterrichten.

## Messungen reproduzieren

Die Downloadbefehle und Paketversionen stehen in den jeweiligen GitHub-Abläufen. Die Programme lesen nur die explizit angegebenen lokalen Archive. Bei vorhandenem Ergebnisarchiv führt eine Abweichung zum Abbruch. Die vollständigen Linien benötigen die PT11AF- und PT11AG-Daten im selben Repository.

| Versuch | Aufruf oder Ablauf |
|---|---|
| KTH-Zeitfenster | [Downloads](../.github/workflows/pt11ah-inputs.yml) und `python scripts/video11ah.py kth` |
| Fünf Kameras | `python scripts/views11ah.py views.zip` |
| Vier lange Lernlinien | [Gewichte und Material](../.github/workflows/pt11ah-course.yml) und `python scripts/course11ah.py photos.tgz weights.pth views.zip` |
| Acht Vergleiche zum Expertenwechsel | `python scripts/rebuild11ah.py 0` für Teil 0, anschließend Teile 1 bis 3 |
| Zeichen und Gegenstände | [Planprüfung](DIAGRAM11AH.md) und [Regionsprüfung](REGION11AH.md) |
| Prüfungen | `python -m unittest discover -s tests -p 'test_*11*.py'` und `python tests/audit11ah.py` |

Die Studien laufen auf privaten Kopien. Die neu gelernten Gewichte werden im Versuch gespeichert und wieder eingelesen, anschließend verworfen. Ein globales, produktiv eingesetztes Videomodell wird dadurch nicht installiert.
