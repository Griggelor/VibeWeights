# PT11JG · Spezialisten aus beobachteten Verwechslungen

[Vorabplan](PT11JG_PLAN.md) · [Lernregel](../src/vibeweights/experts11jg.py) · [Einsatz](../src/vibeweights/portable11jg.py) · [Versuchsablauf](../scripts/experts11jg.py) · [Tests](../tests/test_experts11jg.py) · [UCI](evidence/pt11/judge11jc/jg.json) · [MNIST](evidence/pt11/judge11jc/jg_mnist.json) · [Summen](evidence/pt11/judge11jc/report_jg.py) · [Nachrechnung](evidence/pt11/judge11jc/verify_jg.py)

**Die gelernten Dreier erfüllen das Hauptkriterium auf keinem Datensatz.** Auf MNIST erzielen gelernte Paare 45 Treffer mehr als die Dreier und 80 mehr als feste Paare. Auf UCI liegen die festen Paare vorn. Die gelernten Dreier helfen nach dem Weiterlernen in allen acht Schulen gegenüber dem eigenen Kopf. Gegenüber festen Paaren korrigieren sie acht zusätzliche Fehler und verderben 19 zusätzliche richtige Antworten. Die Kopienkontrolle erhält die ursprünglichen Gewichte exakt.

## JG.1–6 · Woher die Aufgabe kommt

Die 697 UCI-Prüfbilder aus JA sind bekanntes Entwicklungsmaterial. Acht Schulen 27800–27807 wiederholen dieselbe Prüfung mit verschiedenem Unterricht. Die summierten 5.576 Antworten sind abhängige Beobachtungen. Pro Schule und Ziffer 83 verschiedene Unterrichtsbilder aus den ersten 1.100. Kein identisches Bild innerhalb der gezogenen Schule oder in ihrer Prüfung. Keine Garantie getrennter Schreiber.

Der lokale Kopf lernt mit drei Bildern je Ziffer. Auf den nächsten 20 je Klasse irrt er insgesamt 298 Mal bei 1.600 Anwendungen. Die Zählung verbindet Verwechslungen in beiden Richtungen. Für jede Ziffer gibt der Empfänger den zwei häufigsten Gegenklassen gemeinsam das negative Ziel. Bei Gleichstand erhält die kleinere Ziffer Vorrang. Zehn der 160 gewählten Beziehungen beruhen auf einer Ergänzung ohne beobachteten Fehler. Für die gelernten Paare ist es eine von 80. Die Rollen der Klassen und die Größe der Aufgaben sind vorgegeben.

Die feste Paarregel wählt den zyklischen Nachfolger, die feste Dreierregel die beiden Nachfolger. Die allgemeine Regel kombiniert alle neun Alternativen. Alle verwenden zehn Zeilen. Die zusätzliche große Kontrolle nutzt 45 Paarzeilen. Anders als in JA entscheidet auch hier zunächst der lokale Kopf, welche zwei Ziffern in Frage kommen. Der Versuch ist kein direkter Vergleich mit dem vollständigen JA-Turnier.

## JG.7–11 · Unterricht, Kosten und Entscheidung

Alle Köpfe verwenden Ridge mit mittlerer quadratischer Energie der zentrierten Beispiele als Regularisierung. Lokale Ziele sind Indikatoren der zehn Ziffern. Eine Geberzeile lernt mit 24 positiven und 24 negativen Bildern, bei Dreiern je zwölf pro Gegenklasse. Übrige Plätze gehen in Ziffernfolge an die ersten Alternativen. Die Geber besitzen getrennte Unterrichtsmengen. Ein verwandter dritter Geber teilt 18 der 24 Bilder jeder Klasse mit dem ersten und hat sechs zusätzliche. Eine exakte Kopie wird separat geprüft.

Der Empfänger sieht die angeforderten Aufgaben und die affinen Zeilen, keine Herkunft und keine Geberbilder. Pro Aufgabe werden gleiche Zeilen einmal gezählt, alle übrigen addiert. Das Vorzeichen bestimmt die Stimme, Null fällt der positiven Klasse zu. Die erste lokale Ziffer bleibt Sieger, solange keine Mehrheit der zuständigen Zeilen die zweite wählt. Die tatsächliche Implementierung berechnet alle Skalarprodukte und zählt dann nur zuständige Stimmen. Weniger gezählte Stimmen belegen keine Beschleunigung.

