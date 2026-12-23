# PT11AY · Lokales Studio, Daten und Wiederholung

23. Dezember 2026 · [Bedienung](../studio/ANLEITUNG.txt) · [Ergebnisse](PT11AY_RESULTS.md) · [Belege](evidence/pt11/studio11ay/) · [Versuchsaufbau](PT11AY_COURSE.md)

## Für den eigenen Rechner

Das private Paket `VibeWeights-PT11AY-Studio-Windows-x64.zip` umfasst 102.542.080 Bytes und hat die SHA-256-Prüfsumme `ecfe044e3d0f2661cd0a9ead6bda17fcf032bebdcddd81405e337af67d07d617`. Das gesamte Archiv in einen beschreibbaren Ordner entpacken und **Start.cmd** doppelt anklicken. Die portable Ausgabe enthält die App, Python 3.14.10, NumPy 2.3.5, 32 Lernstände, Unterrichtsdaten, das Beispielvideo und die Prüfberichte. Das Vorgängerarchiv ist zum Benutzen entbehrlich. Der Start über das Skript ist unsigniert. Das Terminal offen lassen. Mit Strg+C beenden.

Die [Anleitung](../studio/ANLEITUNG.txt) enthält Beispiele, die Befehle des lokalen API und einen kurzen Python-Client. Der Server lauscht auf einer freien Schnittstelle von 127.0.0.1. Die Seite benutzt zusätzlich eine zufällige Sitzungskennung. Den Server nur auf einem vertrauenswürdigen Rechner und ohne externe Freigabe betreiben. Der Browser nutzt das Mikrofon nur nach einem Klick. Die optionale Korrektur speichert Klangmerkmale und die angegebene Klasse. Diese persönlichen Daten gehören in den eigenen Ordner. Eigene Stände werden nicht nach GitHub übertragen.

**Welchen Stand nehme ich?** Die Auswahl Schüler lädt den freien Stand nach 8.192 Entscheidungen. Unter Lernstände stehen auch der Beginn, 512 und 2.048 Entscheidungen sowie vier entsprechende Vergleichsstände jeder Linie zur Wahl. Frei weiterlernen, Zuordnung erklären und Hörbeispiel korrigieren erzeugen jeweils eine eigene Kopie. Originale bleiben unverändert. Ein Chat alleine trainiert keine Gewichte. Es gibt keine Hintergrundläufe nach Beenden des Programms. Der Schalter im Chat beschränkt den Begriffsvorrat auf den bisherigen Stand. Er dient der Diagnose des sprachlichen Zugriffs.

**Was läuft auf Strix Halo?** Ein lokaler CPU-Prozess führt die kleinen NumPy-Netze, das Wörterbuch und die zusammengesetzten Ausdrücke aus. Die Bedienelemente reagieren auf HTTP-Aufrufe und zeigen den aktiven Stand. Für diese Modellform ist keine separate GPU- oder NPU-Engine nötig. Unter System lässt sich die mittlere Rechenzeit für eine Chatfrage, das Lesen einer WAV-Datei und einen Lernschritt einer Kopie messen. Die Werte hängen unter anderem vom Stand ab. Ein Windows-x64-Runner brauchte in einer Stichprobe 31,69 ms je Chatantwort, 0,934 ms für die WAV-Auswertung und 0,544 ms pro Lernschritt. Diese Einzelmessung ist kein Strix-Halo-Benchmark. Größere Bild- und Audiomodelle wären ein guter Anlass, ganze Stapel auf Beschleunigern zu vergleichen.

## Was wurde geprüft?

