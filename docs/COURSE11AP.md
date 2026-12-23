# PT11AP · Wie sich die Lernverläufe fortsetzen und prüfen lassen

23. Dezember 2026 · [Vorhaben](PT11AP_PLAN.md) · [Festlegung nach Beobachtung](PT11AP_CONFIRM.md) · [Ergebnisse](PT11AP_RESULTS.md) · [Daten](evidence/pt11/exploration11ap/)

## Was derselbe Schüler hier bedeutet

Der [Versuchsleiter](../scripts/discover11ap.py) rekonstruiert jeden freien PT11AO-Schüler anhand seiner Startzahl und der unveränderten Daten. Alle früheren Entscheidungen, der Fingerabdruck des neuronalen Netzes einschließlich Optimierer sowie des zugehörigen Zustands mit Methode und Belegverweisen müssen mit dem Archiv übereinstimmen. Für die neuen Eingaben bleiben die Wege des früheren Netzes lesbar und eingefroren. Die alte Unterrichtsstrategie ist erhalten. Sie steuert die neue Auswahl nicht. Ein eigener Mechanismus für Fragen zu Messreihen beginnt ohne Erfahrung. Ein anderer Teilversuch vergleicht dieselben Fragen mit den früheren Grundgewichten und mit Zufallsgewichten.

Ein persönlicher Stand umfasst zusätzlich die privaten Spezialisten, ihre Auswahlstatistik, die bisher beobachteten Mittelwerte, Vorführungen ohne Antwort und die vollständige Folge von Entscheidungen mit Herkunft. Der Index der Aufnahme lässt sich aus dem Zeitpunkt und der archivierten Reihenfolge des Materials wiederherstellen. Ein Fingerabdruck ist kein Ersatz für die Ausgangsdaten. Die Eingabearchive sind zum Wiederaufbau nötig.

## Was beobachtbar war

[Aufbereitung](../scripts/episodes11ap.py) aus den UCI Daily and Sports Activities. Wir verwenden die Tätigkeiten 2, 4, 6, 10, 15 und 17. Diese gehören zu keiner der beiden Aufgaben von PT11AO. Ein älterer Versuch PT11AM verwendete einen Teil der Rumpfaufnahmen von Personen 1 bis 6. Die Ausgangslinien für diesen Versuch werden aus PT11AO wiederhergestellt. Personen 7 und 8 sind aus anderen Aufgaben bekannt. Ihre Aufnahmen dieser sechs Tätigkeiten bleiben bis zur Bestätigung gesperrt.

Je Ereignis zwei aufeinanderfolgende Fenster mit je 125 Messungen pro Achse. Fünf Ansichten mit jeweils drei Beschleunigungs- und drei Drehachsen. Die beiden Fenster eines Paars werden gemeinsam behandelt und nie aufgeteilt. Die Erkundung umfasst 720 Paare von Personen 1–4 in sechs fortlaufenden Abschnitten. Innerhalb eines Abschnitts werden die Paare gemischt. Keine durchgehende Geschichte über mehrere Paare. 144 weitere Paare von 5 und 6 liefern die Kalibrierung, 360 von 7 und 8 die Prüfung. Keine Tätigkeits- oder Personenkennungen gehen an den Schüler.

Jede Ansicht wird wie in PT11AM über Zeit-, Streuungs- und Frequenzmerkmale in 512 Werte übersetzt. Für Arm und Bein verwenden wir die entsprechenden bisherigen Wege mit je 32 aktiven Einheiten, für den Rumpf den Armweg. Die zu schätzende Beobachtung wird mit derselben festen Zufallsprojektion und tanh für alle Linien in 32 Koordinaten übersetzt. Damit bleibt die Zielgröße beim Tausch der Eingangsgewichte konstant. Wir messen den quadratischen Fehler über diese 32 Koordinaten. Das ist keine direkte Rekonstruktion der physikalischen Bewegung.

## Was der Schüler entscheiden kann

