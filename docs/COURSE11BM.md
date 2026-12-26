# PT11BM · Lokales Lernen und Übernahme ausprobieren

[Ergebnisse und Entscheidung](PT11BM_RESULTS.md) · [Forschungszweig](https://github.com/Griggelor/VibeWeights/tree/research/pt11bm-learning) · [Messungen](evidence/pt11/learning11bm/)

## Ohne Download eines Modells

Ab der Projektwurzel mit Python 3.12 und NumPy 2.3.5. Bash unter Linux wurde geprüft. Unter PowerShell die Umgebungsvariablen mit `$env:PYTHONPATH="src;scripts"` und `$env:PYTHONUTF8="1"` setzen und einen eigenen Profilpfad wählen. Die Bedienung über JSON-Zeilen benötigt weder AY-Medien noch Netzwerk. Verzeichnisse für echte Profile außerhalb der Versionsverwaltung wählen.

```bash
export PYTHONPATH=src:scripts PYTHONUTF8=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
profil=$(mktemp -d)
python scripts/studio11ay.py --adaptive --personal "$profil"
```

Jede Zeile enthält eine JSON-Zeichenkette. Zuerst `"Fahrt zeit 3 s"` eingeben. Wenn die Rückfrage den Halt betrifft, folgt `"Angabe halt 0 s"`. Bei einer Frage nach dem Tempo mit `"Angabe tempo 2 m/s"` antworten und anschließend den Halt angeben. Ergebnis null Meter. In diesem Beispiel löst die Haltfrage die Aufgabe mit nur einer Auskunft. Der Zähler `updates` steigt nur für die Wahl unter Alternativen. Die erzwungene zweite Frage erzeugt keine weitere Belohnung. Die Zahl der vorgeschlagenen Teilungen steht in `regions`. `selection` nennt den Weg zur aktuellen Frage.

Mit wechselnden Sekundenwerten wiederholen. Umgekehrte Fälle entstehen mit `"Angabe tempo 0 m/s"` und `"Angabe halt nie"`. Die Wahl bleibt zufallsbehaftet. Eingabe beenden und mit demselben Profil erneut starten. Die nächste neue Aufgabe zeigt die erhaltene Erfahrung. Eine offene Frage aus der alten Sitzung ist verworfen. `"Widerruf"` leert das Training dieses Profils. Auch eine gültige Korrektur startet die Übung neu. Für einen gefahrlosen Vergleich die eingebauten temporären Profile verwenden.

```bash
python -m unittest discover -s tests -p 'test_*11bm.py'
python scripts/trajectory11bm.py
python scripts/challenge11bm.py
python scripts/method11bm.py
python scripts/compact11bm.py --evaluate
```

Die beiden ersten Studien schreiben JSON auf die Konsole. Die Methodenprobe schreibt nach `tmp/bm/method.json`, der Konverter unter `tmp/bm/`. Für die Vergleichsläufe ein frisches Arbeitsverzeichnis benutzen. Zeitangaben variieren. Die [Fragewahl](CHALLENGE11BM_RESULTS.md) und die [Übernahme der sechs Gewichte](METHOD11BM_RESULTS.md) sind getrennte Versuche.

## Weboberfläche und Daten

Mit den vollständigen [AY-Daten](COURSE11AY.md) unter `data/` den folgenden Befehl ausführen. In der Auswahl „Sprachzugang“ den Eintrag „Selbstlernen · lokal gespeichert“ am ursprünglichen Stand 16521 oder nach erfolgreicher [Laborprüfung](COURSE11BL.md) wählen.

```bash
python scripts/studio11ay.py --personal "$profil"
```

- Der Profilordner gilt im Web für das gesamte lokale Studio. Mehrere Fenster am selben laufenden Server teilen eine Sitzung. Getrennte Personen benötigen getrennte Ordner und Server. Ohne Argument gilt wie bisher `eigene/`. Die adaptive Wahl ist eine freiwillige Zusatzfunktion.
- `fragen11bm.sqlite3` enthält Zähler, Bereichsgrenzen, die jeweils letzte sichtbare Zahl pro Kontext und Merkmal, Bewertungsgewichte, Zufallszustand, Version und Prüfwerte. Sie enthält keine Chattexte, Bilder oder Audiobeispiele. Die Zahlen können persönlich sein. Das Profil ist unverschlüsselt und gehört in einen geschützten Ordner. Auf POSIX prüft die Anwendung Eigentümer und private Dateirechte. Unter Windows gelten die Rechte des Ordners.
- Eine gültige Korrektur oder ein Widerruf entfernt die Nutzlast der Übung und belässt eine Revisionsnummer zum Schutz gegen ältere Sitzungen. Alte Fenster dürfen sie nicht zurückschreiben. Nach konkurrierender Änderung Stand neu laden oder Server neu starten. Die bisherige BC-Notiz, persönliche Studio-Stände und Sicherungskopien sind davon unabhängig.
- Bei beschädigter Datei blockiert auch der normale Widerruf. Alle Server dieses Profils beenden. Den betroffenen Ordner prüfen. Für einen bewussten vollständigen Verzicht auf diese Übung allein die Datei `fragen11bm.sqlite3` samt zugehörigen SQLite-Nebendateien dieses Namens entfernen. Dann neu starten. Eine forensische Löschung oder die Entfernung externer Sicherungen ist nicht belegt.

## Gewichte und selbst gewählte Lernschritte

Der [Pocket-Export](POCKET11BM.md) verwendet die unveränderte AY-Datei 16521 und die geschützten BA/BB-Daten. Er ist auf die geprüften Archivbytes festgelegt. Neu gepackte Archive können abweichen. Den Ordner `tmp/bm/pocket` und die nachfolgenden Ergebnisdateien jeweils neu anlegen lassen. Persönliche Stimmen und Profile gehören nicht in diesen Versuch.

```bash
python scripts/pocket11bm.py --data data --out tmp/bm/pocket --examples
python scripts/crossmodal11bm.py
python scripts/voices11bm.py
python scripts/pairguard11bm.py
python scripts/pairguard11bm.py --partial --out tmp/bm/odd.json
python scripts/partial11bm.py
python tests/profiles11bm.py
```

Die [klassischen Sensorprüfungen](SENSOR11BM_RESULTS.md) messen den Erhalt der Gewichte. Der [Einzelversuch](CROSSMODAL11BM_RESULTS.md) und die [sechs Stimmen](VOICES11BM_RESULTS.md) messen anschließendes Lernen. Die zweite Studie trainiert dafür sechs neue kleine Spender. Die [Widerspruchsprüfung](PAIRGUARD11BM_RESULTS.md) verwendet genau diese Spender erneut. Bei anderer NumPy- oder CPU-Konfiguration die Referenzdatei im gleichen Lauf erzeugen. Das Skript vergleicht die Modellkennungen und bricht bei Abweichungen ab. Kandidaten werden separat geprüft, kein automatisches Überschreiben des lokalen Hörers.

## Fester Sprachspender

Der folgende Teil lädt einmalig den festgelegten öffentlichen Qwen3-Embedding-4B mit zwei Gewichtsdateien und Tokenizer, insgesamt rund 8,05 GB. Internet, freier Datenträger und genügend RAM für die CPU-Ausführung sind nötig. Es gibt keine API-Aufrufe an einen kostenpflichtigen Lehrer. Der Konverter arbeitet lokal. Die vorhandenen Studien verwenden ausschließlich öffentliche oder eigens konstruierte Wortlisten.

```bash
export OPENBLAS_NUM_THREADS=4 OMP_NUM_THREADS=4
mkdir -p tmp/bm/lang
python scripts/lexical11bm.py --teacher tmp/bm/source --acquire --student tmp/bm/lang/base --evaluate tmp/bm/lang/lexical.json
python scripts/dictionary11bm.py --teacher tmp/bm/source --evaluate tmp/bm/lang/dictionary.json
python scripts/align11bm.py --teacher tmp/bm/source --evaluate tmp/bm/lang/alignment.json
python scripts/rank11bm.py --teacher tmp/bm/source --evaluate tmp/bm/lang/ranking.json
```

Optional für den ersten Befehl `--az PFAD_ZU_ROUTES_NPZ` mit der originalen AZ-Projektion ergänzen. Das fügt die alte Kontrolle mit 38 Rechenwegen hinzu. Für eigene kleine Versuche eine UTF-8-JSON-Datei `woerter.json` mit vier Listen unter `de`, `en`, `fr` und `it` verwenden. Jeweils mindestens zwei unterschiedliche Einzelwörter aus Buchstaben, pro Sprache alphabetisch auswertbar. Die Reihenfolge muss keine Übersetzung angeben.

```bash
python scripts/align11bm.py --teacher tmp/bm/source --lists woerter.json --export tmp/bm/lang/eigen.vwd --instruct --adjust none
```

Das kleine Modell enthält die Wortformen im Klartext. Für ein eigenes Vokabular mit Apfel, Birne, apple und pear genügt danach folgende lokale Abfrage. Die ersten beiden Buchstaben des Schlüssels geben die Sprache an. Der Schüler erzwingt hier die Wahl unter den genannten Ankern. Er gibt bei unbekannten Wortformen `unknown` zurück.

```bash
python src/vibeweights/dictionary11bm.py tmp/bm/lang/eigen.vwd --anchors deApfel deBirne --words enapple enpear
```

### Übertragene Entscheidungsregel ohne erneutes Lernen prüfen

Nach dem eigenen Export mit den vier Sprachlisten kann der lokale Leser die neun auf einer getrennten Liste gelernten Zahlen verwenden. Das Beispiel prüft einen Vorschlag, eine unbeabsichtigte Änderung schwächerer Zuordnungen ist möglich. Der Leser hält die Unterrichtsschritte im Arbeitsspeicher. Ein Neustart verwendet wieder die unveränderte Ausgangsregel. Für den Übertragungsversuch verwendete jeder Schüler 48 deutsche und je 60 fremdsprachige Formen. Auf sehr kleinen eigenen Listen ist die Leistung unbekannt.

```python
import json
from pathlib import Path
import numpy as np
from vibeweights.dictionary11bm import Vocabulary
from vibeweights.rank11bm import Reader, pack

report = json.loads(Path("docs/evidence/pt11/learning11bm/ranking.json").read_bytes())
model = Vocabulary(Path("tmp/bm/lang/eigen.vwd").read_bytes())
reader = Reader(model, pack(np.array(report["weights"])))
print(reader.read("enapple"))
reader.revise({"enapple": "deApfel"}, reader.revision)
print(reader.read("enapple"))
reader.revise({}, reader.revision, forget=["enapple"])
```

Der Eintrag `None` als bestätigtes Ziel bedeutet, dass es keinen passenden deutschen Anker gibt. Die Entfernung einer früheren Bestätigung erfolgt ausdrücklich über `forget`. Der Leser gibt entweder einen zu prüfenden Vorschlag, eine Rückfrage oder eine Meldung zu einem unbekannten Wort aus. Er verändert den eigentlichen Encoder und das gespeicherte Lexikon nicht.

## Umfang der Prüfung

Der [GitHub-Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/52005036590) verbindet PT11-Tests, mehrere echte Browserpfade, Webstarts mit Profilwechsel, Export, Stimmenprüfung und Rücknahme. Dafür benötigt der Studio-Job das zeitlich befristete Testmaterial `studio-smoke` aus [AY](https://github.com/Griggelor/VibeWeights/actions/runs/51412756919). Nach Ablauf einen vertrauenswürdigen neuen Lauf mit gleichen Daten als `studio_run_id` für die manuelle Ausführung verwenden. Die Quelldaten, Lehrergewichte und exportierten Modelle liegen nicht in diesem Zweig.

Windows und Strix Halo bleiben offen. Dort mit identischen Daten die lokale Testfolge und anschließend den Stimmenlauf mit gleicher Threadzahl wiederholen. Prüfen, ob Profile getrennt bleiben, ob die vier Laufzeitdateien die Beispielaufgaben lösen und ob jede neue Hörerversion nach Neustart dieselben Ausgaben liefert. Zusätzlich Spitzenbedarf, Zeit je korrekt gelöster Aufgabe und CPU-Pfad aufzeichnen. Die lokalen Linux-Zeiten ersetzen diese Messung nicht.
