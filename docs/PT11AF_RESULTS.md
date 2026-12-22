# PT11AF · Welche Fähigkeit passt zu diesem Hinweis?

22. Dezember 2026 · [Festlegung](PT11AF_PLAN.md) · [Visueller Projektor](VISION11AF.md) · [Daten](evidence/pt11/recall11af/results.json) · [Journal](DEVELOPMENT_LOG.md) · [Roadmap](ACTIVE_ROADMAP.md)

**Der eigenständige Abruf verbessert sich nach 96 Zwischenlektionen von 70,20 auf 81,52 Prozent.** Auf 32 neuen Linien gewinnen alle Schüler gegenüber dem bisherigen Leser. Auch nach weiteren 1.536 Lektionen erreicht der neue Leser 81,52 Prozent. Der einfache Abruf der jüngsten zum Wortpaar passenden Aufnahme liegt mit 81,35 Prozent dicht daneben. Gegen diese Alternative ist die vorab verlangte Mehrheit verfehlt.

**Gezielt fragen hilft bei fehlendem Kontext.** Nach dem Langkurs steigen die Treffer bei unbekanntem Ort durch vier selbstgewählte Fragen von 51,33 auf 73,43 Prozent. Bei vollständigen Hinweisen kosten vier weitere Fragen 479 richtige Anwendungen. Die Entscheidung, wann sich eine Rückfrage lohnt, bleibt eine eigene Lernaufgabe.

**Erste Bildfolgen erreichen den Schüler.** In einem ergänzenden Versuch liefern künstliche Videomesswerte im Unterricht 6.642 von 8.192 richtigen Anwendungen. Das Einzelbild liefert 4.382. Die [Datei- und Bildversuche](VISION11AF.md) zeigen auch, warum ein feineres Raster allein für reale Ablaufpläne nicht genügt.

## 1 · Wie die Abruflücke entsteht

Zuerst die beiden Verläufe aus [PT11AE](PT11AE_RESULTS.md) erneut aus den gesicherten Beständen aufgebaut. 32 bisherige Linien mal acht Aufgaben, jeweils auf getrennten Kopien. Für die spätere Messung dieselben 128 Anwendungen wie damals. Alle 512 Entscheidungen, bezahlten Eingaben, Zwischenlektionen, direkten Anwendungen und Sprachabrufe vor und nach 24 Zwischenlektionen reproduziert.

| Diagnose | Vier Quellen | 16 Quellen |
|:--|--:|--:|
| Aufgenommene Lösungen von 256 | 241 | 249 |
| Direkter Aufruf nach Pause | 24.186 | 25.024 |
| Sprachabruf vorher / nachher | 20.309 / 20.046 | 21.033 / 20.963 |
| Abstand bei Aufnahme / ohne Aufnahme | 3.939 / 201 | 4.003 / 58 |
| Mittlerer Rang der Aufnahme vor / nach Pause (Median) | 12 / 10 | 8 / 7 |
| Aufnahme nach Pause auf Rang eins / unter den ersten fünf | 41 / 91 | 61 / 112 |
| Mindestens ein Altweg mit gleicher / höherer Trefferzahl | 64 / 87 | 44 / 67 |
| Ohne bekannten Ort nach Pause | 17.390 | 17.390 |
| Ohne bekanntes Verb nach Pause | 20.306 | 21.303 |

Die Rang- und Altwegvergleiche betreffen die Versuche mit Aufnahme. Gleich viele Treffer können auf anderen Fällen entstehen. Die beiden Altweggruppen können sich überschneiden. Der Ort trägt hier einen großen Teil der Unterscheidung. Ein unbekanntes Ersatzverb verbessert die Summe beim breiten Angebot sogar um 340. Die erlaubte Umstellung derselben zwei Wörter lässt die Rangfolge unverändert, weil die bisherigen Sprachmerkmale die Wörter sortieren.

