# PT11JV · Lokale Modelle austauschen und wieder trennen

[Plan d7c3983](PT11JV_PLAN.md) · [Kommandozeile](../scripts/transfer11jv.py) · [Empfänger](../src/vibeweights/transfer11jv.py) · [Einsatz](../src/vibeweights/deploy11jv.py) · [Tests](../tests/test_transfer11jv.py)

**Direkt lokal benutzbarer Laborversuch.** Das Werkzeug lernt aus UTF-8-JSONL, exportiert ausschließlich die eigenen normierten Regressionszeilen ohne Klassenbezeichnungen, ordnet eingelesene Zeilen mit [JS](PT11JS_PLAN.md) zu und schreibt einen getrennt nutzbaren Klassifikator. Eine Neuschulung ersetzt den kompletten Eigenunterricht. Einzelne Quellen lassen sich aus einer neuen Revision entfernen. Keine Netzwerkfunktion, kein Zugriff auf eine aktive Population.

**Nur bei gleichem geschlossenem Klassensatz verwenden.** Der Empfänger muss mit dem Geber vorher die Bedeutung jeder Klasse abstimmen. Die lokalen Namen und die Reihenfolge dürfen abweichen. Die Option `--same-classes` bestätigt diese Voraussetzung. Gleiche Anzahl garantiert keine gleiche Bedeutung. Die Zuordnung verwendet jede fremde Zeile genau einmal und kann sich irren. Für einen geänderten Klassensatz eine neue Revision mit `train` ohne bisherige Quellen beginnen.

**Nur eigene, vertrauenswürdige Pakete verwenden.** Gewichte können Informationen über das Training enthalten. Fehlende Namen und Prüfsummen garantieren weder Vertraulichkeit noch die Identität des Absenders. Empfängerrevision und lokale Klassentabelle enthalten die eigenen Namen. Nur das Ergebnis von `export` ist für die Weitergabe vorgesehen.

## Kurzer lokaler Durchlauf

Im Projektstamm mit Python 3.12 und NumPy. Das Beispiel für eine POSIX-Shell legt einen neuen Arbeitsordner an. Die Sätze sind synthetisch. Die Eingaben für `train` und `retrain` haben genau die Felder `text` und `label`, die für `predict` nur `text`. Je Zeile ein JSON-Objekt, keine Leerzeilen. Labels sind nichtleere druckbare Zeichenketten ohne führende oder nachfolgende Leerzeichen.

```bash
set -eu
d=$(mktemp -d)
jv() { python -B -W error scripts/transfer11jv.py "$@"; }
cat > "$d/own.jsonl" <<'INPUT'
{"text":"blue cobalt","label":"Blau"}
{"text":"red ruby","label":"Rot"}
INPUT
cat > "$d/donor.jsonl" <<'INPUT'
{"text":"red","label":"Source-A"}
{"text":"blue","label":"Source-Z"}
INPUT
cat > "$d/queries.jsonl" <<'INPUT'
{"text":"red"}
{"text":"blue"}
INPUT
jv train "$d/own.jsonl" "$d/local.json"
jv train "$d/donor.jsonl" "$d/donor.json"
key=$(jv export "$d/donor.json" "$d/source.jv")
jv add "$d/local.json" "$d/source.jv" "$d/joint.json" --same-classes
jv list "$d/joint.json"
jv compile "$d/joint.json" "$d/deploy"
jv predict "$d/deploy" "$d/queries.jsonl"
cat "$d/own.jsonl" > "$d/more.jsonl"
printf '%s\n' '{"text":"blue sky","label":"Blau"}' >> "$d/more.jsonl"
jv retrain "$d/joint.json" "$d/more.jsonl" "$d/revised.json"
jv compile "$d/revised.json" "$d/revised"
jv remove "$d/revised.json" "$key" "$d/withdrawn.json"
jv compile "$d/withdrawn.json" "$d/clean"
jv train "$d/more.jsonl" "$d/reference.json"
cmp "$d/reference.json" "$d/withdrawn.json"
printf '%s\n' "$d"
```

Die Ausgabe enthält die volle Quellenkennung, dann je Anfrage eine JSON-Zeile mit dem eigenen Label `Rot` bzw. `Blau`, zuletzt den Arbeitsordner. Der Vergleich nach dem Entzug muss ohne Unterschied enden. Bei Eingabefehlern endet der Aufruf mit Fehlerstatus. Neuer Versuch mit einem freien Zielpfad. Alte Revisionen, Pakete und frühere Einsatzordner bleiben bestehen und können weiterhin genutzt werden. Ein Entzug löscht keine früheren Kopien.