- [Unabhängige Rekonstruktion](https://github.com/Griggelor/VibeWeights/actions/runs/51412756919) vom PT11AW-Stand über PT11AX und die eigene Werkstatt bis zu allen vier Messpunkten von 16521 frei. Die JSON-Ergebnisse der Linie stimmten vollständig überein. Weiterlernen, erneutes Laden und Wechseln wurden auf Windows x64 ausgeführt.
- [Browser, Windows und Regression](https://github.com/Griggelor/VibeWeights/actions/runs/51414486750) mit 968 PT11-Tests und den Abrechnungen beider Phasen. Der Browsertest prüfte den Chat, eine Fahrt, eine WAV-Datei, ein mit einer Aufnahme gespeistes virtuelles Mikrofon, eine gezeichnete Eins, selbstständiges Üben, eine eigene Formulierung, Sicherung und Wiederaufnahme sowie die Systemmessung. Das Browserfenster wurde auch auf 390 Pixel Breite geprüft. Ein physisches Mikrofon und die konkrete Hardware des Nutzers sind ungeprüft.
- Aus dem fertig entpackten Archiv wurden die 1.036 Einträge der Prüfliste, alle 32 Zustände und pro Zustand die nächsten 32 Entscheidungen verifiziert. Jede der vier freien Linien lief ab 8.192 weitere 64 Schritte und wurde als eigene Kopie wieder geladen. Die Prüfung des Archivs lief auf Linux. Der Windows-Test verwendete dieselbe portable Laufzeit und eine unabhängig aufgebaute Linie.
- Die auf GitHub gespeicherten Actions-Artefakte haben begrenzte Laufzeiten. Die ausführbaren lokalen Daten liegen im persönlichen Paket. Die normalen Unit-Tests und die Abrechnung benötigen keine privaten Gewichte.

## Eigenes Experiment und bitgenaue Verifikation

In einem vollständigen Checkout des Forschungszweigs. Für den ursprünglichen Vergleich wurden unter Linux x86-64 Python 3.12 und NumPy 2.3.5 sowie folgende Einstellungen verwendet. Andere numerische Ausführungspfade können beim Weiterlernen abweichen.

```bash
export PYTHONPATH=src:scripts PYTHONUTF8=1
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
python tests/audit11ay.py
python -m unittest discover -s tests -p 'test_*11ay.py'
```

Im entpackten Studio mit denselben Umgebungsvariablen kann `python scripts/verify11ay.py --steps` die exakten Folgezustände prüfen. Unter Windows reicht für die Integritätsprüfung `runtime\python.exe -B -X utf8 scripts\verify11ay.py` ohne die Option. Für einen eigenen Lauf ab PT11AX die alten [Werkstattstände](COURSE11AX.md) und die Daten des Studios bereitstellen.

```bash
AX="/pfad/zum/entpackten/PT11AX"
AY="/pfad/zum/entpackten/Studio"
for i in 0 1 2 3
do
  python scripts/study11ay.py "$AY/data" "$AX/ax/work" ergebnis "$i" free
  python scripts/study11ay.py "$AY/data" "$AX/ax/work" ergebnis "$i" cycle
done
mkdir -p filmtest
cp "$AY/data/Fahrstrecke.mp4" filmtest/
python scripts/film11ay.py filmtest ergebnis "$AY/data"
```

Für den letzten Aufruf werden Pillow und FFmpeg mit H.264- und AAC-Unterstützung gebraucht. Die MP4-Datei hat die SHA-256-Prüfsumme `d42fce09bb51f8e84a507fd59275999767434eeb9baf7769421551dd82e1ce7a`. Die Eingabebilder werden bei der Prüfung aus der kodierten Datei gewonnen. Die feste Bildregion reicht ab Pixel 64,161 über 1.152 × 324 Pixel. Pro Szene werden die Bilder 18 bis 48 in Dreierschritten und die Tonsekunde von 2 bis 3 verwendet. Der Film liefert ein Funktionsbeispiel mit bekannter Anordnung und wiederverwendeten Tonbeispielen.

Aus den [festgehaltenen Rohaufnahmen](https://github.com/Jakobovski/free-spoken-digit-dataset/tree/26eb9aaf76e81b692f806f9140c2d2777410d7a1) lassen sich mit `sha256sum recordings/*.wav > checksums.txt` im Datenverzeichnis und anschließend `python scripts/hearing11ay.py QUELLORDNER daten` die Sprachmerkmale neu gewinnen. Für eine Filmerzeugung `--recordings QUELLORDNER/recordings` an den Filmaufruf anhängen. Andere Schriften oder Codecs können das Bild und die Auswertung verändern. Die [Quellen und Bedingungen](../studio/ANLEITUNG.txt) einschließlich CC BY-SA 4.0 für Tonbeispiele, abgeleitete Sprachmerkmale und Film liegen dem Paket bei.

## Aufbau des Pakets aus dem Repository

Die [Windows-Laufzeit und die Tonaufnahmen](../.github/workflows/pt11ay-input.yml) werden getrennt beschafft. Für den lokalen Aufbau die vollständigen Zustände erzeugen, die Originalaufnahmen und die entpackte Windows-Laufzeit bereitstellen. `daten` muss die Dateien digits.npz und speech.npz enthalten. Die Schalter und Pfade sind im [Paketbauer](../scripts/portable11ay.py) angegeben.

```bash
python scripts/catalog11ay.py daten ergebnis QUELLORDNER/recordings data
cp filmtest/Fahrstrecke.mp4 data/
python tests/smoke11ay.py
python scripts/voice11ay.py
python scripts/portable11ay.py runtime QUELLORDNER/README.md mein-studio.zip
```

Das Ausgangspaket stammt vom [getesteten Modell- und UI-Stand](https://github.com/Griggelor/VibeWeights/commit/e2dbe701f8d4565bcdd26c0ba9d2d82a60a298be). Beim Nachbau können ZIP-Zeitstempel und Archivprüfsummen abweichen. Zur Prüfung der Gewichte die einzelnen Zustandskennungen vergleichen.

## Messdaten lesen

In den [acht JSON-Protokollen](evidence/pt11/studio11ay/) steht je Zeitpunkt die Anzahl der Wahlentscheidungen, der Zustand vor und nach 32 weiteren Schritten, die Zuordnung gefundener Ausdrücke sowie die Prüfungen. Bei der Sprachprüfung stehen je Gruppe drei Zahlen für die Anzahl der Texte, die auf allen 1.536 Tupeln richtigen Texte und die Gesamtzahl richtiger Zahlenantworten. Die Verwechslungsmatrizen enthalten zeilenweise die wahre Ziffer und spaltenweise die Modellantwort. Die Dateien voice und personal berichten die getrennten Nachversuche mit Gewichtsänderung und persönlicher Erinnerung. Der Lauf vor der ersten Unterrichtsentscheidung enthält noch keinen bekannten Streckenauftrag. Eine fehlende Zuordnung wird dort als Fehler gezählt.
