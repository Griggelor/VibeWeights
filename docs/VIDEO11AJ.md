# PT11AJ · Lokaler Kurs, Quellen und Wiederholung

22. Dezember 2026 · [Auswertung](PT11AJ_RESULTS.md) · [Plan](PT11AJ_PLAN.md) · [Messdaten](evidence/pt11/state11aj/)

## Privaten Leser aufbauen und verwenden

Der [Leser](../scripts/reader11aj.py) baut einen eigenen Kursstand aus den Lehrdaten auf. Er kann ihn später ohne die Lehrarchive für ein lokales Foto, einen Clip und eine Anweisung verwenden. Die Anleitung setzt ein vollständiges Repository mit Python 3.12 voraus. Die Dateien in der Befehlsfolge liegen im Arbeitsverzeichnis. Die Downloadbefehle einschließlich der CPU-Variante von PyTorch stehen im [getesteten Ablauf](../.github/workflows/pt11aj-reader.yml).

```bash
export PYTHONPATH=src:scripts PYTHONUTF8=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
python -m pip install numpy==2.3.5 pillow==13.0.0 av==16.1.0
python -m pip install --index-url https://download.pytorch.org/whl/cpu torch==2.8.0 torchvision==0.23.0
python scripts/reader11aj.py teach private.npz photos.tgz weights.pth views.zip --mode grow --seed 16521
python scripts/reader11aj.py apply private.npz weights.pth blume.jpg bewegung.mp4 "umgekehrt beide"
```

Der erste Aufruf erzeugt eine neue lokale Datei und lehnt das Überschreiben ab. Im zweiten Aufruf sind Foto und Film Platzhalter für eigene Medien. Der Leser benötigt mindestens 24 Bilder und nutzt Bildindex 4 bis 23. Ein einzelner Darsteller sollte ähnlich groß wie in den Lehrclips erscheinen. Die Fotoindizes 0 bis 4 stehen in der Reihenfolge daisy, dandelion, roses, sunflowers, tulips. Für den Film erscheint der ursprüngliche EPFL-Handlungscode. `groups` liefert die beiden vorgegebenen Übungsgruppen aus PT11AI. `branch` und `path` zeigen die Anwendung auf einen kleinen vorgegebenen Plan. Die Anweisung „umgekehrt beide“ wählt Zweig 0 genau dann, wenn beide Gruppenwerte 1 sind. Eine unerkannte oder widersprüchliche Bedingung gibt `null` zurück. Bei völlig fremden Bildinhalten kann der Leser trotzdem eine bekannte Kategorie angeben.

Die beiden visuellen Köpfe sind über den privaten Namensraum der Schule zugänglich. Der Leser lädt ein vertrauenswürdiges lokales NumPy-Archiv ohne Pickle. Es enthält die Parameter, Zuständigkeiten und Optimiererzustände. Die Unterrichtsquellen, ihre Reihenfolge und der Wiederholungsspeicher sind für eine vollständige Rekonstruktion separat nötig. Ein lokaler Kursstand wird nicht dem Weltbildkern zugewiesen. Die in der Forschung rekonstruierte frühere Textlinie ist kein Bestandteil dieser Datei. Der Aufruf zum Aufbau lädt auch die Prüfmedien, um die geladenen Ausgaben mit dem trainierten Stand zu vergleichen. GitHub speichert keine Kopie des lokalen Modells.

## Material

