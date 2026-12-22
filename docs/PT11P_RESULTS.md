# PT11P · Eigener Unterricht, neue Wirkungen und Rückkehr zu früheren Fähigkeiten

22. Dezember 2026 · [Vorabplan](PT11P_PLAN.md) · [Roadmap](ACTIVE_ROADMAP.md) · [Journal](DEVELOPMENT_LOG.md) · [Vorstufe PT11O](PT11O_RESULTS.md)

**Die Lernenden können sich in kontrollierten Gegenwelten selbst Aufgaben stellen, die spätere Vorhersagen verbessern.** In den zwei neuen Welten gelangen mit sechs eigenen Fragen 3.215 von 4.096 Prüfpaaren. Zufällige Fragen erreichten 2.025, gezielt ausgewählte externe Fragen 3.202. Der Vergleich mit den externen Fragen wechselte zwischen den beiden Gruppen die Richtung.

Eine eigene Vorauswahl früherer Programme half auch bei verdeckten Fachwechseln. Die Erkennung einer tatsächlichen Rückkehr ist jedoch fehleranfällig. Die bisherige Population blieb unverändert. Die Versuche betreffen private Programme und deren Auswahl neben den neuronalen Köpfen. Die neuronalen Gewichte wurden in dieser Runde nicht verändert.

## 1 · Aufbau, Herkunft und Prüfungen

Der [Host](../scripts/lineage11p.py) stellt die Endstände 1801–1816 und 1821–1836 aus PT11O anhand ihrer Quittungen wieder her. Sie werden in derselben Reihenfolge mit 1901–1916 und 1921–1936 verbunden. Beide Gruppen teilen 16 frühere PT11N-Eltern. Die Zahl der Fälle misst Leistung innerhalb dieser Stichproben. Weder die Aufgaben noch alle 32 Eltern sind unabhängige Replikationen. Ein Vorabvergleich braucht in jeder Gruppe einen positiven Saldo und mindestens neun Startsiege unter 16.

Die [Lehrumgebung](../scripts/tasks11p.py) stellt zu jedem Schritt vier Angaben bereit. Quelle und Ziel benennen zwei verschiedene Speicherplätze. Die Schwelle entscheidet über die Wirkung, das Tätigkeitswort über das Vorzeichen der Menge. Die Wortbedeutungen stammen aus früheren Beobachtungen. Als Antworten gibt es nur das Endurteil über das letzte Ziel und die Wahrheit der ersten Bedingung. Die Zwischenwerte und die Weltkennung erhält der Lernende nicht.

| Welt | Änderung bei erreichter Schwelle | Lesen früherer Werte |
|---|---|---|
| Classic | Vorzeichen mal Menge | Jeweils der letzte Eintrag |
| Plus | Vorzeichen mal Menge plus Abstand der Quelle über der Schwelle | Vorletzter Eintrag der Quelle, letzter des Ziels |
| Scale | Vorzeichen mal Menge mal Abstand der Quelle über der Schwelle | Letzter Eintrag der Quelle, vorletzter des Ziels |

Bei fehlender Vorgeschichte gilt der Anfangswert. Jeder Schritt schreibt, auch bei inaktiver Bedingung. Dann wird der gelesene Zielwert geschrieben. Beispielsweise steht B anfangs auf 10 und wird zuletzt auf 14, dann auf 8 gesetzt. Als Quelle liefert B im nächsten Schritt in Plus den Wert 14 und in Classic den Wert 8. Bei einer Schwelle von 12 fällt die Entscheidung unterschiedlich aus.

Je Kurs und Welt gibt es 32 Einzelbeispiele und acht einfache Ketten. Die Fragen verwenden drei Namen, Anfangswerte von 10 bis 22 und in diesem Versuch bis zu sechs Schritte. Nach Abschluss der Wahl folgen je 64 frische Einzelereignisse und komplexe Fälle mit vier Namen, Anfangswerten von 55 bis 67 und bei den komplexen Fällen sieben bis neun Schritten. Die vier Kombinationen der beiden Antworten sind ausgeglichen. In je 32 weiteren Paaren je Typ wird nur das erste Verb durch eines mit umgekehrter Wirkung ersetzt. Die erste Bedingung ist erfüllt. Beide Endurteile müssen stimmen, wenn das Urteil wechseln muss und ebenso, wenn es gleich bleiben muss.

