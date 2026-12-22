# PT11AK · Unterricht, Quellen und Reproduktion

23. Dezember 2026 · [Messplan](PT11AK_PLAN.md) · [Ergebnisse](PT11AK_RESULTS.md) · [Rohzahlen](evidence/pt11/roles11ak/) · [Lokaler Foto- und Filmleser aus PT11AJ](VIDEO11AJ.md)

## Was der Schüler zu sehen bekommt

- [CIFAR-10](https://www.cs.toronto.edu/~kriz/cifar.html), Alex Krizhevsky, Vinod Nair und Geoffrey Hinton. Das erste binäre Lehrpaket liefert je 64 Unterrichts- und 24 Kalibrierbilder von Flugzeug, Auto, Vogel, Katze, Hirsch und Schiff. Je 32 weitere Bilder kommen aus dem offiziellen Testpaket. Eindeutigkeit über den SHA-256 der Bildbytes. Das schließt ähnliche Bilder und Überschneidungen mit der Vorbildung des eingefrorenen [ResNet-18](../scripts/photo11ag.py) nicht aus. Die Auflösung beträgt 32 × 32. Der gelernte Projektor im Schüler erhält 512 feste Merkmale.
- [UCI HAR](https://archive.ics.uci.edu/dataset/240/human+activity+recognition+using+smartphones), Reyes-Ortiz und Kollegen, [DOI 10.24432/C54S4K](https://doi.org/10.24432/C54S4K), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Aus den vorverarbeiteten 128er-Fenstern werden eigene Zeit- und Frequenzmerkmale abgeleitet. Fächer sind Gesamtbeschleunigung und Drehrate. Die Klassen sind Gehen, Treppe aufwärts, Treppe abwärts, Sitzen, Stehen und Liegen. Keine Person erscheint in zwei Fächern oder zwei Hauptgruppen. Die sortierten offiziellen 21 Lehrpersonen teilen sich in 8 und 8 für den Unterricht sowie 2 und 3 für die Kalibrierung. Die übrigen 9 Personen teilen sich in 4 und 5 für die Prüfung. Pro Klasse gelten dieselben Anzahlen wie bei Fotos. Die Auswahl ist gleichmäßig über die verfügbaren Zeilen verteilt. Fenster derselben Person können sich überschneiden. Das gilt auch innerhalb der Kalibrierung zwischen Fortschrittsmessung und Beziehungsunterricht.
- [LeRobot SO-101](https://huggingface.co/datasets/lerobot/svla_so101_pickplace/tree/f641879e22172be7e8161d5e6c1503c2d2feb657). Feste Revision und Prüfsummen für zwei Filme und die Messtabelle im [Greiferversuch](../scripts/grip11ak.py). 11.939 Zeilen, zwei Ansichten bei 30 Bildern pro Sekunde. Eine Montage und 50 Episoden. [MOT16 und EPFL IXMAS](VIDEO11AJ.md) wie zuvor nur zur getrennten Forschung an Verdeckung und Rückfragen. Keine neuen Prüfpersonen für diese beiden Bestandstests.

Die [Aufbereitung](../scripts/material11ak.py) prüft die Archive und schreibt nur einen Fingerabdruck der verwendeten Quellen in den Kursbericht. Medien, personenbezogene Aufnahmen, vortrainierte Gewichte und Schülerstände sind kein Bestandteil dieses Commits. Für eigene Wiederholungen gelten die jeweiligen Quellenbedingungen.

## Unterricht und Schutz

Drei Fächer mit je 384 Beispielen. In jeder der ersten 64 Runden kommen pro Fach sechs weitere Belege hinzu. Je acht Adam-Schritte greifen auf maximal 64 verschiedene schon gesehene Beispiele zurück. In den letzten 32 Runden üben nur Foto und Drehrate aus ihrem bisherigen Vorrat. Das ergibt 256 Fachblöcke einschließlich 64 Wiederholungsblöcken und 2.048 Updates pro Variante und Linie. Der [Schüler](../src/vibeweights/course11ak.py) erweitert die Bank von PT11AJ. Je Zeile bleiben 512 Eingänge, ein Bias und elf Ausgangsgewichte. Beim Lernen konkurrieren alle elf Ausgänge, für die Messung werden die ersten sechs auf Summe eins normiert.

| Variante | Zuordnung | Lernbare Parameter |
|---|---|---:|
| privat | 32 Zeilen je Fach | 50.304 |
| gemeinsam | alle Fächer nutzen alle 96 Zeilen | 50.304 |
| Fehler | anfangs 16 je Fach, alle vier Runden drei für den höchsten verbleibenden Fehler | 50.304 |
| Lerngewinn | wie Fehler, aber zugunsten der größten gemessenen Abnahme | 50.304 |
| offen | Zuteilung nach Gewinn mit doppelter Reserve | 75.456 |

Für die Zuteilung zählen die summierten Kreuzentropien nach dem Üben bzw. die Differenzen vor und nach dem Üben an je 48 Kalibrierbeispielen. Auch bei stagnierendem Ertrag wird die Reserve verteilt. Das prüft die Verteilung eines Budgets. Eine eigenständige Entscheidung über seine Größe bleibt offen. Die Anzahl aktiver Zeilen über alle im Training präsentierten Beispiele ist ein Maß des Rechenaufwands. Sie enthält weder Merkmalsgewinnung und Prüfung noch Speicher für Optimierer, Quellbelege und Beziehungsleser. Der offene Vergleich hat im Experiment eine endliche Reserve. Die Tests setzen keine allgemeine Kapazitätsgrenze.

Die [Ausführung](../scripts/course11ak.py) lädt die geschützten Vorläufer und hängt den Schüler im privaten Namensraum ein. Text bleibt beim bisherigen Leser. Der neue Schüler startet für die Wahrnehmungsaufgaben mit eigenen Gewichten. Zwei Speicherzyklen der Bank bei fortbestehendem Unterrichtsplan und der Lauf ohne Speicherzyklus müssen exakt übereinstimmen. Der Entzug betrifft sämtliche zur ersten Beschleunigungsquelle gehörenden Fenster derselben Person und Tätigkeit. Zweiter Aufbau aus einem physisch gefilterten und neu indizierten Datensatz. Beide Zustände müssen vor und nach der Pause identisch sein. Das ist vollständiges Neulernen aus den verbliebenen Belegen. Ein laufender Prozess mit gelöschten Einzelgewichten wurde nicht demonstriert.

## Beziehungen statt bloßer Klassennamen

Die [Lehrertabellen](../src/vibeweights/roles11ak.py) geben jedem Fach eine eigene Rangfolge und Gruppierung. Das sind gesetzte Unterrichtsaufgaben. Eine naturgegebene Rangfolge von Tieren und Bewegungen wird nicht unterstellt. Der Schüler erhält zwei Verteilungen über die erkannten Klassen sowie die Antwort auf das Lehrpaar. Die Aufgabe liefert dem Anpassungsverfahren keinen Operatornamen. Die Gruppierung der Prüfaufteilung verwendet Klassenpaare auf Lehrerseite.

Je 128 Paarbelege Foto → Beschleunigung dienen zur Wahl unter drei Verfahren durch Validierung in drei Teilen. Alle Wiederholungen eines Paars bleiben im selben Teil. Die symmetrische Darstellung verwendet Summe, Absolutdifferenz und Produkt. Die gerichtete Darstellung lernt getrennte Gewichte für beide Seiten. Die dritte Möglichkeit schätzt je ein verborgenes Merkmal links und rechts aus den Daten. Eine Singulärwertzerlegung schlägt den Anfang vor, zehn wechselnde Anpassungen lernen die Faktoren. Die Methodenfamilien sind vorgegeben, ihre Merkmale und Auswahl werden gelernt. Weitere Verfahren können den Vergleich ergänzen.

Bei Beschleunigung → Drehrate wandert das gemeinsame Fach nach links. Übertragen werden bei der gerichteten Form die früheren rechten Gewichte mit umgekehrtem Vorzeichen, beim Faktor das rechte Merkmal und bei der symmetrischen Form die Gewichte beiderseits. Das Vorzeichen ist eine Entwurfsannahme. Die Kontrollgruppe benutzt die gleiche ausgewählte Methode ohne diese Startwerte. Sie profitiert weiterhin von der Methodenwahl. Die festen Methoden starten jeweils direkt im Zielfach. Der Rollentausch vertauscht nur die beiden Prüfvektoren bei unverändertem Soll. Er kann die symmetrische Form konstruktionsbedingt nicht beeinflussen.

Der Lehrer zieht aus den übrigen 16 Kalibrierbeispielen je Klasse. Je Fachpaar stehen 24 von 36 Kombinationen für den Unterricht bereit. Im Zielfach stammen die 256 Prüfziehungen ausschließlich von den zwölf übrigen Kombinationen und zuvor unbenutzten Prüfpersonen. Belege wiederholen sich. Bei jedem Budget wird der Leser auf dem bisherigen Präfix angepasst. Der erste Erfolg wird rückblickend aus der Kurve bestimmt. Die Prüfung steuert keine Auswahl. Die zweite Spalte jeder Kurve misst den eingefrorenen Leser nach der Pause. Die dritte verwendet nach Entzug den vollständig neu aufgebauten Schüler und Leser beim selben Budget. Bei den idealen Klassen gibt es nur die erste Spalte.

## Ausführung

Vollständiges Repository und Python 3.12. Die verlinkten Arbeitsabläufe enthalten Paketversionen, externe Downloads und Befehle. Für den MOT16-Versuch wegen OpenCV eine eigene Umgebung verwenden. Die CPU-Messungen stammen aus GitHub Actions. Das Windows-Zielgerät ist hier nicht vermessen.

| Ablauf | Programm |
|---|---|
| [Material](../.github/workflows/pt11ak-inputs.yml) und [Roboterformate](../.github/workflows/pt11ak-formats.yml) | Formate und Prüfsummen |
| [Unterricht](../.github/workflows/pt11ak-course.yml) | `python scripts/course11ak.py pictures.tgz sensors.zip weights.pth` |
| [Greifer](../.github/workflows/pt11ak-grip.yml) | `python scripts/grip11ak.py` mit states.parquet, side.mp4 und up.mp4 |
| [Spuren](../.github/workflows/pt11ak-track.yml) | `python scripts/track11ak.py mot.zip` |
| [Kameras und Rückfragen](../.github/workflows/pt11ak-ask.yml) | `python scripts/questions11ak.py views.zip` |
| [Traumsuche](../.github/workflows/pt11ak-rebuild.yml) | `python scripts/rebuild11ak.py 0` bis Teilgruppe 3 |
| [Zusammenhang der Beispiele](../.github/workflows/pt11ak-connect.yml) und [Lehrerkontrolle](../.github/workflows/pt11ak-oracle.yml) | `connect11ak.py` und `oracle11ak.py` mit den drei Kursargumenten |
| [Tests und Nachrechnung](../.github/workflows/pt11ak-check.yml) | `python -m unittest discover -s tests -p 'test_*11*.py'` und `python tests/audit11ak.py` |

Für die Nachrechnung reichen die archivierten Zahlen. Die Zeilen mit Präfix PT11AK enthalten je einen JSON-Datensatz. COURSE und SWITCH werden je Startwert abgelegt, GRIP und VIEW einzeln. ROLE, ASK, CONNECT, ORACLE und TRACK sind je eine Liste in Ausgabereihenfolge. Der [Prüfer](../tests/audit11ak.py) vergleicht auch die Teilversuche mit dem Hauptlauf. Mit `--write` wird die lokale Zusammenfassung bewusst neu erstellt.
