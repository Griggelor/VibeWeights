# PT11KN · Was bleibt von einem Geber nach dem Entzug?

**Die Zeilen lassen sich einzeln verfolgen und neu zusammenstellen. Die gelernte Auswahl erfüllt das Nutzenziel nicht.** Im ersten gemeinsamen Stand mit teilweise passenden Gebern stieg die Trefferzahl von 281 auf 284. Eine einfache halbe Beimischung kam auf 291. Die direkte Schätzung wählte sechs Zeilen aus, alle für die richtige Klasse. Dennoch gingen zwei zuvor richtige Antworten verloren. Bei vierfachem Preis eines neuen Fehlers bleibt eine Bilanz von −3. Automatische Übernahme bleibt gesperrt.

[Vorabplan](PT11KN_PLAN.md) · [Festlegung a6fab33a](https://github.com/Griggelor/VibeWeights/commit/a6fab33a) · [Messdaten](evidence/pt11/lease11kk/banking11kn.json) · [Labor](../scripts/transfer11kn.py) · [Übernahme](../src/vibeweights/transfer11kn.py) · [Versuch](../scripts/banking11kn.py) · [Nachrechnung](../scripts/check11kn.py) · [Tests](../tests/test_transfer11kn.py)

## KN.1 bis KN.5 · Vergleich am ersten gemeinsamen Stand

Bekannte [KF-Entwicklungsdaten](PT11KF_RESULTS.md) aus [Banking77](https://github.com/PolyAI-LDN/task-specific-datasets/tree/master/banking_data), PolyAI, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Je Lage vier verschiedene Unterrichtsziehungen, dieselben 80 Fragen. 320 Anwendungen je Lage, insgesamt nur 80 unterschiedliche Prüffragen. Die vier Einzelwerte folgen den Starts 82000 bis 82003. Die Pakete A und B enthalten zwei und neun Klassen, der Empfänger fünf. In der ersten Lage gibt es vier gemeinsame Klassen, in der zweiten keine.

**Teilweise gemeinsame Klassen.** „Passend“ zählt Zeilen mit identischer Ursprungsklasse unter den übernommenen Zeilen. „Bilanz“ ist die Zahl reparierter Antworten abzüglich des Vierfachen neu entstandener Fehler, jeweils gegenüber dem Eigenkopf derselben Schule.

| Verfahren | Treffer je Schule | Summe | Passend / aktiv | Repariert | Neu falsch | Bilanz |
|---|---|---:|---:|---:|---:|---:|
| Eigenkopf | 73, 71, 69, 68 | 281 | 0 / 0 | 0 | 0 | 0 |
| KF mit Mittelrichtungen | 73, 71, 69, 68 | 281 | 0 / 0 | 0 | 0 | 0 |
| KF mit Regressionsgrenze | 75, 73, 63, 69 | 280 | 14 / 19 | 10 | 11 | −34 |
| Gegenseitig je Quelle | 76, 73, 71, 68 | 288 | 16 / 25 | 18 | 11 | −26 |
| Gemeinsam, volle Stärke | 75, 73, 72, 70 | 290 | 16 / 20 | 17 | 8 | −15 |
| Gemeinsam, halbe Stärke | 76, 73, 72, 70 | 291 | 16 / 20 | 12 | 2 | +4 |
| Gemeinsam, Viertelstärke | 75, 74, 71, 69 | 289 | 16 / 20 | 8 | 0 | +8 |
| Direkte Folgen | 73, 72, 69, 70 | 284 | 6 / 6 | 5 | 2 | −3 |

**Vollständig fremde Klassen.** Keine zugeordnete Zeile hat die gleiche Ursprungsklasse.

| Verfahren | Treffer je Schule | Summe | Aktiv | Repariert | Neu falsch | Bilanz |
|---|---|---:|---:|---:|---:|---:|
| Eigenkopf | 73, 71, 69, 68 | 281 | 0 | 0 | 0 | 0 |
| KF mit Mittelrichtungen | 73, 71, 69, 68 | 281 | 0 | 0 | 0 | 0 |
| KF mit Regressionsgrenze | 74, 66, 65, 67 | 272 | 10 | 6 | 15 | −54 |
| Gegenseitig je Quelle | 68, 69, 63, 67 | 267 | 20 | 9 | 23 | −83 |
| Gemeinsam, volle Stärke | 68, 68, 64, 67 | 267 | 16 | 10 | 24 | −86 |
| Gemeinsam, halbe Stärke | 73, 73, 67, 67 | 280 | 16 | 8 | 9 | −28 |
| Gemeinsam, Viertelstärke | 73, 72, 67, 66 | 278 | 16 | 2 | 5 | −18 |
| Direkte Folgen | 73, 71, 69, 68 | 281 | 1 | 0 | 0 | 0 |

## KN.6 bis KN.8 · Neue Zeilen und überlebende Kopien

Bei direkter Wahl werden die Zeilen der aktuellen Quellen als Menge behandelt. Es gelten eindeutige gegenseitige Maxima. Jede der drei Teilregressionen schätzt die Änderung gegenüber ihrem eigenen Stand mit genau einer ersetzten Zeile. Nur Treffer für dasselbe Ziel und dieselbe Geberzeile gehen in die Entscheidung ein. In der ersten Lage erhielten 14 von 20 Vorschlägen das Gewicht null. In der zweiten Lage blieben 15 von 16 Vorschlägen außen vor. Eine fremde Zeile erhielt doppelte Stärke und änderte trotz geändertem Kopf keine der 80 Antworten dieser Schule.

| Stand | Eindeutig / angeboten je Schule | Teilweise passend, Treffer | Repariert / neu falsch | Fremd, Treffer | Repariert / neu falsch |
|---|---:|---:|---:|---:|---:|
| Nur A | 2 / 2 | 278 | 2 / 5 | 281 | 0 / 0 |
| A und B | 11 / 11 | 284 | 5 / 2 | 281 | 0 / 0 |
| Dazu C1 mit zwei Kopien | 11 / 13 | 284 | 5 / 2 | 281 | 0 / 0 |
| C2 mit einer neuen Zeile | 12 / 13 | 284 | 5 / 2 | 281 | 0 / 0 |
| A entzogen, B und C2 bleiben | 11 / 11 | 284 | 5 / 2 | 277 | 1 / 5 |
| B und C3 | 11 / 11 | 284 | 5 / 2 | 279 | 1 / 3 |
| Nur C3 | 2 / 2 | 275 | 1 / 7 | 279 | 1 / 3 |
| Alles entzogen | 0 / 0 | 281 | 0 / 0 | 281 | 0 / 0 |

C1 änderte keinen der acht Köpfe und keine der 640 Antworten gegenüber AB. C2 enthält eine weiterhin über A angebotene Zeile und eine neu gelernte aus A′. Bei teilweise passenden Klassen änderten sich zwei Antworten trotz gleicher Trefferzahl. Nach Entzug von A bleibt dessen erste Zeile über C2 verfügbar. Beim Wechsel zu C3 verschwindet sie und die erste neue Zeile bleibt. Die zweite stammt ebenfalls aus A′. Eine übereinstimmende Zeilenzahl beweist also keine inhaltliche Gleichheit.

**Entzug kann Konkurrenz verändern.** Im fremden Fall nach Entzug von A änderten sich sechs Antworten einer Schule. Gegenüber dem Eigenkopf standen dann einer Reparatur fünf neue Fehler gegenüber. Die letzte verbleibende Quelle C3 verursachte bei teilweiser Überlappung allein sieben neue Fehler. Eine technisch korrekte Rücknahme garantiert bei neu gewählter Restmenge keine gleichbleibende Leistung.

## KN.9 und KN.10 · Belege und Grenzen

- Der [unveränderte KF-Lauf](../scripts/banking11kf.py) bestätigte den historischen Prüfwert für KF.1–8. SHA-256 einschließlich Regression `0d1677be3327c95ef11c595581c5d03251c0fabefa5919d73b737bad388dbda4`.
- Nach allen 64 Übergängen wurden Stände gespeichert, neu geladen und mit dem Aufbau aus den vorgesehenen Restpaketen in umgekehrter Reihenfolge verglichen. Berichte, Kopf und Klassentabelle stimmten überein. Alle 5.120 Antworten aus eigenständigen JV-Prozessen entsprachen dem Neubau. Alle acht vollständigen Entzüge führten zum jeweiligen Eigenkopf zurück.
- Die zweite Rechnung verwendet [JS zum Lesen](../scripts/banking11js.py), eigene Regression, explizite Kandidatensuche und sämtliche Klassenentscheidungen für jede einzelne Änderung. Sie importiert keine KN-, KF-, JY- oder JV-Entscheidungsfunktion. Sie reproduzierte das gesamte Messprotokoll einschließlich 48 Vergleichsköpfen und vier Eigenköpfen bytegenau. Eine um eins erhöhte Reparaturzahl einer Teilprüfung wurde im separaten Versuch abgewiesen. Beide Rechnungen stammen aus derselben Entwicklungsrunde.
- In synthetischen Gegenproben konnte eine kopierte Eigenzeile zunächst in einem Teilmodell eine nützliche Zeile verdrängen. Die gewählte Stärke fiel von eins auf null. Exakte Eigenkopien werden nun bereits vor den Teilprüfungen entfernt. Außerdem wurden wiederholte Eigentümer innerhalb eines Pakets zusammengefasst und die Teilmodelle samt Prüfdaten an den lokalen Stand gebunden. Der Versuch mit nachträglich geändertem Prüfziel schlägt jetzt vor der Ausgabe fehl. Alle drei Gegenproben waren vor der jeweiligen Änderung rot. Die Banking77-Ergebnisse blieben bytegleich.
- KN benötigt lokalen Unterricht erneut beim Kompilieren und mindestens zwei verschiedene Beispiele je Klasse. A und B beanspruchen 22.035 und 98.491 Byte, jede Revision von C weitere 22.035 Byte. Der Aufwand für drei Teilmodelle kommt zur vollständigen Regression hinzu. Keine Aussage über einen Geschwindigkeitsgewinn. Ein Fingerabdruck bestätigt keine vertrauenswürdige Herkunft. Ähnlich formulierte Anfragen, Autoren sowie Abhängigkeiten verschiedener gelernter Zeilen sind hier nicht kontrolliert. Bereits exportierte Köpfe bleiben bestehen.

## Nachbau und Laborbetrieb

Linux x86-64, Python 3.12.16, NumPy 2.3.5. Im Projektstamm `BANKING` auf das lokale Verzeichnis mit `train.csv`, `test.csv` und `categories.json` setzen. Das Prüfskript benötigt nur die Originale und den Bericht. Der Lauf veröffentlicht keine Texte oder Gewichte.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH=src:scripts:tests
python -W error -m unittest -q test_transfer11kn test_unequal11kf test_utility11jy test_revision11kc
python -O -W error -m unittest -q test_transfer11kn
python -I -B -W error scripts/banking11kf.py "$BANKING" | sha256sum
python -I -B -W error scripts/check11kn.py "$BANKING" docs/evidence/pt11/lease11kk/banking11kn.json
set -o pipefail
python -I -B -W error scripts/banking11kn.py "$BANKING" | cmp docs/evidence/pt11/lease11kk/banking11kn.json -
```

Der abschließende Lauf bestand 37 von 37 Tests in 26,366 s. Darin enthalten sind die acht KN-Tests, die unter Optimierung nochmals in 5,251 s bestanden. Keine Warnung, Auslassung oder Unterbrechung der abschließenden Prüfungen. Die Wiederholung benötigte 42,893 s, die getrennte Nachrechnung 5,264 s. SHA-256 des Berichts `c4f8beaef988e988631fff5e69d64bbcfbff0727e28f1128b906e0a7b513025e`.

**Eigene Laborprobe.** Lokale JSONL-Datei mit den Feldern `text` und `label`, Anfragen nur mit `text`. Ein [JV-Paket](../scripts/transfer11jv.py) trägt anonyme Zeilen. Neue Zielnamen verwenden. Die letzte Kennung von A gilt nur für die betreffende Revision. Ein erneutes `put` mit dieser Kennung ersetzt A, ein früherer Inhalt verlangt zusätzlich `--restore`.

```bash
python -I -B scripts/transfer11kn.py init lokal.jsonl s0
python -I -B scripts/transfer11kn.py put s0 A new geber.jv s1 --lab-partial
python -I -B scripts/transfer11kn.py compile s1 lokal.jsonl mit-geber --lab-partial
python -I -B src/vibeweights/deploy11jv.py mit-geber fragen.jsonl
token=$(python -I -B scripts/transfer11kn.py status s1 | python -c 'import json,sys; print(json.load(sys.stdin)["A"]["token"])')
python -I -B scripts/transfer11kn.py drop s1 A "$token" s2
python -I -B scripts/transfer11kn.py compile s2 lokal.jsonl ohne-geber --lab-partial
python -I -B src/vibeweights/deploy11jv.py ohne-geber fragen.jsonl
```

**Nächster Versuch.** Vor einem Einsatz auf unbekannten Quellen die volle Entscheidung mit allen gemeinsam aufgenommenen Zeilen nachrechnen und vor jedem Entzug die neu entstehende Konkurrenz bewerten. Halbe und Viertelstärke als getrennte Kontrollen erhalten. Unabhängige Sprachaufgaben bleiben erforderlich.
