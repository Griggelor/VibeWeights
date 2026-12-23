# PT11AQ · Aufbau, Kontrollen und Wiederaufnahme

23. Dezember 2026 · [Vorhaben](PT11AQ_PLAN.md) · [Ergebnisse](PT11AQ_RESULTS.md) · [Entscheidung zu Dory](DORY2_ASSESSMENT.md)

## Geschützte Ausgangslinien

Die [Wiederherstellung](../scripts/continue11aq.py) reproduziert den freien PT11AO-Verlauf und alle sechs Abschnitte des jeweiligen PT11AP-Schülers. Sie prüft die archivierten Fingerabdrücke, lädt den komprimierten persönlichen Stand wieder und kontrolliert den Vorgänger. Die Frage mit den meisten früheren Vorführungen wird wie in PT11AP gewählt. Bei Gleichstand entscheiden Abfragen und dann alphabetische Reihenfolge. Die 75 ursprünglichen Spezialisten bleiben auf ihrem alten Stand verfügbar. Neue Ausgänge werden auf Kopien untersucht.

Der [Sensorlauf](../scripts/course11aq.py) vergleicht jeden alten Spezialisten vor und nach der Untersuchung auf allen 720 alten Ereignispaaren. Als selten markieren wir für diesen Bericht Kombinationen mit höchstens fünf Antworten. Das ist eine Zählkonvention, keine Lernregel. Die vier alten Textprüfungen umfassen zusammen 34.816 Vergleiche. Kern, Herkunft sowie seltene und abhängige Textwege werden erneut geprüft. Bei Entzug des ersten gezogenen neuen Trainingsfalls wird der gesamte gemischte Trainingsablauf ohne ihn neu berechnet. Ändert man die gesperrten Werte in ungültige Zahlen, muss der Neuaufbau unverändert bleiben. Das prüft den Neuaufbau dieses Pfads. Es gibt keine unmittelbare Entfernung einzelner Fakten aus einem bereits trainierten Netz.

## Zwei unterschiedliche Vorhersagen

**Sensoren.** Der UCI-Bestand wird nach dem bisherigen Fingerabdruck geprüft. Von den sechs Tätigkeiten 7, 8, 11, 13, 14 und 16 verwenden wir die bisher ungenutzten Fenster 33 bis 60 paarweise. Frühere PT11AO-Aufgaben mit diesen Tätigkeiten endeten spätestens bei Fenster 32. Die Personen 1–4 liefern 336 Paarungen für das Training, 5 und 6 liefern 168 zur Entwicklung. Personen 7 und 8 liefern 168 Paarungen derselben Tätigkeiten sowie 28 der neuen Tätigkeit 18. Die Originaleingänge, der 32-dimensionale Zielraum und die Zuordnung zu den alten Wegen sind wie in PT11AP. Zwei Schüler sagen Bewegungen des linken Arms voraus, die anderen zwei schließen vom Rumpf auf das jeweilige Bein. Nur beim Arm ist eine Fortschreibung der Zielansicht zulässig. Keine Tätigkeits- oder Personenkennung geht in das Netz ein.

**Video.** Die [Aufbereitung](../scripts/film11aq.py) dekodiert die verifizierten EPFL-IXMAS-Filme. Wir nehmen vier Darsteller für das Training, einen für die Entwicklung und zwei für die Prüfung. Alle Kameraansichten eines Ereignisses gehören zum selben Personenbestand. Die Kamera mit der höchsten Kennung erscheint nur in der Prüfung. Die Quelle und einzelne Personen sind aus früheren Forschungsrunden bekannt. Mit diesen Modellzuständen wird eine neue Aufgabe geübt.

Die 16 sichtbaren Bilder liefern acht Helligkeits- und acht Bewegungsraster von jeweils 4 mal 8 Zellen. Die nächsten fünf Bilder liefern das Ziel, die mittlere absolute Helligkeitsänderung je Zelle. Jedes Bild gehört innerhalb einer Ansicht höchstens einem Ausschnitt an. 512 nur anhand der Trainingspräfixe standardisierte Werte sowie die 32 Aktivierungen des früheren Bildwegs gehen gemeinsam in einen neuen privaten Spezialisten ein. Fehler werden auf mit acht multiplizierten Bewegungswerten gemessen. Der Vergleich schreibt die Bewegung der letzten fünf sichtbaren Bilder fort. So untersuchen wir die Vorhersage räumlicher Bewegungsstärke in einem echten Film. Verständnis der Handlung, Absichten, Objektidentität und freie Wahl der Kamera bleiben offen. Wegen der unterschiedlichen Definitionen sind die absoluten Fehler der beiden Medien nicht vergleichbar.