Auf den 16 Bestätigungen hat die tatsächlich aufgenommene Lösung bei 16 Quellen in 101 von 249 Versuchen den kleinsten quadratischen Fehler unter allen dauerhaft verfügbaren Ausgängen. Auf den 32 Kontrollfällen sind es 221, auf allen 48 zusammen 219. Bei vier Quellen sind es 79, 194 und 195. Gleichstände auf dem ersten Platz zählen mit. Die Kontrollfälle haben bereits die Aufnahme beeinflusst. Dieser Vergleich ist ein Hinweis auf die Nutzung der vorhandenen Belege und keine unabhängige Bestätigung.

## 2 · Was sich am Lernen ändert

Der [bisherige Leser](../src/vibeweights/lesson11ab.py) lernt aus den 16 Bestätigungen, wie häufig ein Ausgang die falsche Klasse vorhersagt. Die neue [private Variante](../src/vibeweights/recall11af.py) lernt je Wortpaar und Ausgang den mittleren quadratischen Vorhersagefehler. Sie berücksichtigt damit auch die Stärke der Vorhersage. Sie erhält ausschließlich Kopien bezahlter Bestätigungen und, falls vorhanden, der Kontrollfälle. Kein Zugriff auf Prüfantworten. Eine Vergleichsvariante verwendet nur die 16 Bestätigungen.

Für jeden geprüften Ausgang summiert der Leser die quadratischen Fehler und die Anzahl seiner Belege. Neue Erfahrung desselben Wortpaars halbiert zuvor beide alten Summen. Der geschätzte Fehler ist die Fehlersumme plus eins geteilt durch die Belegzahl plus vier. Das entspricht vier neutralen Beobachtungen mit Fehler 0,25. Jeder spätere Ausgang kann hinzukommen. Der Leser hat keine Aufgabennummern und lernt aus den Vorhersagen aller vorhandenen Ausgänge. Die vierte Variante ruft einfach die zuletzt für das Wortpaar aufgenommene Lösung ab. Fehlt diese, gilt dort der bisherige Leser.

Bei unvollständigen neuen Hinweisen bleiben die zum bekannten Wort passenden Bedeutungen als Möglichkeiten erhalten. Fehlen eigene Belege für eine bereits bekannte vollständige Wortkombination, gilt der bisherige Leser. Für Rückfragen erhalten die Ausgänge innerhalb jeder Deutung ein Gewicht proportional zu exp(−48 × geschätzter Fehler). Die Deutungen gehen gleich stark ein. Zwei Fragen mit möglichst großer gewichteter Vorhersagevarianz stellen, nach den Antworten das Gewicht mit exp(−3 × Summe der quadratischen Fehler) aktualisieren und zweimal neu fragen. Feste und zufällige Reihenfolge verwenden dieselbe Aktualisierung. Eine Masse unter 0,35 für den stärksten Ausgang markiert eine unsichere Wahl. Diese Messregel ist keine kalibrierte Wahrscheinlichkeit und löst keine dauerhafte Änderung aus.

**Kontrollierte Reichweite.** Der neue Leser begleitet den Unterricht. Alle vier Varianten sehen dieselben Wege, Belege und fachlichen Entscheidungen. Weiterhin steuert der bisherige Leser die Entstehung der Wege. Damit ist der Effekt des Abrufs getrennt messbar. Die Folgen eines Unterrichts, bei dem der neue Leser selbst über weitere Lernschritte entscheidet, bleiben offen.

## 3 · Acht Beziehungen auf einem Schüler

32 neue vollständige Linien, jeweils nach 1.536 breiten Lektionen. Anschließend die acht bisher ungeübten [Beziehungen 68–75](../scripts/challenges11af.py) in pro Linie gemischter Reihenfolge auf demselben Schüler lernen. Je 156 Antworten. Das Angebot umfasst 16 gelernte Fehlerkorrekturen sowie die übrigen unveränderten Möglichkeiten. Jede der vier Grundaufgaben erscheint einmal mit einer gekrümmten oder produktabhängigen Bedingung und einmal mit einer anderen logischen Verknüpfung. Zwei Ortswörter teilen sich jeweils ein Verb. Nach 96 vertrauten Lektionen folgt der [lange Kurs](../scripts/teach11af.py) ohne Wiederholung der acht Beziehungen.

