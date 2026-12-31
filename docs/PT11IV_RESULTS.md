# PT11IV · Was bringt das Lernen an vollständigen Aufträgen?

[Vorabplan ab 290c81ef und Folgeplan ab 42ee5838](PT11IV_PLAN.md) · [Kaufregel](../src/vibeweights/joint11iv.py) · [Versuch](../scripts/joint11iv.py) · [Tests](../tests/test_joint11iv.py) · [Messdaten](evidence/pt11/source11is/iv.json) · [Nachrechnung](evidence/pt11/source11is/verify_iv.py)

**Kein allgemeiner Vorteil.** Die gemeinsame Erfolgsbedingung verändert die geschätzten Werte. In beiden Hauptreihen kauft IV bei 450 Byte genau dasselbe wie das mit denselben Beobachtungen trainierte IC. Die Umkehr der gekauften Paare hilft einmal und schadet einmal. Nach dem Wechsel ist eine korrigierte Erfahrungsgruppe aussichtsreich, solange die tatsächlichen Ausgaben außer Betracht bleiben. **Alle 768 Entzüge nach dem Weiterlernen entsprechen dem Neuaufbau.** Labor, keine Aktivierung.

## IV.1–5 und IV.10 · Wert des vollständigen Auftrags

256 neue Lernstarts 29552–29807. Die HZ-Regel verteilt je Start sechs bezahlte Zeilen in gemischten Gruppen. 576 von 1.024 Tätigkeiten erhalten einen Kauf. 128-mal XY, 128-mal YX, 128-mal vier direkte, je 64-mal X, Y oder sechs direkte Beiträge. Danach folgen pro Tätigkeit zwei neue bezahlte Antworten. In jeder der beiden Runden bilden alle Kombinationen von drei der vier Tätigkeiten einen Auftrag. Die übertragenen Köpfe lösen 974 von 2.048 überlappenden Lernaufträgen, die lokalen 770. Die vier Aufträge je Runde teilen Antworten und sind statistisch abhängig.

Für jede gekaufte Tätigkeit ersetzt der Lerner gedanklich nur deren Antwort durch die eigene. Eine Verbesserung zählt genau dann, wenn die beiden anderen Teile stimmen. Der Beitrag kann zwischen −6 und +6 liegen. Die Summe der Beiträge ist kein Gesamtgewinn, da mehrere Tätigkeiten an einem Erfolg beteiligt sein können. Je IC-Erfahrungsgruppe und Weg teilt IV die mit 1.000 multiplizierte Summe durch dreimal die Zahl der Käufe plus zwölf und rundet ab. Damit haben IC und IV die gleiche Skala und dieselben vier neutralen Pseudobeobachtungen. Die Wahl maximiert den nach Nachfrage gewichteten Wert ganzer Gruppen unter der Bytegrenze. Sie hat keinen Zugriff auf die ungeprüften Angebote.

Je Spalte sind 3.072 neue Dreier auf 128 Starts möglich. Hauptprüfung und Replikation nutzen getrennte Prüfstarts und dieselbe eingefrorene Regel. Die beiden Grenzwerte nutzen paarweise dieselben 128 weiteren Starts. Letzte Zeile außer Konkurrenz.