**Wechsel und Übertragung.** Bei verfügbarer Fortschreibung dient das obere Viertel der Abweichungen zwischen Ziel und Fortschreibung im Training als Grenze für starke Änderungen. Diese Gruppierung erfolgt allein bei der Auswertung. Die Zugehörigkeit zu einer seltenen oder neuen Situation wird dem Modell vor der Entscheidung nicht mitgeteilt. Die vier Ausgangszustände teilen ihre Daten und liefern keine vier unabhängigen Personengruppen.

## Rekurrente Überarbeitung

Die [neuronale Erweiterung](../src/vibeweights/depth11aq.py) übernimmt Eingangs- und Ausgangsgewichte des jeweiligen Sensorspezialisten einschließlich der Verschiebungen. Bei Video beginnt sie mit einer neuen privaten Initialisierung. Jede Tiefe verwendet dieselben 64 inneren Einheiten und denselben Ausgang. Pro Schritt werden der bisherige Zustand, der ursprüngliche Eingangszustand, ein konstanter Wert, der Anteil der erledigten Schritte und das Budget in der Form k/(4+k) zusammengeführt. Der Block berechnet einen Korrekturvorschlag und eine kanalspezifische Schrittweite zwischen null und eins.

Der neue Zustand verschiebt sich um den gewählten Anteil in Richtung des ursprünglichen Zustands plus Korrektur. Die Korrekturmatrix startet mit Nullen. Die ursprüngliche Ausgabe bleibt anfangs für jede Tiefe identisch. Bei den vier Sensorkopien wird dies vor dem ersten Update für 1, 2, 4 und 8 Durchläufe geprüft. Rückwärts werden sämtliche Wege in die wiederverwendeten Matrizen einschließlich Rückkopplung, Eingang und Tor aufsummiert. Ein Test vergleicht die analytischen Gradienten mit numerischen Differenzen.

**Wachphase.** 320 deterministisch gezogene Minibatches mit bis zu 32 Fällen. Adam mit Schrittweite 0,002. Die Tiefe wechselt zwischen 1, 2, 3 und 4. Bei mehr als einem Schritt kommen 20 % des Gradienten aus einem zusätzlichen Durchlauf mit Budget eins. Ein Vergleich verwendet ein festes Tor von 0,5. Ein anderer trainiert nur einen Schritt bei gleicher Zahl der Updates. Ein dritter trainiert nur einen Schritt über 1.040 Updates. Damit stimmen die Besuche des wiederholten Blocks überein, denn die gemischte Variante verwendet 800 reguläre und 240 zusätzliche Besuche. Anzahl der gelesenen Stichproben, Aufwand für Eingänge, Optimierer und tatsächliche Laufzeit unterscheiden sich. Acht Durchläufe werden nur zur Diagnose verwendet. Andere positive Budgetwerte sind technisch möglich.

**Stoppentscheidung.** Der [Regler](../src/vibeweights/agency11aq.py) lernt auf Entwicklungsdaten rückwärts vom Ende eines Viererschritts. Er schätzt aus den bisherigen Ausgaben den erwarteten Nutzen des Weiterrechnens einschließlich der späteren Stoppentscheidungen. Die Rechenkosten eines weiteren Schritts werden auf 1 % des schnellen Entwicklungsfehlers gesetzt. Das Modell sieht zur Laufzeit nur bisherige Ausgaben und ihre Veränderung. Gestoppte Zeilen verlassen die Berechnung. Ein zweiter Lauf mit gespeicherten Zuständen prüft die identischen Entscheidungen. Bei einem Budget von vier kann der erste Zwischenstand vom Ergebnis eines ausdrücklich auf eins gesetzten Budgets abweichen.

Der Zufallsvergleich ist der genaue Erwartungswert einer eingabeunabhängigen Verteilung derselben Häufigkeiten auf die Fälle. Für die feste Vergleichstiefe zählt der kleinste Entwicklungsfehler einschließlich Kosten bei ausdrücklich angefordertem Budget. Die Prüfung umfasst beide Vergleiche. Die Zahl der Schleifen ersetzt keine Zeitmessung auf Strix Halo.

**Traumphase.** Drei unabhängige Kopien aus demselben Wachzustand starten ohne alte Adam-Momente. 120 weitere Updates mit Schrittweite 0,00045. Die kürzeren Durchläufe mit Budget eins, zwei und drei lernen die Vorhersage mit jeweils einem Durchlauf mehr. Die beiden mittleren Lehrer folgen dem aktuellen Schüler, der tiefste stammt aus einer unveränderten Kopie. Kein Gradient fließt durch die Lehrerausgabe. Während des Traums werden nur die bisherigen Eingaben verwendet. Einmal werden die Lehrerausgaben innerhalb der Minibatches zyklisch verschoben. Eine weitere Kopie bekommt bei denselben Aktualisierungen die echten Trainingsziele. Das ist eine Kontrolle der Übungszahl. Die Lehrerberechnung selbst kostet zusätzlich. Ein gleich schnelles Ausführen nach einem Neustart kann über die gespeicherten Zustände geprüft werden. Dauerhaftigkeit über viele weitere Lektionen ist damit noch nicht gezeigt.