Die Prüfungen verwenden je Linie für alle Bedeutungen dasselbe Panel von 128 Anwendungen und dieselben 64 Frageangebote. Die Antworten hängen von der jeweiligen Bedeutung ab. Die Prüfung aktualisiert keinen Zustand. Die Summen sind gepaart. Die unabhängige Einheit der vorab festgelegten Entscheidung ist die Linie. Die vielen wiederkehrenden Eingaben sind keine zusätzlichen unabhängigen Stimmen.

| Ohne weitere Hilfe, je 32.768 Anwendungen | Bisher | Jüngste passende Aufnahme | Nur 16 Bestätigungen | Alle 48 Belege |
|:--|--:|--:|--:|--:|
| Vor den acht Beziehungen | 17.314 | 17.314 | 17.314 | 17.314 |
| Unmittelbar danach | 23.194 | 26.703 | 24.226 | 26.711 |
| Nach 96 weiteren Lektionen | 23.002 | 26.674 | 24.226 | 26.711 |
| Nach zusätzlich 1.536 Lektionen | 23.022 | 26.656 | 24.226 | 26.711 |

**Hauptprüfung nach 96 Lektionen bestanden.** Die Verbesserung von 70,20 auf 81,52 Prozent verteilt sich auf +1.642 und +2.067 in den beiden Gruppen. Alle 32 Linien gewinnen. Für die ersten vier Beziehungen sind es +1.623 und für die weiteren vier +2.086. 2.035 bisher richtige Anwendungen gehen verloren, 5.744 gelingen zusätzlich. Nach dem langen Kurs gewinnen ebenfalls alle 32 Linien (+1.735 und +1.954). Dort gehen 2.058 frühere Erfolge verloren und 5.747 gelingen neu. Zu beiden Zeitpunkten erreichen 165 von 256 Aufgaben mit dem neuen Leser die Schwelle von 103 richtigen Antworten.

**Der Vergleich mit der jüngsten passenden Aufnahme bleibt offen.** Nach 96 Lektionen beträgt der Abstand nur 37 Treffer. Jeweils drei Linien pro Gruppe gewinnen, elf bzw. neun liegen gleichauf. Am Ende des Langkurses sind es +55 und vier bzw. drei Siege. Die Anforderung von neun Siegen je Gruppe ist verfehlt. Bei 252 der 256 Aufgaben wurde ein Weg aufgenommen. In 242 bzw. 241 Fällen wählen der neue Leser und die einfache Konkurrenz denselben Weg. Das erklärt den kleinen Abstand in diesem Versuchsaufbau. Die Belege für eine allgemeine bessere Wahl zwischen vielen gleich plausiblen Lösungen fehlen.

Alle 256 Entscheidungen der vollständigen Variante bleiben über sämtliche Messpunkte nach dem Zielunterricht gleich. Die Zielwortpaare kommen im folgenden Unterricht nicht vor. Ihre erlernten Fehlerwerte bleiben deshalb unverändert. Spätere Ausgänge gehen für diese Paare mit neutralem Wert ein. Der Erhalt ist hier auch eine Folge dieser Trennung. Ob der Schüler für dasselbe Ziel eine erst später entstandene bessere Methode entdeckt, ist ungeklärt.

### Mehrdeutigkeit und der Preis einer Rückfrage

Jede Zeile enthält 256 Entscheidungen und 32.768 Anwendungen. In den letzten drei Spalten kosten die Fragen je Variante 1.024 Antworten am Messpunkt. Der Lehrer beantwortet vier Fragen zur jeweils gemeinten Bedeutung. Die Spalten sind getrennte Versuche.

