# PT11LD · Ein gemeinsames Offline-Paket für Windows und Ubuntu

**Ziel.** [KU](PT11KU_RESULTS.md) vollständig erhalten und die Versuche KX, KZ, LA sowie den lokalen Einstieg LB aus einem frisch entpackten Archiv prüfen. Am Ausgangsstand d3b2fce enthält das veröffentlichte KU-Original 74 Dateien. Der lokale Nachbau aus den historischen KC-, KH-, KO- und KU-Bauprogrammen ergab dieselben 550.291 Byte und dieselbe SHA-256-Kennung `7b5e517b2534f3326f99a47ab036d67530e5ab09f56ce7a02022dfeffbae058c`.

## Umfang und Grenzen

1. Der [Bau](evidence/pt11/peer11kx/package_ld.py) übernimmt den Inhalt des bisherigen KU-Bauprogramms. Zusätzlich je ein Modul, Versuchsskript und Testmodul für KX, KZ und LA, das LB-Skript mit Tests und die gebundenen KK- und KS-Nachweise. Die bisherige Anleitung bleibt unter dem neuen Einstieg erhalten. Teststart und Manifest werden neu gebildet. Keine Originaltexte, Bilddaten oder externen Lernbestände einpacken.
2. Der lokale Selbsttest arbeitet mit künstlichen Eingaben und gespeicherten Kennzahlen. Der komplette Nachbau der Wirkungsversuche braucht die ursprünglichen Quelldateien. Ein erfolgreicher Pakettest belegt die Ausführung der geprüften Pfade und die Übergaben. Er liefert keine neue Wirksamkeitsmessung.
3. LB benötigt `--lab`, einen Fehlerpreis von 1 oder 4 und ein freies Ziel. Bei einem Angebot pro Klasse mindestens zwei verschiedene Unterrichtsbeispiele bereitstellen. Bei gleicher gerader Menge und gleich großen, kopiefreien Köpfen gilt KR. Andernfalls prüft KN die Zeilen mit lokal zurückgehaltenen Beispielen. Ein kompletter lokaler Neuaufbau ohne Geber folgt JV. Der Entzug lässt vorherige Ausgaben bestehen. Die früheren KU-Beispiele im Archiv sind für die jeweiligen historischen Versuche ausgelegt. Eine Klasse in `examples/updated.jsonl` enthält nur ein Beispiel und erfüllt die LB-Mindestmenge mit Geber daher nicht.
4. Eine automatische Übernahme in die aktive Population ist ausgeschlossen. Nur vertraute lokale Gewichte verwenden. Das Manifest prüft die Dateiinhalte und beglaubigt keine fremde Quelle.

## Nachbau und Abnahme

Python 3.12 mit NumPy 2.3.5 und einem lokalen Dateisystem mit Hardlinks verwenden. Im Projektstamm ein neues Ziel angeben.

```text
python -I -B -W error docs/evidence/pt11/peer11kx/package_ld.py VibeWeights-PT11LD.zip
python -I -S -B -W error docs/evidence/pt11/peer11kx/check_ld.py VibeWeights-PT11LD.zip
```

Der Bau entpackt zuerst in einen leeren temporären Ordner. Der Selbsttest vergleicht die vollständigen Testnamen aus den Quelldateien mit der Liste des Testladers. Er verlangt, dass jedes deklarierte Verfahren in den vorgesehenen Testmodulen läuft. Leere Module, Fehler, unerwartete Erfolge, erwartete Fehlschläge und ausgelassene Fälle sperren die Ausgabe. Die tatsächliche Anzahl folgt aus den Testdateien des gebauten Standes. Danach müssen die vier bisherigen Demos KC, KH, KO und KU erfolgreich sein. Erst dann entsteht das endgültige ZIP. Ein vorhandenes Archiv bleibt unverändert.

Der [Paketprüfer](evidence/pt11/peer11kx/check_ld.py) bindet das historische Dateiverzeichnis des ursprünglichen KU-Archivs über die SHA-256-Kennung seiner sortierten Pfadliste. Er führt eine eigene Liste der Ergänzungen und prüft das fertige Archiv gegen Quellen, Testdeklarationen und Manifest. Die beiden generierten Dateien Anleitung und Selbsttest gleicht er mit dem Bauprogramm ab. Gegenproben mit dem alten KU-Archiv und veränderten LD-Kopien prüfen fehlende, zusätzliche und geänderte Dateien, einen wirkungslosen Selbsttest und ein falsches Manifest. Auch neu berechnete Inhaltsprüfsummen dürfen einen Unterschied zum Quellstand nicht verdecken.

Der [Workflow](../.github/workflows/pt11ld-check.yml) baut zuerst unter Windows und anschließend unter Ubuntu auf demselben Commit. Beide Plattformen führen Bau und Paketprüfung aus. Nur wenn die ZIP-Prüfsummen übereinstimmen, wird ein gemeinsames Artefakt eingestellt. Der lokale Vergleich von LF- und CRLF-Quellen ersetzt den Windows-Lauf nicht.

Im entpackten Paket `Test.cmd` oder `python -I -B -W error selftest.py` ausführen. Die Ausgabe muss ohne Auslassungen mit OK enden. Bei Bedarf vorher die Umgebung mit `python -m pip install -r requirements.txt` vorbereiten.