Beide deutschen Satzformen wurden für alle 12.288 regulären Fälle auf dieselben Eingaben zurückgeführt. Der neue Leser normalisiert auch die Form „flirnt Süd um 3, sobald Nord mindestens 58 hat.“ Ein unbekanntes Verb, fehlende Wortbelege und eine ungültige Aussage wurden je Kurs und Welt zurückgewiesen. Das ist eine programmierte Sprachhilfe. Die Erzeugung eigener Fragen arbeitet mit strukturierten Ereignissen. Der Parser wurde auf Gleichheit der eingelesenen Strukturen geprüft, die Berechnung fand anschließend auf den strukturierten Eingaben statt. Freier Spracherwerb ist offen.

## 2 · Eigene Fragen und der Beitrag neuer Programme

[Versuch](../scripts/trial_inquiry11p.py) · [Erzeugung und Auswahl](../src/vibeweights/inquiry11p.py) · [Hypothesen](../src/vibeweights/worlds11p.py) · [Daten](evidence/pt11/inquiry11p.json)

Die Lernenden prüfen bei Widerspruch in den ersten 32 Einzelbeispielen 7.260 Kombinationen aus archivierten Teilprogrammen. Jetzt dürfen auf beiden Seiten einer Operation bereits zusammengesetzte Ausdrücke stehen. Als Bausteine dienen in diesem Lauf die fünf Rohwerte und die erste Generation. Der alte Ausdruck bleibt neben bis zu drei neuen Erklärungen verfügbar. Die Suchreihenfolge bevorzugt bei gleicher Passung kürzere Ausdrücke. Der Host bietet Addition, Subtraktion, Multiplikation, Prüfung der Bedingung und Addition einer Änderung zum Zielwert an.

Die beiden Argumente können frühere Einträge unabhängig voneinander lesen. Aus Zugriffstiefen von eins bis drei entstehen neben den 28 bisherigen Wegen acht weitere Kombinationen. Größere Tiefen sind konfigurierbar. Der Speicherzugriff auf frühere Einträge ist eine von uns implementierte Operation. Die Auswahl der Zugriffe und die Zusammensetzung der Ausdrücke werden aus den Antworten bestimmt.

- In Classic wurde die Suche in zwei Kursen erneut geöffnet. Das entspricht den zwei früheren Fehlannahmen aus PT11O. Nach eigenen Fragen stimmten alle 2.048 komplexen Fälle und alle 2.048 Paare.
- In Plus kam es in 32 Kursen zur erneuten Suche. 25 wählten genau die Kombination aus Differenz und vorzeichenbehafteter Menge. Zwölf wählten den passenden Zugriff auf die vorletzte Quelle.
- In Scale wurde in 31 Kursen erneut gesucht. 22 wählten genau das Produkt der beiden Teilprogramme und 22 den passenden Zugriff auf den vorletzten Zielwert. Diese Zahlen sind getrennt gezählt. In einem Kurs passte der alte Ausdruck auf alle 32 Einzelbeispiele.
- Selbst bei vorgegebener korrekter lokaler Wirkung scheiterte jeder einzelne der 28 alten Zugriffe. Pro Kurs machte der jeweils beste auf den 192 komplexen und gepaarten Einzelfällen in Plus mindestens 17 und in Scale mindestens 28 Fehler. Die Zeugen stammen aus den zurückgehaltenen Prüfungen und werden nicht als zusätzliche Stichprobe gewertet.

### Vergleich bei gleichem Zugang zu Lehrerantworten

Invent erzeugt pro Runde abwechselnd neue Aufgaben und Varianten aus bisherigen Beispielen, eigenen Kandidaten und dem bislang stärksten Widerspruch. Es kombiniert Teilfolgen, verändert Angaben und kann ein früheres Ereignis wiederholen. Zwölf Stimmen aus den aktuell führenden Hypothesen bewerten jede Aufgabe. Bei weniger als zwölf Spitzenreitern werden Stimmen wiederholt. Bei mehr als zwölf entscheidet eine reproduzierbare Stichprobe. Die Aufgabe mit der größten Uneinigkeit wird gestellt. Nur die bestätigte Antwort darf die Bewertung verändern.