| Hinweis | Ohne Fragen | Vier feste | Vier zufällige | Vier selbstgewählte |
|:--|--:|--:|--:|--:|
| Ort unbekannt, nach 96 | 18.750 | 24.200 | 24.341 | 25.863 |
| Ort unbekannt, nach Langkurs | 16.820 | 22.556 | 22.255 | 24.060 |
| Vollständiger Text, nach 96 | 26.711 | 26.448 | 26.407 | 26.326 |
| Vollständiger Text, nach Langkurs | 26.711 | 26.374 | 26.308 | 26.232 |

Bei unbekanntem Ort erreichen die selbstgewählten Fragen die vorab verlangten Mehrheiten gegen beide Kontrollen. Nach 96 Lektionen gewinnen sie gegen feste Fragen in 15 und 13 Linien, gegen zufällige in jeweils zwölf. Nach dem Langkurs gewinnen sie in 14 und 13 bzw. 14 und zwölf Linien. Ohne Ort gibt es anfangs im Mittel vier zum Verb passende Deutungen, später 10,62. Selbst mit Fragen sinkt die Leistung bei unvollständiger Sprache. Ein unbekanntes Ersatzverb bei bekanntem Ort lässt jeweils eine passende Deutung übrig und erreicht dieselben 26.711 Treffer wie der vollständige Ausdruck. Daraus folgt keine allgemeine Fähigkeit zum Erkennen von Synonymen.

**Rückfragen können auch schaden.** Bei vollständigem Wortpaar kosten vier selbstgewählte Fragen am Ende 479 richtige Anwendungen gegenüber dem Abruf ohne Hilfe. Bei fehlendem Ort gewinnen sie 7.240. Die Wahl des richtigen Zeitpunkts für Fragen bleibt offen.

Bei fehlendem Ort markiert die Unsicherheitsregel nach 96 Lektionen 54, später 125 der 256 Aufgaben. Am Ende würde sie 10.476 richtige und 5.524 falsche Anwendungen zurückhalten. Unter den übrigen wären 13.584 richtig und 3.184 falsch. Beim vollständigen Hinweis werden am Ende 54 Aufgaben mit 4.420 richtigen und 2.492 falschen Anwendungen markiert. Bei der Zufallskontrolle sind nach vier selbstgewählten Fragen 2.007 von 4.096 richtig, alle 32 Aufgaben markiert. Diese Diagnose rechtfertigt keine pauschale Enthaltung.

## 4 · Was der anschließende Lehrblock verändert

Je Schüler acht Abschnitte mit je 192 Lektionen. Zwölf Lektionen einer Runde mischen vier Schwerpunktthemen, vier vertraute Aufgaben und vier aus früheren Bereichen. Auf die 16 neu unterrichteten Beziehungen entfallen vier Abschnitte. Dazwischen werden frühere Bedeutungen wieder aufgenommen und später erneut revidiert. 49.152 zusätzliche Lektionen über alle Schüler im Langkurs allein. Die acht Prüfbeziehungen bleiben ausgespart.

| Lektionen im Langkurs | Schwerpunkt | Neu unterrichtete 16, bisher | Neu unterrichtete 16, neuer Leser | Alte Auslegung | Revidierte Auslegung | Ausgänge insgesamt |
|--:|:--|--:|--:|--:|--:|--:|
| 0 | Nach 96 Zwischenlektionen | 32.813 | 32.846 | 5.646 | 15.418 | 6.473 |
| 192 | Bereiche | 40.832 | 40.015 | 5.646 | 15.402 | 7.191 |
| 384 | Alte Auslegung | 40.854 | 40.234 | 15.441 | 5.667 | 7.851 |
| 576 | Produkt und Summe | 47.215 | 46.225 | 15.441 | 5.667 | 8.601 |
| 768 | Revision | 46.684 | 46.625 | 5.638 | 15.440 | 9.260 |
| 960 | Verknüpfte Bedingungen | 51.513 | 51.557 | 5.638 | 15.440 | 10.025 |
| 1.152 | Frühere Bedingungen | 51.304 | 51.699 | 5.638 | 15.440 | 10.723 |
| 1.344 | Kreis, Produkt und Vergleiche | 56.130 | 57.069 | 5.638 | 15.440 | 11.492 |
| 1.536 | Mischaufgaben und Zufall | 55.877 | 57.069 | 5.638 | 15.440 | 12.244 |