Der [Auswahlmechanismus](../src/vibeweights/explore11ap.py) erzeugt zu Beginn und dann mit Wahrscheinlichkeit 0,028 pro Gelegenheit einen Vorschlag. Er kombiniert eine nicht leere Teilmenge der fünf aktuellen Ansichten mit einer Zielansicht aus dem aktuellen oder nächsten Fenster. Das aktuelle Ziel darf nie in der Eingabe stehen. Der Zufall erzeugt die Kombinationen. Welche verfolgt werden, hängt von den bisherigen Erfahrungen und neuen Zufallsziehungen ab. Die Auswahl erfolgt vor der aktuellen Eingabe. Weder Sprachfragen noch eigene langfristige Zwecke werden hier gelernt.

Jede Gelegenheit kann verfallen. Bei einer Abfrage gibt der Schüler zuerst eine Vorhersage ab und erhält dann genau einen Zielvektor und eine Aktualisierung. Bei einer Vorführung sagt er ohne Antwort und ohne Lernschritt voraus. Eine Vorführung ist erst nach einer Abfrage derselben Frage möglich. Die Vorhersagen werden vorab durch Fingerabdrücke festgelegt. Eine getrennte Wiedergabe rekonstruiert die Vorführungen nach Abschluss des Kurses.

Der geschätzte Nutzen ist ein gleitender Mittelwert des Vorteils gegenüber dem bisherigen eigenen Antwortmittel. Beim ersten Mal ist es der Nullvektor. Die Differenz der quadrierten Fehler wird durch 0,05 plus den Fehler des Vergleichswerts geteilt und mit tanh begrenzt. Der Schätzer erhält 11 % des neuen Werts. Eine zweite Schätzung der Abweichung vom bisherigen Wert erhält 15 %. Die Wahl zwischen Abfrage, Vorführung und Auslassen enthält unterschiedliche Zufallsterme. Vorführungen haben einen festen Abschlag von 0,12. Seltene Fragen können früh schlecht abschneiden und dadurch wenig weitere Übung bekommen. Das angebotene Verfahren prägt die beobachteten Präferenzen.

Ein [Spezialist](../src/vibeweights/experts11ap.py) entsteht mit der ersten beantworteten Frage je Kombination. 64 verdeckte tanh-Einheiten, 32 Ausgänge, je ein begrenzter Gradientenabstieg pro Antwort. Die Zahl der Spezialisten wird durch die verfügbaren Kombinationen und Erfahrungen begrenzt. Die übrigen Spezialisten ändern sich bei einer Aktualisierung nicht. Kein Zusammenlegen oder Löschen. Die neue Fähigkeit wird über den privaten Regressor abgefragt. Die Textschnittstelle bleibt getrennt.

## Trennung der Einflüsse

- [Bestätigung](../scripts/confirm11ap.py) nach Abschluss der freien Auswahl. Die mit den meisten Vorführungen gewählte Frage bleibt dieselbe für alle Vergleiche der jeweiligen Linie. Der feste zyklische Vergleich verteilt genau dieselben Abfragezeitpunkte auf die gefundenen Fragen in alphabetischer Reihenfolge. Dabei sind die Zahl der abgefragten Eingangsansichten und der Rechenaufwand nicht notwendig identisch. Für die falsch gepaarten Antworten wird die Zielfolge je Frage zyklisch um einen Schritt verschoben. Bei nur einem Beispiel bleibt sie zwangsläufig gleich.
- Die Antwortgeschwindigkeit lässt sich über ein Zehntel der normalen Lernrate der Ausgabeschicht oder eine eingefrorene Ausgabeschicht verändern. Eine weitere Kopie lernt Abweichungen vom aktualisierten Antwortmittel. Getrennt davon stehen die reine Zentrierung bereits fertiger Vorhersagen und die Anpassung eines nicht negativen Skalierungsfaktors um das eigene Antwortmittel auf den Entwicklungsfällen.
- Bei den vier Kopien nach der Hälfte werden Fachgewichte und Wahlstatistiken unabhängig beibehalten oder neu begonnen. Der alte PT11AO-Schüler, die bisherigen Antworten als Gedächtnis, Mittelwerte und die angebotenen Fragen bleiben in allen Kopien erhalten. Die nachfolgenden Abfragen können sich unterscheiden. Über alle Fragen zählt zunächst jede im realen Verlauf beobachtete Kombination gleich viel, dann jeder Schüler gleich viel. Das bevorzugt je nach Bewertung Breite oder Spezialisierung.
- [Zusatzdiagnose](../scripts/isolate11ap.py) nach Kenntnis der Bestätigung. Bei identischen späteren Abfragen die vorherigen Fachgewichte behalten oder zurücksetzen. Außerdem denselben linearen Leser mit quadratischer Regularisierung 0,01 auf allen jeweils erworbenen Beispielen fitten. Jede Eingabe wird zuvor zentriert und durch die Wurzel der Breite geteilt. Für die zufälligen Expertenmerkmale werden exakt die ursprünglichen Parameter desselben Spezialisten vor seiner ersten Aktualisierung verwendet. Der neue Leser selbst lernt. Diese Ergebnisse zählen nicht als unabhängige Bestätigung.
- [Wahlkontrolle](../scripts/choice11ap.py) rekonstruiert allein aus früheren Fehlerwerten die Entscheidungen. Eine zweite Auswahl verwendet dieselben Vorschläge und Zufallsquellen ohne Verwertung der bisherigen Erträge. Ihre Fragen entsprechen einer hypothetischen Wahl. Sie trainiert kein weiteres Netz.