Der lokale Kopf lernt zunächst aus 230 eigenen Bildern, anschließend aus 290. Vor der zweiten Schätzung stehen die 60 zusätzlichen Eingaben und Entscheidungen je Schule fest. Der Hauptkandidat erreicht dort 448 von 480 Treffern gegenüber 453 der festen Paare. Die Rückmeldung enthält die richtige Klasse. Nur der lokale Kopf ändert sich, alle aus frühen Fehlern gewählten Aufgaben bleiben bestehen.

| UCI je Schule | Aufgaben je Geber | Auftrag + Antwort je Eingang | Zwei Eingänge | Drei Eingänge | Einsatz |
|---|---:|---:|---:|---:|---:|
| Lokal | 0 | 0 | 0 | 0 | 2.640 |
| Alle kleinen Wege | 10 | 70 + 2.670 | 5.480 | 8.220 | 5.270 |
| Alle Paare | 45 | 175 + 11.875 | 24.100 | 36.150 | 14.475 |

Bytes inklusive Kopf, Aufgabenmasken und Prüfsumme. Die Zeilen einschließlich Achsenabschnitt werden mit Faktor 10⁷ gerundet und als vorzeichenbehaftete 32-Bit-Zahlen verschickt. Zehn bzw. 45 Aufgaben kosten 480 bzw. 2.160 Bildverwendungen je trainiertem Geber. Eine Kopie kostet den vollen Versand und keinen zusätzlichen Fit. Der isolierte Einsatz benötigt nur das fertige Modell. Für späteren Widerruf werden die eingegangenen Pakete separat vorgehalten. Laufzeitumgebung, Steuerung des Prüfprozesses und lokale Lerndaten sind im Übertragungsbudget nicht enthalten.

## JG.12–16 · Wirkung und Widerruf auf UCI

| Richtige Ziffern von 5.576 | Zwei vorher | Zwei danach | Verwandter Dritter danach | Kopie ungeprüft danach |
|---|---:|---:|---:|---:|
| Lokal | 4.875 | 4.923 | 4.923 | 4.923 |
| Gelernte Dreier | 4.951 | 4.988 | 4.984 | 4.983 |
| Feste Paare | 4.957 | 4.999 | 5.000 | 4.995 |
| Feste Dreier | 4.946 | 4.979 | 4.980 | 4.975 |
| Gelernte Paare | 4.936 | 4.977 | 4.975 | 4.973 |
| Allgemeine Zeilen | 4.904 | 4.962 | 4.952 | 4.957 |
| Alle 45 Paare | 5.079 | 5.101 | 5.101 | 5.096 |

Eine erkannte Kopie ergibt für alle Wege dieselben Köpfe wie zwei Eingänge. Nach dem Weiterlernen gewinnen die gelernten Dreier gegen feste Paare vier Schulen, verlieren drei und erreichen einmal Gleichstand. Mit verwandtem Geber steht es vier zu vier. Der geforderte Gesamtsieg gelingt damit in keiner der drei Lagen. Der größere Vergleich gewinnt mit zwei Gebern in allen acht Schulen gegen den Kandidaten.

Von 653 lokalen Fehlern wiederholen 345 eine früher beobachtete Verwechslung. Bei 338 liegt die richtige Ziffer außerhalb der ersten beiden. Von 315 erreichbaren Fehlern fehlt 171 die Zuständigkeit, bei 45 gelingt die Korrektur trotz Zuständigkeit nicht und 99 werden korrigiert. Dazu kommen 34 verlorene Treffer. Der Kandidat greift bei 2.161 Fällen mit 3.417 Stimmen ein, darunter 92 Gleichstände. Bei festen Paaren sind es 1.376 Einsätze, 91 Korrekturen und 15 Verluste. Trotz 113 zusätzlicher richtiger Antworten gegenüber dem Kandidaten bleiben auch mit allen 45 Paaren 69 erreichbare Fehler unkorrigiert. Der vollständige Kandidat mit zwei Gebern macht für die Ziffern 0 bis 9 der Reihe nach 8, 111, 56, 88, 45, 13, 6, 30, 137 und 94 Fehler.

