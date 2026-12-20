# PT03 · Warum die richtige Antwort bei Phi schon am Anfang verliert

20. Dezember 2026 · [Vorab festgelegter Messplan](https://github.com/Griggelor/VibeWeights/blob/90f8a69399a6a2b0b667c6e86e97f406891025b5/docs/PT03_RESULTS.md) · [Drei Modellläufe](https://github.com/Griggelor/VibeWeights/actions/runs/50620744575) · [Messdaten](evidence/trace03/) · [Nachrechnung](../scripts/review_native_trace03.py)

**Alle 28 falschen freien Antworten der beiden Nachkommen verlieren bereits bei der Wahl des ersten Tokens.** Bei 12 von 16 Fragen im CE-Zustand und allen 16 Fragen nach Kontrasttraining liegen beide geprüften Schreibweisen des richtigen Wortes strikt unter dem besten Token. Drei der vier richtigen Antworten von CE entstehen bei Gleichstand mit Unknown. Nur ein Treffer ist dieser Enthaltung beim ersten Token überlegen.

Die feste Vorprüfung von [PT03](PT03_RESULTS.md) gilt weiterhin. Verwendet wurden ausschließlich 16 bereits trainierte Zuordnungen. Alle drei Läufe verwendeten denselben Phi-4-mini-instruct-Checkpoint auf CPU. Die [Rekonstruktion](../scripts/native_trace03.py) prüfte die beiden gespeicherten Deltas am Originalmodell, die Zustandskennungen und die vollständig erzeugten Tokenfolgen gegen das Archiv. Jede der 48 freien Antworten wurde in einem neuen Prozess mit erneut geladenem Modell wiederholt. Beide Prüfungen lieferten dieselben Antwort- und Diagnosedaten. Die 96 Generierungen einschließlich Wiederholungen betreffen 16 unterschiedliche Fragen. Keine Gewichtsänderung und keine neue Auswertung reservierter Daten.

## Was wird bevorzugt?

| Messwert | Ausgangsmodell | CE | Kontrast |
|---|---:|---:|---:|
| Richtige freie Antworten von 16 | 0 | 4 | 0 |
| Richtige freie Gegenpaare von 8 | 0 | 0 | 0 |
| Medianer Rang des kleingeschriebenen Zielwortes | 67,5 | 18,5 | 43,5 |
| Medianer Rang mit großem Anfangsbuchstaben | 6,5 | 4 | 4 |
| Medianer Abstand zur besten ersten Ausgabe in natürlichen Logarithmen | 2,375 | 1,625 | 2,000 |
| Kleingeschriebenes Ziel schlägt die Gegenklasse bei beiden Welten eines Paars | 0/8 | 1/8 | 2/8 |
| Großgeschriebenes Ziel schlägt die Gegenklasse bei beiden Welten eines Paars | 0/8 | 0/8 | 0/8 |
| Beide Schreibweisen zusammen schlagen die Gegenklasse in beiden Welten | 0/8 | 1/8 | 0/8 |
| Beide Schreibweisen zusammen schlagen Unknown bei Einzelfragen | 0/16 | 2/16 | 0/16 |

Die letzten vier Zeilen vergleichen die Wahrscheinlichkeit abgeschlossener Folgen einschließlich Endtoken. Beide Schreibweisen zusammen bedeutet die Summe ihrer Wahrscheinlichkeiten. Bei der Gegenklasse werden ebenfalls beide Schreibweisen addiert. Es handelt sich um nachträgliche Vergleiche. Der freie Decoder hat keine vorgegebene Auswahl. Bei gleichem Wert ist der Rang eins plus die Zahl der strikt besseren Alternativen. Die Zahl der Treffer bei der schrittweisen freien Ausgabe kann deshalb von der Zahl der Siege bei vollständigen Folgen abweichen.

**Beispiel Lasu.** Im CE-Modell ist in nalo Blue richtig. Blue und Unknown teilen sich am Anfang mit einer Log-Wahrscheinlichkeit von jeweils −0,965 Rang eins. Die freie Ausgabe ergibt Blue. In vemi wäre Red richtig. Dort führt Unknown mit −0,857 vor Blue mit −1,357 und Red mit −2,857. Das im Training bewertete kleingeschriebene red liegt sogar auf Rang 28. [Einzelwerte im CE-Bericht](evidence/trace03/ce/report.json)

**Beispiel Damu.** Im Kontrastmodell gewinnt für firo das klein geschriebene silver im direkten Vergleich mit gold. Der erste Token von silver hat Rang 52, Silver Rang 8 und Unknown Rang 1. Das direkte Duell bildet hier nur einen kleinen Ausschnitt des tatsächlichen Wettbewerbs ab. [Einzelwerte im Kontrastbericht](evidence/trace03/contrast/report.json)

## Wirkung des Eingriffs

Der Kosinus zwischen den beiden Änderungen ΔW·x eines Paars misst, ob die letzte MLP-Projektion auf die beiden Welten gleichgerichtet reagiert. Gemessen wurde am letzten Eingabetoken vor der Antwort, mit dem gespeicherten Delta und der Projektionseingabe. Das ist eine lokale Vektormessung vor Restverbindung, Normierung und Ausgabekopf.

| Änderung | Minimum | Mittelwert | Maximum |
|---|---:|---:|---:|
| CE | +0,426 | +0,462 | +0,494 |
| Kontrast | −0,250 | −0,119 | −0,023 |

Der Kontrastterm verändert die Richtung der Eingriffe sichtbar. Dennoch antwortet Phi in allen 16 Fällen mit Unknown. Aus den kleinen negativen Kosinuswerten folgt weder eine vollständige Umkehr noch die korrekte Wahl des Zielwortes. Im lokalen Trainingsprotokoll waren bei beiden Varianten die zwei kleingeschriebenen Zielbewertungen in 2/8 Paaren positiv. Mit eingesetzter Projektion und separater Inferenz verbleiben bei CE 1/8, bei Kontrast 2/8. Die Messverfahren unterscheiden sich unter anderem durch Rundung und die Berechnung der Fortsetzung. Der Einzelbeitrag der Rundung wurde nicht isoliert.

**Entscheidung.** Weder ein bloßer Wechsel der Schreibweise noch die Erhöhung der Normgrenze ist durch diese Messung als Lösung belegt. Ein neuer nativer Lernversuch braucht einen Vergleich der tatsächlich erzeugbaren Schreibweisen mit dem stärksten falschen Token und Unknown. Gleichzeitig muss Unknown bei unzureichender Evidenz richtig bleiben. Diese Diagnose ändert den offiziellen Abbruch nicht.

## Reproduktion

Vom Repository-Stamm mit Python 3.12 ausführen.

```sh
python scripts/check_transfer03.py
python scripts/review_native_trace03.py
python -m unittest discover -s tests -p test_native_trace03.py
```

Der Prüfer kontrolliert die [Dateiprüfsummen und Wiederholungsbelege](evidence/trace03/manifest.json), bindet Fragen und Antworten an PT03 und berechnet die [Zusammenfassung](evidence/trace03/summary.json) neu. Die Werte im Manifest stehen je Modell in der Reihenfolge report.json und cold.json. Eine erneute Inferenz benötigt zusätzlich Modell und Gewichte. Die separat gesicherten Original-ZIPs sind mit den in [PT03](evidence/transfer03/manifest.json) verzeichneten Prüfsummen abgleichbar.