**Ergebnisse für Plus und Scale zusammen.** Die Spalten Wechsel und Stabil zählen vollständige Paare. Die letzte Spalte zählt komplexe Fälle mit richtigem Endurteil und richtigem Teilgrund. Die gemeinsamen 40 Ausgangsbeispiele je Kurs und Welt sind in der Spalte Zusatzantworten ausgeklammert.

| Verfahren | Zusatzantworten | Interne Prognosen¹ | Wechsel / 2.048 | Stabil / 2.048 | Paare / 4.096 | Komplex / 4.096 |
|---|---:|---:|---:|---:|---:|---:|
| Eigene Aufgaben | 384 | 73.728 | 1.373 | 1.842 | 3.215 | 3.739 |
| Vorgelegte Fragen gezielt auswählen | 384 | 73.728 | 1.341 | 1.861 | 3.202 | 3.726 |
| Vorgelegte Fragen zufällig wählen | 384 | 73.728 | 501 | 1.524 | 2.025 | 3.192 |
| Bekanntes wiederholen | 384 | 73.728 | 306 | 1.593 | 1.899 | 3.257 |
| Vollständig verzichten | 0 | 0 | 306 | 1.592 | 1.898 | 3.257 |
| Nur bei Uneinigkeit selbst fragen | 268 | 73.728 | 1.399 | 1.858 | 3.257 | 3.771 |
| Eigene Suche mit vier Aufgaben | 384 | 18.432 | 837 | 1.688 | 2.525 | 3.487 |

¹ Eine Prognose bewertet eine Aufgabe anhand einer Hypothese. Bei sechs Runden mit 16 Aufgaben und zwölf Stimmen entstehen 1.152 Prognosen pro Kurs und Welt. Die Zufalls- und Wiederholungsarme rechnen zum Abgleich dieselben Anzahlen aus, nutzen die Stimmen aber nicht zur Wahl. Die Kosten der Erzeugung, die Zahl der Rechenschritte pro Aufgabe und die Kosten für das Bewerten bestätigter Antworten unterscheiden sich.

Invent erzeugte in den beiden neuen Welten 6.144 Kandidaten. 5.760 davon wurden nicht gestellt. Die 384 gestellten Fragen waren neu gegenüber dem jeweils bekannten Verlauf. Offered und Random erhalten pro Runde dieselben 16 externen Aufgaben. Beim selektiven Verfahren wurden 116 weitere Antworten eingespart. Die interne Suche kostete gleich viele Prognosen. Im Verlauf konnten sich dadurch auch die späteren selbst entworfenen Aufgaben ändern.

| Eigene Aufgaben gegenüber | Saldo Gruppe 1 | Siege / 16 | Saldo Gruppe 2 | Siege / 16 |
|---|---:|---:|---:|---:|
| Gezielte externe Auswahl | +80 | 9 | −67 | 4 |
| Zufall | +653 | 16 | +537 | 13 |
| Wiederholung | +681 | 16 | +635 | 14 |
| Verzicht | +675 | 16 | +642 | 14 |
| Kleine eigene Suche | +290 | 11 | +400 | 13 |
| Selektives Fragen | −22 | 0 | −20 | 1 |

Bei den eigenen Fragen gelangen auf den komplexen Fällen alle 4.096 Teilgründe und 3.739 Endurteile. In Plus blieben 29 und in Scale zwölf Kurse mit mehreren bestplatzierten Erklärungen. Erfolgreiches Antworten belegt daher keine eindeutige Entdeckung des tatsächlichen Mechanismus. Bei neuen Einzelereignissen gelangen in Plus 1.998 und in Scale 2.003 von je 2.048 gemeinsamen Treffern. In Plus wurden nur 611 von 1.024 notwendigen Wechseln als ganzes Paar gelöst, in Scale 762.

**Entzug einzelner Hilfen.** Nur die früheren Speicherzugriffe mit der neuen lokalen Suche erzielten 2.280 richtige Paare, nur der frühere lokale Ausdruck mit freier Zugriffswahl 1.788. Der ursprüngliche PT11O-Weg erzielte 2.121. Für die eingeschränkten Auswahlen wurden die Antworten auf die von Invent entworfenen Aufgaben noch einmal ausgewertet. Das sind Vergleiche am gleichen Verlauf. Die eingeschränkten Verfahren haben keine eigenen Fragen gestellt.

