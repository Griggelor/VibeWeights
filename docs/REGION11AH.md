# PT11AH · Eigene Regionsvorschläge

## Prüfaufbau

Der Leser erhält Pixel und einen annotierten Entwicklungsgegenstand. Er schlägt aus verbundenen Pixelbereichen selbst Rechtecke vor und vergleicht normalisierte Farbausschnitte. Die synthetischen Szenen sind vollständig im Skript beschrieben.

Die beiden früheren Läufe nutzten 96 bekannte Szenen und 32 fremde Fälle bei Schwelle 0,24. Der erste gemeldete Vierteldrehungs-Lauf ergab 63/96 Treffer und 32/32 falsche Annahmen. Die aktuelle deterministische Wiedergabe desselben Modus ergibt 70/96 und 32/32; der alte Wert ist damit nicht bitgenau reproduziert. Der 15-Grad-Lauf ergab 96/96 und 32/32. Beide verfehlten die Fremdobjektgrenze.

Der neue Lauf verwendet getrennte Entwicklungsfälle (12 bekannte und 12 fremde) und 192 bekannte plus 64 fremde Prüffälle. Die Seeds der Prüffälle sind 888103 + i und 889103 + i. Auf den Entwicklungsszenen wird in 0,005-Schritten die größte Schwelle gewählt, die höchstens 10 Prozent falsche Annahmen bei Entwicklungs-Fremdobjekten ergibt. Ergebnis der Kalibrierung: Schwelle 0,065, 11/11 bekannte Entwicklungsfälle und 0/12 fremde Entwicklungsfälle.

Jede neue Prüfung hat zwei Arme. `given_rectangles` versorgt den Scorer mit den vorgegebenen Rechteckkandidaten, wählt daraus den besten Score und prüft anschließend, ob das gewählte Rechteck beim bekannten Objekt IoU ≥ 0,5 erreicht. `pixel_proposals` verwendet selbst aus den Pixeln gebildete Kandidaten und dieselbe Score- und IoU-Regel. Bei Fremdobjekten zählt eine Annahme als falsch, wenn irgendein Kandidat die kalibrierte Schwelle besteht. Die Arme trennen Klassifikation bei vorgegebenen Regionen von der vollständigen Pixelvorschlagsaufgabe.

## Ergebnisse

Nach Freigabe ergab die neue Prüfung:

| Arm | Bekannt, IoU ≥ 0,5 | Fremd falsch angenommen | Ziele erreicht |
|---|---:|---:|---|
| Vorgegebene Rechteckkandidaten | 192/192 (100 %) | 0/64 (0 %) | Ja |
| Pixelvorschläge | 192/192 (100 %) | 4/64 (6,25 %) | Ja |

Vor der Korrektur der Auswahlregel für `given_rectangles` wurde einmal 192/192 und 0/64 ausgegeben, indem direkt das Ground-Truth-Rechteck geprüft wurde. Diese Auswertung war methodisch ungültig und wird nicht als Ergebnis verwendet. Nach Korrektur wählt der Arm das Rechteck mit dem besten Score und prüft danach IoU. Die Pixelvorschläge ergaben in beiden Läufen 192/192 und 4/64.

## Ablauf

`src/vibeweights/region11ah.py` enthält Komponentensuche, Score, Vorschläge und IoU. `scripts/region11ah.py` erzeugt Szenen vollständig im Speicher und gibt deterministisches JSON aus. `tests/test_region11ah.py` enthält nur Strukturprüfungen.

```bash
PYTHONPATH=src:scripts python scripts/region11ah.py --mode history-quarter
PYTHONPATH=src:scripts python scripts/region11ah.py --mode history-15deg
PYTHONPATH=src:scripts python scripts/region11ah.py --mode new
```

## Grenzen

Die kontrollierten Szenen verwenden einheitlichen Hintergrund, gesättigte Objektfarbe und klar getrennte Objekte. Kandidaten entstehen aus Farbkomponenten; die Klassifikation vergleicht normalisierte RGB-Ausschnitte über Rotationen im 15-Grad-Raster. Überlappungen, Schatten, natürliche Texturen, unterschiedliche Beleuchtung, Verdeckungen und reale Kameraperspektiven sind nicht abgedeckt. Der Entwicklungssatz ist klein; die Schwelle stammt aus einem einfachen begrenzten Raster. Die Resultate belegen keine robuste Segmentierung oder Erkennung in Alltagsbildern.
