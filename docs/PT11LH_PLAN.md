# PT11LH · Verlustfreie Speicherung belegter Merkmale

[LE](PT11LE_PLAN.md) erhält die vollständige JO-Neuregression. Schon eine einzelne harte Spur belegt nach 208 Beispielen 3.539.712 Byte. Die Vermutung ist, dass das Auslassen nie belegter Merkmale auch gegenüber der normalen verlustfreien NPZ-Kompression spart. Die Gegenhypothese ist, dass diese Kompression die Nullen bereits ausreichend günstig behandelt.

1. Dieselben 16 Empfänger je Entwicklungskohorte KK und KS mit identischen Lehrern, acht Spuren und unveränderter lokaler Lehre wie LE. Kein anderes Material. Geprüft wird die Speicherung. Es gibt keine zusätzlichen unabhängigen Wirksamkeitsfragen.
2. Feste Merkmalsnummern beibehalten. Eine gepackte Bitmaske mit ursprünglicher Breite markiert exakte Nichtnullspalten des LE-Faktors. Jede Zielspur muss dieselben Merkmale belegen. Da die JO-Eingaben und die Ziele nichtnegativ sind und die Ziele je Beispiel zu eins summieren, ist eine abweichende Belegung ein Fehler. Keine Schranke für kleine Beträge. Bei negativen Nullbits in zu löschenden Spalten abbrechen, damit die Rückgabe bitgenau bleibt.
3. Pro aktivem Merkmal nur die zugehörige Spalte des Faktors und die Zeile sämtlicher Zielmomente speichern. Beim Rechnen vorübergehend die vollständige Breite und Reihenfolge wiederherstellen. Neu auftretende Merkmale an ihrem ursprünglichen Platz hinzufügen. Nach jeder Lektion prüfen, dass kein aktives Merkmal verschwindet. Die Zahl der Faktorzeilen hängt weiterhin von Beispielzahl und ursprünglicher Breite ab. Die Reduktion betrifft den gespeicherten Stand. Weder ein geringerer Spitzenverbrauch noch eine schnellere Regression wird behauptet.
4. Ein isolierter Prozess startet aus dem komprimierten kompakten Paket nach 48 Beispielen und erhält nur die zehn weiteren Lektionen. Sofort zusätzlich eine unabhängige Kopie ausschließlich mit der harten Zielspur bilden und in beiden Ständen weiterlernen. Nach 128 Beispielen beide erneut serialisieren und laden. Alle elf Stände einschließlich des letzten prüfen. Die auf volle Breite gebrachte Datei muss bytegleich mit der normalen LE-Fortsetzung sein. Alle acht Gewichtsblöcke müssen bytegleich sein. Die harte Spur allein muss dieselben Statistiken wie das Entfernen der sieben weichen Spuren zum jeweiligen Zeitpunkt liefern und ihrem Gewicht nach mit der vollständigen JO-Neulehre übereinstimmen. Der Auswerter vergleicht die Belegung zusätzlich mit den beobachteten Originalmerkmalen.
5. Die vier Dateigrößen für dieselben Stände bei 48, 128 und 208 Beispielen, jeweils für alle acht Spuren gemeinsam und die harte Spur allein messen. Die Kontrollen sind gewöhnliches LE-NPZ und komprimiertes LE-NPZ. Hinzu kommen die unkomprimierte und die komprimierte Variante mit Maske. Jeweils dieselbe NumPy-Version und die Standardeinstellungen für Speicherung bzw. DEFLATE. Alle drei Varianten wieder laden und mit der LE-Datei vergleichen. Eine weitere Umsortierung der Fließkommabytes brachte im synthetischen Pilotversuch uneinheitliche Größen und bleibt außerhalb des Hauptversuchs.
6. Haupthürde ist vollständige Übereinstimmung bei allen Ständen und eine kleinere Gesamtdatenmenge von `compact_zip` gegenüber `compressed_npz` und `npz` je Kohorte, Speicherzeitpunkt und Spurenzahl. Auch die Zahl der einzelnen Empfänger mit kleinerer Datei berichten. `storage` enthält je Zeitpunkt die Summe `active` belegter Merkmale sowie Minimum und Maximum pro Empfänger. `hard` und `shared` weisen die Summen `bytes` und die Anzahl strikter Vorteile `smaller_than` gegenüber jeder Kontrolle aus. Zum Mittelwert durch `receivers` teilen. Nicht die drei Momentaufnahmen als gleichzeitig erforderlichen Platz summieren.
7. Keine Ausgabe von Eingaben, Bitmasken, Modellgewichten oder Fingerabdrücken einzelner Stände. Das Archiv enthält ausschließlich aggregierte Kennzahlen und die Referenzkennung. Die Statistiken bleiben sensibel und potenziell rekonstruierbar. Der geberfreie Rückbau gilt für den neu gebildeten Stand. Alte Pakete bleiben davon unberührt. Laborformat für kontrollierte interne Daten, keine Freigabe fremder Pakete.

## Nachbau

[Speicherformat und isolierter Prozess](../src/vibeweights/compact11lh.py) · [Experiment](../scripts/compact11lh.py) · [Tests](../tests/test_compact11lh.py)

Wie LE mit Python 3.12 und NumPy 2.3.5. Das KK-Verzeichnis enthält kk.json, pools.npz und die gebundene kl.json. Der optionale Schalter für KS verwendet die neun ursprünglichen Dateien. Eine neue Ergebnisdatei wählen.

```bash
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
python -B -W error -m unittest -q test_compact11lh
python -O -B -W error -m unittest -q test_compact11lh
python -B -W error scripts/compact11lh.py "$RUNNER_TEMP/kk" \
  --originals "$RUNNER_TEMP/requests" --output "$RUNNER_TEMP/lh.json"
```
