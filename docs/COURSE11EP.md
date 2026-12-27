# PT11EP bis EU · Nachbau und Messgrenzen

[Ergebnisse der Fragewahl](PT11EP_RESULTS.md) · [Unbekannte Themen](PT11EQ_RESULTS.md) · [Cale](PT11EQ2_RESULTS.md) · [Ablehnungen](PT11EQ3_RESULTS.md) · [Wiederaufnahme](PT11ER_RESULTS.md) · [Quellen](PT11ES_RESULTS.md) · [Nachfrage](PT11ET_RESULTS.md) · [Verbund](PT11EU_RESULTS.md)

[Getesteter Code](https://github.com/Griggelor/VibeWeights/commit/e0a9090e135209c18ab6df000f94d53b8a188d83) · [CI](https://github.com/Griggelor/VibeWeights/actions/runs/52170976210) · [R2-Auftrag](https://github.com/Griggelor/VibeWeights/actions/runs/52169680436) · [Messindex](evidence/pt11/utility11ep/index.json)

## Lokaler Einstieg

Vom Stamm des Repositorys aus. Für die reine Archivprüfung genügt die Python-Standardbibliothek. Die Wiederholung der Experimente verwendet Linux x86-64, Python 3.12.16 und NumPy 2.3.5. Die BLAS-Einstellungen und Prozessstarts übernimmt das Skript. Es benötigt keine Spenderdateien, Netzwerkdienste oder aktiven Nutzerdaten. Aus der älteren Messreihe wird die Funktion zum separaten Prozessstart übernommen. Beide Evidenzverzeichnisse müssen vorhanden sein.

```sh
python -B docs/evidence/pt11/utility11ep/verify.py
python -B docs/evidence/pt11/utility11ep/reproduce.py
```

Der [Prüfer](evidence/pt11/utility11ep/verify.py) kontrolliert neun Berichte anhand von Länge, SHA-256 und inhaltlichen Kriterien. Alle neun gezielten Verfälschungen in separaten Arbeitskopien wurden trotz neu berechneter Prüfsummen abgewiesen. Das ist eine Konsistenzprüfung gegen dokumentierte Sachverhalte. Der Index selbst ist kein externer Vertrauensanker.

Der [Nachbau](evidence/pt11/utility11ep/reproduce.py) erzeugt in einem temporären Verzeichnis einen neuen Empfänger und vergleicht acht vollständige lokale Berichte bytegenau. Die 288 lokalen Kontrollläufe der dritten Gruppe müssen nach Entfernen der beiden Spenderarme feldweise zum neunten Bericht passen. Die Wiederholung der Auswertung ändert den Python-Hashstart. Während des abschließenden Laufs blieben alle 15 Eingabedateien des neu trainierten Empfängers unverändert. Laufzeit 216,19 Sekunden unter teilweise paralleler Regression. Zeitwerte sind Orientierung, kein Leistungsvergleich. Die älteren Gruppen wurden separat mit [dem bisherigen Nachbau](evidence/pt11/inquiry11ek/reproduce.py) in 47,93 Sekunden bestätigt.

| Bericht | Erzeuger | Zusätzlicher Prüfschritt |
|---|---|---|
| [EP](evidence/pt11/utility11ep/ep.json) | [utility11ep.py](../scripts/utility11ep.py) | 336 Läufe, spätere Bewertungen und erneutes Laden |
| [EP2](evidence/pt11/utility11ep/ep2.json) | Dasselbe Skript mit `--adaptive` | 320 Läufe, frühere Schätzungen trotz Berichtigung erhalten |
| [EQ](evidence/pt11/utility11ep/discover11eq.json) | [discover11eq.py](../scripts/discover11eq.py) mit Empfänger | 2.080 Ereignisse mit zwei Rollen und Satzrichtungen |
| [EQ2](evidence/pt11/utility11ep/probe.json) | [lesson11ek.py](../scripts/lesson11ek.py) und [ask11ek.py](../scripts/ask11ek.py) | Dritte Gruppe, 352 Läufe einschließlich 64 R2- und Permutationsläufen |
| [EQ3](evidence/pt11/utility11ep/retain11eq3.json) | [retain11eq3.py](../scripts/retain11eq3.py) | Neuer Interpreter mit vollständigen Belegen und Rücknahme |
| [ER](evidence/pt11/utility11ep/durable11er.json) | [durable11er.py](../scripts/durable11er.py) | Zwölf harte Prozessabbrüche in temporären Kursen |
| [ES](evidence/pt11/utility11ep/origins11es.json) | [origins11es.py](../scripts/origins11es.py) | Kontaktprozess, EM-Referenz und 23 neue Varianten |
| [ET](evidence/pt11/utility11ep/et.json) | [traffic11et.py](../scripts/traffic11et.py) | 448 Läufe mit rückblickendem Bedarf oder Kontrollverfahren |
| [EU](evidence/pt11/utility11ep/portfolio.json) | [portfolio11eu.py](../scripts/portfolio11eu.py) | Getrennte Belege, alle Reihenfolgen, selektiver Entzug und Wiedereinsetzen |

Die Skripte für EP, EP2, ET und EU haben die Phasen `train`, `run` und `replay`. Jede Phase erhält dasselbe Verzeichnis über `--out`. Es darf vor dem Training noch nicht existieren. Für die beiden Auswertungsphasen zusätzlich `--host` auf das Empfängerverzeichnis setzen. Bei EP und EP2 ist `--smoke` nur eine Diagnose für einen einzelnen Start. Den Schalter in allen Phasen gleich setzen. Dieses Ergebnis darf keine Studie als bestanden ausweisen. Die Datengeneratoren sind für die Forschung mitgeliefert. Die Trennung von Prozessen, Kontrollarmen und Zufallsströmen verhindert die untersuchten versehentlichen Vorgriffe und ersetzt keine private externe Prüfung.

## Native Wiederholung von EQ2

Den [Workflow](../.github/workflows/pt11eq2-ask.yml) auf `research/pt11bo-inquiry` manuell auslösen. Er braucht Internetzugang und Platz für 2.588.964.370 Byte Spenderdateien zusätzlich zum lokalen Empfänger. Nur Tokenizer und festgeschriebene R2-Eingangsdatei werden übertragen. Die Prüfgruppe liegt während der Priorisierung und des Unterrichts außerhalb des Versuchsverzeichnisses. Die Rohmaterialien werden vor der Auslese beiseitegelegt, die Spenderdateien danach entfernt. Die Prüfung läuft nach dem Entfernen von Antworttabelle, Angebot und Hinweisen. Der Workflow lädt nur den Messbericht als Artefakt hoch. Der dauerhaft abgelegte Bericht wurde aus dem ZIP gelesen und gegen die im Auftrag ausgegebene SHA-256-Summe geprüft. Bei erneuter Ausführung die ausgegebene `EKFILE`-Zeile mit dem Messindex vergleichen. Die reine Offlinewiederholung kann die ursprüngliche Auslese nicht erneut bestätigen.

## Regression und Grenzen

```sh
export PYTHONPATH=src:scripts PYTHONUTF8=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
python -W error -m unittest discover -s tests -p 'test_*11e[p-u]*.py'
python -m unittest discover -s tests -p 'test_*11*.py'
```

Der vollständige [GitHub-Testlauf](../.github/workflows/pt11bc-check.yml) installiert zusätzlich Pillow 13.0.0 und imageio-ffmpeg 0.6.0 und richtet FFmpeg ein. Der getrennte Studio-Auftrag verwendet Playwright, Chrome und das bisherige Referenzartefakt. 2.038 PT11-Tests in 145,121 Sekunden ohne gemeldete Auslassung. Unveränderte Vergleichsregeln, Neustart und beide Studio-Suiten mit sieben und drei Tests bestanden. Die Actions v4/v5 melden die erzwungene Umstellung von Node.js 20 auf 24 als Warnung. Keine neue Modelllaufzeit. Die CI ruft die mehrminütigen Forschungsnachbauten nicht automatisch auf.

Die lokale Arbeitskopie enthält einen verifizierten Teilbestand. 838 lokale PT11-Tests mit Warnungen als Fehler in 63,566 Sekunden. Davon 67 neue Tests dieser Runde. Die lokalen Tests sind im GitHub-Lauf enthalten. Der Nachbau lief mit demselben Forschungscode, der letzte Commit ergänzte nur unabhängige EU-Tests. Studio, aktive Population, Weltbildkern und Benutzerdaten wurden nicht verändert. Die Verfahren sind ausdrückliche Laboraufrufe und noch kein zusammenhängendes autonomes Produkt. Windows-Verzeichnisschutz, reales Lehrerverhalten, Stromverlust, dauerhafter externer Speicher, Zielhardware und unabhängige natürliche Sprachproben bleiben offen.
