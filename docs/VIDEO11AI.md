# PT11AI · Material und Wiederholung

22. Dezember 2026 · [Versuchsplan](PT11AI_PLAN.md) · [Ergebnisse](PT11AI_RESULTS.md) · [Ausgaben](evidence/pt11/transfer11ai/)

## Material und Grenzen

- [Breakfast Actions](https://serre.lab.brown.edu/breakfast-actions-dataset.html) von Hilde Kuehne, Ali Arslan und Thomas Serre, CVPR 2014. [Datensatzkarte mit CC BY 4.0](https://huggingface.co/datasets/Serrelab/breakfast-actions) und [Lizenztext](https://creativecommons.org/licenses/by/4.0/). [Originalaufnahmen](https://drive.google.com/file/d/1jgSoof1AatiDRpGY091qd4TEKF-BUt6I/view) bei 15 Bildern pro Sekunde, grobe Segmentierung aus dem Spiegel. Eine Kamera pro Person und Rezept, erste verfügbare Ansicht in lexikographischer Reihenfolge ohne Stereo. Umwandlung in Graustufen bei 64 × 48. Nutzung der vorgegebenen Personenaufteilung s1 bis s3 für Unterricht und s4 für Prüfung. Von den 39 möglichen Lehrpersonen entfällt eine durch die Ähnlichkeit der Anfangsbilder. Bei Korrelation ab 0,85 zwischen den über Filme ermittelten Hintergründen zweier Personen wird die Lehrperson ausgeschlossen. Verwendet wird der Median der auf 6 × 8 Felder verkleinerten ersten Bilder. Das ist ein Näherungswert. Gemeinsame Räume aus anderer Perspektive und gemeinsame Aufnahmebedingungen bleiben möglich.
- [DAVIS 2017 TrainVal 480p](https://davischallenge.org/davis2017/code.html) von Jordi Pont-Tuset und Kollegen, *The 2017 DAVIS Challenge on Video Object Segmentation*. Lokale Forschung auf den 30 Validierungsfilmen. Das Verfahren misst einen Identitätspunkt je Objekt. Die offiziellen Segmentierungsmetriken J und F sind damit nicht vergleichbar. [Zusatzversuch](../scripts/stress11ai.py) mit synthetischer Projektionsänderung und zeitweiliger kompletter Abdeckung. Eine geometrische Bildverformung erzeugt keine neuen Ansichten verdeckter Flächen.
- [EPFL IXMAS, Blumenbilder und ResNet-18](VIDEO11AH.md) wie in der vorangehenden Forschungsprüfung. Das EPFL-Archiv enthält bereits ausgeschnittene Personen. Die Bildautoren und jeweiligen Lizenzvermerke stehen im TensorFlow-Archiv. Dieselben Prüfmedien wie in PT11AH sind hier für einen gepaarten Vergleich erneut im Einsatz. Sie sind keine neue externe Stichprobe.
- Die jeweiligen Anbieterbedingungen gelten. Das Repository enthält Code und abgeleitete Messungen. Originalmedien und Gewichte werden im jeweiligen Lauf eingelesen und nicht weiterverteilt. Alle Programme prüfen die vollständigen Quelldateien vor der Auswertung. Der reine [Beschaffungstest](../.github/workflows/pt11ai-inputs.yml) protokolliert die zuerst ermittelten SHA-256-Werte. Die vollständigen Referenzen stehen in [Breakfast](../scripts/breakfast11ai.py), [DAVIS](../scripts/track11ai.py), [EPFL](../scripts/views11ah.py) und [Fotos](../scripts/photo11ag.py).

## Ausführung

Die verlinkten GitHub-Abläufe enthalten die Befehle ab einem vollständigen Checkout, Python 3.12, Paketstände, Umgebungsvariablen und Downloadadressen. Die Messläufe sind einzeln über GitHub Actions aufrufbar. DAVIS verwendet eine eigene Python-Umgebung für OpenCV und NumPy 2.2.6. Die übrigen Messungen verwenden NumPy 2.3.5. Lokal aus dem Projektstamm im Linux-Terminal beginnen.

```bash
export PYTHONPATH=src:scripts PYTHONUTF8=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
```

| Versuch | Aufruf nach dem Bezug der Dateien |
|---|---|
| [Frühstück](../.github/workflows/pt11ai-food.yml) | `python scripts/breakfast11ai.py movies.tgz labels.tgz` |
| [Objekte](../.github/workflows/pt11ai-track.yml) | `python scripts/track11ai.py frames.zip` |
| [Perspektive und Blende](../.github/workflows/pt11ai-stress.yml) | `python scripts/stress11ai.py frames.zip` |
| [Rückfragen](../.github/workflows/pt11ai-ask.yml) | `python scripts/questions11ai.py views.zip` |
| [Weitere Personengruppen](../.github/workflows/pt11ai-rotate.yml) | `python scripts/rotate11ai.py views.zip` unter Linux mit fork |
| [Wiederherstellung und Wechsel](../.github/workflows/pt11ai-rebuild.yml) | `python scripts/rebuild11ai.py 0` für die erste von vier Teilgruppen 0 bis 3 |
| [Unterricht und Methoden](../.github/workflows/pt11ai-course.yml) | `python scripts/course11ai.py photos.tgz weights.pth views.zip` |
| [Tests und Nachrechnung](../.github/workflows/pt11ai-check.yml) | `python -m unittest discover -s tests -p 'test_*11*.py'` und `python tests/audit11ai.py` |

Jede Messung schreibt JSON hinter einer Kennung mit PT11AI. Die acht SWITCH- und vier COURSE-Ausgaben liegen einzeln je Startzahl vor. TRACK und ROTATE sind Listen in Ausgabereihenfolge. ASK, BREAKFAST und STRESS liegen jeweils als Einzelobjekt vor. `python tests/audit11ai.py --print` rekonstruiert die Zusammenfassung aus diesen Daten. Der normale Prüflauf vergleicht sie mit dem hinterlegten Ergebnis. Nur eine vollständige Wiederholung mit den Originalarchiven berechnet die Bildmerkmale und das Training erneut. Für die Textlinien werden zusätzlich die früheren Siegel und Ergebnisse geprüft. Der Vergleich gilt für die hier festgelegten CPU-Umgebungen. Die physische Windows-Zielhardware wurde in dieser Runde nicht gemessen.