## 3 · Wenn zu Beginn alles zur alten Erklärung passt

[Erster Zusatzplan](PT11P_REVIEW.md) · [Erster Lauf](../scripts/trial_review11p.py) · [Daten](evidence/pt11/review11p.json) · [Zweiter Zusatzplan](PT11P_CONTRADICTION.md) · [Zweiter Lauf](../scripts/trial_conflict11p.py) · [Daten](evidence/pt11/conflict11p.json)

Anfangs wurden bewusst nur 40 Beispiele zugelassen, die zur bisherigen Prognose passten. In beiden neuen Welten durfte jeder Lernende sechs Fragen stellen. In den Läufen 1941–1956 und 1961–1976 öffnete die Suche nur, wenn alle angebotenen Alternativen an **derselben** Beobachtung scheiterten. Das geschah fünfmal in 64 Kursen. Die erweiterte Auswahl mit bis zu 32 neuen Ausdrücken erreichte 2.093 richtige Paare gegenüber 1.999 ohne erneute Suche. Nur zwei Starts je Gruppe gewannen.

Ein Beispiel zeigt die Lücke. Eine Regel erklärt die erste Antwort und widerspricht der zweiten. Eine andere Regel verhält sich genau umgekehrt. Für jede Antwort gibt es eine passende Regel. Keine erklärt den ganzen Verlauf.

Auf frischen Aufgaben 1981–1996 und 2001–2016 prüften wir deshalb auch, ob noch eine **einzige** Regel alle bisherigen Beobachtungen zugleich erklärt. Die neue Bedingung öffnete die Suche in 30 statt 13 von 64 Kursen und erreichte 2.371 statt 2.128 Paare. Die Salden waren +157 und +86 bei jeweils sechs Startsiegen. Der Vorteil verfehlte die vorab festgelegte Regel. Die Zahl neu geprüfter Ausdrücke stieg von 94.380 auf 217.800. Bei unzuverlässiger Rückmeldung könnte schon eine einzige falsche Antwort unnötige Suche auslösen. Dies bleibt ein isolierter Versuch.

## 4 · Frühere Fähigkeiten ohne Ankündigung wiederfinden

[Auswahlverfahren](../src/vibeweights/return11p.py) · [Verdeckte Verläufe](../scripts/trial_return11p.py) · [Daten](evidence/pt11/return11p.json)

Jeder Kurs erhält 470 laufend bestätigte Aufgaben mit wechselnden Abschnittslängen und separat 470 Aufgaben bei gleichbleibendem Fach. Der Lernende sieht die abgegebenen Stimmen, seine bisherige Bewertung und erst nach der Prognose die zwei Antworten. Er bekommt keinen Stundenplan und keine Fachkennung. Im wechselnden Verlauf folgen auf Bestand, Raum, Zeit und Sensorsteuerung Rückkehr zu Bestand und Raum, schleichende Umkehr der Wortwirkungen im Raum, vollständige Umkehr, Wiederherstellung und Rückkehr zur Zeit. Das sind neue, online bewertete Beispiele. Die früheren PT11N- und PT11O-Fachprüfungen bleiben davon getrennt.

Die adaptive Auswahl prüft je Kopf und Aufgabe den aktuellen Weg, frühere oder hoch bewertete Kandidaten sowie rotierend weitere Vorschläge. Der gleitende Wert einer Regel wird nur bei ihrer Bewertung aktualisiert. Der Wechsel verlangt zunächst drei Bewertungen und einen Vorsprung von mehr als 0,08. Ein Fehleralarm wird beim Abfall der schnellen gegenüber der langsamen Trefferschätzung ausgelöst. Die Kontextvariante vergleicht zusätzlich über zwölf Aufgaben gemittelte Stimmen mit früheren Mustern. Bei Wiedererkennung wird die frühere Wahl erneut zum Vergleich eingeladen.

