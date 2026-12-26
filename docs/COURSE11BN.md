# PT11BN · Lokale Versuche

[Ergebnisse](PT11BN_RESULTS.md) · [Daten](evidence/pt11/feedback11bn/) · [Forschungszweig](https://github.com/Griggelor/VibeWeights/tree/research/pt11bn-feedback)

## Eine englische Antwort in zwei Sprachen verwenden

In der Projektwurzel mit Python 3.12 ausführen. Für dieses Beispiel genügen die Standardbibliothek und die im Repository gespeicherte Entscheidungstabelle. Der isolierte Prozess hat keinen Modellzugriff.

```bash
tabelle=docs/evidence/pt11/feedback11bn/decisions.json
python -I src/vibeweights/bridge11bn.py "$tabelle" <<'EOF'
{"op":"ask"}
{"op":"read","key":"itsetaccio"}
{"op":"teach","key":"ensieve","target":"deSieb","revision":0}
{"op":"read","key":"frtamis"}
{"op":"read","key":"itsetaccio"}
{"op":"forget","key":"ensieve","revision":1}
{"op":"read","key":"itsetaccio"}
EOF
```

Der Schüler fragt nach `ensieve`. Für `itsetaccio` gibt es zunächst eine Lücke. Nach der Lektion nennen die beiden Abfragen `deSieb` und die Quelle `ensieve`. Nach dem Widerruf bleibt für `itsetaccio` wieder eine Lücke. Die Antwort auf den Löschbefehl selbst gilt dem englischen Schlüssel. Dessen ursprünglicher Vorschlag kann weiterhin bestehen. `review` ist ein Vorschlag zur Prüfung. Unbekannte Formen liefern `unknown`.

- Mit `--anchors 40`, `60` (Vorgabe) oder `80` den Umfang der deutschen Liste wählen. `target: null` in einem teach-Objekt bestätigt eine Lücke. Für eine Berichtigung denselben Schlüssel mit aktuellem Revisionsstand erneut lehren.
- Optional `--save NEUE_DATEI` beim Start. Der Prozess schreibt erst am Eingabeende. Mit `--resume DATEI` wieder laden und zum Weiterschreiben eine andere Zieldatei angeben. Persönliche Informationen aus diesen unverschlüsselten Versuchsdateien heraushalten. Eine Rücknahme löscht ältere Kopien nicht.

## Eine Familie von Rückfragen verlernen

Unter Linux mit NumPy 2.3.5 in einer eigenen Python-Umgebung. Für den Dialog auf der Kommandozeile sind keine Mediendaten nötig.

```bash
export PYTHONPATH=src:scripts PYTHONUTF8=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
profil=$(mktemp -d)
python scripts/studio11ay.py --adaptive --personal "$profil"
```

Je Zeile eine JSON-Zeichenkette eingeben. Auf `"Fahrt zeit 3 s"` je nach Frage mit `"Angabe tempo 0 m/s"` oder `"Angabe halt 0 s"` antworten. Erwartet werden null Meter und beim ersten Beispiel ein Lernschritt. Dann `"Widerruf Fahrt"`. Das Ergebnis enthält `cleared_scope` mit Wert `fahrt`. Auch `"Widerruf Versand"` und `"Widerruf Messnotiz"` sind möglich. **Ein einzelnes „Widerruf“ oder eine gültige Korrektur setzt weiterhin das ganze Rückfragetraining zurück.**

Für die Oberfläche mit [AY-Daten](COURSE11AY.md) den Befehl ohne `--adaptive` ausführen und „Selbstlernen · lokal gespeichert“ am Stand 16521 oder nach erneuter Laborprüfung wählen. Pro Person ein privater Profilordner und ein eigener Server. Der Modus speichert in `fragen11bm.sqlite3` unter anderem Zähler, Bereichsgrenzen und letzte Zahlenwerte unverschlüsselt. Nach konkurrierender Änderung neu laden und den Vorgang prüfen. [Profil und Sicherungen](COURSE11BM.md) · [Geltungsgrenzen](SCOPED11BN_RESULTS.md)

## Auswertung ohne erneuten Spenderabruf

In derselben Bash-Sitzung mit neuen Ausgabepfaden ausführen. Für Wiederholungen eine frische Arbeitskopie oder die jeweiligen Ausgabeoptionen verwenden.

```bash
mkdir -p tmp/bn tmp/bm
python -m unittest discover -s tests -p 'test_*11bn.py'
python scripts/scoped11bn.py
python scripts/bridge11bn.py docs/evidence/pt11/feedback11bn/decisions.json --out tmp/bn/bridge.json
```

Die drei Wahrheitswerte der letzten Ausgabe sind `True True False`. Sie bezeichnen den Vergleich der Verfahren bei 40, 60 und 80 Ankern. Die letzte Variante verfehlt das Forschungsziel. Für den freiwilligen Neuaufbau der Tabelle lädt der nächste Befehl rund 8,05 GB öffentliche Encoderdateien. Er benötigt entsprechend Speicher und Netzwerk. Der [GitHub-Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/52007799788) benutzte vier Rechenthreads. Die Laufzeit steht in der Ergebnisdatei und variiert.

```bash
OPENBLAS_NUM_THREADS=4 OMP_NUM_THREADS=4 python scripts/compile11bn.py --teacher tmp/bn/source --acquire --out tmp/bn/decisions.json
```

## Eine kleine Hörpopulation anlegen und verkleinern

Nur mit dem unveränderten [AY-Datensatz und BM-Export](COURSE11BM.md) unter `data/`. Die [CI](../.github/workflows/pt11bc-check.yml) verwendet das zeitlich befristete Archiv `studio-smoke` aus [Lauf 51412756919](https://github.com/Griggelor/VibeWeights/actions/runs/51412756919). Ist das Archiv abgelaufen, braucht man eine erhaltene identische Kopie oder muss die Daten erneut bereitstellen. Die Prüfung der Archivbytes im Export beibehalten.

```bash
python scripts/pocket11bm.py --data data --out tmp/bm/pocket --examples
python scripts/voices11bm.py
python scripts/listen11bn.py demo --out tmp/bn/voice.vwp
python scripts/listen11bn.py show tmp/bn/voice.vwp
python scripts/listen11bn.py listen tmp/bn/voice.vwp data/clips/9.wav
kopf=$(python scripts/listen11bn.py show tmp/bn/voice.vwp | python -c 'import json,sys; print(json.load(sys.stdin)["heads"][0])')
python scripts/listen11bn.py forget tmp/bn/voice.vwp "$kopf" --out tmp/bn/less.vwp
python scripts/listen11bn.py show tmp/bn/less.vwp
```

Die Demo baut die erste Linie der dritten Reihe nach. Lokal ergaben 36 simulierte Auskünfte drei Spezialisten in 38.644 Byte, nach der Entnahme zwei in 33.480 Byte. Die ursprüngliche Datei bleibt erhalten. Bei Clip 9 gab der gewählte Kopf 9 aus, die Basis 1. Bei Clip 6 blieb die Basis zuständig und schlug 8 vor. Die neun Clips prüfen Bedienung und Pfadwahl. Überschneidungen mit Lernmaterial sind möglich. Kein Mikrofonbetrieb.

## Vollständige Hörversuche

Nach dem BM-Export mit denselben Umgebungsvariablen und Dateien ausführen. Die JSON-Dateien unter `tmp/bn/` enthalten auch verworfene Kandidaten oder ausgebliebene Änderungen. [Einzelheiten zur Auswahl](INQUIRY11BN_RESULTS.md) · [Erhaltung](RETAIN11BN_RESULTS.md)

```bash
python scripts/inquiry11bn.py
python scripts/retain11bn.py
python scripts/expert11bn.py
python scripts/population11bn.py
python scripts/admission11bn.py --workers 3
python scripts/reserve11bn.py --workers 3
```

Die umfassende PT11-Regression benötigt weitere Pakete einschließlich Pillow und FFmpeg. Für die Webprüfungen kommen Playwright und Chrome hinzu. Versionen und genaue Reihenfolge stehen im [Prüfablauf](../.github/workflows/pt11bc-check.yml). Der CI-Lauf deckt die CLI, Sprachwiedergabe, erste Populationsprobe und Browserpfade ab. Die Varianten der Aufnahme und Schwelle wurden lokal gemessen. Windows und Strix Halo bleiben offen.

Die Gewichte können bei erneutem Training je nach Rechenbibliothek im Detail abweichen. Zum Abgleich mit der GitHub-Demo auf passender x86-64-Hardware vor dem Start `export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F` setzen. Im [Prüfprotokoll](evidence/pt11/feedback11bn/verification.json) stehen der lokale und der auf GitHub beobachtete Dateiwert. Modellkennungen immer aus der eigenen Datei lesen.