## Späterer Wert einer Übung

Das [getrennte Experiment](../scripts/rewards11aq.py) startet erneut beim jeweiligen PT11AP-Spezialisten. Es nutzt ausschließlich Sensorfälle und ist unabhängig vom vorherigen Training des tiefen Netzes. 192 Trainingsfälle bilden acht Gruppen. Pro Gruppe gibt es zwölf mögliche Übungen, vier gemeinsame Folgeschritte und acht unabhängige Rückmeldefälle. Bei jeder Übung vergleicht eine Kopie das Auslassen mit der Aktualisierung. Die Differenz der späteren Fehler wird unmittelbar und nach den vier Folgeübungen ermittelt. Beide Kopien werden verworfen. Nur die gemeinsamen Folgeschritte gehen in den weiterlaufenden Vergleichszustand ein.

Ein lineares Modell sagt vor der Messung aus den beobachtbaren Ausgaben und Eingängen den sofortigen und späteren Nutzen voraus. Ein eigener Mischwert ändert sich nach der Vorhersagegüte beider Schätzungen für die spätere Wirkung. Diese begrenzte Eigenwahl beginnt bei gleichen Anteilen. Als zusätzliche Variante lernt dieselbe Art von Modell den früheren PT11AP-Vorteil gegenüber dem laufenden Antwortmittel vorherzusagen. Es handelt sich um eine Anpassung des alten Ertragssignals an das neue Auswahlverfahren. Der vollständige frühere Regler wird nicht wiederholt.

Für weitere 144 Trainingsfälle wird die Bewertung vor dem Zugriff auf ihre Zielwerte festgehalten. Jeder Vergleich darf bei gleicher Ausgangslage genau 72 Antworten verwenden. Eine eingabeunabhängige Kontrolle nimmt die ersten 72 nach der gemeinsamen Zufallsanordnung. Alle Varianten behalten die Reihenfolge der ausgewählten Beispiele bei. Der vorher festgelegte Anteil dient der Kostenkontrolle. Diese Teilprüfung misst keine freie Entscheidung über die Gesamtzahl der Fragen. Nach der Festlegung werden die ausgelassenen Gelegenheiten auf separaten Kopien mit vier Folgebeispielen und acht Rückmeldefällen aus demselben Material untersucht. Diese Diagnose wird nicht zurückgespielt und zählt nicht als unabhängige Bestätigung.

## Wiederholung und Export

Die beiden Abläufe [Sensoren](../.github/workflows/pt11aq-course.yml) und [Video](../.github/workflows/pt11aq-movie.yml) legen Laufzeit, Versionen und Bezugsorte fest. Alle fünf Ursprungsarchive aus PT11AP sowie für Video das zusätzliche EPFL-Archiv müssen den früheren Fingerabdrücken entsprechen. Die Rohaufnahmen bleiben außerhalb des Repositorys. Für den nachträglichen Vergleich nur die fünf vollständigen, erfolgreichen Auftragsprotokolle mit Endung `.txt` unter `logs/` ablegen. Das Zielverzeichnis `replay` muss neu sein.

```bash
export PYTHONPATH=src:scripts OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
python scripts/collect11aq.py logs replay
for f in replay/*.json; do
  cmp "$f" "docs/evidence/pt11/depth11aq/${f##*/}" || exit 1
done
python -m unittest discover -s tests -p 'test_*11aq.py'
python tests/audit11aq.py
```

Die [Nachrechnung](../tests/audit11aq.py) prüft unter anderem die Erhaltung alter Wege, Fallzahlen, Zerlegung der Fehler nach Personen und Übertragung, die Kosten der Tiefe und alle vorab festgelegten Leistungskriterien. Mit `--write` wird die Zusammenfassung im Evidenzverzeichnis neu geschrieben. Die [vollständige Prüfung](../.github/workflows/pt11aq-check.yml) bezieht die früheren PT11-Tests ein.

Der [Export](../scripts/resume11aq.py) baut einen privaten Zustand aus den Eingabearchiven wieder auf. Er prüft die Fingerabdrücke für Wachzustand, Traumkopie und Stoppmodell, bevor eine neue Datei geschrieben wird. Die Datei enthält diese drei Zustände einschließlich der Momente für weitere Updates. Für die Aufbereitung der Eingaben sind weiterhin der richtige PT11AP-Vorgänger und bei Video die aus den Trainingspräfixen gewonnenen Normalisierungswerte nötig. Das Stoppmodell wurde am Wachzustand gelernt, nicht an der Traumkopie. Der Export schaltet keine Kopie produktiv.

```bash
python scripts/resume11aq.py 16521 sensor sensor16521.json.gz
python scripts/resume11aq.py 16521 video video16521.json.gz
```
