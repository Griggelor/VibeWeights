# PT11KU · Einen Geber auswählen und vollständig zurücknehmen

**Mit dem Laborwerkzeug lässt sich ein einzelner Einsatzkopf aus lokalem Unterricht und einem anonymen JV-Paket bilden.** Der gewählte Fehlerpreis kann verändern, ob und wie der Geber eingebaut wird. Ohne Quelle entsteht wieder der rein lokale Kopf. Das funktioniert auch ohne die früheren Studien, deren Auswertungen und die KD-Gewichte.

[Plan](PT11KU_PLAN.md) · [Programm](../scripts/select11ku.py) · [Demo](evidence/pt11/lease11kk/demo_ku.py) · [Prüfungen](../tests/test_select11ku.py) · [Ergebnisse auf getrennten Schulen](PT11KS_RESULTS.md)

## Schnelltest

Im Projektstamm oder vollständig entpackten Testpaket mit Python 3.12, NumPy 2.3.5 und einem Dateisystem mit Hardlinks ausführen. Die Demo erzeugt ihren gesamten Unterricht vorübergehend und löscht ihn nach dem Lauf.

```bash
python -I -B -W error docs/evidence/pt11/lease11kk/demo_ku.py
python -I -B -W error scripts/select11ku.py --help
```

| Versuch | Gewählter Weg | Geänderte Zeilen | Richtige Antworten von 8 |
|---|---|---:|---:|
| Geber, Preis 1 | Vollständige Zuordnung (`full`) | 8 | 8 |
| Gleicher Geber, Preis 4 | Eigenkopf (`own`) | 0 | 0 |
| Geber entzogen, Preis 1 | Reines JV-Training (`own`) | 0 | 0 |

**Die acht Aufgaben sind bewusst konstruierte Funktionsproben.** Die Geberbeispiele wiederholen den jeweiligen Fragebegriff, der im lokalen Unterricht fehlt. Die Häufigkeit wurde für einen sichtbaren Wechsel bei den beiden Preisen gewählt. Das Ergebnis belegt den tatsächlich erreichten Programmweg. Es liefert keine Prognose zur Trefferzahl bei anderen Aufgaben. Auf den [getrennten KS-Schulen](PT11KS_RESULTS.md) erreichte die gelernte Wahl bei einfachem Fehlerpreis 3.599 von 9.216 richtigen Anwendungen. Die einfachere Wahl allein nach Unterrichtsmenge erreichte 3.606. Das Hauptziel von KS ist damit verfehlt.

## Eigener Versuch

Die lokale Datei enthält ein JSON-Objekt je Zeile, jeweils mit `text` und `label`. Beispiel für zwei einzelne Zeilen einer Klasse in einer umfangreicheren Datei.

```json
{"text":"blue sky","label":"A"}
{"text":"blue ocean","label":"A"}
```

Bei einer Übernahme muss die lokale Datei alle **acht Klassen** mit jeweils derselben geraden Anzahl verschiedener Beispiele enthalten. Die gelernte Normierung bezieht sich auf acht Klassen. Die Kalibrierung vergleicht zwei Hälften. Erprobt wurden 2 bis 24 Beispiele pro Klasse in Zweierschritten. Bei größeren geraden Anzahlen meldet das Programm die Extrapolation. Die Anzahl allein garantiert keine Übertragbarkeit. Gleiche JO-Vektoren sind auch bei unterschiedlicher Schreibweise unzulässig.

Die optionale Quelle muss ein JV-Geberpaket derselben Klassenzahl sein. Nur vertrauenswürdige Pakete verwenden. Der Geber darf andere Klassennamen verwenden. Die Inhalte einer Klasse können unbekannt oder ungeeignet sein. Anonyme Gewichte und Prüfsummen garantieren weder Herkunft noch Vertraulichkeit.

```bash
python -I -B scripts/transfer11jv.py train fremd.jsonl fremd.state
python -I -B scripts/transfer11jv.py export fremd.state angebot.jv
python -I -B scripts/select11ku.py eigen.jsonl Versuch1 --lab --price 1 --source angebot.jv
python -I -B scripts/select11ku.py eigen.jsonl Versuch4 --lab --price 4 --source angebot.jv
python -I -B scripts/select11ku.py eigen.jsonl OhneGeber --lab --price 1
python -I -B src/vibeweights/deploy11jv.py Versuch1 fragen.jsonl
python -I -B src/vibeweights/deploy11jv.py OhneGeber fragen.jsonl
```