| Kauf | Hauptprüfung 450 | Wiederholung 450 | IV.6 225 | IV.7 600 |
|---|---:|---:|---:|---:|
| Eigenlehre | 1.162 | 1.195 | 1.235 | 1.235 |
| X | 1.683 | 1.671 | 1.519 | 1.645 |
| Y | 1.679 | 1.658 | 1.606 | 1.717 |
| XY | 1.667 | 1.741 | 1.375 | 1.862 |
| YX | 1.692 | 1.720 | 1.378 | 1.836 |
| Vier direkte | 1.325 | 1.365 | 1.235 | 1.518 |
| Sechs direkte | 1.334 | 1.402 | 1.235 | 1.389 |
| Ganze Zeile auslassen XY | 1.670 | 1.685 | 1.359 | 1.794 |
| Ganze Zeile auslassen YX | 1.659 | 1.675 | 1.364 | 1.804 |
| Ungefiltert nach Bedarf | 1.730 | 1.746 | 1.396 | 1.892 |
| IC nur Paare oder Verzicht | 1.680 | 1.738 | 1.388 | 1.854 |
| Historisches IC | 1.761 | 1.756 | 1.551 | 1.767 |
| IC neu | 1.712 | 1.740 | 1.540 | 1.757 |
| IC neu umgekehrt | 1.726 | 1.729 | 1.540 | 1.748 |
| Andere Teile lokal | 1.660 | 1.702 | 1.530 | 1.722 |
| Ohne Erfahrungsgruppe | 1.679 | 1.658 | 1.606 | 1.744 |
| IV nur Reihenfolge umkehren | 1.726 | 1.729 | 1.541 | 1.748 |
| IV gleiche Auswahl ungefiltert | 1.746 | 1.755 | 1.541 | 1.769 |
| **IV** | **1.712** | **1.740** | **1.541** | **1.757** |
| Alle sechs überall, 1.800 Byte | 1.805 | 1.851 | 1.844 | 1.844 |

**IV.3–4.** In beiden 450-Byte-Reihen kauft IV pro Start zweimal XY und zweimal Y. Die Umkehr ändert 114 bzw. 118 Köpfe. IV gewinnt 91 und verliert 105 Dreier gegen die Umkehr, bei 34 Startsiegen und 37 Niederlagen. Die Replikation bringt 115 gegenüber 104 Dreiern bei 46 Siegen und 38 Niederlagen. Doppelte Herkunft auf genau der IV-Auswahl gewinnt 34 bzw. 15 Dreier zum gleichen Preis. Sie verletzt die gewünschte Eindeutigkeit der Herkunft und bleibt eine bewusst abweichende Kontrolle.

**IV.5–7.** Die beiden Ablationen liegen bei 450 Byte hinter IV. Bei 225 Byte gibt es keine gekauften Paare, damit auch keine Aussage zur Reihenfolge. Dort gewinnt die Regel ohne Erfahrungseinteilung 65 Dreier gegenüber IV und trifft dieselbe Wahl wie Y. Bei 600 Byte nutzen IV und IC immer einmal vier direkte, einmal XY und zweimal Y. Ungefiltert nach Bedarf liegt 135 Dreier vorn. Über die vier Spalten gelingen IV 2.510, 2.529, 2.424 und 2.521 Einzelantworten, darunter 638, 624, 592 und 645 von 768 bei geringster Nachfrage.

## IV.8–9 · Weiterlernen, Wechsel und Neuaufbau

Nach einem IV-Kauf erhält der Empfänger acht Rückmeldungen. Alle drei Lernenden lernen anschließend je 24 weitere Lektionen bei geänderten Achsen, Rollen und einer umgekehrten Zielregel. Nur die vorige Wahl bekommt einen zusätzlichen Wert von 250 je früherem Nettotreffer geteilt durch drei, abgerundet. IK benutzt seine eigene erste IC-Wahl und die Einzelantworten. Beide Wege bezahlen ihren jeweiligen Kauf und nutzen dieselben acht Rückmeldungen. Die erste Auswahl ist in diesen Reihen identisch.

IV erreicht 1.264 Dreier und gewinnt gegen die eingefrorene Schätzung 26. Gegen Beibehalten fehlen 67 bei 19 Startsiegen und 49 Niederlagen. IK erreicht 1.271. Auf unveränderten Tätigkeiten gelingen IV 1.982 von 2.304 Einzelantworten, beim Beibehalten 1.993. Von 768 seltenen Einzelaufgaben gelingen 592 bzw. 590. IV zahlt 45.225 Byte, Beibehalten 57.600.