- [Breakfast Actions](https://serre.lab.brown.edu/breakfast-actions-dataset.html), Hilde Kuehne, Ali Arslan und Thomas Serre, CVPR 2014. [Datensatzkarte mit CC BY 4.0](https://huggingface.co/datasets/Serrelab/breakfast-actions) und [Lizenz](https://creativecommons.org/licenses/by/4.0/). [Herkunft der Originalvideos und Annotationen](VIDEO11AI.md). Je Person und Rezept die erste reguläre Kamera. Die veröffentlichten Personengruppen s1 bis s3 dienen der Lehre, s4 der Prüfung. SHA-256 gegen PT11AI und keine identischen Videodateien. Aus den ersten Bildern jeder Person entsteht ein Medianbild. Ab Korrelation 0,80 der Helligkeitsraster oder 14 geometrisch bestätigten ORB-Übereinstimmungen mit einer Prüfperson entfällt die gesamte Lehrperson. Drei Lehrpersonen entfallen. Unbekannte Raumidentitäten und andere Kamerawinkel bleiben eine Grenze. Der Datensatz ist eine gemeinsame Quelle. Vollständig getrennte Umgebungen gibt es nur in der synthetischen Kontrolle.
- [MOT16](https://motchallenge.net/data/MOT16/), Anton Milan und Kollegen, *MOT16: A Benchmark for Multi-Object Tracking*. [Annotationsbeschreibung](https://doi.org/10.1007/s11263-020-01393-0). Alle sieben öffentlich annotierten Trainingssequenzen als Messmaterial ohne Anpassung an ihre Treffer. Prüfsumme des 1,9-GB-Archivs im [Programm](../scripts/track11aj.py). Anfangsrahmen und öffentliche Detektionsvorschläge sind Hilfen. Lokale Zuordnung einer Spur innerhalb eines Films, keine personenbezogene Identifikation oder Ranglisteneinreichung. Sichtbarkeit aus der Annotation ist ein Näherungswert.
- [EPFL IXMAS, TensorFlow-Blumen und eingefrorenes ResNet-18](VIDEO11AH.md). Verwendung im bisherigen Forschungsrahmen mit den jeweiligen Quellenbedingungen und individuellen Lizenzangaben im Fotoarchiv. Bei den Fotos sind Prüfautoren und Lehrpersonen getrennt. Der Kurs prüft je Klasse die nächsten 16 Bilder nach 80 bereits verwendeten Bildern. Die Filmprüfung umfasst bei den beiden bisherigen Prüfpersonen alle 280 Ausschnitte mit mindestens 53 Bildern. Sie verwendet das Fenster 29 bis 52, daraus wie bisher die inneren 20 Bilder. Die Auswahl bevorzugt lange Handlungen. Die Ansichten eines Ereignisses sind abhängig. Für Rückfragen und Kameravergleich gelten eigene Fenster und Prüfgruppen.
- Der [synthetische Prüfstand](../scripts/bench11aj.py) berechnet 24 Graubilder eines gleitenden Körpers vor dem Anhalten. Je zwei Gegenwelten haben dasselbe letzte Bild und entgegengesetzte Bewegungsrichtung. Die konstante Verzögerung von 0,48 und der letzte Bewegungszustand bestimmen den Ruheort. Eine festgelegte Sortierregel ordnet der Ruhezone den ersten Griff und der Geschwindigkeit den zweiten zu. 16 getrennte Lehr- und acht Prüfhintergründe. Vereinfachte Mechanik, kein realer Küchenversuch.

## Reproduktion der Messungen

Die folgenden GitHub-Abläufe enthalten die jeweils vollständigen Befehle. Die beiden OpenCV-Versuche verwenden eine eigene Umgebung mit NumPy 2.2.6. Downloads und Auswertungen laufen auf CPU. Der lokale Leser und die Hauptkurse verwenden NumPy 2.3.5. Windows auf der physischen Zielmaschine wurde nicht vermessen.

| Versuch | Einstieg |
|---|---|
| [Quellen und Aufteilungen](../.github/workflows/pt11aj-inputs.yml) und [MOT16](../.github/workflows/pt11aj-source.yml) | Dateiformate und Vollständigkeit |
| [Handgriffe](../.github/workflows/pt11aj-food.yml) | `python scripts/breakfast11aj.py movies.tgz labels.tgz` |
| [Reale Unterbrechungen](../.github/workflows/pt11aj-track.yml) | `python scripts/track11aj.py mot.zip` |
| [Rückfragen und Kameras](../.github/workflows/pt11aj-ask.yml) | `python scripts/questions11aj.py views.zip` |
| [Acht geschützte Linien](../.github/workflows/pt11aj-rebuild.yml) | `python scripts/rebuild11aj.py 0` für die erste Teilgruppe, dann 1 bis 3 |
| [Vier Kurse und Methoden](../.github/workflows/pt11aj-course.yml) | `python scripts/course11aj.py photos.tgz weights.pth views.zip` |
| [Ideale Kategorien](../.github/workflows/pt11aj-oracle.yml) | `python scripts/diagnose11aj.py views.zip` |
| [Erkannte Kategorien](../.github/workflows/pt11aj-pair.yml) | `python scripts/pair11aj.py photos.tgz weights.pth views.zip` |
| [Regression und Nachrechnung](../.github/workflows/pt11aj-check.yml) | `python -m unittest discover -s tests -p 'test_*11*.py'` und `python tests/audit11aj.py` |

Die Programme schreiben pro Messung eine JSON-Zeile mit PT11AJ-Kennung. SWITCH und COURSE liegen je Startzahl vor. TRACK, ORACLE und PAIR sind Listen in Ausgabereihenfolge. ASK, BREAKFAST, READER und BENCH sind Einzelobjekte. Die Nachrechnung führt den synthetischen Prüfstand nochmals aus, vergleicht historische Schutzreferenzen und prüft die Messwerte auf Konsistenz. `python tests/audit11aj.py --print` rekonstruiert die Zusammenfassung. Die vollständige Neuberechnung der Filme und der Trainingsschritte erfordert die zugehörigen Quellarchive.