Für jede Frage eine JSONL-Zeile mit ausschließlich `text` verwenden. Jeder Export benötigt einen eigenen freien Ordner. Der Ordner enthält nur `head.jo` und `labels.json` mit der lokalen Klassentabelle. Die Ausgabe des Lernprogramms zeigt unter anderem die Methode, die Zahl geänderter Zeilen und die Laborgrenze. Texte und Klassennamen gehören nicht in diesen Bericht.

**Entzug.** Die gleiche lokale Datei ohne `--source` in ein neues Ziel übersetzen. Dann gelten die normalen JV-Anforderungen ab zwei Klassen, auch für ungleiche Beispielzahlen. Frühere Dateien bleiben unverändert. Wer nach dem Entzug weiter den alten Ordner einsetzt, verwendet weiterhin den alten Stand. Das Programm steuert keine aktive Population.

## Was die Entscheidung bedeutet

Mit Geber rekonstruiert das Programm aus den 576 früheren Vergleichszeilen von [KR](evidence/pt11/lease11kk/kr.json) die [auf KS verwendete Strategie](../scripts/holdout11ks.py). Eine vom festgelegten Fingerabdruck abweichende Historie führt zum Abbruch. Der Regler sieht nur die bereits bekannten lokalen Beispiele und die angebotenen Gewichte. Er verwendet keine aktuelle Prüfanfrage und lernt die Auswahl nicht auf KS nach.

`--price 1` bewertet eine geschätzte Reparatur und einen geschätzten neuen Fehler gleich. `--price 4` zieht den geschätzten Schaden vierfach ab. Der Preis ist eine Annahme für die Entscheidung. Er legt keine obere Grenze für tatsächliche Fehler fest. Das Programm berechnet genau den ausgewählten Kopf aus den [acht Wegen](../src/vibeweights/strategy11kr.py). Die Werte `quarter` und `half` dosieren eine teilweise Zuordnung, `kd` bestimmt die Stärke zeilenweise, `mutual` verlangt gegenseitig eindeutige Partner und `full` ordnet vollständig zu. `single` und `project` verwenden die [KQ-Projektion](PT11KQ_PLAN.md). `own` behält den Eigenkopf. Nur die KD-Wahl lädt zusätzlich die geprüften KD-Koeffizienten.

KU sortiert Beispiele innerhalb jeder Klasse wie JV und liest Geberzeilen in kanonischer Reihenfolge. Das macht den Versuch bei vertauschter Dateireihenfolge reproduzierbar. Die Halbierung des eigenen Unterrichts kann damit von der zeitlichen Aufteilung in KS abweichen. Die feste Laborstrategie ist dieselbe, die Datenaufbereitung und die Anwendung sind eigenständig.

## Nachweise und Grenzen

Die Demo trainiert und exportiert das Geberpaket über die JV-CLI. Nach Entfernen des Gebers erzeugt sie einen zweiten rein lokalen Stand. Sowohl die Antwort bei Preis 4 als auch der Entzug liefern byteweise dieselben beiden Einsatzdateien wie eine getrennte JV-Schulung. Nach dem Entfernen aller Unterrichts- und Zustandsdateien beantwortet ein isolierter Prozess die acht Fragen. Ein weiterer Test kopiert ausschließlich die für normales JV erforderlichen Module und die KU-CLI in ein temporäres Verzeichnis und schult dort ohne Geber eine ungleich besetzte Zweiklassenaufgabe.

Die Tests zählen die tatsächlich aufgerufenen Methoden, rekonstruieren die vollständige Zuordnung direkt aus den beiden Gewichten und prüfen abweichende Preise, doppelte Optionen und Lernvektoren, Eigenkopien, Formfehler, Reihenfolge, belegte Ziele, zerstörte Archive und die Warnung oberhalb des geprüften Umfangs. Der Test eines beschädigten KD-Modells erzwingt die Auswahl dieses Zweigs gezielt. Die normale Demo erreicht `full` und `own` durch den unveränderten Regler. Sie erbringt keinen vollständigen Wirksamkeitsnachweis für alle acht Wege.

Unter Linux im Projektstamm bestanden die neun KU-Tests mit Warnungen als Fehler in 7,556 Sekunden.

```bash
PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B -W error -m unittest -v test_select11ku
```
