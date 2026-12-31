# PT11JE · Laufende Korrektur aus eigenen Folgen

[Vorabplan](PT11JE_PLAN.md) · [Akteur](../src/vibeweights/online11je.py) · [Versuch](../scripts/online11je.py) · [Tests](../tests/test_online11je.py) · [Entscheidungen](evidence/pt11/judge11jc/je.json) · [Auswertung](evidence/pt11/judge11jc/je_summary.json) · [Nachrechner](evidence/pt11/judge11jc/verify_je.py)

## JE.1–6 · Vier Akteure auf denselben Aufgaben

Die [zusätzliche IX-Kontrolle](PT11IX_RESULTS.md) wertete IF nachträglich aus. Hier legen vier getrennte Akteure vor jeder Rückmeldung ihre eigene Antwort fest. Die feste Vollantwort gewichtet die normierte eigene Anfangszeile einfach und beide normierten Geber je vierfach. IX nutzt die bisherige IS-Kalibrierung samt Zeitmodell. IF startet mit GP2 und kombiniert sechs fortlaufend korrigierte oder feste Zeilen. Der Kandidat `gate_if` setzt stattdessen die von IS gelernte Quellenauswahl vor dasselbe IF-Verfahren. Kalibrierung und GP2 sind unverändert. Kein zusätzliches Training.

Jeder Akteur erhält ausschließlich die Richtigkeit seiner eigenen Entscheidung oder die Meldung über einen endgültigen Ausfall. Ein noch offenes Ticket liefert keine Information. Bei zwei möglichen Antworten lässt sich das gemeldete Ziel aus der eigenen Entscheidung und ihrer gemeldeten Richtigkeit rekonstruieren. Jede falsche Meldung führt daher zu einem verkehrten Lernziel. Die saubere Lösung bleibt im Simulator. Die jeweils nächste Eingabe ist für alle identisch und hängt von keiner Handlung ab.

Pro Start umfasst eine Zelle 56 eigene Entscheidungen je Arm, davon acht in einer seltenen Tätigkeit. Neun Eingänge sind mit gleich verteilten Beträgen gekoppelt, 23 mit einer Häufung kleiner Werte. Zwei von vier Tätigkeiten erhalten im gestörten Fall je einen unpassenden Geber. Die erste entzogene Quelle ist je Start und Tätigkeit gelost. Dieselbe Identität und dieselbe Aufgabenfolge gelten für alle vier Zeitkombinationen. Die Entzüge erfolgen nach einem oder drei Vierteln der regulären Kontakte und nach null oder zwei der vier Zusatzkontakte. Sofortige und wie in IX verzögerte Meldungen sind eigene Zellen. Acht Regelverläufe mit je vier Starts pro Panel. Dieselben Aufgaben erscheinen wiederholt.

## JE.7–11 · Was tatsächlich wiederverwendbar ist

IF speichert bis zur ersten ausstehenden Meldung die Masse der sechs Stimmen, die Projektionszeilen und die letzten vier signierten Beobachtungen. Spätere bekannte Meldungen wirken schon auf die aktuelle Vorhersage. Ihre Übergänge werden auf einer temporären Kopie des Rechenzustands ausgeführt. Schließt sich die Lücke, wird der neu abgeschlossene Abschnitt in ursprünglicher Ausgabereihenfolge fest übernommen. Ein endgültiger Ausfall schließt eine Position ohne IF-Schritt.

Die Quellenbewertung verwendet für den abgeschlossenen Anfang kumulierte Treffer und Differenzen zur Prognose ohne die jeweilige Quelle. Auch ein erstes Drittel, das in den temporären Teil reicht, wird exakt ausgewertet. Ändert sich der normierte Startvektor, ist die frühere Folge von Projektionsschritten nicht mehr gültig. Der Akteur setzt die IF-Rechnung zurück. Bei Entzug verwirft er auch die Quellenauswertung, behält die ursprünglichen Handlungen und bildet die Gegenprognosen der verbleibenden Geber neu. Die Werte der alten Quellen werden nicht serialisiert. IX bleibt als vollständig neu berechnete Kontrolle erhalten.