| Entzogene Quellen | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Dreier | 1.264 | 1.192 | 1.089 | 986 | 943 | 899 | 882 |
| Einzelne | 2.347 | 2.306 | 2.247 | 2.175 | 2.142 | 2.135 | 2.146 |
| Übertragene Byte | 45.225 | 39.300 | 30.825 | 21.975 | 14.850 | 7.425 | 0 |
| Geänderte Köpfe | – | 99 | 87 | 85 | 63 | 43 | 30 |

Je Start entzieht der Host A bis D, X und Y in gemischter Folge ohne Nachkauf. Die erneute Übermittlung kostet zusammen 114.375 Byte. Der Vergleich rekonstruiert aus den ursprünglichen lokalen Lektionen beider Perioden und den acht Rückmeldungen den Empfänger und baut die Zwischenstufen ohne entzogene Quellen neu. In 407 von 768 Schritten ändern sich die Gewichte. Alle Zustände, Pakete, Herkunftswege und Köpfe stimmen überein. Nach dem letzten Entzug bleibt die Eigenlehre einschließlich der späteren Lektionen erhalten. Voraussetzung ist der Host mit Herkunft und Lehrstand. Der isolierte Kopf allein erlaubt keinen Entzug.

## IV.11–14 · Wie stark wirkt die Erfahrungseinteilung?

Nach IV.8 lagen alle vier Tätigkeiten mit 14, 16, 18 und 22 Beobachtungen in derselben Erfahrungsgruppe. Für zwei frische Reihen zieht nur die Kaufregel die acht in der Zwischenzeit bei jeder Tätigkeit hinzugekommenen Beobachtungen ab. Lerngewichte und Stimmen behalten die wirklichen Zähler. Die korrigierte eingefrorene Wahl entspricht in allen 256 Fällen der ersten Wahl.

| Nach Wechsel | 30320–30447 | 30448–30575 |
|---|---:|---:|
| IV.8 unverändert | 1.286 | 1.301 |
| IK | 1.294 | 1.298 |
| IV.11 Beibehalten | 1.347 | 1.323 |
| **IV.12 Relative Erfahrung und vollständige Folgen** | **1.343** | **1.334** |
| IV.13 Nur negative Folgen | 1.356 | 1.334 |
| IV.14 Bisherige Stückzahlen beibehalten, umverteilen und Reihenfolge wählen | 1.337 | 1.329 |
| IV.12 Reihenfolge umkehren | 1.344 | 1.333 |
| IV.12 gleiche Auswahl ungefiltert | 1.368 | 1.335 |

Die Korrektur gewinnt gegenüber IV.8 57 bzw. 33 Dreier bei 40 zu 32 und 42 zu 27 Startsiegen und Niederlagen. Sie verbraucht jeweils 57.600 Byte gegenüber 46.650 bzw. 47.250. **Bei gleicher Zahlung bleibt der Vorteil offen.** Gegen Beibehalten stehen −4 und +11, gegen ungefilterte Weitergabe −25 und −1. Nur auf den jeweils 27 Starts, auf denen auch IV.8 alle sechs Zeilen kauft, beträgt die Differenz zu IV.8 +6 und −3. Diese nachträgliche Teilgruppe ist keine eigene Bestätigung. IV.12 löst bei unveränderten Tätigkeiten 1.976 und 1.962 Einzelaufgaben, Beibehalten 1.974 und 1.969. Seltenste Tätigkeit 608 und 568 gegenüber 602 und 579.

## Kosten, Grenzen und Nachbau