Die 16 im Langkurs gelehrten Beziehungen steigen beim neuen Leser von 50,12 auf 87,08 Prozent (65.536 Anwendungen). Der bisherige Leser erreicht am Ende 85,26 Prozent auf denselben Ausgängen. Der neue Leser liegt in 27 von 32 Linien vorn. Die ersten beiden Fachabschnitte zeigen aber, dass er anfangs auch zurückliegen kann. Die Verbesserung im Verlauf betrifft direkte Unterweisung in diesen Beziehungen und frische Anwendungsfälle. Sie belegt keine allgemeine Beschleunigung des Erwerbs unbekannter Methoden.

Je 16.384 Fälle prüfen die alte und die revidierte Auslegung desselben Wortlauts nach der jeweils geltenden und der früheren Regel. Die Wechsel folgen dem Unterricht. Am Ende erreicht die jüngste passende Aufnahme auf der revidierten Auslegung 13.286, der neue Leser 15.440. Das ist ein illustrativer Zusatzbefund. Die im Voraus festgelegte Überlegenheitsprüfung auf den acht Zielaufgaben bleibt verfehlt.

## 5 · Schutz, Wahrnehmung und Reproduktion

| Vertraute Sprache 0–11, je 49.152 Fälle | Bisher | Neu | Verloren / gewonnen gegenüber bisher | Verloren / gewonnen seit Kursausgang vor den acht Zielen |
|:--|--:|--:|--:|--:|
| Nach 96 Lektionen | 46.250 | 46.199 | 472 / 421 | 608 / 523 |
| Nach Langkurs | 46.281 | 46.247 | 463 / 429 | 626 / 589 |

Die festgelegten Grenzen gegenüber dem gleichzeitig geprüften bisherigen Leser werden eingehalten. Weniger als ein Prozentpunkt Nettoverlust und weniger als drei Prozent der Fälle als verlorene Erfolge. Beide Zeitpunkte zeigen trotzdem einzelne frühere Erfolge, die beim selbständigen Abruf fehlen. Auf den übrigen alten Bedeutungen 12–15, 20–35 und 40–42 gewinnt der neue Leser am Ende 2.521 Fälle und verliert 2.279. Ohne Fragen erreicht die Zufallskontrolle 2.061 von 4.096.

Je Messpunkt 3.072 direkte Prüfungen selten genutzter Ausgänge und 82.080 ihrer abhängigen Ausgänge. Die Auswahl folgt [PT11AE](PT11AE_RESULTS.md), mit bis zu drei seltenen Ursprüngen je Schüler und 32 Fällen pro Weg. Alle geprüften Rohvorhersagen bleiben gleich. Alle 64 Linien bestehen die Kontrolle der Elternzustände, je 1.024 Kernfälle und 256 private Fälle. Auf jeder neuen Linie wird der Neustart bis zur 96. Zwischenlektion gegen ununterbrochenes Lernen geprüft. Eine weitere Kopie entfernt die achte Ziellektion einschließlich der Leserbelege und spielt sechs spätere Lektionen erneut ab. Sie stimmt mit einem Aufbau ohne diese Ziellektion überein. Das prüft einen Widerruf pro Linie. Keine automatische Löschung, Zusammenführung oder Änderung des Weltbildkerns.

### Visueller Anschluss