An beiden Entzügen wird nach der Entfernung und vor der nächsten Entscheidung gesichert. Nach der ersten Sicherung läuft ein zweiter Zweig ab dem geladenen Zustand mit. An der zweiten Sicherung wird dieser Zweig erneut geladen. Beide müssen bei jeder folgenden Handlung in Gewichten, Wahl und Arbeitszählern sowie bei den Endgewichten übereinstimmen. Der unabhängige Rechner bestimmt die verfügbaren Meldungen aus ihren Fälligkeiten und baut alle vier Zeilen aus den gemeldeten Zielen neu auf. Die Prüfsummen erfassen alle angewandten Gewichtszeilen und den Endstand. Zufallskennungen dienen der Zuordnung, ihr konkreter Inhalt bleibt außerhalb des Protokolls. Sicherungslängen werden separat rekonstruiert.

Für die Wiederaufnahme hält der Besitzer einen aktuellen Prüfwert getrennt. Das setzt eine vertrauenswürdige Ablage und einen schreibenden Prozess voraus. Keine Aussage über Authentizität des Absenders, konkurrierende Kopien oder Stromausfallsicherheit.

## JE.12–14 · Nur neun von 32 Zellen in beiden Panels bestätigt

**Die Quellenauswahl mit IF gewinnt insgesamt 392 saubere Treffer gegenüber IF bei 114.688 Entscheidungen je Verfahren.** Das sind 0,34 Prozentpunkte. In der ersten Gruppe bestehen 17 von 32 Zellen, in der zweiten 18. Nur neun bestehen beide Male. Jeweils erforderlich waren mehr saubere Treffer und mehr Startsiege als Niederlagen gegen jede der drei Kontrollen. Die allgemeine Überlegenheit ist damit nicht belegt.

| Auswertung | Nenner je Arm | Fest | IX | IF | Quellenauswahl mit IF |
|---|---:|---:|---:|---:|---:|
| Sauber, 26712–26743 | 57.344 | 40.740 | 41.966 | 42.076 | 42.288 |
| Sauber, 26744–26775 | 57.344 | 40.664 | 41.692 | 42.464 | 42.644 |
| Sauber, beide | 114.688 | 81.404 | 83.658 | 84.540 | 84.932 |
| Sauber, nur bei Ausfall der Meldung | 2.560 | 1.892 | 1.870 | 1.912 | 1.914 |
| Als richtig gemeldet | 112.128 | 77.768 | 80.384 | 81.064 | 81.402 |

Bei falschen Auskünften löst die Vollantwort 10.992 von 14.336 Aufgaben sauber, der Kandidat 10.676. Als Treffer gemeldet werden nur 9.248 bzw. 9.060. Bei abrupter Umkehr führt IF mit 9.724 zu 9.530. Der Kandidat gewinnt gegenüber IF bei stabiler Regel 40, neuer Richtung 90, einer geänderten Achse 138, Rückkehr 136, schleichendem Übergang 84, Rauschen 80 und fehlender Meldung 18. Seltene Tätigkeiten ergeben insgesamt 11.526 zu 11.538, wobei sich die Richtung zwischen den Panels umkehrt (−48 und +36). Bei passenden Gebern beträgt der Vorteil +96, bei teils fremden +296. Sofortige Auskünfte ergeben +142, verzögerte +250. Diese paarweisen Aufteilungen überlappen sich.

**Der Zeitpunkt des Entzugs wirkt unabhängig vom Unterricht.** Der spätere erste Entzug bringt dem Kandidaten 238 und 368 zusätzliche saubere Treffer in den beiden Panels. Gegenüber dem frühen Entzug gewinnen 22 und 23 Starts, 10 und 7 verlieren. Beim zweiten Entzug bringen die zwei zusätzlichen Kontakte mit einer Quelle 378 und 400 Treffer, 27 und 28 Starts gewinnen, 4 und 2 verlieren. Auch die drei Kontrollen profitieren jeweils in beiden Panels. Für jeden Zeitvergleich wird über den anderen Zeitfaktor summiert, mit identischen Aufgaben, Meldungszeitpunkten und Entzugsidentitäten. Das ist kein Vergleich mit unbegrenztem Behalten.

