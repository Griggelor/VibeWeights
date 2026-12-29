# PT11FA bis FE · Nachbau und Grenzen

[Ausgang](https://github.com/Griggelor/VibeWeights/commit/456d433d3ceb662a7b5bac8d9ccbc225eca2a8e5) · [Getesteter Code](https://github.com/Griggelor/VibeWeights/commit/913a3bcd1cacc284510aaff7f8f617dc8e91af73) · [Regression und Studio](https://github.com/Griggelor/VibeWeights/actions/runs/52485542238) · [Index mit Prüfsummen, Zeiten und Revisionen](evidence/pt11/assessment11fa/index.json)

Vom aktuellen Stand von `research/pt11bo-inquiry` ausführen. Die Messdaten und die letzte Prüffassung stehen in Folgecommits zum Code. Das Labor legt eigene temporäre Verzeichnisse an. Weder der lokale Nachbau noch die normalen Tests fordern Spendergewichte an. Die getrennte native Prüfung ist unten beschrieben.

## Lokale Prüfung

Getestet unter Linux x86-64, Python 3.12.16, NumPy 2.3.5 und SQLite 3.55.0. Der Archivprüfer benötigt nur die Standardbibliothek. Die Messungen verwenden zusätzlich NumPy. Befehle im Ausgangsverzeichnis des Repositorys ausführen.

```bash
export PYTHONPATH=src:scripts PYTHONUTF8=1
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
dir=docs/evidence/pt11/assessment11fa
python -B -W error "$dir/verify.py"
python -B -O -W error "$dir/verify.py"
python -B -W error -m unittest discover -s tests -p 'test_*11f*.py'
python -B -W error "$dir/reproduce.py"
python -B -W error "$dir/followup.py"
```

Der [Prüfer](evidence/pt11/assessment11fa/verify.py) prüft Größe und SHA-256 aller elf Dateien sowie inhaltliche Beziehungen zwischen den Messungen. 19 fehlerhafte Kopien durchlaufen die inhaltliche Prüfung unabhängig von Datei-Prüfsummen. Eine davon verändert die Bewertung einer nicht gemeldeten falschen Anwendung. [FD](evidence/pt11/assessment11fa/verify_fd.py) prüft auch den Vergleich der lokalen Auswahlen mit dem nativen Lauf. Ein unverändert vertrauenswürdiger Index und Prüfer werden vorausgesetzt.

[Der erste Nachbau](evidence/pt11/assessment11fa/reproduce.py) erzeugt den bereits bestehenden Ereignisleser über acht Trainingsstufen neu. Er prüft die Kennungen seiner 15 Eingaben vor und nach den Versuchen. [Der zweite](evidence/pt11/assessment11fa/followup.py) erzeugt das FA-Arbeitsverzeichnis noch einmal, ordnet jede falsche Nutzung einem Entscheidungsweg zu und wiederholt den Versuch ohne vorherige Beanstandung. Beide verwenden den [Prozessstart aus EK](evidence/pt11/inquiry11ek/reproduce.py) mit den Hash-Starts 10 und 122 und einer Zeitgrenze von 180 Sekunden je Teilprozess. Dies ist eine Abbruchgrenze des Nachbaus, keine Grenze für das Netz. Die in den Skripten angegebenen Laufzeiten dienen zur Orientierung. Der erste Nachbau benötigte unter paralleler Last 373,270 Sekunden, der zweite auf dem korrigierten FE-Stand 148,059 Sekunden. Alle acht lokal erzeugten Dateien stimmten bytegenau und die 15 Eingaben blieben unverändert.

| Studie | Messdaten und Kontrollumfang |
|---|---|
| [FA](PT11FA_RESULTS.md) | [Eingefrorene Gewichte](evidence/pt11/assessment11fa/head11fa.json) und [1.792 Auswertungen](evidence/pt11/assessment11fa/assess11fa.json) nach erneutem Laden |
| [FA2](PT11FA_RESULTS.md) | [1.536 Auswertungen](evidence/pt11/assessment11fa/confidence11fa2.json) mit 24 ausgelassenen Kalibrierstarts in getrennten Schätzungen |
| [FB](PT11FB_RESULTS.md) | [Sprachliche Rückfragen](evidence/pt11/assessment11fa/inquiry11fb.json) auf acht früheren Zweigen mit zusätzlicher Isolation der Prüfprozesse |
| [FC](PT11FC_RESULTS.md) | [Sechs Registerkonfigurationen](evidence/pt11/assessment11fa/resume11fc.json) und [zwei Prozesswechsel mit dem realen FA-Kopf](evidence/pt11/assessment11fa/review11fc.json) |
| [FD](PT11FD_RESULTS.md) | [1.408 lokale Kontrollverläufe](evidence/pt11/assessment11fa/local11fd.json), [mögliche fünfte Fragen](evidence/pt11/assessment11fa/ceiling11fd.json) und [2.048 Verläufe des nativen Auftrags einschließlich lokaler Kontrollen](evidence/pt11/assessment11fa/pivot11fd.json) |
| [FE](PT11FE_RESULTS.md) | [Nachträgliche FA-Fehlerzuordnung](evidence/pt11/assessment11fa/errors11fa.json) und [1.280 Auswertungen mit 16 neuen Starts](evidence/pt11/assessment11fa/initiative11fe.json) |

4.608 Auswertungen sind 1.792 + 1.536 + 1.280 Zweige für FA, FA2 und FE. Varianten auf derselben Kopie teilen sich die Aufgabe. Die Auswertungszahl bezeichnet keine unabhängigen Stichproben. FA und FA2 prüfen jeweils die beiden Richtungen des Ereignislesers am ersten Start. Die späteren FE-Abfragen prüfen den Rat. Eine offene Antwort zählt null, eine richtige eins, eine falsche minus vier. Ausgaben und Zeit werden separat berichtet.

## Regression und native Auslese

Die [GitHub-Prüfung](../.github/workflows/pt11bc-check.yml) installiert für die vollständige PT11-Regression zusätzlich Pillow 13.0.0, imageio-ffmpeg 0.6.0 und stellt dessen ffmpeg bereit. Der Studio-Auftrag verwendet das vorhandene Laborartefakt. Für die gesamte PT11-Testauswahl lokal dieselbe Umgebung einschließlich ffmpeg verwenden und das Muster auf `test_*11*.py` erweitern. Ein lokaler Teilbestand überschneidet sich mit der GitHub-Auswahl. Die Zahlen werden getrennt berichtet.

Der [R2-Auftrag](../.github/workflows/pt11fd-ask.yml) lässt sich über GitHub Actions auf diesem Branch gesondert starten. [Durchgeführt auf 0b32cee6](https://github.com/Griggelor/VibeWeights/actions/runs/52482624494/job/162360749305). Die native Auslese lädt und prüft 2.588.964.370 Byte. Der entpackte Ergebnisbericht wurde anhand seiner SHA-256 geprüft und im Repository hinterlegt. Die 1.408 lokalen Kontrollverläufe sind auch in der nativen Messung enthalten. Die lokale Wiederholung prüft diese Übereinstimmung. Sie führt keine erneute native Auslese durch. Keine Spendergewichte, Hostdatenbanken oder laufenden Modellkopien werden mitgeliefert. Direkte Einsparungen auf Strix Halo, unabhängige menschliche Aufgaben und Dauerbetrieb bleiben ungemessen.