Der Unterricht je Periode umfasst zusätzlich zur einmaligen Eigenlehre von 14 Beobachtungen die vier vorgelagerten Quellen mit 384 Lehrkontakten, 24 Achsenfragen, 48 Lektionen an X und Y und 24 am Empfänger. Nur im Training und vor dem Wechsel werden acht weitere Rückmeldungen genutzt. Die 256 neuen Lernstarts kosten 115.200 ausgehende Byte. Zur Rekonstruktion des historischen IC kommen dessen 64 alte Lernstarts mit 28.800 Byte hinzu. Die Begrenzung gilt je Kauf für ganze Gruppen zu 75 Byte je Zeile, einschließlich später abgelehnter Angebote. Die feste Referenz mit 1.800 Byte ist vom Urteil ausgenommen. Eingang 874–1.006 Byte, kompakter HU-Stand 4.093–4.320 Byte, Anwendungskopf höchstens 459 Byte. Kein Vergleich gleicher Laufzeit.

Die Datei enthält die Spaltennamen unter `fields`. Kaufcodes bestehen aus vier Indizes in `actions`. Bei `switch6` folgen auf die Kontrollarme sechs weitere Messungen nach den Entzügen. `diff` enthält je Vergleich Nettodifferenz, Startsiege, Startniederlagen, neu gelöste und verlorene Dreier sowie Zahl abweichender Pläne und abweichender Köpfe. `rare` bezeichnet Einzelaufgaben der Tätigkeit mit geringster Nachfrage. `stable` bezeichnet nach dem Wechsel die drei unveränderten Tätigkeiten.

Die Wahl wird auf getrennten Starts gelernt und eingefroren. Die Unterteilung nach zwei Erfahrungsgruppen, die Abrechnung und sämtliche Kontrollen wurden von ChatGPT entworfen. Die Aufgabe bleibt synthetisch und die Gruppeneinteilung ist handgesetzt. Als Nächstes lohnt ein Versuch mit exakt gleichem Verbrauch für alle Kandidaten und mehreren unabhängigen Trainingsserien. Dabei sollte die richtige Reihenfolge anhand früherer bezahlter Unterschiede zwischen beiden Wegen geprüft werden. Keine Übernahme in die Population oder den Weltbildkern.

```bash
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1
p=docs/evidence/pt11/source11is
python -B -W error -m unittest test_joint11iv test_budget11hz test_lineage11hu
python -B -O -W error -m unittest test_joint11iv test_budget11hz test_lineage11hu
PYTHONHASHSEED=927 python -B -O -W error scripts/joint11iv.py | cmp - "$p/iv.json"
PYTHONHASHSEED=281 python -B -W error scripts/joint11iv.py | cmp - "$p/iv.json"
python -B -I -S -W error "$p/verify_iv.py"
```

Python 3.12.16, NumPy 2.3.5. Die 20 Vorgängertests bestanden vorab in 1,385 Sekunden. 12 neue und 20 bisherige Tests bestanden abschließend in 4,434 und optimiert in 4,919 Sekunden. Ein zusätzlicher Test hatte zunächst dem auf zwei Treffer begrenzten IC die größeren Dreierwerte übergeben. Er verwendet jetzt getrennte Tabellen. Die erste Messung bis IV.10 dauerte 57,984 Sekunden, die kombinierte 88,301 Sekunden. Lernprotokoll, erste 640 Zeilen und erste fünf Summen blieben identisch. 20.608 Köpfe à 96 Antworten im isolierten GM-Prozess. Beide vollständigen Nachbauten waren in 93,458 und 76,113 Sekunden bytegleich. Die unabhängige Prüfung nutzt nur Standardbibliothek und die frühere skalare HZ-Nachrechnung. Sie zählt Möglichkeiten auf und bestimmt die Lernziele aus der Anzahl richtiger anderer Teile. Die Sensorausrichtung selbst prüft der Hauptlauf.

Ein zu früh gestarteter Nachrechner las die noch leere Ausgabedatei und verweigerte die Bestätigung. Nach vollständigem Schreiben bestand die Prüfung in 52,696 Sekunden. Eine absichtlich um ein Byte erhöhte Zahlung im Speicher wurde in 49,683 Sekunden zurückgewiesen. Keine Auslassungen, Warnungen oder Abbrüche in den abschließenden Prüfungen. Die Bestätigung gilt für die lokale Forschungsstrecke.