Die ersten beiden Dreier-Geber stimmen bei 50.145 von 55.760 Vorzeichen überein. Beim ersten und dem verwandten Geber sind es 53.840. Diese Diagnose umfasst auch unzuständige Zeilen. Alle 240 Zeilen der drei Geber bleiben verschieden. Die dritte Quelle erhöht die Verluste von 34 auf 38. Nach Entzug des ersten Eingangs erreichen die verbleibenden beiden 4.990 Treffer. Bei einer Kopie als drittem Eingang verbleiben nach Einzelentzug 4.988 und nach Entfernung der gesamten Kopiengruppe 4.981 Treffer. Vollständiger Entzug führt in allen Fällen zum lokalen Kopf zurück. Die Gruppe umfasst bytegleiche Übertragungen. Verwandte Gewichte werden nicht mitentfernt.

## JG.12–16 · Übertragung auf MNIST

Der [MNIST-Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/52980032751/job/164036658412) verwendet die unveränderten Regeln auf 196 Eingängen. Die Schulen 27808–27815 ziehen aus dem offiziellen Trainingsbestand ab Index 1.000 je Ziffer. Die Testpositionen 700 bis 799 je Ziffer liegen außerhalb der anderen Panels dieser Runde. Die historische AV-Nutzung bleibt zu berücksichtigen. Es sind acht Unterrichtsteilungen mit denselben 1.000 Prüfbildern. Die anfänglichen 683 Fehler in 1.600 Anwendungen liefern für alle 160 Dreierbeziehungen mindestens eine beobachtete Verwechslung.

| Richtige Ziffern von 8.000 | Zwei vorher | Zwei danach | Verwandter Dritter danach | Kopie ungeprüft danach |
|---|---:|---:|---:|---:|
| Lokal | 6.732 | 6.819 | 6.819 | 6.819 |
| Gelernte Dreier | 6.848 | 6.906 | 6.887 | 6.891 |
| Feste Paare | 6.784 | 6.871 | 6.876 | 6.877 |
| Feste Dreier | 6.788 | 6.874 | 6.866 | 6.853 |
| Gelernte Paare | 6.902 | 6.951 | 6.945 | 6.944 |
| Allgemeine Zeilen | 6.852 | 6.904 | 6.894 | 6.903 |
| Alle 45 Paare | 7.097 | 7.138 | 7.135 | 7.131 |

Gegen feste Paare gewinnt der Hauptkandidat fünf Schulen, verliert zwei und erreicht einmal Gleichstand. Gegen gelernte Paare verliert er sechs Schulen und gewinnt zwei. Dasselbe Verhältnis gilt mit drittem verwandtem Geber sowie bei einer erkannten Kopie. Damit scheitert der geforderte Gesamtsieg in allen drei Lagen. Die Paarwahl aus eigenen Verwechslungen allein gewinnt bei zwei Gebern sechs Schulen gegen feste Paare, verliert eine und erreicht einen Gleichstand. Auf UCI ergab derselbe Vergleich vier Siege, vier Niederlagen und 22 Treffer weniger. Die Spitzenposition der gelernten Paare auf MNIST ist ein Befund aus den Kontrollen.

**Die zusätzlichen Eingriffe der Dreier kosten Treffer.** Von 1.181 lokalen Fehlern wiederholen 1.017 eine frühere Verwechslung. Bei 604 fehlt die richtige Ziffer in den lokalen Spitzenplätzen. Von den übrigen 577 Fehlern erreichen die Dreier 307, die gelernten Paare 212. Die Dreier korrigieren 185 und verlieren 98 richtige Antworten, die Paare korrigieren 177 und verlieren 45. Damit stehen acht zusätzlichen Korrekturen 53 zusätzliche Verluste gegenüber. Bei den Dreiern enden 386 der 3.669 Einsätze unentschieden. Für die Ziffern 0 bis 9 bleiben 39, 33, 192, 170, 83, 180, 24, 51, 106 und 216 Fehler.

