# PT11AG · Fotos, Videoausschnitte und Ablaufpläne lokal unterrichten

22. Dezember 2026 · [Versuchsbericht](PT11AG_RESULTS.md) · [Belege](EVIDENCE11AG.md) · [Planleser](GRAPH11AG.md) · [Ereignisse](EVENTS11AG.md) · [Bisheriger Dateizugang](VISION11AF.md)

## Was der Zugang leistet

[media11ag.py](../scripts/media11ag.py) liest lokale Bilder und Videofenster. Zu einer genauen Frage können beliebig benannte Klassen hinzukommen. Der trainierbare Teil ist ein eigener Projektor pro Frage. Ein unveränderter visueller Encoder liefert die Merkmale. Für jede Anwendung wird der Kopf aus den noch aktiven Lehrbelegen rekonstruiert. Er hat keinen Zugriff auf den Weltbildkern. Das Verfahren ist für kleine beaufsichtigte Kurse gedacht.

Das Ergebnis ist eine Auswahl unter den gelehrten Klassen. Bei weniger als zwei aktiven Klassen enthält sich der Kopf. Für fremde Motive existiert bislang keine zuverlässige Ablehnung. Die ausgegebenen Werte sind Regressionswerte. Ein hoher Wert ist keine kalibrierte Sicherheit. Der Zugang setzt ausdrücklich beschriftete Beispiele voraus. Ein Film allein liefert noch keinen verlässlichen Lehrplan.

## Einrichtung für den Forschungslauf

Python 3.12. Den [festgelegten ResNet-18-Stand](https://docs.pytorch.org/vision/main/models/generated/torchvision.models.resnet18.html) einmal herunterladen. Die Gewichtsdatei muss dem im [Fotoskript](../scripts/photo11ag.py) eingetragenen SHA256 entsprechen. Die lokale Anwendung lädt keine Inhalte nach. Für Video ist FFmpeg im Suchpfad erforderlich. Unter Windows in PowerShell `$env:PYTHONPATH = "src"` setzen und für den Download `curl.exe` verwenden. Auf Linux im Projektverzeichnis etwa so beginnen.

```bash
export PYTHONPATH=src
python -m pip install numpy==2.3.5 pillow==12.1.1
python -m pip install --index-url https://download.pytorch.org/whl/cpu torch==2.8.0 torchvision==0.23.0
curl -fsSL -o weights.pth https://download.pytorch.org/models/resnet18-f37072fd.pth
```

## Unterricht und Prüfung

Die Dateinamen sind Beispiele. Für einen eigenen Kurs eine JSON-Liste neben die Aufnahmen legen. Nur Material mit geklärter Nutzung einsetzen. In `lehre.json` sind mindestens zwei Klassen pro Frage nötig. Mehrere unabhängige Aufnahmen pro Klasse sind sinnvoll.

```json
[
  {"file":"auf.mp4","cue":"Was macht die Tür?","label":"öffnet","interval_ms":[500,2500],"family":"Kamera A","scene":"A1","source":"Aufnahme A1","rights":"eigene Aufnahme"},
  {"file":"zu.mp4","cue":"Was macht die Tür?","label":"schließt","interval_ms":[0,2000],"family":"Kamera B","scene":"B1","source":"Aufnahme B1","rights":"eigene Aufnahme"}
]
```

In `pruefung.json` dieselbe Frage und neue Quellen, ohne Lösung. Bei Fotos `interval_ms` weglassen. Für die Beispiele sind keine echten Tür-Aufnahmen im Repository enthalten.

```json
[
  {"file":"neu.mp4","cue":"Was macht die Tür?","interval_ms":[250,2250],"family":"Kamera C","scene":"C1","source":"Aufnahme C1","rights":"eigene Aufnahme"}
]
```

```bash
python scripts/media11ag.py teach privat weights.pth lehre.json
python scripts/media11ag.py ask privat weights.pth pruefung.json
python scripts/media11ag.py withdraw privat e000001 "Aufnahme falsch bezeichnet"
```

Die Kennung für den Widerruf ist der Ausgabe von `teach` zu entnehmen. Nach dem Rückzug bleibt der Verlauf im Journal. Beim nächsten Aufruf fließen die davon abhängigen Merkmale nicht mehr in den Kopf ein. Das ist keine Löschung der Journalzeilen, Merkmalsdateien oder Medien vom Datenträger. Ordner privat halten, einzelne Anwendung je Ordner. Schon verbuchte Zeilen bleiben bei einem Fehler in einer späteren Zeile erhalten. Eine als Prüfung registrierte Quelle bleibt von der Lehre getrennt. Quelle, Gruppe und Szene müssen korrekt angegeben werden. Abgewandelte Kopien sind ohne gemeinsame Kennung nicht immer erkennbar.

Die [Dateivorstufe](../src/vibeweights/vision_media.py) liest JPEG, PNG, WebP oder MP4, MOV, MKV und WebM. Sie skaliert auf 96 × 96 mit Rand. Videofenster von 125 bis 8.000 ms Dauer werden mit acht Bildern je Sekunde gelesen. Die beiden Zeitwerte sind Anfang und exklusives Ende in Millisekunden. Für den Beleg wird die gesamte Datei gehasht, im aktuellen lokalen Zugang einmal vollständig in den Speicher gelesen. Für große Filme kurze lokale Ausschnitte vorbereiten und die gemeinsame Herkunft beibehalten. Der Kopf erhält den Mittelwert und vier zeitlich geordnete Abweichungen vom ersten Bild. Dafür wird über das abgetastete Fenster interpoliert. Die Eingabe unterscheidet sich von der höher aufgelösten Fotoprüfung und von der künstlichen Bewegungswelt. Deren Trefferquoten sind keine Zusage für eigene Dateien.

## Die beiden anderen Zugänge

Der [Planleser](GRAPH11AG.md) folgt direkt dem Raster. Beispiel für Start A und Wahl 1 bei B im unterstützten Farbschema.

```bash
python scripts/media11ag.py follow plan.png A '{"B":"1"}'
```

Für den [Fotoversuch](../scripts/photo11ag.py) dient das unveränderte [TensorFlow-Blumenarchiv](https://www.tensorflow.org/tutorials/load_data/images) mit seinen individuellen Herkunftsangaben in `flower_photos/LICENSE.txt`. [Datensatzbeschreibung](https://www.tensorflow.org/datasets/catalog/tf_flowers). Die Gewichte bleiben separat. Die Codebasis enthält weder Originalbilder noch Gewichte. Mit `--inspect` und wiederholbarem `--box` lässt sich nach dem Versuch eine eigene Aufnahme auf die fünf gelehrten Kategorien projizieren. Rechtecke verwenden die Reihenfolge links, oben, rechts, unten in Pixeln. Eine automatische Objektsuche findet dabei nicht statt.

```bash
curl -fsSL -o photos.tgz https://storage.googleapis.com/download.tensorflow.org/example_images/flower_photos.tgz
python scripts/photo11ag.py photos.tgz weights.pth
python scripts/photo11ag.py photos.tgz weights.pth --inspect eigenes.jpg --box 0 0 160 160
```

Das Hilfsprogramm `--export` speichert private Merkmale und Prüfziele für den Forschungslauf. Die Datei enthält Antworten und darf nicht erneut zum Training oder als unbeobachtete Prüfgruppe verwendet werden.