Die [Auswertung](evidence/pt11/judge11jc/je_summary.json) enthält für jede Zelle alle Paarvergleiche und die bestätigten Kombinationen. Die Reihenfolge einer Zellkennung ist Breite, teilweise fremde Geber, verzögert, erstes Entzugsviertel, weitere Kontakte bis zum zweiten Entzug. Im [Rohprotokoll](evidence/pt11/judge11jc/je.json) stehen pro Start die vier Tätigkeiten, Arbeitszähler, Prüfwert, Zahl offener Vorgänge bei Entzügen für eine gemeinsame Zeitfolge und Bytezahl aller vier Sicherungsserien. Die Tätigkeiten enthalten Länge, saubere Zielmaske, Maske bekannter Meldungen, vier Entscheidungsmasken und vier Masken der gemeldeten Richtigkeit. Bit null ist der erste Kontakt. Bei fehlender Meldung ist das Richtigkeitsbit unbelegt.

## JE.15–16 · Die Kosten hängen von der Reihenfolge und der Startzeile ab

Im Hauptversuch fallen vor 114.688 Entscheidungen je Lernverfahren 723.968 bereits abgeschlossene Vorgänge an, davon 702.688 mit bekanntem Ziel. Die ursprüngliche vollständige IF-Rechnung würde für jedes bekannte Ziel einmal die sechs Stimmen auswerten und drei Pfade projizieren. IF führt 224.904 dieser Schritte aus (32,0 %), die Verbindung mit der Quellenauswahl 457.786 (65,1 %). Alle 232.882 zusätzlichen Schritte folgen aus geänderten Startvektoren. Beide Verfahren müssen 33.904 bekannte Schritte jenseits der ersten offenen Meldung temporär einbeziehen. Die Zähler beziehen sich nur auf die Vorhersagen des durchgängigen Zweigs. Die Arbeit der Quellenbewertung, der vollständigen IX-Kontrolle, des Neustarts und der Nachprüfung ist darin nicht enthalten.

[Lastprobe](../scripts/clock11je.py) · [Zeit- und Speicherwerte](evidence/pt11/judge11jc/je_clock.json) · [Unabhängige Kontrolle](../scripts/check_clock11je.py). Acht weitere Starts mit 23 Eingängen und je einem festen Fall, erster und letzter Kontakt eingeschlossen. Neue Aufgaben außerhalb der IS-Ziehung. Ab Index 80 kehrt sich die Regel um. Ausfall alle 13, Umkehr der Meldung alle 19 Kontakte mit getrennten Startpositionen. Die Blockfälle entfernen beide Quellen vor Position 43 und 117. Im Lückenfall bleibt die erste Rückmeldung bis nach der letzten Handlung aus. Alle übrigen treffen sofort ein.

Zeitmessungen je Fall nach zwölf Aufwärmkontakten, mit neuem Empfänger und drei Durchgängen in wechselnder Reihenfolge. Derselbe Programmweg baut bei ausgeschalteter Wiederverwendung alle abgeleiteten Zustände vor jeder Ausgabe neu auf. Messfenster sind kumulativ bis Kontakt 32, 96 und 192, einschließlich Zuordnung, Rückmeldungen, Zählern und Aufzeichnung der Zeilen. Vorbereitung, Speicherinspektion, Serialisierung, Prüfsummen und abschließendes Nachreichen sind ausgenommen. Eigene CPU-Zeit zusätzlich im Archiv. Die Speicherzahl summiert vom Akteur erreichbare Python-Objekte je Identität einmal über Container, Attribute und Slots. Sie ist eine Schätzung des gehaltenen Zustands, kein Prozessspitzenwert. Unterschiedliche Starts zwischen den Fällen erlauben Laufzeitvergleiche jeweils nur innerhalb einer Zeile.

