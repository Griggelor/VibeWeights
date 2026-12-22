# PT11AG · Kann eine Beobachtung den richtigen nächsten Schritt ändern?

22. Dezember 2026 · [Versuchsplan](PT11AG_PLAN.md) · [Lehrdateien](VISION11AG.md) · [Rohdaten](evidence/pt11/perception11ag/) · [Journal](DEVELOPMENT_LOG.md) · [Roadmap](ACTIVE_ROADMAP.md)

**Ein privater Schüler kann eine echte Aufnahme mit einer unterrichteten Anweisung verbinden und danach einen Rasterplan ausführen.** Er löst 154 von 160 Wegaufgaben mit neuen Blumenfotos. Ohne die Anweisung gelingen 80, ohne die Aufnahme 96. Eine ähnliche Aufgabe mit künstlichen Bewegungsfolgen gelingt 160-mal. Der Versuch verwendet genaue Fragen, zwei festgelegte Zweige und eine kontrollierte Bildgrammatik. Allgemeines Sehen, das Verständnis natürlicher Lehrvideos und das selbständige Finden einer passenden Methode bleiben offen.

**Der Weltbildkern blieb unverändert.** Acht vollständige Langkurse wurden auf GitHub unabhängig neu aufgebaut. Der private Anschluss lässt auf diesen Linien 69.632 frühere Anwendungen je Auswahlverfahren unverändert. Nach dem Wechsel in ein anderes Fach bleiben die Antworten im ruhenden Fach erhalten. Innerhalb eines weiter unterrichteten Fachs gibt es zwischenzeitliche Verluste.

## 1 · Echte Fotos und die Frage nach dem Bildbereich

[Fotoversuch](../scripts/photo11ag.py) · [Daten](evidence/pt11/perception11ag/photos.json) · [GitHub-Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/51143663252)