## JV.1–5 · Verträge und Kosten

| Befehl | Ergebnis und Grenze |
|---|---|
| `train JSONL OUT` | Neue lokale Revision mit mindestens zwei Klassen und einem Beispiel je Klasse. Gleiche Merkmalsvektoren werden auch bei verschiedenen Texten abgewiesen. |
| `export STATE OUT` | Quellenpaket und dessen Kennung auf Standardausgabe. Fremde Beiträge werden nicht mitexportiert. |
| `add STATE PACKAGE OUT --same-classes` | Neue Revision mit einer weiteren Quelle. Eigenkopien, Mehrfachaufnahme und abweichende Zahl von Klassen werden abgelehnt. |
| `list STATE` | Eine volle Inhaltskennung je Quelle, unabhängig von der Importreihenfolge. |
| `retrain STATE JSONL OUT` | Vollständiger neuer Unterricht für die bisherigen eigenen Klassen. Eine neue Eigenkopie im Quellenbestand erfordert vorherigen Entzug. |
| `remove STATE SOURCE OUT` | Neue Revision ohne die genannte Quelle. Nur die vollständige bekannte Inhaltskennung ist gültig. |
| `compile STATE FOLDER` | Neu berechnete optimale Paarung je Quelle, Addition mit genau einer eigenen Stimme. Neuer Ordner mit `head.jo` und `labels.json`. |
| `predict FOLDER JSONL` | Frischer isolierter Python-Prozess mit 120 Sekunden Zeitgrenze. Ausgabe in Eingabereihenfolge. |

Die Merkmale folgen JO. Klein geschriebene ASCII-Buchstaben und Ziffern bilden Wörter. Wort- und Zeichentrigramme ergeben 2.048 ganzzahlige Komponenten. Eingaben ohne verwertbare Merkmale werden abgewiesen. Andere Schriftsysteme, Umlaute und Wortreihenfolge werden nur eingeschränkt erfasst. Eine ganzzahlige Klassenrichtung wird auf Länge 32.768 normiert. Jede Klasse hat bei der Zusammenführung eine lokale Richtung und je Quelle eine weitere. Ein Gleichstand bevorzugt die erste lokale Bezeichnung in sortierter Reihenfolge.

**Erweiterung nach dem Vorabplan.** Weil die Regression auch mit ungleichen Klassen funktioniert, entfiel die ursprünglich vorgesehene Gleichverteilung. Jede Beobachtung geht einmal mit ihrer tatsächlichen Klassenzuordnung in die lineare Regression ein. Die Strafe bleibt die mittlere quadratische Eingabelänge. Kein Ziehen, Ergänzen oder Verwerfen von Beispielen zum Ausgleich. Bei weniger als 2.048 Beispielen wird im Beispielraum gerechnet, ab 2.048 im Merkmalsraum. Die erste Fassung lehnte die neue Probe mit zwei zu einem Beispiel erwartungsgemäß ab. Nach Erweiterung bestehen beide Rechenwege. Das belegt keine allgemeine Ergebnisqualität bei ungleichen Häufigkeiten.

**Dateien.** Die kanonische Inhaltskennung berücksichtigt alle Zeilen einschließlich ihrer Vielfachheiten. Eine geänderte Reihenfolge erzeugt keine neue Quelle. Das Werkzeug erkennt keine nur ähnlichen Lernstände. Die lokale Revision speichert eine eigene Matrix und jede Quellmatrix getrennt. Das Quellenpaket enthält einen portablen JO-Kopf in Base64 mit Format-, Merkmals- und Prüfsummenangaben. Ein reiner Einsatzkopf benötigt 12 + 8.192 × Klassenzahl Bytes, im Beispiel 16.396 Bytes, zusätzlich die lokale Tabelle. Dateiziele werden über eine temporäre Datei und einen exklusiven Hardlink im selben Ordner veröffentlicht. Das Dateisystem muss Hardlinks unterstützen. Vorhandene Dateien und Verzeichnisse werden nicht überschrieben. Ein unterbrochener Ordneraufbau kann einen unvollständigen neuen Ordner hinterlassen. Ohne passende Tabelle startet die Vorhersage nicht.

**Getrennter Einsatz.** Die Dateien `deploy11jv.py` und `portable11jo.py` aus `src/vibeweights` gemeinsam in einen neuen Ordner kopieren. Mit NumPy, dem Einsatzordner und unbeschrifteten Eingaben genügt dort `python -I -B -W error deploy11jv.py EINSATZORDNER FRAGEN.jsonl`. Weder Lernmodule noch die Empfängerrevision sind erforderlich.