Zeit in Millisekunden als Median aus drei Durchgängen, bei 192 Kontakten zusätzlich die Spannweite. Angaben in der Reihenfolge Fortschreibung und vollständige Wiederholung. Der Speicher bezieht sich auf den fortgeschriebenen Akteur bei 192 Kontakten. In den Blockfällen bedeutet „Entzüge“ zwei Geber zu Beginn. Bei der Lücke gibt es keine Geber.

| Verfahren und Fall | Schritte bei 192 | Zeit bis 32 | Zeit bis 96 | Zeit bis 192 | Spanne bis 192 | Zustand in Byte |
|---|---:|---:|---:|---:|---:|---:|
| IF, sofort ohne Geber | 176 / 16.941 | 10 / 40 | 27 / 333 | 46 / 1.356 | 45–47 / 1.271–2.148 | 130.251 |
| IF, sofort mit Gebern | 176 / 16.941 | 10 / 95 | 22 / 561 | 38 / 2.385 | 30–54 / 2.342–2.862 | 131.575 |
| IF, Blöcke und Entzüge | 432 / 16.705 | 7 / 62 | 28 / 921 | 67 / 2.089 | 48–106 / 1.908–2.862 | 130.319 |
| IF, lange Lücke | 16.750 / 16.750 | 48 / 45 | 429 / 343 | 1.907 / 1.373 | 1.411–2.012 / 1.304–1.398 | 116.019 |
| Auswahl, sofort ohne Geber | 176 / 16.941 | 30 / 40 | 71 / 795 | 146 / 1.905 | 52–171 / 1.749–4.049 | 133.221 |
| Auswahl, sofort mit Gebern | 14.693 / 16.941 | 60 / 50 | 1.020 / 791 | 3.396 / 3.449 | 2.536–6.204 / 2.291–3.664 | 185.205 |
| Auswahl, Blöcke und Entzüge | 3.984 / 16.705 | 83 / 88 | 656 / 903 | 992 / 2.814 | 524–1.951 / 1.942–4.624 | 133.269 |
| Auswahl, lange Lücke | 16.750 / 16.750 | 47 / 38 | 486 / 780 | 2.152 / 2.182 | 2.002–3.426 / 1.344–3.520 | 118.717 |

**Der verlässliche Gewinn liegt bei IF mit zeitnahen Meldungen.** In den drei entsprechenden Fällen liegen alle Wiederholungen selbst mit 192 Kontakten unter 106 ms. Die IS-Auswahl mit zwei dauerhaften Gebern verliert 14.517 Schritte durch Änderungen der Basis. Die Ersparnis des Medians bei 192 Kontakten ist kleiner als die Streuung. Bei anhaltend offener erster Meldung fehlt die Ersparnis an Schritten ganz. Beide Verfahren können weiterhin quadratischen Aufwand erreichen. Die Schwankungen der geteilten Linux-Umgebung erlauben keine Aussage über kleine Zeitdifferenzen.

Der Zustandsbedarf steigt bei den acht Fällen von rund 30–48 kB auf 116–185 kB. Der Kontrollweg baut den gleichen Zustand vor jeder Ausgabe neu auf, sein gehaltener Umfang ist praktisch gleich. Die Sicherungen mit 192 Kontakten belegen bei der Fortschreibung 22.326–22.602 Byte, weil abgeleitete Zustände entfallen. Die Wiederaufnahme spart keine erneute Berechnung des Anfangs.

## JE.17–18 · Nachbau und Folgerung

Im Projektstamm, auf Linux x86-64 mit Python 3.12.16, NumPy und den archivierten IS- und GP2-Eingaben. Der Hauptversuch verwendet zwei Prozesse. Für die Laufzeiten wird ein eigener Prozess ohne Arbeitsprozesspool verwendet. Die Uhrmessungen sind nicht byteweise reproduzierbar.