Am Ende des Langkurses werden auf Kopien drei Messwerte durch die gelernte Projektion einer synthetischen RGB-Folge ersetzt. Dieselben sieben übrigen Eingaben und dieselbe Sprachwahl. Von 32.768 Anwendungen gelingen mit den Originalwerten 26.711, mit projizierten Bildfolgen 26.715, mit nur einem mittleren Bild 18.091 und bei Zeitumkehr 14.637. Die Differenz von vier Treffern ist kein belastbarer Vorteil. Das künstliche Signal ist an die Messwerte angepasst. Ein [getrennter Unterrichtsversuch, Dateizugang und Ablaufplantest](VISION11AF.md) zeigt, wie weit der Anschluss reicht und wie stark ein einfaches Bildraster auf Verschiebungen reagiert.

### Aufwand und Nachweis

- Pro neuer Linie nach dem vorbereitenden Kurs 1.248 Antworten für die acht Beziehungen, 4.736 für die Zwischenlektionen und 75.776 im Langkurs. Gesamt 81.760 je Linie, 2.616.320 über alle 32. Die Fragen der Zusatzprüfungen zählen separat. Pro Messpunkt und Fragestrategie 1.024 bei unklarem und 1.024 bei vollständigem Text sowie 128 bei Zufall.
- Die zusätzlichen vollständigen Leser belegen als serialisierte Fehler- und Belegsummen am Ende 20.876.758 Bytes über 32 Linien. Keine Begrenzung auf eine feste Zahl von Ausgängen. Die Laufzeit dieses weiteren Unterrichts summiert sich auf 4.459 Sekunden über die beteiligten Prozesse bei paralleler Ausführung, inklusive Wiederaufbau des Lehrers und Sicherungen. Größter einzeln gemeldeter Speicherwert 175.528 KiB. Keine Messung am physischen Strix-Halo-Gerät.
- [Versuchsplan vor der neuen Prüfung](https://github.com/Griggelor/VibeWeights/commit/8b08d8b990b7bc6b864e38839bbaa4b54a7efb10) · [Code](https://github.com/Griggelor/VibeWeights/commit/c767c846326c0d0ba519c734ad07742c83322589) · [GitHub Actions](https://github.com/Griggelor/VibeWeights/actions/runs/51137467045) mit 677 bestandenen Tests und 16 unabhängigen Neuaufbauten. Alle 64 Prüfsummen stimmen mit den lokalen Messungen überein. [Visuelle Dateiprüfung](https://github.com/Griggelor/VibeWeights/actions/runs/51138773191) mit drei Tests und eigener Reproduktion der visuellen Versuche.
- [Archiv](evidence/pt11/recall11af/) mit je acht Dateien zu vier Linien je Versuchsreihe, [Summen](evidence/pt11/recall11af/results.json), [Zeitmessungen](evidence/pt11/recall11af/timing.json). Die laufende Nummer −1 bezeichnet den Ausgang, 0 den Abschluss der Ziellektionen, 96 das Ende der Zwischenphase und 1.632 den Abschluss des Langkurses. Die Frageprotokolle speichern je den gewählten Ausgang, Treffer, Warnung und angefragte Indizes.

Vollständiger Checkout, Python 3.12 und NumPy 2.3.5. Die Summen sind mit Standardbibliothek reproduzierbar. Die Neuaufbauten benötigen keine vorbereiteten Zustände.

```bash
export PYTHONPATH=src:scripts PYTHONUTF8=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
data=docs/evidence/pt11/recall11af
python "$data/report.py" | diff - "$data/results.json"
python -m unittest discover -s tests -p 'test_*11*.py'
for shard in {0..15}
do
  python tests/audit11af.py "$shard" || exit 1
done
python scripts/visual_transfer.py --workers 4 | diff - "$data/transfer.json"
```

**Entscheidung.** Die erlernte Abrufvariante und die einfache Konkurrenz bleiben für weitere Vergleiche erhalten. Für die [nächste Runde](ACTIVE_ROADMAP.md) den visuellen Zugang auf echte Gegenstände und veränderte Anordnungen ausweiten. Die Beobachtung soll als eigener Beleg erhalten bleiben. Der Schüler soll lernen, bei fehlendem Kontext nachzufragen und bei eindeutigen Hinweisen auf unnötige Hilfe zu verzichten. Kein automatischer Wechsel zu PT12.