Mit dem unabhängigen zweiten Geber stimmen 66.932 von 80.000 Dreier-Vorzeichen überein, mit dem verwandten Geber 75.303. Dieser dritte Eingang kostet 19 Treffer, sein Erhalt nach Entzug des ersten führt zu 6.897 Treffern. Eine erkannte Kopie erhält alle Gewichte. Der Einzelentzug des ersten Eingangs lässt die Kopie wirksam und erhält 6.906 Treffer, der gemeinsame Entzug beider senkt sie auf 6.870. Vollständiger Entzug stellt in jeder Lage den eigenen Kopf mit 6.819 Treffern wieder her.

Für zehn Aufgaben kosten Auftrag und Antwort zusammen 8.020 Bytes je Eingang, also 16.040 bzw. 24.060 Bytes bei zwei oder drei Eingängen. Die 45 Aufgaben kosten 71.620 bzw. 107.430 Bytes. Die Einsatzgrößen betragen 7.920 Bytes lokal, 15.830 mit zehn und 43.515 mit 45 Aufgaben. Der höhere Aufwand der großen Kontrolle bleibt getrennt.

## JG.17–18 · Nachweise und Grenzen

Pro Schule startet ein neuer Python-Prozess mit dem Einsatzmodul und den unbeschrifteten Prüfbildern. Die 976 Prüfungen je Datensatz umfassen auch wiederholte Zustände nach Entzug. Die unabhängige Rechnung löst das System im Merkmalsraum, erstellt eigene Aufträge und rekonstruiert jedes Gewichtspaket, beide lokalen Plätze, Zahl zuständiger Zeilen, Gegenstimmen und Entscheidung. Die Messdaten enthalten Prüfsummen der Routen und Gewichte, keine Bilder. Eine Prüfsumme schützt hier gegen versehentliche Änderungen und bestätigt keine Herkunft.

Im Projektstamm mit Python 3.12.16, NumPy 2.3.5 und dem gebundenen UCI-Datenbestand aus scikit-learn nachbauen.

```bash
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
p=docs/evidence/pt11/judge11jc
python -B -W error -m unittest test_experts11jg test_orient11ja test_ink11iy
python -B -W error scripts/experts11jg.py > /tmp/jg.json
cmp /tmp/jg.json "$p/jg.json"
python -B -W error "$p/verify_jg.py" /tmp/jg.json
```

Die elf neuen Tests und 13 benachbarte Tests bestehen ohne Auslassungen in 0,415 Sekunden. Darunter sind falsche Aufträge und Paketgrößen, Überlauf, veränderte Belege, vollständige und partielle Kopien sowie ein isolierter Fall, bei dem eine doppelte Stimme das Ergebnis umkehrt. Zwei UCI-Läufe in 8,717 und 10,559 Sekunden, 349.169 identische Bytes. Nachrechnung 11,393 Sekunden. Keine Warnung oder Zeitüberschreitung in diesen Läufen.

Der MNIST-Lauf benötigte 3,255 Sekunden, die unabhängige Gegenrechnung 6,530 Sekunden. Das Auswertungsskript liefert bei zwei getrennten Aufrufen identische Summen. In allen 48 Kombinationen aus Datensatz, Weg und Geberlage stimmen Fehlerbilanz und Schulzahlen. Gegenproben mit abweichender Prüfsumme, verändertem Trefferstand und manipulierter Kopienentscheidung werden abgewiesen. Für die Summen beider archivierten Messungen genügt der erste Befehl. Die drei weiteren benötigen das gebundene AV-Archiv im Projektstamm.

```bash
python -B -I -S -W error "$p/report_jg.py"
python -B -W error scripts/experts11jg.py digits.npz > /tmp/jg_mnist.json
cmp /tmp/jg_mnist.json "$p/jg_mnist.json"
python -B -I -W error "$p/verify_jg.py" /tmp/jg_mnist.json digits.npz
```

**Nächster Versuch.** Die auf MNIST führenden gelernten Paare vorab als Kandidaten festlegen und auf unabhängigen Bildern gegen feste Paare bestätigen. Unter derselben Zeilengrenze prüfen, ob der Empfänger aus späteren eigenen Anwendungen die Häufigkeit schädlicher Eingriffe je Aufgabe schätzen und dafür die lokale Erstwahl schützen kann. Die obere Grenze der lokalen Vorauswahl getrennt messen. Kein Einsatz in der aktiven Population und kein Nachweis für menschliche Sprache.
