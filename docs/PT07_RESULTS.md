# PT07 · Was nach einem Fachwechsel erhalten bleibt

[Vorabplan](PT06T_PLAN.md) · [Lernraten](evidence/pt07/rates.json) · [Gepaarter Vergleich](evidence/pt07/matched.json) · [Sitzungsfolge](evidence/pt07/retention.json) · [Wiederholung in #924](https://github.com/Griggelor/VibeWeights/actions/runs/50693940899)

## Isoliertes Netz

Das kleine Versuchsnetz hat einen gemeinsam trainierten Teil und je einen binären Kopf pro Fach. Zwei alte Fächer werden wiederholt, ein drittes wird vollständig ausgespart, ein neues kommt hinzu. Alle Varianten sehen pro unterrichtetem Fach 400 Darbietungen. Lange Blöcke, Zehnerblöcke und Mischung unterscheiden sich auch im zeitlichen Abstand zur letzten Darbietung.

Nach drei Kalibrierstarts ergab sich für die einheitliche Vergleichsrate der Faktor 0,9. Seine gesamte Gewichtsänderung liegt nahe an der selektiven Variante. Die beiden Lernverläufe bleiben unterschiedlich. Die Prüfung umfasst acht andere Startwerte mit je drei abhängigen Reihenfolgen und 96 Abschlussfällen je Fach. Die folgende Tabelle zeigt die Differenz der mittleren Genauigkeit in Prozentpunkten für 0,1/1 gegenüber 0,9/0,9.

| Unterricht | Neues Fach | Alt A | Alt B | Ausgespart |
|---|---:|---:|---:|---:|
| Lange Blöcke | −1,30 | +0,74 | +2,13 | +1,26 |
| Kurze Blöcke | −1,22 | +0,39 | +0,69 | +1,17 |
| Gemischt | −1,56 | +0,95 | +1,04 | +0,82 |

Mit langsamer gemeinsamer Schicht erreicht das neue Fach je nach Reihenfolge 93,3 bis 93,7 Prozent. Der Erwerb leidet im Vergleich zur kalibrierten Kontrolle, die alten Fächer profitieren im Mittel. Die einzelnen Starts streuen. Weder statistische Gleichwertigkeit noch ein zehnfach besserer Erhalt oder ein genereller Vorteil des Wechselunterrichts sind belegt. Ein unveränderter Kopf des ausgesparten Fachs schließt Vergessen über die gemeinsame Schicht nicht aus.

## Sitzung und Wiederherstellung

In [drei Unterrichtsfolgen](../scripts/trial_retention07.py) mit je 21 Operationen, sieben Wiederöffnungen und abschließender Wiederherstellung ergaben sich jeweils 54 korrekte Diagnosen und 18 erwartete Sperren bei 312 Aufrufen in der Abschlussprüfung. Der Bericht weist 18 Kontrollen zum ausgesparten Thema gesondert aus. Elf Widerrufe, drei abgelehnte veraltete Bestätigungen, sieben verworfene Vorschauen und eine abgelehnte überholte Sicherung pro Folge. Die Standkennung muss außerhalb der Sicherung aktuell aufbewahrt werden. Eine alte, in sich stimmige Kopie ist ohne Vergleichsstand nicht als veraltet erkennbar.

## Tatsächliche Populationsköpfe

[Protokoll](PT07_POPULATION.md) · [Einzeldaten](evidence/pt07/population07.json) · [Zusatzversuch im deutschen Kurs](evidence/pt07/classroom07.json)

48 Kopien aus drei Startwerten, zwei Reihenfolgen, zwei Unterrichtsarten und vier Ratenpaaren. Nach 360 Vortrainings- und 360 weiteren Lerngelegenheiten je Kopie zeigen die Aktivierungsköpfe folgendes Verhalten. Die Werte sind mittlere Genauigkeiten in Prozent. Das ausgelassene Fach teilt den Kopf mit den übrigen.

| Unterricht | Aktivierungsfaktor | Neu | Alt A | Alt B | Ausgespart |
|---|---:|---:|---:|---:|---:|
| Vorher | – | 53,33 | 71,67 | 62,92 | 60,42 |
| Block | 1 | 64,38 | 60,63 | 70,83 | 47,29 |
| Block | 0,1 | 59,38 | 68,96 | 68,96 | 57,71 |
| Wechsel | 1 | 68,96 | 52,92 | 89,79 | 41,46 |
| Wechsel | 0,1 | 60,00 | 68,75 | 68,75 | 57,50 |

Das ist ein harter Interferenzfall mit widersprüchlichen Grenzen ohne Fachkennung. Die Eingangssignale und Lernziele sind für Aktivierung und Einladung gleich. Bei gleicher Rate entstehen deshalb identische Resultate. Ein selektiver Schutz der Aktivierung hilft der weiterhin schnell lernenden Einladung hier nicht. In der separaten numerischen Kooperationsprobe gelingt der Wechsel von Beta zu Gamma nach fünf umgekehrten Rückmeldungen mit Faktor 1. Mit Faktor 0,1 bleibt Beta aktiv. Ohne abrufbare Einladungen verfehlen beide die Aufgabe. Die bestehenden Raten bleiben erhalten.

Zwei Linux-Läufe unterschieden sich bei sieben gerundeten Bewegungs- und Fehlerwerten um je 0,000001. [Der Vergleich](../scripts/compare_population07.py) lässt ausschließlich für diese zwei Arten von FP32-Diagnosen eine absolute Abweichung von 0,000002 zu. Entscheidungen, Treffer, Verlustquoten und alle übrigen Kennzahlen bleiben exakt. Die ursprünglichen Dateien bleiben in den [ersten](https://github.com/Griggelor/VibeWeights/actions/runs/50694409202) und [zweiten](https://github.com/Griggelor/VibeWeights/actions/runs/50694560302) Laufartefakten nachvollziehbar.

## Reproduktion

Im installierten Forschungszweig jeweils mit Python die Skripte [trial_rates07.py](../scripts/trial_rates07.py), [trial_matched07.py](../scripts/trial_matched07.py), [trial_retention07.py](../scripts/trial_retention07.py), [trial_population07.py](../scripts/trial_population07.py) und [trial_classroom07.py](../scripts/trial_classroom07.py) ausführen. Die beobachtete Dauer ist in Lernschritten definiert. Ein Nachweis über reale Monate oder in freier Konversation bleibt offen.

## Deutsche Partnerwahl nach wiederholten Wechseln

[Ergänzung vor dem Versuch](https://github.com/Griggelor/VibeWeights/commit/8f1fad7393524e4b8b4bbc3b3918dd3913489e9e) · [Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/50694842442)

Die vier bekannten PT06T-Frageformen behalten ihre Sensorposition. Die soziale Gegenprobe ermittelt für drei Themen aus je zwei Kontrollen und zwei Lehrfällen, welcher andere Partner die Antwort liefern kann. Das kostet einmalig 216 Textaufrufe. Die vier Kopien verwenden anschließend dieselben sechs Lehrfälle je achtmal. In jeder ungeraden Runde ist der andere Partner gefragt, in jeder geraden der ursprüngliche. Nur die beiden gerichteten Einladungsköpfe je geübtem Thema werden mit diesen zuvor ermittelten Zielen aktualisiert. Der Versuch läuft auf separaten Journalen und schreibt keine Pauschalrate in den Benutzerdialog.

| Einladungsrate | Runde 1 | Runde 2 | Runde 4 | Runde 8 |
|---|---:|---:|---:|---:|
| 0,2 | 16/16 | 16/16 | 16/16 | 16/16 |
| 0,02 | 4/16 | 16/16 | 16/16 | 16/16 |

Beide Unterrichtsfolgen ergeben dieselben Werte. Die erste Runde prüft die Umstellung, die späteren Messpunkte prüfen die Rückkehr. Bei langsamer Rate bleiben in Runde 1 nur die vier unangetasteten Spielzeugfragen richtig. Dass die ursprünglichen Antworten später stimmen, belegt keinen erfolgreichen zwischenzeitlichen Wechsel. In den ersten beiden Messfenstern ist die tatsächliche Abfolge beider Verfahren identisch. Erst danach unterscheiden sich Themenblöcke und Fachwechsel. Jede Prüfung erfolgt nach Schließen und Wiederöffnen. Eigenaktivierung, Rezeption und nicht adressierte Einladungen blieben erhalten. **Entscheidung** – Die funktionierende Einladungsrate bleibt bestehen. Einen langsamen gemeinsamen Teil erst nach eigenem Erhaltstest pro Fach erwägen.