## JV.6–8 · Prüfung

```bash
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B -W error -m unittest test_transfer11jv
python -B -O -W error -m unittest test_transfer11jv
python -B -W error -m unittest test_intent11jo test_assignment11js test_transfer11jv
```

Python 3.12.16, NumPy 2.3.5. Zehn Tests in 3,885 s und optimiert in 3,284 s. 32 kombinierte JO-, JS- und JV-Tests einschließlich der zehn neuen Fälle in 3,319 s. Keine Auslassung oder Warnung. Aufruf über die echte Kommandozeile sowie separater Einsatz mit nur zwei Modulen. Veränderte Pakete, vertauschte Tabellenzuordnung, umgeordnete Quellen, zwei gleichzeitige Schreibversuche, fremde Kennung, unvollständige Bereitstellung, geänderte lokale Zuordnung und vollständiger Rückbau geprüft.

Bei gleicher Klassenstärke stimmen die synthetischen Fälle mit je einem und je zwei Beispielen exakt mit den normierten JO-Gewichten überein. Zwei zu einem gegen die unabhängige Lösung im Merkmalsraum geprüft. Zusätzlich 2.049 synthetische Anfragen mit 1.025 und 1.024 Beispielen aus den Farbangaben und laufenden Nummern. Normierte Zeilen des Merkmalsraums identisch zur separaten Lösung im Beispielraum, zusammen 1,890 s. Keine menschlichen Prüfdaten für JV ausgewertet. Das Werkzeug bleibt ein lokaler Laborversuch.

## Zusätzliche Integrationsprüfung nach den synthetischen Tests

Der [Windows-Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/52993595279) bestand mit 33 Tests einschließlich einer zusätzlichen Prüfung von nicht-ASCII-Klassen, Leerzeichen und Umlauten in Dateinamen. Die Überprüfung der Quellenliste liest jetzt vollständige Zeilen unabhängig vom Betriebssystem. Der gespeicherte Paketinhalt bleibt unverändert.

Der [Integrationsnachlauf](evidence/pt11/transfer11ji/check_deployment.py) nimmt die Trainingszeilen der vier schon ausgewerteten JS-Schulen und startet die tatsächliche JV-Kommandozeile für jeden Übergang. Keine weiteren menschlichen Prüfanfragen ausgewertet. Für jede Schule den Einsatzkopf nach dem ersten Import beider Quellen, nach weiterem Unterricht, nach Wegnahme je einer der beiden und nach Wegnahme beider auslesen. Alle 20 Gewichtsmatrizen stimmen bytegenau mit den in JS gebundenen Gewichten überein. Alle vier Zustände ohne Geber stimmen mit einer unabhängigen eigenen Neuschulung überein. 46,914 s auf Linux, Geberpaket je 841.235 Bytes. Rohtexte, Pakete und Kopfdateien bleiben in temporären Ordnern und werden nach Abschluss entfernt.

## Testpaket

[GitHub-Artefakt](https://github.com/Griggelor/VibeWeights/actions/runs/52994575520/artifacts/18342425789) · [Windows-Bau und Selbsttest](https://github.com/Griggelor/VibeWeights/actions/runs/52994575520) · [Paketbau](evidence/pt11/transfer11ji/package_jv.py). Das Artefakt enthält das ZIP mit 22 Dateien einschließlich Python-Quellen, vier synthetischen Beispieldateien und Anleitung. Das äußere Archiv und danach `VibeWeights-PT11JV.zip` in einen neuen Ordner entpacken. Das zurückgeladene äußere Archiv stimmt mit dem GitHub-Digest überein. Das enthaltene ZIP ist auf Windows und Linux bytegleich, 67.083 Bytes, SHA-256 `603e84db7d3c2fc452ffec3b928347303d97c851b012724201b02c01bdbf4b27`. Der Aufbewahrungszeitraum endet planmäßig am 30. Januar 2027. Python 3.12 und NumPy 2.3.5 werden vorausgesetzt. Für eine eingerichtete Python-Umgebung genügt unter Windows `Test.cmd` oder auf allen Plattformen `python -I -B selftest.py`. Der eigenständige Aufruf `python -B demo.py` führt die Übergänge vor und nennt den erzeugten Arbeitsordner. Die normale Demo lässt ihre synthetischen Ergebnisse zur Ansicht liegen. Das GitHub-Artefakt ist befristet. Einen neuen identischen Quellbestand im Projektstamm mit folgendem Befehl erzeugen und nach Entpacken prüfen.

```bash
python -I -B -W error docs/evidence/pt11/transfer11ji/package_jv.py VibeWeights-PT11JV.zip
```