## Schutz und Wiederaufnahme

Die sechs Abschnittsanfänge werden seriell gespeichert und wieder eingelesen. Die gesamte Folge und der Endzustand müssen beim ununterbrochenen und unterbrochenen Lauf übereinstimmen. Der erste abgefragte Fall wird auf einer separaten Linie entzogen. Auch wenn man die entzogene Eingabe und Antwort durch ungültige Zahlen ersetzt, muss der vollständige Neuaufbau identisch bleiben. Eine sofortige Entfernung aus bereits gelernten Gewichten ist damit nicht nachgewiesen. Die alten Textantworten, seltenen und abhängigen Fälle, Herkunft und Kern werden separat mit den früheren Nachweisen verglichen.

Die [Wiederaufnahme](../scripts/resume11ap.py) erzeugt auf Wunsch einen einzelnen komprimierten lokalen Stand für einen der Abschnitte 0 bis 6. Er enthält das unveränderte Ausgangsnetz und den persönlichen Zustand. Bei der Bestätigung wird der Endstand jeder der vier Linien exportiert, wiederhergestellt und erneut gegen die Fingerabdrücke geprüft. Für eine lokale Kopie müssen die fünf unveränderten Quelldateien wie im Erkundungsablauf im Arbeitsverzeichnis liegen. Der Export überschreibt keine vorhandene Datei.

```bash
export PYTHONPATH=src:scripts OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
python scripts/resume11ap.py 16521 6 pupil16521.json.gz
```

## Nachrechnung

Die Arbeitsabläufe legen Versionen und Bezugsorte fest. [Erkundung](../.github/workflows/pt11ap-discovery.yml), [Bestätigung](../.github/workflows/pt11ap-confirm.yml) und [Zusatzkontrolle](../.github/workflows/pt11ap-isolate.yml) verwenden je vier Aufträge. Pro Auftrag ein vollständiges Textprotokoll mit Endung `.txt` unter `logs/` ablegen. Ein frisches Zielverzeichnis verwenden. Das Archiv enthält die Einzelergebnisse und die neu berechenbare Zusammenfassung.

```bash
for stage in discovery confirm isolate; do
  python scripts/collect11ap.py logs replay "$stage" || exit 1
done
for f in replay/*.json; do
  cmp "$f" "docs/evidence/pt11/exploration11ap/${f##*/}" || exit 1
done
python -m unittest discover -s tests -p 'test_*11ap.py'
python tests/audit11ap.py
```

Die [Nachrechnung](../tests/audit11ap.py) prüft Entscheidungen, Kriterien und Mittelwerte unabhängig von der Trainingsschleife. Mit `--write` wird die Zusammenfassung im Evidenzordner neu erzeugt. Die [vollständige PT11-Prüfung](../.github/workflows/pt11ap-check.yml) enthält auch die früheren Tests.
