# PT11AW · Selbst gewählten Unterricht wieder aufnehmen

23. Dezember 2026 · [Ergebnisse](PT11AW_RESULTS.md) · [Plan](PT11AW_COURSE.md) · [Code der Schüler](https://github.com/Griggelor/VibeWeights/commit/349c1363c7492e8c15a1db43edd2e58654862a5d) · [Messdaten](evidence/pt11/sheet11aw/)

## Gesicherter Bestand

Das private Archiv `VibeWeights-PT11AW-Lernstand.zip` hat 167.271.382 Bytes. SHA-256 ist `3973bae44c17851c4b1948ed52892e369afc3f7fb34b2fcd6dda28a77c112a0a`. Der Lernstand enthält keine Programme. Zum Laden das vollständige Projekt auf dem Forschungszweig verwenden. Für die numerisch exakte Wiederholung wurden auf x86-64 Python 3.12 und NumPy 2.3.5 verwendet.

Der Index 0, 1, 2 oder 3 bezeichnet in dieser Reihenfolge die Schüler 16521, 16522, 17521 und 17522. Unter state liegen jeweils die Gewichte als NPZ und der passende Verweis als JSON. Der Lernstand mit erfragten Zuordnungen hat die Endung dialog. Diese zwölf Zuordnungen werden nur bei genau passendem Wortlaut verwendet. Die Datei dialog vor der Liniennummer dokumentiert die Fragen und den Versuch.

| Endung hinter der Liniennummer | Stand |
|---|---|
| dialog | Hauptlauf mit zwölf gespeicherten Beispielantworten |
| free-16384 | Freie Wahl vor dem Zusatzversuch |
| timing-16384 | Gleich viele zeitlich umverteilte Leseübungen |
| broken-2048 | Vergleich mit absichtlich vertauschten Ergebnissen, für weitere Vergleiche aufbewahrt |

## Lokale Prüfung

Das Archiv entpacken und im vollständigen Projekt in Bash ausführen. Für CACHE einen neuen Pfad mit etwa 1,1 GB freiem Platz angeben. Der wiederherstellbare Zwischenspeicher muss nur einmal angelegt werden. Seine Prüfsummen werden mit den veröffentlichten Werten verglichen. Andere Prozessorpfade oder Bibliotheksversionen können die bitgenaue Wiederholung beeinflussen.

```bash
export PYTHONPATH=src:scripts PYTHONUTF8=1
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
ROOT="/pfad/zum/entpackten/Lernordner"
CACHE="/pfad/zur/neuen/Blattablage"
python scripts/leaves11aw.py "$ROOT" "$CACHE"
python tests/audit11aw.py
python scripts/verify11aw.py "$ROOT" "$CACHE" "$ROOT/state"
python scripts/dialog11aw.py "$ROOT" "$CACHE" "$ROOT/state"
```

[Prüfung der Lernstände](../scripts/verify11aw.py) und [Wiederholung des Dialogs](../scripts/dialog11aw.py) kontrollieren die Schüler, ihre vorherigen Testergebnisse, die getrennten Vergleiche und die nächsten 32 Schritte. Ein unveränderter alter Rechner kann durch eine andere Sprachzuordnung andere Antworten liefern. Daher werden zusätzlich die früheren Aufgaben aus PT11AV nachgerechnet.

## Weiterlernen

Der folgende Aufruf wurde für den ersten Schüler auf einer Kopie geprüft. Im neuen Ausgabeordner entsteht das Paar für den Stand nach 16.448 Arbeitsblattblöcken. Die zwölf gespeicherten Antworten bleiben erhalten. Die 64 zusätzlichen Blöcke gehören nicht zur Messung.

```bash
python scripts/worksheet11aw.py "$ROOT" "$CACHE" 0 weiter-16521 \
  --resume "$ROOT/state/16521-dialog.json" --steps 64
```

Für die anderen Schüler Index und Dateinamen gemeinsam anpassen. Für einen späteren Neustart den neuen JSON-Verweis mit dem danebenliegenden NPZ verwenden. Der Modus der freien Fortsetzung ist free. Ein erneuter Hauptlauf ab dem PT11AV-Elternstand mit Zeitvergleich und vertauschten Rückmeldungen kann getrennt erfolgen.

```bash
python scripts/worksheet11aw.py "$ROOT" "$CACHE" 0 neuberechnung-16521 --controls
```

Die [unabhängige Berechnung](https://github.com/Griggelor/VibeWeights/actions/runs/51387217348) stellte zusätzlich die früheren PT11AU-Leser und den PT11AV-Elternstand her. Die Actions-Artefakte dafür laufen aus. Das private Archiv enthält die für die obigen Schritte benötigten Eltern und Eingaben unabhängig von diesen Fristen.

## Technische Entscheidungen

- Die [Blätter](../scripts/paper11aw.py) bestehen aus vier Zeilen mit sechs Ziffern in einem Graustufenfeld von 122 × 166 Pixeln. Die Positionen und Abstände variieren. Die einzelnen Handschriften stammen aus [MNIST](https://www.tensorflow.org/datasets/catalog/mnist) von LeCun, Cortes und Burges. Wie in [PT11AV](COURSE11AV.md) werden verkleinerte Ziffern verwendet. Eingabewerte für Rechnungen liegen zwischen eins und neun. Die vollständige Leseübung umfasst auch die Null.
- Der [Bildeingang](../src/vibeweights/sheet11aw.py) erkennt dunkle Striche in invertierter Darstellung, trennt durch Projektion die Tintenbereiche und zentriert die ausgewählten Stellen nach ihrer Masse. Hervorhebungen, ordinaler Zeilenverweis und Feldnummern haben eine feste Syntax. Die [Zwischenspeicherung](../scripts/leaves11aw.py) enthält auch die Lehrerinformationen. An die Antwortfunktion gehen nur gewonnene Bildausschnitte, Hinweise und die Information, ob die Aufteilung gelang. Die Ziffern der angesprochenen Zeile werden bei jeder Antwort mit dem aktuellen Leser neu erkannt. Die mitgeführten Prüfwerte für Aufgabentyp und wahre Eingabeziffern dienen nur der Auswertung.
- Das [Unterrichtsprogramm](../scripts/worksheet11aw.py) nutzt die Agenda und den Ziffernleser des betreffenden Schülers. Für bisher unbekannte Texte wird alle 32 Beispiele die Übereinstimmung mit vorhandenen Rechenwegen geprüft. Bei ausreichender Übereinstimmung von mindestens 60 % wird die Zuordnung übernommen. Sonst kann der Schüler nach 256 Beispielen eine Funktion aus den 47 Merkmalen von PT11AU anpassen. Eine zweite Gruppe von 64 Beispielen prüft den Kandidaten. Der Merkmalsraum ist unverändert. Mehr Rechner können hinzukommen.
- Bei Nachfragen schätzt der Schüler aus bisherigen Verbesserungen und Verschlechterungen den Wert einer zweiten Handschrift oder eines alternativen Hinweises. Dafür nutzt er sechs Vertrauensbereiche je Eingabeart und einen anfänglichen Schätzwert aus der Unsicherheit. Während des Unterrichts erprobt er weitere Fragen durch einen Zufallsanteil. Bei der Prüfung bleibt die Auswahl fest. Die zweite Handschrift ist eine weitere Darstellung der gewählten Ziffer, der alternative Hinweis eine der bisherigen Beschreibungen desselben Typs. Das erneute Vorlegen einer Ziffer ist damit leichter als die erste Suche im Bild.
- Für den Zusatzversuch erzeugt ein anderer Zufallsstart neue Blätter. Die 60 Formulierungen sind je einem Aufgabentyp fest zugeordnet. Zwölf werden nach geringer Zuordnungssicherheit ausgewählt. Die Wahl der vier Beispielzahlen maximiert die Anzahl verschiedener Resultate der vorhandenen Rechner. Für die Zusatzeinträge werden die vorherigen Rechengewichte nicht verändert.
- Bei allen Rechenprüfungen gilt die Toleranz aus PT11AV. Der absolute Anteil beträgt 0,0001 und der relative Anteil 0,000001. Die veröffentlichten Berichte enthalten Zähler je Formulierung sowie die nötigen Prüfsummen. Das Übertragen der Änderungen auf den geschützten Weltbildkern ist kein Bestandteil dieses Versuchs.

## Getrennte Vorlesungsprobe

Die Arbeitsblattschüler sind ohne die Vorlesungsprobe verwendbar. Für deren Wiederholung gibt es das getrennte Archiv `VibeWeights-PT11AW-Vorlesungsprobe.zip` mit 839.478 Bytes und SHA-256 `7ecd857f54b14d16194abcefc94bc133dae8b690f386d7e60bd8370c11f42910`. Es enthält statistische Bildmerkmale, Worthäufigkeiten, Zeitpunkte und Ergebnisse. Mit denselben Einstellungen wie oben im Projekt ausführen.

```bash
python scripts/point11aw.py "/pfad/zur/entpackten/Vorlesungsprobe"
```

MIT OpenCourseWare, David Jerison, [18.01 Single Variable Calculus, Fall 2006](https://ocw.mit.edu/courses/18-01-single-variable-calculus-fall-2006/resources/lecture-videos/). Bearbeitete Materialien unter [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Die [Aufbereitung](https://github.com/Griggelor/VibeWeights/actions/runs/51385903331) ergab 53.240 Bilder im Sekundentakt. Bei den Vorlesungen 1 und 3 liefen die Downloads in eine Zeitüberschreitung. Die [Quellenliste](evidence/pt11/sheet11aw/pointing.json) enthält für jede verwendete Aufnahme die Kursseite, den Untertitel, den Film und die Prüfsummen.

Die [Auswahl](../scripts/collect11aw.py) erfasst ausgeschriebene Zahlwörter von null bis neun mit mindestens sechs Sekunden Abstand. Aus den je acht Wörtern davor und danach werden Häufigkeiten im Unterrichtswortschatz gebildet. Die neun Videobilder um den Zeitstempel des betreffenden Untertitelabschnitts liefern pro Region Helligkeit, Kontrast und vier zeitlich geordnete Änderungswerte. Die Normalisierung der Bildmerkmale verwendet nur Unterrichtsaufnahmen. Die Zeitkontrolle verschiebt das Bild innerhalb derselben Prüfvorlesung zyklisch um die halbe Anzahl ihrer Ausschnitte. Pro Zufallsstart wurden [drei kleine Modelle](../scripts/point11aw.py) mit je 32 verdeckten Einheiten und acht Durchgängen gerechnet. Die [unabhängige Nachrechnung](https://github.com/Griggelor/VibeWeights/actions/runs/51390448550) reproduzierte die Modellprüfsummen und die Ergebnisse.
