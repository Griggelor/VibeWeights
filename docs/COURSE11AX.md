# PT11AX · Lernstände prüfen und fortsetzen

23. Dezember 2026 · [Ergebnisse](PT11AX_RESULTS.md) · [Daten](evidence/pt11/transfer11ax/) · [Hauptlauf](../scripts/study11ax.py) · [Werkstatt](../scripts/workshop11ax.py) · [Verifikation](../scripts/verify11ax.py)

## Bestand

Das private Archiv `VibeWeights-PT11AX-Lernstand.zip` hat 27.994.399 Bytes. SHA-256 ist `3c7040a7ee058a2a2b75e1a833e6ee13da87ba4a71499f801583f396d773b47c`. Der Programmstand [aaf4290](https://github.com/Griggelor/VibeWeights/commit/aaf42909bb35cda503e624c4abbf9daadbf13230) enthält die zugehörigen Prüfwerte. Die Gewichte und die bearbeiteten Unterrichtsdaten liegen privat. Das Archiv enthält keine Programme.

| Ort im Archiv | Verwendung |
|---|---|
| state | Vier unveränderte PT11AW-Dialogstände |
| ax | Je vier freie und zyklische Hauptläufe, je 16.384 Entscheidungen |
| ax/work | Freie und zyklische Übungen ab dem jeweils **freien** Hauptlauf, je 4.096 weitere Entscheidungen |
| digits.npz | Verkleinerte MNIST-Trainings- und Prüfzeichen |
| features.npz | Getrennte Vorlesungsprüfung mit Zeitpunkten, Bildmerkmalen und Wortzählungen |
| manifest.json | SHA-256 der Daten und Zustandsdateien |

Der Index 0, 1, 2 oder 3 steht für 16521, 16522, 17521 und 17522. Die Hauptläufe enthalten die eigenen Lesernetze, frühere Gewichte, Zuordnungen, Fehlersummen, Ausdrucksbäume, Übungsverlauf, Kontexte, die ersten 36 Nachfragen und Zufallszustände. Beim Neustart wird der Gesprächsgenerator bis zum gespeicherten Stand weitergeschaltet. Die zusätzlichen Werkstattstände enthalten die eigene Agenda, die zugehörigen Gewichte und den Leser. Die weiteren Vergleiche zu Kosten, Sprache und Bild sind getrennte Messungen. Sie ändern die Hauptstände nicht.

## Ausführung

Im vollständigen Projekt mit Bash, x86-64, Python 3.12 und NumPy 2.3.5. Die Ausgabeordner für neue Läufe sollten leer sein. Bereits vorhandene NPZ-Stände werden vor Überschreiben geschützt. Andere numerische Bibliotheken oder Prozessorpfade können die bitgenaue Wiederholung beeinflussen.

```bash
export PYTHONPATH=src:scripts PYTHONUTF8=1
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
ROOT="/pfad/zum/entpackten/Lernordner"
python tests/audit11ax.py
python -m unittest discover -s tests -p 'test_*11ax.py'
python scripts/verify11ax.py "$ROOT"
```

Der erste Test kontrolliert die veröffentlichten Zahlen, Querverweise, Aufteilungen und Vergleichsbudgets. Der letzte Befehl überprüft den privaten Bestand, die Bildprobe, die Prüfwerte der acht Hauptstände und für alle 16 Zustände die nächsten 32 Entscheidungen. Alle diese Prüfungen sind erfolgreich gelaufen. Auch die beiden folgenden Fortsetzungen wurden an einer frisch entpackten Kopie für den ersten Schüler ausgeführt. Die Testfortsetzungen wurden nicht in die Resultate eingerechnet.

```bash
python scripts/study11ax.py "$ROOT" 0 weiter free \
  --resume "$ROOT/ax/16521-free-16384.json" --steps 64
python scripts/workshop11ax.py "$ROOT" "$ROOT/ax" weiter \
  --index 0 --mode free --resume "$ROOT/ax/work/16521-free-work-4096.json" --steps 64
```

Die erste Fortsetzung führt zu 16.448 Entscheidungen in der Hauptphase. Die zweite beginnt in der offenen Werkstatt und führt dort zu 4.160 Entscheidungen. Das sind zwei getrennte Wege ab demselben freien Hauptlauf. Beim Weiterlernen mit dem vollen persönlichen Vorrat ist die Werkstatt der jüngste Stand. Neue Einträge in `Workshop.known` werden vor der folgenden Wahl registriert. Die Werkstatt kann Ziffern anhand eigener bekannter Rechenwege üben. Die Suche nach neuen Rechenwegen und wechselnde Kontexte gehören zum Hauptlauf.

## Wiederholung der Messungen

```bash
mkdir -p neu
for i in 0 1 2 3
do
  python scripts/study11ax.py "$ROOT" "$i" neu free
  python scripts/study11ax.py "$ROOT" "$i" neu cycle
  python scripts/compare11ax.py "$ROOT" neu "$i"
done
python scripts/sheets11ax.py "$ROOT" neu neu
python scripts/value11ax.py "$ROOT" neu neu
python scripts/review11ax.py "$ROOT" neu neu
python scripts/workshop11ax.py "$ROOT" neu neu/work
mkdir -p neu/movie
cp "$ROOT/features.npz" neu/movie/
python scripts/board11ax.py neu/movie
```

Die neu erzeugten JSON-Dateien können mit den [veröffentlichten Daten](evidence/pt11/transfer11ax/) verglichen werden. Die Laufzeit `seconds` variiert. Der Standardaufruf von `compare11ax.py` prüft gegen die dortigen Kontraste und erwartet die jeweiligen Prüfsummen. Mit `--record` liest er die Metadaten der neuen Läufe und schreibt die Kontraste in deren Ordner. Der [unabhängige GitHub-Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/51394920248) rekonstruierte die erste freie Linie aus dem Vorgänger und stimmte bis auf die Laufzeit vollständig überein. Dieser CI-Lauf verwendet zeitlich befristete Eingabeartefakte. Das private Archiv erlaubt die lokale Wiederholung auch danach. [962 PT11-Tests und Abrechnung](https://github.com/Griggelor/VibeWeights/actions/runs/51396541150) wurden mit dem vollständigen Projekt ausgeführt.

Nur die Rückprüfung auf den früheren PT11AW-Aufgaben braucht das [vollständige PT11AW-Archiv](COURSE11AW.md) samt regenerierbarem Blattcache. Sie ändert keinen der aktuellen Schüler.

```bash
AW="/pfad/zum/entpackten/PT11AW-Archiv"
python scripts/leaves11aw.py "$AW" neuer-cache
python scripts/retention11ax.py "$AW" neuer-cache "$ROOT/ax" neu
```

## Leseschlüssel der Messdaten

- `*-free-16384.json` und `*-cycle-16384.json` enthalten unter `visits` die Besuche, unter `hits` Treffer und Plätze vor Korrektur. `trace` enthält alle 1.024 Schritte Zeitpunkt, Zahl der Hinweise, neue Ausdrücke und Gesprächszähler. `asks` enthält Fälle, angenommene richtige Antworten, Fragen, Enthaltungen, richtige erzwungene Antworten und richtige erzwungene Antworten ohne Rückfrage. `pretest` erscheint nur beim freien Lauf. Wertepaare der Sprachprüfung stehen für A und B, die der neuen Regeln für bisherige Merkmale und neue Ausdrücke.
- `contrast*.json` führt pro Kontextvariante Fälle, Treffer, Fragen, Enthaltungen und richtige erzwungene Antworten. `raw` verwendet alle Wege, `pooled` die auf dem Übungsbereich zusammengefassten. `first`, `switch`, `settled` bilden eine Aufteilung. `return` und `later` sind überlappende Teilmengen. Die Sprachschlüssel geben Bestand, Mitwirkung der zwölf Dialogantworten und Zusammenfassung äquivalenter Rechner an.
- `value.json` enthält pro Variante und Linie Fälle, Treffer, Fragen, richtige Erstvermutungen und durch Fragen verdorbene richtige Erstvermutungen. `review.json` enthält die selbst gewählten Nenner mit 0 für unveränderte Gewichte, Validierungszahlen ohne und mit Dialogantworten sowie Fehlerpositionen ab 0 in A gefolgt von B.
- `pages.json` enthält Gesamtwerte und Aufteilungen nach Stellenzahl, Verweisart und Aufgabentyp. `clean` setzt richtige Zahlen voraus, `vision` die richtige Regel, `oracle` beides. `joint` ist die vollständige Lösung. `retention.json` vergleicht den alten Stand, den neuen Ziffernleser und zusätzlich den erweiterten Hinweisspeicher.
- In `work/` umfasst `effort` Übungen, fehlerbedingte Korrekturen, abgerufene Ziffern und wiederholte Ziffern. `added` führt Aufgaben, gelöste Aufgaben und bei bekannten Zahlen gelöste Aufgaben zu den neu konstruierten Regeln.
- `board.json` enthält je Verfahren richtig negative, falsch positive, falsch negative und richtig positive Fälle sowie den Mittelwert der klassenspezifischen Trefferquoten. `items` benennt Prüfvorlesung, Sekunde, Sichtung und Vorhersagen in der Reihenfolge von `order`.

## Material und Grenzen

Die vier Linien teilen sich die Aufteilung der 6.561 positiven einstelligen Vierertupel in 5.025 Übungs- und 1.536 Prüfwerte. Übereinstimmung wird mit absoluter Toleranz 0,0001 und relativer Toleranz 0,000001 beurteilt. Die Ausdrücke verwenden Addition, Subtraktion, Multiplikation, Minimum, Maximum, Betrag und die Wurzel nach Begrenzung auf nichtnegative Eingaben. Die Suche verwendet standardmäßig drei Ebenen und behält pro Ebene bis zu 128 Kandidaten. Dabei kann sie durch Auswahl, Rundung oder frühe Gleichheit verschiedene Lösungen verwerfen. Im Hauptversuch gelangen weitere Formelversuche nur über die vier von uns definierten Zusatzlektionen.

Handschrift aus [MNIST](https://www.tensorflow.org/datasets/catalog/mnist), Yann LeCun, Corinna Cortes und Christopher J. C. Burges, von 28 auf 14 Pixel je Seite verkleinert. Die Unterrichts- und Prüfzeichen bleiben getrennt.

Die [ursprünglichen Quellen und Filmprüfsummen](evidence/pt11/sheet11aw/pointing.json) stammen aus [MIT OpenCourseWare, David Jerison, 18.01 Single Variable Calculus, Fall 2006](https://ocw.mit.edu/courses/18-01-single-variable-calculus-fall-2006/resources/lecture-videos/). Bearbeitete MIT-Materialien unter [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Der [Abruf](https://github.com/Griggelor/VibeWeights/actions/runs/51392983846) entnahm je 16 Einzelbilder aus den Vorlesungen 2, 4, 5, 7, 11, 12, 16, 20, 21 und 22. Ausgangspunkt war jeweils ein hinweisendes Wort mit mindestens 55 Sekunden Abstand zu anderen Stellen. Das Bild liegt eine Sekunde später. Das Textfenster umfasst bis zu 33 Wörter. Der Wortschatz wird ausschließlich auf Übungsvorlesungen ermittelt. Die Bildmerkmale messen Helligkeit, lokale Änderungen und längere Linien. Die linearen Modelle werden nach Klassen gewichtet. Die zeitliche Verschiebung erfolgt um eine halbe Stichprobe innerhalb derselben Vorlesung. Das Archiv enthält statistische Merkmale, keine Filme oder fortlaufenden Untertitel.

Für eine neue Extraktion siehe [Workflow](../.github/workflows/pt11ax-media.yml) und [Bildauswertung](../scripts/board11ax.py) mit `--extract`. Die Auswertung weist veränderte oder anders angeordnete Bilder anhand der Prüfsumme zurück. Neue Stichproben brauchen eine eigene Sichtung.