Aus dem [TensorFlow-Blumenarchiv](https://www.tensorflow.org/tutorials/load_data/images) stammen fünf Kategorien. Die Zuordnung zu Lehrgruppe, Kalibrierung und Prüfung folgt einem festen Hash der Flickr-Kontokennung aus den Lizenzangaben. Innerhalb jeder Klasse legt ein Hash der Aufnahmenummer die Reihenfolge fest. Doppelte Aufnahmenummern oder gleiche Dateiwerte brechen den Lauf ab. 320 Lehrbilder von 222 Konten, 120 Kalibrierbilder von 75 weiteren und 240 Prüfbilder von 142 weiteren Konten. Dieselbe Person hinter verschiedenen Konten, gleiche Motive anderer Fotografen, verwandte Ansichten und Überschneidungen mit der Vorbildung des Encoders sind dadurch nicht ausgeschlossen. Die fünf Klassen sind bekannt.

Der vortrainierte [ResNet-18](https://docs.pytorch.org/vision/main/models/generated/torchvision.models.resnet18.html) bleibt ohne Klassifikationsschicht eingefroren. Aus 512 Merkmalen lernt der [lokale Kopf](../src/vibeweights/perception11ag.py) die Projektion auf die Lehrziele. Der PT11AF-Projektor erhält in beiden Armen zentrierte, auf Einheitslänge normierte Vektoren und dieselbe Regularisierung. Der Kontrollarm verwendet RGB-Mittelwerte in einem 8 × 8-Raster. Der Unterschied umfasst damit auch das Vorwissen und den Rechenaufwand des Encoders.

| Prüfung | Richtig | Anteil |
|---|---:|---:|
| Unveränderte Aufnahmen | 203/240 | 84,58 % |
| RGB-Raster | 99/240 | 41,25 % |
| Dunkler, versetzt, auf farbigen Rand gesetzt | 189/240 | 78,75 % |
| Zwei Bildbereiche und Ortswort | 406/480 | 84,58 % |
| Nur Bild, immer linker Bereich | 217/480 | 45,21 % |
| Nur Wort, konstante Klasse | 96/480 | 20,00 % |

Pro Kategorie von je 48 Aufnahmen gelangen 46 Gänseblümchen, 34 Löwenzahn, 45 Rosen, 46 Sonnenblumen und 32 Tulpen. Der künstliche Rand ersetzt keinen natürlich veränderten Hintergrund. Die neue Ansicht eines nachweislich identischen Objektes wurde nicht isoliert geprüft.

Jedes Bild kommt einmal links und einmal rechts in einem Paar unterschiedlicher Klassen vor. Die beiden Bilder sind bereits getrennte Regionen. Beide Ortswörter werden am selben Paar gefragt. Die 480 Antworten sind deshalb abhängig. Die Zuordnung der Wörter „links“ und „rechts“ ist vorgegeben. Rechtecke und ihre relative Lage kann der separate Regionszugang auslesen. Die Position eines unbekannten Objekts im freien Foto muss er noch selbst finden lernen.

## 2 · Herkunft und Widerruf

[Journal und API](EVIDENCE11AG.md) · [Implementierung](../src/vibeweights/evidence11ag.py)

Für jede Aufnahme bleiben Quelle, Rechteangabe, vollständiger Datei-Prüfwert, Szene, Gruppe, Ausschnitt, Zeitbereich, Vorverarbeitung und Encoderkennung getrennt von Lehreraussage und Vermutung. Verbundene Quellen dürfen die Datengrenze nicht überschreiten. Das gilt auch für eine spätere Verbindung über einen noch nicht eingruppierten Beleg. Das Journal ist eine lokale Historie. Ohne extern gesicherten Endstand kann es eine Kürzung am Ende nicht erkennen.

Im Fotolauf wurde die erste Lehrbeobachtung widerrufen. Nach erneutem Öffnen sind noch 319 Lehreraussagen aktiv, die ursprüngliche Hypothese ist inaktiv. Die neu berechneten Gewichte unterscheiden sich vom Stand mit allen Bildern. Sie und sämtliche Prüfwerte stimmen exakt mit einem unabhängigen Training ohne diesen Beleg überein. Das temporäre Forschungsjournal und die Rohbilder bleiben außerhalb von GitHub. Archiviert werden die Herkunftsregeln und Prüfwerte. Der [lokale Zugang](VISION11AG.md) speichert ein eigenes Journal und baut bei jeder Abfrage aus den aktiven Einträgen neu auf.

## 3 · Rasterpläne

[Planleser](GRAPH11AG.md) · [erste Messung](evidence/pt11/perception11ag/legacy.json) · [zweite Festlegung](PT11AG_CONFIRM.md) · [zweite Messung](evidence/pt11/perception11ag/graphs.json) · [zusätzliche Übertragung](evidence/pt11/perception11ag/transfer.json)

Die erste Zeichenprüfung verfehlte mit **10/24** Schritten und vollständigen Wegen die Vorgabe. Der ursprüngliche Modus bleibt ausführbar. Nach Korrektur der Schrifterkennung gelangen auf einem vorab festgelegten zweiten Feld **48/48**. Ohne Pfeilspitzen, ohne Zweigzeichen und bei widersprüchlicher Beschriftung jeweils 16/16 Enthaltungen. Der erste Schritt war hier stets eindeutig.

In einem zusätzlichen [Versuch](../scripts/transfer11ag.py) liegt die Verzweigung unmittelbar am Start. Die Arme variieren in Länge und Zusammenführung, das Layout wird gespiegelt. 32/32 vollständige Knoten- und Kantenmengen einschließlich Bedingungen stimmen, beide Eingaben führen zu 64/64 richtigen ersten Schritten und Wegen. Ein deterministischer Leser erledigt die räumliche Arbeit anhand vorgegebener Farben und Zeichen. Das Netz lernt im Mischversuch die Auswahl des Zweigs.

## 4 · Zeitlich geordnete Beobachtung

[Versuch, Kontrollen und Grenzen](EVENTS11AG.md) · [Messdaten](evidence/pt11/perception11ag/events.json)

Auf je 64 künstlichen Szenen mit vier möglichen Abläufen und gleichen Endpunkten erreicht die Vorhersage des Folgeereignisses regulär 256/256, mit letztem Bild 64, rückwärts 128 und gemischt 62. Mittlerer Ortsfehler regulär 0,01254 Bildbreiten. Bei gleichmäßig verändertem Zeitmaß, Teilverdeckung und Kameraverschiebung jeweils 256/256. Die Farben, die sichtbare Referenzmarke und das Zeitfenster sind bekannt. Das Folgebild wird erst nach der Vorhersage erzeugt. Eine zeitliche Abhängigkeit in diesem Simulator belegt keine allgemeine Ursache.

## 5 · Wann lohnt sich Hilfe?

Pro Bildpaar werden beide Seiten mit klarem oder fehlendem Ortswort und mit voller oder stark reduzierter Auflösung geprüft. 240 Paare ergeben 1.920 Entscheidungen. Bei fehlendem Ortswort ist die Ausgangswahl links. Die gelernte Tabelle schätzt den durchschnittlichen Nutzen je Handlung nur auf den Kalibrierbildern. Sie sieht die Wortvollständigkeit und die verfügbare Breite. Die bezahlte Antwort verrät die gemeinte Seite oder liefert eine bessere Ansicht genau einer Region. Pro Versuch ist höchstens eine Hilfe zulässig. Der Folgewert ist ein Treffer abzüglich 0,08 je beanspruchter Hilfe.

| Strategie | Treffer | Gewonnen | Verloren | Klärungen | Bessere Ansichten | Mittlerer Nutzen |
|---|---:|---:|---:|---:|---:|---:|
| Ohne Hilfe | 851 | 0 | 0 | 0 | 0 | 0,4432 |
| Immer klären | 1.052 | 227 | 26 | 1.920 | 0 | 0,4679 |
| Immer bessere Ansicht | 1.246 | 467 | 72 | 0 | 1.920 | 0,5690 |
| Zufall | 1.048 | 238 | 41 | 634 | 705 | 0,4900 |
| Gelernte Wahl | 1.435 | 659 | 75 | 480 | 960 | 0,6874 |

Die Tabelle verzichtet bei vollständiger Frage und gutem Bild auf Hilfe. Bei gutem Bild und fehlendem Ortswort klärt sie die Frage. Bei niedriger Auflösung wählt sie die bessere Ansicht, auch wenn zugleich die Seite fehlt. Die Auflösung verrät in diesem Versuch sehr viel über den Fehler. Der gewählte Preis ist ein Versuchsparameter. Die Empfehlung gilt nur in diesem Aufgabenfeld.

### Später entstandene Wege für ältere Aufgaben

[Auswertung](../scripts/retention11ag.py) · [Summen und Einzeldifferenzen](evidence/pt11/perception11ag/summary.json)

Auf den acht Linien liefern die ursprüngliche Sprachwahl, die jüngste passende Aufnahme und der PT11AF-Leser bei den acht stabilen Aufgaben 5.658, 6.636 und 6.620 von 8.192 Treffern. Bei den vier revidierten Bedeutungen sind es 3.839, 3.231 und 3.845 von 4.096. Die jüngste Aufnahme liefert damit keine durchgehend beste Lösung.

In einer separaten Prüfung erhält jeder Arm dieselben 48 neuen Lehrerantworten je Aufgabe und dieselbe frühere Fehlerstatistik. Bei stabilen Aufgaben liegt die Grenze direkt nach ihrer Aufnahme. Bei Revisionen liegt sie bei Lektion 480, nach erneuter Lehre der früheren Bedeutung. Die alte Alternative sieht alle Wege bis dahin. Die offene Alternative darf auch später hinzugekommene Wege prüfen. Neue 128 Anwendungen pro Aufgabe dienen ausschließlich der Wertung. Die offene Auswahl benötigt mehr Rechenarbeit, bei gleich vielen Antworten.

| Aufgaben | Späteren Weg gewählt | Feste Menge | Offene Menge | Gewinn | Verlust | Nettodifferenz |
|---|---:|---:|---:|---:|---:|---:|
| Stabile Bedeutung | 8/64 | 6.747 | 6.627 | 88 | 208 | −120 |
| Revidierte Bedeutung | 28/32 | 3.546 | 3.621 | 316 | 241 | +75 |

Bei stabilen Zuordnungen verliert die offene Suche auf vier Linien, vier bleiben gleich. Bei Revisionen gewinnen fünf und verlieren drei. Spätere Experten können helfen, ein pauschales Umschalten wäre schädlich. Den Zugang offen lassen und die Entscheidung über einen Wechsel als eigene Kompetenz prüfen.

## 6 · Fachwechsel und geschützter Anschluss

[Vorab festgelegter Pilot](PT11AG_PILOT.md) · [Lehrblock](../scripts/mixed11ag.py) · [Messdaten](evidence/pt11/perception11ag/mixed.json) · [GitHub-Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/51144593358)

Je vier Linien beider PT11AF-Gruppen durchliefen den Schutzvergleich. Auf jeder wurden die 68 Aufgaben einschließlich früherer und neuer Bedeutungen mit je 128 Eingaben über vier Auswahlverfahren beantwortet. Eine private visuelle Lektion trägt absichtlich den gleichen Text wie eine Revision. Nach einer widersprüchlichen Lektion, Neustart und Widerruf ist die vorherige Projektion exakt wiederhergestellt. Kein Wechsel in 69.632 Anwendungen je Verfahren. Bei 24 seltenen und 551 davon abhängigen Wegen bleiben 768 und 17.632 Rohvorhersagen gleich. Je Linie 1.024 Kernprüfungen, 256 private Prüfungen und identische Elternstände. [Unabhängiger Neuaufbau aller acht Linien](https://github.com/Griggelor/VibeWeights/actions/runs/51144046240).

Danach erhielt eine erneut aufgebaute Linie (16521) acht Runden mit je 40 echten Fotos und 48 künstlichen Bewegungsfolgen. Vier zusätzliche Lektionen lehren je eine genaue Anweisung über den Kategorien. Sechs getrennte Köpfe entstehen in einem wiederherstellbaren [privaten Speicher](../src/vibeweights/school11ag.py). Das System gibt reine Texte weiterhin an den unveränderten Leser. Die Eingabeart und die genaue Frage steuern den Aufruf. Durch diese Trennung ist Erhalt beim Wechsel begünstigt. Die Prüfungen zeigen keine gemeinsame semantische Repräsentation.

Die 80 weiteren Fotos sind bislang unbenutzte Dateien aus der Prüfgruppe. Ihre Konten können schon in der ersten Fotoprüfung vorgekommen sein. Die 80 Bewegungsfolgen stammen aus 20 weiteren künstlichen Szenen. Auf diesen festen Prüfungen stieg die Fotoerkennung von 60 über 63, 66, 69, 70, 67, 70 auf 71 Treffer. Der Rückgang um drei Treffer entstand bei der weiteren Lehre im selben Fach. Beim Unterricht im jeweils anderen Fach und nach dem Neustart änderte sich keine bereits abgegebene Klassenwahl. Die Bewegungserkennung lag durchgängig bei 80/80. Am Ende stimmen die 8.704 Textanwendungen je Verfahren mit dem Ausgangszustand überein.

Die Aufgabe kombiniert die vorhergesagte Kategorie, eine von zwei entgegengesetzten Anweisungen pro Fach und einen von 16 neuen Rasterplänen. Jede Beobachtung wird mit beiden Anweisungen geprüft. „Rosen und Tulpen auf eins“ und die umgekehrte Anweisung sind als ganze Schlüssel gelernt. Ohne Anweisung gilt immer die erste, ohne Sensor werden alle Kategorien gleich gewichtet.

| Vollständig richtiger Weg | Gemeinsam | Ohne Anweisung | Ohne Sensor | Mit wahrer Kategorie |
|---|---:|---:|---:|---:|
| Foto | 154/160 | 80/160 | 96/160 | 160/160 |
| Künstliche Folge | 160/160 | 80/160 | 80/160 | 160/160 |

Von neun falsch benannten Blumen landen sechs dennoch in der passenden Zweiggruppe. Die sechs falschen Wege gehen auf drei Fotos zurück. Die 160 Antworten je Fach sind paarweise abhängig. Die vorher festgelegte Hürde für kombinierte Anwendung ist für beide Fächer erreicht. Es bleibt ein Pilot mit einem Schüler und vorgegebenem Ablauf. Keine automatische Verdichtung und keine Versetzung zu PT12.

## Wiederholung

Im Repository mit Python 3.12 und den [Medienabhängigkeiten](VISION11AG.md). Die erste und zweite Diagrammprüfung bleiben separat reproduzierbar. Die vier Teilnummern 0 bis 3 bauen je zwei Linien aus den Ausgangsdaten neu auf. Die letzte Anweisung vergleicht auch die wiederholte Fotoprüfung und das Mischresultat mit den archivierten Werten.

```bash
export PYTHONPATH=src:scripts PYTHONUTF8=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=2
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
python -m unittest discover -s tests -p 'test_*11*.py'
python tests/audit11ag.py
python scripts/graphs11ag.py --original
python scripts/graphs11ag.py
python scripts/transfer11ag.py
python scripts/events11ag.py
for i in 0 1 2 3; do python scripts/retention11ag.py --shard "$i"; done
python scripts/mixed11ag.py photos.tgz weights.pth
```

[GitHub-Prüfung](https://github.com/Griggelor/VibeWeights/actions/runs/51145320835) · [Ausgangspunkt PT11AF](PT11AF_RESULTS.md). Der physische Windows-Rechner mit Strix Halo wurde in dieser Runde nicht gemessen.