```sh
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=docs/evidence/pt11/judge11jc
python -B -W error -m unittest -v test_online11je test_live11ix test_source11is
python -B -O -W error -m unittest test_online11je
PYTHONHASHSEED=46 python -B -W error scripts/online11je.py > je-run.json
PYTHONHASHSEED=176 python -B -O -W error scripts/online11je.py > je-repeat.json
cmp je-run.json je-repeat.json
cmp je-run.json "$d/je.json"
python -B -I -S -W error "$d/verify_je.py"
python -B -W error scripts/summarize11je.py > je-summary.json
cmp je-summary.json "$d/je_summary.json"
python -B -W error scripts/clock11je.py > je-clock-local.json
python -B -I -S -W error scripts/check_clock11je.py
```

Der [Auswerter](../scripts/summarize11je.py) und die beiden Prüfer lesen die jeweils im Repository abgelegten Rohdaten. Die lokale Zeitmessung schreibt zum Vergleich separat. 39 Tests mit IS und IX in 6,839 s sowie dieselben 13 neuen JE-Tests mit Optimierung in 8,236 s bestanden. Keine übersprungenen Tests. Enthalten sind fehlerhafte Zuordnungen, konkurrierende und verspätete Zustellungen, vertauschte Reihenfolgen, kaputte Sicherungen, der Prozessneustart mit offener Handlung und Änderungen an Entscheidungen, Treffern, Kosten und Prüfwerten. Eine zusätzliche Summenkontrolle expandierte alle 458.752 Entscheidungen einzeln und bestätigte dieselben neun Zellen. Sieben Änderungen an Arbeits-, Zeit- und Speicherfeldern wurden separat erkannt. Die Tests auf den alten Starts verwenden auch die ursprünglichen Lernklassen. Die Nachrechnung beider Panelprotokolle verwendet die unabhängigen Ganzzahlreferenzen von IS und IO ohne Import des Lerners.

Die erste Hauptmessung dauerte 332,470 s (649,601 s Nutzer-CPU über zwei Arbeitsprozesse). Die unabhängige Rekonstruktion dauerte 227,810 s und bestätigte alle 2.048 gepaarten Kurse mit 458.752 eigenen Handlungen. Die acht Lastproben einschließlich Wiederholungen benötigten 90,404 s, die zusätzliche Rekonstruktion ihrer Arbeitszähler und angewandten Gewichte 43,720 s. Dieser Prüfer kann die gemessenen Uhr- und Speicherwerte nur strukturell prüfen. Die Messungen liefen unter geteilter Last. Bei der interaktiven Sichtung der Summen wurde einmal ein Dateihandle offen gelassen. Die erneute Auswertung über explizit eingelesene Bytes und die Prüfprogramme liefen ohne Warnung.

Die zweite vollständige Hauptmessung mit verändertem Hashstart und Optimierung dauerte 530,700 s (803,358 s Nutzer-CPU). Beide Dateien sind im direkten Vergleich bytegleich. SHA-256 der 737.681 Byte langen Messdatei ist `0cdfbc3ef7ecf92200bd901e52120b32f2bbc99192dd4a47055720329f1444d3`. Die Differenz der Gesamtlaufzeiten unter wechselnder Last belegt keinen Effekt der Python-Optimierung.

**Entscheidung.** IF bleibt die günstige Referenz. Die Quellenauswahl ist bei teils ungeeigneten Beiträgen interessant. Für ihre pauschale Verwendung reichen die Ergebnisse nicht. Als nächster Versuch bietet sich an, die Quellenbewertung nur zu vorab festgelegten Zeitpunkten zu aktualisieren. Das ändert die Handlungen und muss deshalb als neues Verfahren auf freien Starts gegen beide kontinuierlichen Wege geprüft werden. Der Bereich 26784–27007 bleibt seit JE unbenutzt. Keine Aktivierung, keine Übertragung auf freie Sprache oder handlungsabhängige Ziele. Kein Nachweis auf Windows oder Strix Halo.