| Verfahren | Wechselnder Unterricht / 15.040 | Stabiles Fach / 15.040 | Drei Rückkehrabschnitte / 4.493 | Bewertungen je Verlauf über alle Kurse |
|---|---:|---:|---:|---:|
| Direkte neuronale Ausgabe | 4.403 | 5.268 | 1.402 | 0 |
| Aktuelle Regel beibehalten | 4.536 | 5.308 | 1.396 | 0 |
| Frühere Auswahl aus PT11N | 5.755 | 7.451 | 1.948 | 0 |
| Zufällige Vorauswahl | 6.913 | 8.997 | 2.181 | 180.480 |
| Ausgedünnte Vollsuche | 6.269 | 8.950 | 2.065 | 180.480 |
| Adaptive Vorauswahl | 7.397 | 9.238 | 2.304 | 180.480 |
| Zusätzliches Kontextgedächtnis | 7.473 | 9.382 | 2.323 | 180.480 |
| Dichte Vollsuche | 7.937 | 9.252 | 2.323 | 1.413.760 |

Eine Bewertung vergleicht eine Regel mit einem bestätigten Antwortbit. Alle Stimmen werden gemeinsam vorberechnet. Die Aufwandszahlen messen daher die Auswahl und keine entsprechende Beschleunigung der gesamten Ausführung. Die ausgedünnte Vollsuche bewertet alle 47 Kandidaten je Kopf an sechs von 47 Terminen. Sie verarbeitet weniger Rückmeldungen. Der adaptive Weg bewertet sechs Kandidaten je Kopf an jedem Termin. Gegen die zufällige Vorauswahl gewinnt er +247 und +237 Treffer in 13 und zwölf Starts, gegen die ausgedünnte Vollsuche +573 und +555 in jeweils 15 Starts, gegen die unveränderte Wahl +1.418 und +1.443 in 16 und 15 Starts. Die dichte Vollsuche bleibt insgesamt um 540 Treffer vorn.

**Fehler und Rückfälle.** Die adaptive Wahl traf bei der ersten Rückkehr zum Bestand 879 von 1.512, beim Raum 809 von 1.496 und bei der Zeit 616 von 1.485. In den ersten zwölf Aufgaben dieser drei Abschnitte gelangen 563 von 1.152. Während der schleichenden Umkehr fiel die Leistung auf 546 von 1.483, bei vollständiger Umkehr lag sie bei 703 von 1.525 und nach Wiederherstellung bei 784 von 1.523. Die Auswahl wechselte bei den überprüfbaren Entscheidungen 2.607 Mal zu früher entstandenen und 556 Mal zu in PT11O entstandenen Regeln, je Kopf gezählt. Ein Wechsel zu einer neuronalen Prognose ist in diesen beiden Zahlen nicht enthalten.

Bei 104 von 192 Fachgrenzen trat innerhalb der ersten zwölf Aufgaben ein Fehleralarm auf. Auch im stabilen Verlauf gab es 461 Alarme. Das Kontextgedächtnis meldete in 86 von 96 Rückkehrabschnitten mindestens eine Wiederkehr, aber ebenso 347 Mal im stabilen Verlauf. 2.011 der 3.130 überprüfbaren adaptiven Wechsel brachten in den nächsten acht Fällen keinen Gewinn gegenüber der vorigen Wahl. Dabei wurden beide Auswahlen jeweils acht Fälle lang festgehalten. Für die letzten acht Positionen wird diese Diagnose nicht berechnet.

**Strengere Gegenprobe.** Neue Reihenfolgen aus demselben Aufgabenpool. Sechs Bewertungen und mehr als 0,18 Vorsprung sowie zwei Fenster zur Bestätigung eines wiedererkannten Musters. Im stabilen Verlauf fielen die Rückkehrmeldungen von 393 auf 176. Im wechselnden Unterricht sank die Zahl der Wechsel ohne Gewinn von 1.969 auf 911. In 78 statt 90 von 96 tatsächlichen Rückkehrabschnitten wurde eine Wiederkehr gemeldet. Die gemeinsamen Treffer sanken von 7.415 auf 7.380. +18 bei sieben Startsiegen und −53 bei sechs belegen keinen verlässlichen Vorteil. Die beiden Änderungen wirken zusammen. Eine sichere selbstständige Erkennung bleibt offen.

## 5 · Weltbildkern, Kosten und Wiederholung

[Quittungen](../src/vibeweights/journal11p.py) · [Unabhängige Berechnung](../tests/oracle11p.py) · [Prüfung der Verläufe](../tests/audit11p.py) · [Zeiten](evidence/pt11/timing11p.json)

- Je Messreihe bestätigten sich 32.768 geschützte Entscheidungen an den 32 Elternkopien. Das sind 16.384 unterschiedliche ursprüngliche Kontrollen. Auch die 8.192 privaten Kontrollfälle je Reihe blieben auf den gespeicherten Eltern exakt gleich. Davon waren bereits vor dem Versuch 2.626 kombiniert und 2.661 rein neuronal richtig. Die Erhaltung dieses Zustands ist kein Nachweis für das Ausbleiben von Vergessen in einer später integrierten Fassung.
- Alle 672 privaten Frageverläufe wurden wieder geladen. Die zweite Berechnung prüfte 3.245 Lehrerantworten und 96 Prüfungssätze. Die Simulation einer Gegenwelt allein verändert keine Bewertung. Der Host bindet eine bestätigte Antwort an die Frage und ihren bisherigen Verlauf. Die erwarteten Quittungen müssen getrennt vertrauenswürdig verwahrt werden. Eine Prüfsumme allein kann keinen böswilligen Host ausschließen.
- In 96 Invent-Verläufen wurden der zweite Vorschlag und seine Antwort samt allen davon abhängigen Folgeentscheidungen zurückgenommen. Die vier späteren Gelegenheiten wurden neu durchlaufen. Alle 96 Stände entsprachen dem frischen Verlauf mit ausgelassener zweiter Gelegenheit. Auch in den Zusatzproben wurden beim Entzug der auslösenden Beobachtung die davon abhängigen späteren Schritte entfernt und die gültigen Präfixe geprüft.
- In der Hauptprüfung mit verdeckten Wechseln wurden alle fünf aktiven Auswahlverfahren alle 47 Beispiele wiederhergestellt und ihre Entscheidungen gegen durchgehende Verarbeitung geprüft. Das sind 3.200 Wiederaufnahmen. Die statischen Vergleichswege benötigen keine veränderliche Auswahl.
- Der Median des gespeicherten Invent-Protokolls betrug 3.527 Bytes ohne Eltern und rekonstruierbaren Hypothesenraum. Auf dem Linux-Rechner benötigte der Aufbau der Alternativen im Median 0,024 Sekunden. Die Invent-Messung mit zusätzlicher Wiederholung und Widerruf kostete 0,126 Sekunden, Offered 0,044 Sekunden ohne diese Zusatzkontrollen. Diese Laufzeiten sind keine Messung bei identischen Nebenarbeiten. Die physische Messung unter Windows auf Strix Halo steht aus. Die vollständige Skalierung auf 5.000 und 20.000 Einheiten wurde nicht vorgenommen.

### Aus dem Repository mit Python 3.12 nachrechnen

Der [Workflow](../.github/workflows/pt11p.yml) stellt die früheren Generationen neu her und vergleicht die vier deterministischen Messreihen byteweise. Die Zeiten sind vom Bytevergleich ausgenommen. [GitHub Actions](https://github.com/Griggelor/VibeWeights/actions/runs/50935418450) bestand alle 445 PT11-Tests und reproduzierte alle vier Berichte bytegleich.

```bash
set -eu
export PYTHONPATH=src
work=$(mktemp -d)
data=docs/evidence/pt11
python -m unittest discover -s tests -p 'test_*11*.py'
python scripts/lineage11n.py "$work/m" --workers 2
python scripts/lineage11o.py "$work/n" --parents "$work/m" --workers 2
python scripts/lineage11p.py "$work/o" --parents "$work/m" --records "$work/n" --workers 2
python scripts/trial_inquiry11p.py "$work/o" --parents "$work/m" --records "$work/n" --workers 2 --archive "$work/p" --timing "$work/timing.json" > "$work/inquiry11p.json"
python tests/audit11p.py "$work/p"
for trial in return review conflict
do
  python "scripts/trial_${trial}11p.py" "$work/o" --parents "$work/m" --records "$work/n" --workers 2 > "$work/${trial}11p.json"
done
for trial in inquiry return review conflict
do
  cmp "$work/${trial}11p.json" "$data/${trial}11p.json"
done
```

[PT11Q](ACTIVE_ROADMAP.md) soll prüfen, wie sich tatsächlicher Informationsgewinn vorhersagen lässt und wann ein Fehler eine fehlende Methode, einen Kontextwechsel oder einen unzuverlässigen Beleg anzeigt. Die Versuchsergebnisse autorisieren weder eine Versetzung noch eine Änderung des Weltbildkerns.
